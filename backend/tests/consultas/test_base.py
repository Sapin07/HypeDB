"""Testes do harness (Task 1): banco isolado, schema, fixture e executor de SQL."""
import unittest
from datetime import date

import psycopg
from app.models.atividades import StatusAtividade
from pydantic import BaseModel

from tests.consultas.base import (
    TEST_DB,
    Banco,
    _conectar,
    _remover_banco,
    executar_sql,
    transacao_revertida,
)


class _Linha(BaseModel):
    n: int
    d: date | None
    s: str | None


SQL_EXEMPLO = (
    "SELECT CAST(%(n)s AS integer) AS n, CAST(%(d)s AS date) AS d, CAST(%(s)s AS text) AS s"
)


def _um(conn: psycopg.Connection, consulta: str):
    return conn.execute(consulta).fetchone()[0]


def _ids(conn: psycopg.Connection, consulta: str) -> set[int]:
    return {r[0] for r in conn.execute(consulta)}


class TestHarness(unittest.TestCase):
    def test_banco_de_teste_isolado(self):
        self.assertEqual(_um(Banco.conexao(), "SELECT current_database()"), TEST_DB)

    def test_guarda_recusa_o_banco_do_projeto(self):
        with self.assertRaises(RuntimeError):
            _conectar("hypedb")
        with _conectar("postgres") as admin, self.assertRaises(RuntimeError):
            _remover_banco(admin, "hypedb")

    def test_schema_aplicado(self):
        conn = Banco.conexao()
        tabelas = {
            r[0]
            for r in conn.execute(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"
            )
        }
        esperadas = {
            "pessoa", "membro", "colaborador", "setor", "cargo", "papel", "ocupa", "atividade",
            "evento", "reuniao", "atividade_setor", "projeto_area_estudos", "oferecimento_aex",
            "atividade_extensao", "feedback", "participacao", "certificado", "requisito",
            "atividade_requisito", "post", "post_atividade", "expertise", "area", "pessoa_expertise",
        }
        self.assertEqual(esperadas - tabelas, set())

    def test_fixture_base(self):
        # Os blocos de cada consulta acrescentam linhas ao fixture, então nada de contagens exatas.
        conn = Banco.conexao()
        membros = _ids(conn, "SELECT id_pessoa FROM membro")
        colaboradores = _ids(conn, "SELECT id_pessoa FROM colaborador")
        externos = _ids(conn, "SELECT id_pessoa FROM pessoa") - membros - colaboradores
        self.assertLessEqual({1, 2, 3, 4, 5, 6, 7}, membros)
        self.assertLessEqual({7, 8}, colaboradores)
        self.assertIn(7, membros & colaboradores)  # Gabriela é membro e colaboradora
        self.assertLessEqual({9, 10, 11}, externos)
        # os 5 subtipos de atividade (RN03)
        subtipos = {r[0] for r in conn.execute("SELECT DISTINCT subtipo::text FROM atividade")}
        self.assertEqual(
            subtipos, {"EVENTO", "REUNIAO", "ATIVIDADE_SETOR", "PROJETO", "OFERECIMENTO_AEX"}
        )
        # RN01: exatamente um Diretor ativo por setor, e Diretor é o cargo 1
        self.assertEqual(_um(conn, "SELECT nome FROM cargo WHERE id_cargo = 1"), "Diretor")
        diretores = dict(
            conn.execute(
                "SELECT id_setor, count(*) FROM ocupa WHERE id_cargo = 1 AND data_fim IS NULL GROUP BY 1"
            ).fetchall()
        )
        self.assertEqual(diretores, {1: 1, 2: 1})
        # cenários que as consultas vão usar
        self.assertEqual(_um(conn, "SELECT count(*) FROM participacao WHERE id_pessoa = 5"), 0)  # Elisa
        self.assertEqual(_um(conn, "SELECT count(*) FROM reuniao WHERE id_setor IS NULL"), 1)  # reunião geral

    def test_executar_sql_com_parametros_nomeados(self):
        # StatusAtividade.EM_ANDAMENTO tem nome diferente do valor: o psycopg deve enviar o valor
        linhas = executar_sql(SQL_EXEMPLO, {"n": 3, "d": None, "s": StatusAtividade.EM_ANDAMENTO}, _Linha)
        self.assertEqual(linhas, [_Linha(n=3, d=None, s="em_andamento")])
        linhas = executar_sql(SQL_EXEMPLO, {"n": 1, "d": date(2026, 3, 14), "s": None}, _Linha)
        self.assertEqual(linhas, [_Linha(n=1, d=date(2026, 3, 14), s=None)])

    def test_transacao_revertida_e_sequences_alinhadas(self):
        conn = Banco.conexao()
        antes = _um(conn, "SELECT count(*) FROM setor")
        with transacao_revertida() as c:
            # sem id: só funciona se a sequence foi alinhada com os ids fixos do fixture
            c.execute("INSERT INTO setor (nome) VALUES ('Temporário')")
            self.assertEqual(_um(c, "SELECT count(*) FROM setor"), antes + 1)
        self.assertEqual(_um(conn, "SELECT count(*) FROM setor"), antes)

    def test_rn04_externo_so_participa_de_evento_ou_aex(self):
        # Igor (9) é externo; o projeto 8 não é EVENTO nem OFERECIMENTO_AEX
        with self.assertRaises(psycopg.errors.RaiseException):
            with transacao_revertida() as c:
                c.execute("INSERT INTO participacao (id_pessoa, id_atividade, id_papel) VALUES (9, 8, 1)")


if __name__ == "__main__":
    unittest.main()
