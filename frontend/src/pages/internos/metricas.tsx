import { useState } from 'react';
import { Link, useSearchParams } from 'react-router';
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import Empilhado from '../../components/Empilhado/empilhado';
import Badge from '../../components/Badge/badge';
import ChartTooltip from '../../components/ChartTooltip/chartTooltip';
import { LEGENDA } from '../../components/ChartTooltip/eixos';
import PageHeader from '../../components/PageHeader/pageHeader';
import CamposPeriodo, { usePeriodo, type Periodo } from '../../components/Periodo/periodo';
import Ranking from '../../components/Ranking/ranking';
import StatTile from '../../components/StatTile/statTile';
import '../../components/StatTile/statTile.css';
import Table from '../../components/Table/table';
import Tabs from '../../components/Tabs/tabs';
import { useAtuacaoPorCargo, useAtuacaoPorPapel,  useCargaMembros, useMenosParticipativos, usePessoasPorExpertise, useProgressoProjetos, useRequisitosDemandados, useSaldo } from '../../hooks/metricas';
import { useLancamentos } from '../../hooks/parceiros';
import { useTarefas } from '../../hooks/tarefas';
import { useAreas, useMembros, useQuadroMembros } from '../../hooks/pessoa';
import { useSetores } from '../../hooks/setores';
import type { StatusAtividade } from '../../interfaces/atividades';
import type { Lancamento } from '../../interfaces/parceiros';
import { compacto, data, hoje, mesCurto, mesesEntre, numero, pct, texto } from '../../utils/formato';
import './metricas.css';

const TABS = [
    { id: 'equipe', rotulo: 'Equipe' },
    { id: 'carga', rotulo: 'Carga de trabalho' },
    { id: 'atuacao', rotulo: 'Atuação'},
    { id: 'projetos', rotulo: 'Projetos' },
    { id: 'requisitos', rotulo: 'Requisitos'},
    { id: 'expertises', rotulo: 'Expertises' },
    { id: 'financas', rotulo: 'Finanças' },
];

const nomePessoa = (l: { id_pessoa: number; nome: string }) => <Link to={`/internos/membros/${l.id_pessoa}`}>{l.nome}</Link>;

// Eixos e grade recessivos, iguais aos do Social
const EIXO = { tickLine: false, tick: { fill: 'var(--text-2)', fontSize: 12 } } as const;

function MetricasInternas() {
    const [params, setParams] = useSearchParams();
    const tab = TABS.find((t) => t.id === params.get('tab'))?.id ?? 'equipe';
    const [periodo, setPeriodo] = usePeriodo();

    return (
        <>
            <PageHeader titulo="Métricas internas" subtitulo="Equipe, carga de trabalho, projetos, expertises e finanças" />
            <Tabs tabs={TABS} valor={tab} onChange={(id) => setParams({ tab: id })} />
            {tab === 'equipe' && <Equipe />}
            {tab === 'carga' && <Carga periodo={periodo} setPeriodo={setPeriodo} />}
            {tab === 'projetos' && <Projetos />}
            {tab === 'expertises' && <Expertises />}
            {tab === 'financas' && <Financas periodo={periodo} setPeriodo={setPeriodo} />}
            {tab === 'atuacao' && <Atuacao periodo={periodo} setPeriodo={setPeriodo} />}
            {tab === 'requisitos' && <Requisitos periodo={periodo} setPeriodo={setPeriodo} />} 
        </>
    );
}

type ComPeriodo = { periodo: Periodo; setPeriodo: (p: Periodo) => void };

const CARGOS = [
    { nome: 'Diretor', cor: 'var(--series-1)' },
    { nome: 'Supervisor', cor: 'var(--series-2)' },
    { nome: 'Membro', cor: 'var(--series-3)' },
];

