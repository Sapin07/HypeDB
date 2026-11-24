# Consultas analíticas do HypeDB (RC01–RC09)

Contrato das consultas analíticas da Entrega 2 (ACH2004, seção 1.4): para cada requisito de
consulta (RC), o SQL, os parâmetros, as colunas da resposta e os casos de borda. O SQL fica em
`backend/db/queries/`, os models em `backend/app/models/consultas.py` e os tipos TypeScript em
`frontend/src/interfaces/consultas.ts`. As rotas (URLs), os services, o seed e as telas são
decisão e trabalho dos outros membros do time; este documento só define o contrato.

> Estado: as nove consultas (RC01 a RC09, em 14 arquivos SQL) estão escritas e testadas contra um
> Postgres 16 descartável. As premissas ainda abertas estão na seção "Premissas a confirmar".

## Como usar

### Back (services e rotas)
- O SQL de cada consulta é um arquivo em `backend/db/queries/`, com parâmetros nomeados. As colunas
  têm o mesmo nome dos campos do model `...Linha` de `backend/app/models/consultas.py`, então o
  service é uma chamada ao helper que já existe, sem mapeamento:

  ```python
  # backend/app/services/consultas.py (exemplo; o arquivo é do back)
  from pathlib import Path
  from app.models.consultas import RC09ImpactoAexLinha, RC09ImpactoAexParams
  from app.services.db import fetch_all

  SQL = (Path(__file__).resolve().parents[2] / "db" / "queries" / "rc09_impacto_aex.sql").read_text(encoding="utf-8")

  async def impacto_aex(conn, params: RC09ImpactoAexParams) -> list[RC09ImpactoAexLinha]:
      return await fetch_all(conn, SQL, params.model_dump(), RC09ImpactoAexLinha)
  ```
- Os models `...Params` validam a entrada como o FastAPI faria e servem direto como grupo de query
  params (`Annotated[RC09ImpactoAexParams, Query()]`). Assim o Swagger documenta os filtros.
- **As URLs e os códigos HTTP são decisão do back.** Em especial: id inexistente nas consultas por
  pessoa (RC01) e por evento (RC05) devolve lista vazia, e a rota decide se vira 404.
- O SQL é a fonte única. Se o back preferir SQL inline, deve copiar o conteúdo e manter as duas
  cópias iguais; os testes só cobrem os arquivos.
- Cada consulta é independente: nenhuma depende de view, função ou mudança no schema.

### Seed
Os testes usam um fixture próprio (`backend/tests/consultas/fixture_consultas.sql`), que **não**
substitui o seed. Para as telas mostrarem algo útil, o seed deveria:
- Registrar quem assiste ao curso de uma AEX com o papel **`Participante`** (tabela `papel`): o
  RC09 o procura pelo nome. A equipe que constrói a AEX usa **`ParticipanteAEX`** e não conta no
  RC09. Se `Participante` for criado como cargo, o RC09 não encontra o público.
- Gravar cada item da lista do Hype onde ele mora (confirmado): `Diretor`, `Supervisor` e `Membro`
  em `cargo`; `Participante`, `ParticipanteAEX` e `Palestrante` em `papel`; o Professor Tutor como
  `colaborador` (tipo de vínculo `Professor Tutor`); o Patrocinador como `parceiro` (tipo
  `patrocinador`), ligado às atividades por `parceiro_atividade`. `Diretor`, `Supervisor` e
  `Membro` existem também em `papel`: na participação de um projeto, o diretor (planeja), o
  supervisor (supervisiona) e os membros (fazem as atividades) entram com o papel da sua função.
- Usar as redes **em minúsculas**: `youtube`, `instagram` e `linkedin`.
- Manter o cargo `Diretor` como o de id 1 (o índice `uq_ocupa_diretor_ativo` do schema depende
  disso) e inserir `Diretor` antes dos demais cargos.
- Cobrir os cenários que as consultas tratam: membro sem nenhuma participação; ex-membro; pessoa
  que é membro e colaboradora; participantes externos em evento e em AEX; inscrição cancelada e
  desistência; a mesma pessoa em dois papéis na mesma atividade; empate em rankings; troca de
  diretor num setor; post que divulga mais de uma atividade; post sem data; post sem atividade;
  posts com redes em caixas diferentes; feedbacks nas três faixas e um sem nota; oferecimento de
  AEX sem feedback e outro sem participantes; membro da equipe de AEX (`ParticipanteAEX`) que
  também assiste ao curso; projeto com a equipe registrada como participações (diretor,
  supervisor e membros); requisito sem nível.

### Front (interfaces, hooks, gráficos e telas)
- Os tipos estão em `frontend/src/interfaces/consultas.ts` (o arquivo pode ser movido para a
  estrutura de pastas do front; nada o importa). Espelham os models do back.
- Os JSON de `docs/exemplos/` têm o formato `{"consulta", "params", "linhas"}` e servem de mock
  para os gráficos e as tabelas.
- As respostas do RC08 são arrays de objetos planos, prontos para o `dataset.source` do ECharts.
  A série por mês vem em formato longo (uma linha por mês e rede); o hook pivota por rede e
  completa os meses sem posts, se o gráfico precisar.
