import { useState } from 'react';
import Badge from '../../../components/Badge/badge';
import Button from '../../../components/Button/button';
import Dialog from '../../../components/Dialog/dialog';
import FormDialog, { useCampos } from '../../../components/FormDialog/formDialog';
import Table from '../../../components/Table/table';
import { usePessoas } from '../../../hooks/pessoa';
import { useCandidaturas, useProcessos } from '../../../hooks/processo_seletivo';
import type { CandidataSe, CandidataSeIn, ProcessoSeletivo, ProcessoSeletivoIn } from '../../../interfaces/processo_seletivo';
import {
    atualizarCandidatura, atualizarProcesso, criarCandidatura, criarProcesso, removerCandidatura, removerProcesso,
} from '../../../services/processo_seletivo';
import { data, hoje, numero } from '../../../utils/formato';
import { EscolherPessoa } from '../../dialogs/atividade';
import { AcoesLinha, apagar, Cabecalho } from './comum';

const ETAPA = { case_iniciante: 'case iniciante', case_avancado: 'case avançado' };

export function Selecao() {
    const processos = useProcessos();
    const [aberto, setAberto] = useState<ProcessoSeletivo | 'novo'>();
    const [candidaturas, setCandidaturas] = useState<ProcessoSeletivo>();
    return (
        <section>
            <Cabecalho titulo="Processos seletivos" rotulo="Novo processo" onNovo={() => setAberto('novo')} />
            <Table
                colunas={[
                    { titulo: 'Edição', render: (p) => <span className="cel-principal">{p.edicao}</span> },
                    { titulo: 'Início', render: (p) => data(p.data_inicio), numero: true },
                    { titulo: 'Fim', render: (p) => data(p.data_fim), numero: true },
                    { titulo: 'Vagas', render: (p) => numero(p.vagas), numero: true },
                    {
                        titulo: '',
                        render: (p) => (
                            <AcoesLinha
                                onEditar={() => setAberto(p)}
                                onApagar={() => apagar(`Apagar o processo ${p.edicao}?`, () => removerProcesso(p.id_processo), processos.reload)}
                            >
                                <Button variant="ghost" size="sm" onClick={() => setCandidaturas(p)}>Candidaturas</Button>
                            </AcoesLinha>
                        ),
                    },
                ]}
                linhas={processos.data}
                chave={(p) => p.id_processo}
                loading={processos.loading}
                error={processos.error}
            />
            {aberto && (
                <ProcessoDialog
                    processo={aberto === 'novo' ? undefined : aberto}
                    onFechar={() => setAberto(undefined)}
                    onSalvo={() => { setAberto(undefined); processos.reload(); }}
                />
            )}
            <Dialog aberto={!!candidaturas} onFechar={() => setCandidaturas(undefined)} titulo={`Candidaturas · ${candidaturas?.edicao}`} largo>
                {candidaturas && <Candidaturas idProcesso={candidaturas.id_processo} />}
            </Dialog>
        </section>
    );
}

function ProcessoDialog({ processo, onFechar, onSalvo }: { processo?: ProcessoSeletivo; onFechar: () => void; onSalvo: () => void }) {
    const c = useCampos<ProcessoSeletivoIn>(processo ?? { edicao: '' });
    return (
        <FormDialog
            titulo={processo ? `Editar ${processo.edicao}` : 'Novo processo seletivo'}
            onFechar={onFechar}
            onSalvar={async () => {
                if (processo) await atualizarProcesso(processo.id_processo, c.valores);
                else await criarProcesso(c.valores);
                onSalvo();
            }}
        >
            <label>Edição<input required placeholder="2027.1" {...c.texto('edicao')} /></label>
            <label>Vagas<input type="number" min={1} {...c.numero('vagas')} /></label>
            <label>Início<input type="date" {...c.texto('data_inicio')} /></label>
            <label>Fim<input type="date" {...c.texto('data_fim')} /></label>
        </FormDialog>
    );
}

