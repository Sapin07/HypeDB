// Respostas dos relatórios de services/requisitos.py (campos = colunas do SQL).

export interface RequisitoDemandado {
  posicao: number // RANK por (atividades, obrigatorias); empatados dividem a posição
  id_requisito: number
  nome: string
  atividades: number // atividades distintas que exigem o requisito
  obrigatorias: number // dessas, em quantas ele é obrigatório
  nivel_medio: number | null // média dos níveis informados; null se nenhum nível foi informado
}

export interface RequisitoIn {
  nome: string
  descricao?: string | null
}
export interface Requisito extends Required<RequisitoIn> {
  id_requisito: number
}

export interface AtividadeRequisitoIn {
  nivel?: number | null
  obrigatorio?: boolean
}
export interface AtividadeRequisito extends Required<AtividadeRequisitoIn> {
  id_atividade: number
  id_requisito: number
}
