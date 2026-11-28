import './badge.css';

type BadgeVariant = 'success' | 'warning' | 'danger' | 'info';

interface BadgeProps {
    texto: string;
    variante?: BadgeVariant;
}

function Badge({
    texto,
    variante = 'info'
}: BadgeProps) {
    return (
        <span className={`badge badge-${variante}`}>
            {texto}
        </span>
    );
}

export default Badge;