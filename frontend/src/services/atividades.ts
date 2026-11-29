import type {
  Atividade, AtividadeDetalhe, AtividadeExtensao, AtividadeExtensaoIn, AtividadeIn,
  ChamadaAe, ChamadaAeIn, StatusAtividade, SubtipoAtividade,
} from '../interfaces/atividades'
import type { ISODate, Paginacao } from '../interfaces/comum'
import { http } from './api'

// Atividade

export const buscarAtividades = (
  f: {
    subtipo?: SubtipoAtividade
    status?: StatusAtividade | StatusAtividade[] // qualquer um da lista
    de?: ISODate
    ate?: ISODate
    id_setor?: number // reuniões e atividades do setor
    q?: string // nome ou descrição
  } & Paginacao = {},
) => http<Atividade[]>('GET', '/atividades', { query: f })

export const obterAtividade = (id: number) => http<AtividadeDetalhe>('GET', `/atividades/${id}`)
export const criarAtividade = (body: AtividadeIn) => http<AtividadeDetalhe>('POST', '/atividades', { body })
export const atualizarAtividade = (id: number, body: AtividadeIn) =>
  http<AtividadeDetalhe>('PUT', `/atividades/${id}`, { body })
export const removerAtividade = (id: number) => http<void>('DELETE', `/atividades/${id}`)

// AEX

export const listarAtividadesExtensao = () => http<AtividadeExtensao[]>('GET', '/atividades-extensao')
export const obterAtividadeExtensao = (id: number) => http<AtividadeExtensao>('GET', `/atividades-extensao/${id}`)
export const criarAtividadeExtensao = (body: AtividadeExtensaoIn) =>
  http<AtividadeExtensao>('POST', '/atividades-extensao', { body })
export const atualizarAtividadeExtensao = (id: number, body: AtividadeExtensaoIn) =>
  http<AtividadeExtensao>('PUT', `/atividades-extensao/${id}`, { body })
export const removerAtividadeExtensao = (id: number) => http<void>('DELETE', `/atividades-extensao/${id}`)

// Chamada AE

export const listarChamadasAe = () => http<ChamadaAe[]>('GET', '/chamadas-ae')
export const obterChamadaAe = (id: number) => http<ChamadaAe>('GET', `/chamadas-ae/${id}`)
export const criarChamadaAe = (body: ChamadaAeIn) => http<ChamadaAe>('POST', '/chamadas-ae', { body })
export const atualizarChamadaAe = (id: number, body: ChamadaAeIn) => http<ChamadaAe>('PUT', `/chamadas-ae/${id}`, { body })
export const removerChamadaAe = (id: number) => http<void>('DELETE', `/chamadas-ae/${id}`)