function Equipe() {
    const quadro = useQuadroMembros({ status: 'ativo', limit: 1000 });
    const membros = useMembros({ limit: 1000 });
    const ano = Number(hoje().slice(0, 4));

    const porSetor = new Map<string, Record<string, number>>();
    for (const m of quadro.data ?? []) {
        for (const s of m.setores) {
            const linha = porSetor.get(s.setor) ?? Object.fromEntries(CARGOS.map((c) => [c.nome, 0]));
            linha[s.cargo] = (linha[s.cargo] ?? 0) + 1;
            porSetor.set(s.setor, linha);
        }
    }
    const setores = [...porSetor].map(([setor, c]) => ({ setor, ...c }));

    const anos = new Map<number, { entradas: number; saidas: number }>();
    const conta = (d: string | null, k: 'entradas' | 'saidas') => {
        if (!d) return;
        const a = Number(d.slice(0, 4));
        const v = anos.get(a) ?? { entradas: 0, saidas: 0 };
        v[k]++;
        anos.set(a, v);
    };
    for (const m of membros.data ?? []) { conta(m.data_entrada, 'entradas'); conta(m.data_saida, 'saidas'); }
    const fluxo = [...anos].sort(([a], [b]) => a - b).map(([a, v]) => ({ ano: String(a), ...v }));
    const doAno = anos.get(ano);

    const FAIXAS = [{ ate: 6, nome: 'até 6 meses' }, { ate: 12, nome: '6 a 12 meses' }, { ate: 24, nome: '1 a 2 anos' }, { ate: Infinity, nome: 'mais de 2 anos' }];
    const meses = (d: string) => (Date.now() - new Date(d).getTime()) / (30.44 * 864e5);
    const tempoDeCasa = FAIXAS.map((f, i) => ({
        faixa: f.nome,
        membros: (quadro.data ?? []).filter((m) => meses(m.data_entrada) < f.ate && meses(m.data_entrada) >= (FAIXAS[i - 1]?.ate ?? 0)).length,
    }));

    return (
        <>
            <div className="stat-tiles">
                <StatTile rotulo="Membros ativos" valor={numero(quadro.data?.length)} />
                <StatTile rotulo={`Entradas em ${ano}`} valor={numero(doAno?.entradas ?? 0)} />
                <StatTile rotulo={`Saídas em ${ano}`} valor={numero(doAno?.saidas ?? 0)} />
                <StatTile rotulo="Ex-membros" valor={numero(membros.data?.filter((m) => m.status === 'ex-membro').length)} />
            </div>
            <div className="grid-2">
                <section className="card">
                    <h2>Membros por setor e cargo <span className="pequeno">cargos atuais</span></h2>
                    <ResponsiveContainer width="100%" height={280}>
                        <BarChart data={setores} margin={{ top: 0, right: 8, left: 0, bottom: 0 }}>
                            <CartesianGrid vertical={false} stroke="var(--grid)" />
                            <XAxis dataKey="setor" {...EIXO} axisLine={{ stroke: 'var(--border)' }} />
                            <YAxis allowDecimals={false} {...EIXO} axisLine={false} width={32} />
                            <Tooltip cursor={{ fill: 'var(--surface-2)' }} content={(p) => <ChartTooltip {...p} formatar={numero} />} />
                            <Legend {...LEGENDA} />
                            {CARGOS.map((c, i) => (
                                <Bar
                                    key={c.nome}
                                    dataKey={c.nome}
                                    stackId="cargo"
                                    fill={c.cor}
                                    stroke="var(--surface)"
                                    strokeWidth={2}
                                    maxBarSize={48}
                                    radius={i === CARGOS.length - 1 ? [4, 4, 0, 0] : 0}
                                    isAnimationActive={false}
                                />
                            ))}
                        </BarChart>
                    </ResponsiveContainer>
                </section>
                <section className="card">
                    <h2>Entradas e saídas por ano</h2>
                    <ResponsiveContainer width="100%" height={280}>
                        <BarChart data={fluxo} margin={{ top: 0, right: 8, left: 0, bottom: 0 }} barGap={2}>
                            <CartesianGrid vertical={false} stroke="var(--grid)" />
                            <XAxis dataKey="ano" {...EIXO} axisLine={{ stroke: 'var(--border)' }} />
                            <YAxis allowDecimals={false} {...EIXO} axisLine={false} width={32} />
                            <Tooltip cursor={{ fill: 'var(--surface-2)' }} content={(p) => <ChartTooltip {...p} formatar={numero} />} />
                            <Legend {...LEGENDA} />
                            <Bar dataKey="entradas" name="entradas" fill="var(--series-1)" radius={[4, 4, 0, 0]} maxBarSize={28} isAnimationActive={false} />
                            <Bar dataKey="saidas" name="saídas" fill="var(--series-2)" radius={[4, 4, 0, 0]} maxBarSize={28} isAnimationActive={false} />
                        </BarChart>
                    </ResponsiveContainer>
                </section>
                <section className="card">
                    <h2>Tempo de casa <span className="pequeno">membros ativos</span></h2>
                    <ResponsiveContainer width="100%" height={240}>
                        <BarChart data={tempoDeCasa} margin={{ top: 20, right: 8, left: 0, bottom: 0 }}>
                            <CartesianGrid vertical={false} stroke="var(--grid)" />
                            <XAxis dataKey="faixa" {...EIXO} axisLine={{ stroke: 'var(--border)' }} />
                            <YAxis allowDecimals={false} {...EIXO} axisLine={false} width={32} />
                            <Tooltip cursor={{ fill: 'var(--surface-2)' }} content={(p) => <ChartTooltip {...p} formatar={numero} />} />
                            <Bar dataKey="membros" name="membros" fill="var(--series-1)" radius={[4, 4, 0, 0]} maxBarSize={56} isAnimationActive={false} />
                        </BarChart>
                    </ResponsiveContainer>
                </section>
            </div>
        </>
    );
}

