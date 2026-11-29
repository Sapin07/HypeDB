import { ArrowLeft, X } from 'lucide-react';
import { useState } from 'react';
import { Link, useParams } from 'react-router';
import Badge from '../../components/Badge/badge';
import Button from '../../components/Button/button';
import PageHeader from '../../components/PageHeader/pageHeader';
import SetorLogo from '../../components/SetorLogo/setorLogo';
import Table from '../../components/Table/table';
import { useHistoricoPessoa } from '../../hooks/metricas';
import { useExpertises, useExpertisesPessoa, useMembro, usePessoa } from '../../hooks/pessoa';
import { useCargos, useOcupa, useSetores } from '../../hooks/setores';
import { useTarefas } from '../../hooks/tarefas';
import { ApiError } from '../../services/api';
import type { Ocupa } from '../../interfaces/setores';
import type { Tarefa } from '../../interfaces/tarefas';
import { removerExpertisePessoa } from '../../services/pessoa';
import { concluirTarefa, removerTarefa } from '../../services/tarefas';
import { DesligarDialog, EncerrarCargoDialog, ExpertiseDialog, NovoCargoDialog, TransferirDialog } from '../dialogs/membro';
import { EditarMembroDialog } from '../dialogs/pessoa';
import { TarefaDialog } from '../dialogs/tarefa';
import { data, hoje, numero, texto } from '../../utils/formato';
import './membro.css';

