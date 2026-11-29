import { X } from 'lucide-react';
import { useState } from 'react';
import Button from '../../../components/Button/button';
import CamposPeriodo, { usePeriodo } from '../../../components/Periodo/periodo';
import Dialog from '../../../components/Dialog/dialog';
import FormDialog, { useCampos } from '../../../components/FormDialog/formDialog';
import Table from '../../../components/Table/table';
import { useAtividades } from '../../../hooks/atividades';
import { useAtividadesParceiro, useLancamentos, useParceiros } from '../../../hooks/parceiros';
import type { Lancamento, LancamentoIn, Parceiro, ParceiroIn, TipoLancamento } from '../../../interfaces/parceiros';
import {
    atualizarLancamento, atualizarParceiro, criarLancamento, criarParceiro, desvincularAtividadeParceiro, removerLancamento,
    removerParceiro, vincularAtividadeParceiro,
} from '../../../services/parceiros';
import { data, hoje, texto } from '../../../utils/formato';
import { AcoesLinha, apagar, Cabecalho } from './comum';

const real = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });

export function Parceiros() {
    const parceiros = useParceiros();
    const [aberto, setAberto] = useState<Parceiro | 'novo'>();
    const [vinculos, setVinculos] = useState<Parceiro>();
    return (
        <section>
            <Cabecalho titulo="Parceiros" rotulo="Novo parceiro" onNovo={() => setAberto('novo')} />
            <Table
                colunas={[
                    { titulo: 'Nome', render: (p) => <span className="cel-principal">{p.nome}</span> },
                    { titulo: 'Tipo', render: (p) => texto(p.tipo) },
                    { titulo: 'Contato', render: (p) => texto(p.contato) },
                    {
                        titulo: '',
                        render: (p) => (
                            <AcoesLinha
                                onEditar={() => setAberto(p)}
                                onApagar={() => apagar(`Apagar o parceiro ${p.nome}?`, () => removerParceiro(p.id_parceiro), parceiros.reload)}
                            >
                                <Button variant="ghost" size="sm" onClick={() => setVinculos(p)}>Atividades</Button>
                            </AcoesLinha>
                        ),
                    },
                ]}
                linhas={parceiros.data}
                chave={(p) => p.id_parceiro}
                loading={parceiros.loading}
                error={parceiros.error}
            />
            {aberto && (
                <ParceiroDialog
                    parceiro={aberto === 'novo' ? undefined : aberto}
                    onFechar={() => setAberto(undefined)}
                    onSalvo={() => { setAberto(undefined); parceiros.reload(); }}
                />
            )}
            <Dialog aberto={!!vinculos} onFechar={() => setVinculos(undefined)} titulo={`Atividades apoiadas por ${vinculos?.nome}`} largo>
                {vinculos && <AtividadesDoParceiro idParceiro={vinculos.id_parceiro} />}
            </Dialog>
        </section>
    );
}

function ParceiroDialog({ parceiro, onFechar, onSalvo }: { parceiro?: Parceiro; onFechar: () => void; onSalvo: () => void }) {
    const c = useCampos<ParceiroIn>(parceiro ?? { nome: '' });
    return (
        <FormDialog
            titulo={parceiro ? `Editar ${parceiro.nome}` : 'Novo parceiro'}
            onFechar={onFechar}
            onSalvar={async () => {
                if (parceiro) await atualizarParceiro(parceiro.id_parceiro, c.valores);
                else await criarParceiro(c.valores);
                onSalvo();
            }}
        >
            <label className="inteiro">Nome<input required {...c.texto('nome')} /></label>
            <label>Tipo<input {...c.texto('tipo')} placeholder="empresa, instituição…" /></label>
            <label>Contato<input {...c.texto('contato')} /></label>
        </FormDialog>
    );
}

function AtividadesDoParceiro({ idParceiro }: { idParceiro: number }) {
    const vinculos = useAtividadesParceiro(idParceiro);
    const atividades = useAtividades({ limit: 1000 });
    const [escolhida, setEscolhida] = useState('');
    const ids = new Set(vinculos.data?.map((v) => v.id_atividade));
    const nome = (id: number) => atividades.data?.find((a) => a.id_atividade === id)?.nome ?? `#${id}`;
    const vincular = async () => {
        try {
            await vincularAtividadeParceiro(idParceiro, Number(escolhida));
            setEscolhida('');
            vinculos.reload();
        } catch (e) {
            alert((e as Error).message);
        }
    };
    return (
        <>
            {vinculos.data?.length ? (
                <div className="pilulas">
                    {vinculos.data.map((v) => (
                        <span key={v.id_atividade} className="pilula">
                            {nome(v.id_atividade)}
                            <button
                                type="button"
                                className="pilula-remover"
                                aria-label={`Desvincular ${nome(v.id_atividade)}`}
                                onClick={() => apagar(`Desvincular ${nome(v.id_atividade)}?`, () => desvincularAtividadeParceiro(idParceiro, v.id_atividade), vinculos.reload)}
                            >
                                <X size={12} />
                            </button>
                        </span>
                    ))}
                </div>
            ) : <p className="muted">{vinculos.loading ? 'Carregando…' : 'Nenhuma atividade vinculada.'}</p>}
            <div className="filtros vinculos-add">
                <label>
                    Vincular atividade
                    <select value={escolhida} onChange={(e) => setEscolhida(e.target.value)}>
                        <option value="">Escolha…</option>
                        {atividades.data?.filter((a) => !ids.has(a.id_atividade)).map((a) => (
                            <option key={a.id_atividade} value={a.id_atividade}>{a.nome} · {data(a.data_inicio)}</option>
                        ))}
                    </select>
                </label>
                <Button disabled={!escolhida} onClick={vincular}>Vincular</Button>
            </div>
        </>
    );
}

