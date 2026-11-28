import { ArrowLeft } from 'lucide-react';
import { useState } from 'react';
import { Link, useParams } from 'react-router';
import Badge from '../../components/Badge/badge';
import Button from '../../components/Button/button';
import Dialog from '../../components/Dialog/dialog';
import PageHeader from '../../components/PageHeader/pageHeader';
import SetorLogo from '../../components/SetorLogo/setorLogo';
import Table from '../../components/Table/table';
import { useHistoricoPessoa } from '../../hooks/metricas';
import { useExpertises, useExpertisesPessoa, useMembro, usePessoa } from '../../hooks/pessoa';
import { useCargos, useOcupa, useSetores } from '../../hooks/setores';
import { useTarefas } from '../../hooks/tarefas';
import { ApiError } from '../../services/api';
import type { Ocupa } from '../../interfaces/setores';
import { desligarMembro } from '../../services/pessoa';
import { transferirOcupa } from '../../services/setores';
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
    const [desligando, setDesligando] = useState(false);
    const [transferindo, setTransferindo] = useState<Ocupa>();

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
    const atrasada = (prazo: string | null, status: string) => !!prazo && prazo < hoje() && status !== 'concluida';

    return (
        <>
            <Link to="/internos/setores" className="voltar"><ArrowLeft size={14} /> Setores</Link>
            <PageHeader
                titulo={<>{p.nome} <Badge valor={m.status} /></>}
                subtitulo={[m.curso_graduacao, m.nusp && `NUSP ${m.nusp}`].filter(Boolean).join(' · ') || undefined}
                acoes={m.status !== 'ex-membro' && (
                    <Button variant="outline" color="red" onClick={() => setDesligando(true)}>Desligar</Button>
                )}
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
                    <h2>Cargos</h2>
                    <Table
                        colunas={[
                            { titulo: 'Setor', render: (o) => <span className="setor-celula"><SetorLogo nome={nomeSetor(o.id_setor)} />{nomeSetor(o.id_setor)}</span> },
                            { titulo: 'Cargo', render: (o) => nomeCargo(o.id_cargo) },
                            { titulo: 'Início', render: (o) => data(o.data_inicio), numero: true },
                            { titulo: 'Fim', render: (o) => (o.data_fim ? data(o.data_fim) : <Badge valor="atual" />), numero: true },
                            {
                                titulo: '',
                                render: (o) => !o.data_fim && m.status !== 'ex-membro' && (
                                    <Button variant="ghost" size="sm" onClick={() => setTransferindo(o)}>Transferir</Button>
                                ),
                            },
                        ]}
                        linhas={cargosOcupados.data}
                        chave={(o) => `${o.id_setor}-${o.data_inicio}`}
                        loading={cargosOcupados.loading}
                        error={cargosOcupados.error}
                        vazio="Nunca ocupou cargo."
                    />

                    <h2 className="membro-subtitulo">Expertises</h2>
                    {expertisesPessoa.data?.length ? (
                        <div className="pilulas">
                            {expertisesPessoa.data.map((e) => (
                                <span key={e.id_expertise} className="pilula">
                                    {nomeExpertise(e.id_expertise)}{e.nivel != null && ` · nível ${e.nivel}`}
                                </span>
                            ))}
                        </div>
                    ) : (
                        <p className="muted">{expertisesPessoa.loading ? 'Carregando…' : 'Nenhuma expertise cadastrada.'}</p>
                    )}
                </section>
            </div>

            <section className="membro-secao">
                <h2>Tarefas</h2>
                <Table
                    colunas={[
                        { titulo: 'Tarefa', render: (t) => <span className="cel-principal">{t.titulo}</span> },
                        { titulo: 'Projeto', render: (t) => nomeAtividade(t.id_atividade) },
                        { titulo: 'Prazo', render: (t) => data(t.prazo), numero: true },
                        { titulo: 'Status', render: (t) => <Badge valor={atrasada(t.prazo, t.status) ? 'atrasada' : t.status} /> },
                        { titulo: 'Concluída em', render: (t) => data(t.data_conclusao), numero: true },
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

            <TransferirDialog
                atual={transferindo}
                nomeSetor={nomeSetor}
                nomeCargo={nomeCargo}
                setores={setores.data ?? []}
                cargos={cargos.data ?? []}
                onFechar={() => setTransferindo(undefined)}
                onTransferido={() => { setTransferindo(undefined); cargosOcupados.reload(); }}
            />

            <DesligarDialog
                aberto={desligando}
                idPessoa={id}
                onFechar={() => setDesligando(false)}
                onDesligado={() => { setDesligando(false); membro.reload(); cargosOcupados.reload(); }}
            />
        </>
    );
}

function TransferirDialog({ atual, nomeSetor, nomeCargo, setores, cargos, onFechar, onTransferido }: {
    atual: Ocupa | undefined;
    nomeSetor: (id: number) => string;
    nomeCargo: (id: number) => string;
    setores: { id_setor: number; nome: string }[];
    cargos: { id_cargo: number; nome: string }[];
    onFechar: () => void;
    onTransferido: () => void;
}) {
    return (
        <Dialog aberto={!!atual} onFechar={onFechar} titulo="Transferir de setor ou cargo">
            {atual && (
                <FormTransferencia
                    key={`${atual.id_setor}-${atual.data_inicio}`}
                    atual={atual}
                    nomeSetor={nomeSetor}
                    nomeCargo={nomeCargo}
                    setores={setores}
                    cargos={cargos}
                    onFechar={onFechar}
                    onTransferido={onTransferido}
                />
            )}
        </Dialog>
    );
}

function FormTransferencia({ atual, nomeSetor, nomeCargo, setores, cargos, onFechar, onTransferido }: {
    atual: Ocupa;
    nomeSetor: (id: number) => string;
    nomeCargo: (id: number) => string;
    setores: { id_setor: number; nome: string }[];
    cargos: { id_cargo: number; nome: string }[];
    onFechar: () => void;
    onTransferido: () => void;
}) {
    const [idSetor, setIdSetor] = useState(String(atual.id_setor));
    const [idCargo, setIdCargo] = useState(String(atual.id_cargo));
    const [dataTroca, setDataTroca] = useState(hoje());
    const [erro, setErro] = useState<string>();
    const [salvando, setSalvando] = useState(false);
    const igual = Number(idSetor) === atual.id_setor && Number(idCargo) === atual.id_cargo;

    const confirmar = async (e: React.FormEvent) => {
        e.preventDefault();
        setSalvando(true);
        setErro(undefined);
        try {
            await transferirOcupa(atual, { id_setor: Number(idSetor), id_cargo: Number(idCargo), data: dataTroca });
            onTransferido();
        } catch (err) {
            setErro((err as Error).message);
        } finally {
            setSalvando(false);
        }
    };

    return (
        <form className="form" onSubmit={confirmar}>
            <p className="inteiro muted">
                Atual: <strong>{nomeSetor(atual.id_setor)} · {nomeCargo(atual.id_cargo)}</strong> desde {data(atual.data_inicio)}.
                O cargo atual termina na véspera da data da transferência.
            </p>
            <label>
                Novo setor
                <select value={idSetor} onChange={(e) => setIdSetor(e.target.value)}>
                    {setores.map((s) => <option key={s.id_setor} value={s.id_setor}>{s.nome}</option>)}
                </select>
            </label>
            <label>
                Cargo
                <select value={idCargo} onChange={(e) => setIdCargo(e.target.value)}>
                    {cargos.map((c) => <option key={c.id_cargo} value={c.id_cargo}>{c.nome}</option>)}
                </select>
            </label>
            <label className="inteiro">
                A partir de
                <input type="date" required min={atual.data_inicio} value={dataTroca} onChange={(e) => setDataTroca(e.target.value)} />
            </label>
            {erro && <p className="erro-texto inteiro">{erro}</p>}
            <div className="inteiro form-acoes">
                <Button variant="secondary" onClick={onFechar}>Cancelar</Button>
                <Button type="submit" disabled={salvando || igual || !dataTroca}>Transferir</Button>
            </div>
        </form>
    );
}

function DesligarDialog({ aberto, idPessoa, onFechar, onDesligado }: {
    aberto: boolean; idPessoa: number; onFechar: () => void; onDesligado: () => void;
}) {
    const [dataSaida, setDataSaida] = useState(hoje());
    const [motivo, setMotivo] = useState('');
    const [erro, setErro] = useState<string>();
    const [salvando, setSalvando] = useState(false);

    const confirmar = async () => {
        setSalvando(true);
        setErro(undefined);
        try {
            await desligarMembro(idPessoa, dataSaida, motivo || undefined);
            onDesligado();
        } catch (e) {
            setErro((e as Error).message);
        } finally {
            setSalvando(false);
        }
    };

    return (
        <Dialog
            aberto={aberto}
            onFechar={onFechar}
            titulo="Desligar membro"
            acoes={<>
                <Button variant="secondary" onClick={onFechar}>Cancelar</Button>
                <Button color="red" disabled={salvando || !dataSaida} onClick={confirmar}>Desligar</Button>
            </>}
        >
            <div className="form">
                <p className="inteiro muted">O membro vira ex-membro e os cargos em aberto terminam na data de saída.</p>
                <label className="inteiro">
                    Data de saída
                    <input type="date" value={dataSaida} onChange={(e) => setDataSaida(e.target.value)} />
                </label>
                <label className="inteiro">
                    Motivo
                    <textarea rows={3} value={motivo} onChange={(e) => setMotivo(e.target.value)} />
                </label>
                {erro && <p className="erro-texto inteiro">{erro}</p>}
            </div>
        </Dialog>
    );
}

export default Membro;
