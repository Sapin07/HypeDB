import { Link } from 'react-router';
import { useAtividade, useAtividadesExtensao } from '../hooks/atividades';
import { useImpactoAex, useParticipantesAtividade } from '../hooks/metricas';
import { useSetores } from '../hooks/setores';
import { useTarefas } from '../hooks/tarefas';
import type { AtividadeDetalhe as Detalhe } from '../interfaces/atividades';
import type { CategoriaPessoa } from '../interfaces/pessoa';
import { data, hoje, numero, pct, texto } from '../utils/formato';
import Badge from './badge';
import StatTile from './stat-tile';
import './stat-tile.css';
import Table from './table';
import './atividade-detalhe.css';

const SUBTIPO: Record<Detalhe['subtipo'], string> = {
    EVENTO: 'Evento',
    REUNIAO: 'Reunião',
    ATIVIDADE_SETOR: 'Atividade de setor',
    PROJETO: 'Projeto',
    OFERECIMENTO_AEX: 'Oferecimento de AEX',
};
export const nomeSubtipo = (s: Detalhe['subtipo']) => SUBTIPO[s];

const PUBLICO = 'Participante';

const CATEGORIA: Record<CategoriaPessoa, string> = {
    membro: 'membro',
    colaborador: 'colaborador',
    membro_e_colaborador: 'membro e colaborador',
    externo: 'externo',
};

/** Detalhe de qualquer atividade: dados do subtipo, responsáveis, público e (projeto) tarefas. */
function AtividadeDetalhe({ id }: { id: number }) {
    const atividade = useAtividade(id);
    const participantes = useParticipantesAtividade(id, { limit: 2000 });
    const a = atividade.data;

    if (atividade.error) return <p className="erro-texto">{atividade.error.message}</p>;
    if (!a) return <p className="muted">Carregando…</p>;

    const responsaveis = participantes.data?.filter((p) => p.papel !== PUBLICO);
    const publico = participantes.data?.filter((p) => p.papel === PUBLICO);
    const nomePessoa = (p: { id_pessoa: number; nome: string; categoria: CategoriaPessoa }) =>
        p.categoria === 'membro' || p.categoria === 'membro_e_colaborador'
            ? <Link to={`/internos/membros/${p.id_pessoa}`} className="cel-principal">{p.nome}</Link>
            : <span className="cel-principal">{p.nome}</span>;

    return (
        <div className="atividade-detalhe">
            <div className="atividade-cabecalho">
                <span className="pilula">{nomeSubtipo(a.subtipo)}</span>
                <Badge valor={a.status} />
                <span className="muted">{data(a.data_inicio)}{a.data_fim && a.data_fim !== a.data_inicio ? ` → ${data(a.data_fim)}` : ''}</span>
            </div>
            {a.descricao && <p>{a.descricao}</p>}
            <DadosDoSubtipo a={a} />

            {a.subtipo === 'OFERECIMENTO_AEX' && <ImpactoAex idAe={a.id_ae} idAtividade={a.id_atividade} vagas={a.vagas} encerrada={a.status === 'concluida'} />}

            <h3>Responsáveis e equipe</h3>
            <Table
                colunas={[
                    { titulo: 'Nome', render: nomePessoa },
                    { titulo: 'Papel', render: (p) => p.papel },
                    { titulo: 'Vínculo', render: (p) => CATEGORIA[p.categoria] },
                    { titulo: 'Status', render: (p) => <Badge valor={p.status} /> },
                ]}
                linhas={responsaveis}
                chave={(p) => `${p.id_pessoa}-${p.id_papel}`}
                loading={participantes.loading}
                error={participantes.error}
                vazio="Nenhum responsável registrado."
            />

            {a.subtipo === 'PROJETO' && <TarefasDoProjeto id={a.id_atividade} />}

            {(a.subtipo === 'EVENTO' || a.subtipo === 'OFERECIMENTO_AEX') && (
                <>
                    <h3>
                        Público inscrito{' '}
                        {publico && <span className="pequeno">{publico.filter((p) => !['cancelado', 'desistente'].includes(p.status)).length} inscrições válidas</span>}
                    </h3>
                    <Table
                        colunas={[
                            { titulo: 'Nome', render: (p) => <>{nomePessoa(p)}<span className="cel-secundaria">{texto(p.email)}</span></> },
                            { titulo: 'Vínculo', render: (p) => CATEGORIA[p.categoria] },
                            { titulo: 'Inscrição', render: (p) => <Badge valor={p.status} /> },
                            { titulo: 'Presente', render: (p) => (p.presente == null ? '—' : p.presente ? 'sim' : 'não') },
                        ]}
                        linhas={publico}
                        chave={(p) => `${p.id_pessoa}-${p.id_papel}`}
                        loading={participantes.loading}
                        error={participantes.error}
                        vazio="Ninguém inscrito ainda."
                    />
                </>
            )}
        </div>
    );
}