function Carga({ periodo, setPeriodo }: ComPeriodo) {
    const setores = useSetores();
    const [idSetor, setIdSetor] = useState('');
    const carga = useCargaMembros({ ...periodo, id_setor: Number(idSetor) || undefined });
    const soma = (k: 'abertas' | 'atrasadas' | 'concluidas') => carga.data?.reduce((t, m) => t + m[k], 0);
    const concluidas = useTarefas({ status: 'concluida', limit: 5000 });

    const maisCarregados = [...(carga.data ?? [])]
        .filter((m) => m.abertas > 0)
        .sort((a, b) => b.abertas - a.abertas || b.atrasadas - a.atrasadas)
        .slice(0, 10)
        .map((m) => ({ ...m, em_dia: m.abertas - m.atrasadas }));

    const porMes = new Map(mesesEntre(periodo.de, periodo.ate).map((m) => [m, 0]));
    for (const t of concluidas.data ?? []) {
        const m = t.data_conclusao?.slice(0, 7);
        if (m && porMes.has(m)) porMes.set(m, porMes.get(m)! + 1);
    }
    const ritmo = [...porMes].map(([mes, tarefas]) => ({ mes, tarefas }));

    return (
        <>
            <div className="filtros">
                <label>
                    Setor
                    <select value={idSetor} onChange={(e) => setIdSetor(e.target.value)}>
                        <option value="">Todos</option>
                        {setores.data?.map((s) => <option key={s.id_setor} value={s.id_setor}>{s.nome}</option>)}
                    </select>
                </label>
                <CamposPeriodo valor={periodo} onChange={setPeriodo} />
                <span className="pequeno">o período vale para as tarefas concluídas</span>
            </div>
            <div className="stat-tiles">
                <StatTile rotulo="Tarefas abertas" valor={numero(soma('abertas'))} />
                <StatTile rotulo="Atrasadas" valor={numero(soma('atrasadas'))} detalhe="prazo vencido e não concluídas" />
                <StatTile rotulo="Concluídas no período" valor={numero(soma('concluidas'))} />
                <StatTile rotulo="Sem projeto" valor={numero(carga.data?.filter((m) => m.projetos === 0).length)} detalhe="membros ativos fora de projetos" />
            </div>
            <div className="grid-2 metricas-graficos">
                <section className="card">
                    <h2>Quem está mais carregado <span className="pequeno">tarefas abertas</span></h2>
                    <Empilhado
                        linhas={maisCarregados}
                        rotulo={(m) => m.nome}
                        series={[
                            { chave: 'em_dia', nome: 'em dia', cor: 'var(--series-3)' },
                            { chave: 'atrasadas', nome: 'atrasadas', cor: 'var(--series-2)' },
                        ]}
                    />
                </section>
                <section className="card">
                    <h2>Ritmo de entrega <span className="pequeno">tarefas concluídas por mês{idSetor ? ' · todos os setores' : ''}</span></h2>
                    <ResponsiveContainer width="100%" height={300}>
                        <LineChart data={ritmo} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
                            <CartesianGrid vertical={false} stroke="var(--grid)" />
                            <XAxis dataKey="mes" tickFormatter={mesCurto} minTickGap={16} {...EIXO} axisLine={{ stroke: 'var(--border)' }} />
                            <YAxis allowDecimals={false} {...EIXO} axisLine={false} width={32} />
                            <Tooltip
                                cursor={{ stroke: 'var(--text-3)', strokeDasharray: '3 3' }}
                                content={(p) => <ChartTooltip {...p} label={mesCurto(String(p.label ?? ''))} formatar={numero} />}
                            />
                            <Line dataKey="tarefas" name="concluídas" stroke="var(--series-1)" strokeWidth={2} dot={{ r: 3, fill: 'var(--series-1)', strokeWidth: 0 }} activeDot={{ r: 5, stroke: 'var(--surface)', strokeWidth: 2 }} isAnimationActive={false} />
                        </LineChart>
                    </ResponsiveContainer>
                </section>
            </div>
            <Table
                colunas={[
                    { titulo: 'Membro', render: nomePessoa },
                    { titulo: 'Setor', render: (m) => texto(m.setores) },
                    { titulo: 'Projetos', render: (m) => numero(m.projetos), numero: true },
                    { titulo: 'Abertas', render: (m) => numero(m.abertas), numero: true },
                    { titulo: 'Atrasadas', render: (m) => (m.atrasadas ? <span className="erro-texto">{numero(m.atrasadas)}</span> : '—'), numero: true },
                    { titulo: 'Concluídas', render: (m) => numero(m.concluidas), numero: true },
                ]}
                linhas={carga.data}
                chave={(m) => m.id_pessoa}
                loading={carga.loading}
                error={carga.error}
            />
        </>
    );
}

