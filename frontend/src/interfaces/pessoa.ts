import type { ISODate } from './comum'

export type CategoriaPessoa = 'membro' | 'colaborador' | 'membro_e_colaborador' | 'externo'

export type VinculoPessoa = 'membro' | 'colaborador'

export interface PessoaPorExpertise {
  id_pessoa: number
  nome: string
  categoria: CategoriaPessoa // nunca 'externo' quem não é membro nem colaborador fica de fora
  id_expertise: number
  expertise: string
  id_area: number
  area: string
  nivel: number | null // null quando o nível não foi informado
}

export type StatusMembro = 'ativo' | 'inativo' | 'ex-membro'

export interface PessoaIn {
  nome: string
  email?: string | null
  telefone?: string | null
  data_nascimento?: ISODate | null
  escolaridade?: string | null
  instituicao?: string | null
  cidade?: string | null
}
export interface Pessoa extends Required<PessoaIn> {
  id_pessoa: number
}

export interface MembroIn {
  nusp?: string | null
  curso_graduacao?: string | null
  ano_ingresso_graduacao?: number | null
  discord?: string | null
  telegram?: string | null
  nivel_formacao?: string | null
  data_entrada: ISODate
  data_saida?: ISODate | null
  motivo_saida?: string | null
  status?: StatusMembro
}
export interface Membro extends Required<MembroIn> {
  id_pessoa: number
}

export interface ColaboradorIn {
  tipo_vinculo?: string | null
  organizacao?: string | null
  link_lattes_linkedin?: string | null
}
export interface Colaborador extends Required<ColaboradorIn> {
  id_pessoa: number
}

export interface AreaIn {
  nome: string
}
export interface Area extends AreaIn {
  id_area: number
}

export interface ExpertiseIn {
  nome: string
  id_area: number
}
export interface Expertise extends ExpertiseIn {
  id_expertise: number
}

export interface PessoaExpertiseIn {
  nivel?: number | null
}
export interface PessoaExpertise extends Required<PessoaExpertiseIn> {
  id_pessoa: number
  id_expertise: number
}

// Resposta de /membros/quadro: um membro com os cargos que ocupa hoje.
export interface MembroQuadro {
  id_pessoa: number
  nome: string
  email: string | null
  telefone: string | null
  nusp: string | null
  curso_graduacao: string | null
  status: StatusMembro
  data_entrada: ISODate
  setores: {
    id_setor: number
    setor: string
    id_cargo: number
    cargo: string
    data_inicio: ISODate
  }[] // vazio = sem cargo em aberto
}
