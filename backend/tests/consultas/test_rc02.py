"""RC02: os X que mais participaram (backend/db/queries/rc02_top_participacao.sql).

Participação válida = status diferente de cancelado e desistente. "Participações" conta atividades
distintas; "presenças" conta as atividades distintas com presente verdadeiro; "horas" soma todas as
linhas. Os números esperados vêm das participações do fixture (blocos base, RC09 e RC02/RC04).
"""
import unittest
from datetime import date

from app.models.atividades import SubtipoAtividade
from app.models.consultas import MetricaRanking
from app.models.consultas import RC02TopParticipacaoLinha as Linha
from app.models.consultas import RC02TopParticipacaoParams as Params
from pydantic import ValidationError

from tests.consultas.base import assert_linhas, conferir_exemplo, executar

SQL = "rc02_top_participacao"
EVENTO, REUNIAO = SubtipoAtividade.EVENTO, SubtipoAtividade.REUNIAO
HORAS, PRESENCAS = MetricaRanking.HORAS, MetricaRanking.PRESENCAS


def rodar(conn=None, **params) -> list[Linha]:
    return executar(SQL, Params(**params), Linha, conn)


def L(posicao, id_pessoa, nome, valor, participacoes, presencas, horas):  # noqa: N802
    return Linha(
        posicao=posicao, id_pessoa=id_pessoa, nome=nome, valor=valor,
        participacoes=participacoes, presencas=presencas, horas=horas,
    )


def resumo(linhas) -> list[tuple]:
    return [(x.posicao, x.nome, x.valor) for x in linhas]


