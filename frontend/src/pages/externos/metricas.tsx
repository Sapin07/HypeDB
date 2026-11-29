import { useSearchParams } from 'react-router';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import Badge from '../../components/Badge/badge';
import ChartTooltip from '../../components/ChartTooltip/chartTooltip';
import Empilhado from '../../components/Empilhado/empilhado';
import PageHeader from '../../components/PageHeader/pageHeader';
import CamposPeriodo, { usePeriodo, type Periodo } from '../../components/Periodo/periodo';
import Ranking from '../../components/Ranking/ranking';
import StatTile from '../../components/StatTile/statTile';
import '../../components/StatTile/statTile.css';
import Table from '../../components/Table/table';
import Tabs from '../../components/Tabs/tabs';
import { useEventosRecentes, useImpactoAex, useMaisParticipativos } from '../../hooks/metricas';
import { data, numero, pct } from '../../utils/formato';
import '../internos/metricas.css';
import '../internos/social.css';

const TABS = [
    { id: 'eventos', rotulo: 'Eventos' },
    { id: 'aex', rotulo: 'AEX' },
    { id: 'publico', rotulo: 'Público recorrente' },
];

function MetricasExternas() {
    const [params, setParams] = useSearchParams();
    const tab = TABS.find((t) => t.id === params.get('tab'))?.id ?? 'eventos';
    const [periodo, setPeriodo] = usePeriodo();

    return (
        <>
            <PageHeader titulo="Métricas externas" subtitulo="Alcance de eventos e AEX e retorno do público" />
            <Tabs tabs={TABS} valor={tab} onChange={(id) => setParams({ tab: id })} />
            <div className="filtros">
                <CamposPeriodo valor={periodo} onChange={setPeriodo} />
            </div>
            {tab === 'eventos' && <Eventos periodo={periodo} />}
            {tab === 'aex' && <Aex periodo={periodo} />}
            {tab === 'publico' && <PublicoRecorrente periodo={periodo} />}
        </>
    );
}

function Eventos({ periodo }: { periodo: Periodo }) {
    const eventos = useEventosRecentes({ ...periodo, limit: 20 });
    const comPublico = [...(eventos.data ?? [])].sort((a, b) => b.externos - a.externos).slice(0, 10);
    const ocupacao = (eventos.data ?? [])
        .filter((e) => e.capacidade)
        .map((e) => ({ nome: e.nome, pct: (100 * e.participantes) / e.capacidade! }))
        .sort((a, b) => b.pct - a.pct);

    return (
        <>
            <div className="grid-2">
                <section className="card">
                    <h2>Público externo por evento <span className="pequeno">top 10 do período</span></h2>
                    <Ranking linhas={comPublico} rotulo={(e) => e.nome} valor={(e) => e.externos} nomeValor="externos" />
                </section>
                <section className="card">
                    <h2>Ocupação <span className="pequeno">participantes / capacidade</span></h2>
                    <Ranking linhas={ocupacao} rotulo={(e) => e.nome} valor={(e) => e.pct} nomeValor="da capacidade" formatar={pct} />
                </section>
            </div>
            <section className="social-secao">
                <h2>Eventos recentes</h2>
                <Table
                    colunas={[
                        { titulo: 'Evento', render: (e) => e.nome },
                        { titulo: 'Tipo', render: (e) => e.tipo_evento ?? '—' },
                        { titulo: 'Data', render: (e) => data(e.data_inicio), numero: true },
                        { titulo: 'Status', render: (e) => <Badge valor={e.status} /> },
                        {
                            titulo: 'Participantes',
                            render: (e) => (e.capacidade ? `${numero(e.participantes)} / ${numero(e.capacidade)}` : numero(e.participantes)),
                            numero: true,
                        },
                        { titulo: 'Membros', render: (e) => numero(e.membros), numero: true },
                        { titulo: 'Colab.', render: (e) => numero(e.colaboradores), numero: true },
                        { titulo: 'Externos', render: (e) => numero(e.externos), numero: true },
                    ]}
                    linhas={eventos.data}
                    chave={(e) => e.id_atividade}
                    loading={eventos.loading}
                    error={eventos.error}
                    vazio="Nenhum evento no período."
                />
                <p className="pequeno">Quem é membro e colaborador conta nas duas colunas.</p>
            </section>
        </>
    );
}

