import random
import unicodedata
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from typing import NamedTuple

import psycopg

from app.core.config import settings

R = random.Random(42)
HOJE = date.today()

NOMES = ["Ana", "Bruno", "Carla", "Diego", "Eduarda", "Felipe", "Gabriela", "Henrique", "Isabela", "João",
         "Karina", "Lucas", "Mariana", "Nicolas", "Olívia", "Pedro", "Rafaela", "Samuel", "Tatiane", "Vinícius",
         "Yasmin", "Thiago", "Beatriz", "Caio", "Larissa", "Matheus", "Natália", "Otávio", "Paula", "Renan"]
SOBRENOMES = ["Silva", "Santos", "Oliveira", "Souza", "Lima", "Pereira", "Costa", "Ferreira", "Almeida", "Ribeiro",
              "Carvalho", "Gomes", "Martins", "Rocha", "Barbosa", "Araújo", "Melo", "Cardoso", "Teixeira", "Moreira"]
CURSOS = ["Sistemas de Informação", "Ciência da Computação", "Engenharia de Computação", "Estatística", "Matemática Aplicada"]
CIDADES = ["São Paulo", "Guarulhos", "Santo André", "Mogi das Cruzes", "Osasco", "São Caetano do Sul"]

CARGOS = ["Diretor", "Supervisor", "Membro"] 
SETORES_OPERACIONAIS = ["Criação", "Acadêmico", "Eventos", "Gestão de Pessoas"]
SETORES = {
    "Criação": "Identidade visual, posts e materiais de divulgação",
    "Acadêmico": "Projetos de estudo em dados e IA, artigos e cursos",
    "Eventos": "Organização de workshops, palestras e datathons",
    "Gestão de Pessoas": "Processo seletivo, integração e acompanhamento dos membros",
    "Diretoria": "Diretoria geral do Hype",
    "AEX": "Coordenação das atividades de extensão (só diretores)",
}
PAPEIS = {
    # Papel na atividade; Diretor/Membro são cargos de setor (tabela cargo), não papéis
    "Supervisor": "Orienta o projeto ou a atividade",
    "Organizador": "Membro que conduz o evento, a reunião ou a atividade do setor",
    "Instrutor": "Equipe que constrói e ministra a AEX",
    "Palestrante": "Apresenta conteúdo",
    "Participante": "Integrante da equipe ou público da atividade",
}
# O Hype é um grupo de extensão em Dados e IA: áreas, requisitos e temas giram em torno disso
AREAS = {
    "Ciência de Dados": ["Pandas", "Análise Exploratória", "Estatística Aplicada", "Séries Temporais", "Web Scraping"],
    "Machine Learning": ["Scikit-learn", "Modelos de Regressão", "Classificação", "Clustering", "Feature Engineering",
                         "XGBoost"],
    "Deep Learning": ["PyTorch", "TensorFlow", "Redes Convolucionais", "Transformers", "Visão Computacional"],
    "IA Generativa e NLP": ["LLMs", "Engenharia de Prompt", "RAG", "Processamento de Linguagem Natural", "Fine-tuning"],
    "Engenharia de Dados": ["SQL", "PostgreSQL", "Spark", "Airflow", "Pipelines ETL", "Data Warehouse"],
    "Visualização e BI": ["Power BI", "Matplotlib e Seaborn", "Dashboards", "Storytelling com Dados"],
    "MLOps e Cloud": ["Docker", "MLflow", "AWS", "Git", "APIs com FastAPI"],
}
REQUISITOS = ["Python", "SQL", "Pandas", "NumPy", "Estatística", "Álgebra Linear", "Probabilidade", "Scikit-learn",
              "Machine Learning", "Git", "Jupyter", "Matplotlib", "Lógica de Programação", "Inglês Técnico",
              "Visualização de Dados", "Deep Learning", "PyTorch", "NLP", "LLMs", "Power BI",
              "TensorFlow", "Visão Computacional", "Engenharia de Prompt", "Spark", "Airflow", "Docker", "Linux",
              "PostgreSQL", "APIs REST", "FastAPI", "Web Scraping", "Séries Temporais", "Cálculo", "Excel",
              "Escrita Científica", "LaTeX", "Ética em IA", "LGPD", "Computação em Nuvem", "Kaggle"]
TIPOS_EVENTO = ["Workshop", "Palestra", "Datathon", "Meetup", "Minicurso"]
TEMAS = ["Python para Dados", "Pandas", "Machine Learning", "Deep Learning", "IA Generativa", "LLMs",
         "Visão Computacional", "NLP", "Estatística", "SQL para Análise de Dados", "Visualização de Dados",
         "Engenharia de Dados", "MLOps", "Ética em IA", "Séries Temporais", "Kaggle", "Carreira em Dados"]
