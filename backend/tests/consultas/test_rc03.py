"""RC03: os Y que menos participaram ou impactaram (backend/db/queries/rc03_menos_participacao.sql).

Universo: membros cuja permanência cruza o período (inclusive quem tem 0 participações).
Participações: atividades distintas que cruzam o período, com participação válida. Com `rede`, só
valem as atividades divulgadas por ao menos um post dessa rede. Impacto: soma do engajamento
(curtidas + comentários + compartilhamentos) dos posts DISTINTOS que divulgam essas atividades.

Participações válidas por membro em 2026 (atividades) e posts delas, a partir do fixture:
  Ana      7 atividades {1,2,3,5,6,7,10}  posts {1,2,3,5,6,7}  impacto 115+60+110+260+0+12 = 557
  Bruno    5 atividades {1,3,5,6,9}       posts {1,2,3,4,7}    impacto 115+60+110+35+12 = 332
  Carla    5 atividades {1,3,5,8,12}      posts {1,2,3,7}      impacto 115+60+110+12 = 297
  Diego    5 atividades {3,5,8,9,12}      posts {4,7}          impacto 35+12 = 47
  Gabriela 6 atividades {2,6,7,8,9,12}    posts {2,4,5,6}      impacto 60+35+260+0 = 355
  Elisa e Fabio: nenhuma participação.
O projeto 8 (equipe: Carla, Diego e Gabriela) soma uma participação, mas nenhum post o divulga.
"""
import unittest
from datetime import date

from app.models.consultas import CriterioMenos
from app.models.consultas import RC03MenosParticipacaoLinha as Linha
from app.models.consultas import RC03MenosParticipacaoParams as Params
from pydantic import ValidationError

from tests.consultas.base import assert_linhas, conferir_exemplo, executar, transacao_revertida

SQL = "rc03_menos_participacao"
ANO = dict(de=date(2026, 1, 1), ate=date(2026, 12, 31))
IMPACTO = CriterioMenos.IMPACTO


def rodar(conn=None, **params) -> list[Linha]:
    return executar(SQL, Params(**params), Linha, conn)


def L(posicao, id_pessoa, nome, participacoes, posts, impacto):  # noqa: N802
    return Linha(
        posicao=posicao, id_pessoa=id_pessoa, nome=nome, participacoes=participacoes,
        posts_distintos=posts, impacto=impacto,
    )


def ordem(linhas) -> list[str]:
    return [x.nome.split()[0] for x in linhas]


