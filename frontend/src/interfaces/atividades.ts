// Respostas dos relatórios de services/atividades.py (campos = colunas do SQL).
import type { ISODate } from './comum'

export type StatusAtividade = 'planejada' | 'em_andamento' | 'concluida' | 'cancelada'

export type SubtipoAtividade = 'EVENTO' | 'REUNIAO' | 'ATIVIDADE_SETOR' | 'PROJETO' | 'OFERECIMENTO_AEX'

export interface EventoRecente {
  id_atividade: number
  nome: string
  tipo_evento: string | null
  capacidade: number | null
  data_inicio: ISODate
  data_fim: ISODate | null
  status: StatusAtividade
  participantes: number // pessoas distintas com participação válida
  membros: number // quem é membro e colaborador conta em membros e em colaboradores
  colaboradores: number
  externos: number // nem membro nem colaborador
}

export interface ImpactoAex {
  id_atividade: number
  nome: string
  id_ae: number
  sigla: string
  nome_ae: string
  periodo: string | null
  data_inicio: ISODate
  data_fim: ISODate | null
  status: StatusAtividade
  vagas: number | null
  carga_horaria: number | null
  total_feedbacks: number // só os feedbacks com nota
  nota_media: number | null // null sem feedback
  pct_positivo: number | null // de 0 a 100; null sem feedback
  pct_neutro: number | null
  pct_negativo: number | null
  participantes: number // inscritos como Participante, o público do curso (sem inscrição cancelada)
  comunidade_atendida: number // participantes que não são membros
  concluintes: number
  pct_conclusao: number | null // de 0 a 100; null sem participantes
}
