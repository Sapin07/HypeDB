import {
  buscarLancamentos, listarAtividadesParceiro, listarParceiros, obterLancamento, obterParceiro,
} from '../services/parceiros'
import { useApi } from './useApi'

export const useParceiros = (...a: Parameters<typeof listarParceiros>) => useApi(listarParceiros, ...a)
export const useParceiro = (...a: Parameters<typeof obterParceiro>) => useApi(obterParceiro, ...a)
export const useAtividadesParceiro = (...a: Parameters<typeof listarAtividadesParceiro>) =>
  useApi(listarAtividadesParceiro, ...a)
export const useLancamentos = (...a: Parameters<typeof buscarLancamentos>) => useApi(buscarLancamentos, ...a)
export const useLancamento = (...a: Parameters<typeof obterLancamento>) => useApi(obterLancamento, ...a)
