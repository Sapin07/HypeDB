"""RC04: pessoas por papel exercido e por cargo ocupado, mais e menos atuantes
(rc04_atuacao_por_papel.sql e rc04_atuacao_por_cargo.sql).

Papéis do fixture: 1 Participante (eventos, reuniões e quem assiste às AEX), 2 ParticipanteAEX (equipe
que constrói a AEX), 3 Organizador, 4 Palestrante e, na equipe do projeto 8, 5 Diretor, 6 Supervisor e
7 Membro. Cargos (tabela cargo): 1 Diretor, 2 Supervisor, 3 Membro; os três são cargo e papel.
"""
import unittest
from datetime import date

from app.models.consultas import OrdemRanking
from app.models.consultas import RC04AtuacaoPorCargoLinha as CargoLinha
from app.models.consultas import RC04AtuacaoPorCargoParams as CargoParams
from app.models.consultas import RC04AtuacaoPorPapelLinha as PapelLinha
from app.models.consultas import RC04AtuacaoPorPapelParams as PapelParams
from pydantic import ValidationError

from tests.consultas.base import Banco, assert_linhas, conferir_exemplo, executar

MAIS, MENOS = OrdemRanking.MAIS, OrdemRanking.MENOS
ANO_2026 = dict(de=date(2026, 1, 1), ate=date(2026, 12, 31))


def por_papel(conn=None, **params) -> list[PapelLinha]:
    return executar("rc04_atuacao_por_papel", PapelParams(**params), PapelLinha, conn)


def por_cargo(conn=None, **params) -> list[CargoLinha]:
    return executar("rc04_atuacao_por_cargo", CargoParams(**params), CargoLinha, conn)


def P(id_papel, papel, posicao, id_pessoa, nome, participacoes, horas):  # noqa: N802
    return PapelLinha(
        id_papel=id_papel, papel=papel, posicao=posicao, id_pessoa=id_pessoa, nome=nome,
        participacoes=participacoes, horas=horas,
    )


def C(id_setor, setor, id_cargo, cargo, posicao, id_pessoa, nome, dias):  # noqa: N802
    return CargoLinha(
        id_setor=id_setor, setor=setor, id_cargo=id_cargo, cargo=cargo, posicao=posicao,
        id_pessoa=id_pessoa, nome=nome, dias_no_cargo=dias,
    )


