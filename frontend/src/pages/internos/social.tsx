import { useState } from 'react';
import {
    Bar, BarChart, CartesianGrid, Cell, LabelList, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts';
import Button from '../../components/Button/button';
import ChartTooltip from '../../components/ChartTooltip/chartTooltip';
import PageHeader from '../../components/PageHeader/pageHeader';
import StatTile from '../../components/StatTile/statTile';
import '../../components/StatTile/statTile.css';
import Table from '../../components/Table/table';
import { usePostsPorMes, usePostsPorRede, useTopPosts } from '../../hooks/metricas';
import { usePosts } from '../../hooks/posts';
import type { ISODate } from '../../interfaces/comum';
import type { MetricasPorMes, MetricasPorRede } from '../../interfaces/posts';
import type { Post } from '../../interfaces/posts';
import { removerPost } from '../../services/posts';
import { compacto, data, numero, pct } from '../../utils/formato';
import PostDialog from './post-dialog';
import './social.css';

// Paleta validada para até 3 séries em qualquer combinação (skill dataviz); hoje são 3 redes.
// ponytail: rede além da 3ª fica cinza; se surgirem mais redes, agrupar em "outras".
const CORES = ['var(--series-1)', 'var(--series-2)', 'var(--series-3)'];

function Social() {
    const [de, setDe] = useState<ISODate>('');
    const [ate, setAte] = useState<ISODate>('');
    const [rede, setRede] = useState('');
    const f = { de: de || undefined, ate: ate || undefined, rede: rede || undefined };

    const todasRedes = usePostsPorRede(); // sem filtro: opções do select e cor fixa de cada rede
    const porRede = usePostsPorRede(f);
    const porMes = usePostsPorMes(f);
    const top = useTopPosts({ ...f, limite: 5 });
    const posts = usePosts({ ...f, limit: 500 });
    const [editando, setEditando] = useState<Post | 'novo'>();

    const redes = (todasRedes.data ?? []).map((r) => r.rede).sort();
    // A cor segue a rede, não a posição: filtrar não repinta as outras
    const cor = (r: string) => CORES[redes.indexOf(r)] ?? 'var(--text-3)';

    const recarregar = () => {
        todasRedes.reload(); porRede.reload(); porMes.reload(); top.reload(); posts.reload();
    };
    const apagar = async (p: Post) => {
        if (!confirm(`Apagar o post de ${p.rede} de ${data(p.data_publicacao)}?`)) return;
        await removerPost(p.id_post);
        recarregar();
    };

    const t = totais(porRede.data ?? []);
    const serie = serieTemporal(porMes.data ?? []);

    return (
        <>
            <PageHeader
                titulo="Social"
                subtitulo="Desempenho das redes e gestão dos posts"
                acoes={<Button onClick={() => setEditando('novo')}>Novo post</Button>}
            />

            <div className="filtros">
                <label>De<input type="date" value={de} onChange={(e) => setDe(e.target.value)} /></label>
                <label>Até<input type="date" value={ate} onChange={(e) => setAte(e.target.value)} /></label>
                <label>
                    Rede
                    <select value={rede} onChange={(e) => setRede(e.target.value)}>
                        <option value="">Todas</option>
                        {redes.map((r) => <option key={r} value={r}>{r}</option>)}
                    </select>
                </label>
                {(de || ate || rede) && (
                    <Button variant="ghost" size="sm" onClick={() => { setDe(''); setAte(''); setRede(''); }}>Limpar</Button>
                )}
            </div>

            <div className="stat-tiles">
                <StatTile rotulo="Posts" valor={numero(t.posts)} />
                <StatTile rotulo="Visualizações" valor={compacto(t.visualizacoes)} detalhe={numero(t.visualizacoes)} />
                <StatTile rotulo="Engajamento" valor={compacto(t.engajamento)} detalhe="curtidas + comentários + compartilhamentos" />
                <StatTile rotulo="Taxa de engajamento" valor={pct(t.taxa)} detalhe="engajamento / visualizações" />
            </div>

            <div className="grid-2">
                <section className="card">
                    <h2>Engajamento por rede</h2>
                    <ResponsiveContainer width="100%" height={260}>
                        <BarChart data={porRede.data ?? []} margin={{ top: 20, right: 8, left: 0, bottom: 0 }}>
                            <CartesianGrid vertical={false} stroke="var(--grid)" />
                            <XAxis dataKey="rede" tickLine={false} axisLine={{ stroke: 'var(--border)' }} tick={{ fill: 'var(--text-2)', fontSize: 12 }} />
                            <YAxis tickFormatter={compacto} tickLine={false} axisLine={false} tick={{ fill: 'var(--text-2)', fontSize: 12 }} width={60} />
                            <Tooltip cursor={{ fill: 'var(--surface-2)' }} content={(p) => <ChartTooltip {...p} formatar={numero} />} />
                            <Bar dataKey="engajamento" name="engajamento" radius={[4, 4, 0, 0]} maxBarSize={56} isAnimationActive={false}>
                                {(porRede.data ?? []).map((r) => <Cell key={r.rede} fill={cor(r.rede)} />)}
                                <LabelList dataKey="engajamento" position="top" formatter={(v) => compacto(Number(v))} fill="var(--text-2)" fontSize={12} />
                            </Bar>
                        </BarChart>
                    </ResponsiveContainer>
                </section>

                <section className="card">
                    <h2>Engajamento {serie.trimestral ? 'por trimestre' : 'mensal'}</h2>
                    <ResponsiveContainer width="100%" height={260}>
                        <LineChart data={serie.pontos} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
                            <CartesianGrid vertical={false} stroke="var(--grid)" />
                            <XAxis dataKey="mes" tickFormatter={serie.rotulo} minTickGap={24} tickLine={false} axisLine={{ stroke: 'var(--border)' }} tick={{ fill: 'var(--text-2)', fontSize: 12 }} />
                            <YAxis tickFormatter={compacto} tickLine={false} axisLine={false} tick={{ fill: 'var(--text-2)', fontSize: 12 }} width={60} />
                            <Tooltip
                                cursor={{ stroke: 'var(--text-3)', strokeDasharray: '3 3' }}
                                content={(p) => <ChartTooltip {...p} label={serie.rotulo(String(p.label ?? ''))} formatar={numero} />}
                            />
                            <Legend verticalAlign="top" align="right" height={28} iconType="plainline" wrapperStyle={{ fontSize: 12, color: 'var(--text-2)' }} />
                            {redes.filter((r) => !rede || r === rede).map((r) => (
                                <Line
                                    key={r}
                                    dataKey={r}
                                    name={r}
                                    stroke={cor(r)}
                                    strokeWidth={2}
                                    dot={false}
                                    activeDot={{ r: 4, stroke: 'var(--surface)', strokeWidth: 2 }}
                                    isAnimationActive={false}
                                />
                            ))}
                        </LineChart>
                    </ResponsiveContainer>
                </section>
            </div>

            <section className="social-secao">
                <h2>Top posts</h2>
                <Table
                    colunas={[
                        { titulo: 'Rede', render: (p) => <ChaveRede rede={p.rede} cor={cor(p.rede)} /> },
                        { titulo: 'Publicado', render: (p) => data(p.data_publicacao), numero: true },
                        { titulo: 'Atividades', render: (p) => p.atividades.join(', ') || '—' },
                        { titulo: 'Visualizações', render: (p) => numero(p.visualizacoes), numero: true },
                        { titulo: 'Engajamento', render: (p) => numero(p.engajamento), numero: true },
                        { titulo: 'Taxa', render: (p) => pct(p.taxa_engajamento_pct), numero: true },
                    ]}
                    linhas={top.data}
                    chave={(p) => p.id_post}
                    loading={top.loading}
                    error={top.error}
                />
            </section>

            <section className="social-secao">
                <h2>Posts <span className="pequeno">{posts.data ? `${posts.data.length} no recorte` : ''}</span></h2>
                <Table
                    colunas={[
                        { titulo: 'Publicado', render: (p) => data(p.data_publicacao), numero: true },
                        { titulo: 'Rede', render: (p) => <ChaveRede rede={p.rede} cor={cor(p.rede.toLowerCase().trim())} /> },
                        { titulo: 'Link', render: (p) => (p.url ? <a href={p.url} target="_blank" rel="noreferrer">abrir</a> : '—') },
                        { titulo: 'Visualizações', render: (p) => numero(p.visualizacoes), numero: true },
                        { titulo: 'Curtidas', render: (p) => numero(p.curtidas), numero: true },
                        { titulo: 'Comentários', render: (p) => numero(p.comentarios), numero: true },
                        { titulo: 'Compart.', render: (p) => numero(p.compartilhamentos), numero: true },
                        {
                            titulo: '',
                            render: (p) => (
                                <span className="acoes-linha">
                                    <Button variant="ghost" size="sm" onClick={() => setEditando(p)}>Editar</Button>
                                    <Button variant="ghost" color="red" size="sm" onClick={() => apagar(p)}>Apagar</Button>
                                </span>
                            ),
                        },
                    ]}
                    linhas={posts.data}
                    chave={(p) => p.id_post}
                    loading={posts.loading}
                    error={posts.error}
                    vazio="Nenhum post no recorte."
                />
            </section>

            <PostDialog
                post={editando}
                redes={redes}
                onFechar={() => setEditando(undefined)}
                onSalvo={() => { setEditando(undefined); recarregar(); }}
            />
        </>
    );
}

function ChaveRede({ rede, cor }: { rede: string; cor: string }) {
    return (
        <span className="chave-rede">
            <span style={{ background: cor }} />
            {rede}
        </span>
    );
}

function totais(redes: MetricasPorRede[]) {
    const t = redes.reduce(
        (a, r) => ({ posts: a.posts + r.posts, visualizacoes: a.visualizacoes + r.visualizacoes, engajamento: a.engajamento + r.engajamento }),
        { posts: 0, visualizacoes: 0, engajamento: 0 },
    );
    return { ...t, taxa: t.visualizacoes ? (100 * t.engajamento) / t.visualizacoes : null };
}

/**
 * Linhas (mes, rede) → um ponto por período com uma chave por rede; período sem post entra com 0.
 * Acima de 24 meses agrupa por trimestre: mês a mês com poucos posts vira só pico e zero.
 */
function serieTemporal(linhas: MetricasPorMes[]) {
    const vazio = { pontos: [], trimestral: false, rotulo: mesCurto };
    if (!linhas.length) return vazio;
    const inicio = linhas[0].mes;
    const fim = linhas[linhas.length - 1].mes;
    const meses: string[] = [];
    for (let mes = inicio; mes <= fim; mes = proximoMes(mes)) meses.push(mes);

    const trimestral = meses.length > 24;
    // Chave do período: o próprio mês, ou o 1º mês do trimestre ("2024-04" = 2º tri de 2024)
    const periodo = (mes: string) =>
        trimestral ? `${mes.slice(0, 5)}${String(Math.floor((Number(mes.slice(5, 7)) - 1) / 3) * 3 + 1).padStart(2, '0')}` : mes;

    const redes = [...new Set(linhas.map((l) => l.rede))];
    const soma = new Map<string, Record<string, number>>(
        [...new Set(meses.map(periodo))].map((p) => [p, Object.fromEntries(redes.map((r) => [r, 0]))]),
    );
    for (const l of linhas) soma.get(periodo(l.mes))![l.rede] += l.engajamento;

    return {
        pontos: [...soma].map(([mes, valores]) => ({ mes, ...valores })),
        trimestral,
        rotulo: trimestral ? triCurto : mesCurto,
    };
}

const triCurto = (mes: string) => (mes ? `${Math.floor((Number(mes.slice(5, 7)) - 1) / 3) + 1}º tri/${mes.slice(2, 4)}` : '');

const proximoMes = (mes: string) => {
    const [a, m] = mes.split('-').map(Number);
    return m === 12 ? `${a + 1}-01` : `${a}-${String(m + 1).padStart(2, '0')}`;
};

const MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
const mesCurto = (mes: string) => (mes ? `${MESES[Number(mes.slice(5, 7)) - 1]}/${mes.slice(2, 4)}` : '');

export default Social;
