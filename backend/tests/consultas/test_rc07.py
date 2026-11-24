"""RC07: colaboradores e membros por área ou expertise (backend/db/queries/rc07_pessoas_por_expertise.sql).

Expertises do fixture: 1 Estatística e 2 Visualização de Dados (área 1, Ciência de Dados); 3 Machine
Learning e 4 PLN (área 2, Inteligência Artificial); 5 Testes de Software (área 3, sem ninguém).
Quem declara: Ana (est 4, ML 3), Bruno (ML 5, vis 2), Carla (est 5, ML sem nível), Diego (vis 3),
Fabio (est 2, ex-membro), Gabriela (ML 5, PLN 4; membro e colaboradora), Helena (est 5, ML 4;
colaboradora), Igor (ML 3; externo).
"""
import unittest

from app.models.consultas import CategoriaPessoa, VinculoPessoa
from app.models.consultas import RC07PessoasPorExpertiseLinha as Linha
from app.models.consultas import RC07PessoasPorExpertiseParams as Params
from pydantic import ValidationError

from tests.consultas.base import assert_linhas, conferir_exemplo, executar, transacao_revertida

SQL = "rc07_pessoas_por_expertise"
MEMBRO, COLAB = CategoriaPessoa.MEMBRO, CategoriaPessoa.COLABORADOR
AMBOS = CategoriaPessoa.MEMBRO_E_COLABORADOR
ML, EST, VIS, PLN = (3, "Machine Learning", 2, "Inteligência Artificial"), (1, "Estatística", 1, "Ciência de Dados"), \
    (2, "Visualização de Dados", 1, "Ciência de Dados"), (4, "Processamento de Linguagem Natural", 2, "Inteligência Artificial")


def rodar(conn=None, **params) -> list[Linha]:
    return executar(SQL, Params(**params), Linha, conn)


def L(id_pessoa, nome, categoria, expertise, nivel):  # noqa: N802
    id_expertise, nome_expertise, id_area, area = expertise
    return Linha(
        id_pessoa=id_pessoa, nome=nome, categoria=categoria, id_expertise=id_expertise,
        expertise=nome_expertise, id_area=id_area, area=area, nivel=nivel,
    )


BRUNO_ML = L(2, "Bruno Lima", MEMBRO, ML, 5)
GABRIELA_ML = L(7, "Gabriela Nunes", AMBOS, ML, 5)
HELENA_ML = L(8, "Helena Costa", COLAB, ML, 4)
ANA_ML = L(1, "Ana Souza", MEMBRO, ML, 3)
CARLA_ML = L(3, "Carla Mendes", MEMBRO, ML, None)
CARLA_EST = L(3, "Carla Mendes", MEMBRO, EST, 5)
HELENA_EST = L(8, "Helena Costa", COLAB, EST, 5)
ANA_EST = L(1, "Ana Souza", MEMBRO, EST, 4)


def nomes(linhas) -> list[str]:
    return [x.nome.split()[0] for x in linhas]


class TestRC07(unittest.TestCase):
    def test_por_expertise_ordenado_por_nivel_com_nulo_por_ultimo(self):
        # Igor também declara Machine Learning, mas é externo e não aparece.
        assert_linhas(self, rodar(id_expertise=3), [BRUNO_ML, GABRIELA_ML, HELENA_ML, ANA_ML, CARLA_ML])

    def test_ex_membro_nao_aparece_como_membro(self):
        # O Fabio (ex-membro) declara Estatística nível 2 e fica de fora.
        assert_linhas(self, rodar(id_expertise=1), [CARLA_EST, HELENA_EST, ANA_EST])

    def test_ex_membro_que_continua_colaborador_aparece_como_colaborador(self):
        with transacao_revertida() as c:
            c.execute("INSERT INTO colaborador (id_pessoa, tipo_vinculo) VALUES (6, 'Egresso')")
            fabio = L(6, "Fabio Rocha", COLAB, EST, 2)
            assert_linhas(self, rodar(c, id_expertise=1), [CARLA_EST, HELENA_EST, ANA_EST, fabio])
            self.assertNotIn("Fabio", nomes(rodar(c, id_expertise=1, vinculo=VinculoPessoa.MEMBRO)))

    def test_membro_inativo_continua_aparecendo(self):
        with transacao_revertida() as c:
            c.execute("UPDATE membro SET status = 'inativo' WHERE id_pessoa = 4")  # Diego
            self.assertIn("Diego", nomes(rodar(c, id_expertise=2)))

    def test_por_area_junta_as_expertises_dela(self):
        # Ciência de Dados = Estatística + Visualização. Fabio (ex-membro) fora.
        esperado = [
            CARLA_EST, HELENA_EST, ANA_EST,
            L(4, "Diego Alves", MEMBRO, VIS, 3),
            L(2, "Bruno Lima", MEMBRO, VIS, 2),
        ]
        assert_linhas(self, rodar(id_area=1), esperado)
        # Inteligência Artificial = ML + PLN: a Gabriela aparece em duas expertises; empate de nível 4 pelo nome.
        esperado = [BRUNO_ML, GABRIELA_ML, L(7, "Gabriela Nunes", AMBOS, PLN, 4), HELENA_ML, ANA_ML, CARLA_ML]
        assert_linhas(self, rodar(id_area=2), esperado)

    def test_area_sem_ninguem(self):
        self.assertEqual(rodar(id_area=3), [])
        self.assertEqual(rodar(id_expertise=5), [])
        self.assertEqual(rodar(id_expertise=999), [])

    def test_area_e_expertise_juntas_sao_uma_intersecao(self):
        assert_linhas(self, rodar(id_area=2, id_expertise=3), [BRUNO_ML, GABRIELA_ML, HELENA_ML, ANA_ML, CARLA_ML])
        self.assertEqual(rodar(id_area=1, id_expertise=3), [])  # ML não pertence à área 1

    def test_filtro_por_vinculo(self):
        # "membro" e "colaborador" significam "tem esse vínculo": a Gabriela entra nos dois.
        assert_linhas(self, rodar(id_expertise=3, vinculo=VinculoPessoa.COLABORADOR), [GABRIELA_ML, HELENA_ML])
        assert_linhas(self, rodar(id_expertise=3, vinculo=VinculoPessoa.MEMBRO), [BRUNO_ML, GABRIELA_ML, ANA_ML, CARLA_ML])

    def test_paginacao(self):
        self.assertEqual(nomes(rodar(id_expertise=3, limit=2)), ["Bruno", "Gabriela"])
        self.assertEqual(nomes(rodar(id_expertise=3, limit=2, offset=2)), ["Helena", "Ana"])
        self.assertEqual(rodar(id_expertise=3, offset=5), [])

    def test_validacao_dos_parametros(self):
        Params(id_area=1)
        Params(id_expertise=1)
        for invalido in (
            dict(),  # nem área nem expertise
            dict(vinculo=VinculoPessoa.MEMBRO),  # idem: o vínculo sozinho não basta
            dict(id_area=0), dict(id_expertise=0), dict(id_area=1, limit=0), dict(id_area=1, limit=201),
            dict(id_area=1, offset=-1), dict(id_area=1, vinculo="externo"),
        ):
            with self.subTest(invalido), self.assertRaises(ValidationError):
                Params(**invalido)
        self.assertEqual((Params(id_area=1).limit, Params(id_area=1).offset), (50, 0))

    def test_exemplo_json_em_dia(self):
        params = Params(id_area=2)
        conferir_exemplo("rc07_pessoas_por_expertise", params, rodar(**params.model_dump()))


if __name__ == "__main__":
    unittest.main()