- Campos `null` significam "sem dado" (por exemplo, nota média de um oferecimento sem feedback):
  mostre "sem dados", e não 0. Percentuais vêm de 0 a 100.
- A classificação positivo, neutro e negativo é feita no SQL (RN07). Não repita os cortes no front.

## Mapa dos requisitos

| Requisito de consulta | Requisitos funcionais que atende | Arquivos SQL |
|---|---|---|
| RC01 | RF1, RF14, RF17 | `rc01_historico_pessoa.sql` |
| RC02 | RF2, RF17 | `rc02_top_participacao.sql` |
| RC03 | RF3 | `rc03_menos_participacao.sql` |
| RC04 | RF4, RF18 | `rc04_atuacao_por_papel.sql`, `rc04_atuacao_por_cargo.sql` |
| RC05 | RF5, RF6, RF14 | `rc05_eventos_recentes.sql`, `rc05_participantes_evento.sql` |
| RC06 | RF7 | `rc06_requisitos_demandados.sql` |
| RC07 | RF8 | `rc07_pessoas_por_expertise.sql` |
| RC08 | RF9, RF10, RF11 | `rc08_por_rede.sql`, `rc08_por_mes.sql`, `rc08_por_atividade.sql`, `rc08_top_posts.sql` |
| RC09 | RF12, RF13 | `rc09_impacto_aex.sql` |

O cadastro e a atualização (RF10, RF15, RF16, RF19, RF20, RF21 e o CRUD em geral) ficam nos
services de CRUD que já existem; esta tarefa cobre só as consultas analíticas.

## Arquivos e models por consulta

| RC | Arquivo SQL | Model Pydantic (`app/models/consultas.py`) | Estado |
|---|---|---|---|
| RC01 | `rc01_historico_pessoa.sql` | `RC01HistoricoPessoaParams`, `RC01HistoricoPessoaLinha` | pronta |
| RC02 | `rc02_top_participacao.sql` | `RC02TopParticipacaoParams`, `RC02TopParticipacaoLinha` | pronta |
| RC03 | `rc03_menos_participacao.sql` | `RC03MenosParticipacaoParams`, `RC03MenosParticipacaoLinha` | pronta |
| RC04 | `rc04_atuacao_por_papel.sql` | `RC04AtuacaoPorPapelParams`, `RC04AtuacaoPorPapelLinha` | pronta |
| RC04 | `rc04_atuacao_por_cargo.sql` | `RC04AtuacaoPorCargoParams`, `RC04AtuacaoPorCargoLinha` | pronta |
| RC05 | `rc05_eventos_recentes.sql` | `RC05EventosRecentesParams`, `RC05EventosRecentesLinha` | pronta |
| RC05 | `rc05_participantes_evento.sql` | `RC05ParticipantesEventoParams`, `RC05ParticipantesEventoLinha` | pronta |
| RC06 | `rc06_requisitos_demandados.sql` | `RC06RequisitosDemandadosParams`, `RC06RequisitosDemandadosLinha` | pronta |
| RC07 | `rc07_pessoas_por_expertise.sql` | `RC07PessoasPorExpertiseParams`, `RC07PessoasPorExpertiseLinha` | pronta |
| RC08 | `rc08_por_rede.sql` | `RC08PorRedeParams`, `RC08PorRedeLinha` | pronta |
| RC08 | `rc08_por_mes.sql` | `RC08PorMesParams`, `RC08PorMesLinha` | pronta |
| RC08 | `rc08_por_atividade.sql` | `RC08PorAtividadeParams`, `RC08PorAtividadeLinha` | pronta |
| RC08 | `rc08_top_posts.sql` | `RC08TopPostsParams`, `RC08TopPostsLinha` | pronta |
| RC09 | `rc09_impacto_aex.sql` | `RC09ImpactoAexParams`, `RC09ImpactoAexLinha` | pronta |

Os exemplos de resposta para os mocks do front ficam em `docs/exemplos/<consulta>.json`.

## Convenções

### SQL
- Um arquivo por consulta, `backend/db/queries/rcNN_nome.sql`, com cabeçalho (RC, objetivo,
  parâmetros, tabelas usadas), CTEs nomeadas, um comentário curto por bloco e sem `SELECT *`.
- Parâmetros nomeados no estilo psycopg, `%(nome)s`. Filtro opcional é `NULL`, sempre com cast
  explícito e sem `::`, por exemplo `(CAST(%(de)s AS date) IS NULL OR ...)`. Se o time migrar
  para SQLAlchemy `text()`, a troca é mecânica (`%(x)s` vira `:x`).
- Nenhum outro caractere de porcentagem nos arquivos, nem em comentários: o psycopg o
  interpreta como início de parâmetro.
- Contagens são `int`; médias e somas com casas decimais saem como `double precision`.
  Percentuais vão de 0 a 100 e viram `NULL` quando o denominador é 0.
- Colunas em snake_case, com o mesmo nome dos campos do model Pydantic (o `fetch_all` do back
  usa `class_row`). Datas em ISO.
- Parâmetros escalares (sem listas), para virar query string simples e funcionar no Swagger.

