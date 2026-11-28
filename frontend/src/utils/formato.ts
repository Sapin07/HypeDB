// Formatação pt-BR para exibição. Datas ISO são tratadas como texto (sem fuso).

const inteiro = new Intl.NumberFormat('pt-BR')
const compactoFmt = new Intl.NumberFormat('pt-BR', { notation: 'compact', maximumFractionDigits: 1 })

export const data = (iso?: string | null) => (iso ? iso.slice(0, 10).split('-').reverse().join('/') : '—')

export const numero = (n?: number | null) => (n == null ? '—' : inteiro.format(n))

export const compacto = (n?: number | null) => (n == null ? '—' : compactoFmt.format(n))

export const pct = (n?: number | null) => (n == null ? '—' : `${n.toFixed(1).replace('.', ',')}%`)

export const texto = (s?: string | null) => s || '—'

/** Hoje em YYYY-MM-DD no fuso local. */
export const hoje = () => new Date().toLocaleDateString('sv')
