import { useState } from 'react';
import { useSearchParams } from 'react-router';
import Badge from '../../components/Badge/badge';
import Button from '../../components/Button/button';
import Dialog from '../../components/Dialog/dialog';
import PageHeader from '../../components/PageHeader/pageHeader';
import Table, { type Coluna } from '../../components/Table/table';
import Tabs from '../../components/Tabs/tabs';
import { useHistoricoPessoa } from '../../hooks/metricas';
import { useColaboradores, usePessoas } from '../../hooks/pessoa';
import type { Colaborador, Pessoa } from '../../interfaces/pessoa';
import { removerPessoa } from '../../services/pessoa';
import { data, numero, texto } from '../../utils/formato';
import { PessoaDialog, TornarColaboradorDialog } from '../dialogs/pessoa';

const TABS = [
    { id: 'colaborador', rotulo: 'Colaboradores' },
    { id: 'externo', rotulo: 'Externos' },
] as const;

type Tipo = (typeof TABS)[number]['id'];

function Pessoas() {
    const [params, setParams] = useSearchParams();
    const tipo: Tipo = params.get('tab') === 'externo' ? 'externo' : 'colaborador';
    const [busca, setBusca] = useState('');
    const [aberta, setAberta] = useState<Pessoa>();
    const [dialog, setDialog] = useState<
        { tipo: 'nova' | 'novo-colaborador' } | { tipo: 'editar' | 'tornar-colaborador'; pessoa: Pessoa }
    >();
    const fechar = () => setDialog(undefined);
    const salvo = () => { fechar(); setAberta(undefined); pessoas.reload(); colaboradores.reload(); };
    const apagar = async (p: Pessoa) => {
        if (!confirm(`Apagar ${p.nome}? Participações e vínculos impedem a remoção.`)) return;
        try {
            await removerPessoa(p.id_pessoa);
            salvo();
        } catch (e) {
            alert((e as Error).message);
        }
    };

    // Membros atuais ficam fora desta seção (estão em Internos); ex-membros podem aparecer como colaboradores
    const pessoas = usePessoas({ tipo, sem_membros_atuais: true, limit: 1000 });
    const colaboradores = useColaboradores({ limit: 1000 });
    const colab = new Map<number, Colaborador>(colaboradores.data?.map((c) => [c.id_pessoa, c]));

    const termo = busca.trim().toLowerCase();
    const linhas = pessoas.data?.filter((p) => [p.nome, p.email, p.instituicao].some((v) => v?.toLowerCase().includes(termo)));

    const colunas: Coluna<Pessoa>[] = [
        {
            titulo: 'Nome',
            render: (p) => (
                <>
                    <span className="cel-principal">{p.nome}</span>
                    <span className="cel-secundaria">{texto(p.email)}</span>
                </>
            ),
        },
        ...(tipo === 'colaborador'
            ? [
                { titulo: 'Organização', render: (p: Pessoa) => texto(colab.get(p.id_pessoa)?.organizacao) },
                { titulo: 'Vínculo', render: (p: Pessoa) => texto(colab.get(p.id_pessoa)?.tipo_vinculo) },
            ]
            : [
                { titulo: 'Instituição', render: (p: Pessoa) => texto(p.instituicao) },
                { titulo: 'Escolaridade', render: (p: Pessoa) => texto(p.escolaridade) },
            ]),
        { titulo: 'Cidade', render: (p) => texto(p.cidade) },
        { titulo: 'Telefone', render: (p) => texto(p.telefone) },
        {
            titulo: '',
            render: (p) => (
                <span className="acoes-linha">
                    <Button variant="ghost" size="sm" onClick={() => setAberta(p)}>Ver</Button>
                    <Button variant="ghost" size="sm" onClick={() => setDialog({ tipo: 'editar', pessoa: p })}>Editar</Button>
                    {tipo === 'externo' && (
                        <Button variant="ghost" size="sm" onClick={() => setDialog({ tipo: 'tornar-colaborador', pessoa: p })}>Tornar colaborador</Button>
                    )}
                    <Button variant="ghost" size="sm" color="red" onClick={() => apagar(p)}>Apagar</Button>
                </span>
            ),
        },
    ];

    return (
        <>
            <PageHeader
                titulo="Pessoas"
                subtitulo="Quem se relaciona com o Hype sem ser membro"
                acoes={tipo === 'colaborador'
                    ? <Button onClick={() => setDialog({ tipo: 'novo-colaborador' })}>Novo colaborador</Button>
                    : <Button onClick={() => setDialog({ tipo: 'nova' })}>Nova pessoa</Button>}
            />
            <Tabs tabs={[...TABS]} valor={tipo} onChange={(id) => setParams({ tab: id })} />
            <div className="filtros">
                <label>
                    Buscar
                    <input type="search" placeholder="Nome, email ou instituição" value={busca} onChange={(e) => setBusca(e.target.value)} />
                </label>
                <span className="pequeno">{linhas ? `${linhas.length} pessoas` : ''}</span>
            </div>
            <Table colunas={colunas} linhas={linhas} chave={(p) => p.id_pessoa} loading={pessoas.loading} error={pessoas.error} />

            {dialog?.tipo === 'nova' && <PessoaDialog onFechar={fechar} onSalvo={salvo} />}
            {dialog?.tipo === 'novo-colaborador' && <PessoaDialog novoColaborador onFechar={fechar} onSalvo={salvo} />}
            {dialog?.tipo === 'editar' && (
                <PessoaDialog pessoa={dialog.pessoa} colaborador={colab.get(dialog.pessoa.id_pessoa)} onFechar={fechar} onSalvo={salvo} />
            )}
            {dialog?.tipo === 'tornar-colaborador' && <TornarColaboradorDialog pessoa={dialog.pessoa} onFechar={fechar} onSalvo={salvo} />}

            <Dialog aberto={!!aberta} onFechar={() => setAberta(undefined)} titulo={aberta?.nome} largo>
                {aberta && <DetalhePessoa pessoa={aberta} colaborador={colab.get(aberta.id_pessoa)} />}
            </Dialog>
        </>
    );
}