### Regras comuns
- **Período** (`de`/`ate`): inclusivo, cada ponta opcional. A atividade entra se o intervalo
  `data_inicio`..`COALESCE(data_fim, data_inicio)` cruza o período (mesmo critério de
  `AtividadeService.search`). Posts usam `data_publicacao`; feedbacks usam `feedback.data`.
- **Participação válida**: `status NOT IN ('cancelado', 'desistente')`. "Participações" conta
  atividades distintas (dois papéis na mesma atividade contam uma vez); `horas` soma todas as
  linhas. Exceção: o RC09 conta desistentes como inscritos, porque a taxa de conclusão precisa
  deles no denominador.
- **Rankings**: coluna `posicao` por `RANK()`, desempate por `nome` e depois `id_pessoa`.
  `limite` padrão 10, entre 1 e 100.
- **Rede social**: comparada e devolvida como `lower(btrim(post.rede))`.
- **Engajamento** = curtidas + comentários + compartilhamentos;
  `taxa_engajamento_pct` = engajamento / visualizações × 100 (`NULL` se não há visualizações).
- **Indicadores não são armazenados** (RN07): contagens, percentuais e a classificação
  positivo/neutro/negativo são sempre calculados na consulta.

### Testes
Os SQL são testados contra um Postgres descartável, `hypedb_test`, que o próprio teste cria e
remove. O banco `hypedb` nunca é aberto. Com o banco do projeto no ar:

```powershell
docker compose up -d --wait          # na raiz; usa o .env
cd backend
.\.venv\Scripts\python.exe -m unittest discover -s tests/consultas -t . -v
```

Se a porta 5432 estiver ocupada por outro Postgres, defina `POSTGRES_PORT=5433` no `.env`
(arquivo local, ignorado pelo git). O fixture (`backend/tests/consultas/fixture_consultas.sql`)
é só para os testes e não substitui o seed.

Os JSON de `docs/exemplos/` são conferidos pelos testes: se o resultado de uma consulta mudar, o
teste falha até o exemplo ser regenerado. Para regenerar:

```powershell
$env:GERAR_EXEMPLOS = 1
.\.venv\Scripts\python.exe -m unittest discover -s tests/consultas -t .
Remove-Item Env:GERAR_EXEMPLOS
```

## Material de referência usado

- PDF da Entrega 2 e o DEER (seção 1.4 e dicionário de dados). O retorno da Entrega 1 chegou
  resumido nos trechos entre colchetes de cada RC (por exemplo, "Os X que mais participaram").
- Escala da nota do feedback: de 0 a 10 (confirmada pelo Hype).
- Redes que o Hype usa: YouTube, Instagram e LinkedIn.
- Lista do Hype, que chama todos os itens de "cargos": diretor, supervisor, membro, professor
  tutor, participante, participanteAEX, palestrante e patrocinador. Definições dadas pelo Hype:
  - **Diretor**: atua na direção de cada setor.
  - **Supervisor**: auxilia o diretor do seu setor com as entregas das tarefas dos membros do setor.
  - **Membro**: realiza tarefas do setor, participa das áreas de estudo e da criação de AEX, e
    faz as atividades do projeto, que é planejado pelo diretor e supervisionado pelo supervisor.
  - **Professor tutor**: auxilia os diretores e aprova documentos formais da universidade.
  - **Participante**: assiste aos cursos da AEX.
  - **ParticipanteAEX**: constrói a AEX.
  - **Palestrante**: palestra em eventos.
  - **Patrocinador**: patrocina projetos ou eventos.

## Premissas a confirmar

Escolhas propostas pelo autor das consultas e aceitas pelo time como ponto de partida. O que o
Hype confirmou está indicado na tabela; o resto continua em aberto.

| Tema | Premissa atual | Onde se aplica |
|---|---|---|
| Cortes da nota (RF12) | **Confirmado pelo Hype.** Escala de 0 a 10: de 7 a 10 é positivo; 5 e 6 é neutro; de 0 a 4 é negativo; nota nula é ignorada | RC09 (só no SQL dessa consulta) |
| Nomes das redes | Lista do Hype: `youtube`, `instagram` e `linkedin`. Em minúsculas e fixas no seed e nos formulários; a consulta normaliza com `lower(btrim())` | RC03, RC08 |
| "Impacto" de uma pessoa | Soma do engajamento dos posts distintos que divulgaram as atividades em que ela tem participação válida no recorte | RC03 |
| Papel de quem assiste à AEX | **Confirmado pelo Hype.** `Participante` assiste aos cursos da AEX e é o público do RC09 (nome comparado sem diferenciar maiúsculas e espaços). `ParticipanteAEX` constrói a AEX, é a equipe e não conta | RC09 |
| Inscritos e taxa de conclusão | Inscrito é quem tem o papel Participante num oferecimento de AEX e inscrição não cancelada; desistentes contam como inscritos. Taxa de conclusão = concluintes (`concluiu IS TRUE`) sobre inscritos | RC09 |
| Comunidade atendida | Inscritos que não estão em `membro` (inclui colaboradores que se inscreveram) | RC09 |
| Cargos, papéis, colaboradores e parceiros | **Confirmado pelo Hype.** O Hype chama de "cargos" todos os itens da sua lista, mas no banco cada um mora num lugar: `Diretor`, `Supervisor` e `Membro` são cargos de setor (tabela `cargo`, só para membros); `Participante` (assiste aos cursos da AEX), `ParticipanteAEX` (constrói a AEX) e `Palestrante` (palestra em eventos) são papéis numa participação (tabela `papel`); `Professor Tutor` é um colaborador (tipo de vínculo) e `Patrocinador` é um parceiro, ligado às atividades que apoia. Para as consultas importa só o papel `Participante` (RC09). O Professor Tutor não aparece no ranking de cargos do RC04, porque cargo é exclusivo de membro. `Diretor`, `Supervisor` e `Membro` também são papéis: na participação de um projeto, o diretor planeja, o supervisor supervisiona e o membro faz as atividades, cada um com o papel da sua função | seed, RC04, RC09 |
| Universo de "quem menos participou" | Membros cuja permanência cruza o período, incluindo quem tem 0 participações | RC03 |
| Ex-membro ao localizar competências | Não conta como membro (conta como colaborador, se ainda for um); membro inativo continua aparecendo | RC07 |
| Quem participa dos rankings | Qualquer pessoa (membro, colaborador ou externo); só o RC03 limita a membros | RC02, RC04 |
| Participação válida | `status` diferente de `cancelado` e `desistente`, em todas as consultas, exceto o RC09 (desistente conta como inscrito) e os históricos (RC01 e a lista de participantes do RC05, que mostram todos os status) | todas |
| Cargo `Diretor` | Precisa ser o cargo de id 1 (o índice `uq_ocupa_diretor_ativo` do schema depende disso) | seed |

