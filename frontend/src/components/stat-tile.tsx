import './stat-tile.css';

interface StatTileProps {
    rotulo: string;
    valor: string;
    detalhe?: string;
}

function StatTile({ rotulo, valor, detalhe }: StatTileProps) {
    return (
        <div className="stat-tile">
            <span className="stat-rotulo">{rotulo}</span>
            <span className="stat-valor">{valor}</span>
            {detalhe && <span className="stat-detalhe">{detalhe}</span>}
        </div>
    );
}

export default StatTile;
