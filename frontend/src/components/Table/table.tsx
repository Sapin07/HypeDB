import './table.css';

interface Coluna<T> {
    titulo: string;
    campo: keyof T;
}

interface TableProps<T> {
    colunas: Coluna<T>[];
    dados: T[];
}

function Table<T extends object>({
    colunas,
    dados
}: TableProps<T>) {
    return (
        <div className="table-container">

            <table className="custom-table">

                <thead>
                    <tr>
                        {colunas.map((coluna, index) => (
                            <th key={index}>
                                {coluna.titulo}
                            </th>
                        ))}
                    </tr>
                </thead>

                <tbody>
                    {dados.length > 0 ? (
                        dados.map((item, index) => (
                            <tr key={index}>
                                {colunas.map((coluna, colIndex) => (
                                    <td key={colIndex}>
                                        {String(item[coluna.campo] ?? '')}
                                    </td>
                                ))}
                            </tr>
                        ))
                    ) : (
                        <tr>
                            <td colSpan={colunas.length}>
                                Nenhum registro encontrado.
                            </td>
                        </tr>
                    )}
                </tbody>

            </table>

        </div>
    );
}

export default Table;