## RC01 — Histórico de participação de uma pessoa

O recorte de participação de uma pessoa em cada atividade ou projeto, com filtros por tipo de
atividade, papel e período.

- SQL: `backend/db/queries/rc01_historico_pessoa.sql`
- Tipos: `RC01HistoricoPessoaParams` e `RC01HistoricoPessoaLinha`
- Exemplo de resposta: `docs/exemplos/rc01_historico_pessoa.json`

### Parâmetros

| Parâmetro | Tipo | Efeito |
|---|---|---|
| `id_pessoa` | inteiro, 1 ou mais, **obrigatório** | A pessoa |
| `subtipo` | `EVENTO`, `REUNIAO`, `ATIVIDADE_SETOR`, `PROJETO` ou `OFERECIMENTO_AEX` | Tipo de atividade |
| `id_papel` | inteiro, 1 ou mais | Papel exercido na participação |
| `de`, `ate` | data | A atividade entra se o intervalo `data_inicio`..`COALESCE(data_fim, data_inicio)` cruza o período. `de` não pode ser depois de `ate` |
| `limit` | inteiro de 1 a 200 (padrão 50) | Quantas linhas devolver |
| `offset` | inteiro, 0 ou mais (padrão 0) | Quantas linhas pular, para paginar |

### Colunas da resposta

`id_participacao`, `id_atividade`, `atividade` (nome), `subtipo`, `data_inicio`, `data_fim` (ou
nulo), `status_atividade`, `id_papel`, `papel`, `status` (da participação: `inscrito`,
`confirmado`, `concluido`, `desistente` ou `cancelado`), `data_inscricao`, `presente`, `horas`,
`frequencia` (de 0 a 100) e `concluiu`. `presente`, `horas`, `frequencia` e `concluiu` podem ser
nulos.

### Regras e casos de borda
- É um histórico: traz **todas** as participações, inclusive as canceladas e as desistências. A
  tela decide se as mostra.
- Duas linhas na mesma atividade (papéis diferentes) aparecem como duas linhas.
- Ordem: atividade mais recente primeiro (pela data de início) e depois o id da participação.
- Pessoa inexistente ou sem participações devolve lista vazia. A rota decide se isso vira 404.

## RC02 — Os X que mais participaram

Ranking das pessoas com mais participações, presenças ou horas dentro de um recorte de atividades
(uma atividade, um tipo de atividade ou um setor, num período). Vale para qualquer pessoa:
membro, colaborador ou externo.

- SQL: `backend/db/queries/rc02_top_participacao.sql`
- Tipos: `RC02TopParticipacaoParams` e `RC02TopParticipacaoLinha`
- Exemplo de resposta: `docs/exemplos/rc02_top_participacao.json`

### Parâmetros (todos opcionais)

| Parâmetro | Tipo | Efeito |
|---|---|---|
| `id_atividade` | inteiro, 1 ou mais | Uma atividade específica |
| `subtipo` | `EVENTO`, `REUNIAO`, `ATIVIDADE_SETOR`, `PROJETO` ou `OFERECIMENTO_AEX` | Tipo de atividade |
| `id_setor` | inteiro, 1 ou mais | Atividades desse setor: as reuniões do setor e as atividades de setor. Reunião geral (sem setor) não entra |
| `de`, `ate` | data | A atividade entra se o intervalo `data_inicio`..`COALESCE(data_fim, data_inicio)` cruza o período. `de` não pode ser depois de `ate` |
| `metrica` | `participacoes`, `presencas` ou `horas` (padrão `participacoes`) | O que ordena o ranking e aparece em `valor` |
| `limite` | inteiro de 1 a 100 (padrão 10) | Quantas linhas devolver |

### Colunas da resposta

