import { buscarOcupa, listarCargos, listarSetores, obterSetor } from '../services/setores'
import { useApi } from './useApi'

export const useSetores = () => useApi(listarSetores)
export const useSetor = (...a: Parameters<typeof obterSetor>) => useApi(obterSetor, ...a)
export const useCargos = () => useApi(listarCargos)
export const useOcupa = (...a: Parameters<typeof buscarOcupa>) => useApi(buscarOcupa, ...a)
