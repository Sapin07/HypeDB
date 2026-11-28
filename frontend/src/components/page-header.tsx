import type { ReactNode } from 'react';
import './page-header.css';

interface PageHeaderProps {
    titulo: ReactNode;
    subtitulo?: ReactNode;
    acoes?: ReactNode;
}

function PageHeader({ titulo, subtitulo, acoes }: PageHeaderProps) {
    return (
        <header className="page-header">
            <div>
                <h1>{titulo}</h1>
                {subtitulo && <p className="page-subtitulo">{subtitulo}</p>}
            </div>
            {acoes && <div className="page-acoes">{acoes}</div>}
        </header>
    );
}

export default PageHeader;
