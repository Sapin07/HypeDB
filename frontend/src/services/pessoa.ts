import type { ISODate, Paginacao } from '../interfaces/comum'
import type {
  Area, AreaIn, Colaborador, ColaboradorIn, Expertise, ExpertiseIn, Membro, MembroIn,
  MembroQuadro, Pessoa, PessoaExpertise, PessoaExpertiseIn, PessoaIn, StatusMembro, VinculoPessoa,
} from '../interfaces/pessoa'
import { http } from './api'

// Pessoa

export const buscarPessoas = (
  f: {
    q?: string // nome ou email
    tipo?: VinculoPessoa | 'externo' // externo = nem membro nem colaborador
    status?: StatusMembro // implica membro
    cidade?: string
    id_expertise?: number
    sem_membros_atuais?: boolean // tira quem é membro hoje (ex-membro continua)
  } & Paginacao = {},
) => http<Pessoa[]>('GET', '/pessoas', { query: f })

export const obterPessoa = (id: number) => http<Pessoa>('GET', `/pessoas/${id}`)
export const criarPessoa = (body: PessoaIn) => http<Pessoa>('POST', '/pessoas', { body })
export const atualizarPessoa = (id: number, body: PessoaIn) => http<Pessoa>('PUT', `/pessoas/${id}`, { body })
export const removerPessoa = (id: number) => http<void>('DELETE', `/pessoas/${id}`)

// Expertises da pessoa

export const listarExpertisesPessoa = (idPessoa: number) =>
  http<PessoaExpertise[]>('GET', `/pessoas/${idPessoa}/expertises`)
export const adicionarExpertisePessoa = (idPessoa: number, idExpertise: number, body: PessoaExpertiseIn = {}) =>
  http<PessoaExpertise>('POST', `/pessoas/${idPessoa}/expertises/${idExpertise}`, { body })
export const atualizarExpertisePessoa = (idPessoa: number, idExpertise: number, body: PessoaExpertiseIn) =>
  http<PessoaExpertise>('PUT', `/pessoas/${idPessoa}/expertises/${idExpertise}`, { body })
export const removerExpertisePessoa = (idPessoa: number, idExpertise: number) =>
  http<void>('DELETE', `/pessoas/${idPessoa}/expertises/${idExpertise}`)

// Membro

/** Membros com os setores/cargos que ocupam hoje; id_setor/id_cargo filtram quem ocupa agora. */
export const quadroMembros = (
  f: { id_setor?: number; id_cargo?: number; status?: StatusMembro; q?: string } & Paginacao = {},
) => http<MembroQuadro[]>('GET', '/membros/quadro', { query: f })

export const listarMembros = (f: { status?: StatusMembro } & Paginacao = {}) =>
  http<Membro[]>('GET', '/membros', { query: f })
export const obterMembro = (id: number) => http<Membro>('GET', `/membros/${id}`)
/** Pessoa + membro + cargo inicial (começa na data de entrada), numa transação. */
export const criarMembro = (pessoa: PessoaIn, membro: MembroIn, ocupa: { id_setor: number; id_cargo: number }) =>
  http<Membro>('POST', '/membros', { body: { pessoa, membro, ocupa } })
export const atualizarMembro = (id: number, body: MembroIn) => http<Membro>('PUT', `/membros/${id}`, { body })
export const desligarMembro = (id: number, data_saida: ISODate, motivo?: string) =>
  http<Membro>('POST', `/membros/${id}/desligar`, { body: { data_saida, motivo } })
export const removerMembro = (id: number) => http<void>('DELETE', `/membros/${id}`)

// Colaborador

export const listarColaboradores = (f: Paginacao = {}) => http<Colaborador[]>('GET', '/colaboradores', { query: f })
export const obterColaborador = (id: number) => http<Colaborador>('GET', `/colaboradores/${id}`)
export const criarColaborador = (pessoa: PessoaIn, colaborador: ColaboradorIn) =>
  http<Colaborador>('POST', '/colaboradores', { body: { pessoa, colaborador } })
/** Pessoa já cadastrada passa a ser colaboradora. */
export const tornarColaborador = (idPessoa: number, body: ColaboradorIn = {}) =>
  http<Colaborador>('POST', `/colaboradores/${idPessoa}`, { body })
export const atualizarColaborador = (id: number, body: ColaboradorIn) =>
  http<Colaborador>('PUT', `/colaboradores/${id}`, { body })
export const removerColaborador = (id: number) => http<void>('DELETE', `/colaboradores/${id}`)

// Área

export const listarAreas = () => http<Area[]>('GET', '/areas')
export const criarArea = (body: AreaIn) => http<Area>('POST', '/areas', { body })
export const atualizarArea = (id: number, body: AreaIn) => http<Area>('PUT', `/areas/${id}`, { body })
export const removerArea = (id: number) => http<void>('DELETE', `/areas/${id}`)

// Expertise

export const listarExpertises = (f: { id_area?: number } = {}) => http<Expertise[]>('GET', '/expertises', { query: f })
export const criarExpertise = (body: ExpertiseIn) => http<Expertise>('POST', '/expertises', { body })
export const atualizarExpertise = (id: number, body: ExpertiseIn) => http<Expertise>('PUT', `/expertises/${id}`, { body })
export const removerExpertise = (id: number) => http<void>('DELETE', `/expertises/${id}`)
