"""Paridade entre os models Pydantic (app/models/consultas.py) e as interfaces TypeScript
(frontend/src/interfaces/consultas.ts): mesmos campos, mesma opcionalidade e anulabilidade, tipos
compatíveis e uniões de strings iguais aos enums. Cobre todas as interfaces do arquivo."""
import enum
import re
import types
import typing
import unittest
from datetime import date, datetime
from pathlib import Path

from app.models import atividades, consultas, participacoes
from pydantic import BaseModel

TS = Path(__file__).resolve().parents[3] / "frontend" / "src" / "interfaces" / "consultas.ts"
MODULOS_DE_ENUMS = (consultas, atividades, participacoes)
PRIMITIVOS_TS = {"number", "string", "boolean"}


def ler_interfaces(texto: str) -> dict[str, dict[str, tuple[bool, str]]]:
    """Interfaces do TS: nome -> {campo: (opcional, tipo)}."""
    resultado = {}
    for nome, corpo in re.findall(r"export interface (\w+) \{(.*?)\n\}", texto, re.S):
        campos = {}
        for linha in corpo.splitlines():
            linha = linha.split("//")[0].strip()
            if not linha:
                continue
            m = re.fullmatch(r"(\w+)(\?)?:\s*(.+)", linha)
            assert m, f"linha não reconhecida em {nome}: {linha!r}"
            campos[m[1]] = (bool(m[2]), m[3].strip())
        resultado[nome] = campos
    return resultado


def ler_unioes(texto: str) -> dict[str, list[str]]:
    """Uniões de strings do TS: nome -> valores."""
    padrao = r"export type (\w+) =\s*((?:\|?\s*'[^']*'\s*)+)"
    return {nome: re.findall(r"'([^']*)'", valor) for nome, valor in re.findall(padrao, texto)}


def tipo_esperado(anotacao) -> tuple[str, bool]:
    """(tipo TS, anulável) para uma anotação Pydantic."""
    origem = typing.get_origin(anotacao)
    if origem in (typing.Union, types.UnionType):
        args = typing.get_args(anotacao)
        nao_nulos = [a for a in args if a is not type(None)]
        assert len(nao_nulos) == 1, f"união não suportada: {anotacao}"
        return tipo_esperado(nao_nulos[0])[0], len(nao_nulos) != len(args)
    if origem is list:
        return tipo_esperado(typing.get_args(anotacao)[0])[0] + "[]", False
    assert isinstance(anotacao, type), f"anotação não suportada: {anotacao}"
    if issubclass(anotacao, enum.Enum):  # antes de str, porque StrEnum é str
        return anotacao.__name__, False
    if issubclass(anotacao, bool):  # antes de int
        return "boolean", False
    if issubclass(anotacao, (int, float)):
        return "number", False
    if issubclass(anotacao, (str, date, datetime)):
        return "string", False
    raise AssertionError(f"tipo não suportado: {anotacao}")


def separar_nulo(tipo_ts: str) -> tuple[str, bool]:
    m = re.fullmatch(r"(.+?)(\s*\|\s*null)?", tipo_ts)
    base = m[1].strip()
    assert "|" not in base, f"união inline não suportada: {tipo_ts!r}"
    return ("string" if base == "ISODate" else base), bool(m[2])


def achar_enum(nome: str) -> type[enum.Enum]:
    for modulo in MODULOS_DE_ENUMS:
        candidato = getattr(modulo, nome, None)
        if isinstance(candidato, type) and issubclass(candidato, enum.Enum):
            return candidato
    raise AssertionError(f"não há enum Python chamado {nome}")


class TestParidade(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        texto = TS.read_text(encoding="utf-8")
        cls.interfaces = ler_interfaces(texto)
        cls.unioes = ler_unioes(texto)
        cls.modelos = {
            nome: modelo
            for nome, modelo in vars(consultas).items()
            if isinstance(modelo, type)
            and issubclass(modelo, BaseModel)
            and modelo.__module__ == consultas.__name__
            and nome.endswith(("Params", "Linha"))
        }

    def test_mesmas_interfaces_e_models(self):
        self.assertEqual(set(self.interfaces), set(self.modelos))

    def test_campos_opcionalidade_anulabilidade_e_tipos(self):
        for nome, modelo in self.modelos.items():
            with self.subTest(nome):
                campos_ts = self.interfaces[nome]
                self.assertEqual(set(campos_ts), set(modelo.model_fields), "campos diferentes")
                for campo, info in modelo.model_fields.items():
                    opcional_ts, tipo_ts = campos_ts[campo]
                    base_ts, nulo_ts = separar_nulo(tipo_ts)
                    base_py, nulo_py = tipo_esperado(info.annotation)
                    with self.subTest(campo=campo):
                        self.assertEqual(base_ts, base_py, "tipo diferente")
                        if nome.endswith("Params"):
                            # opcional no TS (?) é o que tem valor padrão no Pydantic; nunca "| null"
                            self.assertEqual(opcional_ts, not info.is_required(), "opcionalidade")
                            self.assertFalse(nulo_ts, "parâmetro não usa null no TS")
                        else:
                            self.assertFalse(opcional_ts, "campo de linha não é opcional")
                            self.assertEqual(nulo_ts, nulo_py, "anulabilidade")

    def test_tipos_usados_estao_declarados_no_ts(self):
        for nome, campos in self.interfaces.items():
            for campo, (_, tipo) in campos.items():
                base = separar_nulo(tipo)[0].removesuffix("[]")
                with self.subTest(interface=nome, campo=campo):
                    self.assertTrue(
                        base in PRIMITIVOS_TS or base in self.unioes,
                        f"tipo {base!r} não é primitivo nem união declarada",
                    )

    def test_unioes_iguais_aos_enums(self):
        for nome, valores in self.unioes.items():
            with self.subTest(nome):
                self.assertEqual(len(valores), len(set(valores)), "valores repetidos")
                self.assertEqual(set(valores), {membro.value for membro in achar_enum(nome)})


if __name__ == "__main__":
    unittest.main()
