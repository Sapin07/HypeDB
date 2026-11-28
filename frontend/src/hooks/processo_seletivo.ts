import { listarCandidaturas, listarProcessos, obterProcesso } from '../services/processo_seletivo'
import { useApi } from './useApi'

export const useProcessos = () => useApi(listarProcessos)
export const useProcesso = (...a: Parameters<typeof obterProcesso>) => useApi(obterProcesso, ...a)
export const useCandidaturas = (...a: Parameters<typeof listarCandidaturas>) => useApi(listarCandidaturas, ...a)