function DadosDoSubtipo({ a }: { a: Detalhe }) {
    const setores = useSetores();
    const aexs = useAtividadesExtensao();
    const setor = (id: number | null) => (id == null ? null : setores.data?.find((s) => s.id_setor === id)?.nome ?? `#${id}`);

    switch (a.subtipo) {
        case 'EVENTO':
            return (
                <dl className="dados">
                    <dt>Tipo</dt><dd>{texto(a.tipo_evento)}</dd>
                    <dt>Capacidade</dt><dd>{numero(a.capacidade)}</dd>
                </dl>
            );
        case 'REUNIAO':
            return (
                <dl className="dados">
                    <dt>Setor</dt><dd>{setor(a.id_setor) ?? 'Reunião geral'}</dd>
                    <dt>Pauta</dt><dd>{texto(a.pauta)}</dd>
                    <dt>Ata</dt><dd>{a.link_ata ? <a href={a.link_ata} target="_blank" rel="noreferrer">abrir</a> : '—'}</dd>
                </dl>
            );
        case 'ATIVIDADE_SETOR':
            return (
                <dl className="dados">
                    <dt>Setor</dt><dd>{setor(a.id_setor)}</dd>
                    <dt>Tipo</dt><dd>{texto(a.tipo)}</dd>
                </dl>
            );
        case 'PROJETO':
            return (
                <dl className="dados">
                    <dt>Tipo</dt><dd>{a.tipo.length ? a.tipo.join(', ') : '—'}</dd>
                    <dt>Equipe</dt><dd>{a.min_membros || a.max_membros ? `${a.min_membros ?? '?'} a ${a.max_membros ?? '?'} membros` : '—'}</dd>
                </dl>
            );
        case 'OFERECIMENTO_AEX': {
            const ae = aexs.data?.find((x) => x.id_ae === a.id_ae);
            return (
                <dl className="dados">
                    <dt>AEX</dt><dd>{ae ? `${ae.sigla} · ${ae.nome}` : `#${a.id_ae}`}</dd>
                    <dt>Período</dt><dd>{texto(a.periodo)}</dd>
                    <dt>Vagas</dt><dd>{numero(a.vagas)}</dd>
                    <dt>Carga horária</dt><dd>{a.carga_horaria == null ? '—' : `${numero(a.carga_horaria)} h`}</dd>
                </dl>
            );
        }
    }
}

function ImpactoAex({ idAe, idAtividade, vagas, encerrada }: {
    idAe: number; idAtividade: number; vagas: number | null; encerrada: boolean;
}) {
    const impacto = useImpactoAex({ id_ae: idAe });
    const i = impacto.data?.find((x) => x.id_atividade === idAtividade);
    if (!i) return null;
    return (
        <div className="stat-tiles">
            <StatTile rotulo="Inscritos" valor={numero(i.participantes)} detalhe={vagas ? `de ${vagas} vagas` : undefined} />
            <StatTile rotulo="Comunidade atendida" valor={numero(i.comunidade_atendida)} detalhe="inscritos que não são membros" />
            {/* Conclusão só faz sentido depois que o oferecimento termina */}
            <StatTile rotulo="Conclusão" valor={encerrada ? pct(i.pct_conclusao) : '—'} detalhe={encerrada ? `${i.concluintes} concluintes` : 'ao fim do oferecimento'} />
            <StatTile rotulo="Nota média" valor={i.nota_media == null ? '—' : i.nota_media.toFixed(1).replace('.', ',')} detalhe={`${i.total_feedbacks} feedbacks`} />
        </div>
    );
}

function TarefasDoProjeto({ id }: { id: number }) {
    const tarefas = useTarefas({ id_atividade: id, limit: 500 });
    const atrasada = (prazo: string | null, status: string) => !!prazo && prazo < hoje() && status !== 'concluida';
    return (
        <>
            <h3>Tarefas</h3>
            <Table
                colunas={[
                    { titulo: 'Tarefa', render: (t) => <span className="cel-principal">{t.titulo}</span> },
                    { titulo: 'Prazo', render: (t) => data(t.prazo), numero: true },
                    { titulo: 'Status', render: (t) => <Badge valor={atrasada(t.prazo, t.status) ? 'atrasada' : t.status} /> },
                ]}
                linhas={tarefas.data}
                chave={(t) => t.id_tarefa}
                loading={tarefas.loading}
                error={tarefas.error}
                vazio="Sem tarefas."
            />
        </>
    );
}

export default AtividadeDetalhe;
