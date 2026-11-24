"""RC09: dashboard de impacto da extensão (backend/db/queries/rc09_impacto_aex.sql)."""
import unittest
from datetime import date

from app.models.atividades import StatusAtividade
from app.models.consultas import RC09ImpactoAexLinha as Linha
from app.models.consultas import RC09ImpactoAexParams as Params
from pydantic import ValidationError

from tests.consultas.base import conferir_exemplo, executar, transacao_revertida

SQL = "rc09_impacto_aex"


def rodar(conn=None, **params) -> list[Linha]:
    return executar(SQL, Params(**params), Linha, conn)


# Linhas esperadas, calculadas à mão a partir do fixture (bloco RC09).
OFERECIMENTO_9 = Linha(
    id_atividade=9, nome="Introdução a Python 2026.1", id_ae=1, sigla="IPY",
    nome_ae="Introdução a Python", periodo="2026.1", data_inicio=date(2026, 4, 6),
    data_fim=date(2026, 6, 15), status=StatusAtividade.CONCLUIDA, vagas=30, carga_horaria=40.0,
    # Notas 10 8 7 6 5 4 2 1 (a nona não tem nota): positivas 10, 8, 7; neutras 6, 5; negativas 4, 2, 1.
    # Média = 43 / 8 = 5.375. Percentuais = 3/8, 2/8 e 3/8.
    total_feedbacks=8, nota_media=5.375, pct_positivo=37.5, pct_neutro=25.0, pct_negativo=37.5,
    # Participante (quem assiste): Igor, Julia, Kaique (desistente), Bruno e Diego = 5. Carla cancelou.
    # A palestrante (Gabriela) e a equipe (ParticipanteAEX: Diego e Gabriela) têm outro papel e ficam
    # de fora. Não são membros: Igor, Julia e Kaique. Concluíram: Igor, Julia e Bruno = 3 de 5
    # (o Diego tem uma linha concluída como equipe, que não conta).
    participantes=5, comunidade_atendida=3, concluintes=3, pct_conclusao=60.0,
)
OFERECIMENTO_10 = Linha(
    id_atividade=10, nome="Estatística para Ciência de Dados 2026.2", id_ae=2, sigla="ECD",
    nome_ae="Estatística para Ciência de Dados", periodo="2026.2", data_inicio=date(2026, 9, 7),
    data_fim=date(2026, 11, 16), status=StatusAtividade.CONCLUIDA, vagas=25, carga_horaria=40.0,
    # Sem feedback: contagem 0 e as demais métricas nulas (nada de 0 no lugar de "não há dado").
    total_feedbacks=0, nota_media=None, pct_positivo=None, pct_neutro=None, pct_negativo=None,
    # Inscritos: Julia, Kaique, Ana e Igor (desistente) = 4. Concluíram: Kaique e Ana = 2 de 4.
    participantes=4, comunidade_atendida=3, concluintes=2, pct_conclusao=50.0,
)
OFERECIMENTO_11 = Linha(
    id_atividade=11, nome="Introdução a Python 2026.2", id_ae=1, sigla="IPY",
    nome_ae="Introdução a Python", periodo="2026.2", data_inicio=date(2026, 12, 7),
    data_fim=date(2027, 2, 15), status=StatusAtividade.PLANEJADA, vagas=30, carga_horaria=40.0,
    total_feedbacks=0, nota_media=None, pct_positivo=None, pct_neutro=None, pct_negativo=None,
    participantes=0, comunidade_atendida=0, concluintes=0, pct_conclusao=None,
)