function Membro() {
    const id = Number(useParams().id);
    const pessoa = usePessoa(id);
    const membro = useMembro(id);
    const cargosOcupados = useOcupa({ id_membro: id, apenas_ativas: false });
    const setores = useSetores();
    const cargos = useCargos();
    const expertisesPessoa = useExpertisesPessoa(id);
    const expertises = useExpertises();
    const tarefas = useTarefas({ id_membro: id });
    const historico = useHistoricoPessoa(id, { limit: 200 });
    const [aberto, setAberto] = useState<
        | { tipo: 'editar' | 'desligar' | 'novo-cargo' | 'expertise' | 'nova-tarefa' }
        | { tipo: 'transferir' | 'encerrar'; ocupa: Ocupa }
        | { tipo: 'tarefa'; tarefa: Tarefa }
    >();
    const fechar = () => setAberto(undefined);

    const erro = pessoa.error ?? membro.error;
    if (erro) {
        return (
            <>
                <Link to="/internos/setores" className="voltar"><ArrowLeft size={14} /> Setores</Link>
                <p className="erro-texto">{erro instanceof ApiError && erro.status === 404 ? 'Membro não encontrado.' : erro.message}</p>
            </>
        );
    }
    const p = pessoa.data;
    const m = membro.data;
    if (!p || !m) return <p className="muted">Carregando…</p>;

    const nomeSetor = (idSetor: number) => setores.data?.find((s) => s.id_setor === idSetor)?.nome ?? `#${idSetor}`;
    const nomeCargo = (idCargo: number) => cargos.data?.find((c) => c.id_cargo === idCargo)?.nome ?? `#${idCargo}`;
    const nomeExpertise = (idExp: number) => expertises.data?.find((e) => e.id_expertise === idExp)?.nome ?? `#${idExp}`;
    // Nome do projeto da tarefa: vem do histórico de participações (quem tem tarefa participa do projeto)
    const nomeAtividade = (idAtv: number) => historico.data?.find((h) => h.id_atividade === idAtv)?.atividade ?? `Projeto #${idAtv}`;
    const projetos = [...new Map((historico.data ?? [])
        .filter((h) => h.subtipo === 'PROJETO' && h.status_atividade !== 'concluida' && h.status_atividade !== 'cancelada')
        .map((h) => [h.id_atividade, { id: h.id_atividade, nome: h.atividade }])).values()];
    const apagarTarefa = async (t: Tarefa) => {
        if (!confirm(`Apagar a tarefa "${t.titulo}"?`)) return;
        await removerTarefa(t.id_tarefa);
        tarefas.reload();
    };
    const nomes = { setores: setores.data ?? [], cargos: cargos.data ?? [] };
    const salvoCargos = () => { fechar(); cargosOcupados.reload(); };
    const atrasada = (prazo: string | null, status: string) => !!prazo && prazo < hoje() && status !== 'concluida';

    return (
        <>
            <Link to="/internos/setores" className="voltar"><ArrowLeft size={14} /> Setores</Link>
            <PageHeader
                titulo={<>{p.nome} <Badge valor={m.status} /></>}
                subtitulo={[m.curso_graduacao, m.nusp && `NUSP ${m.nusp}`].filter(Boolean).join(' · ') || undefined}
                acoes={<>
                    <Button variant="secondary" onClick={() => setAberto({ tipo: 'editar' })}>Editar</Button>
                    {m.status !== 'ex-membro' && (
                        <Button variant="outline" color="red" onClick={() => setAberto({ tipo: 'desligar' })}>Desligar</Button>
                    )}
                </>}
            />

            <div className="membro-grid">
                <section className="card">
                    <h2>Dados</h2>
                    <dl className="dados">
                        <dt>Email</dt><dd>{texto(p.email)}</dd>
                        <dt>Telefone</dt><dd>{texto(p.telefone)}</dd>
                        <dt>Nascimento</dt><dd>{data(p.data_nascimento)}</dd>
                        <dt>Cidade</dt><dd>{texto(p.cidade)}</dd>
                        <dt>Instituição</dt><dd>{texto(p.instituicao)}</dd>
                        <dt>Ingresso na graduação</dt><dd>{texto(m.ano_ingresso_graduacao?.toString())}</dd>
                        <dt>Formação</dt><dd>{texto(m.nivel_formacao)}</dd>
                        <dt>Discord</dt><dd>{texto(m.discord)}</dd>
                        <dt>Telegram</dt><dd>{texto(m.telegram)}</dd>
                        <dt>Entrada no Hype</dt><dd>{data(m.data_entrada)}</dd>
                        {m.data_saida && <><dt>Saída</dt><dd>{data(m.data_saida)} — {texto(m.motivo_saida)}</dd></>}
                    </dl>
                </section>

                <section className="card">
                    <h2 className="titulo-com-acao">
                        Cargos
                        {m.status !== 'ex-membro' && <Button variant="ghost" size="sm" onClick={() => setAberto({ tipo: 'novo-cargo' })}>Novo cargo</Button>}
                    </h2>
                    <Table
                        colunas={[
                            { titulo: 'Setor', render: (o) => <span className="setor-celula"><SetorLogo nome={nomeSetor(o.id_setor)} />{nomeSetor(o.id_setor)}</span> },
                            { titulo: 'Cargo', render: (o) => nomeCargo(o.id_cargo) },
                            { titulo: 'Início', render: (o) => data(o.data_inicio), numero: true },
                            { titulo: 'Fim', render: (o) => (o.data_fim ? data(o.data_fim) : <Badge valor="atual" />), numero: true },
                            {
                                titulo: '',
                                render: (o) => !o.data_fim && m.status !== 'ex-membro' && (
                                    <span className="acoes-linha">
                                        <Button variant="ghost" size="sm" onClick={() => setAberto({ tipo: 'transferir', ocupa: o })}>Transferir</Button>
                                        <Button variant="ghost" size="sm" color="red" onClick={() => setAberto({ tipo: 'encerrar', ocupa: o })}>Encerrar</Button>
                                    </span>
                                ),
                            },
                        ]}
                        linhas={cargosOcupados.data}
                        chave={(o) => `${o.id_setor}-${o.data_inicio}`}
                        loading={cargosOcupados.loading}
                        error={cargosOcupados.error}
                        vazio="Nunca ocupou cargo."
                    />

                    <h2 className="membro-subtitulo titulo-com-acao">
                        Expertises
                        <Button variant="ghost" size="sm" onClick={() => setAberto({ tipo: 'expertise' })}>Adicionar</Button>
                    </h2>
                    {expertisesPessoa.data?.length ? (
                        <div className="pilulas">
                            {expertisesPessoa.data.map((e) => (
                                <span key={e.id_expertise} className="pilula">
                                    {nomeExpertise(e.id_expertise)}{e.nivel != null && ` · nível ${e.nivel}`}
                                    <button
                                        type="button"
                                        className="pilula-remover"
                                        aria-label={`Remover ${nomeExpertise(e.id_expertise)}`}
                                        onClick={async () => { await removerExpertisePessoa(id, e.id_expertise); expertisesPessoa.reload(); }}
                                    >
                                        <X size={12} />
                                    </button>
                                </span>
                            ))}
                        </div>
                    ) : (
                        <p className="muted">{expertisesPessoa.loading ? 'Carregando…' : 'Nenhuma expertise cadastrada.'}</p>
                    )}
                </section>
            </div>

            <section className="membro-secao">
                <h2 className="titulo-com-acao">
                    Tarefas
                    {projetos.length > 0 && <Button variant="ghost" size="sm" onClick={() => setAberto({ tipo: 'nova-tarefa' })}>Nova tarefa</Button>}
                </h2>
                <Table
                    colunas={[
                        { titulo: 'Tarefa', render: (t) => <span className="cel-principal">{t.titulo}</span> },
                        { titulo: 'Projeto', render: (t) => nomeAtividade(t.id_atividade) },
                        { titulo: 'Prazo', render: (t) => data(t.prazo), numero: true },
                        { titulo: 'Status', render: (t) => <Badge valor={atrasada(t.prazo, t.status) ? 'atrasada' : t.status} /> },
                        { titulo: 'Concluída em', render: (t) => data(t.data_conclusao), numero: true },
                        {
                            titulo: '',
                            render: (t) => (
                                <span className="acoes-linha">
                                    {t.status !== 'concluida' && (
                                        <Button variant="ghost" size="sm" onClick={async () => { await concluirTarefa(t.id_tarefa); tarefas.reload(); }}>Concluir</Button>
                                    )}
                                    <Button variant="ghost" size="sm" onClick={() => setAberto({ tipo: 'tarefa', tarefa: t })}>Editar</Button>
                                    <Button variant="ghost" size="sm" color="red" onClick={() => apagarTarefa(t)}>Apagar</Button>
                                </span>
                            ),
                        },
                    ]}
                    linhas={tarefas.data}
                    chave={(t) => t.id_tarefa}
                    loading={tarefas.loading}
                    error={tarefas.error}
                    vazio="Sem tarefas atribuídas."
                />
            </section>

            <section className="membro-secao">
                <h2>Atividades</h2>
                <Table
                    colunas={[
                        { titulo: 'Atividade', render: (h) => <span className="cel-principal">{h.atividade}</span> },
                        { titulo: 'Tipo', render: (h) => h.subtipo.replaceAll('_', ' ').toLowerCase() },
                        { titulo: 'Papel', render: (h) => h.papel },
                        { titulo: 'Início', render: (h) => data(h.data_inicio), numero: true },
                        { titulo: 'Participação', render: (h) => <Badge valor={h.status} /> },
                        { titulo: 'Presente', render: (h) => (h.presente == null ? '—' : h.presente ? 'sim' : 'não') },
                        { titulo: 'Horas', render: (h) => numero(h.horas), numero: true },
                    ]}
                    linhas={historico.data}
                    chave={(h) => h.id_participacao}
                    loading={historico.loading}
                    error={historico.error}
                    vazio="Nenhuma participação."
                />
            </section>

            {aberto?.tipo === 'editar' && (
                <EditarMembroDialog pessoa={p} membro={m} onFechar={fechar} onSalvo={() => { fechar(); pessoa.reload(); membro.reload(); }} />
            )}
            {aberto?.tipo === 'desligar' && (
                <DesligarDialog idPessoa={id} onFechar={fechar} onSalvo={() => { fechar(); membro.reload(); cargosOcupados.reload(); }} />
            )}
            {aberto?.tipo === 'novo-cargo' && <NovoCargoDialog idMembro={id} {...nomes} onFechar={fechar} onSalvo={salvoCargos} />}
            {aberto?.tipo === 'transferir' && <TransferirDialog atual={aberto.ocupa} {...nomes} onFechar={fechar} onSalvo={salvoCargos} />}
            {aberto?.tipo === 'encerrar' && <EncerrarCargoDialog atual={aberto.ocupa} {...nomes} onFechar={fechar} onSalvo={salvoCargos} />}
            {aberto?.tipo === 'expertise' && (
                <ExpertiseDialog
                    idPessoa={id}
                    jaTem={expertisesPessoa.data?.map((e) => e.id_expertise) ?? []}
                    onFechar={fechar}
                    onSalvo={() => { fechar(); expertisesPessoa.reload(); }}
                />
            )}
            {(aberto?.tipo === 'nova-tarefa' || aberto?.tipo === 'tarefa') && (
                <TarefaDialog
                    tarefa={aberto.tipo === 'tarefa' ? aberto.tarefa : undefined}
                    idMembro={id}
                    projetos={aberto.tipo === 'tarefa' ? [{ id: aberto.tarefa.id_atividade, nome: nomeAtividade(aberto.tarefa.id_atividade) }, ...projetos] : projetos}
                    onFechar={fechar}
                    onSalvo={() => { fechar(); tarefas.reload(); }}
                />
            )}
        </>
    );
}

export default Membro;
