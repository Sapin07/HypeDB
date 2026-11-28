import {
  buscarAtividades, listarAtividadesExtensao, listarChamadasAe, obterAtividade, obterAtividadeExtensao, obterChamadaAe,
} from '../services/atividades'
import { useApi } from './useApi'

export const useAtividades = (...a: Parameters<typeof buscarAtividades>) => useApi(buscarAtividades, ...a)
export const useAtividade = (...a: Parameters<typeof obterAtividade>) => useApi(obterAtividade, ...a)
export const useAtividadesExtensao = () => useApi(listarAtividadesExtensao)
export const useAtividadeExtensao = (...a: Parameters<typeof obterAtividadeExtensao>) => useApi(obterAtividadeExtensao, ...a)
export const useChamadasAe = () => useApi(listarChamadasAe)
export const useChamadaAe = (...a: Parameters<typeof obterChamadaAe>) => useApi(obterChamadaAe, ...a)
