import {
  listarCertificados, listarPapeis, listarParticipacoes, obterCertificado, obterParticipacao,
} from '../services/participacoes'
import { useApi } from './useApi'

export const usePapeis = () => useApi(listarPapeis)
export const useParticipacoes = (...a: Parameters<typeof listarParticipacoes>) => useApi(listarParticipacoes, ...a)
export const useParticipacao = (...a: Parameters<typeof obterParticipacao>) => useApi(obterParticipacao, ...a)
export const useCertificados = (...a: Parameters<typeof listarCertificados>) => useApi(listarCertificados, ...a)
export const useCertificado = (...a: Parameters<typeof obterCertificado>) => useApi(obterCertificado, ...a)
