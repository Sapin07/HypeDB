import random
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
    "Acadêmico": "Projetos de estudo, artigos e cursos",
    "Eventos": "Organização de workshops, palestras e hackathons",
    "Gestão de Pessoas": "Processo seletivo, integração e acompanhamento dos membros",
    "Diretoria": "Diretores de todos os setores",
    "AEX": "Coordenação das atividades de extensão (só diretores)",
}
PAPEIS = {
    "Diretor": "Planeja a atividade",
    "Supervisor": "Supervisiona a execução",
    "Membro": "Executa as atividades",
    "Participante": "Público da atividade",
    "ParticipanteAEX": "Equipe que constrói e ministra a AEX",
    "Palestrante": "Apresenta conteúdo",
}
AREAS = {
    "Desenvolvimento Web": ["React", "Vue.js", "Node.js", "FastAPI", "Django", "HTML e CSS", "TypeScript"],
    "Dados e IA": ["Pandas", "Machine Learning", "Deep Learning", "Visualização de Dados", "Estatística", "SQL", "NLP"],
    "Infraestrutura e DevOps": ["Docker", "Kubernetes", "Linux", "CI/CD", "AWS", "Redes de Computadores", "Terraform"],
    "Design e UX": ["Figma", "UX Research", "Prototipação", "Acessibilidade", "Design System", "UI Design"],
    "Segurança": ["Pentest", "Criptografia", "Segurança Web", "Forense Digital", "Hardening"],
    "Engenharia de Software": ["Testes Automatizados", "Arquitetura de Software", "Git", "Scrum", "Clean Code", "APIs REST",
                               "Modelagem de Banco de Dados", "Java"],
}
REQUISITOS = ["Python", "SQL", "PostgreSQL", "JavaScript", "TypeScript", "React", "Node.js", "Git", "Docker", "Linux",
              "HTML e CSS", "Pandas", "Machine Learning", "Estatística", "Figma", "Excel", "Power BI", "Java", "C", "C++",
              "Redes de Computadores", "Segurança da Informação", "APIs REST", "FastAPI", "Django", "Testes Automatizados",
              "AWS", "Kubernetes", "Scrum", "Kanban", "LaTeX", "Escrita Científica", "Inglês Técnico",
              "Lógica de Programação", "Estruturas de Dados", "Algoritmos", "Matemática Discreta", "UX Research",
              "Acessibilidade Web", "Visualização de Dados"]
TEMAS = ["Python", "Ciência de Dados", "React", "Git e GitHub", "Docker", "Machine Learning", "Segurança Web",
         "Carreira em TI", "UX Design", "Banco de Dados", "APIs REST", "Cloud", "Linux", "Algoritmos", "IA Generativa"]
AEXS = [("Introdução à Programação com Python", "IPP"), ("Ciência de Dados para Iniciantes", "CDI"),
        ("Desenvolvimento Web do Zero", "DWEB"), ("Inclusão Digital", "INDI"), ("Lógica para o Ensino Médio", "LEM")]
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

