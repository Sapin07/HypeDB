import { X } from 'lucide-react';
import './notification.css';

type NotificationType = 'success' | 'error' | 'warning' | 'info';

interface NotificationProps {
    mensagem: string;
    tipo?: NotificationType;
    onClose?: () => void;
}

function Notification({
    mensagem,
    tipo = 'info',
    onClose
}: NotificationProps) {
    return (
        <div className={`notification notification-${tipo}`}>

            <span>{mensagem}</span>

            {onClose && (
                <button
                    type="button"
                    onClick={onClose}
                    aria-label="Fechar notificação"
                >
                    <X size={16} />
                </button>
            )}

        </div>
    );
}

export default Notification;