function Candidaturas({ idProcesso }: { idProcesso: number }) {
    const candidaturas = useCandidaturas(idProcesso, { limit: 1000 });
    const pessoas = usePessoas({ limit: 5000 });
    const [aberta, setAberta] = useState<CandidataSe | 'nova'>();
    const nome = (id: number) => pessoas.data?.find((p) => p.id_pessoa === id)?.nome ?? `#${id}`;
    return (
        <>
            <div className="titulo-com-acao">
                <span className="pequeno">{candidaturas.data ? `${candidaturas.data.length} candidaturas` : ''}</span>
                <Button size="sm" onClick={() => setAberta('nova')}>Nova candidatura</Button>
            </div>
            <Table
                colunas={[
                    { titulo: 'Candidato', render: (c) => <span className="cel-principal">{nome(c.id_pessoa)}</span> },
                    { titulo: 'Etapa', render: (c) => ETAPA[c.etapa] },
                    { titulo: 'Data', render: (c) => data(c.data), numero: true },
                    { titulo: 'Status', render: (c) => <Badge valor={c.status} /> },
                    {
                        titulo: '',
                        render: (c) => (
                            <AcoesLinha
                                onEditar={() => setAberta(c)}
                                onApagar={() => apagar(`Apagar a candidatura de ${nome(c.id_pessoa)}?`, () => removerCandidatura(idProcesso, c.id_pessoa, c.etapa), candidaturas.reload)}
                            />
                        ),
                    },
                ]}
                linhas={candidaturas.data}
                chave={(c) => `${c.id_pessoa}-${c.etapa}`}
                loading={candidaturas.loading}
                error={candidaturas.error}
                vazio="Nenhuma candidatura."
            />
            {aberta && (
                <CandidaturaDialog
                    idProcesso={idProcesso}
                    candidatura={aberta === 'nova' ? undefined : aberta}
                    nome={aberta === 'nova' ? undefined : nome(aberta.id_pessoa)}
                    onFechar={() => setAberta(undefined)}
                    onSalvo={() => { setAberta(undefined); candidaturas.reload(); }}
                />
            )}
        </>
    );
}

function CandidaturaDialog({ idProcesso, candidatura, nome, onFechar, onSalvo }: {
    idProcesso: number; candidatura?: CandidataSe; nome?: string; onFechar: () => void; onSalvo: () => void;
}) {
    const c = useCampos<Omit<CandidataSeIn, 'id_pessoa'> & { id_pessoa: number | null }>(
        candidatura ?? { id_pessoa: null, etapa: 'case_iniciante', status: 'inscrito', data: hoje() },
    );
    return (
        <FormDialog
            titulo={candidatura ? `Candidatura de ${nome}` : 'Nova candidatura'}
            onFechar={onFechar}
            onSalvar={async () => {
                const body = { ...c.valores, id_pessoa: c.valores.id_pessoa! };
                if (candidatura) await atualizarCandidatura(idProcesso, candidatura.id_pessoa, candidatura.etapa, body);
                else await criarCandidatura(idProcesso, body);
                onSalvo();
            }}
        >
            {!candidatura && <EscolherPessoa valor={c.valores.id_pessoa} onChange={(id) => c.set('id_pessoa', id)} />}
            <label>
                Etapa
                <select {...c.texto('etapa')}>
                    <option value="case_iniciante">case iniciante</option>
                    <option value="case_avancado">case avançado</option>
                </select>
            </label>
            <label>
                Status
                <select {...c.texto('status')}>
                    <option value="inscrito">inscrito</option>
                    <option value="aprovado">aprovado</option>
                    <option value="reprovado">reprovado</option>
                    <option value="desistente">desistente</option>
                </select>
            </label>
            <label>Data<input type="date" required {...c.texto('data')} /></label>
        </FormDialog>
    );
}