PROJETOS = ["Classificador de notícias falsas", "Previsão de demanda do bandejão", "Chatbot de dúvidas acadêmicas",
            "Análise de evasão na graduação", "Dashboard de mobilidade urbana", "Detecção de doenças em folhas",
            "Análise de sentimentos em redes sociais", "Recomendador de disciplinas optativas",
            "Previsão da qualidade do ar", "Benchmark de LLMs em português", "Transcrição automática de aulas",
            "Detecção de fraudes em transações", "Segmentação de clientes do comércio local",
            "Painel de dados abertos da saúde", "Previsão de enchentes com séries temporais",
            "Reconhecimento de Libras por vídeo", "Resumo automático de artigos científicos",
            "Análise de preços de aluguel", "Mapa de calor de acidentes de trânsito", "RAG sobre o regimento da USP"]
ATIVIDADES_SETOR = [("Treinamento", "Treinamento de {tema} para novos membros"),
                    ("Treinamento", "Estudo dirigido de {tema}"),
                    ("Planejamento", "Planejamento do semestre"),
                    ("Planejamento", "Planejamento do próximo Datathon"),
                    ("Revisão", "Revisão dos projetos em andamento"),
                    ("Dinâmica", "Dinâmica de integração")]
TAREFAS = ["Levantar referências", "Coletar dataset", "Limpar e tratar dados", "Análise exploratória",
           "Treinar modelo baseline", "Avaliar métricas", "Escrever seção do artigo", "Montar dashboard",
           "Preparar apresentação", "Revisar código"]
AEXS = [("Introdução à Programação com Python", "IPP"), ("Ciência de Dados para Iniciantes", "CDI"),
        ("Inteligência Artificial para Todos", "IAT"), ("Letramento em Dados", "LED"),
        ("Machine Learning na Prática", "MLP")]
COMENTARIOS = ["Muito bom, aprendi bastante.", "Conteúdo ótimo, mas o ritmo foi rápido.", "Faltou mais prática.",
               "Excelente didática dos tutores.", "Gostaria de mais exemplos.", "Não consegui acompanhar.",
               "Material muito bem organizado.", "Poderia ter mais aulas.", None]

# Faixas de índice das pessoas criadas (a posição na lista define o perfil)
TOTAL_PESSOAS = 180
MEMBROS = range(0, 60)           # 0-19 veteranos (diretores), 40-47 inativos, 48-59 ex-membros
VETERANOS = range(0, 20)
COLABORADORES = [*range(30, 35), *range(55, 100)]  # 30-34 também são membros ativos; 55-59 são ex-membros
EXTERNOS = range(100, TOTAL_PESSOAS)


class Membro(NamedTuple):
    id: int
    entrada: date
    saida: date | None


class Atividade(NamedTuple):
    id: int
    subtipo: str
    inicio: date
    fim: date
    status: str


class Processo(NamedTuple):
    id: int
    inicio: date


# ===================================================================== utilitários

def data_aleatoria(inicio: date, fim: date) -> date:
    return inicio + timedelta(days=R.randint(0, max((fim - inicio).days, 0)))


def semestre(d: date) -> str:
    return f"{d.year}.{1 if d.month <= 6 else 2}"


def inserir(cur, tabela: str, linha: dict, retornar: str | None = None):
    """INSERT simples; devolve a coluna `retornar` (o id gerado). Tabela e colunas vêm deste arquivo."""
    q = f"INSERT INTO {tabela} ({', '.join(linha)}) VALUES ({', '.join(['%s'] * len(linha))})"
    cur.execute(q + (f" RETURNING {retornar}" if retornar else ""), list(linha.values()))
    return cur.fetchone()[0] if retornar else None


def membros_ativos_em(membros: list[Membro], d: date) -> list[int]:
    return [m.id for m in membros if m.entrada <= d and (m.saida is None or m.saida >= d)]


# ===================================================================== tabelas de apoio

def criar_cargos(cur) -> dict[str, int]:
    cargos = {nome: inserir(cur, "cargo", {"nome": nome}, "id_cargo") for nome in CARGOS}
    assert cargos["Diretor"] == 1, "rode num banco vazio (db --reset): o índice de Diretor depende do id 1"
    return cargos


def criar_setores(cur) -> dict[str, int]:
    return {nome: inserir(cur, "setor", {"nome": nome, "descricao": desc}, "id_setor") for nome, desc in SETORES.items()}


def criar_papeis(cur) -> dict[str, int]:
    return {nome: inserir(cur, "papel", {"nome": nome, "descricao": desc}, "id_papel") for nome, desc in PAPEIS.items()}


def criar_areas_e_expertises(cur) -> list[int]:
    expertises = []
    for area, nomes in AREAS.items():
        id_area = inserir(cur, "area", {"nome": area}, "id_area")
        expertises += [inserir(cur, "expertise", {"nome": n, "id_area": id_area}, "id_expertise") for n in nomes]
    return expertises


