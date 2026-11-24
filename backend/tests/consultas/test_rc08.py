"""RC08: dashboard de redes sociais (rc08_por_rede, rc08_por_mes, rc08_por_atividade, rc08_top_posts).

Os números esperados vêm do bloco RC08 do fixture (8 posts). Engajamento = curtidas + comentários
+ compartilhamentos; taxa = engajamento / visualizações x 100.
"""
import unittest
from datetime import date

from app.models.atividades import SubtipoAtividade
from app.models.consultas import (
    RC08PorAtividadeLinha,
    RC08PorAtividadeParams,
    RC08PorMesLinha,
    RC08PorMesParams,
    RC08PorRedeLinha,
    RC08PorRedeParams,
    RC08TopPostsLinha,
    RC08TopPostsParams,
)
from pydantic import ValidationError

from tests.consultas.base import assert_linhas, conferir_exemplo, executar, transacao_revertida


def por_rede(conn=None, **params) -> list[RC08PorRedeLinha]:
    return executar("rc08_por_rede", RC08PorRedeParams(**params), RC08PorRedeLinha, conn)


def por_mes(conn=None, **params) -> list[RC08PorMesLinha]:
    return executar("rc08_por_mes", RC08PorMesParams(**params), RC08PorMesLinha, conn)


def por_atividade(conn=None, **params) -> list[RC08PorAtividadeLinha]:
    return executar("rc08_por_atividade", RC08PorAtividadeParams(**params), RC08PorAtividadeLinha, conn)


def top_posts(conn=None, **params) -> list[RC08TopPostsLinha]:
    return executar("rc08_top_posts", RC08TopPostsParams(**params), RC08TopPostsLinha, conn)


# Atalhos para escrever as linhas esperadas com todos os números à vista.
def R(rede, posts, views, curt, com, comp, eng, taxa):  # noqa: N802
    return RC08PorRedeLinha(
        rede=rede, posts=posts, visualizacoes=views, curtidas=curt, comentarios=com,
        compartilhamentos=comp, engajamento=eng, taxa_engajamento_pct=taxa,
    )


def M(mes, rede, posts, views, curt, com, comp, eng):  # noqa: N802
    return RC08PorMesLinha(
        mes=mes, rede=rede, posts=posts, visualizacoes=views, curtidas=curt, comentarios=com,
        compartilhamentos=comp, engajamento=eng,
    )


def A(id_atividade, nome, subtipo, posts, views, curt, com, comp, eng, taxa):  # noqa: N802
    return RC08PorAtividadeLinha(
        id_atividade=id_atividade, nome=nome, subtipo=subtipo, posts=posts, visualizacoes=views,
        curtidas=curt, comentarios=com, compartilhamentos=comp, engajamento=eng,
        taxa_engajamento_pct=taxa,
    )


def P(id_post, url, rede, data, views, curt, com, comp, eng, taxa, atividades):  # noqa: N802
    return RC08TopPostsLinha(
        id_post=id_post, url=url, rede=rede, data_publicacao=data, visualizacoes=views,
        curtidas=curt, comentarios=com, compartilhamentos=comp, engajamento=eng,
        taxa_engajamento_pct=taxa, atividades=atividades,
    )


WORKSHOP = "Workshop de Machine Learning"
PALESTRA = "Palestra de Ciência de Dados"
CAMPANHA = "Campanha de divulgação do Workshop"
EVENTO, SETOR, AEX = SubtipoAtividade.EVENTO, SubtipoAtividade.ATIVIDADE_SETOR, SubtipoAtividade.OFERECIMENTO_AEX

# --- Por rede, sem filtros: instagram = posts 1, 2, 6, 7; youtube = 3, 5; linkedin = 4, 8 ---
YOUTUBE = R("youtube", 2, 6000, 280, 60, 30, 370, 100 * 370 / 6000)
INSTAGRAM = R("instagram", 4, 1600, 160, 16, 11, 187, 100 * 187 / 1600)
LINKEDIN = R("linkedin", 2, 900, 90, 9, 6, 105, 100 * 105 / 900)

