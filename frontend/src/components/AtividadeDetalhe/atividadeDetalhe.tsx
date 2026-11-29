import { X } from 'lucide-react';
import { useState } from 'react';
import { Link } from 'react-router';
import { AtividadeDialog, FeedbackDialog, ParticipacaoDialog, RequisitoAtividadeDialog } from '../../pages/dialogs/atividade';
import { TarefaDialog } from '../../pages/dialogs/tarefa';
import { useFeedbacks } from '../../hooks/feedbacks';
import { useRequisitos, useRequisitosAtividade } from '../../hooks/requisitos';
import type { Feedback } from '../../interfaces/feedbacks';
import type { ParticipanteAtividade } from '../../interfaces/participacoes';
import type { Tarefa } from '../../interfaces/tarefas';
import { removerAtividade } from '../../services/atividades';
import { removerFeedback } from '../../services/feedbacks';
import { removerParticipacao } from '../../services/participacoes';
import { removerRequisitoAtividade } from '../../services/requisitos';
import { concluirTarefa, removerTarefa } from '../../services/tarefas';
import Button from '../Button/button';
import { useAtividade, useAtividadesExtensao } from '../../hooks/atividades';
import { useImpactoAex, useParticipantesAtividade } from '../../hooks/metricas';
import { useSetores } from '../../hooks/setores';
import { useTarefas } from '../../hooks/tarefas';
import type { AtividadeDetalhe as Detalhe } from '../../interfaces/atividades';
import type { CategoriaPessoa } from '../../interfaces/pessoa';
import { data, hoje, numero, pct, texto } from '../../utils/formato';
import Badge from '../Badge/badge';
import StatTile from '../StatTile/statTile';
import '../StatTile/statTile.css';
import Table, { type Coluna } from '../Table/table';
import './atividadeDetalhe.css';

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

async function apagar(pergunta: string, acao: () => Promise<unknown>, depois: () => void) {
    if (!confirm(pergunta)) return;
    try {
        await acao();
        depois();
    } catch (e) {
        alert((e as Error).message);
    }
}

