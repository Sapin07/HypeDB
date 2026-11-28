import { buscarTarefas, obterTarefa } from '../services/tarefas'
import { useApi } from './useApi'

export const useTarefas = (...a: Parameters<typeof buscarTarefas>) => useApi(buscarTarefas, ...a)
export const useTarefa = (...a: Parameters<typeof obterTarefa>) => useApi(obterTarefa, ...a)