# --- Posts do bloco, já normalizados (rede em minúsculas) ---
POST_1 = P(1, "https://instagram.exemplo.test/p1", "instagram", date(2026, 3, 1), 1000, 100, 10, 5, 115, 11.5, [WORKSHOP])
POST_2 = P(2, "https://instagram.exemplo.test/p2", "instagram", date(2026, 3, 10), 500, 50, 5, 5, 60, 12.0, [WORKSHOP, CAMPANHA])
POST_3 = P(3, "https://youtube.exemplo.test/p3", "youtube", date(2026, 3, 12), 2000, 80, 20, 10, 110, 5.5, [WORKSHOP])
POST_4 = P(4, "https://linkedin.exemplo.test/p4", "linkedin", date(2026, 4, 2), 300, 30, 3, 2, 35, 100 * 35 / 300, ["Introdução a Python 2026.1"])
POST_5 = P(5, "https://youtube.exemplo.test/p5", "youtube", date(2026, 5, 15), 4000, 200, 40, 20, 260, 6.5, [PALESTRA])
POST_6 = P(6, "https://instagram.exemplo.test/p6", "instagram", date(2026, 5, 18), 0, 0, 0, 0, 0, None, [PALESTRA])
POST_8 = P(8, "https://linkedin.exemplo.test/p8", "linkedin", date(2026, 9, 5), 600, 60, 6, 4, 70, 100 * 70 / 600, [])


class TestPorRede(unittest.TestCase):
    def test_sem_filtros_ordenado_por_engajamento(self):
        assert_linhas(self, por_rede(), [YOUTUBE, INSTAGRAM, LINKEDIN])

    def test_rede_com_caixas_diferentes_agrupa_junto(self):
        # Instagram e instagram (posts 1, 6 e 2, 7) viram uma única linha, em minúsculas.
        linhas = por_rede()
        self.assertEqual([x.rede for x in linhas], ["youtube", "instagram", "linkedin"])
        self.assertEqual(linhas[1].posts, 4)

    def test_filtro_de_rede_ignora_caixa_e_espacos(self):
        for valor in ("INSTAGRAM", "instagram", " Instagram "):
            with self.subTest(valor):
                assert_linhas(self, por_rede(rede=valor), [INSTAGRAM])
        self.assertEqual(por_rede(rede="tiktok"), [])

    def test_filtro_de_periodo_exclui_post_sem_data(self):
        # Em março: posts 1, 2 (instagram) e 3 (youtube). O post 7 não tem data e sai com qualquer filtro de data.
        esperado = [
            R("instagram", 2, 1500, 150, 15, 10, 175, 100 * 175 / 1500),
            R("youtube", 1, 2000, 80, 20, 10, 110, 5.5),
        ]
        assert_linhas(self, por_rede(de=date(2026, 3, 1), ate=date(2026, 3, 31)), esperado)

    def test_filtro_por_atividade_so_posts_que_a_divulgam(self):
        # A atividade 1 é divulgada pelos posts 1, 2 e 3: o mesmo resultado de março.
        esperado = [
            R("instagram", 2, 1500, 150, 15, 10, 175, 100 * 175 / 1500),
            R("youtube", 1, 2000, 80, 20, 10, 110, 5.5),
        ]
        assert_linhas(self, por_rede(id_atividade=1), esperado)

    def test_post_divulgando_duas_atividades_conta_uma_vez_por_rede(self):
        # O post 2 divulga as atividades 1 e 7, mas aparece uma vez no total do instagram (4 posts).
        self.assertEqual(sum(x.posts for x in por_rede()), 8)
        self.assertEqual(por_rede(id_atividade=7)[0].posts, 1)

    def test_visualizacoes_zeradas_dao_taxa_nula(self):
        # O post 6 (instagram, 18/05) tem 0 visualizações e 0 engajamento.
        esperado = [R("instagram", 1, 0, 0, 0, 0, 0, None)]
        assert_linhas(self, por_rede(de=date(2026, 5, 18), ate=date(2026, 5, 18)), esperado)

    def test_sem_resultado_devolve_lista_vazia(self):
        self.assertEqual(por_rede(de=date(2027, 1, 1)), [])

    def test_exemplo_json_em_dia(self):
        conferir_exemplo("rc08_por_rede", RC08PorRedeParams(), por_rede())


