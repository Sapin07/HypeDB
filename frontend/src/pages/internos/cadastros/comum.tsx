import { useState, type ReactNode } from 'react';
import Button from '../../../components/Button/button';
import FormDialog, { useCampos } from '../../../components/FormDialog/formDialog';
import Table, { type Coluna } from '../../../components/Table/table';
import type { ApiState } from '../../../hooks/useApi';
import { texto } from '../../../utils/formato';

export async function apagar(pergunta: string, acao: () => Promise<unknown>, depois: () => void) {
    if (!confirm(pergunta)) return;
    try {
        await acao();
        depois();
    } catch (e) {
        alert((e as Error).message);
    }
}

export function AcoesLinha({ onEditar, onApagar, children }: { onEditar: () => void; onApagar: () => void; children?: ReactNode }) {
    return (
        <span className="acoes-linha">
            {children}
            <Button variant="ghost" size="sm" onClick={onEditar}>Editar</Button>
            <Button variant="ghost" size="sm" color="red" onClick={onApagar}>Apagar</Button>
        </span>
    );
}

export function Cabecalho({ titulo, rotulo, onNovo }: { titulo: string; rotulo: string; onNovo: () => void }) {
    return (
        <h2 className="titulo-com-acao cadastro-titulo">
            {titulo}
            <Button size="sm" onClick={onNovo}>{rotulo}</Button>
        </h2>
    );
}

type ItemNome = { nome: string; descricao?: string | null };

export function CadastroNome<T extends ItemNome>({ titulo, singular, lista, chave, comDescricao, criar, atualizar, remover }: {
    titulo: string;
    singular: string;
    lista: ApiState<T[]>;
    chave: (i: T) => number;
    comDescricao?: boolean;
    criar: (b: ItemNome) => Promise<unknown>;
    atualizar: (id: number, b: ItemNome) => Promise<unknown>;
    remover: (id: number) => Promise<unknown>;
}) {
    const [aberto, setAberto] = useState<T | 'novo'>();
    const colunas: Coluna<T>[] = [
        { titulo: 'Nome', render: (i) => <span className="cel-principal">{i.nome}</span> },
        ...(comDescricao ? [{ titulo: 'Descrição', render: (i: T) => texto(i.descricao) }] : []),
        {
            titulo: '',
            render: (i) => (
                <AcoesLinha
                    onEditar={() => setAberto(i)}
                    onApagar={() => apagar(`Apagar ${singular} "${i.nome}"?`, () => remover(chave(i)), lista.reload)}
                />
            ),
        },
    ];
    return (
        <section>
            <Cabecalho titulo={titulo} rotulo={`Novo ${singular}`} onNovo={() => setAberto('novo')} />
            <Table colunas={colunas} linhas={lista.data} chave={chave} loading={lista.loading} error={lista.error} />
            {aberto && (
                <NomeDialog
                    item={aberto === 'novo' ? undefined : aberto}
                    singular={singular}
                    comDescricao={comDescricao}
                    onFechar={() => setAberto(undefined)}
                    onSalvar={async (b) => {
                        if (aberto === 'novo') await criar(b);
                        else await atualizar(chave(aberto), b);
                        setAberto(undefined);
                        lista.reload();
                    }}
                />
            )}
        </section>
    );
}

function NomeDialog({ item, singular, comDescricao, onFechar, onSalvar }: {
    item?: ItemNome; singular: string; comDescricao?: boolean; onFechar: () => void; onSalvar: (b: ItemNome) => Promise<void>;
}) {
    const c = useCampos<ItemNome>({ nome: item?.nome ?? '', descricao: item?.descricao ?? null });
    return (
        <FormDialog
            titulo={item ? `Editar ${singular}` : `Novo ${singular}`}
            onFechar={onFechar}
            onSalvar={() => onSalvar(comDescricao ? c.valores : { nome: c.valores.nome })}
        >
            <label className="inteiro">Nome<input required {...c.texto('nome')} /></label>
            {comDescricao && <label className="inteiro">Descrição<textarea rows={3} {...c.texto('descricao')} /></label>}
        </FormDialog>
    );
}
