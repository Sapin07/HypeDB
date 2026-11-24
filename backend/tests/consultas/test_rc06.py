"""RC06: requisitos mais demandados (backend/db/queries/rc06_requisitos_demandados.sql).

Exigências do fixture (atividade: requisito nível/obrigatório):
  1 evento     Python 2 obr, Machine Learning 1
  2 evento     Estatística básica 1
  3 evento     Python 3 obr, Git 2 obr, SQL sem nível
  8 projeto    Python 4 obr, Machine Learning 3 obr, Git 1 obr, SQL 2
  9 AEX        Python 1, Git sem nível
  10 AEX       Estatística básica 2 obr, Python 2
Inglês não é exigido por nenhuma atividade e nunca aparece.
"""
import unittest
from datetime import date

from app.models.atividades import SubtipoAtividade
from app.models.consultas import RC06RequisitosDemandadosLinha as Linha
from app.models.consultas import RC06RequisitosDemandadosParams as Params
from pydantic import ValidationError

from tests.consultas.base import assert_linhas, conferir_exemplo, executar

SQL = "rc06_requisitos_demandados"
EVENTO, AEX = SubtipoAtividade.EVENTO, SubtipoAtividade.OFERECIMENTO_AEX


def rodar(conn=None, **params) -> list[Linha]:
    return executar(SQL, Params(**params), Linha, conn)


def L(posicao, id_requisito, nome, atividades, obrigatorias, nivel_medio):  # noqa: N802
    return Linha(
        posicao=posicao, id_requisito=id_requisito, nome=nome, atividades=atividades,
        obrigatorias=obrigatorias, nivel_medio=nivel_medio,
    )


class TestRC06(unittest.TestCase):
    def test_sem_filtros(self):
        esperado = [
            L(1, 1, "Python", 5, 3, 2.4),  # níveis 2, 3, 4, 1, 2
            L(2, 4, "Git", 3, 2, 1.5),  # níveis 2, 1 (o da atividade 9 não foi informado)
            L(3, 2, "Estatística básica", 2, 1, 1.5),  # empata com Machine Learning em (2, 1)
            L(3, 3, "Machine Learning", 2, 1, 2.0),
            L(5, 5, "SQL", 2, 0, 2.0),  # níveis NULL e 2: a média ignora o nulo
        ]
        assert_linhas(self, rodar(), esperado)

    def test_requisito_sem_atividade_nao_aparece(self):
        self.assertNotIn("Inglês", [x.nome for x in rodar(limite=100)])

    def test_filtro_por_tipo_de_atividade(self):
        esperado_eventos = [
            L(1, 1, "Python", 2, 2, 2.5),
            L(2, 4, "Git", 1, 1, 2.0),
            L(3, 2, "Estatística básica", 1, 0, 1.0),
            L(3, 3, "Machine Learning", 1, 0, 1.0),
            L(3, 5, "SQL", 1, 0, None),  # único nível é nulo: a média é nula, e não zero
        ]
        assert_linhas(self, rodar(subtipo=EVENTO), esperado_eventos)
        esperado_aex = [
            L(1, 1, "Python", 2, 0, 1.5),
            L(2, 2, "Estatística básica", 1, 1, 2.0),
            L(3, 4, "Git", 1, 0, None),
        ]
        assert_linhas(self, rodar(subtipo=AEX), esperado_aex)
        self.assertEqual(rodar(subtipo=SubtipoAtividade.REUNIAO), [])

    def test_filtro_de_periodo_pelo_intervalo_da_atividade(self):
        # De abril a junho: a palestra (2), o projeto (8, de 01/03 a 31/08) e a AEX 9. O workshop, o
        # hackathon e a AEX 10 ficam de fora.
        esperado = [
            L(1, 4, "Git", 2, 1, 1.0),
            L(1, 1, "Python", 2, 1, 2.5),  # empata com Git em (2, 1); o nome desempata
            L(3, 3, "Machine Learning", 1, 1, 3.0),
            L(4, 2, "Estatística básica", 1, 0, 1.0),
            L(4, 5, "SQL", 1, 0, 2.0),
        ]
        assert_linhas(self, rodar(de=date(2026, 4, 1), ate=date(2026, 6, 30)), esperado)

    def test_limite_corta_linhas(self):
        self.assertEqual([x.nome for x in rodar(limite=2)], ["Python", "Git"])
        self.assertEqual([x.nome for x in rodar(limite=4)], ["Python", "Git", "Estatística básica", "Machine Learning"])

    def test_validacao_dos_parametros(self):
        Params()
        for invalido in (dict(limite=0), dict(limite=101), dict(subtipo="OUTRO"),
                         dict(de=date(2026, 2, 1), ate=date(2026, 1, 1))):
            with self.subTest(invalido), self.assertRaises(ValidationError):
                Params(**invalido)
        self.assertEqual(Params().limite, 10)

    def test_exemplo_json_em_dia(self):
        conferir_exemplo("rc06_requisitos_demandados", Params(), rodar())


if __name__ == "__main__":
    unittest.main()
