import { useState } from 'react';
import { Link, useSearchParams } from 'react-router';
import Badge from '../../components/Badge/badge';
import Button from '../../components/Button/button';
import PageHeader from '../../components/PageHeader/pageHeader';
import SetorLogo from '../../components/SetorLogo/setorLogo';
import Table, { type Coluna } from '../../components/Table/table';
import Tabs from '../../components/Tabs/tabs';
import { useQuadroMembros } from '../../hooks/pessoa';
import { useCargos, useSetores } from '../../hooks/setores';
import type { MembroQuadro, StatusMembro } from '../../interfaces/pessoa';
import { data, texto } from '../../utils/formato';
import { NovoMembroDialog } from '../dialogs/pessoa';

const FORA_DAS_TABS = ['Diretoria', 'AEX'];

function Setores() {
    const [params, setParams] = useSearchParams();
    const tab = params.get('tab') ?? 'geral';
    const setores = useSetores();
    const cargos = useCargos();
    const [novo, setNovo] = useState(false);
    const [versao, setVersao] = useState(0);
    const idDiretor = cargos.data?.find((c) => c.nome === 'Diretor')?.id_cargo;

    const tabs = [
        { id: 'geral', rotulo: 'Geral', icone: <SetorLogo nome="Geral" /> },
        ...(setores.data ?? [])
            .filter((s) => !FORA_DAS_TABS.includes(s.nome))
            .map((s) => ({ id: String(s.id_setor), rotulo: s.nome, icone: <SetorLogo nome={s.nome} /> })),
        { id: 'diretoria', rotulo: 'Diretoria', icone: <SetorLogo nome="Diretoria" /> },
    ];
    const filtro = tab === 'geral' ? {} : tab === 'diretoria' ? { id_cargo: idDiretor } : { id_setor: Number(tab) };

    return (
        <>
            <PageHeader
                titulo="Setores"
                subtitulo="Membros por setor e cargo atual"
                acoes={<Button onClick={() => setNovo(true)}>Novo membro</Button>}
            />
            <Tabs tabs={tabs} valor={tab} onChange={(id) => setParams({ tab: id })} />
            {(tab !== 'diretoria' || idDiretor) && <TabelaMembros key={`${tab}-${versao}`} filtro={filtro} />}
            {novo && (
                <NovoMembroDialog
                    idSetor={filtro.id_setor}
                    onFechar={() => setNovo(false)}
                    onSalvo={() => { setNovo(false); setVersao((v) => v + 1); }}
                />
            )}
        </>
    );
}

const dirigeDiretoria = (m: MembroQuadro) => m.setores.some((s) => s.setor === 'Diretoria');

function TabelaMembros({ filtro }: { filtro: { id_setor?: number; id_cargo?: number } }) {
    const [busca, setBusca] = useState('');
    const [status, setStatus] = useState<StatusMembro | ''>('ativo');
    const membros = useQuadroMembros({ ...filtro, status: status || undefined });

    const termo = busca.trim().toLowerCase();
    const linhas = membros.data
        ?.filter((m) => [m.nome, m.email, m.nusp].some((v) => v?.toLowerCase().includes(termo)))
        // Na Diretoria, o diretor geral (setor Diretoria) vem primeiro
        .sort((a, b) => Number(dirigeDiretoria(b)) - Number(dirigeDiretoria(a)));

    const colunas: Coluna<MembroQuadro>[] = [
        {
            titulo: 'Nome',
            render: (m) => (
                <>
                    <span className="cel-principal">{m.nome}</span>
                    <span className="cel-secundaria">{texto(m.email)}</span>
                </>
            ),
        },
        { titulo: 'NUSP', render: (m) => texto(m.nusp) },
        { titulo: 'Curso', render: (m) => texto(m.curso_graduacao) },
        {
            titulo: 'Setor · cargo',
            render: (m) =>
                m.setores.length ? (
                    <span className="pilulas">
                        {m.setores.map((s) => (
                            <span key={s.id_setor} className="pilula">
                                <SetorLogo nome={s.setor} tamanho={14} />
                                {s.setor === 'Diretoria' ? 'Diretor geral' : `${s.setor} · ${s.cargo}`}
                            </span>
                        ))}
                    </span>
                ) : (
                    <span className="muted">sem setor atual</span>
                ),
        },
        { titulo: 'Status', render: (m) => <Badge valor={m.status} /> },
        { titulo: 'Entrada', render: (m) => data(m.data_entrada), numero: true },
        { titulo: '', render: (m) => <Link className="button button-ghost button-orange button-sm" to={`/internos/membros/${m.id_pessoa}`}>Ver</Link> },
    ];

    return (
        <>
            <div className="filtros">
                <label>
                    Buscar
                    <input type="search" placeholder="Nome, email ou NUSP" value={busca} onChange={(e) => setBusca(e.target.value)} />
                </label>
                <label>
                    Status
                    <select value={status} onChange={(e) => setStatus(e.target.value as StatusMembro | '')}>
                        <option value="ativo">Ativos</option>
                        <option value="inativo">Inativos</option>
                        <option value="ex-membro">Ex-membros</option>
                        <option value="">Todos</option>
                    </select>
                </label>
                <span className="pequeno">{linhas ? `${linhas.length} membros` : ''}</span>
            </div>
            <Table
                colunas={colunas}
                linhas={linhas}
                chave={(m) => m.id_pessoa}
                loading={membros.loading}
                error={membros.error}
                vazio="Nenhum membro neste recorte."
            />
        </>
    );
}

export default Setores;