const STATUS_PROJETO: { valor: StatusAtividade[]; rotulo: string }[] = [
    { valor: ['planejada', 'em_andamento'], rotulo: 'Em aberto' },
    { valor: ['concluida'], rotulo: 'Concluídos' },
    { valor: [], rotulo: 'Todos' },
];

function Projetos() {
    const [filtro, setFiltro] = useState(0);
    const status = STATUS_PROJETO[filtro].valor;
    const projetos = useProgressoProjetos({ status: status.length ? status : undefined });
    return (
        <>
            <div className="filtros">
                <label>
                    Projetos
                    <select value={filtro} onChange={(e) => setFiltro(Number(e.target.value))}>
                        {STATUS_PROJETO.map((s, i) => <option key={s.rotulo} value={i}>{s.rotulo}</option>)}
                    </select>
                </label>
                <span className="pequeno">{projetos.data ? `${projetos.data.length} projetos` : ''}</span>
            </div>
            <section className="card metricas-graficos">
                <h2>Andamento das tarefas por projeto</h2>
                <Empilhado
                    linhas={projetos.data?.filter((p) => p.tarefas > 0).map((p) => ({ ...p, em_dia: p.tarefas - p.concluidas - p.atrasadas }))}
                    rotulo={(p) => p.nome}
                    series={[
                        { chave: 'concluidas', nome: 'concluídas', cor: 'var(--series-1)' },
                        { chave: 'em_dia', nome: 'abertas em dia', cor: 'var(--series-3)' },
                        { chave: 'atrasadas', nome: 'atrasadas', cor: 'var(--series-2)' },
                    ]}
                />
            </section>
            <Table
                colunas={[
                    { titulo: 'Projeto', render: (p) => <span className="cel-principal">{p.nome}</span> },
                    { titulo: 'Status', render: (p) => <Badge valor={p.status} /> },
                    { titulo: 'Período', render: (p) => `${data(p.data_inicio)} → ${data(p.data_fim)}` },
                    { titulo: 'Supervisor', render: (p) => texto(p.supervisor) },
                    { titulo: 'Equipe', render: (p) => numero(p.equipe), numero: true },
                    {
                        titulo: 'Tarefas concluídas',
                        render: (p) => (
                            <span className="progresso" title={`${p.concluidas} de ${p.tarefas}`}>
                                <span className="progresso-barra"><span style={{ width: `${p.pct_concluido ?? 0}%` }} /></span>
                                {p.tarefas ? `${p.concluidas}/${p.tarefas} · ${pct(p.pct_concluido)}` : 'sem tarefas'}
                            </span>
                        ),
                    },
                    { titulo: 'Atrasadas', render: (p) => (p.atrasadas ? <span className="erro-texto">{numero(p.atrasadas)}</span> : '—'), numero: true },
                ]}
                linhas={projetos.data}
                chave={(p) => p.id_atividade}
                loading={projetos.loading}
                error={projetos.error}
                vazio="Nenhum projeto."
            />
        </>
    );
}

