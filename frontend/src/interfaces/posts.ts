// Respostas dos relatórios de services/posts.py (campos = colunas do SQL).
import type { SubtipoAtividade } from './atividades'
import type { ISODate } from './comum'

export interface MetricasPorRede {
  rede: string // em minúsculas
  posts: number
  visualizacoes: number
  curtidas: number
  comentarios: number
  compartilhamentos: number
  engajamento: number // curtidas + comentarios + compartilhamentos
  taxa_engajamento_pct: number | null // engajamento / visualizacoes x 100; null sem visualizações
}

export interface MetricasPorMes {
  mes: string // 'YYYY-MM'; meses sem posts não aparecem
  rede: string
  posts: number
  visualizacoes: number
  curtidas: number
  comentarios: number
  compartilhamentos: number
  engajamento: number
}

export interface MetricasPorAtividade {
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

export interface TopPost {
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

export interface PostIn {
  url?: string | null
  rede: string
  data_publicacao?: ISODate | null
  atualizado_em?: string | null
  visualizacoes?: number
  curtidas?: number
  comentarios?: number
  compartilhamentos?: number
}
export interface Post extends Required<PostIn> {
  id_post: number
}

export interface PostAtividade {
  id_post: number
  id_atividade: number
}
