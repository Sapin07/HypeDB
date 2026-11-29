// Peças comuns dos gráficos: legenda na ordem das séries (texto na cor de texto, não da série) e rótulo de eixo truncado.

export const LEGENDA = {
    verticalAlign: 'top',
    align: 'right',
    height: 28,
    iconType: 'square',
    // O Recharts ordena por nome; 0 mantém a ordem declarada (a cor segue a série, não o alfabeto)
    itemSorter: () => 0,
    formatter: (v: unknown) => <span style={{ color: 'var(--text-2)', fontSize: 12 }}>{String(v)}</span>,
} as const;

/** Tick de categoria numa linha só, truncado com reticências (o padrão do Recharts quebra linha). */
export function TickCategoria({ x, y, payload, max = 30 }: { x?: number; y?: number; payload?: { value: string }; max?: number }) {
    const s = String(payload?.value ?? '');
    return (
        <text x={x} y={y} dy={4} textAnchor="end" fill="var(--text-2)" fontSize={12}>
            <title>{s}</title>
            {s.length > max ? `${s.slice(0, max - 1)}…` : s}
        </text>
    );
}
