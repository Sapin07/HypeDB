// Entidades de services/parceiros.py e o relatório de saldo.
import type { Decimal, ISODate } from './comum'

export type TipoLancamento = 'receita' | 'despesa'

export interface ParceiroIn {
  nome: string
  tipo?: string | null
  contato?: string | null
}
export interface Parceiro extends Required<ParceiroIn> {
  id_parceiro: number
}

export interface ParceiroAtividade {
  id_parceiro: number
  id_atividade: number
}

export interface LancamentoIn {
  id_parceiro?: number | null
  tipo: TipoLancamento
  valor: Decimal | number
  data: ISODate
  categoria?: string | null
  descricao?: string | null
}
export interface Lancamento extends Required<LancamentoIn> {
  id_lancamento: number
  valor: Decimal
}

export interface Saldo {
  receitas: Decimal
  despesas: Decimal
  saldo: Decimal // receitas - despesas
}