class TestPorPapel(unittest.TestCase):
    def test_organizador_mais_e_menos_atuante(self):
        # Bruno organizou os eventos 1 e 3 (6h + 8h); Ana organizou a campanha (10h).
        bruno = P(3, "Organizador", 1, 2, "Bruno Lima", 2, 14.0)
        ana = P(3, "Organizador", 2, 1, "Ana Souza", 1, 10.0)
        assert_linhas(self, por_papel(id_papel=3, ordem=MAIS), [bruno, ana])
        # No sentido inverso a posição recomeça do menos atuante.
        assert_linhas(
            self, por_papel(id_papel=3, ordem=MENOS),
            [P(3, "Organizador", 1, 1, "Ana Souza", 1, 10.0), P(3, "Organizador", 2, 2, "Bruno Lima", 2, 14.0)],
        )

    def test_palestrante_com_empate(self):
        # Gabriela falou na palestra (2) e no oferecimento de AEX (9): 2h + 2h. Bruno e Helena falaram uma vez cada.
        esperado = [
            P(4, "Palestrante", 1, 7, "Gabriela Nunes", 2, 4.0),
            P(4, "Palestrante", 2, 2, "Bruno Lima", 1, 1.0),
            P(4, "Palestrante", 2, 8, "Helena Costa", 1, 3.0),
        ]
        assert_linhas(self, por_papel(id_papel=4), esperado)

    def test_limite_por_papel_corta_dentro_do_empate(self):
        # Participante (inclui quem assistiu às AEX): Ana 6, Carla 4 e Diego 4 (empate na posição 2) e,
        # com 3 atividades cada, Bruno, Gabriela, Igor e Julia (empate na posição 4). Limite 4 mantém só o Bruno.
        esperado = [
            P(1, "Participante", 1, 1, "Ana Souza", 6, 56.5),
            P(1, "Participante", 2, 3, "Carla Mendes", 4, 14.0),
            P(1, "Participante", 2, 4, "Diego Alves", 4, 25.0),
            P(1, "Participante", 4, 2, "Bruno Lima", 3, 42.5),
        ]
        assert_linhas(self, por_papel(id_papel=1, limite=4), esperado)

    def test_menos_atuantes_so_considera_quem_exerceu_o_papel(self):
        # Elisa, Fabio e Helena nunca foram Participante: não aparecem como "menos atuantes".
        esperado = [
            P(1, "Participante", 1, 11, "Kaique Dias", 1, 40.0),  # desistiu do evento 3 e da AEX 9
            P(1, "Participante", 2, 2, "Bruno Lima", 3, 42.5),
            P(1, "Participante", 2, 7, "Gabriela Nunes", 3, 7.5),
        ]
        assert_linhas(self, por_papel(id_papel=1, ordem=MENOS, limite=3), esperado)
        nomes = {x.nome for x in por_papel(id_papel=1, ordem=MENOS, limite=100)}
        self.assertTrue({"Elisa Prado", "Fabio Rocha", "Helena Costa"}.isdisjoint(nomes))
        self.assertEqual(len(nomes), 8)

    def test_papeis_do_projeto_alem_de_cargos(self):
        # Na participação do projeto 8 o Hype registra o papel da função de cada um: Diretor (planeja),
        # Supervisor (supervisiona) e Membro (faz as atividades). Os três também são cargos de setor.
        assert_linhas(self, por_papel(id_papel=5), [P(5, "Diretor", 1, 3, "Carla Mendes", 1, 10.0)])
        assert_linhas(self, por_papel(id_papel=6), [P(6, "Supervisor", 1, 4, "Diego Alves", 1, 20.0)])
        assert_linhas(self, por_papel(id_papel=7), [P(7, "Membro", 1, 7, "Gabriela Nunes", 1, 40.0)])

    def test_equipe_da_aex_e_outro_papel(self):
        # ParticipanteAEX constrói a AEX: Diego (20h) e Gabriela (16h) no oferecimento 9, uma atividade cada.
        esperado = [
            P(2, "ParticipanteAEX", 1, 4, "Diego Alves", 1, 20.0),
            P(2, "ParticipanteAEX", 1, 7, "Gabriela Nunes", 1, 16.0),
        ]
        assert_linhas(self, por_papel(id_papel=2, limite=100), esperado)

    def test_periodo_cruza_o_intervalo_das_atividades(self):
        # Em março de 2026: o evento 1, a Reunião Geral (5) e a Campanha (7, de 20/02 a 13/03).
        esperado = [
            P(1, "Participante", 1, 1, "Ana Souza", 2, 5.0),
            P(1, "Participante", 1, 3, "Carla Mendes", 2, 5.0),
            P(1, "Participante", 3, 2, "Bruno Lima", 1, 1.0),
            P(1, "Participante", 3, 4, "Diego Alves", 1, 0.0),
            P(1, "Participante", 3, 7, "Gabriela Nunes", 1, 5.0),
            P(1, "Participante", 3, 9, "Igor Teixeira", 1, 4.0),
        ]
        assert_linhas(self, por_papel(id_papel=1, de=date(2026, 3, 1), ate=date(2026, 3, 31), limite=10), esperado)

    def test_um_por_papel_sem_filtro_de_papel(self):
        # Um papel sem nenhuma participação não geraria linha; os quatro papéis do fixture têm.
        esperado = [
            P(1, "Participante", 1, 1, "Ana Souza", 6, 56.5),
            P(2, "ParticipanteAEX", 1, 4, "Diego Alves", 1, 20.0),  # empata com a Gabriela; o nome desempata
            P(3, "Organizador", 1, 2, "Bruno Lima", 2, 14.0),
            P(4, "Palestrante", 1, 7, "Gabriela Nunes", 2, 4.0),
            P(5, "Diretor", 1, 3, "Carla Mendes", 1, 10.0),  # os três papéis do projeto 8
            P(6, "Supervisor", 1, 4, "Diego Alves", 1, 20.0),
            P(7, "Membro", 1, 7, "Gabriela Nunes", 1, 40.0),
        ]
        assert_linhas(self, por_papel(limite=1), esperado)

    def test_inscricao_cancelada_e_desistencia_nao_contam(self):
        # Carla cancelou o evento 2 e a AEX 9; Kaique desistiu do evento 3 e da AEX 9; Igor desistiu da AEX 10.
        por_pessoa = {x.nome: x.participacoes for x in por_papel(id_papel=1, limite=100)}
        self.assertEqual(
            por_pessoa,
            {"Ana Souza": 6, "Carla Mendes": 4, "Diego Alves": 4, "Bruno Lima": 3, "Gabriela Nunes": 3,
             "Igor Teixeira": 3, "Julia Ramos": 3, "Kaique Dias": 1},
        )
        # Sem os cancelamentos e as desistências, Carla teria 6 (e não 4), Kaique 3 e Igor 4.

    def test_validacao_dos_parametros(self):
        PapelParams()
        for invalido in (dict(limite=0), dict(limite=101), dict(ordem="topo"), dict(id_papel=0),
                         dict(de=date(2026, 2, 1), ate=date(2026, 1, 1))):
            with self.subTest(invalido), self.assertRaises(ValidationError):
                PapelParams(**invalido)
        self.assertEqual((PapelParams().ordem, PapelParams().limite), (MAIS, 5))

    def test_exemplo_json_em_dia(self):
        params = PapelParams(**ANO_2026)
        conferir_exemplo("rc04_atuacao_por_papel", params, por_papel(**params.model_dump()))


