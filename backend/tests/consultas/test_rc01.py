"""RC01: histórico de participação de uma pessoa (backend/db/queries/rc01_historico_pessoa.sql).

O histórico traz todas as participações da pessoa, inclusive as canceladas e as desistências (a
coluna status diz qual é), da atividade mais recente para a mais antiga.
"""
import unittest
from datetime import date

from app.models.atividades import StatusAtividade, SubtipoAtividade
from app.models.consultas import RC01HistoricoPessoaLinha as Linha
from app.models.consultas import RC01HistoricoPessoaParams as Params
from app.models.participacoes import StatusParticipacao
from pydantic import ValidationError

from tests.consultas.base import assert_linhas, conferir_exemplo, executar

SQL = "rc01_historico_pessoa"
EVENTO, REUNIAO = SubtipoAtividade.EVENTO, SubtipoAtividade.REUNIAO
CONCLUIDO, CANCELADO, DESISTENTE = (
    StatusParticipacao.CONCLUIDO, StatusParticipacao.CANCELADO, StatusParticipacao.DESISTENTE,
)


def rodar(conn=None, **params) -> list[Linha]:
    return executar(SQL, Params(**params), Linha, conn)


def L(id_part, id_ativ, ativ, subtipo, ini, fim, id_papel, papel, status, inscricao,  # noqa: N802
      presente, horas, freq, concluiu):
    return Linha(
        id_participacao=id_part, id_atividade=id_ativ, atividade=ativ, subtipo=subtipo,
        data_inicio=ini, data_fim=fim, status_atividade=StatusAtividade.CONCLUIDA, id_papel=id_papel,
        papel=papel, status=status, data_inscricao=inscricao, presente=presente, horas=horas,
        frequencia=freq, concluiu=concluiu,
    )


# Ana (1): 7 participações, da atividade mais recente para a mais antiga.
ANA_HACKATHON = L(201, 3, "Hackathon Hype", EVENTO, date(2026, 9, 12), date(2026, 9, 13), 1, "Participante",
                  CONCLUIDO, date(2026, 9, 1), True, 8.0, 100.0, True)
ANA_AEX = L(111, 10, "Estatística para Ciência de Dados 2026.2", SubtipoAtividade.OFERECIMENTO_AEX,
            date(2026, 9, 7), date(2026, 11, 16), 1, "Participante", CONCLUIDO, date(2026, 8, 21),
            True, 40.0, 100.0, True)
ANA_PALESTRA = L(6, 2, "Palestra de Ciência de Dados", EVENTO, date(2026, 5, 20), date(2026, 5, 20), 1,
                 "Participante", CONCLUIDO, date(2026, 5, 10), True, 2.0, 100.0, True)
ANA_REUNIAO_MKT = L(208, 6, "Reunião de Marketing", REUNIAO, date(2026, 4, 8), date(2026, 4, 8), 1,
                    "Participante", CONCLUIDO, date(2026, 4, 8), True, 1.5, 100.0, None)
ANA_WORKSHOP = L(1, 1, "Workshop de Machine Learning", EVENTO, date(2026, 3, 14), date(2026, 3, 14), 1,
                 "Participante", CONCLUIDO, date(2026, 3, 1), True, 4.0, 100.0, True)
ANA_REUNIAO_GERAL = L(10, 5, "Reunião Geral de Março", REUNIAO, date(2026, 3, 2), date(2026, 3, 2), 1,
                      "Participante", CONCLUIDO, date(2026, 3, 2), True, 1.0, 100.0, None)
ANA_CAMPANHA = L(211, 7, "Campanha de divulgação do Workshop", SubtipoAtividade.ATIVIDADE_SETOR,
                 date(2026, 2, 20), date(2026, 3, 13), 3, "Organizador", CONCLUIDO, date(2026, 2, 20),
                 True, 10.0, 100.0, True)
ANA = [ANA_HACKATHON, ANA_AEX, ANA_PALESTRA, ANA_REUNIAO_MKT, ANA_WORKSHOP, ANA_REUNIAO_GERAL, ANA_CAMPANHA]


def ids(linhas) -> list[int]:
    return [x.id_participacao for x in linhas]


