// Respostas dos relatórios de services/participacoes.py (campos = colunas do SQL).
import type { StatusAtividade, SubtipoAtividade } from './atividades'
import type { ISODate } from './comum'
import type { CategoriaPessoa } from './pessoa'

export type StatusParticipacao = 'inscrito' | 'confirmado' | 'concluido' | 'desistente' | 'cancelado'

export type MetricaRanking = 'participacoes' | 'presencas' | 'horas'

export type CriterioMenos = 'participacoes' | 'impacto'

export type OrdemRanking = 'mais' | 'menos'

export interface HistoricoPessoa {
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

export interface MaisParticipativos {
  posicao: number // RANK pela métrica escolhida; empatados dividem a posição
  id_pessoa: number
  nome: string
  valor: number // a métrica escolhida
  participacoes: number
  presencas: number
  horas: number
}

export interface MenosParticipativos {
  posicao: number // RANK ascendente por (critério, depois a outra métrica); 1 é quem menos participou ou impactou
  id_pessoa: number
  nome: string
  participacoes: number // atividades distintas com participação válida no recorte
  posts_distintos: number // posts distintos que divulgam essas atividades
  impacto: number // soma do engajamento desses posts, cada post uma vez só
}

export interface AtuacaoPorPapel {
  id_papel: number
  papel: string
  posicao: number // dentro do papel; vale só para quem exerceu o papel no recorte
  id_pessoa: number
  nome: string
  participacoes: number // atividades distintas em que exerceu o papel
  horas: number
}

export interface ParticipanteAtividade {
  id_participacao: number
  data_inscricao: ISODate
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

export interface PapelIn {
  nome: string
  descricao?: string | null
}
export interface Papel extends Required<PapelIn> {
  id_papel: number
}

export interface ParticipacaoIn {
  id_pessoa: number
  id_atividade: number
  id_papel: number
  data_inscricao: ISODate
  status?: StatusParticipacao
  presente?: boolean | null
  horas?: number | null
  frequencia?: number | null // de 0 a 100
  concluiu?: boolean | null
}
export interface Participacao extends Required<ParticipacaoIn> {
  id_participacao: number
}

export interface CertificadoIn {
  id_participacao: number
  codigo_validacao: string
  data_emissao: ISODate
  carga_horaria?: number | null
}
export interface Certificado extends Required<CertificadoIn> {
  id_certificado: number
}
