import type { ReactNode } from 'react';
import './table.css';

export interface Coluna<T> {
    titulo: string;
    render: (linha: T) => ReactNode;
    numero?: boolean;
}

interface TableProps<T> {
    colunas: Coluna<T>[];
    linhas: T[] | undefined;
    chave: (linha: T) => string | number;
    loading?: boolean;
    error?: Error;
    vazio?: string;
}

function Table<T>({ colunas, linhas, chave, loading, error, vazio = 'Nada encontrado.' }: TableProps<T>) {
    const aviso = error
        ? <span className="erro-texto">Erro ao carregar: {error.message}</span>
        : !linhas && loading ? 'Carregando…'
        : linhas?.length === 0 ? vazio
        : null;

    return (
        <div className={`table-wrap ${loading && linhas ? 'table-atualizando' : ''}`}>
            <table className="table">
                <thead>
                    <tr>
                        {colunas.map((c) => (
                            <th key={c.titulo} className={c.numero ? 'num' : undefined}>{c.titulo}</th>
                        ))}
                    </tr>
                </thead>
                <tbody>
                    {aviso ? (
                        <tr><td colSpan={colunas.length} className="table-aviso">{aviso}</td></tr>
                    ) : linhas?.map((l) => (
                        <tr key={chave(l)}>
                            {colunas.map((c) => (
                                <td key={c.titulo} className={c.numero ? 'num' : undefined}>{c.render(l)}</td>
                            ))}
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}

export default Table;
