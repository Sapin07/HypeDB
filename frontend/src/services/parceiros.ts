import type { ISODate, Paginacao } from '../interfaces/comum'
import type {
  Lancamento, LancamentoIn, Parceiro, ParceiroAtividade, ParceiroIn, TipoLancamento,
} from '../interfaces/parceiros'
import { http } from './api'

// Parceiro

export const listarParceiros = (f: { tipo?: string } = {}) => http<Parceiro[]>('GET', '/parceiros', { query: f })
export const obterParceiro = (id: number) => http<Parceiro>('GET', `/parceiros/${id}`)
export const criarParceiro = (body: ParceiroIn) => http<Parceiro>('POST', '/parceiros', { body })
export const atualizarParceiro = (id: number, body: ParceiroIn) => http<Parceiro>('PUT', `/parceiros/${id}`, { body })
export const removerParceiro = (id: number) => http<void>('DELETE', `/parceiros/${id}`)

export const listarAtividadesParceiro = (idParceiro: number) =>
  http<ParceiroAtividade[]>('GET', `/parceiros/${idParceiro}/atividades`)
export const vincularAtividadeParceiro = (idParceiro: number, idAtividade: number) =>
  http<ParceiroAtividade>('POST', `/parceiros/${idParceiro}/atividades/${idAtividade}`)
export const desvincularAtividadeParceiro = (idParceiro: number, idAtividade: number) =>
  http<void>('DELETE', `/parceiros/${idParceiro}/atividades/${idAtividade}`)

// Lançamento

export const buscarLancamentos = (
  f: { tipo?: TipoLancamento; de?: ISODate; ate?: ISODate; id_parceiro?: number; categoria?: string } & Paginacao = {},
) => http<Lancamento[]>('GET', '/lancamentos', { query: f })
export const obterLancamento = (id: number) => http<Lancamento>('GET', `/lancamentos/${id}`)
export const criarLancamento = (body: LancamentoIn) => http<Lancamento>('POST', '/lancamentos', { body })
export const atualizarLancamento = (id: number, body: LancamentoIn) =>
  http<Lancamento>('PUT', `/lancamentos/${id}`, { body })
export const removerLancamento = (id: number) => http<void>('DELETE', `/lancamentos/${id}`)
