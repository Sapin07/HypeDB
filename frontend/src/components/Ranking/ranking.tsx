import { Bar, BarChart, CartesianGrid, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { numero } from '../../utils/formato';
import ChartTooltip from '../ChartTooltip/chartTooltip';
import { TickCategoria } from '../ChartTooltip/eixos';

interface RankingProps<T> {
    linhas: T[] | undefined;
    rotulo: (l: T) => string;
    valor: (l: T) => number;
    nomeValor: string;
    formatar?: (v: number) => string;
}

function Ranking<T>({ linhas = [], rotulo, valor, nomeValor, formatar = numero }: RankingProps<T>) {
    if (!linhas.length) return <p className="muted">Sem dados no recorte.</p>;
    const dados = linhas.map((l) => ({ rotulo: rotulo(l), valor: valor(l) }));
    const direita = Math.max(48, 7 * Math.max(...dados.map((d) => formatar(d.valor).length)) + 12);
    return (
        <ResponsiveContainer width="100%" height={Math.max(120, dados.length * 30 + 24)}>
            <BarChart data={dados} layout="vertical" margin={{ top: 0, right: direita, left: 0, bottom: 0 }} barCategoryGap={6}>
                <CartesianGrid horizontal={false} stroke="var(--grid)" />
                <XAxis type="number" hide />
                <YAxis
                    type="category"
                    dataKey="rotulo"
                    width={220}
                    tickLine={false}
                    axisLine={{ stroke: 'var(--border)' }}
                    tick={<TickCategoria />}
                />
                <Tooltip cursor={{ fill: 'var(--surface-2)' }} content={(p) => <ChartTooltip {...p} formatar={formatar} />} />
                <Bar dataKey="valor" name={nomeValor} fill="var(--series-1)" radius={[0, 4, 4, 0]} maxBarSize={20} isAnimationActive={false}>
                    <LabelList dataKey="valor" position="right" formatter={(v) => formatar(Number(v))} fill="var(--text-2)" fontSize={12} />
                </Bar>
            </BarChart>
        </ResponsiveContainer>
    );
}

export default Ranking;
