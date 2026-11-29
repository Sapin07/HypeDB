import { useCallback, useEffect, useState } from 'react'

export interface ApiState<T> {
  data: T | undefined // mantém o último resultado enquanto recarrega (sem piscar a tela)
  error: Error | undefined
  loading: boolean
  reload: () => void
}

/**
 * Chama `fn(...args)` e refaz quando os argumentos mudam (comparados por JSON).
 * Resposta de uma chamada antiga é descartada. Escritas: chame o service direto e depois `reload()`.
 */
// ponytail: sem cache nem dedupe entre componentes; TanStack Query se a tela começar a repetir chamadas
export function useApi<A extends unknown[], T>(fn: (...args: A) => Promise<T>, ...args: A): ApiState<T> {
  const chave = JSON.stringify(args)
  const [versao, setVersao] = useState(0)
  const [estado, setEstado] = useState<{ data?: T; error?: Error; loading: boolean }>({ loading: true })

  useEffect(() => {
    let atual = true
    setEstado((e) => ({ ...e, loading: true, error: undefined }))
    fn(...args).then(
      (data) => atual && setEstado({ data, loading: false }),
      (error: Error) => atual && setEstado((e) => ({ ...e, error, loading: false })),
    )
    return () => {
      atual = false
    }
    // fn é um service (estável) e args está representado em `chave`
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chave, versao])

  const reload = useCallback(() => setVersao((v) => v + 1), [])
  return { data: estado.data, error: estado.error, loading: estado.loading, reload }
}
