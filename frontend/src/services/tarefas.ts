import type { ISODate, Paginacao } from '../interfaces/comum'
import type { StatusTarefa, Tarefa, TarefaIn } from '../interfaces/tarefas'
import { http } from './api'

export const buscarTarefas = (
  f: { id_atividade?: number; id_membro?: number; status?: StatusTarefa; atrasadas?: boolean } & Paginacao = {},
) => http<Tarefa[]>('GET', '/tarefas', { query: f })
export const obterTarefa = (id: number) => http<Tarefa>('GET', `/tarefas/${id}`)
export const criarTarefa = (body: TarefaIn) => http<Tarefa>('POST', '/tarefas', { body })
export const atualizarTarefa = (id: number, body: TarefaIn) => http<Tarefa>('PUT', `/tarefas/${id}`, { body })
export const concluirTarefa = (id: number, data?: ISODate) =>
  http<Tarefa>('POST', `/tarefas/${id}/concluir`, { body: { data } })
export const removerTarefa = (id: number) => http<void>('DELETE', `/tarefas/${id}`)