class TestPorCargo(unittest.TestCase):
    def test_marketing_no_ano_com_troca_de_diretor(self):
        # 2026 tem 365 dias. Diretor: Bruno até 31/03 (90 dias) e Ana de 01/04 a 31/12 (275 dias).
        # Supervisor é o inverso. Elisa é Membro o ano todo.
        esperado = [
            C(1, "Marketing", 1, "Diretor", 1, 1, "Ana Souza", 275),
            C(1, "Marketing", 1, "Diretor", 2, 2, "Bruno Lima", 90),
            C(1, "Marketing", 2, "Supervisor", 1, 2, "Bruno Lima", 275),
            C(1, "Marketing", 2, "Supervisor", 2, 1, "Ana Souza", 90),
            C(1, "Marketing", 3, "Membro", 1, 5, "Elisa Prado", 365),
        ]
        assert_linhas(self, por_cargo(id_setor=1, **ANO_2026), esperado)

    def test_menos_atuante_primeiro(self):
        # Fabio saiu em 28/02: 31 + 28 = 59 dias em 2026. Diego fica o ano todo.
        esperado = [
            C(2, "Projetos", 2, "Supervisor", 1, 6, "Fabio Rocha", 59),
            C(2, "Projetos", 2, "Supervisor", 2, 4, "Diego Alves", 365),
        ]
        assert_linhas(self, por_cargo(id_setor=2, id_cargo=2, ordem=MENOS, **ANO_2026), esperado)

    def test_periodo_curto_exclui_quem_nao_ocupava_o_cargo(self):
        # De 01/04 a 10/04: só Ana é Diretora; o mandato de Bruno terminou em 31/03.
        esperado = [C(1, "Marketing", 1, "Diretor", 1, 1, "Ana Souza", 10)]
        assert_linhas(self, por_cargo(id_setor=1, id_cargo=1, de=date(2026, 4, 1), ate=date(2026, 4, 10)), esperado)

    def test_quem_saiu_antes_do_periodo_nao_aparece(self):
        # Fabio deixou o cargo em 28/02: de 01/03 a 31/12 sobra o Diego (306 dias).
        esperado = [C(2, "Projetos", 2, "Supervisor", 1, 4, "Diego Alves", 306)]
        assert_linhas(self, por_cargo(id_setor=2, id_cargo=2, de=date(2026, 3, 1), ate=date(2026, 12, 31)), esperado)

    def test_sem_de_conta_desde_o_inicio_do_cargo(self):
        # Até 30/04/2026: Bruno de 01/03/2025 a 31/03/2026 (396 dias) e Ana de 01/04 a 30/04 (30 dias).
        esperado = [
            C(1, "Marketing", 1, "Diretor", 1, 2, "Bruno Lima", 396),
            C(1, "Marketing", 1, "Diretor", 2, 1, "Ana Souza", 30),
        ]
        assert_linhas(self, por_cargo(id_setor=1, id_cargo=1, ate=date(2026, 4, 30)), esperado)

    def test_cargo_aberto_sem_ate_conta_ate_hoje(self):
        hoje = Banco.conexao().execute("SELECT CURRENT_DATE").fetchone()[0]
        linhas = por_cargo(id_setor=2, id_cargo=1, de=date(2026, 1, 1))  # Carla, Diretora de Projetos
        self.assertEqual([x.nome for x in linhas], ["Carla Mendes"])
        self.assertEqual(linhas[0].dias_no_cargo, (hoje - date(2026, 1, 1)).days + 1)

    def test_limite_por_setor_e_cargo(self):
        esperado = [
            C(1, "Marketing", 1, "Diretor", 1, 1, "Ana Souza", 275),
            C(1, "Marketing", 2, "Supervisor", 1, 2, "Bruno Lima", 275),
            C(1, "Marketing", 3, "Membro", 1, 5, "Elisa Prado", 365),
        ]
        assert_linhas(self, por_cargo(id_setor=1, limite=1, **ANO_2026), esperado)

    def test_validacao_dos_parametros(self):
        CargoParams()
        for invalido in (dict(limite=0), dict(limite=101), dict(ordem="topo"), dict(id_setor=0),
                         dict(id_cargo=0), dict(de=date(2026, 2, 1), ate=date(2026, 1, 1))):
            with self.subTest(invalido), self.assertRaises(ValidationError):
                CargoParams(**invalido)

    def test_exemplo_json_em_dia(self):
        params = CargoParams(**ANO_2026)
        conferir_exemplo("rc04_atuacao_por_cargo", params, por_cargo(**params.model_dump()))


if __name__ == "__main__":
    unittest.main()