class TestRC01(unittest.TestCase):
    def test_historico_completo_do_mais_recente_ao_mais_antigo(self):
        assert_linhas(self, rodar(id_pessoa=1), ANA)

    def test_filtro_por_tipo_de_atividade(self):
        assert_linhas(self, rodar(id_pessoa=1, subtipo=EVENTO), [ANA_HACKATHON, ANA_PALESTRA, ANA_WORKSHOP])
        assert_linhas(self, rodar(id_pessoa=1, subtipo=REUNIAO), [ANA_REUNIAO_MKT, ANA_REUNIAO_GERAL])
        self.assertEqual(rodar(id_pessoa=1, subtipo=SubtipoAtividade.PROJETO), [])

    def test_filtro_por_papel(self):
        assert_linhas(self, rodar(id_pessoa=1, id_papel=3), [ANA_CAMPANHA])  # Organizador
        # Participante: tudo menos a campanha, inclusive o curso de AEX que ela assistiu.
        self.assertEqual(ids(rodar(id_pessoa=1, id_papel=1)), [201, 111, 6, 208, 1, 10])
        self.assertEqual(rodar(id_pessoa=1, id_papel=2), [])  # a Ana não é equipe de AEX
        # O Diego é equipe (ParticipanteAEX) no oferecimento 9, além de assistir a ele como Participante.
        self.assertEqual([(x.id_atividade, x.papel) for x in rodar(id_pessoa=4, subtipo=SubtipoAtividade.OFERECIMENTO_AEX)],
                         [(9, "Participante"), (9, "ParticipanteAEX")])

    def test_periodo_cruza_o_intervalo_da_atividade(self):
        # Em março: o workshop (14/03), a reunião geral (02/03) e a campanha (20/02 a 13/03).
        em_marco = rodar(id_pessoa=1, de=date(2026, 3, 1), ate=date(2026, 3, 31))
        assert_linhas(self, em_marco, [ANA_WORKSHOP, ANA_REUNIAO_GERAL, ANA_CAMPANHA])
        # 14/03 isolado pega só o workshop: a campanha acabou em 13/03.
        assert_linhas(self, rodar(id_pessoa=1, de=date(2026, 3, 14), ate=date(2026, 3, 14)), [ANA_WORKSHOP])
        # Só "de": do workshop em diante, sem a reunião geral e a campanha.
        assert_linhas(
            self, rodar(id_pessoa=1, de=date(2026, 3, 14)),
            [ANA_HACKATHON, ANA_AEX, ANA_PALESTRA, ANA_REUNIAO_MKT, ANA_WORKSHOP],
        )

    def test_filtros_combinados(self):
        assert_linhas(self, rodar(id_pessoa=1, subtipo=EVENTO, id_papel=1, ate=date(2026, 5, 31)), [ANA_PALESTRA, ANA_WORKSHOP])

    def test_paginacao(self):
        self.assertEqual(ids(rodar(id_pessoa=1, limit=3)), [201, 111, 6])
        self.assertEqual(ids(rodar(id_pessoa=1, limit=3, offset=3)), [208, 1, 10])
        self.assertEqual(ids(rodar(id_pessoa=1, limit=3, offset=6)), [211])
        self.assertEqual(rodar(id_pessoa=1, offset=7), [])

    def test_historico_traz_cancelada_e_desistencia(self):
        # Carla cancelou a palestra (9) e a AEX (106).
        carla = rodar(id_pessoa=3)
        self.assertEqual(ids(carla), [204, 9, 213, 106, 3, 12, 301])  # 301 é o projeto, o mais antigo (01/03)
        self.assertEqual([x.status for x in carla if x.status == CANCELADO], [CANCELADO, CANCELADO])
        # Igor (externo) desistiu da AEX 10.
        igor = rodar(id_pessoa=9)
        self.assertEqual(ids(igor), [206, 112, 101, 4])
        self.assertEqual(next(x for x in igor if x.id_participacao == 112).status, DESISTENTE)

    def test_dois_papeis_na_mesma_atividade_sao_duas_linhas(self):
        # Bruno organizou e foi palestrante no Hackathon; o desempate é o id da participação.
        bruno = rodar(id_pessoa=2)
        self.assertEqual(ids(bruno), [202, 203, 209, 104, 2, 11])
        self.assertEqual([(x.id_atividade, x.papel) for x in bruno[:2]], [(3, "Organizador"), (3, "Palestrante")])
        self.assertEqual(ids(rodar(id_pessoa=2, id_papel=3)), [202, 2])

    def test_projeto_cada_um_com_o_papel_da_sua_funcao(self):
        # Equipe do projeto 8: a Carla (Diretora de Projetos) planeja, o Diego supervisiona e a Gabriela faz.
        projeto = SubtipoAtividade.PROJETO
        esperado_carla = L(301, 8, "Projeto de Previsão de Evasão", projeto, date(2026, 3, 1), date(2026, 8, 31),
                           5, "Diretor", CONCLUIDO, date(2026, 2, 25), True, 10.0, 100.0, True)
        assert_linhas(self, rodar(id_pessoa=3, subtipo=projeto), [esperado_carla])
        self.assertEqual([(x.id_participacao, x.papel) for x in rodar(id_pessoa=4, subtipo=projeto)], [(302, "Supervisor")])
        self.assertEqual([(x.id_participacao, x.papel) for x in rodar(id_pessoa=7, subtipo=projeto)], [(303, "Membro")])
        # Quem não está na equipe não tem projeto no histórico.
        self.assertEqual(rodar(id_pessoa=1, subtipo=projeto), [])
        self.assertEqual(ids(rodar(id_pessoa=3, id_papel=5)), [301])  # o papel Diretor só existe no projeto

    def test_pessoa_sem_participacao_ou_inexistente(self):
        self.assertEqual(rodar(id_pessoa=5), [])  # Elisa
        self.assertEqual(rodar(id_pessoa=999), [])

    def test_validacao_dos_parametros(self):
        Params(id_pessoa=1)
        for invalido in (
            dict(), dict(id_pessoa=0), dict(id_pessoa=1, limit=0), dict(id_pessoa=1, limit=201),
            dict(id_pessoa=1, offset=-1), dict(id_pessoa=1, id_papel=0), dict(id_pessoa=1, subtipo="OUTRO"),
            dict(id_pessoa=1, de=date(2026, 2, 1), ate=date(2026, 1, 1)),
        ):
            with self.subTest(invalido), self.assertRaises(ValidationError):
                Params(**invalido)
        self.assertEqual((Params(id_pessoa=1).limit, Params(id_pessoa=1).offset), (50, 0))

    def test_exemplo_json_em_dia(self):
        params = Params(id_pessoa=1)
        conferir_exemplo("rc01_historico_pessoa", params, rodar(**params.model_dump()))


if __name__ == "__main__":
    unittest.main()
