import type { ISODate } from './comum'

export interface AtuacaoPorCargo {
  id_setor: number
  setor: string
  id_cargo: number
  cargo: string
  posicao: number // dentro do setor e cargo
  id_pessoa: number
  nome: string
  dias_no_cargo: number // dias (inclusive) dentro do período, somando os períodos da pessoa
}

export interface SetorIn {
  nome: string
  descricao?: string | null
}
export interface Setor extends Required<SetorIn> {
  id_setor: number
}

export interface CargoIn {
  nome: string
}
export interface Cargo extends CargoIn {
  id_cargo: number
}

export interface Ocupa {
  id_membro: number
  id_setor: number
  id_cargo: number
  data_inicio: ISODate
  data_fim?: ISODate | null
}