def criar_pessoas(cur) -> list[int]:
    pessoas = []
    for i in range(TOTAL_PESSOAS):
        nome = f"{NOMES[i % 30]} {SOBRENOMES[(i * 7) % 20]} {SOBRENOMES[(i * 3 + 5) % 20]}"
        pessoas.append(inserir(cur, "pessoa", {
            "nome": nome,
            "email": f"{nome.split()[0].lower()}.{i}@exemplo.com",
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

def criar_mandatos_de_diretor(cur, veteranos: list[int], setor: dict, cargo: dict) -> None:
    for ano in range(2023, 2027):
        inicio, fim = date(ano, 1, 1), date(ano, 12, 31)
        ano_atual = ano == 2026
        diretores_do_ano = R.sample(veteranos[:16], len(SETORES_OPERACIONAIS))
        for k, (nome_setor, id_membro) in enumerate(zip(SETORES_OPERACIONAIS, diretores_do_ano)):
            mandato = {"id_membro": id_membro, "id_cargo": cargo["Diretor"], "data_inicio": inicio}
            inserir(cur, "ocupa", {**mandato, "id_setor": setor[nome_setor], "data_fim": None if ano_atual else fim})
            inserir(cur, "ocupa", {**mandato, "id_setor": setor["Diretoria"],
                                   "data_fim": None if ano_atual and k == 0 else fim})
        inserir(cur, "ocupa", {"id_membro": veteranos[16 + ano - 2023], "id_setor": setor["AEX"],
                               "id_cargo": cargo["Diretor"], "data_inicio": inicio, "data_fim": None if ano_atual else fim})


def alocar_membros_em_setores(cur, membros: list[Membro], setor: dict, cargo: dict) -> None:
    """Cada membro não veterano fica num setor operacional, do ingresso até a saída (~20% supervisores)."""
    for m in membros[len(VETERANOS):]:
        inserir(cur, "ocupa", {"id_membro": m.id, "id_setor": setor[R.choice(SETORES_OPERACIONAIS)],
                               "id_cargo": cargo["Supervisor" if R.random() < 0.2 else "Membro"],
                               "data_inicio": m.entrada, "data_fim": m.saida})


# ===================================================================== atividades

def status_pela_data(inicio: date, fim: date) -> str:
    if R.random() < 0.05:
        return "cancelada"
    if fim < HOJE:
        return "concluida"
    return "em_andamento" if inicio <= HOJE else "planejada"


def criar_atividade(cur, subtipo: str, nome: str, duracao_dias: tuple[int, int], tabela_subclasse: str,
                    dados_subclasse) -> Atividade:
    """Insere atividade + subclasse (RN03). `dados_subclasse(inicio)` monta as colunas da subclasse."""
    inicio = data_aleatoria(date(2023, 2, 1), date(2027, 2, 28))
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
    for i in range(40):
        tipo_evento = R.choice(["Workshop", "Palestra", "Hackathon", "Meetup", "Minicurso"])
        atividades.append(criar_atividade(
            cur, "EVENTO", f"{tipo_evento} de {R.choice(TEMAS)}", (0, 2), "evento",
            lambda _: {"tipo_evento": tipo_evento, "capacidade": R.choice([30, 50, 80, 120, 200])}))

        id_setor = R.choice([None, *[setor[s] for s in SETORES_OPERACIONAIS]])  # None = Reunião Geral
        atividades.append(criar_atividade(
            cur, "REUNIAO", "Reunião Geral" if id_setor is None else f"Reunião de setor #{i + 1}", (0, 0), "reuniao",
            lambda _: {"pauta": R.choice(["Planejamento do semestre", "Retrospectiva", "Alinhamento de projetos",
                                          "Orçamento", "Próximos eventos"]),
                       "link_ata": f"https://docs.exemplo.com/ata/{i}", "id_setor": id_setor}))

        atividades.append(criar_atividade(
            cur, "ATIVIDADE_SETOR", f"{R.choice(['Planejamento', 'Treinamento', 'Revisão', 'Dinâmica'])} interno #{i + 1}",
            (0, 30), "atividade_setor",
            lambda _: {"tipo": R.choice(["Planejamento", "Treinamento", "Revisão", "Dinâmica"]),
                       "id_setor": setor[R.choice(SETORES_OPERACIONAIS)]}))

        min_membros = R.randint(2, 4)
        projeto = criar_atividade(
            cur, "PROJETO", f"Projeto de {R.choice(TEMAS)} #{i + 1}", (60, 180), "projeto_area_estudos",
            lambda inicio: {"min_membros": min_membros, "max_membros": min_membros + R.randint(2, 4),
                            "id_chamada": chamadas.get(semestre(inicio))})
        for tipo in R.sample(["artigo", "documentacao", "pratico", "evento"], R.randint(1, 2)):
            inserir(cur, "projeto_tipo", {"id_atividade": projeto.id, "tipo": tipo})
        atividades.append(projeto)

        nome_ae, sigla = AEXS[i % len(AEXS)]
        atividades.append(criar_atividade(
            cur, "OFERECIMENTO_AEX", f"{sigla} - {nome_ae}", (30, 120), "oferecimento_aex",
            lambda inicio: {"periodo": semestre(inicio), "vagas": R.choice([20, 30, 40, 60]),
                            "carga_horaria": Decimal(R.choice([20, 30, 40, 60])), "id_ae": aex_ids[i % len(AEXS)]}))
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

    def inscrever(self, id_pessoa: int, atividade: Atividade, papel: str, horas_previstas: int) -> None:
        if (id_pessoa, atividade.id, papel) in self.registradas:
            return
        self.registradas.add((id_pessoa, atividade.id, papel))
        linha = {"id_pessoa": id_pessoa, "id_atividade": atividade.id, "id_papel": self.papel[papel],
                 "data_inscricao": atividade.inicio - timedelta(days=R.randint(1, 30)),
                 **situacao_da_participacao(atividade.status, horas_previstas)}
        id_participacao = inserir(self.cur, "participacao", linha, "id_participacao")
        if linha.get("concluiu") and papel in ("Participante", "Palestrante"):
            self.com_certificado.append((id_participacao, linha["horas"], atividade.fim))


def inscrever_equipe_do_projeto(insc: Inscricoes, projeto: Atividade, disponiveis: list[int]) -> list[int]:
    """1 diretor, 1 supervisor e o resto membros. Devolve os membros (quem pega tarefa)."""
    equipe = R.sample(disponiveis, min(len(disponiveis), R.randint(4, 8)))
    for id_pessoa, papel in zip(equipe, ["Diretor", "Supervisor"] + ["Membro"] * len(equipe)):
        insc.inscrever(id_pessoa, projeto, papel, 40)
    return equipe[2:]


def inscrever_membros_internos(insc: Inscricoes, atividade: Atividade, disponiveis: list[int]) -> None:
    """Reuniões e atividades de setor: só membros (RN04)."""
    horas = 2 if atividade.subtipo == "REUNIAO" else 8
    for id_pessoa in R.sample(disponiveis, min(len(disponiveis), R.randint(4, 12))):
        insc.inscrever(id_pessoa, atividade, "Membro", horas)


def inscrever_publico_do_evento(insc: Inscricoes, evento: Atividade, disponiveis: list[int],
                                colaboradores: list[int], externos: list[int]) -> None:
    publico = R.sample(disponiveis, 5) + R.sample(colaboradores, 5) + R.sample(externos, R.randint(5, 15))
    palestrantes = R.sample(colaboradores, R.randint(1, 2))
    for id_pessoa in palestrantes:
        insc.inscrever(id_pessoa, evento, "Palestrante", 4)
    insc.inscrever(palestrantes[0], evento, "Participante", 4)  # mesma pessoa em dois papéis
    insc.inscrever(R.choice(disponiveis), evento, "Membro", 6)  # organizador
    for id_pessoa in publico:
        insc.inscrever(id_pessoa, evento, "Participante", 4)


def inscrever_turma_da_aex(insc: Inscricoes, oferecimento: Atividade, disponiveis: list[int],
                           colaboradores: list[int], externos: list[int]) -> None:
    """Equipe (ParticipanteAEX) + público (Participante), em sua maioria da comunidade externa."""
    equipe = R.sample(disponiveis, R.randint(2, 5))
    for id_pessoa in equipe:
        insc.inscrever(id_pessoa, oferecimento, "ParticipanteAEX", 30)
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
    for projeto in (a for a in atividades if a.subtipo == "PROJETO"):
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
                "titulo": R.choice(["Levantar referências", "Escrever seção", "Implementar protótipo", "Revisar texto",
                                    "Preparar apresentação", "Testar entrega", "Montar slides"]) + f" #{k + 1}",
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
    sufixos = ["Tecnologia", "Labs", "Sistemas", "Educação"]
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

    criar_mandatos_de_diretor(cur, [pessoas[i] for i in VETERANOS], setor, cargo)
    alocar_membros_em_setores(cur, membros, setor, cargo)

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
