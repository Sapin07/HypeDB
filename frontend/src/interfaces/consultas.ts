// Contrato das consultas analíticas RC01-RC09 (ver docs/consultas.md).
// Espelha backend/app/models/consultas.py: mesmos nomes, campos e anulabilidade.
// Os campos são snake_case, iguais ao JSON da API. Datas chegam como texto ISO (YYYY-MM-DD).
// Em *Params, "?" é um parâmetro opcional (omitido da query string). Em *Linha, null é "sem dado".
// Só interface e type (o tsconfig do front usa erasableSyntaxOnly, então nada de enum).
// Exemplos de resposta para os mocks: docs/exemplos/<consulta>.json.

export type ISODate = string

// Uniões de strings compartilhadas (iguais aos valores dos enums do back)
export type StatusAtividade = 'planejada' | 'em_andamento' | 'concluida' | 'cancelada'

export type SubtipoAtividade = 'EVENTO' | 'REUNIAO' | 'ATIVIDADE_SETOR' | 'PROJETO' | 'OFERECIMENTO_AEX'

export type StatusParticipacao = 'inscrito' | 'confirmado' | 'concluido' | 'desistente' | 'cancelado'

export type MetricaRanking = 'participacoes' | 'presencas' | 'horas' // RC02

export type OrdemRanking = 'mais' | 'menos' // RC04

export type CriterioMenos = 'participacoes' | 'impacto' // RC03

export type CategoriaPessoa = 'membro' | 'colaborador' | 'membro_e_colaborador' | 'externo' // RC05 e RC07

export type VinculoPessoa = 'membro' | 'colaborador' // RC07

// RC01: histórico de participação de uma pessoa
export interface RC01HistoricoPessoaParams {
  id_pessoa: number // obrigatório
  subtipo?: SubtipoAtividade
  id_papel?: number
  de?: ISODate // a atividade entra se o seu intervalo cruza o período
  ate?: ISODate
  limit?: number // de 1 a 200; padrão 50
  offset?: number // a partir de 0; padrão 0
}

export interface RC01HistoricoPessoaLinha {
  id_participacao: number
  id_atividade: number
  atividade: string // nome da atividade
  subtipo: SubtipoAtividade
  data_inicio: ISODate
  data_fim: ISODate | null
  status_atividade: StatusAtividade
  id_papel: number
  papel: string
  status: StatusParticipacao // da participação; o histórico traz todos os status
  data_inscricao: ISODate
  presente: boolean | null
  horas: number | null
  frequencia: number | null // de 0 a 100
  concluiu: boolean | null
}

// RC02: os X que mais participaram
export interface RC02TopParticipacaoParams {
  id_atividade?: number
  subtipo?: SubtipoAtividade // tipo de atividade (evento, projeto, AEX...)
  id_setor?: number // reuniões e atividades de setor desse setor
  de?: ISODate // a atividade entra se o seu intervalo cruza o período
  ate?: ISODate
  metrica?: MetricaRanking // padrão 'participacoes'
  limite?: number // de 1 a 100; padrão 10
}

export interface RC02TopParticipacaoLinha {
  posicao: number // RANK pela métrica escolhida; empatados dividem a posição
  id_pessoa: number
  nome: string
  valor: number // a métrica escolhida
  participacoes: number
  presencas: number
  horas: number
}

// RC03: os Y que menos participaram ou impactaram (opcionalmente por rede social)
export interface RC03MenosParticipacaoParams {
  de: ISODate // obrigatórios: o universo e o recorte dependem do período
  ate: ISODate
  rede?: string // youtube, instagram, linkedin; sem diferenciar caixa
  criterio?: CriterioMenos // padrão 'participacoes'
  limite?: number // de 1 a 100; padrão 10
}

export interface RC03MenosParticipacaoLinha {
  posicao: number // RANK ascendente por (critério, depois a outra métrica); 1 é quem menos participou ou impactou
  id_pessoa: number
  nome: string
  participacoes: number // atividades distintas com participação válida no recorte
  posts_distintos: number // posts distintos que divulgam essas atividades
  impacto: number // soma do engajamento desses posts, cada post uma vez só
}

// RC04: pessoas por papel exercido e por cargo ocupado (mais e menos atuantes)
export interface RC04AtuacaoPorPapelParams {
  de?: ISODate
  ate?: ISODate
  id_papel?: number
  ordem?: OrdemRanking // padrão 'mais'
  limite?: number // por papel, de 1 a 100; padrão 5
}

export interface RC04AtuacaoPorPapelLinha {
  id_papel: number
  papel: string
  posicao: number // dentro do papel; vale só para quem exerceu o papel no recorte
  id_pessoa: number
  nome: string
  participacoes: number // atividades distintas em que exerceu o papel
  horas: number
}

export interface RC04AtuacaoPorCargoParams {
  de?: ISODate
  ate?: ISODate // sem ate, o cargo ainda aberto conta até hoje
  id_setor?: number
  id_cargo?: number
  ordem?: OrdemRanking // padrão 'mais'
  limite?: number // por setor e cargo, de 1 a 100; padrão 5
}

export interface RC04AtuacaoPorCargoLinha {
  id_setor: number
  setor: string
  id_cargo: number
  cargo: string
  posicao: number // dentro do setor e cargo
  id_pessoa: number
  nome: string
  dias_no_cargo: number // dias (inclusive) dentro do período, somando os períodos da pessoa
}

// RC05: eventos do mais recente ao menos recente e seus participantes
export interface RC05EventosRecentesParams {
  de?: ISODate
  ate?: ISODate
  status?: StatusAtividade
  limit?: number // de 1 a 100; padrão 20
  offset?: number // a partir de 0; padrão 0
}

