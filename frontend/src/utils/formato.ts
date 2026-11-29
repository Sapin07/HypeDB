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

// Meses como 'YYYY-MM'

const MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']

/** '2026-03' → 'mar/26' */
export const mesCurto = (mes: string) => (mes ? `${MESES[Number(mes.slice(5, 7)) - 1]}/${mes.slice(2, 4)}` : '')

export const proximoMes = (mes: string) => {
  const [a, m] = mes.split('-').map(Number)
  return m === 12 ? `${a + 1}-01` : `${a}-${String(m + 1).padStart(2, '0')}`
}

/** Todos os meses de `de` até `ate` (datas ISO), inclusive: a régua de séries mensais, com meses vazios. */
export const mesesEntre = (de: string, ate: string) => {
  const meses: string[] = []
  for (let m = de.slice(0, 7); m <= ate.slice(0, 7); m = proximoMes(m)) meses.push(m)
  return meses
}
