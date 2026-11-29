import {
  buscarPessoas, listarAreas, listarColaboradores, listarExpertises, listarExpertisesPessoa, listarMembros,
  obterColaborador, obterMembro, obterPessoa, quadroMembros,
} from '../services/pessoa'
import { useApi } from './useApi'

export const usePessoas = (...a: Parameters<typeof buscarPessoas>) => useApi(buscarPessoas, ...a)
export const usePessoa = (...a: Parameters<typeof obterPessoa>) => useApi(obterPessoa, ...a)
export const useExpertisesPessoa = (...a: Parameters<typeof listarExpertisesPessoa>) => useApi(listarExpertisesPessoa, ...a)
export const useQuadroMembros = (...a: Parameters<typeof quadroMembros>) => useApi(quadroMembros, ...a)
export const useMembros = (...a: Parameters<typeof listarMembros>) => useApi(listarMembros, ...a)
export const useMembro = (...a: Parameters<typeof obterMembro>) => useApi(obterMembro, ...a)
export const useColaboradores = (...a: Parameters<typeof listarColaboradores>) => useApi(listarColaboradores, ...a)
export const useColaborador = (...a: Parameters<typeof obterColaborador>) => useApi(obterColaborador, ...a)
export const useAreas = () => useApi(listarAreas)
export const useExpertises = (...a: Parameters<typeof listarExpertises>) => useApi(listarExpertises, ...a)
