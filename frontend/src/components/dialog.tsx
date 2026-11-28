import { X } from 'lucide-react';
import { useEffect, useRef, type ReactNode } from 'react';
import './dialog.css';

interface DialogProps {
    aberto: boolean;
    onFechar: () => void;
    titulo: ReactNode;
    children: ReactNode; 
    acoes?: ReactNode;
    largo?: boolean;
}

function Dialog({ aberto, onFechar, titulo, children, acoes, largo }: DialogProps) {
    const ref = useRef<HTMLDialogElement>(null);

    useEffect(() => {
        const d = ref.current;
        if (aberto && !d?.open) d?.showModal();
        if (!aberto && d?.open) d.close();
    }, [aberto]);

    return (
        <dialog
            ref={ref}
            className={`dialog ${largo ? 'dialog-largo' : ''}`}
            onClose={onFechar}
            onClick={(e) => e.target === ref.current && onFechar()}
        >
            <header className="dialog-topo">
                <h2>{titulo}</h2>
                <button type="button" className="dialog-fechar" aria-label="Fechar" onClick={onFechar}><X size={18} /></button>
            </header>
            <div className="dialog-corpo">{aberto && children}</div>
            {acoes && <footer className="dialog-acoes">{acoes}</footer>}
        </dialog>
    );
}

export default Dialog;
