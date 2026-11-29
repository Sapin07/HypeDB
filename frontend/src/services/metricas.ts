import type { EventoRecente, ImpactoAex, StatusAtividade, SubtipoAtividade } from '../interfaces/atividades'
import type { ISODate } from '../interfaces/comum'
import type { MediaNota } from '../interfaces/feedbacks'
import type { Saldo } from '../interfaces/parceiros'
import type {
  AtuacaoPorPapel, CriterioMenos, HistoricoPessoa, MaisParticipativos, MenosParticipativos, MetricaRanking,
  OrdemRanking, ParticipanteAtividade,
} from '../interfaces/participacoes'
import type { PessoaPorExpertise, VinculoPessoa } from '../interfaces/pessoa'
import type { MetricasPorAtividade, MetricasPorMes, MetricasPorRede, TopPost } from '../interfaces/posts'
import type { RequisitoDemandado } from '../interfaces/requisitos'
import type { AtuacaoPorCargo } from '../interfaces/setores'
import type { CargaMembro, ProgressoProjeto } from '../interfaces/tarefas'
import { http } from './api'

type Periodo = { de?: ISODate; ate?: ISODate }
type FiltroPosts = Periodo & { rede?: string; id_atividade?: number }

// Atividades

export const eventosRecentes = (
  f: Periodo & { status?: StatusAtividade; limit?: number; offset?: number } = {},
) => http<EventoRecente[]>('GET', '/metricas/eventos-recentes', { query: f })

export const impactoAex = (f: Periodo & { id_ae?: number } = {}) =>
  http<ImpactoAex[]>('GET', '/metricas/impacto-aex', { query: f })

// Participações

/** Todas as participações da atividade (qualquer subtipo), com papel e categoria da pessoa. */
export const participantesAtividade = (idAtividade: number, f: { limit?: number; offset?: number } = {}) =>
  http<ParticipanteAtividade[]>('GET', `/metricas/participantes-atividade/${idAtividade}`, { query: f })

export const historicoPessoa = (
  idPessoa: number,
  f: Periodo & { subtipo?: SubtipoAtividade; id_papel?: number; limit?: number; offset?: number } = {},
) => http<HistoricoPessoa[]>('GET', `/metricas/historico-pessoa/${idPessoa}`, { query: f })

export const maisParticipativos = (
  f: Periodo & {
    id_atividade?: number
    subtipo?: SubtipoAtividade
    id_setor?: number
    metrica?: MetricaRanking
    categoria?: 'membro' | 'colaborador' | 'externo'
    limite?: number
  } = {},
) => http<MaisParticipativos[]>('GET', '/metricas/mais-participativos', { query: f })

export const menosParticipativos = (
  f: Required<Periodo> & { rede?: string; criterio?: CriterioMenos; limite?: number },
) => http<MenosParticipativos[]>('GET', '/metricas/menos-participativos', { query: f })

export const atuacaoPorPapel = (f: Periodo & { id_papel?: number; ordem?: OrdemRanking; limite?: number } = {}) =>
  http<AtuacaoPorPapel[]>('GET', '/metricas/atuacao-por-papel', { query: f })

// Pessoas e setores

export const atuacaoPorCargo = (
  f: Periodo & { id_setor?: number; id_cargo?: number; ordem?: OrdemRanking; limite?: number } = {},
) => http<AtuacaoPorCargo[]>('GET', '/metricas/atuacao-por-cargo', { query: f })

/** Exige id_area ou id_expertise. */
export const pessoasPorExpertise = (
  f: { id_area?: number; id_expertise?: number; vinculo?: VinculoPessoa; limit?: number; offset?: number },
) => http<PessoaPorExpertise[]>('GET', '/metricas/pessoas-por-expertise', { query: f })

// Tarefas e projetos

export const cargaMembros = (f: Periodo & { id_setor?: number } = {}) =>
  http<CargaMembro[]>('GET', '/metricas/carga-membros', { query: f })

export const progressoProjetos = (f: { status?: StatusAtividade[] } = {}) =>
  http<ProgressoProjeto[]>('GET', '/metricas/progresso-projetos', { query: f })

// Posts

export const postsPorRede = (f: FiltroPosts = {}) =>
  http<MetricasPorRede[]>('GET', '/metricas/posts/por-rede', { query: f })

export const postsPorMes = (f: FiltroPosts = {}) =>
  http<MetricasPorMes[]>('GET', '/metricas/posts/por-mes', { query: f })

export const postsPorAtividade = (f: FiltroPosts = {}) =>
  http<MetricasPorAtividade[]>('GET', '/metricas/posts/por-atividade', { query: f })

export const topPosts = (f: FiltroPosts & { limite?: number } = {}) =>
  http<TopPost[]>('GET', '/metricas/posts/top', { query: f })

// Requisitos, finanças e feedback

export const requisitosDemandados = (f: Periodo & { subtipo?: SubtipoAtividade; limite?: number } = {}) =>
  http<RequisitoDemandado[]>('GET', '/metricas/requisitos-demandados', { query: f })

export const saldo = (f: Periodo = {}) => http<Saldo>('GET', '/metricas/saldo', { query: f })

export const feedbackMedia = (idAtividade: number) =>
  http<MediaNota>('GET', `/metricas/feedback-media/${idAtividade}`)