function Expertises() {
    const areas = useAreas();
    const [idArea, setIdArea] = useState<number>();
    const area = idArea ?? areas.data?.[0]?.id_area;

    return (
        <>
            <div className="filtros">
                <label>
                    Área
                    <select value={area ?? ''} onChange={(e) => setIdArea(Number(e.target.value))}>
                        {areas.data?.map((a) => <option key={a.id_area} value={a.id_area}>{a.nome}</option>)}
                    </select>
                </label>
            </div>
            {area && <ExpertisesArea key={area} idArea={area} />}
        </>
    );
}

function ExpertisesArea({ idArea }: { idArea: number }) {
    const pessoas = usePessoasPorExpertise({ id_area: idArea, vinculo: 'membro', limit: 500 });
    const contagem = [...Map.groupBy(pessoas.data ?? [], (p) => p.expertise)]
        .map(([expertise, ps]) => ({ expertise, membros: ps.length }))
        .sort((a, b) => b.membros - a.membros);

    return (
        <div className="grid-2">
            <section className="card">
                <h2>Membros por expertise</h2>
                <Ranking linhas={contagem} rotulo={(l) => l.expertise} valor={(l) => l.membros} nomeValor="membros" />
            </section>
            <section className="card">
                <h2>Quem domina <span className="pequeno">{pessoas.data ? `${pessoas.data.length} vínculos` : ''}</span></h2>
                <Table
                    colunas={[
                        { titulo: 'Membro', render: nomePessoa },
                        { titulo: 'Expertise', render: (p) => p.expertise },
                        { titulo: 'Nível', render: (p) => texto(p.nivel?.toString()), numero: true },
                    ]}
                    linhas={pessoas.data}
                    chave={(p) => `${p.id_pessoa}-${p.id_expertise}`}
                    loading={pessoas.loading}
                    error={pessoas.error}
                />
            </section>
        </div>
    );
}

const real = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });

const porCategoria = (ls: Lancamento[]) =>
    [...Map.groupBy(ls, (l) => l.categoria || 'outros')]
        .map(([categoria, xs]) => ({ categoria, total: xs.reduce((t, l) => t + Number(l.valor), 0) }))
        .sort((a, b) => b.total - a.total);

