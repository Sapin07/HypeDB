"""RC05: eventos do mais recente ao menos recente e seus participantes
(rc05_eventos_recentes.sql e rc05_participantes_evento.sql).

Eventos do fixture: 4 Meetup (planejado, sem ninguém), 3 Hackathon, 2 Palestra, 1 Workshop.
"""
import unittest
from datetime import date

from app.models.atividades import StatusAtividade
from app.models.consultas import CategoriaPessoa
from app.models.consultas import RC05EventosRecentesLinha as EventoLinha
from app.models.consultas import RC05EventosRecentesParams as EventoParams
from app.models.consultas import RC05ParticipantesEventoLinha as PessoaLinha
from app.models.consultas import RC05ParticipantesEventoParams as PessoaParams
from app.models.participacoes import StatusParticipacao
from pydantic import ValidationError

from tests.consultas.base import assert_linhas, conferir_exemplo, executar

MEMBRO, COLAB = CategoriaPessoa.MEMBRO, CategoriaPessoa.COLABORADOR
AMBOS, EXTERNO = CategoriaPessoa.MEMBRO_E_COLABORADOR, CategoriaPessoa.EXTERNO
CONCLUIDO = StatusParticipacao.CONCLUIDO


def eventos(conn=None, **params) -> list[EventoLinha]:
    return executar("rc05_eventos_recentes", EventoParams(**params), EventoLinha, conn)


def participantes(conn=None, **params) -> list[PessoaLinha]:
    return executar("rc05_participantes_evento", PessoaParams(**params), PessoaLinha, conn)


def E(id_ativ, nome, tipo, cap, ini, fim, status, part, membros, colabs, externos):  # noqa: N802
    return EventoLinha(
        id_atividade=id_ativ, nome=nome, tipo_evento=tipo, capacidade=cap, data_inicio=ini, data_fim=fim,
        status=status, participantes=part, membros=membros, colaboradores=colabs, externos=externos,
    )


def P(id_pessoa, nome, categoria, id_papel, papel, status, presente, horas, freq, concluiu):  # noqa: N802
    return PessoaLinha(
        id_pessoa=id_pessoa, nome=nome, email=f"{nome.split()[0].lower()}@exemplo.test", categoria=categoria,
        id_papel=id_papel, papel=papel, status=status, presente=presente, horas=horas, frequencia=freq,
        concluiu=concluiu,
    )


MEETUP = E(4, "Meetup de IA", "meetup", 80, date(2026, 12, 5), None, StatusAtividade.PLANEJADA, 0, 0, 0, 0)
# Hackathon: Ana, Bruno (duas linhas, uma pessoa), Carla, Diego (confirmado) e Igor; Kaique desistiu.
HACKATHON = E(3, "Hackathon Hype", "hackathon", 40, date(2026, 9, 12), date(2026, 9, 13),
              StatusAtividade.CONCLUIDA, 5, 4, 0, 1)
# Palestra: Ana, Gabriela (membro e colaboradora) e Julia (externa); Carla cancelou.
PALESTRA = E(2, "Palestra de Ciência de Dados", "palestra", 100, date(2026, 5, 20), date(2026, 5, 20),
             StatusAtividade.CONCLUIDA, 3, 2, 1, 1)
# Workshop: Ana, Bruno, Carla (membros), Helena (colaboradora) e Igor (externo).
WORKSHOP = E(1, "Workshop de Machine Learning", "workshop", 60, date(2026, 3, 14), date(2026, 3, 14),
             StatusAtividade.CONCLUIDA, 5, 3, 1, 1)


class TestEventosRecentes(unittest.TestCase):
    def test_do_mais_recente_ao_menos_recente(self):
        assert_linhas(self, eventos(), [MEETUP, HACKATHON, PALESTRA, WORKSHOP])

    def test_so_eventos(self):
        # Reuniões, campanha, projeto e AEX são atividades, mas não eventos.
        self.assertEqual({x.id_atividade for x in eventos()}, {1, 2, 3, 4})

    def test_quem_e_membro_e_colaborador_conta_nos_dois(self):
        # Palestra: 3 pessoas, mas 2 membros + 1 colaboradora + 1 externa = 4, porque a Gabriela está em dois.
        palestra = next(x for x in eventos() if x.id_atividade == 2)
        self.assertEqual(palestra.participantes, 3)
        self.assertEqual(palestra.membros + palestra.colaboradores + palestra.externos, 4)

    def test_pessoa_com_dois_papeis_conta_uma_vez_e_cancelada_nao_conta(self):
        hackathon = next(x for x in eventos() if x.id_atividade == 3)
        self.assertEqual(hackathon.participantes, 5)  # Bruno tem duas linhas; Kaique desistiu
        palestra = next(x for x in eventos() if x.id_atividade == 2)
        self.assertEqual(palestra.membros, 2)  # Carla cancelou e não conta como membro

    def test_filtros_de_status_e_periodo(self):
        assert_linhas(self, eventos(status=StatusAtividade.PLANEJADA), [MEETUP])
        assert_linhas(self, eventos(status=StatusAtividade.CONCLUIDA), [HACKATHON, PALESTRA, WORKSHOP])
        assert_linhas(self, eventos(de=date(2026, 4, 1), ate=date(2026, 9, 30)), [HACKATHON, PALESTRA])
        self.assertEqual(eventos(status=StatusAtividade.CANCELADA), [])
        # O Hackathon vai até 13/09: um período que começa em 13/09 ainda o cruza.
        self.assertEqual([x.id_atividade for x in eventos(de=date(2026, 9, 13), ate=date(2026, 9, 20))], [3])

    def test_paginacao(self):
        self.assertEqual([x.id_atividade for x in eventos(limit=2)], [4, 3])
        self.assertEqual([x.id_atividade for x in eventos(limit=2, offset=2)], [2, 1])
        self.assertEqual(eventos(offset=4), [])

    def test_validacao_dos_parametros(self):
        EventoParams()
        for invalido in (dict(limit=0), dict(limit=101), dict(offset=-1), dict(status="aberta"),
                         dict(de=date(2026, 2, 1), ate=date(2026, 1, 1))):
            with self.subTest(invalido), self.assertRaises(ValidationError):
                EventoParams(**invalido)
        self.assertEqual((EventoParams().limit, EventoParams().offset), (20, 0))

    def test_exemplo_json_em_dia(self):
        conferir_exemplo("rc05_eventos_recentes", EventoParams(), eventos())


