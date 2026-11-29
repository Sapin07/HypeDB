import { useSearchParams } from 'react-router';
import PageHeader from '../../../components/PageHeader/pageHeader';
import Tabs from '../../../components/Tabs/tabs';
import { Aex } from './aex';
import './cadastros.css';
import { Conhecimento, Estrutura } from './estrutura';
import { Lancamentos, Parceiros } from './parceiros';
import { Selecao } from './selecao';

const TABS = [
    { id: 'estrutura', rotulo: 'Setores, cargos e papéis' },
    { id: 'conhecimento', rotulo: 'Expertises e requisitos' },
    { id: 'aex', rotulo: 'AEX e chamadas' },
    { id: 'parceiros', rotulo: 'Parceiros' },
    { id: 'lancamentos', rotulo: 'Lançamentos' },
    { id: 'selecao', rotulo: 'Processo seletivo' },
];

function Cadastros() {
    const [params, setParams] = useSearchParams();
    const tab = TABS.find((t) => t.id === params.get('tab'))?.id ?? 'estrutura';
    return (
        <>
            <PageHeader titulo="Cadastros" subtitulo="Tabelas de apoio do painel" />
            <Tabs tabs={TABS} valor={tab} onChange={(id) => setParams({ tab: id })} />
            {tab === 'estrutura' && <Estrutura />}
            {tab === 'conhecimento' && <Conhecimento />}
            {tab === 'aex' && <Aex />}
            {tab === 'parceiros' && <Parceiros />}
            {tab === 'lancamentos' && <Lancamentos />}
            {tab === 'selecao' && <Selecao />}
        </>
    );
}

export default Cadastros;
