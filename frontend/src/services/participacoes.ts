import type { Paginacao } from '../interfaces/comum'
import type {
  Certificado, CertificadoIn, Papel, PapelIn, Participacao, ParticipacaoIn, StatusParticipacao,
} from '../interfaces/participacoes'
import { http } from './api'

// Papel

export const listarPapeis = () => http<Papel[]>('GET', '/papeis')
export const criarPapel = (body: PapelIn) => http<Papel>('POST', '/papeis', { body })
export const atualizarPapel = (id: number, body: PapelIn) => http<Papel>('PUT', `/papeis/${id}`, { body })
export const removerPapel = (id: number) => http<void>('DELETE', `/papeis/${id}`)

// Participação

export const listarParticipacoes = (
  f: { id_atividade?: number; id_pessoa?: number; id_papel?: number; status?: StatusParticipacao } & Paginacao = {},
) => http<Participacao[]>('GET', '/participacoes', { query: f })
export const obterParticipacao = (id: number) => http<Participacao>('GET', `/participacoes/${id}`)
export const criarParticipacao = (body: ParticipacaoIn) => http<Participacao>('POST', '/participacoes', { body })
export const atualizarParticipacao = (id: number, body: ParticipacaoIn) =>
  http<Participacao>('PUT', `/participacoes/${id}`, { body })
export const removerParticipacao = (id: number) => http<void>('DELETE', `/participacoes/${id}`)

// Certificado

export const listarCertificados = (f: { id_participacao?: number; codigo_validacao?: string } & Paginacao = {}) =>
  http<Certificado[]>('GET', '/certificados', { query: f })
export const obterCertificado = (id: number) => http<Certificado>('GET', `/certificados/${id}`)
export const criarCertificado = (body: CertificadoIn) => http<Certificado>('POST', '/certificados', { body })
export const atualizarCertificado = (id: number, body: CertificadoIn) =>
  http<Certificado>('PUT', `/certificados/${id}`, { body })
export const removerCertificado = (id: number) => http<void>('DELETE', `/certificados/${id}`)