class TestRC09(unittest.TestCase):
    def test_sem_filtros_do_mais_recente_ao_mais_antigo(self):
        self.assertEqual(rodar(), [OFERECIMENTO_11, OFERECIMENTO_10, OFERECIMENTO_9])

    def test_oferecimento_sem_nada_nao_vira_zero(self):
        linha = rodar(id_ae=1, ate=date(2026, 12, 31), de=date(2026, 12, 1))[0]
        self.assertEqual(linha.id_atividade, 11)
        self.assertIsNone(linha.nota_media)
        self.assertIsNone(linha.pct_positivo)
        self.assertIsNone(linha.pct_conclusao)  # denominador zero
        self.assertEqual((linha.total_feedbacks, linha.participantes), (0, 0))

    def test_corte_exato_de_cada_faixa(self):
        # O oferecimento 11 não tem feedback: um único feedback de cada vez isola a faixa.
        esperado = {
            10: "pct_positivo", 7: "pct_positivo",
            6: "pct_neutro", 5: "pct_neutro",
            4: "pct_negativo", 0: "pct_negativo",
        }
        for nota, campo in esperado.items():
            with self.subTest(nota=nota), transacao_revertida() as c:
                c.execute("INSERT INTO feedback (id_atividade, nota) VALUES (11, %s)", (nota,))
                linha = rodar(c, de=date(2026, 12, 1), ate=date(2026, 12, 31))[0]
                self.assertEqual(linha.total_feedbacks, 1)
                self.assertEqual(linha.nota_media, float(nota))
                for faixa in ("pct_positivo", "pct_neutro", "pct_negativo"):
                    self.assertEqual(getattr(linha, faixa), 100.0 if faixa == campo else 0.0)

    def test_feedback_sem_nota_nao_entra_nas_contas(self):
        # O feedback 9 do oferecimento 9 não tem nota: total 8, e não 9.
        self.assertEqual(rodar(id_ae=1, ate=date(2026, 6, 30))[0].total_feedbacks, 8)

    def test_filtro_de_periodo_pelo_intervalo_do_oferecimento(self):
        casos = {
            "dentro do oferecimento 9": (dict(de=date(2026, 6, 1), ate=date(2026, 6, 30)), [OFERECIMENTO_9]),
            "entre o 9 e o 10": (dict(de=date(2026, 7, 1), ate=date(2026, 8, 31)), []),
            "só de: 10 e 11": (dict(de=date(2026, 11, 1)), [OFERECIMENTO_11, OFERECIMENTO_10]),
            "só ate no primeiro dia do 9": (dict(ate=date(2026, 4, 6)), [OFERECIMENTO_9]),
            "de no último dia do 9": (dict(de=date(2026, 6, 15), ate=date(2026, 6, 20)), [OFERECIMENTO_9]),
            "de um dia depois do fim do 9": (dict(de=date(2026, 6, 16), ate=date(2026, 6, 30)), []),
        }
        for nome, (params, esperado) in casos.items():
            with self.subTest(nome):
                self.assertEqual(rodar(**params), esperado)

    def test_periodo_filtra_oferecimentos_mas_nao_os_feedbacks(self):
        # Os feedbacks do oferecimento 9 são de 16 a 20/06, depois do fim do período pedido.
        linha = rodar(de=date(2026, 4, 1), ate=date(2026, 6, 15))[0]
        self.assertEqual((linha.id_atividade, linha.total_feedbacks), (9, 8))

    def test_filtro_por_atividade_de_extensao(self):
        self.assertEqual(rodar(id_ae=1), [OFERECIMENTO_11, OFERECIMENTO_9])
        self.assertEqual(rodar(id_ae=2), [OFERECIMENTO_10])
        self.assertEqual(rodar(id_ae=999), [])

    def test_participante_e_identificado_pelo_nome_do_papel(self):
        # Maiúsculas e espaços nas pontas não importam: "  PARTICIPANTE " continua sendo quem assiste à AEX.
        with transacao_revertida() as c:
            c.execute("UPDATE papel SET nome = '  PARTICIPANTE ' WHERE id_papel = 1")
            self.assertEqual(rodar(c), [OFERECIMENTO_11, OFERECIMENTO_10, OFERECIMENTO_9])
        # Outro nome deixa de contar: a consulta depende do papel Participante no seed.
        with transacao_revertida() as c:
            c.execute("UPDATE papel SET nome = 'Aluno' WHERE id_papel = 1")
            self.assertEqual({linha.participantes for linha in rodar(c)}, {0})

    def test_equipe_da_aex_nao_entra_nas_contas(self):
        # Gabriela é só equipe (ParticipanteAEX) no oferecimento 9: não vira participante nem comunidade.
        # Diego é público e equipe: conta uma vez, e a linha de equipe (concluída) não o torna concluinte.
        linha = next(x for x in rodar() if x.id_atividade == 9)
        self.assertEqual((linha.participantes, linha.comunidade_atendida, linha.concluintes), (5, 3, 3))
        # Se a Igor (público, 101) passasse a ser equipe, ele sairia das três contas.
        with transacao_revertida() as c:
            c.execute("UPDATE participacao SET id_papel = 2 WHERE id_participacao = 101")
            linha = next(x for x in rodar(c) if x.id_atividade == 9)
            self.assertEqual(
                (linha.participantes, linha.comunidade_atendida, linha.concluintes, linha.pct_conclusao),
                (4, 2, 2, 50.0),
            )

    def test_pessoa_com_duas_linhas_do_papel_conta_uma_vez(self):
        with transacao_revertida() as c:
            # Segundo papel que também casa com "participante": Igor passa a ter duas linhas no oferecimento 9.
            c.execute("INSERT INTO papel (id_papel, nome) OVERRIDING SYSTEM VALUE VALUES (8, 'participante')")
            c.execute(
                "INSERT INTO participacao (id_pessoa, id_atividade, id_papel, status, concluiu)"
                " VALUES (9, 9, 8, 'concluido', true)"
            )
            linha = next(x for x in rodar(c) if x.id_atividade == 9)
            self.assertEqual((linha.participantes, linha.concluintes), (5, 3))

    def test_validacao_dos_parametros(self):
        Params()  # tudo opcional
        for invalido in (
            dict(de=date(2026, 2, 1), ate=date(2026, 1, 1)),  # de depois de ate
            dict(id_ae=0),
        ):
            with self.subTest(invalido), self.assertRaises(ValidationError):
                Params(**invalido)

    def test_exemplo_json_em_dia(self):
        conferir_exemplo("rc09_impacto_aex", Params(), rodar())


if __name__ == "__main__":
    unittest.main()
