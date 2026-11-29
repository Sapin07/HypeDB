import {
  atuacaoPorCargo, atuacaoPorPapel, cargaMembros, progressoProjetos, eventosRecentes, feedbackMedia, historicoPessoa, impactoAex, maisParticipativos,
  menosParticipativos, participantesAtividade, pessoasPorExpertise, postsPorAtividade, postsPorMes, postsPorRede,
  requisitosDemandados, saldo, topPosts,
} from '../services/metricas'
import { useApi } from './useApi'

export const useEventosRecentes = (...a: Parameters<typeof eventosRecentes>) => useApi(eventosRecentes, ...a)
export const useImpactoAex = (...a: Parameters<typeof impactoAex>) => useApi(impactoAex, ...a)
export const useParticipantesAtividade = (...a: Parameters<typeof participantesAtividade>) => useApi(participantesAtividade, ...a)
export const useHistoricoPessoa = (...a: Parameters<typeof historicoPessoa>) => useApi(historicoPessoa, ...a)
export const useMaisParticipativos = (...a: Parameters<typeof maisParticipativos>) => useApi(maisParticipativos, ...a)
export const useMenosParticipativos = (...a: Parameters<typeof menosParticipativos>) => useApi(menosParticipativos, ...a)
export const useAtuacaoPorPapel = (...a: Parameters<typeof atuacaoPorPapel>) => useApi(atuacaoPorPapel, ...a)
export const useAtuacaoPorCargo = (...a: Parameters<typeof atuacaoPorCargo>) => useApi(atuacaoPorCargo, ...a)
export const usePessoasPorExpertise = (...a: Parameters<typeof pessoasPorExpertise>) => useApi(pessoasPorExpertise, ...a)
export const usePostsPorRede = (...a: Parameters<typeof postsPorRede>) => useApi(postsPorRede, ...a)
export const usePostsPorMes = (...a: Parameters<typeof postsPorMes>) => useApi(postsPorMes, ...a)
export const usePostsPorAtividade = (...a: Parameters<typeof postsPorAtividade>) => useApi(postsPorAtividade, ...a)
export const useTopPosts = (...a: Parameters<typeof topPosts>) => useApi(topPosts, ...a)
export const useRequisitosDemandados = (...a: Parameters<typeof requisitosDemandados>) =>
  useApi(requisitosDemandados, ...a)
export const useSaldo = (...a: Parameters<typeof saldo>) => useApi(saldo, ...a)
export const useFeedbackMedia = (...a: Parameters<typeof feedbackMedia>) => useApi(feedbackMedia, ...a)
export const useCargaMembros = (...a: Parameters<typeof cargaMembros>) => useApi(cargaMembros, ...a)
export const useProgressoProjetos = (...a: Parameters<typeof progressoProjetos>) => useApi(progressoProjetos, ...a)
