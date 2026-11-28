import type { ISODate, Paginacao } from '../interfaces/comum'
import type { Post, PostAtividade, PostIn } from '../interfaces/posts'
import { http } from './api'

export const buscarPosts = (
  f: { rede?: string; id_atividade?: number; de?: ISODate; ate?: ISODate } & Paginacao = {},
) => http<Post[]>('GET', '/posts', { query: f })
export const obterPost = (id: number) => http<Post>('GET', `/posts/${id}`)
export const criarPost = (body: PostIn) => http<Post>('POST', '/posts', { body })
export const atualizarPost = (id: number, body: PostIn) => http<Post>('PUT', `/posts/${id}`, { body })
export const removerPost = (id: number) => http<void>('DELETE', `/posts/${id}`)

// Atividades divulgadas pelo post

export const listarAtividadesPost = (idPost: number) => http<PostAtividade[]>('GET', `/posts/${idPost}/atividades`)
export const vincularAtividadePost = (idPost: number, idAtividade: number) =>
  http<PostAtividade>('POST', `/posts/${idPost}/atividades/${idAtividade}`)
export const desvincularAtividadePost = (idPost: number, idAtividade: number) =>
  http<void>('DELETE', `/posts/${idPost}/atividades/${idAtividade}`)
