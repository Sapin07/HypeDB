import type { StatusAtividade } from './atividades'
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

export interface CargaMembro {
  id_pessoa: number
  nome: string
  setores: string | null
  projetos: number
  abertas: number
  atrasadas: number
  concluidas: number
}

export interface ProgressoProjeto {
  id_atividade: number
  nome: string
  status: StatusAtividade
  data_inicio: ISODate
  data_fim: ISODate | null
  supervisor: string | null
  equipe: number
  tarefas: number
  concluidas: number
  atrasadas: number
  pct_concluido: number | null
}
