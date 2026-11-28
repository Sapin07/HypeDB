import type { AtividadeRequisito, AtividadeRequisitoIn, Requisito, RequisitoIn } from '../interfaces/requisitos'
import { http } from './api'

export const listarRequisitos = () => http<Requisito[]>('GET', '/requisitos')
export const obterRequisito = (id: number) => http<Requisito>('GET', `/requisitos/${id}`)
export const criarRequisito = (body: RequisitoIn) => http<Requisito>('POST', '/requisitos', { body })
export const atualizarRequisito = (id: number, body: RequisitoIn) => http<Requisito>('PUT', `/requisitos/${id}`, { body })
export const removerRequisito = (id: number) => http<void>('DELETE', `/requisitos/${id}`)

// Requisitos de uma atividade

export const listarRequisitosAtividade = (idAtividade: number) =>
  http<AtividadeRequisito[]>('GET', `/atividades/${idAtividade}/requisitos`)
export const adicionarRequisitoAtividade = (idAtividade: number, idRequisito: number, body: AtividadeRequisitoIn = {}) =>
  http<AtividadeRequisito>('POST', `/atividades/${idAtividade}/requisitos/${idRequisito}`, { body })
export const atualizarRequisitoAtividade = (idAtividade: number, idRequisito: number, body: AtividadeRequisitoIn) =>
  http<AtividadeRequisito>('PUT', `/atividades/${idAtividade}/requisitos/${idRequisito}`, { body })
export const removerRequisitoAtividade = (idAtividade: number, idRequisito: number) =>
  http<void>('DELETE', `/atividades/${idAtividade}/requisitos/${idRequisito}`)
