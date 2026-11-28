import { useState } from 'react';
import { useSearchParams } from 'react-router';
import AtividadeDetalhe from '../../components/AtividadeDetalhe/atividadeDetalhe';
import Badge from '../../components/Badge/badge';
import Button from '../../components/Button/button';
import Dialog from '../../components/Dialog/dialog';
import PageHeader from '../../components/PageHeader/pageHeader';
import Table from '../../components/Table/table';
import Tabs from '../../components/Tabs/tabs';
import { useAtividades, useAtividadesExtensao } from '../../hooks/atividades';
import type { Atividade, Evento, OferecimentoAex, StatusAtividade } from '../../interfaces/atividades';
import { data, numero, texto } from '../../utils/formato';

// Abertas = ainda vão acontecer ou estão acontecendo; só Evento e AEX aceitam quem não é membro (RN04)
const ABERTAS: StatusAtividade[] = ['planejada', 'em_andamento'];
const TABS = [
    { id: 'eventos', rotulo: 'Eventos' },
    { id: 'aex', rotulo: 'Oferecimentos AEX' },
];

function Atividades() {
    const [params, setParams] = useSearchParams();
    const tab = params.get('tab') === 'aex' ? 'aex' : 'eventos';
    const [aberta, setAberta] = useState<Atividade>();
    return (
        <>
            <PageHeader titulo="Atividades abertas" subtitulo="Eventos e AEX planejados ou em andamento, abertos ao público externo" />
            <Tabs tabs={TABS} valor={tab} onChange={(id) => setParams({ tab: id })} />
            {tab === 'eventos' ? <Eventos onVer={setAberta} /> : <OferecimentosAex onVer={setAberta} />}
            <Dialog aberto={!!aberta} onFechar={() => setAberta(undefined)} titulo={aberta?.nome} largo>
                {aberta && <AtividadeDetalhe id={aberta.id_atividade} />}
            </Dialog>
        </>
    );
}

function Eventos({ onVer }: { onVer: (a: Atividade) => void }) {
    const eventos = useAtividades({ subtipo: 'EVENTO', status: ABERTAS, limit: 500 });
    return (
        <Table
            colunas={[
                { titulo: 'Evento', render: (e) => <span className="cel-principal">{e.nome}</span> },
                { titulo: 'Tipo', render: (e) => texto(e.tipo_evento) },
                { titulo: 'Início', render: (e) => data(e.data_inicio), numero: true },
                { titulo: 'Fim', render: (e) => data(e.data_fim), numero: true },
                { titulo: 'Capacidade', render: (e) => numero(e.capacidade), numero: true },
                { titulo: 'Status', render: (e) => <Badge valor={e.status} /> },
                { titulo: '', render: (e) => <Button variant="ghost" size="sm" onClick={() => onVer(e)}>Detalhes</Button> },
            ]}
            linhas={eventos.data as Evento[] | undefined}
            chave={(e) => e.id_atividade}
            loading={eventos.loading}
            error={eventos.error}
            vazio="Nenhum evento aberto."
        />
    );
}

function OferecimentosAex({ onVer }: { onVer: (a: Atividade) => void }) {
    const oferecimentos = useAtividades({ subtipo: 'OFERECIMENTO_AEX', status: ABERTAS, limit: 500 });
    const aexs = useAtividadesExtensao();
    const sigla = (id: number) => aexs.data?.find((a) => a.id_ae === id)?.sigla ?? `#${id}`;
    return (
        <Table
            colunas={[
                { titulo: 'Oferecimento', render: (o) => <><span className="cel-principal">{o.nome}</span><span className="cel-secundaria">{sigla(o.id_ae)}</span></> },
                { titulo: 'Período', render: (o) => texto(o.periodo) },
                { titulo: 'Início', render: (o) => data(o.data_inicio), numero: true },
                { titulo: 'Fim', render: (o) => data(o.data_fim), numero: true },
                { titulo: 'Vagas', render: (o) => numero(o.vagas), numero: true },
                { titulo: 'Carga (h)', render: (o) => numero(o.carga_horaria), numero: true },
                { titulo: 'Status', render: (o) => <Badge valor={o.status} /> },
                { titulo: '', render: (o) => <Button variant="ghost" size="sm" onClick={() => onVer(o)}>Detalhes</Button> },
            ]}
            linhas={oferecimentos.data as OferecimentoAex[] | undefined}
            chave={(o) => o.id_atividade}
            loading={oferecimentos.loading}
            error={oferecimentos.error}
            vazio="Nenhum oferecimento aberto."
        />
    );
}

export default Atividades;
