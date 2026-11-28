import type { Paginacao } from '../interfaces/comum'
import type {
  CandidataSe, CandidataSeIn, EtapaSelecao, ProcessoSeletivo, ProcessoSeletivoIn, StatusCandidatura,
} from '../interfaces/processo_seletivo'
import { http } from './api'

export const listarProcessos = () => http<ProcessoSeletivo[]>('GET', '/processos-seletivos')
export const obterProcesso = (id: number) => http<ProcessoSeletivo>('GET', `/processos-seletivos/${id}`)
export const criarProcesso = (body: ProcessoSeletivoIn) =>
  http<ProcessoSeletivo>('POST', '/processos-seletivos', { body })
export const atualizarProcesso = (id: number, body: ProcessoSeletivoIn) =>
  http<ProcessoSeletivo>('PUT', `/processos-seletivos/${id}`, { body })
export const removerProcesso = (id: number) => http<void>('DELETE', `/processos-seletivos/${id}`)

// Candidaturas

export const listarCandidaturas = (
  idProcesso: number,
  f: { etapa?: EtapaSelecao; status?: StatusCandidatura } & Paginacao = {},
) => http<CandidataSe[]>('GET', `/processos-seletivos/${idProcesso}/candidaturas`, { query: f })
export const criarCandidatura = (idProcesso: number, body: CandidataSeIn) =>
  http<CandidataSe>('POST', `/processos-seletivos/${idProcesso}/candidaturas`, { body })
export const atualizarCandidatura = (idProcesso: number, idPessoa: number, etapa: EtapaSelecao, body: CandidataSeIn) =>
  http<CandidataSe>('PUT', `/processos-seletivos/${idProcesso}/candidaturas/${idPessoa}/${etapa}`, { body })
export const removerCandidatura = (idProcesso: number, idPessoa: number, etapa: EtapaSelecao) =>
  http<void>('DELETE', `/processos-seletivos/${idProcesso}/candidaturas/${idPessoa}/${etapa}`)