class TestPorMes(unittest.TestCase):
    def test_sem_filtros_um_registro_por_mes_e_rede(self):
        esperado = [
            M("2026-03", "instagram", 2, 1500, 150, 15, 10, 175),
            M("2026-03", "youtube", 1, 2000, 80, 20, 10, 110),
            M("2026-04", "linkedin", 1, 300, 30, 3, 2, 35),
            M("2026-05", "instagram", 1, 0, 0, 0, 0, 0),
            M("2026-05", "youtube", 1, 4000, 200, 40, 20, 260),
            M("2026-09", "linkedin", 1, 600, 60, 6, 4, 70),
        ]
        assert_linhas(self, por_mes(), esperado)

    def test_post_sem_data_fica_fora_do_mes(self):
        # O post 7 (instagram, sem data) está em por_rede (4 posts) mas não em nenhum mês (3 posts).
        self.assertEqual(sum(x.posts for x in por_mes(rede="instagram")), 3)
        self.assertEqual(por_rede(rede="instagram")[0].posts, 4)

    def test_filtros_de_periodo_e_rede(self):
        esperado = [
            M("2026-04", "linkedin", 1, 300, 30, 3, 2, 35),
            M("2026-05", "instagram", 1, 0, 0, 0, 0, 0),
            M("2026-05", "youtube", 1, 4000, 200, 40, 20, 260),
            M("2026-09", "linkedin", 1, 600, 60, 6, 4, 70),
        ]
        assert_linhas(self, por_mes(de=date(2026, 4, 1)), esperado)
        assert_linhas(self, por_mes(rede="LinkedIn"), [esperado[0], esperado[3]])

    def test_meses_sem_posts_nao_aparecem(self):
        # Não há 2026-06 a 2026-08: o front completa a série, se quiser.
        self.assertNotIn("2026-06", {x.mes for x in por_mes()})

    def test_exemplo_json_em_dia(self):
        conferir_exemplo("rc08_por_mes", RC08PorMesParams(), por_mes())


class TestPorAtividade(unittest.TestCase):
    def test_sem_filtros_ordenado_por_engajamento(self):
        esperado = [
            A(1, WORKSHOP, EVENTO, 3, 3500, 230, 35, 20, 285, 100 * 285 / 3500),
            A(2, PALESTRA, EVENTO, 2, 4000, 200, 40, 20, 260, 6.5),
            A(7, CAMPANHA, SETOR, 1, 500, 50, 5, 5, 60, 12.0),
            A(9, "Introdução a Python 2026.1", AEX, 1, 300, 30, 3, 2, 35, 100 * 35 / 300),
            A(3, "Hackathon Hype", EVENTO, 1, 100, 10, 1, 1, 12, 12.0),
        ]
        assert_linhas(self, por_atividade(), esperado)

    def test_total_por_atividade_nao_e_aditivo(self):
        # O post 2 (60 de engajamento) entra nas atividades 1 e 7, e o post 8 (70) não divulga nenhuma.
        total_posts = sum(x.engajamento for x in por_rede())
        total_atividades = sum(x.engajamento for x in por_atividade())
        self.assertEqual(total_posts, 662)
        self.assertEqual(total_atividades, 662 - 70 + 60)

    def test_filtro_por_atividade_devolve_so_ela(self):
        esperado = [A(1, WORKSHOP, EVENTO, 3, 3500, 230, 35, 20, 285, 100 * 285 / 3500)]
        assert_linhas(self, por_atividade(id_atividade=1), esperado)
        self.assertEqual(por_atividade(id_atividade=4), [])  # evento sem posts

    def test_filtro_de_rede_conta_so_os_posts_dela(self):
        # Posts do youtube: o 3 (atividade 1) e o 5 (atividade 2).
        esperado = [
            A(2, PALESTRA, EVENTO, 1, 4000, 200, 40, 20, 260, 6.5),
            A(1, WORKSHOP, EVENTO, 1, 2000, 80, 20, 10, 110, 5.5),
        ]
        assert_linhas(self, por_atividade(rede="YouTube"), esperado)

    def test_filtro_de_periodo_pela_data_do_post(self):
        # Maio: posts 5 e 6, ambos da atividade 2.
        esperado = [A(2, PALESTRA, EVENTO, 2, 4000, 200, 40, 20, 260, 6.5)]
        assert_linhas(self, por_atividade(de=date(2026, 5, 1), ate=date(2026, 5, 31)), esperado)

    def test_exemplo_json_em_dia(self):
        conferir_exemplo("rc08_por_atividade", RC08PorAtividadeParams(), por_atividade())