function Aex({ periodo }: { periodo: Periodo }) {
    const aex = useImpactoAex(periodo);
    const rotulo = (a: { nome: string; periodo: string | null; data_inicio: string }) => `${a.nome.split(' - ')[0]} ${a.periodo ?? data(a.data_inicio)}`;
    return (
        <>
            <div className="grid-2 metricas-graficos">
                <section className="card">
                    <h2>Satisfação por turma <span className="pequeno">feedbacks com nota</span></h2>
                    <Empilhado
                        linhas={aex.data?.filter((a) => a.total_feedbacks > 0)}
                        rotulo={rotulo}
                        percentual
                        series={[
                            { chave: 'pct_positivo', nome: 'positivo', cor: 'var(--series-1)' },
                            { chave: 'pct_neutro', nome: 'neutro', cor: 'var(--neutro)' },
                            { chave: 'pct_negativo', nome: 'negativo', cor: 'var(--div-neg)' },
                        ]}
                    />
                </section>
                <section className="card">
                    <h2>Conclusão por turma <span className="pequeno">turmas encerradas</span></h2>
                    <Ranking
                        linhas={aex.data?.filter((a) => a.status === 'concluida' && a.pct_conclusao != null).sort((a, b) => a.pct_conclusao! - b.pct_conclusao!)}
                        rotulo={rotulo}
                        valor={(a) => a.pct_conclusao!}
                        nomeValor="concluíram"
                        formatar={pct}
                    />
                </section>
            </div>
            <section className="card">
                <h2>Comunidade atendida por AEX <span className="pequeno">participantes que não são membros</span></h2>
                <Ranking
                    linhas={[...(aex.data ?? [])].sort((a, b) => b.comunidade_atendida - a.comunidade_atendida).slice(0, 10)}
                    rotulo={rotulo}
                    valor={(a) => a.comunidade_atendida}
                    nomeValor="pessoas da comunidade"
                />
            </section>
            <section className="social-secao">
                <h2>Impacto das AEX</h2>
                <Table
                    colunas={[
                        { titulo: 'AEX', render: (a) => a.nome },
                        { titulo: 'Período', render: (a) => a.periodo ?? data(a.data_inicio) },
                        { titulo: 'Status', render: (a) => <Badge valor={a.status} /> },
                        { titulo: 'Participantes', render: (a) => (a.vagas ? `${numero(a.participantes)} / ${numero(a.vagas)}` : numero(a.participantes)), numero: true },
                        { titulo: 'Comunidade', render: (a) => numero(a.comunidade_atendida), numero: true },
                        { titulo: 'Conclusão', render: (a) => pct(a.pct_conclusao), numero: true },
                        { titulo: 'Nota', render: (a) => (a.nota_media == null ? '—' : a.nota_media.toFixed(1).replace('.', ',')), numero: true },
                        { titulo: 'Positivo', render: (a) => pct(a.pct_positivo), numero: true },
                        { titulo: 'Feedbacks', render: (a) => numero(a.total_feedbacks), numero: true },
                    ]}
                    linhas={aex.data}
                    chave={(a) => a.id_atividade}
                    loading={aex.loading}
                    error={aex.error}
                    vazio="Nenhuma AEX no período."
                />
            </section>
        </>
    );
}

function PublicoRecorrente({ periodo }: { periodo: Periodo }) {
    const ranking = useMaisParticipativos({ ...periodo, categoria: 'externo', limite: 200 });
    const recorrentes = ranking.data?.filter((p) => p.participacoes >= 2);
    const total = ranking.data?.length;
    const FAIXAS = ['1', '2', '3', '4', '5+'];
    const histograma = FAIXAS.map((f, i) => ({
        faixa: f === '1' ? '1 atividade' : `${f} atividades`,
        pessoas: (ranking.data ?? []).filter((p) => (i === FAIXAS.length - 1 ? p.participacoes >= 5 : p.participacoes === i + 1)).length,
    }));
    return (
        <>
            <div className="stat-tiles">
                <StatTile rotulo="Externos atendidos" valor={numero(total)} detalhe="pessoas da comunidade com inscrição válida" />
                <StatTile rotulo="Voltaram" valor={numero(recorrentes?.length)} detalhe="2 ou mais atividades no período" />
                <StatTile rotulo="Taxa de retorno" valor={pct(total ? (100 * (recorrentes?.length ?? 0)) / total : null)} />
            </div>
            <section className="card metricas-graficos">
                <h2>Quantas vezes o público externo volta <span className="pequeno">pessoas por nº de atividades no período</span></h2>
                <ResponsiveContainer width="100%" height={220}>
                    <BarChart data={histograma} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
                        <CartesianGrid vertical={false} stroke="var(--grid)" />
                        <XAxis dataKey="faixa" tickLine={false} axisLine={{ stroke: 'var(--border)' }} tick={{ fill: 'var(--text-2)', fontSize: 12 }} />
                        <YAxis allowDecimals={false} tickLine={false} axisLine={false} tick={{ fill: 'var(--text-2)', fontSize: 12 }} width={32} />
                        <Tooltip cursor={{ fill: 'var(--surface-2)' }} content={(p) => <ChartTooltip {...p} formatar={numero} />} />
                        <Bar dataKey="pessoas" name="pessoas" fill="var(--series-1)" radius={[4, 4, 0, 0]} maxBarSize={64} isAnimationActive={false} />
                    </BarChart>
                </ResponsiveContainer>
            </section>
            <div className="grid-2">
                <section className="card">
                    <h2>Quem mais volta <span className="pequeno">atividades distintas no período</span></h2>
                    <Ranking linhas={recorrentes?.slice(0, 10)} rotulo={(p) => p.nome} valor={(p) => p.participacoes} nomeValor="atividades" />
                </section>
                <section className="card">
                    <h2>Público recorrente</h2>
                    <Table
                        colunas={[
                            { titulo: 'Pessoa', render: (p) => <span className="cel-principal">{p.nome}</span> },
                            { titulo: 'Atividades', render: (p) => numero(p.participacoes), numero: true },
                            { titulo: 'Presenças', render: (p) => numero(p.presencas), numero: true },
                            { titulo: 'Horas', render: (p) => numero(p.horas), numero: true },
                        ]}
                        linhas={recorrentes}
                        chave={(p) => p.id_pessoa}
                        loading={ranking.loading}
                        error={ranking.error}
                        vazio="Ninguém voltou no período."
                    />
                </section>
            </div>
        </>
    );
}

export default MetricasExternas;
