import { useState } from 'react';
import { useSearchParams } from 'react-router';
import AtividadeDetalhe, { nomeSubtipo } from '../../components/AtividadeDetalhe/atividadeDetalhe';
import Badge from '../../components/Badge/badge';
import Button from '../../components/Button/button';
import Dialog from '../../components/Dialog/dialog';
import PageHeader from '../../components/PageHeader/pageHeader';
import Table from '../../components/Table/table';
import Tabs from '../../components/Tabs/tabs';
import { useAtividades } from '../../hooks/atividades';
import { useSetores } from '../../hooks/setores';
import type { Atividade, StatusAtividade, SubtipoAtividade } from '../../interfaces/atividades';
import { data } from '../../utils/formato';
import { AtividadeDialog } from '../dialogs/atividade';

const TABS: { id: SubtipoAtividade | 'todas'; rotulo: string }[] = [
    { id: 'todas', rotulo: 'Todas' },
    { id: 'PROJETO', rotulo: 'Projetos' },
    { id: 'REUNIAO', rotulo: 'Reuniões' },
    { id: 'ATIVIDADE_SETOR', rotulo: 'Atividades de setor' },
    { id: 'EVENTO', rotulo: 'Eventos' },
    { id: 'OFERECIMENTO_AEX', rotulo: 'AEX' },
];

function Atividades() {
    const [params, setParams] = useSearchParams();
    const tab = TABS.find((t) => t.id === params.get('tab'))?.id ?? 'todas';
    const [busca, setBusca] = useState('');
    const [status, setStatus] = useState<StatusAtividade | ''>('');
    const [idSetor, setIdSetor] = useState('');
    const [aberta, setAberta] = useState<Atividade>();
    const [nova, setNova] = useState(false);
    const setores = useSetores();

    const atividades = useAtividades({
        subtipo: tab === 'todas' ? undefined : tab,
        status: status || undefined,
        id_setor: idSetor ? Number(idSetor) : undefined,
        q: busca.trim() || undefined,
        limit: 1000,
    });

    return (
        <>
            <PageHeader
                titulo="Atividades"
                subtitulo="Projetos, reuniões, atividades de setor, eventos e AEX do Hype"
                acoes={<Button onClick={() => setNova(true)}>Nova atividade</Button>}
            />
            <Tabs tabs={TABS} valor={tab} onChange={(id) => setParams({ tab: id })} />
            <div className="filtros">
                <label>
                    Buscar
                    <input type="search" placeholder="Nome ou descrição" value={busca} onChange={(e) => setBusca(e.target.value)} />
                </label>
                <label>
                    Status
                    <select value={status} onChange={(e) => setStatus(e.target.value as StatusAtividade | '')}>
                        <option value="">Todos</option>
                        <option value="planejada">Planejada</option>
                        <option value="em_andamento">Em andamento</option>
                        <option value="concluida">Concluída</option>
                        <option value="cancelada">Cancelada</option>
                    </select>
                </label>
                <label>
                    Setor
                    <select value={idSetor} onChange={(e) => setIdSetor(e.target.value)}>
                        <option value="">Todos</option>
                        {setores.data?.map((s) => <option key={s.id_setor} value={s.id_setor}>{s.nome}</option>)}
                    </select>
                </label>
                <span className="pequeno">
                    {atividades.data ? `${atividades.data.length} atividades` : ''}
                    {idSetor && ' · setor vale para reuniões e atividades de setor'}
                </span>
            </div>
            <Table
                colunas={[
                    { titulo: 'Atividade', render: (a) => <span className="cel-principal">{a.nome}</span> },
                    { titulo: 'Tipo', render: (a) => nomeSubtipo(a.subtipo) },
                    { titulo: 'Início', render: (a) => data(a.data_inicio), numero: true },
                    { titulo: 'Fim', render: (a) => data(a.data_fim), numero: true },
                    { titulo: 'Status', render: (a) => <Badge valor={a.status} /> },
                    { titulo: '', render: (a) => <Button variant="ghost" size="sm" onClick={() => setAberta(a)}>Detalhes</Button> },
                ]}
                linhas={atividades.data}
                chave={(a) => a.id_atividade}
                loading={atividades.loading}
                error={atividades.error}
                vazio="Nenhuma atividade no recorte."
            />
            <Dialog aberto={!!aberta} onFechar={() => setAberta(undefined)} titulo={aberta?.nome} largo>
                {aberta && (
                    <AtividadeDetalhe
                        id={aberta.id_atividade}
                        editavel
                        onAlterada={(apagada) => { if (apagada) setAberta(undefined); atividades.reload(); }}
                    />
                )}
            </Dialog>
            {nova && (
                <AtividadeDialog
                    subtipoInicial={tab === 'todas' ? undefined : tab}
                    onFechar={() => setNova(false)}
                    onSalvo={() => { setNova(false); atividades.reload(); }}
                />
            )}
        </>
    );
}

export default Atividades;