export interface RC05EventosRecentesLinha {
  id_atividade: number
  nome: string
  tipo_evento: string | null
  capacidade: number | null
  data_inicio: ISODate
  data_fim: ISODate | null
  status: StatusAtividade
  participantes: number // pessoas distintas com participação válida
  membros: number // quem é membro e colaborador conta em membros e em colaboradores
  colaboradores: number
  externos: number // nem membro nem colaborador
}

export interface RC05ParticipantesEventoParams {
  id_atividade: number // obrigatório; precisa ser um evento
  limit?: number // de 1 a 500; padrão 100
  offset?: number // a partir de 0; padrão 0
}

export interface RC05ParticipantesEventoLinha {
  id_pessoa: number
  nome: string
  email: string | null
  categoria: CategoriaPessoa
  id_papel: number
  papel: string
  status: StatusParticipacao // todos os status; a tela filtra
  presente: boolean | null
  horas: number | null
  frequencia: number | null
  concluiu: boolean | null
}

// RC06: requisitos mais demandados
export interface RC06RequisitosDemandadosParams {
  subtipo?: SubtipoAtividade // tipo das atividades que exigem o requisito
  de?: ISODate // a atividade entra se o seu intervalo cruza o período
  ate?: ISODate
  limite?: number // de 1 a 100; padrão 10
}

export interface RC06RequisitosDemandadosLinha {
  posicao: number // RANK por (atividades, obrigatorias); empatados dividem a posição
  id_requisito: number
  nome: string
  atividades: number // atividades distintas que exigem o requisito
  obrigatorias: number // dessas, em quantas ele é obrigatório
  nivel_medio: number | null // média dos níveis informados; null se nenhum nível foi informado
}

// RC07: colaboradores e membros por área ou expertise
export interface RC07PessoasPorExpertiseParams {
  id_area?: number // pelo menos um entre id_area e id_expertise
  id_expertise?: number
  vinculo?: VinculoPessoa // 'membro' ou 'colaborador': "tem esse vínculo"
  limit?: number // de 1 a 200; padrão 50
  offset?: number // a partir de 0; padrão 0
}

export interface RC07PessoasPorExpertiseLinha {
  id_pessoa: number
  nome: string
  categoria: CategoriaPessoa // nunca 'externo': quem não é membro nem colaborador fica de fora
  id_expertise: number
  expertise: string
  id_area: number
  area: string
  nivel: number | null // null quando o nível não foi informado; aparece por último
}

// RC08: dashboard de redes sociais (quatro consultas com os mesmos filtros)
// Os arrays de linhas são planos, prontos para o dataset.source do ECharts.
export interface RC08PorRedeParams {
  de?: ISODate // sobre data_publicacao do post, inclusivo; post sem data sai com qualquer filtro de data
  ate?: ISODate
  rede?: string // youtube, instagram, linkedin; sem diferenciar caixa
  id_atividade?: number // só os posts que divulgam esta atividade
}

export interface RC08PorRedeLinha {
  rede: string // em minúsculas
  posts: number
  visualizacoes: number
  curtidas: number
  comentarios: number
  compartilhamentos: number
  engajamento: number // curtidas + comentarios + compartilhamentos
  taxa_engajamento_pct: number | null // engajamento / visualizacoes x 100; null sem visualizações
}

export interface RC08PorMesParams {
  de?: ISODate
  ate?: ISODate
  rede?: string
  id_atividade?: number
}

export interface RC08PorMesLinha {
  mes: string // 'YYYY-MM'; meses sem posts não aparecem
  rede: string
  posts: number
  visualizacoes: number
  curtidas: number
  comentarios: number
  compartilhamentos: number
  engajamento: number
}

export interface RC08PorAtividadeParams {
  de?: ISODate
  ate?: ISODate
  rede?: string
  id_atividade?: number
}

export interface RC08PorAtividadeLinha {
  id_atividade: number
  nome: string
  subtipo: SubtipoAtividade
  posts: number // posts distintos que divulgam a atividade
  visualizacoes: number
  curtidas: number
  comentarios: number
  compartilhamentos: number
  engajamento: number
  taxa_engajamento_pct: number | null
}

export interface RC08TopPostsParams {
  de?: ISODate
  ate?: ISODate
  rede?: string
  id_atividade?: number
  limite?: number // de 1 a 50; padrão 5
}

export interface RC08TopPostsLinha {
  id_post: number
  url: string | null
  rede: string // em minúsculas
  data_publicacao: ISODate | null
  visualizacoes: number
  curtidas: number
  comentarios: number
  compartilhamentos: number
  engajamento: number
  taxa_engajamento_pct: number | null
  atividades: string[] // nomes de todas as atividades que o post divulga, por id_atividade
}

// RC09: dashboard de impacto da extensão (um registro por oferecimento de AEX)
export interface RC09ImpactoAexParams {
  de?: ISODate // o oferecimento entra se o seu intervalo cruza o período
  ate?: ISODate
  id_ae?: number // só as edições de uma AEX
}

export interface RC09ImpactoAexLinha {
  id_atividade: number
  nome: string
  id_ae: number
  sigla: string
  nome_ae: string
  periodo: string | null
  data_inicio: ISODate
  data_fim: ISODate | null
  status: StatusAtividade
  vagas: number | null
  carga_horaria: number | null
  total_feedbacks: number // só os feedbacks com nota
  nota_media: number | null // null sem feedback
  pct_positivo: number | null // de 0 a 100; null sem feedback
  pct_neutro: number | null
  pct_negativo: number | null
  participantes: number // inscritos como Participante, o público do curso (sem inscrição cancelada)
  comunidade_atendida: number // participantes que não são membros
  concluintes: number
  pct_conclusao: number | null // de 0 a 100; null sem participantes
}
