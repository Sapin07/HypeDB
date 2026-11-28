import type { ISODate } from './comum'

export type StatusTarefa = 'a_fazer' | 'em_andamento' | 'concluida'

export interface TarefaIn {
  id_atividade: number
  id_membro?: number | null
  titulo: string
  prazo?: ISODate | null
  data_conclusao?: ISODate | null
  status?: StatusTarefa
}
export interface Tarefa extends Required<TarefaIn> {
  id_tarefa: number
}