| Coluna | Tipo | Significado |
|---|---|---|
| `posicao` | inteiro | `RANK()` pela métrica; empatados dividem a posição e a seguinte pula |
| `id_pessoa`, `nome` | inteiro, texto | A pessoa |
| `valor` | número | A métrica escolhida |
| `participacoes` | inteiro | Atividades distintas com participação válida |
| `presencas` | inteiro | Atividades distintas em que `presente` é verdadeiro |
| `horas` | número | Soma das horas de todas as linhas |

### Regras e casos de borda
- Conta só participação válida (`status` diferente de `cancelado` e `desistente`).
- Dois papéis na mesma atividade contam uma participação e somam as horas.
- Quem estava inscrito e ausente tem participação, mas não tem presença.
- Dentro de um empate a ordem é o nome e depois o id. O `limite` corta linhas, mesmo no meio de
  um empate.
- Só aparece quem tem alguma participação válida no recorte. Sem ninguém, a lista é vazia.

## RC03 — Os Y que menos participaram ou impactaram

Ranking ascendente dos membros por participação ou por impacto num período, com filtro opcional
por rede social. "Impacto" mede quanto engajamento tiveram os posts que divulgaram as atividades
de que a pessoa participou.

- SQL: `backend/db/queries/rc03_menos_participacao.sql`
- Tipos: `RC03MenosParticipacaoParams` e `RC03MenosParticipacaoLinha`
- Exemplo de resposta: `docs/exemplos/rc03_menos_participacao.json`

### Parâmetros

| Parâmetro | Tipo | Efeito |
|---|---|---|
| `de`, `ate` | data, **obrigatórios** | Período, inclusivo. `de` não pode ser depois de `ate` |
| `rede` | texto, opcional | Uma rede (`youtube`, `instagram`, `linkedin`), sem diferenciar maiúsculas e espaços nas pontas. Com ela, só valem as atividades divulgadas por ao menos um post dessa rede, e só os posts dela contam no impacto |
| `criterio` | `participacoes` ou `impacto` (padrão `participacoes`) | Chave principal do ranking; a outra métrica desempata |
| `limite` | inteiro de 1 a 100 (padrão 10) | Quantas linhas devolver |

### Colunas da resposta

| Coluna | Tipo | Significado |
|---|---|---|
| `posicao` | inteiro | `RANK()` ascendente pelas duas chaves; 1 é quem menos participou ou impactou |
| `id_pessoa`, `nome` | inteiro, texto | O membro |
| `participacoes` | inteiro | Atividades distintas do período com participação válida |
| `posts_distintos` | inteiro | Posts distintos que divulgam essas atividades |
| `impacto` | inteiro | Soma do engajamento (curtidas + comentários + compartilhamentos) desses posts, cada post uma vez só |

### Regras e casos de borda
- O universo são os **membros** cuja permanência cruza o período: entrada até o fim do período e,
  se já saíram, saída a partir do início. A consulta parte de `membro` e não de `participacao`,
  para que quem tem zero participações apareça (com 0, 0 e 0). Ex-membros entram quando
  pertenceram ao Hype no período. Colaboradores e externos não entram.
- A atividade entra se o seu intervalo `data_inicio`..`COALESCE(data_fim, data_inicio)` cruza o
  período. Conta só participação válida (`status` diferente de `cancelado` e `desistente`).
- Um post que divulga várias atividades da mesma pessoa conta uma vez só para ela. Somar o
  engajamento por atividade contaria o post duas vezes.
- Com `rede` que não existe ou sem posts, todos ficam com 0 e a mesma posição.
- O `limite` corta linhas, mesmo no meio de um empate; dentro do empate a ordem é o nome e
  depois o id.

## RC04 — Quem mais e quem menos atuou, por papel e por cargo

Duas consultas: uma por papel exercido nas atividades e outra por cargo ocupado nos setores.

| Consulta | SQL | Model de linha |
|---|---|---|
| Por papel | `rc04_atuacao_por_papel.sql` | `RC04AtuacaoPorPapelLinha` |
| Por cargo | `rc04_atuacao_por_cargo.sql` | `RC04AtuacaoPorCargoLinha` |

Exemplos de resposta: `docs/exemplos/rc04_atuacao_por_papel.json` e
`docs/exemplos/rc04_atuacao_por_cargo.json`.

### Por papel

Parâmetros (todos opcionais): `de` e `ate` (a atividade entra se o seu intervalo cruza o
período), `id_papel`, `ordem` (`mais` ou `menos`, padrão `mais`) e `limite` (de 1 a 100, padrão
5, por papel).

Colunas: `id_papel`, `papel`, `posicao`, `id_pessoa`, `nome`, `participacoes` e `horas`. As
linhas vêm por `id_papel` e, dentro dele, na ordem do ranking.

- Mede o número de atividades distintas em que a pessoa exerceu o papel (participação válida).
  `horas` soma as linhas desse papel.
- "Menos atuante" considera só quem exerceu o papel ao menos uma vez no recorte. Quem nunca o
  exerceu não aparece.
- `posicao` é um `RANK` dentro do papel, no sentido de `ordem`: com `menos`, a posição 1 é quem
  menos atuou. Papéis sem participação no recorte não geram linhas.
