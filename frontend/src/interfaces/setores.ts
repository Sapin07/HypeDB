// Respostas dos relatórios de services/setores.py (campos = colunas do SQL).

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