class TestParticipantesEvento(unittest.TestCase):
    def test_workshop_com_externo_e_colaboradora(self):
        # Ordem alfabética pelo nome.
        esperado = [
            P(1, "Ana Souza", MEMBRO, 1, "Participante", CONCLUIDO, True, 4.0, 100.0, True),
            P(2, "Bruno Lima", MEMBRO, 3, "Organizador", CONCLUIDO, True, 6.0, 100.0, True),
            P(3, "Carla Mendes", MEMBRO, 1, "Participante", CONCLUIDO, True, 4.0, 100.0, True),
            P(8, "Helena Costa", COLAB, 4, "Palestrante", CONCLUIDO, True, 3.0, 100.0, True),
            P(9, "Igor Teixeira", EXTERNO, 1, "Participante", CONCLUIDO, True, 4.0, 100.0, True),
        ]
        assert_linhas(self, participantes(id_atividade=1), esperado)

    def test_palestra_traz_cancelada_e_membro_colaborador(self):
        esperado = [
            P(1, "Ana Souza", MEMBRO, 1, "Participante", CONCLUIDO, True, 2.0, 100.0, True),
            P(3, "Carla Mendes", MEMBRO, 1, "Participante", StatusParticipacao.CANCELADO, False, 0.0, 0.0, False),
            P(7, "Gabriela Nunes", AMBOS, 4, "Palestrante", CONCLUIDO, True, 2.0, 100.0, True),
            P(10, "Julia Ramos", EXTERNO, 1, "Participante", CONCLUIDO, True, 2.0, 100.0, True),
        ]
        assert_linhas(self, participantes(id_atividade=2), esperado)

    def test_hackathon_com_todos_os_status_e_dois_papeis(self):
        linhas = participantes(id_atividade=3)
        self.assertEqual(
            [(x.nome.split()[0], x.papel, x.status.value) for x in linhas],
            [("Ana", "Participante", "concluido"), ("Bruno", "Organizador", "concluido"),
             ("Bruno", "Palestrante", "concluido"), ("Carla", "Participante", "concluido"),
             ("Diego", "Participante", "confirmado"), ("Igor", "Participante", "concluido"),
             ("Kaique", "Participante", "desistente")],
        )
        diego = next(x for x in linhas if x.nome.startswith("Diego"))
        self.assertEqual((diego.presente, diego.horas, diego.frequencia, diego.concluiu), (False, 0.0, 0.0, None))
        igor = next(x for x in linhas if x.nome.startswith("Igor"))
        self.assertEqual((igor.horas, igor.frequencia), (6.0, 75.0))

    def test_paginacao(self):
        todos = [x.nome for x in participantes(id_atividade=3)]
        self.assertEqual([x.nome for x in participantes(id_atividade=3, limit=2, offset=1)], todos[1:3])
        self.assertEqual(participantes(id_atividade=3, offset=7), [])

    def test_atividade_que_nao_e_evento_ou_inexistente_devolve_lista_vazia(self):
        self.assertEqual(participantes(id_atividade=5), [])  # reunião geral, com participantes
        self.assertEqual(participantes(id_atividade=9), [])  # oferecimento de AEX, com participantes
        self.assertEqual(participantes(id_atividade=4), [])  # evento sem ninguém
        self.assertEqual(participantes(id_atividade=999), [])

    def test_validacao_dos_parametros(self):
        PessoaParams(id_atividade=1)
        for invalido in (dict(), dict(id_atividade=0), dict(id_atividade=1, limit=0),
                         dict(id_atividade=1, limit=501), dict(id_atividade=1, offset=-1)):
            with self.subTest(invalido), self.assertRaises(ValidationError):
                PessoaParams(**invalido)
        self.assertEqual(PessoaParams(id_atividade=1).limit, 100)

    def test_exemplo_json_em_dia(self):
        params = PessoaParams(id_atividade=2)
        conferir_exemplo("rc05_participantes_evento", params, participantes(**params.model_dump()))


if __name__ == "__main__":
    unittest.main()
