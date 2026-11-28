// Entidades de services/feedbacks.py.
import type { ISODate } from './comum'

export interface FeedbackIn {
  id_atividade: number
  data: ISODate
  nota?: number | null
  comentario?: string | null
  origem?: string | null
}
export interface Feedback extends Required<FeedbackIn> {
  id_feedback: number
}

export interface MediaNota {
  media: number | null 
  total: number
}
