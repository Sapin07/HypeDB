// Entidades de services/processo_seletivo.py.
import type { ISODate } from './comum'

export type EtapaSelecao = 'case_iniciante' | 'case_avancado'

export type StatusCandidatura = 'inscrito' | 'aprovado' | 'reprovado' | 'desistente'

export interface ProcessoSeletivoIn {
  edicao: string
  data_inicio?: ISODate | null
  data_fim?: ISODate | null
  vagas?: number | null
}
export interface ProcessoSeletivo extends Required<ProcessoSeletivoIn> {
  id_processo: number
}

export interface CandidataSeIn {
  id_pessoa: number
  etapa: EtapaSelecao
  status?: StatusCandidatura
  data: ISODate
}
export interface CandidataSe extends Required<CandidataSeIn> {
  id_processo: number
}