- `Diretor`, `Supervisor` e `Membro` aparecem aqui quando a participação de um projeto os registra
  como papel. O ranking por cargo (a seguir) é outro: mede o tempo no cargo do setor.

### Por cargo

Parâmetros (todos opcionais): `de`, `ate`, `id_setor`, `id_cargo`, `ordem` (`mais` ou `menos`,
padrão `mais`) e `limite` (de 1 a 100, padrão 5, por setor e cargo).

Colunas: `id_setor`, `setor`, `id_cargo`, `cargo`, `posicao`, `id_pessoa`, `nome` e
`dias_no_cargo`. As linhas vêm por setor, cargo e, dentro deles, na ordem do ranking.

- `dias_no_cargo` soma os dias (contando o primeiro e o último) dos períodos da pessoa naquele
  setor e cargo, recortados pelo período pedido.
- Sem `de` não há limite inferior. Sem `ate`, o cargo ainda aberto conta até a data de hoje; para
  um resultado repetível, passe sempre `ate`.
- Quem não ocupava o cargo no período não aparece, inclusive um ex-membro cujo mandato terminou
  antes de `de`. O histórico é mantido (RN01), então ex-membros aparecem nos períodos em que
  ocuparam o cargo.

## RC05 — Eventos recentes e seus participantes

Duas consultas: os eventos do mais recente ao menos recente, com a contagem de participantes, e
os participantes de um evento (incluindo externos e colaboradores).

| Consulta | SQL | Model de linha |
|---|---|---|
| Eventos | `rc05_eventos_recentes.sql` | `RC05EventosRecentesLinha` |
| Participantes de um evento | `rc05_participantes_evento.sql` | `RC05ParticipantesEventoLinha` |

Exemplos de resposta: `docs/exemplos/rc05_eventos_recentes.json` e
`docs/exemplos/rc05_participantes_evento.json`.

### Eventos

Parâmetros (todos opcionais): `de` e `ate` (o evento entra se o seu intervalo cruza o período),
`status` (`planejada`, `em_andamento`, `concluida` ou `cancelada`), `limit` (de 1 a 100, padrão
20) e `offset` (padrão 0).

Colunas: `id_atividade`, `nome`, `tipo_evento`, `capacidade`, `data_inicio`, `data_fim`,
`status`, `participantes`, `membros`, `colaboradores` e `externos`. Ordem: `data_inicio`
decrescente e depois `id_atividade` decrescente.

- Só atividades do tipo evento.
- `participantes` conta pessoas distintas com participação válida (`status` diferente de
  `cancelado` e `desistente`); duas linhas da mesma pessoa contam uma vez.
- Quem é membro **e** colaborador conta em `membros` e em `colaboradores`, então a soma dos três
  pode passar de `participantes`. `externos` é quem não é membro nem colaborador.
- Evento sem participantes tem tudo zerado.

### Participantes de um evento

Parâmetros: `id_atividade` (**obrigatório**, 1 ou mais), `limit` (de 1 a 500, padrão 100) e
`offset` (padrão 0).

Colunas: `id_pessoa`, `nome`, `email`, `categoria` (`membro`, `colaborador`,
`membro_e_colaborador` ou `externo`), `id_papel`, `papel`, `status`, `presente`, `horas`,
`frequencia` e `concluiu`. Ordem: nome, id da pessoa e id do papel.

- Uma linha por participação, de **todos** os status (a tela filtra). Uma pessoa com dois papéis
  no evento aparece em duas linhas.
- Se `id_atividade` não for um evento (reunião, AEX etc.) ou não existir, a lista é vazia. A
  rota decide se isso vira 404.

## RC06 — Requisitos mais demandados

Os requisitos mais exigidos pelas atividades, com filtro por tipo de atividade e por período.

- SQL: `backend/db/queries/rc06_requisitos_demandados.sql`
- Tipos: `RC06RequisitosDemandadosParams` e `RC06RequisitosDemandadosLinha`
- Exemplo de resposta: `docs/exemplos/rc06_requisitos_demandados.json`

### Parâmetros (todos opcionais)

| Parâmetro | Tipo | Efeito |
|---|---|---|
| `subtipo` | `EVENTO`, `REUNIAO`, `ATIVIDADE_SETOR`, `PROJETO` ou `OFERECIMENTO_AEX` | Só as atividades desse tipo |
| `de`, `ate` | data | A atividade entra se o intervalo `data_inicio`..`COALESCE(data_fim, data_inicio)` cruza o período. `de` não pode ser depois de `ate` |
| `limite` | inteiro de 1 a 100 (padrão 10) | Quantos requisitos devolver |

### Colunas da resposta

| Coluna | Tipo | Significado |
|---|---|---|
| `posicao` | inteiro | `RANK()` por `atividades` e depois `obrigatorias`; empatados dividem a posição |
| `id_requisito`, `nome` | inteiro, texto | O requisito |
| `atividades` | inteiro | Atividades distintas que exigem o requisito |
| `obrigatorias` | inteiro | Dessas, em quantas ele é obrigatório |
| `nivel_medio` | número ou nulo | Média dos níveis informados; nulo se nenhum nível foi informado |

### Regras e casos de borda
- Um nível não informado não vale zero: a média considera só os níveis preenchidos, e fica nula
  quando todos estão vazios.