def criar_chamadas_ae(cur) -> dict[str, int]:
    """Uma chamada por semestre, de 2023.1 a 2026.2. Devolve {periodo: id}."""
    chamadas = {}
    for ano in range(2023, 2027):
        for sem, (inicio, fim) in [(1, ((2, 1), (3, 15))), (2, ((8, 1), (9, 15)))]:
            chamadas[f"{ano}.{sem}"] = inserir(cur, "chamada_ae", {
                "periodo": f"{ano}.{sem}", "data_inicio": date(ano, *inicio), "data_fim": date(ano, *fim)}, "id_chamada")
    return chamadas


def criar_atividades_extensao(cur) -> list[int]:
    return [inserir(cur, "atividade_extensao", {"nome": nome, "sigla": sigla}, "id_ae") for nome, sigla in AEXS]


def criar_processos_seletivos(cur) -> list[Processo]:
    processos = []
    for ano in range(2023, 2027):
        for sem, mes in [(1, 2), (2, 8)]:
            inicio = date(ano, mes, 1)
            id_processo = inserir(cur, "processo_seletivo", {
                "edicao": f"{ano}.{sem}", "data_inicio": inicio, "data_fim": inicio + timedelta(days=45),
                "vagas": R.randint(8, 15)}, "id_processo")
            processos.append(Processo(id_processo, inicio))
    return processos


# ===================================================================== pessoas