function Financas({ periodo, setPeriodo }: ComPeriodo) {
    const s = useSaldo(periodo);
    const lancamentos = useLancamentos({ ...periodo, limit: 5000 });
    const fmt = (v?: string) => (v == null ? '—' : real.format(Number(v)));
    const moeda = (v: number) => real.format(v);
    const receitas = porCategoria(lancamentos.data?.filter((l) => l.tipo === 'receita') ?? []);
    const despesas = porCategoria(lancamentos.data?.filter((l) => l.tipo === 'despesa') ?? []);

    const mensal = new Map(mesesEntre(periodo.de, periodo.ate).map((m) => [m, { receitas: 0, despesas: 0 }]));
    for (const l of lancamentos.data ?? []) {
        const m = mensal.get(l.data.slice(0, 7));
        if (m) m[l.tipo === 'receita' ? 'receitas' : 'despesas'] += Number(l.valor);
    }
    let acumulado = 0;
    const fluxo = [...mensal].map(([mes, v]) => ({ mes, ...v, saldo: (acumulado += v.receitas - v.despesas) }));

    return (
        <>
            <div className="filtros">
                <CamposPeriodo valor={periodo} onChange={setPeriodo} />
            </div>
            {s.error && <p className="erro-texto">Erro ao carregar: {s.error.message}</p>}
            <div className="stat-tiles">
                <StatTile rotulo="Receitas" valor={fmt(s.data?.receitas)} />
                <StatTile rotulo="Despesas" valor={fmt(s.data?.despesas)} />
                <StatTile rotulo="Saldo" valor={fmt(s.data?.saldo)} detalhe="receitas − despesas" />
            </div>
            <div className="grid-2 metricas-graficos">
                <section className="card">
                    <h2>Receitas e despesas por mês</h2>
                    <ResponsiveContainer width="100%" height={260}>
                        <BarChart data={fluxo} margin={{ top: 0, right: 8, left: 0, bottom: 0 }} barGap={2}>
                            <CartesianGrid vertical={false} stroke="var(--grid)" />
                            <XAxis dataKey="mes" tickFormatter={mesCurto} minTickGap={8} {...EIXO} axisLine={{ stroke: 'var(--border)' }} />
                            <YAxis tickFormatter={compacto} {...EIXO} axisLine={false} width={48} />
                            <Tooltip
                                cursor={{ fill: 'var(--surface-2)' }}
                                content={(p) => <ChartTooltip {...p} label={mesCurto(String(p.label ?? ''))} formatar={moeda} />}
                            />
                            <Legend {...LEGENDA} />
                            <Bar dataKey="receitas" name="receitas" fill="var(--series-1)" radius={[4, 4, 0, 0]} maxBarSize={18} isAnimationActive={false} />
                            <Bar dataKey="despesas" name="despesas" fill="var(--series-2)" radius={[4, 4, 0, 0]} maxBarSize={18} isAnimationActive={false} />
                        </BarChart>
                    </ResponsiveContainer>
                </section>
                <section className="card">
                    <h2>Saldo acumulado <span className="pequeno">desde o início do período</span></h2>
                    <ResponsiveContainer width="100%" height={260}>
                        <LineChart data={fluxo} margin={{ top: 28, right: 12, left: 0, bottom: 0 }}>
                            <CartesianGrid vertical={false} stroke="var(--grid)" />
                            <XAxis dataKey="mes" tickFormatter={mesCurto} minTickGap={8} {...EIXO} axisLine={{ stroke: 'var(--border)' }} />
                            <YAxis tickFormatter={compacto} {...EIXO} axisLine={false} width={48} />
                            <Tooltip
                                cursor={{ stroke: 'var(--text-3)', strokeDasharray: '3 3' }}
                                content={(p) => <ChartTooltip {...p} label={mesCurto(String(p.label ?? ''))} formatar={moeda} />}
                            />
                            <ReferenceLine y={0} stroke="var(--border)" />
                            <Line dataKey="saldo" name="saldo" stroke="var(--series-1)" strokeWidth={2} dot={false} activeDot={{ r: 4, stroke: 'var(--surface)', strokeWidth: 2 }} isAnimationActive={false} />
                        </LineChart>
                    </ResponsiveContainer>
                </section>
            </div>
            <div className="grid-2">
                <section className="card">
                    <h2>Receitas por categoria</h2>
                    <Ranking linhas={receitas} rotulo={(c) => c.categoria} valor={(c) => c.total} nomeValor="receitas" formatar={moeda} />
                </section>
                <section className="card">
                    <h2>Despesas por categoria</h2>
                    <Ranking linhas={despesas} rotulo={(c) => c.categoria} valor={(c) => c.total} nomeValor="despesas" formatar={moeda} />
                </section>
            </div>
        </>
    );
}

