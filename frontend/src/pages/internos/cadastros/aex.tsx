import { useState } from 'react';
import FormDialog, { useCampos } from '../../../components/FormDialog/formDialog';
import Table from '../../../components/Table/table';
import { useAtividadesExtensao, useChamadasAe } from '../../../hooks/atividades';
import type { AtividadeExtensao, AtividadeExtensaoIn, ChamadaAe, ChamadaAeIn } from '../../../interfaces/atividades';
import {
    atualizarAtividadeExtensao, atualizarChamadaAe, criarAtividadeExtensao, criarChamadaAe, removerAtividadeExtensao, removerChamadaAe,
} from '../../../services/atividades';
import { data } from '../../../utils/formato';
import { AcoesLinha, apagar, Cabecalho } from './comum';

export function Aex() {
    const aexs = useAtividadesExtensao();
    const chamadas = useChamadasAe();
    const [ae, setAe] = useState<AtividadeExtensao | 'nova'>();
    const [chamada, setChamada] = useState<ChamadaAe | 'nova'>();
    return (
        <div className="cadastros-grid">
            <section>
                <Cabecalho titulo="Atividades de extensão" rotulo="Nova AEX" onNovo={() => setAe('nova')} />
                <Table
                    colunas={[
                        { titulo: 'Sigla', render: (a) => <strong>{a.sigla}</strong> },
                        { titulo: 'Nome', render: (a) => a.nome },
                        {
                            titulo: '',
                            render: (a) => (
                                <AcoesLinha
                                    onEditar={() => setAe(a)}
                                    onApagar={() => apagar(`Apagar a AEX ${a.sigla}?`, () => removerAtividadeExtensao(a.id_ae), aexs.reload)}
                                />
                            ),
                        },
                    ]}
                    linhas={aexs.data}
                    chave={(a) => a.id_ae}
                    loading={aexs.loading}
                    error={aexs.error}
                />
                <p className="pequeno">Cada oferecimento (turma) é criado em Atividades → Nova atividade → Oferecimento de AEX.</p>
            </section>
            <section>
                <Cabecalho titulo="Chamadas" rotulo="Nova chamada" onNovo={() => setChamada('nova')} />
                <Table
                    colunas={[
                        { titulo: 'Período', render: (c) => <strong>{c.periodo}</strong> },
                        { titulo: 'Início', render: (c) => data(c.data_inicio), numero: true },
                        { titulo: 'Fim', render: (c) => data(c.data_fim), numero: true },
                        {
                            titulo: '',
                            render: (c) => (
                                <AcoesLinha
                                    onEditar={() => setChamada(c)}
                                    onApagar={() => apagar(`Apagar a chamada ${c.periodo}?`, () => removerChamadaAe(c.id_chamada), chamadas.reload)}
                                />
                            ),
                        },
                    ]}
                    linhas={chamadas.data}
                    chave={(c) => c.id_chamada}
                    loading={chamadas.loading}
                    error={chamadas.error}
                />
            </section>
            {ae && <AeDialog ae={ae === 'nova' ? undefined : ae} onFechar={() => setAe(undefined)} onSalvo={() => { setAe(undefined); aexs.reload(); }} />}
            {chamada && (
                <ChamadaDialog
                    chamada={chamada === 'nova' ? undefined : chamada}
                    onFechar={() => setChamada(undefined)}
                    onSalvo={() => { setChamada(undefined); chamadas.reload(); }}
                />
            )}
        </div>
    );
}

function AeDialog({ ae, onFechar, onSalvo }: { ae?: AtividadeExtensao; onFechar: () => void; onSalvo: () => void }) {
    const c = useCampos<AtividadeExtensaoIn>(ae ?? { nome: '', sigla: '' });
    return (
        <FormDialog
            titulo={ae ? `Editar ${ae.sigla}` : 'Nova atividade de extensão'}
            onFechar={onFechar}
            onSalvar={async () => {
                if (ae) await atualizarAtividadeExtensao(ae.id_ae, c.valores);
                else await criarAtividadeExtensao(c.valores);
                onSalvo();
            }}
        >
            <label>Sigla<input required maxLength={10} {...c.texto('sigla')} /></label>
            <label className="inteiro">Nome<input required {...c.texto('nome')} /></label>
        </FormDialog>
    );
}

function ChamadaDialog({ chamada, onFechar, onSalvo }: { chamada?: ChamadaAe; onFechar: () => void; onSalvo: () => void }) {
    const c = useCampos<ChamadaAeIn>(chamada ?? { periodo: '' });
    return (
        <FormDialog
            titulo={chamada ? `Editar chamada ${chamada.periodo}` : 'Nova chamada'}
            onFechar={onFechar}
            onSalvar={async () => {
                if (chamada) await atualizarChamadaAe(chamada.id_chamada, c.valores);
                else await criarChamadaAe(c.valores);
                onSalvo();
            }}
        >
            <label className="inteiro">Período<input required placeholder="2027.1" pattern="\d{4}\.[12]" {...c.texto('periodo')} /></label>
            <label>Início<input type="date" {...c.texto('data_inicio')} /></label>
            <label>Fim<input type="date" {...c.texto('data_fim')} /></label>
        </FormDialog>
    );
}
