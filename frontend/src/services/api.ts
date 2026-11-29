import { API_URL } from '../config'

type Valor = string | number | boolean
export type Query = Record<string, Valor | Valor[] | null | undefined>

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

/** Chamada à API. Filtros null/undefined são omitidos da query, listas viram parâmetros repetidos; 204 resolve com undefined. */
export async function http<T>(method: string, path: string, opts: { query?: Query; body?: unknown } = {}): Promise<T> {
  const params = new URLSearchParams()
  for (const [k, v] of Object.entries(opts.query ?? {})) {
    for (const item of Array.isArray(v) ? v : v == null ? [] : [v]) params.append(k, String(item))
  }
  const qs = params.size ? `?${params}` : ''
  const res = await fetch(`${API_URL}${path}${qs}`, {
    method,
    headers: opts.body === undefined ? undefined : { 'Content-Type': 'application/json' },
    body: opts.body === undefined ? undefined : JSON.stringify(opts.body),
  })
  if (!res.ok) {
    const { detail } = await res.json().catch(() => ({ detail: res.statusText }))
    // 422 do FastAPI traz uma lista de erros de validação
    throw new ApiError(res.status, typeof detail === 'string' ? detail : JSON.stringify(detail))
  }
  return res.status === 204 ? (undefined as T) : res.json()
}