function Atuacao({ periodo, setPeriodo }: ComPeriodo) {
    const [ordem, setOrdem] = useState<'mais' | 'menos'>('mais');
    const [criterio, setCriterio] = useState<'participacoes' | 'impacto'>('participacoes');
    const menos = useMenosParticipativos({ ...periodo, criterio, limite: 10 });
    const papeis = useAtuacaoPorPapel({ ...periodo, ordem, limite: 3 });
    const cargos = useAtuacaoPorCargo({ ...periodo, ordem, limite: 3 });

    return (
        <>
            <div className="filtros">
                <CamposPeriodo valor={periodo} onChange={setPeriodo} />
                <label>Ordem
                    <select value={ordem} onChange={(e) => setOrdem(e.target.value as 'mais' | 'menos')}>
                        <option value="mais">Mais atuantes</option>
                        <option value="menos">Menos atuantes</option>
                    </select>
                </label>
                <label>Critério
                    <select value={criterio} onChange={(e) => setCriterio(e.target.value as 'participacoes' | 'impacto')}>
                        <option value="participacoes">Participações</option>
                        <option value="impacto">Impacto nas redes</option>
                    </select>
                </label>
            </div>
            <section className="social-secao">
                <h2>Membros que menos participaram ou impactaram</h2>
                <Table
                    colunas={[
                        { titulo: '#', render: (m) => m.posicao, numero: true },
                        { titulo: 'Membro', render: (m) => nomePessoa(m) },
                        { titulo: 'Participações', render: (m) => numero(m.participacoes), numero: true },
                        { titulo: 'Posts', render: (m) => numero(m.posts_distintos), numero: true },
                        { titulo: 'Impacto', render: (m) => numero(m.impacto), numero: true },
                    ]}
                    linhas={menos.data}
                    chave={(m) => m.id_pessoa}
                    loading={menos.loading}
                    error={menos.error}
                    vazio="Nenhum membro no período."
                />
            </section>
            <div className="grid-2" style={{ marginTop: 24 }}>
                <section className="card">
                    <h2>Por papel exercido <span className="pequeno">participações no papel</span></h2>
                    <Table
                        colunas={[
                            { titulo: 'Papel', render: (a) => a.papel },
                            { titulo: 'Pessoa', render: (a) => nomePessoa(a) },
                            { titulo: 'Participações', render: (a) => numero(a.participacoes), numero: true },
                            { titulo: 'Horas', render: (a) => numero(a.horas), numero: true },
                        ]}
                        linhas={papeis.data}
                        chave={(a) => `${a.id_papel}-${a.id_pessoa}`}
                        loading={papeis.loading}
                        error={papeis.error}
                        vazio="Sem participações no período."
                    />
                </section>
                <section className="card">
                    <h2>Por cargo ocupado <span className="pequeno">dias no cargo</span></h2>
                    <Table
                        colunas={[
                            { titulo: 'Setor', render: (a) => a.setor },
                            { titulo: 'Cargo', render: (a) => a.cargo },
                            { titulo: 'Pessoa', render: (a) => nomePessoa(a) },
                            { titulo: 'Dias', render: (a) => numero(a.dias_no_cargo), numero: true },
                        ]}
                        linhas={cargos.data}
                        chave={(a) => `${a.id_setor}-${a.id_cargo}-${a.id_pessoa}`}
                        loading={cargos.loading}
                        error={cargos.error}
                        vazio="Nenhum cargo no período."
                    />
                </section>
            </div>
        </>
    );
}

function Requisitos({ periodo, setPeriodo }: ComPeriodo) {
    const requisitos = useRequisitosDemandados({ ...periodo, limite: 15 });
    return (
        <>
            <div className="filtros">
                <CamposPeriodo valor={periodo} onChange={setPeriodo} />
            </div>
            <div className="grid-2">
                <section className="card">
                    <h2>Requisitos mais exigidos <span className="pequeno">atividades que exigem</span></h2>
                    <Ranking linhas={requisitos.data} rotulo={(r) => r.nome} valor={(r) => r.atividades} nomeValor="atividades" />
                </section>
                <section className="card">
                    <h2>Detalhe</h2>
                    <Table
                        colunas={[
                            { titulo: 'Requisito', render: (r) => r.nome },
                            { titulo: 'Atividades', render: (r) => numero(r.atividades), numero: true },
                            { titulo: 'Obrigatório em', render: (r) => numero(r.obrigatorias), numero: true },
                            { titulo: 'Nível médio', render: (r) => (r.nivel_medio == null ? '—' : r.nivel_medio.toFixed(1).replace('.', ',')), numero: true },
                        ]}
                        linhas={requisitos.data}
                        chave={(r) => r.id_requisito}
                        loading={requisitos.loading}
                        error={requisitos.error}
                        vazio="Nenhum requisito no período."
                    />
                </section>
            </div>
        </>
    );
}

export default MetricasInternas;
