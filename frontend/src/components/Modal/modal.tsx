import { useEffect } from 'react';
import './modal.css';

interface ModalProps {
    titulo: string;
    aberto: boolean;
    onClose: () => void;
    children: React.ReactNode;
}

function Modal({
    titulo,
    aberto,
    onClose,
    children
}: ModalProps) {

    useEffect(() => {
        if (!aberto) return;

        function fecharComEsc(event: KeyboardEvent) {
            if (event.key === 'Escape') {
                onClose();
            }
        }

        document.addEventListener('keydown', fecharComEsc);

        return () => {
            document.removeEventListener('keydown', fecharComEsc);
        };
    }, [aberto, onClose]);

    if (!aberto) return null;

    return (
        <div
            className="modal-overlay"
            onMouseDown={(e) => {
                if (e.target === e.currentTarget) {
                    onClose();
                }
            }}
        >

            <div className="modal-content">

                <div className="modal-header">
                    <h2>{titulo}</h2>

                    <button
                        type="button"
                        className="modal-close"
                        onClick={onClose}
                        aria-label="Fechar modal"
                    >
                        ×
                    </button>
                </div>

                <div className="modal-body">
                    {children}
                </div>

            </div>

        </div>
    );
}

export default Modal;