"""Infra dos testes das consultas (RC01-RC09).

Cria um banco descartável `hypedb_test` no mesmo servidor do projeto, aplica o schema
(`backend/db/*.sql`) e o fixture (`fixture_consultas.sql`) e expõe helpers para executar
os `.sql` de `backend/db/queries/` pelo mesmo caminho do back: parâmetros nomeados e
`class_row(Modelo)`, como o `fetch_all` de `app/services/db.py`.

Segurança: toda conexão passa por `_conectar`, que só aceita `postgres` (manutenção, para
criar e remover o banco de teste) e `hypedb_test`. O banco `hypedb` nunca é aberto.
"""
import atexit
import json
import os
import unittest
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

import psycopg
from app.core.config import settings
from psycopg import sql
from psycopg.conninfo import make_conninfo
from psycopg.rows import class_row
from pydantic import BaseModel

BACKEND_DIR = Path(__file__).resolve().parents[2]
SCHEMA_DIR = BACKEND_DIR / "db"
QUERIES_DIR = SCHEMA_DIR / "queries"
FIXTURE = Path(__file__).with_name("fixture_consultas.sql")
EXEMPLOS_DIR = BACKEND_DIR.parent / "docs" / "exemplos"

TEST_DB = "hypedb_test"
MAINTENANCE_DB = "postgres"
_PERMITIDOS = frozenset({TEST_DB, MAINTENANCE_DB})

# O fixture fixa os ids (OVERRIDING SYSTEM VALUE); isto alinha as sequences para que um
# INSERT sem id, feito dentro de um teste, não colida com os ids do fixture.
AJUSTAR_SEQUENCES = """
DO $$
DECLARE
    r record;
    m bigint;
BEGIN
    FOR r IN
        SELECT table_name, column_name
        FROM information_schema.columns
        WHERE table_schema = 'public' AND is_identity = 'YES'
    LOOP
        EXECUTE 'SELECT COALESCE(MAX(' || quote_ident(r.column_name) || '), 0) FROM '
                || quote_ident(r.table_name) INTO m;
        IF m > 0 THEN
            EXECUTE 'SELECT setval(pg_get_serial_sequence('
                    || quote_literal(r.table_name) || ', ' || quote_literal(r.column_name)
                    || '), ' || m || ')';
        END IF;
    END LOOP;
END $$;
"""


def _conectar(dbname: str) -> psycopg.Connection:
    """Única porta de entrada para conexões dos testes (guarda de segurança)."""
    if dbname not in _PERMITIDOS:
        raise RuntimeError(f"Os testes só podem abrir {sorted(_PERMITIDOS)}; recebido {dbname!r}.")
    if settings.postgres_db == TEST_DB:
        raise RuntimeError(f"POSTGRES_DB não pode ser {TEST_DB!r}: o nome é reservado aos testes.")
    info = make_conninfo(settings.conninfo, dbname=dbname, connect_timeout=5)
    try:
        return psycopg.connect(info, autocommit=True)
    except psycopg.OperationalError as e:
        raise RuntimeError(
            "Não consegui conectar ao Postgres. Suba o banco: docker compose up -d --wait "
            f"(host={settings.postgres_host}, porta={settings.postgres_port}). Detalhe: {e}"
        ) from e


def _checar_nome(nome: str) -> None:
    if nome != TEST_DB:
        raise RuntimeError(f"DDL recusado: só é permitido no banco {TEST_DB!r}, recebido {nome!r}.")


def _remover_banco(admin: psycopg.Connection, nome: str = TEST_DB) -> None:
    _checar_nome(nome)
    admin.execute(sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(nome)))


def _criar_banco(admin: psycopg.Connection, nome: str = TEST_DB) -> None:
    _checar_nome(nome)
    admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(nome)))


