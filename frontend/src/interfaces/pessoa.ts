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