- Requisito que nenhuma atividade do recorte exige não aparece.
- Dentro de um empate a ordem é o nome e depois o id. O `limite` corta linhas, mesmo no meio de
  um empate.

## RC07 — Colaboradores e membros por área ou expertise

Dada uma área ou uma expertise, as pessoas que a possuem, com o nível.

- SQL: `backend/db/queries/rc07_pessoas_por_expertise.sql`
- Tipos: `RC07PessoasPorExpertiseParams` e `RC07PessoasPorExpertiseLinha`
- Exemplo de resposta: `docs/exemplos/rc07_pessoas_por_expertise.json`

### Parâmetros

| Parâmetro | Tipo | Efeito |
|---|---|---|
| `id_area` | inteiro, 1 ou mais | Uma área: devolve as expertises dela |
| `id_expertise` | inteiro, 1 ou mais | Uma expertise. Com os dois, vale a interseção (a expertise precisa ser da área) |
| `vinculo` | `membro` ou `colaborador` | "Tem esse vínculo": quem é membro e colaborador entra nos dois filtros |
| `limit` | inteiro de 1 a 200 (padrão 50) | Quantas linhas devolver |
| `offset` | inteiro, 0 ou mais (padrão 0) | Quantas linhas pular, para paginar |

**Pelo menos um entre `id_area` e `id_expertise` é obrigatório**; o `vinculo` sozinho não basta.

### Colunas da resposta

`id_pessoa`, `nome`, `categoria` (`membro`, `colaborador` ou `membro_e_colaborador`),
`id_expertise`, `expertise`, `id_area`, `area` e `nivel` (ou nulo). Ordem: `nivel` decrescente
com os níveis não informados por último, depois nome, id da pessoa e id da expertise.

### Regras e casos de borda
- Só aparece quem é membro ou colaborador. **Externo fica de fora**, mesmo que tenha declarado a
  expertise.
- **Ex-membro** (status `ex-membro`) não conta como membro. Se ele ainda for colaborador, aparece
  como colaborador. Membro `inativo` continua aparecendo. Esta é uma premissa (a consulta serve
  para localizar quem pode ajudar agora).
- Uma pessoa com mais de uma expertise da área aparece uma vez por expertise.
- Área ou expertise inexistente, ou sem ninguém, devolve lista vazia.

## RC08 — Dashboard de redes sociais

Visualizações e engajamento por rede, por mês de publicação e por atividade divulgada, mais os
posts de melhor desempenho. São quatro consultas com os mesmos filtros. Cada uma devolve um array
de objetos planos, pronto para o `dataset.source` do ECharts.

| Consulta | SQL | Model de linha | Uso típico |
|---|---|---|---|
| Por rede | `rc08_por_rede.sql` | `RC08PorRedeLinha` | barras com engajamento e visualizações por rede |
| Por mês | `rc08_por_mes.sql` | `RC08PorMesLinha` | linhas, uma série por rede ao longo dos meses |
| Por atividade | `rc08_por_atividade.sql` | `RC08PorAtividadeLinha` | barras com as atividades mais divulgadas |
| Melhores posts | `rc08_top_posts.sql` | `RC08TopPostsLinha` | tabela dos posts de melhor desempenho |

Exemplos de resposta: `docs/exemplos/rc08_por_rede.json`, `rc08_por_mes.json`,
`rc08_por_atividade.json` e `rc08_top_posts.json`.

### Parâmetros (todos opcionais)

| Parâmetro | Tipo | Efeito |
|---|---|---|
| `de`, `ate` | data | Período sobre `post.data_publicacao`, inclusivo. Post sem data sai com qualquer filtro de data. `de` não pode ser depois de `ate` |
| `rede` | texto | Uma rede (`youtube`, `instagram`, `linkedin`), sem diferenciar maiúsculas e espaços nas pontas |
| `id_atividade` | inteiro, 1 ou mais | Só os posts que divulgam essa atividade |
| `limite` | inteiro de 1 a 50, padrão 5 | Quantos posts devolver (só em `rc08_top_posts`) |

### Colunas

Métricas comuns: `posts`, `visualizacoes`, `curtidas`, `comentarios`, `compartilhamentos`,
`engajamento` (curtidas + comentários + compartilhamentos) e `taxa_engajamento_pct` (engajamento
sobre visualizações, de 0 a 100; nula sem visualizações).

| Consulta | Colunas | Ordem |
|---|---|---|
| Por rede | `rede` e as métricas comuns | engajamento decrescente, depois `rede` |
| Por mês | `mes` (`'YYYY-MM'`), `rede` e as métricas comuns, sem a taxa | `mes`, depois `rede` |
| Por atividade | `id_atividade`, `nome`, `subtipo` e as métricas comuns | engajamento decrescente, depois `id_atividade` |
| Melhores posts | `id_post`, `url` (ou nulo), `rede`, `data_publicacao` (ou nula), `visualizacoes`, `curtidas`, `comentarios`, `compartilhamentos`, `engajamento`, `taxa_engajamento_pct` e `atividades` (lista de nomes) | engajamento e visualizações decrescentes, depois `id_post` |

