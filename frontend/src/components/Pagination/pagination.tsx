import './pagination.css';

interface PaginationProps {
    paginaAtual: number;
    totalPaginas: number;
    onChange: (pagina: number) => void;
}

function Pagination({
    paginaAtual,
    totalPaginas,
    onChange
}: PaginationProps) {
    if (totalPaginas <= 1) return null;

    return (
        <div className="pagination">

            <button
                disabled={paginaAtual === 1}
                onClick={() => onChange(paginaAtual - 1)}
            >
                Anterior
            </button>

            <span>
                Página {paginaAtual} de {totalPaginas}
            </span>

            <button
                disabled={paginaAtual === totalPaginas}
                onClick={() => onChange(paginaAtual + 1)}
            >
                Próxima
            </button>

        </div>
    );
}

export default Pagination;