import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { numero, pct } from '../../utils/formato';
import ChartTooltip from '../ChartTooltip/chartTooltip';
import { LEGENDA, TickCategoria } from '../ChartTooltip/eixos';

export interface Serie {
    chave: string;
    nome: string;
    cor: string;
}

interface EmpilhadoProps<T> {
    linhas: T[] | undefined;
    rotulo: (l: T) => string;
    series: Serie[];
    percentual?: boolean;
}

function Empilhado<T>({ linhas = [], rotulo, series, percentual }: EmpilhadoProps<T>) {
    if (!linhas.length) return <p className="muted">Sem dados no recorte.</p>;
    const dados = linhas.map((l) => {
        const v = l as Record<string, unknown>;
        const valores = Object.fromEntries(series.map((s) => [s.chave, Number(v[s.chave] ?? 0)]));
        const total = Object.values(valores).reduce((a, b) => a + b, 0);
        return {
            rotulo: rotulo(l),
            ...(percentual && total ? Object.fromEntries(series.map((s) => [s.chave, (100 * valores[s.chave]) / total])) : valores),
        };
    });
    const ultima = series.length - 1;
    return (
        <ResponsiveContainer width="100%" height={Math.max(140, dados.length * 30 + 56)}>
            <BarChart data={dados} layout="vertical" margin={{ top: 0, right: 16, left: 0, bottom: 0 }} barCategoryGap={6}>
                <CartesianGrid horizontal={false} stroke="var(--grid)" />
                <XAxis
                    type="number"
                    domain={percentual ? [0, 100] : undefined}
                    tickFormatter={percentual ? (v: number) => `${v}%` : undefined}
                    allowDecimals={false}
                    tickLine={false}
                    axisLine={false}
                    tick={{ fill: 'var(--text-2)', fontSize: 12 }}
                />
                <YAxis
                    type="category"
                    dataKey="rotulo"
                    width={220}
                    tickLine={false}
                    axisLine={{ stroke: 'var(--border)' }}
                    tick={<TickCategoria />}
                />
                <Tooltip cursor={{ fill: 'var(--surface-2)' }} content={(p) => <ChartTooltip {...p} formatar={percentual ? pct : numero} />} />
                <Legend {...LEGENDA} />
                {series.map((s, i) => (
                    <Bar
                        key={s.chave}
                        dataKey={s.chave}
                        name={s.nome}
                        stackId="a"
                        fill={s.cor}
                        stroke="var(--surface)"
                        strokeWidth={2}
                        maxBarSize={20}
                        radius={i === ultima ? [0, 4, 4, 0] : 0}
                        isAnimationActive={false}
                    />
                ))}
            </BarChart>
        </ResponsiveContainer>
    );
}

export default Empilhado;