### Regras e casos de borda
- A rede é normalizada: `Instagram` e `instagram` viram `instagram`, no filtro e na resposta.
- Por mês: formato longo (uma linha por mês e rede), para o front pivotar por rede. Meses sem
  posts não aparecem; o front completa a série. Post sem data não entra aqui, mas entra por
  rede, por atividade e nos melhores posts (quando não há filtro de data).
- Por atividade: um post que divulga N atividades entra em cada uma. A soma por atividade não é
  o total de posts; o total correto está em por rede. Post que não divulga atividade não aparece
  nesta consulta.
- Por rede: um post conta uma vez, mesmo divulgando várias atividades.
- Melhores posts: `atividades` lista todas as atividades do post (não só a do filtro) e é vazia
  para um post sem atividade.
- Sem posts no recorte, a resposta é uma lista vazia.

## RC09 — Dashboard de impacto da extensão

Por oferecimento de AEX: classificação dos feedbacks (positivo, neutro, negativo), nota média,
pessoas da comunidade atendidas e taxa de conclusão. Devolve um registro por oferecimento, do
mais recente ao mais antigo (`data_inicio` decrescente, depois `id_atividade`).

- SQL: `backend/db/queries/rc09_impacto_aex.sql`
- Tipos: `RC09ImpactoAexParams` e `RC09ImpactoAexLinha` (Pydantic e TypeScript)
- Exemplo de resposta: `docs/exemplos/rc09_impacto_aex.json`

### Parâmetros (todos opcionais)

| Parâmetro | Tipo | Efeito |
|---|---|---|
| `de`, `ate` | data | O oferecimento entra se o intervalo `data_inicio`..`COALESCE(data_fim, data_inicio)` cruza o período. Os feedbacks do oferecimento entram todos, mesmo os posteriores a `ate`. `de` não pode ser depois de `ate` |
| `id_ae` | inteiro, 1 ou mais | Só as edições dessa Atividade de Extensão |

### Colunas da resposta

| Coluna | Tipo | Significado |
|---|---|---|
| `id_atividade`, `nome` | inteiro, texto | O oferecimento (que é uma atividade) |
| `id_ae`, `sigla`, `nome_ae` | inteiro, texto, texto | A AEX a que o oferecimento pertence |
| `periodo` | texto ou nulo | Edição, por exemplo `2026.1` |
| `data_inicio`, `data_fim` | data, data ou nulo | Datas da atividade |
| `status` | `planejada`, `em_andamento`, `concluida` ou `cancelada` | Status da atividade |
| `vagas`, `carga_horaria` | inteiro ou nulo, número ou nulo | Dados do oferecimento |
| `total_feedbacks` | inteiro | Feedbacks com nota (feedback sem nota é ignorado) |
| `nota_media` | número ou nulo | Média das notas; nulo sem feedback |
| `pct_positivo`, `pct_neutro`, `pct_negativo` | número de 0 a 100 ou nulo | Participação de cada faixa; somam 100; nulos sem feedback |
| `participantes` | inteiro | Inscritos como Participante (quem assiste ao curso), sem inscrição cancelada (desistentes contam) |
| `comunidade_atendida` | inteiro | Participantes que não são membros |
| `concluintes` | inteiro | Participantes com `concluiu` verdadeiro |
| `pct_conclusao` | número de 0 a 100 ou nulo | Concluintes sobre participantes; nulo sem participantes |

### Regras e casos de borda
- Faixas da nota (escala de 0 a 10): 7 ou mais é positivo, 5 e 6 é neutro, 4 ou menos é
  negativo. O corte existe só no SQL (RN07) e nunca deve ser repetido no front.
- Sem feedback, `total_feedbacks` é 0 e as métricas derivadas são nulas. O front deve mostrar
  "sem dados", e não 0.
- O participante é identificado pelo nome do papel (`Participante`, sem diferenciar
  maiúsculas e espaços). A equipe que constrói a AEX (`ParticipanteAEX`), os tutores, os
  palestrantes e os patrocinadores não entram nas contagens. Quem é público e equipe ao mesmo
  tempo conta uma vez, só pelas linhas de público.
- Pessoa com mais de uma linha que case com o papel conta uma vez.
- Oferecimento sem participantes tem `pct_conclusao` nulo.

## Decisões do time que tocam nas consultas

- **psycopg ou SQLAlchemy.** O código usa psycopg 3 direto (`psycopg_pool`), e o SQL das consultas
  segue o estilo de parâmetros do psycopg (`%(nome)s`). Se o back adotar SQLAlchemy `text()`, a
  troca é mecânica (`%(nome)s` vira `:nome`); os casts já usam `CAST(... AS tipo)` e não `::`.
- **SQL em arquivo ou inline.** Os services atuais deixam o SQL dentro do Python. As consultas
  ficam em arquivos para ficarem legíveis e testáveis. O back lê o arquivo; se copiar o SQL para o
  Python, as duas cópias precisam andar juntas.
- **Confirmado com o Hype:** os cortes da nota, as redes, o papel de quem assiste à AEX e onde cada
  item da lista de cargos mora no banco (ver "Premissas a confirmar"). As demais linhas dessa
  seção, sem a marca "Confirmado", são definições do autor das consultas ainda não validadas
  com o Hype.
