import type { ISODate, Paginacao } from '../interfaces/comum'
import type { Cargo, CargoIn, Ocupa, Setor, SetorIn } from '../interfaces/setores'
import { http } from './api'

// Setor

export const listarSetores = () => http<Setor[]>('GET', '/setores')
export const obterSetor = (id: number) => http<Setor>('GET', `/setores/${id}`)
export const criarSetor = (body: SetorIn) => http<Setor>('POST', '/setores', { body })
export const atualizarSetor = (id: number, body: SetorIn) => http<Setor>('PUT', `/setores/${id}`, { body })
export const removerSetor = (id: number) => http<void>('DELETE', `/setores/${id}`)

// Cargo

export const listarCargos = () => http<Cargo[]>('GET', '/cargos')
export const criarCargo = (body: CargoIn) => http<Cargo>('POST', '/cargos', { body })
export const atualizarCargo = (id: number, body: CargoIn) => http<Cargo>('PUT', `/cargos/${id}`, { body })
export const removerCargo = (id: number) => http<void>('DELETE', `/cargos/${id}`)

// identificado por (id_membro, id_setor, data_inicio)

const ocupaPath = (o: Pick<Ocupa, 'id_membro' | 'id_setor' | 'data_inicio'>) =>
  `/ocupa/${o.id_membro}/${o.id_setor}/${o.data_inicio}`

/** apenas_ativas=false traz o histórico, mais recente primeiro. */
export const buscarOcupa = (
  f: { id_setor?: number; id_membro?: number; id_cargo?: number; apenas_ativas?: boolean } & Paginacao = {},
) => http<Ocupa[]>('GET', '/ocupa', { query: f })
export const criarOcupa = (body: Ocupa) => http<Ocupa>('POST', '/ocupa', { body })
export const atualizarOcupa = (chave: Ocupa, body: Ocupa) => http<Ocupa>('PUT', ocupaPath(chave), { body })
export const encerrarOcupa = (chave: Ocupa, data_fim: ISODate) =>
  http<Ocupa>('POST', `${ocupaPath(chave)}/encerrar`, { body: { data_fim } })
export const removerOcupa = (chave: Ocupa) => http<void>('DELETE', ocupaPath(chave))
/** Muda de setor e/ou cargo: o cargo `chave` termina na véspera de `data` e o novo começa em `data`. */
export const transferirOcupa = (chave: Ocupa, destino: { id_setor: number; id_cargo: number; data: ISODate }) =>
  http<Ocupa>('POST', `${ocupaPath(chave)}/transferir`, { body: destino })