class Banco:
    """Ciclo de vida do banco de teste: criado sob demanda, uma vez por processo."""

    _conn: psycopg.Connection | None = None
    _limpeza_registrada = False

    @classmethod
    def conexao(cls) -> psycopg.Connection:
        if cls._conn is None or cls._conn.closed:
            cls._conn = cls._preparar()
        return cls._conn

    @classmethod
    def _preparar(cls) -> psycopg.Connection:
        with _conectar(MAINTENANCE_DB) as admin:
            if not cls._limpeza_registrada:
                atexit.register(cls.encerrar)
                cls._limpeza_registrada = True
            _remover_banco(admin)  # sobra de uma execução interrompida
            _criar_banco(admin)
        conn = _conectar(TEST_DB)
        try:
            for arquivo in sorted(SCHEMA_DIR.glob("*.sql")):  # mesmo critério do init_db.py
                conn.execute(arquivo.read_text(encoding="utf-8"))
            conn.execute(FIXTURE.read_text(encoding="utf-8"))
            conn.execute(AJUSTAR_SEQUENCES)
        except Exception:
            conn.close()
            raise
        return conn

    @classmethod
    def encerrar(cls) -> None:
        """Fecha a conexão e remove o banco de teste (também roda no atexit)."""
        if cls._conn is not None and not cls._conn.closed:
            cls._conn.close()
        cls._conn = None
        try:
            with _conectar(MAINTENANCE_DB) as admin:
                _remover_banco(admin)
        except Exception as e:  # a limpeza no encerramento não pode derrubar o processo
            print(f"[aviso] não consegui remover {TEST_DB}: {e}")


def carregar_sql(nome: str) -> str:
    """Lê `backend/db/queries/<nome>.sql`."""
    return (QUERIES_DIR / f"{nome}.sql").read_text(encoding="utf-8")


def executar_sql[T: BaseModel](
    texto: str,
    params: BaseModel | dict[str, Any] | None,
    modelo: type[T],
    conn: psycopg.Connection | None = None,
) -> list[T]:
    """Executa um SQL com parâmetros nomeados e valida cada linha com `modelo` (class_row)."""
    dados = params.model_dump() if isinstance(params, BaseModel) else dict(params or {})
    conn = conn or Banco.conexao()
    with conn.cursor(row_factory=class_row(modelo)) as cur:
        cur.execute(texto, dados)
        return cur.fetchall()


def executar[T: BaseModel](
    nome: str,
    params: BaseModel | dict[str, Any] | None,
    modelo: type[T],
    conn: psycopg.Connection | None = None,
) -> list[T]:
    """Executa `backend/db/queries/<nome>.sql`."""
    return executar_sql(carregar_sql(nome), params, modelo, conn)


def assert_linhas(caso: unittest.TestCase, obtidas: list[BaseModel], esperadas: list[BaseModel]) -> None:
    """Compara listas de linhas campo a campo; floats com tolerância de 9 casas."""
    caso.assertEqual(len(obtidas), len(esperadas), f"quantidade de linhas: {obtidas}")
    for i, (obtida, esperada) in enumerate(zip(obtidas, esperadas)):
        a, e = obtida.model_dump(), esperada.model_dump()
        caso.assertEqual(a.keys(), e.keys())
        for campo, valor in e.items():
            if isinstance(valor, float) and a[campo] is not None:
                caso.assertAlmostEqual(a[campo], valor, places=9, msg=f"linha {i}, {campo}")
            else:
                caso.assertEqual(a[campo], valor, f"linha {i}, {campo}")


def conferir_exemplo(nome: str, params: BaseModel, linhas: list[BaseModel]) -> None:
    """Mantém `docs/exemplos/<nome>.json` em dia com o resultado da consulta.

    Com GERAR_EXEMPLOS=1 o arquivo é (re)escrito. Sem a variável o teste só confere: se o arquivo
    existir e diferir do resultado atual, falha. O teste normal nunca altera arquivos versionados.
    """
    atual = {
        "consulta": nome,
        "params": params.model_dump(mode="json"),
        "linhas": [linha.model_dump(mode="json") for linha in linhas],
    }
    arquivo = EXEMPLOS_DIR / f"{nome}.json"
    if os.environ.get("GERAR_EXEMPLOS") == "1":
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        texto = json.dumps(atual, ensure_ascii=False, indent=2) + "\n"
        arquivo.write_text(texto, encoding="utf-8", newline="\n")
    elif arquivo.exists() and json.loads(arquivo.read_text(encoding="utf-8")) != atual:
        raise AssertionError(f"{arquivo.name} está desatualizado. Regenere com GERAR_EXEMPLOS=1.")


@contextmanager
def transacao_revertida() -> Iterator[psycopg.Connection]:
    """Bloco numa transação sempre revertida: permite dados extras sem sujar o fixture."""
    conn = Banco.conexao()
    with conn.transaction(force_rollback=True):
        yield conn
