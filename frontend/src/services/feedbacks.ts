import type { ISODate, Paginacao } from '../interfaces/comum'
import type { Feedback, FeedbackIn } from '../interfaces/feedbacks'
import { http } from './api'

export const buscarFeedbacks = (f: { id_atividade?: number; de?: ISODate; ate?: ISODate } & Paginacao = {}) =>
  http<Feedback[]>('GET', '/feedbacks', { query: f })
export const obterFeedback = (id: number) => http<Feedback>('GET', `/feedbacks/${id}`)
export const criarFeedback = (body: FeedbackIn) => http<Feedback>('POST', '/feedbacks', { body })
export const atualizarFeedback = (id: number, body: FeedbackIn) => http<Feedback>('PUT', `/feedbacks/${id}`, { body })
export const removerFeedback = (id: number) => http<void>('DELETE', `/feedbacks/${id}`)
