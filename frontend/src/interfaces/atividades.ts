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

export type TipoProjeto = 'artigo' | 'documentacao' | 'pratico' | 'evento'

interface AtividadeBaseIn {
  nome: string
  descricao?: string | null
  data_inicio: ISODate
  data_fim?: ISODate | null
  status?: StatusAtividade
}
export interface EventoIn extends AtividadeBaseIn {
  subtipo: 'EVENTO'
  tipo_evento?: string | null
  capacidade?: number | null
}
export interface ReuniaoIn extends AtividadeBaseIn {
  subtipo: 'REUNIAO'
  pauta?: string | null
  link_ata?: string | null
  id_setor?: number | null
}
export interface AtividadeSetorIn extends AtividadeBaseIn {
  subtipo: 'ATIVIDADE_SETOR'
  tipo?: string | null
  id_setor: number
}
export interface ProjetoIn extends AtividadeBaseIn {
  subtipo: 'PROJETO'
  min_membros?: number | null
  max_membros?: number | null
  id_chamada?: number | null
  tipo?: TipoProjeto[]
}
export interface OferecimentoAexIn extends AtividadeBaseIn {
  subtipo: 'OFERECIMENTO_AEX'
  id_ae: number
  periodo?: string | null
  vagas?: number | null
  carga_horaria?: number | null
}
export type AtividadeIn = EventoIn | ReuniaoIn | AtividadeSetorIn | ProjetoIn | OferecimentoAexIn

// Saída
export interface Atividade extends Required<AtividadeBaseIn> {
  id_atividade: number
  subtipo: SubtipoAtividade
}
export interface Evento extends Required<EventoIn> { id_atividade: number }
export interface Reuniao extends Required<ReuniaoIn> { id_atividade: number }
export interface AtividadeSetor extends Required<AtividadeSetorIn> { id_atividade: number }
export interface Projeto extends Required<ProjetoIn> { id_atividade: number }
export interface OferecimentoAex extends Required<OferecimentoAexIn> { id_atividade: number }
export type AtividadeDetalhe = Evento | Reuniao | AtividadeSetor | Projeto | OferecimentoAex

export interface AtividadeExtensaoIn {
  nome: string
  sigla: string
}
export interface AtividadeExtensao extends AtividadeExtensaoIn {
  id_ae: number
}

export interface ChamadaAeIn {
  periodo: string // ex.: '2026.1'
  data_inicio?: ISODate | null
  data_fim?: ISODate | null
}
export interface ChamadaAe extends Required<ChamadaAeIn> {
  id_chamada: number
}