class TestRC02(unittest.TestCase):
    def test_uma_atividade_por_horas_com_empate(self):
        # Hackathon (3): Bruno tem duas linhas (organizador 8h e palestrante 1h) e conta 9h numa participação.
        # Diego está confirmado mas ausente (0h); Kaique desistiu e fica de fora.
        esperado = [
            L(1, 2, "Bruno Lima", 9.0, 1, 1, 9.0),
            L(2, 1, "Ana Souza", 8.0, 1, 1, 8.0),
            L(2, 3, "Carla Mendes", 8.0, 1, 1, 8.0),  # empata com a Ana e desempata pelo nome
            L(4, 9, "Igor Teixeira", 6.0, 1, 1, 6.0),  # a posição pula o empate: 1, 2, 2, 4
            L(5, 4, "Diego Alves", 0.0, 1, 0, 0.0),
        ]
        assert_linhas(self, rodar(id_atividade=3, metrica=HORAS), esperado)

    def test_tipo_de_atividade_por_participacoes(self):
        # Eventos 1, 2 e 3 (o 4 é futuro e não tem ninguém). Carla cancelou o evento 2.
        esperado = [
            L(1, 1, "Ana Souza", 3.0, 3, 3, 14.0),
            L(2, 2, "Bruno Lima", 2.0, 2, 2, 15.0),
            L(2, 3, "Carla Mendes", 2.0, 2, 2, 12.0),
            L(2, 9, "Igor Teixeira", 2.0, 2, 2, 10.0),
            L(5, 4, "Diego Alves", 1.0, 1, 0, 0.0),
            L(5, 7, "Gabriela Nunes", 1.0, 1, 1, 2.0),
            L(5, 8, "Helena Costa", 1.0, 1, 1, 3.0),  # colaboradora
            L(5, 10, "Julia Ramos", 1.0, 1, 1, 2.0),  # externa
        ]
        assert_linhas(self, rodar(subtipo=EVENTO), esperado)

    def test_metricas_presencas_e_horas(self):
        # Diego participou do evento 3 mas esteve ausente: tem participação, não tem presença.
        self.assertEqual(
            resumo(rodar(subtipo=EVENTO, metrica=PRESENCAS)),
            [(1, "Ana Souza", 3.0), (2, "Bruno Lima", 2.0), (2, "Carla Mendes", 2.0), (2, "Igor Teixeira", 2.0),
             (5, "Gabriela Nunes", 1.0), (5, "Helena Costa", 1.0), (5, "Julia Ramos", 1.0), (8, "Diego Alves", 0.0)],
        )
        self.assertEqual(
            resumo(rodar(subtipo=EVENTO, metrica=HORAS)),
            [(1, "Bruno Lima", 15.0), (2, "Ana Souza", 14.0), (3, "Carla Mendes", 12.0), (4, "Igor Teixeira", 10.0),
             (5, "Helena Costa", 3.0), (6, "Gabriela Nunes", 2.0), (6, "Julia Ramos", 2.0), (8, "Diego Alves", 0.0)],
        )

    def test_limite_corta_linhas_mesmo_dentro_de_um_empate(self):
        # Bruno, Carla e Igor empatam na posição 2; com limite 3 sobram Ana, Bruno e Carla (ordem do nome).
        self.assertEqual(
            resumo(rodar(subtipo=EVENTO, limite=3)),
            [(1, "Ana Souza", 3.0), (2, "Bruno Lima", 2.0), (2, "Carla Mendes", 2.0)],
        )

    def test_setor_vale_para_reuniao_e_atividade_de_setor(self):
        # Marketing (1): Reunião de Marketing (6) e Campanha (7). A Reunião Geral (5) não tem setor.
        esperado = [
            L(1, 1, "Ana Souza", 2.0, 2, 2, 11.5),  # 1,5h na reunião e 10h na campanha
            L(1, 7, "Gabriela Nunes", 2.0, 2, 2, 6.5),
            L(3, 2, "Bruno Lima", 1.0, 1, 1, 1.5),
        ]
        assert_linhas(self, rodar(id_setor=1), esperado)
        self.assertEqual(
            resumo(rodar(id_setor=1, metrica=HORAS)),
            [(1, "Ana Souza", 11.5), (2, "Gabriela Nunes", 6.5), (3, "Bruno Lima", 1.5)],
        )
        # Projetos (2): só a Reunião de Projetos (12)
        esperado = [
            L(1, 3, "Carla Mendes", 1.0, 1, 1, 1.0),
            L(1, 4, "Diego Alves", 1.0, 1, 1, 1.0),
            L(1, 7, "Gabriela Nunes", 1.0, 1, 1, 1.0),
        ]
        assert_linhas(self, rodar(id_setor=2), esperado)

    def test_projeto_equipe_ordenada_pelas_horas(self):
        # Equipe do projeto 8: Carla (Diretor, 10h), Diego (Supervisor, 20h) e Gabriela (Membro, 40h). O papel
        # não pesa no ranking: os três têm 1 participação e 1 presença, e as horas decidem a ordem.
        projeto = SubtipoAtividade.PROJETO
        esperado = [
            L(1, 7, "Gabriela Nunes", 40.0, 1, 1, 40.0),
            L(2, 4, "Diego Alves", 20.0, 1, 1, 20.0),
            L(3, 3, "Carla Mendes", 10.0, 1, 1, 10.0),
        ]
        assert_linhas(self, rodar(subtipo=projeto, metrica=HORAS), esperado)
        assert_linhas(self, rodar(id_atividade=8, metrica=HORAS), esperado)
        # Por participações os três empatam na posição 1 e o nome desempata.
        self.assertEqual(
            resumo(rodar(subtipo=projeto)),
            [(1, "Carla Mendes", 1.0), (1, "Diego Alves", 1.0), (1, "Gabriela Nunes", 1.0)],
        )

    def test_filtros_sem_correspondencia_devolvem_lista_vazia(self):
        self.assertEqual(rodar(id_setor=2, subtipo=EVENTO), [])  # o setor Projetos não tem eventos
        self.assertEqual(rodar(id_atividade=4), [])  # evento futuro, sem participantes
        self.assertEqual(rodar(id_setor=999), [])

    def test_periodo_cruza_o_intervalo_da_atividade(self):
        # Reuniões de março: só a Reunião Geral (5). Diego está inscrito, mas ausente.
        self.assertEqual(
            resumo(rodar(subtipo=REUNIAO, de=date(2026, 3, 1), ate=date(2026, 3, 31), metrica=PRESENCAS)),
            [(1, "Ana Souza", 1.0), (1, "Bruno Lima", 1.0), (1, "Carla Mendes", 1.0), (4, "Diego Alves", 0.0)],
        )
        # O Hackathon vai de 12 a 13/09: um período que começa em 13/09 ainda o cruza; em 14/09 não.
        cruza = rodar(subtipo=EVENTO, de=date(2026, 9, 13), ate=date(2026, 9, 30))
        self.assertEqual([x.nome for x in cruza], ["Ana Souza", "Bruno Lima", "Carla Mendes", "Diego Alves", "Igor Teixeira"])
        self.assertEqual(rodar(subtipo=EVENTO, de=date(2026, 9, 14)), [])
        # E um período que termina antes de 12/09 deixa o Hackathon de fora (eventos 1 e 2 apenas).
        antes = rodar(subtipo=EVENTO, ate=date(2026, 9, 11), metrica=HORAS)
        self.assertNotIn("Diego Alves", [x.nome for x in antes])  # Diego só participou do evento 3

    def test_inscricao_cancelada_e_desistencia_nao_contam(self):
        # Palestra (2): Carla cancelou. Hackathon (3): Kaique desistiu.
        self.assertEqual(
            resumo(rodar(id_atividade=2)),
            [(1, "Ana Souza", 1.0), (1, "Gabriela Nunes", 1.0), (1, "Julia Ramos", 1.0)],
        )
        self.assertNotIn("Kaique Dias", [x.nome for x in rodar(id_atividade=3)])

    def test_quem_nao_tem_participacao_nao_aparece(self):
        # Elisa nunca participou de nada.
        nomes = {x.nome for x in rodar(limite=100)}
        self.assertNotIn("Elisa Prado", nomes)

    def test_validacao_dos_parametros(self):
        Params()  # tudo opcional
        for invalido in (
            dict(limite=0), dict(limite=101), dict(metrica="tempo"), dict(subtipo="OUTRO"),
            dict(id_atividade=0), dict(id_setor=0),
            dict(de=date(2026, 2, 1), ate=date(2026, 1, 1)),
        ):
            with self.subTest(invalido), self.assertRaises(ValidationError):
                Params(**invalido)
        self.assertEqual((Params().metrica, Params().limite), (MetricaRanking.PARTICIPACOES, 10))

    def test_exemplo_json_em_dia(self):
        params = Params(subtipo=EVENTO, de=date(2026, 1, 1), ate=date(2026, 12, 31), limite=5)
        conferir_exemplo("rc02_top_participacao", params, rodar(**params.model_dump()))


if __name__ == "__main__":
    unittest.main()