class TestTopPosts(unittest.TestCase):
    def test_sem_filtros_os_cinco_melhores_por_engajamento(self):
        assert_linhas(self, top_posts(), [POST_5, POST_1, POST_3, POST_8, POST_2])

    def test_limite(self):
        assert_linhas(self, top_posts(limite=2), [POST_5, POST_1])
        self.assertEqual(len(top_posts(limite=50)), 8)

    def test_atividades_do_post_sao_todas_mesmo_com_filtro_de_atividade(self):
        # Filtrando pela atividade 7, o post 2 mostra as duas atividades que ele divulga, em ordem de id.
        linhas = top_posts(id_atividade=7)
        assert_linhas(self, linhas, [POST_2])
        self.assertEqual(linhas[0].atividades, [WORKSHOP, CAMPANHA])

    def test_post_sem_atividade_tem_lista_vazia(self):
        self.assertEqual(top_posts(rede="linkedin")[0].atividades, [])  # post 8

    def test_filtros_de_rede_e_atividade(self):
        assert_linhas(self, top_posts(rede="LinkedIn"), [POST_8, POST_4])
        assert_linhas(self, top_posts(id_atividade=2), [POST_5, POST_6])  # o post 6 não tem visualizações

    def test_post_sem_data_e_sem_url_aparece_sem_filtro_de_data(self):
        post_7 = next(x for x in top_posts(limite=50) if x.id_post == 7)
        self.assertEqual((post_7.url, post_7.data_publicacao, post_7.engajamento), (None, None, 12))
        self.assertNotIn(7, {x.id_post for x in top_posts(limite=50, de=date(2026, 1, 1))})

    def test_desempate_por_visualizacoes_e_depois_por_id(self):
        with transacao_revertida() as c:
            # Dois posts com o mesmo engajamento do post 5 (260): um com mais visualizações, outro igual.
            # Ids explícitos: a sequence não volta atrás no rollback e o teste não pode depender dela.
            c.execute(
                "INSERT INTO post (id_post, rede, data_publicacao, visualizacoes, curtidas, comentarios,"
                " compartilhamentos) OVERRIDING SYSTEM VALUE VALUES"
                " (901, 'youtube', '2026-06-01', 5000, 250, 5, 5), (902, 'youtube', '2026-06-02', 4000, 200, 40, 20)"
            )
            ids = [x.id_post for x in top_posts(c, limite=3)]
        self.assertEqual(ids, [901, 5, 902])  # 5000 visualizações; 4000 com id menor; 4000 com id maior

    def test_exemplo_json_em_dia(self):
        conferir_exemplo("rc08_top_posts", RC08TopPostsParams(), top_posts())


class TestParametros(unittest.TestCase):
    def test_validacao(self):
        for modelo in (RC08PorRedeParams, RC08PorMesParams, RC08PorAtividadeParams, RC08TopPostsParams):
            for invalido in (
                dict(de=date(2026, 2, 1), ate=date(2026, 1, 1)),
                dict(id_atividade=0),
                dict(rede=""),
            ):
                with self.subTest(modelo=modelo.__name__, invalido=invalido), self.assertRaises(ValidationError):
                    modelo(**invalido)
            modelo()  # tudo opcional

    def test_limite_do_top_posts(self):
        self.assertEqual(RC08TopPostsParams().limite, 5)
        for invalido in (0, 51):
            with self.subTest(invalido), self.assertRaises(ValidationError):
                RC08TopPostsParams(limite=invalido)


if __name__ == "__main__":
    unittest.main()
