import { buscarFeedbacks, obterFeedback } from '../services/feedbacks'
import { useApi } from './useApi'

export const useFeedbacks = (...a: Parameters<typeof buscarFeedbacks>) => useApi(buscarFeedbacks, ...a)
export const useFeedback = (...a: Parameters<typeof obterFeedback>) => useApi(obterFeedback, ...a)