function DetalhePessoa({ pessoa: p, colaborador: c }: { pessoa: Pessoa; colaborador?: Colaborador }) {
    const historico = useHistoricoPessoa(p.id_pessoa, { limit: 200 });
    return (
        <>
            <dl className="dados">
                <dt>Email</dt><dd>{texto(p.email)}</dd>
                <dt>Telefone</dt><dd>{texto(p.telefone)}</dd>
                <dt>Nascimento</dt><dd>{data(p.data_nascimento)}</dd>
                <dt>Cidade</dt><dd>{texto(p.cidade)}</dd>
                <dt>Instituição</dt><dd>{texto(p.instituicao)}</dd>
                <dt>Escolaridade</dt><dd>{texto(p.escolaridade)}</dd>
                {c && <>
                    <dt>Organização</dt><dd>{texto(c.organizacao)}</dd>
                    <dt>Vínculo</dt><dd>{texto(c.tipo_vinculo)}</dd>
                    <dt>Lattes / LinkedIn</dt>
                    <dd>{c.link_lattes_linkedin ? <a href={c.link_lattes_linkedin} target="_blank" rel="noreferrer">{c.link_lattes_linkedin}</a> : '—'}</dd>
                </>}
            </dl>
            <h2 style={{ margin: '20px 0 10px' }}>Participações</h2>
            <Table
                colunas={[
                    { titulo: 'Atividade', render: (h) => <span className="cel-principal">{h.atividade}</span> },
                    { titulo: 'Tipo', render: (h) => h.subtipo.replaceAll('_', ' ').toLowerCase() },
                    { titulo: 'Papel', render: (h) => h.papel },
                    { titulo: 'Início', render: (h) => data(h.data_inicio), numero: true },
                    { titulo: 'Status', render: (h) => <Badge valor={h.status} /> },
                    { titulo: 'Horas', render: (h) => numero(h.horas), numero: true },
                ]}
                linhas={historico.data}
                chave={(h) => h.id_participacao}
                loading={historico.loading}
                error={historico.error}
                vazio="Nenhuma participação."
            />
        </>
    );
}

export default Pessoas;