class TestRC03(unittest.TestCase):
    def test_ano_inteiro_por_participacoes(self):
        esperado = [
            L(1, 5, "Elisa Prado", 0, 0, 0),  # nunca participou e aparece mesmo assim
            L(1, 6, "Fabio Rocha", 0, 0, 0),  # saiu em 28/02, mas pertenceu ao Hype em 2026
            L(3, 4, "Diego Alves", 5, 2, 47),  # empata com Carla e Bruno em participações; menos impacto vem antes
            L(4, 3, "Carla Mendes", 5, 4, 297),
            L(5, 2, "Bruno Lima", 5, 5, 332),
            L(6, 7, "Gabriela Nunes", 6, 4, 355),
            L(7, 1, "Ana Souza", 7, 6, 557),
        ]
        assert_linhas(self, rodar(**ANO), esperado)

    def test_post_que_divulga_duas_atividades_da_pessoa_conta_uma_vez(self):
        # O post 2 (60 de engajamento) divulga as atividades 1 e 7, e a Ana participou das duas.
        ana = next(x for x in rodar(**ANO) if x.id_pessoa == 1)
        self.assertEqual((ana.posts_distintos, ana.impacto), (6, 557))  # somando por atividade seriam 617

    def test_inscricao_cancelada_e_desistencia_nao_contam(self):
        # Carla cancelou a atividade 2 e a 9: tem 5 participações (com o projeto), e não 7. Diego, só
        # confirmado no Hackathon, conta essa atividade e tem 5.
        por_nome = {x.nome: x.participacoes for x in rodar(**ANO)}
        self.assertEqual((por_nome["Carla Mendes"], por_nome["Diego Alves"]), (5, 5))

    def test_desistencia_de_membro_nao_conta(self):
        # O Diego estava só confirmado no Hackathon (participação 205). Se desistir, perde a atividade 3 e
        # o post 7 que a divulga: ficam as atividades 5, 8, 9 e 12 e só o post 4 (35 de engajamento).
        with transacao_revertida() as c:
            c.execute("UPDATE participacao SET status = 'desistente' WHERE id_participacao = 205")
            diego = next(x for x in rodar(c, **ANO) if x.id_pessoa == 4)
        self.assertEqual((diego.participacoes, diego.posts_distintos, diego.impacto), (4, 1, 35))

    def test_bordas_do_universo_sao_inclusivas(self):
        # O Fabio saiu em 28/02/2026: com de = 28/02 ainda conta; em 01/03 já não.
        self.assertIn("Fabio", ordem(rodar(de=date(2026, 2, 28), ate=date(2026, 12, 31))))
        self.assertNotIn("Fabio", ordem(rodar(de=date(2026, 3, 1), ate=date(2026, 12, 31))))
        # A Elisa entrou em 01/08/2025: com ate = 01/08 já conta; em 31/07 ainda não. A Gabriela só entrou em 01/09.
        com_elisa = rodar(de=date(2025, 7, 1), ate=date(2025, 8, 1))
        self.assertEqual(ordem(com_elisa), ["Ana", "Bruno", "Carla", "Diego", "Elisa", "Fabio"])
        self.assertEqual(ordem(rodar(de=date(2025, 7, 1), ate=date(2025, 7, 31))), ["Ana", "Bruno", "Carla", "Diego", "Fabio"])
        self.assertEqual({(x.posicao, x.participacoes, x.impacto) for x in com_elisa}, {(1, 0, 0)})  # nada em 2025

    def test_limite(self):
        self.assertEqual(ordem(rodar(limite=2, **ANO)), ["Elisa", "Fabio"])
        self.assertEqual(len(rodar(limite=100, **ANO)), 7)

    def test_criterio_decide_a_ordem(self):
        # Com a Elisa em uma atividade de muito engajamento (a 2: posts 5 e 6, impacto 260), ela tem
        # menos participações que o Diego (1 contra 4), mas mais impacto (260 contra 47).
        with transacao_revertida() as c:
            c.execute(
                "INSERT INTO participacao (id_pessoa, id_atividade, id_papel, status)"
                " VALUES (5, 2, 1, 'concluido')"
            )
            por_participacoes = ordem(rodar(c, **ANO))[:4]
            por_impacto = ordem(rodar(c, criterio=IMPACTO, **ANO))[:4]
        self.assertEqual(por_participacoes, ["Fabio", "Elisa", "Diego", "Carla"])
        self.assertEqual(por_impacto, ["Fabio", "Diego", "Elisa", "Carla"])

    def test_com_rede_so_conta_atividade_divulgada_por_posts_dela(self):
        # YouTube: posts 3 (atividade 1) e 5 (atividade 2). Só as atividades 1 e 2 e só esses posts valem.
        esperado = [
            L(1, 4, "Diego Alves", 0, 0, 0),
            L(1, 5, "Elisa Prado", 0, 0, 0),
            L(1, 6, "Fabio Rocha", 0, 0, 0),
            L(4, 2, "Bruno Lima", 1, 1, 110),
            L(4, 3, "Carla Mendes", 1, 1, 110),  # a inscrição cancelada na atividade 2 não conta
            L(6, 7, "Gabriela Nunes", 1, 1, 260),
            L(7, 1, "Ana Souza", 2, 2, 370),
        ]
        assert_linhas(self, rodar(rede="YouTube", **ANO), esperado)

    def test_rede_instagram_por_impacto(self):
        # Instagram: posts 1 e 2 (atividade 1; o 2 também na 7), 6 (atividade 2) e 7 (atividade 3).
        # Bruno, Carla e Ana têm o mesmo impacto (187); a outra métrica desempata.
        esperado = [
            L(1, 5, "Elisa Prado", 0, 0, 0),
            L(1, 6, "Fabio Rocha", 0, 0, 0),
            L(3, 4, "Diego Alves", 1, 1, 12),
            L(4, 7, "Gabriela Nunes", 2, 2, 60),
            L(5, 2, "Bruno Lima", 2, 3, 187),
            L(5, 3, "Carla Mendes", 2, 3, 187),
            L(7, 1, "Ana Souza", 4, 4, 187),
        ]
        assert_linhas(self, rodar(rede="instagram", criterio=IMPACTO, **ANO), esperado)

    def test_rede_sem_correspondencia_deixa_todos_com_zero(self):
        linhas = rodar(rede="tiktok", **ANO)
        self.assertEqual(len(linhas), 7)
        self.assertEqual({(x.participacoes, x.posts_distintos, x.impacto) for x in linhas}, {(0, 0, 0)})
        self.assertEqual({x.posicao for x in linhas}, {1})

    def test_universo_depende_da_permanencia_no_periodo(self):
        # Depois da saída do Fabio (28/02) ele sai do universo.
        depois = rodar(de=date(2026, 3, 1), ate=date(2026, 12, 31))
        self.assertEqual(ordem(depois), ["Elisa", "Diego", "Carla", "Bruno", "Gabriela", "Ana"])
        # Antes do ingresso dos outros (a Ana entrou em 10/02/2025), só o Fabio já era membro.
        antes = rodar(de=date(2024, 9, 1), ate=date(2024, 12, 31))
        assert_linhas(self, antes, [L(1, 6, "Fabio Rocha", 0, 0, 0)])

    def test_um_dia_so_e_corte_dentro_do_empate(self):
        # Em 14/03 cruzam o dia o evento 1 e o projeto 8 (a Campanha acabou em 13/03). Elisa não tem
        # nada. Diego e Gabriela têm só o projeto (1 participação, nenhum post). Ana e Bruno têm só o
        # evento (1 participação, impacto 285) e a Carla tem os dois. Com limite 4, o corte cai dentro
        # do empate Ana e Bruno e a Ana fica (nome).
        esperado = [
            L(1, 5, "Elisa Prado", 0, 0, 0),
            L(2, 4, "Diego Alves", 1, 0, 0),
            L(2, 7, "Gabriela Nunes", 1, 0, 0),
            L(4, 1, "Ana Souza", 1, 3, 285),
        ]
        assert_linhas(self, rodar(de=date(2026, 3, 14), ate=date(2026, 3, 14), limite=4), esperado)

    def test_validacao_dos_parametros(self):
        Params(**ANO)
        for invalido in (
            dict(),  # de e ate são obrigatórios
            dict(de=date(2026, 1, 1)),
            dict(ate=date(2026, 12, 31)),
            dict(de=date(2026, 12, 31), ate=date(2026, 1, 1)),
            dict(limite=0, **ANO), dict(limite=101, **ANO), dict(criterio="media", **ANO), dict(rede="", **ANO),
        ):
            with self.subTest(invalido), self.assertRaises(ValidationError):
                Params(**invalido)
        self.assertEqual((Params(**ANO).criterio, Params(**ANO).limite), (CriterioMenos.PARTICIPACOES, 10))

    def test_exemplo_json_em_dia(self):
        params = Params(**ANO)
        conferir_exemplo("rc03_menos_participacao", params, rodar(**params.model_dump()))


if __name__ == "__main__":
    unittest.main()
