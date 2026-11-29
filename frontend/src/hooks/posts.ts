import { buscarPosts, listarAtividadesPost, obterPost } from '../services/posts'
import { useApi } from './useApi'

export const usePosts = (...a: Parameters<typeof buscarPosts>) => useApi(buscarPosts, ...a)
export const usePost = (...a: Parameters<typeof obterPost>) => useApi(obterPost, ...a)
export const useAtividadesPost = (...a: Parameters<typeof listarAtividadesPost>) => useApi(listarAtividadesPost, ...a)