def sem_acento(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()

# tava me irritando pq tava cheio de Ana Araujo e tava ruim de validar ai eu fiz isso de odio, nao fecho com Ana Araujo
def nomes_unicos(n: int) -> list[str]:
    """n nomes completos distintos (nome + dois sobrenomes diferentes), em ordem aleatória"""
    combinacoes = [f"{nome} {s1} {s2}" for nome in NOMES for s1 in SOBRENOMES for s2 in SOBRENOMES if s1 != s2]
    return R.sample(combinacoes, n)


def criar_pessoas(cur) -> list[int]:
    pessoas = []
    for i, nome in enumerate(nomes_unicos(TOTAL_PESSOAS)):
        pessoas.append(inserir(cur, "pessoa", {
            "nome": nome,
            "email": f"{sem_acento(nome.split()[0].lower())}.{i}@exemplo.com",
            "telefone": f"(11) 9{R.randint(1000, 9999)}-{R.randint(1000, 9999)}",
            "data_nascimento": data_aleatoria(date(1985, 1, 1), date(2007, 12, 31)),
            "escolaridade": R.choice(["Ensino Médio", "Graduação em andamento", "Graduação", "Mestrado", "Doutorado"]),
            "instituicao": R.choice(["USP", "UNIFESP", "UFABC", "Etec", "Fatec"]),
            "cidade": R.choice(CIDADES),
        }, "id_pessoa"))
    return pessoas


def criar_membros(cur, pessoas: list[int], processos: list[Processo]) -> list[Membro]:
    """Veteranos entraram em 2021-2022; os demais logo depois de um processo seletivo."""
    membros = []
    for i in MEMBROS:
        if i in VETERANOS:
            entrada = data_aleatoria(date(2021, 2, 1), date(2022, 8, 31))
        else:
            entrada = R.choice(processos[:-1]).inicio + timedelta(days=R.randint(50, 70))
        saida = data_aleatoria(entrada + timedelta(days=150), HOJE) if i >= 48 else None
        status = "ex-membro" if saida else ("inativo" if i >= 40 else "ativo")
        inserir(cur, "membro", {
            "id_pessoa": pessoas[i], "nusp": str(11000000 + i * 137), "curso_graduacao": R.choice(CURSOS),
            "ano_ingresso_graduacao": entrada.year - R.randint(0, 1),
            "discord": f"user{i}#{R.randint(1000, 9999)}", "telegram": f"@hype_user{i}",
            "nivel_formacao": "Graduação", "data_entrada": entrada, "data_saida": saida,
            "motivo_saida": R.choice(["Formatura", "Intercâmbio", "Estágio", "Falta de tempo"]) if saida else None,
            "status": status,
        })
        membros.append(Membro(pessoas[i], entrada, saida))
    return membros


def criar_colaboradores(cur, pessoas: list[int]) -> list[int]:
    colaboradores = [pessoas[i] for i in COLABORADORES]
    for id_pessoa in colaboradores:
        vinculo = R.choice(["Professor Tutor", "Pesquisador", "Mentor", "Profissional do mercado"])
        inserir(cur, "colaborador", {
            "id_pessoa": id_pessoa, "tipo_vinculo": vinculo,
            "organizacao": "EACH-USP" if vinculo == "Professor Tutor" else R.choice(["ICMC-USP", "IME-USP", "Empresa parceira"]),
            "link_lattes_linkedin": f"https://lattes.cnpq.br/{R.randint(10**15, 10**16 - 1)}",
        })
    return colaboradores


def atribuir_expertises(cur, pessoas: list[int], expertises: list[int]) -> None:
    """Membros e colaboradores ganham de 1 a 3 expertises; ~10% sem nível informado."""
    for id_pessoa in pessoas[:EXTERNOS.start]:
        for id_expertise in R.sample(expertises, R.randint(1, 3)):
            inserir(cur, "pessoa_expertise", {"id_pessoa": id_pessoa, "id_expertise": id_expertise,
                                              "nivel": None if R.random() < 0.1 else R.randint(1, 5)})


# ===================================================================== cargos ocupados (ocupa)

ANO_ATUAL = 2026


def gravar_trechos(cur, id_membro: int, trechos: list[tuple[str, str, date, date | None]], setor: dict, cargo: dict):
    """Grava (setor, cargo, início, fim) em ordem, juntando trechos seguidos no mesmo setor e cargo."""
    juntos: list[list] = []
    for s, c, ini, fim in trechos:
        if juntos and juntos[-1][:2] == [s, c] and juntos[-1][3] == ini - timedelta(days=1):
            juntos[-1][3] = fim
        else:
            juntos.append([s, c, ini, fim])
    for s, c, ini, fim in juntos:
        inserir(cur, "ocupa", {"id_membro": id_membro, "id_setor": setor[s], "id_cargo": cargo[c],
                               "data_inicio": ini, "data_fim": fim})


def criar_ocupacoes(cur, membros: list[Membro], setor: dict, cargo: dict) -> None:
    """Todo membro ocupa algum setor do ingresso até a saída (ativos e inativos têm cargo em aberto).

    Veteranos: de 2023 a 2026 sorteia por ano um diretor geral (só ele ocupa a Diretoria), um diretor por
    setor operacional e um diretor de AEX, cada um com um cargo só; no ano em que não dirige, o veterano
    volta ao seu setor de origem (~30% como supervisores).
    Demais: um setor operacional (~20% supervisores); ~25% mudam de setor uma vez no meio do caminho.
    """
    veteranos = membros[:len(VETERANOS)]
    origem = {m.id: R.choice(SETORES_OPERACIONAIS) for m in veteranos}
    cargo_base = {m.id: "Supervisor" if R.random() < 0.3 else "Membro" for m in veteranos}
    trechos: dict[int, list] = {m.id: [(origem[m.id], "Membro", m.entrada, date(2022, 12, 31))] for m in veteranos}

    for ano in range(2023, ANO_ATUAL + 1):
        inicio, fim = date(ano, 1, 1), (None if ano == ANO_ATUAL else date(ano, 12, 31))
        sorteados = R.sample(veteranos[:16], len(SETORES_OPERACIONAIS) + 1)
        diretores = {m.id: nome for nome, m in zip(["Diretoria", *SETORES_OPERACIONAIS], sorteados)}
        diretores[veteranos[16 + ano - 2023].id] = "AEX"
        for m in veteranos:
            if m.id in diretores:
                trechos[m.id].append((diretores[m.id], "Diretor", inicio, fim))
            else:
                trechos[m.id].append((origem[m.id], cargo_base[m.id], inicio, fim))
    for m in veteranos:
        gravar_trechos(cur, m.id, trechos[m.id], setor, cargo)

    for m in membros[len(VETERANOS):]:
        s1 = R.choice(SETORES_OPERACIONAIS)
        c = "Supervisor" if R.random() < 0.2 else "Membro"
        fim = m.saida or HOJE
        if R.random() < 0.25 and (fim - m.entrada).days > 240:
            troca = data_aleatoria(m.entrada + timedelta(days=120), fim - timedelta(days=60))
            s2 = R.choice([s for s in SETORES_OPERACIONAIS if s != s1])
            gravar_trechos(cur, m.id, [(s1, c, m.entrada, troca - timedelta(days=1)), (s2, c, troca, m.saida)],
                           setor, cargo)
        else:
            gravar_trechos(cur, m.id, [(s1, c, m.entrada, m.saida)], setor, cargo)


# ===================================================================== atividades

def status_pela_data(inicio: date, fim: date) -> str:
    if R.random() < 0.05:
        return "cancelada"
    if fim < HOJE:
        return "concluida"
    return "em_andamento" if inicio <= HOJE else "planejada"


JANELA_PADRAO = (date(2023, 2, 1), date(2027, 2, 28))
# Para a demo sempre ter atividades abertas ao público: as últimas de cada tipo caem perto de hoje
JANELA_PROXIMA = (HOJE - timedelta(days=15), HOJE + timedelta(days=75))


def criar_atividade(cur, subtipo: str, nome: str, duracao_dias: tuple[int, int], tabela_subclasse: str,
                    dados_subclasse, janela: tuple[date, date] = JANELA_PADRAO) -> Atividade:
    """Insere atividade + subclasse (RN03). `dados_subclasse(inicio)` monta as colunas da subclasse."""
    inicio = data_aleatoria(*janela)
    fim = inicio + timedelta(days=R.randint(*duracao_dias))
    status = status_pela_data(inicio, fim)
    id_atividade = inserir(cur, "atividade", {
        "subtipo": subtipo, "nome": nome, "descricao": f"{nome} organizado pelo Hype",
        "data_inicio": inicio, "data_fim": fim, "status": status}, "id_atividade")
    inserir(cur, tabela_subclasse, {"id_atividade": id_atividade, **dados_subclasse(inicio)})
    return Atividade(id_atividade, subtipo, inicio, fim, status)


def criar_atividades(cur, setor: dict, chamadas: dict, aex_ids: list[int]) -> list[Atividade]:
    """40 de cada subtipo: evento, reunião, atividade de setor, projeto e oferecimento de AEX."""
    atividades = []
    eventos = R.sample([(t, tema) for t in TIPOS_EVENTO for tema in TEMAS], 40)  # sem repetir nome
    for i in range(40):
        tipo_evento, tema = eventos[i]
        atividades.append(criar_atividade(
            cur, "EVENTO", f"{tipo_evento} de {tema}", (0, 2), "evento",
            lambda _: {"tipo_evento": tipo_evento, "capacidade": R.choice([30, 50, 80, 120, 200])},
            JANELA_PROXIMA if i >= 34 else JANELA_PADRAO))

        nome_setor = R.choice([None, *SETORES_OPERACIONAIS])  # None = Reunião Geral
        id_setor = setor[nome_setor] if nome_setor else None
        atividades.append(criar_atividade(
            cur, "REUNIAO", f"Reunião do setor {nome_setor}" if nome_setor else "Reunião Geral", (0, 0), "reuniao",
            lambda _: {"pauta": R.choice(["Planejamento do semestre", "Retrospectiva", "Alinhamento de projetos",
                                          "Orçamento", "Próximos eventos"]),
                       "link_ata": f"https://docs.exemplo.com/ata/{i}", "id_setor": id_setor}))

        tipo_interna, nome_interna = R.choice(ATIVIDADES_SETOR)
        setor_interna = R.choice(SETORES_OPERACIONAIS)
        atividades.append(criar_atividade(
            cur, "ATIVIDADE_SETOR", f"{nome_interna.format(tema=R.choice(TEMAS))} · {setor_interna}",
            (0, 30), "atividade_setor",
            lambda _: {"tipo": tipo_interna, "id_setor": setor[setor_interna]}))

        min_membros = R.randint(2, 4)
        projeto = criar_atividade(
            cur, "PROJETO", PROJETOS[i % 20] + (" (fase 2)" if i >= 20 else ""), (60, 180), "projeto_area_estudos",
            lambda inicio: {"min_membros": min_membros, "max_membros": min_membros + R.randint(2, 4),
                            "id_chamada": chamadas.get(semestre(inicio))})
        for tipo in R.sample(["artigo", "documentacao", "pratico", "evento"], R.randint(1, 2)):
            inserir(cur, "projeto_tipo", {"id_atividade": projeto.id, "tipo": tipo})
        atividades.append(projeto)

        nome_ae, sigla = AEXS[i % len(AEXS)]
        atividades.append(criar_atividade(
            cur, "OFERECIMENTO_AEX", f"{sigla} - {nome_ae}", (30, 120), "oferecimento_aex",
            lambda inicio: {"periodo": semestre(inicio), "vagas": R.choice([20, 30, 40, 60]),
                            "carga_horaria": Decimal(R.choice([20, 30, 40, 60])), "id_ae": aex_ids[i % len(AEXS)]},
            JANELA_PROXIMA if i >= 36 else JANELA_PADRAO))
    return atividades


# ===================================================================== participações

def situacao_da_participacao(status_atividade: str, horas_previstas: int) -> dict:
    """Status, presença, horas e conclusão coerentes com o momento da atividade."""
    if status_atividade == "cancelada":
        return {"status": "cancelado"}
    if status_atividade == "planejada":
        return {"status": R.choice(["inscrito", "confirmado"])}
    if status_atividade == "em_andamento":
        return {"status": R.choices(["confirmado", "desistente"], [9, 1])[0], "presente": True,
                "horas": Decimal(R.randint(1, horas_previstas))}
    sorteio = R.random()  # atividade concluída
    if sorteio < 0.75:
        return {"status": "concluido", "presente": True, "horas": Decimal(horas_previstas),
                "frequencia": Decimal(R.randint(75, 100)), "concluiu": True}
    if sorteio < 0.85:
        return {"status": "desistente", "presente": False, "frequencia": Decimal(R.randint(0, 40)), "concluiu": False}
    if sorteio < 0.93:
        return {"status": "cancelado"}
    return {"status": "confirmado", "presente": False, "frequencia": Decimal(R.randint(0, 60)), "concluiu": False}


class Inscricoes:
    """Registra participações sem repetir (pessoa, atividade, papel) e guarda as que geram certificado."""

    def __init__(self, cur, papel: dict[str, int]):
        self.cur, self.papel = cur, papel
        self.registradas: set[tuple] = set()
        self.com_certificado: list[tuple[int, Decimal, date]] = []  # (id_participacao, horas, fim da atividade)

    def inscrever(self, id_pessoa: int, atividade: Atividade, papel: str, horas_previstas: int) -> bool:
        """Devolve se a inscrição ficou válida (não desistente nem cancelada)."""
        if (id_pessoa, atividade.id, papel) in self.registradas:
            return False
        self.registradas.add((id_pessoa, atividade.id, papel))
        situacao = situacao_da_participacao(atividade.status, horas_previstas)
        # Quem conduz a atividade não desiste nem cancela (só sai se a atividade for cancelada)
        while papel != "Participante" and atividade.status != "cancelada" and situacao["status"] in ("desistente", "cancelado"):
            situacao = situacao_da_participacao(atividade.status, horas_previstas)
        linha = {"id_pessoa": id_pessoa, "id_atividade": atividade.id, "id_papel": self.papel[papel],
                 "data_inscricao": atividade.inicio - timedelta(days=R.randint(1, 30)), **situacao}
        id_participacao = inserir(self.cur, "participacao", linha, "id_participacao")
        if linha.get("concluiu") and papel in ("Participante", "Palestrante"):
            self.com_certificado.append((id_participacao, linha["horas"], atividade.fim))
        return linha["status"] not in ("desistente", "cancelado")


def inscrever_equipe_do_projeto(insc: Inscricoes, projeto: Atividade, disponiveis: list[int]) -> list[int]:
    """1 supervisor e o resto participantes. Devolve os participantes que seguem no projeto (quem pega tarefa)."""
    equipe = R.sample(disponiveis, min(len(disponiveis), R.randint(4, 8)))
    papeis = ["Supervisor"] + ["Participante"] * len(equipe)
    validos = [p for p, papel in zip(equipe, papeis) if insc.inscrever(p, projeto, papel, 40)]
    return [p for p in validos if p != equipe[0]]


def inscrever_membros_internos(insc: Inscricoes, atividade: Atividade, disponiveis: list[int]) -> None:
    """Reuniões e atividades de setor: só membros (RN04)."""
    horas = 2 if atividade.subtipo == "REUNIAO" else 8
    presentes = R.sample(disponiveis, min(len(disponiveis), R.randint(4, 12)))
    for id_pessoa, papel in zip(presentes, ["Organizador"] + ["Participante"] * len(presentes)):
        insc.inscrever(id_pessoa, atividade, papel, horas)


def inscrever_publico_do_evento(insc: Inscricoes, evento: Atividade, disponiveis: list[int],
                                colaboradores: list[int], externos: list[int]) -> None:
    publico = R.sample(disponiveis, 5) + R.sample(colaboradores, 5) + R.sample(externos, R.randint(5, 15))
    palestrantes = R.sample(colaboradores, R.randint(1, 2))
    for id_pessoa in palestrantes:
        insc.inscrever(id_pessoa, evento, "Palestrante", 4)
    insc.inscrever(palestrantes[0], evento, "Participante", 4)  # mesma pessoa em dois papéis
    insc.inscrever(R.choice(disponiveis), evento, "Organizador", 6)
    for id_pessoa in publico:
        insc.inscrever(id_pessoa, evento, "Participante", 4)


def inscrever_turma_da_aex(insc: Inscricoes, oferecimento: Atividade, disponiveis: list[int],
                           colaboradores: list[int], externos: list[int]) -> None:
    equipe = R.sample(disponiveis, R.randint(2, 5))
    for id_pessoa in equipe:
        insc.inscrever(id_pessoa, oferecimento, "Instrutor", 30)
    insc.inscrever(equipe[0], oferecimento, "Participante", 30)  # membro da equipe que também assiste
    for id_pessoa in R.sample(externos, R.randint(8, 15)) + R.sample(colaboradores, 3) + R.sample(disponiveis, 2):
        insc.inscrever(id_pessoa, oferecimento, "Participante", 30)


def inscrever_participantes(insc: Inscricoes, atividades: list[Atividade], membros: list[Membro],
                            colaboradores: list[int], externos: list[int]) -> dict[int, list[int]]:
    """Devolve {id do projeto: membros da equipe}."""
    equipes = {}
    for atividade in atividades:
        disponiveis = membros_ativos_em(membros, atividade.inicio) or [m.id for m in membros[:len(VETERANOS)]]
        match atividade.subtipo:
            case "PROJETO":
                equipes[atividade.id] = inscrever_equipe_do_projeto(insc, atividade, disponiveis)
            case "REUNIAO" | "ATIVIDADE_SETOR":
                inscrever_membros_internos(insc, atividade, disponiveis)
            case "EVENTO":
                inscrever_publico_do_evento(insc, atividade, disponiveis, colaboradores, externos)
            case "OFERECIMENTO_AEX":
                inscrever_turma_da_aex(insc, atividade, disponiveis, colaboradores, externos)
    return equipes


def emitir_certificados(cur, concluidas: list[tuple[int, Decimal, date]]) -> None:
    for id_participacao, horas, fim in concluidas:
        inserir(cur, "certificado", {
            "id_participacao": id_participacao,
            "codigo_validacao": f"HYPE-{id_participacao:06d}-{R.randrange(16**6):06X}",
            "data_emissao": min(fim + timedelta(days=7), HOJE), "carga_horaria": horas})


# ===================================================================== feedback, requisitos, tarefas

def registrar_feedbacks(cur, atividades: list[Atividade]) -> None:
    """Só oferecimentos de AEX já iniciados; ~10% ficam sem feedback e ~8% das notas são nulas."""
    for a in atividades:
        if a.subtipo != "OFERECIMENTO_AEX" or a.status not in ("concluida", "em_andamento") or R.random() >= 0.9:
            continue
        for _ in range(R.randint(3, 8)):
            nota = None if R.random() < 0.08 else R.choices(range(11), [1, 1, 1, 2, 2, 4, 5, 8, 10, 9, 7])[0]
            inserir(cur, "feedback", {"id_atividade": a.id, "data": data_aleatoria(a.inicio, min(a.fim, HOJE)),
                                      "nota": nota, "comentario": R.choice(COMENTARIOS),
                                      "origem": R.choice(["formulario", "email", "presencial"])})


def criar_requisitos(cur, atividades: list[Atividade]) -> None:
    """Projetos, eventos e AEX exigem de 1 a 4 requisitos; os 20 primeiros da lista saem com mais frequência."""
    requisitos = [inserir(cur, "requisito", {"nome": n, "descricao": f"Conhecimento em {n}"}, "id_requisito")
                  for n in REQUISITOS]
    sorteaveis = requisitos[:20] * 2 + requisitos[20:]
    for a in atividades:
        if a.subtipo not in ("PROJETO", "EVENTO", "OFERECIMENTO_AEX"):
            continue
        for id_requisito in sorted(set(R.sample(sorteaveis, R.randint(1, 4)))):
            inserir(cur, "atividade_requisito", {"id_atividade": a.id, "id_requisito": id_requisito,
                                                 "nivel": None if R.random() < 0.15 else R.randint(1, 5),
                                                 "obrigatorio": R.random() < 0.4})


def criar_tarefas(cur, atividades: list[Atividade], equipes: dict[int, list[int]]) -> None:
    """De 2 a 5 tarefas por projeto, com status coerente com o andamento do projeto."""
    for projeto in (a for a in atividades if a.subtipo == "PROJETO" and a.status != "cancelada"):
        equipe = equipes[projeto.id]
        for k in range(R.randint(2, 5)):
            prazo = data_aleatoria(projeto.inicio, projeto.fim)
            feita = projeto.status == "concluida" or (
                projeto.status == "em_andamento" and prazo < HOJE and R.random() < 0.7)
            if feita:
                status = "concluida"
            elif projeto.status == "em_andamento" and R.random() < 0.5:
                status = "em_andamento"
            else:
                status = "a_fazer"
            inserir(cur, "tarefa", {
                "id_atividade": projeto.id,
                "id_membro": R.choice(equipe) if equipe and R.random() > 0.1 else None,
                "titulo": R.choice(TAREFAS),
                "prazo": prazo, "status": status,
                "data_conclusao": min(data_aleatoria(projeto.inicio, prazo + timedelta(days=10)), HOJE) if feita else None,
            })


# ===================================================================== divulgação e finanças

def publicar_posts(cur, atividades: list[Atividade]) -> None:
    """60 posts; os 3 primeiros sem data e os 3 últimos sem atividade divulgada."""
    divulgaveis = [a for a in atividades if a.subtipo in ("EVENTO", "OFERECIMENTO_AEX", "PROJETO") and a.inicio <= HOJE]
    for i in range(60):
        rede = R.choice(["instagram", "instagram", "linkedin", "youtube"])
        publicacao = None if i < 3 else data_aleatoria(date(2023, 2, 1), HOJE)
        views = R.randint(200, 20000) if rede == "youtube" else R.randint(100, 8000)
        id_post = inserir(cur, "post", {
            "url": f"https://{rede}.com/hype/{i + 1}", "rede": rede, "data_publicacao": publicacao,
            "atualizado_em": datetime.combine(publicacao or HOJE, time(12), timezone.utc),
            "visualizacoes": views, "curtidas": int(views * R.uniform(0.02, 0.15)),
            "comentarios": int(views * R.uniform(0, 0.02)), "compartilhamentos": int(views * R.uniform(0, 0.03)),
        }, "id_post")
        if 3 <= i < 57:
            mais_proximas = sorted(divulgaveis, key=lambda a: abs((a.inicio - publicacao).days))[:6]
            for a in R.sample(mais_proximas, R.randint(1, 3)):
                inserir(cur, "post_atividade", {"id_post": id_post, "id_atividade": a.id})


def criar_parceiros(cur, atividades: list[Atividade]) -> list[int]:
    """40 parceiros ligados a eventos e AEX. Devolve os ids dos patrocinadores."""
    abertas_ao_publico = [a for a in atividades if a.subtipo in ("EVENTO", "OFERECIMENTO_AEX")]
    prefixos = ["Nexo", "Alfa", "Vetor", "Órbita", "Pixel", "Quantum", "Atlas", "Lumen", "Delta", "Kairos"]
    sufixos = ["Analytics", "Data Labs", "IA", "Educação"]
    patrocinadores = []
    for i in range(40):
        tipo = ["patrocinador", "apoiador", "instituição parceira", "fornecedor"][i % 4]
        id_parceiro = inserir(cur, "parceiro", {"nome": f"{prefixos[i % 10]} {sufixos[i // 10]}", "tipo": tipo,
                                                "contato": f"contato{i + 1}@exemplo.com"}, "id_parceiro")
        if tipo == "patrocinador":
            patrocinadores.append(id_parceiro)
        for a in R.sample(abertas_ao_publico, R.randint(1, 3)):
            inserir(cur, "parceiro_atividade", {"id_parceiro": id_parceiro, "id_atividade": a.id})
    return patrocinadores


def registrar_lancamentos(cur, patrocinadores: list[int]) -> None:
    """80 lançamentos: 1/3 receitas de patrocinadores, o resto despesas."""
    for i in range(80):
        receita = i % 3 == 0
        inserir(cur, "lancamento", {
            "id_parceiro": R.choice(patrocinadores) if receita else None,
            "tipo": "receita" if receita else "despesa",
            "valor": Decimal(R.randint(5000, 300000)) / 100,
            "data": data_aleatoria(date(2023, 1, 1), HOJE),
            "categoria": R.choice(["patrocínio", "doação"]) if receita else R.choice(
                ["coffee break", "impressão", "brindes", "infraestrutura", "transporte"]),
            "descricao": "Lançamento gerado pelo seed",
        })


# ===================================================================== processo seletivo

def registrar_candidaturas(cur, processos: list[Processo], membros: list[Membro], nao_membros: list[int]) -> None:
    """Quem virou membro logo depois de um processo foi aprovado nas duas etapas dele;
    os outros candidatos são não membros que podem passar só da primeira etapa."""
    for processo in processos:
        aprovados = [m.id for m in membros[len(VETERANOS):]
                     if processo.inicio < m.entrada <= processo.inicio + timedelta(days=70)]
        outros = R.sample(nao_membros, R.randint(6, 12))
        for id_pessoa in aprovados + outros:
            aprovado_no_processo = id_pessoa in aprovados
            passou_no_iniciante = aprovado_no_processo or R.random() < 0.4
            candidatura = {"id_pessoa": id_pessoa, "id_processo": processo.id}
            inserir(cur, "candidata_se", {
                **candidatura, "etapa": "case_iniciante",
                "status": "aprovado" if passou_no_iniciante else R.choice(["reprovado", "desistente"]),
                "data": processo.inicio + timedelta(days=R.randint(1, 10))})
            if passou_no_iniciante:
                inserir(cur, "candidata_se", {
                    **candidatura, "etapa": "case_avancado",
                    "status": "aprovado" if aprovado_no_processo else "reprovado",
                    "data": processo.inicio + timedelta(days=R.randint(20, 40))})


# ===================================================================== execução

def popular_banco(cur) -> None:
    cargo = criar_cargos(cur)
    setor = criar_setores(cur)
    papel = criar_papeis(cur)
    expertises = criar_areas_e_expertises(cur)
    chamadas = criar_chamadas_ae(cur)
    aex_ids = criar_atividades_extensao(cur)
    processos = criar_processos_seletivos(cur)

    pessoas = criar_pessoas(cur)
    membros = criar_membros(cur, pessoas, processos)
    colaboradores = criar_colaboradores(cur, pessoas)
    externos = [pessoas[i] for i in EXTERNOS]
    atribuir_expertises(cur, pessoas, expertises)

    criar_ocupacoes(cur, membros, setor, cargo)

    atividades = criar_atividades(cur, setor, chamadas, aex_ids)
    inscricoes = Inscricoes(cur, papel)
    equipes = inscrever_participantes(inscricoes, atividades, membros, colaboradores, externos)
    emitir_certificados(cur, inscricoes.com_certificado)

    registrar_feedbacks(cur, atividades)
    criar_requisitos(cur, atividades)
    criar_tarefas(cur, atividades, equipes)

    publicar_posts(cur, atividades)
    patrocinadores = criar_parceiros(cur, atividades)
    registrar_lancamentos(cur, patrocinadores)

    ids_membros = {m.id for m in membros}
    registrar_candidaturas(cur, processos, membros, [p for p in externos + colaboradores if p not in ids_membros])


if __name__ == "__main__":
    with psycopg.connect(settings.conninfo) as conn, conn.cursor() as cur:
        popular_banco(cur)
    print(">> Seed aplicado")
