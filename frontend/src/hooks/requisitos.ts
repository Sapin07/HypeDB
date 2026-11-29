import { listarRequisitos, listarRequisitosAtividade, obterRequisito } from '../services/requisitos'
import { useApi } from './useApi'

export const useRequisitos = () => useApi(listarRequisitos)
export const useRequisito = (...a: Parameters<typeof obterRequisito>) => useApi(obterRequisito, ...a)
export const useRequisitosAtividade = (...a: Parameters<typeof listarRequisitosAtividade>) =>
  useApi(listarRequisitosAtividade, ...a)