function AtividadeDetalhe({ id, editavel, onAlterada }: { id: number; editavel?: boolean; onAlterada?: (apagada?: boolean) => void }) {
    const atividade = useAtividade(id);
    const participantes = useParticipantesAtividade(id, { limit: 2000 });
    const [dialog, setDialog] = useState<{ tipo: 'editar' | 'inscrever' } | { tipo: 'participacao'; p: ParticipanteAtividade }>();
    const fechar = () => setDialog(undefined);
    const a = atividade.data;

    if (atividade.error) return <p className="erro-texto">{atividade.error.message}</p>;
    if (!a) return <p className="muted">Carregando…</p>;

    const responsaveis = participantes.data?.filter((p) => p.papel !== PUBLICO);
    const publico = participantes.data?.filter((p) => p.papel === PUBLICO);
    const acoesInscricao: Coluna<ParticipanteAtividade>[] = editavel ? [{
        titulo: '',
        render: (p) => (
            <span className="acoes-linha">
                <Button variant="ghost" size="sm" onClick={() => setDialog({ tipo: 'participacao', p })}>Editar</Button>
                <Button
                    variant="ghost"
                    size="sm"
                    color="red"
                    onClick={() => apagar(`Remover a inscrição de ${p.nome} (${p.papel})?`, () => removerParticipacao(p.id_participacao), participantes.reload)}
                >
                    Remover
                </Button>
            </span>
        ),
    }] : [];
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
                {editavel && (
                    <span className="acoes-linha atividade-acoes">
                        <Button variant="secondary" size="sm" onClick={() => setDialog({ tipo: 'editar' })}>Editar</Button>
                        <Button
                            variant="outline"
                            size="sm"
                            color="red"
                            onClick={() => apagar(`Apagar "${a.nome}"? Inscrições, tarefas e vínculos impedem a remoção.`, () => removerAtividade(id), () => onAlterada?.(true))}
                        >
                            Apagar
                        </Button>
                    </span>
                )}
            </div>
            {a.descricao && <p>{a.descricao}</p>}
            <DadosDoSubtipo a={a} />

            {a.subtipo === 'OFERECIMENTO_AEX' && <ImpactoAex idAe={a.id_ae} idAtividade={a.id_atividade} vagas={a.vagas} encerrada={a.status === 'concluida'} />}

            <h3 className="titulo-com-acao">
                Responsáveis e equipe
                {editavel && <Button variant="ghost" size="sm" onClick={() => setDialog({ tipo: 'inscrever' })}>Inscrever pessoa</Button>}
            </h3>
            <Table
                colunas={[
                    { titulo: 'Nome', render: nomePessoa },
                    { titulo: 'Papel', render: (p) => p.papel },
                    { titulo: 'Vínculo', render: (p) => CATEGORIA[p.categoria] },
                    { titulo: 'Status', render: (p) => <Badge valor={p.status} /> },
                    ...acoesInscricao,
                ]}
                linhas={responsaveis}
                chave={(p) => `${p.id_pessoa}-${p.id_papel}`}
                loading={participantes.loading}
                error={participantes.error}
                vazio="Nenhum responsável registrado."
            />

            {a.subtipo === 'PROJETO' && (
                <TarefasDoProjeto
                    id={a.id_atividade}
                    editavel={editavel}
                    // Responsável pela tarefa: membros inscritos no projeto
                    equipe={(participantes.data ?? [])
                        .filter((p) => p.categoria === 'membro' || p.categoria === 'membro_e_colaborador')
                        .filter((p, i, l) => l.findIndex((x) => x.id_pessoa === p.id_pessoa) === i)
                        .map((p) => ({ id: p.id_pessoa, nome: p.nome }))}
                />
            )}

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
                            ...acoesInscricao,
                        ]}
                        linhas={publico}
                        chave={(p) => `${p.id_pessoa}-${p.id_papel}`}
                        loading={participantes.loading}
                        error={participantes.error}
                        vazio="Ninguém inscrito ainda."
                    />
                </>
            )}

            {editavel && a.subtipo !== 'REUNIAO' && <RequisitosDaAtividade id={id} />}
            {editavel && a.subtipo === 'OFERECIMENTO_AEX' && <FeedbacksDaAex id={id} onMudou={atividade.reload} />}

            {dialog?.tipo === 'editar' && (
                <AtividadeDialog atividade={a} onFechar={fechar} onSalvo={() => { fechar(); atividade.reload(); onAlterada?.(); }} />
            )}
            {dialog?.tipo === 'inscrever' && (
                <ParticipacaoDialog idAtividade={id} onFechar={fechar} onSalvo={() => { fechar(); participantes.reload(); }} />
            )}
            {dialog?.tipo === 'participacao' && (
                <ParticipacaoDialog idAtividade={id} participante={dialog.p} onFechar={fechar} onSalvo={() => { fechar(); participantes.reload(); }} />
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

function TarefasDoProjeto({ id, editavel, equipe }: { id: number; editavel?: boolean; equipe: { id: number; nome: string }[] }) {
    const tarefas = useTarefas({ id_atividade: id, limit: 500 });
    const [aberta, setAberta] = useState<Tarefa | 'nova'>();
    const atrasada = (prazo: string | null, status: string) => !!prazo && prazo < hoje() && status !== 'concluida';
    const responsavel = (idMembro: number | null) => (idMembro == null ? '—' : equipe.find((m) => m.id === idMembro)?.nome ?? `#${idMembro}`);
    return (
        <>
            <h3 className="titulo-com-acao">
                Tarefas
                {editavel && <Button variant="ghost" size="sm" onClick={() => setAberta('nova')}>Nova tarefa</Button>}
            </h3>
            <Table
                colunas={[
                    { titulo: 'Tarefa', render: (t) => <span className="cel-principal">{t.titulo}</span> },
                    { titulo: 'Responsável', render: (t) => responsavel(t.id_membro) },
                    { titulo: 'Prazo', render: (t) => data(t.prazo), numero: true },
                    { titulo: 'Status', render: (t) => <Badge valor={atrasada(t.prazo, t.status) ? 'atrasada' : t.status} /> },
                    ...(editavel ? [{
                        titulo: '',
                        render: (t: Tarefa) => (
                            <span className="acoes-linha">
                                {t.status !== 'concluida' && (
                                    <Button variant="ghost" size="sm" onClick={async () => { await concluirTarefa(t.id_tarefa); tarefas.reload(); }}>Concluir</Button>
                                )}
                                <Button variant="ghost" size="sm" onClick={() => setAberta(t)}>Editar</Button>
                                <Button variant="ghost" size="sm" color="red" onClick={() => apagar(`Apagar a tarefa "${t.titulo}"?`, () => removerTarefa(t.id_tarefa), tarefas.reload)}>
                                    Apagar
                                </Button>
                            </span>
                        ),
                    }] : []),
                ]}
                linhas={tarefas.data}
                chave={(t) => t.id_tarefa}
                loading={tarefas.loading}
                error={tarefas.error}
                vazio="Sem tarefas."
            />
            {aberta && (
                <TarefaDialog
                    tarefa={aberta === 'nova' ? undefined : aberta}
                    idAtividade={id}
                    membros={equipe}
                    onFechar={() => setAberta(undefined)}
                    onSalvo={() => { setAberta(undefined); tarefas.reload(); }}
                />
            )}
        </>
    );
}

function RequisitosDaAtividade({ id }: { id: number }) {
    const vinculados = useRequisitosAtividade(id);
    const requisitos = useRequisitos();
    const [adicionando, setAdicionando] = useState(false);
    const nome = (idReq: number) => requisitos.data?.find((r) => r.id_requisito === idReq)?.nome ?? `#${idReq}`;
    return (
        <>
            <h3 className="titulo-com-acao">
                Requisitos
                <Button variant="ghost" size="sm" onClick={() => setAdicionando(true)}>Adicionar</Button>
            </h3>
            {vinculados.data?.length ? (
                <div className="pilulas">
                    {vinculados.data.map((r) => (
                        <span key={r.id_requisito} className="pilula">
                            {nome(r.id_requisito)}{r.nivel != null && ` · nível ${r.nivel}`}{r.obrigatorio && ' · obrigatório'}
                            <button
                                type="button"
                                className="pilula-remover"
                                aria-label={`Remover ${nome(r.id_requisito)}`}
                                onClick={() => apagar(`Remover o requisito ${nome(r.id_requisito)}?`, () => removerRequisitoAtividade(id, r.id_requisito), vinculados.reload)}
                            >
                                <X size={12} />
                            </button>
                        </span>
                    ))}
                </div>
            ) : <p className="muted">{vinculados.loading ? 'Carregando…' : 'Nenhum requisito.'}</p>}
            {adicionando && (
                <RequisitoAtividadeDialog
                    idAtividade={id}
                    jaTem={vinculados.data?.map((r) => r.id_requisito) ?? []}
                    onFechar={() => setAdicionando(false)}
                    onSalvo={() => { setAdicionando(false); vinculados.reload(); }}
                />
            )}
        </>
    );
}

function FeedbacksDaAex({ id, onMudou }: { id: number; onMudou: () => void }) {
    const feedbacks = useFeedbacks({ id_atividade: id, limit: 500 });
    const [novo, setNovo] = useState(false);
    const mudou = () => { feedbacks.reload(); onMudou(); };
    return (
        <>
            <h3 className="titulo-com-acao">
                Feedbacks
                <Button variant="ghost" size="sm" onClick={() => setNovo(true)}>Registrar</Button>
            </h3>
            <Table
                colunas={[
                    { titulo: 'Data', render: (f: Feedback) => data(f.data), numero: true },
                    { titulo: 'Nota', render: (f) => numero(f.nota), numero: true },
                    { titulo: 'Origem', render: (f) => texto(f.origem) },
                    { titulo: 'Comentário', render: (f) => texto(f.comentario) },
                    {
                        titulo: '',
                        render: (f) => (
                            <Button variant="ghost" size="sm" color="red" onClick={() => apagar('Apagar este feedback?', () => removerFeedback(f.id_feedback), mudou)}>
                                Apagar
                            </Button>
                        ),
                    },
                ]}
                linhas={feedbacks.data}
                chave={(f) => f.id_feedback}
                loading={feedbacks.loading}
                error={feedbacks.error}
                vazio="Nenhum feedback."
            />
            {novo && <FeedbackDialog idAtividade={id} onFechar={() => setNovo(false)} onSalvo={() => { setNovo(false); mudou(); }} />}
        </>
    );
}

export default AtividadeDetalhe;