export function Lancamentos() {
    const [periodo, setPeriodo] = usePeriodo();
    const [tipo, setTipo] = useState<TipoLancamento | ''>('');
    const lancamentos = useLancamentos({ ...periodo, tipo: tipo || undefined, limit: 1000 });
    const parceiros = useParceiros();
    const [aberto, setAberto] = useState<Lancamento | 'novo'>();
    const parceiro = (id: number | null) => (id == null ? '—' : parceiros.data?.find((p) => p.id_parceiro === id)?.nome ?? `#${id}`);
    return (
        <section>
            <Cabecalho titulo="Lançamentos" rotulo="Novo lançamento" onNovo={() => setAberto('novo')} />
            <div className="filtros">
                <CamposPeriodo valor={periodo} onChange={setPeriodo} />
                <label>
                    Tipo
                    <select value={tipo} onChange={(e) => setTipo(e.target.value as TipoLancamento | '')}>
                        <option value="">Todos</option>
                        <option value="receita">Receitas</option>
                        <option value="despesa">Despesas</option>
                    </select>
                </label>
            </div>
            <Table
                colunas={[
                    { titulo: 'Data', render: (l) => data(l.data), numero: true },
                    { titulo: 'Tipo', render: (l) => l.tipo },
                    { titulo: 'Categoria', render: (l) => texto(l.categoria) },
                    { titulo: 'Descrição', render: (l) => texto(l.descricao) },
                    { titulo: 'Parceiro', render: (l) => parceiro(l.id_parceiro) },
                    {
                        titulo: 'Valor',
                        render: (l) => <span className={l.tipo === 'despesa' ? 'valor-despesa' : undefined}>{real.format(Number(l.valor) * (l.tipo === 'despesa' ? -1 : 1))}</span>,
                        numero: true,
                    },
                    {
                        titulo: '',
                        render: (l) => (
                            <AcoesLinha
                                onEditar={() => setAberto(l)}
                                onApagar={() => apagar('Apagar este lançamento?', () => removerLancamento(l.id_lancamento), lancamentos.reload)}
                            />
                        ),
                    },
                ]}
                linhas={lancamentos.data}
                chave={(l) => l.id_lancamento}
                loading={lancamentos.loading}
                error={lancamentos.error}
                vazio="Nenhum lançamento no período."
            />
            {aberto && (
                <LancamentoDialog
                    lancamento={aberto === 'novo' ? undefined : aberto}
                    parceiros={parceiros.data ?? []}
                    onFechar={() => setAberto(undefined)}
                    onSalvo={() => { setAberto(undefined); lancamentos.reload(); }}
                />
            )}
        </section>
    );
}

function LancamentoDialog({ lancamento, parceiros, onFechar, onSalvo }: {
    lancamento?: Lancamento; parceiros: Parceiro[]; onFechar: () => void; onSalvo: () => void;
}) {
    const c = useCampos<LancamentoIn>(lancamento ?? { tipo: 'despesa', valor: 0, data: hoje() });
    return (
        <FormDialog
            titulo={lancamento ? 'Editar lançamento' : 'Novo lançamento'}
            onFechar={onFechar}
            onSalvar={async () => {
                if (lancamento) await atualizarLancamento(lancamento.id_lancamento, c.valores);
                else await criarLancamento(c.valores);
                onSalvo();
            }}
        >
            <label>
                Tipo
                <select {...c.texto('tipo')}>
                    <option value="despesa">despesa</option>
                    <option value="receita">receita</option>
                </select>
            </label>
            <label>Valor (R$)<input type="number" required min={0.01} step="0.01" {...c.numero('valor')} /></label>
            <label>Data<input type="date" required {...c.texto('data')} /></label>
            <label>Categoria<input {...c.texto('categoria')} placeholder="evento, infraestrutura…" /></label>
            <label className="inteiro">
                Parceiro
                <select {...c.numero('id_parceiro')}>
                    <option value="">Nenhum</option>
                    {parceiros.map((p) => <option key={p.id_parceiro} value={p.id_parceiro}>{p.nome}</option>)}
                </select>
            </label>
            <label className="inteiro">Descrição<textarea rows={2} {...c.texto('descricao')} /></label>
        </FormDialog>
    );
}
