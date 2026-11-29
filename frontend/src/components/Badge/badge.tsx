import './badge.css';

const TOM: Record<string, 'ok' | 'info' | 'warn' | 'erro' | 'neutro'> = {
    ativo: 'ok',
    atual: 'ok',
    em_andamento: 'ok',
    confirmado: 'ok',
    aprovado: 'ok',
    planejada: 'info',
    inscrito: 'info',
    a_fazer: 'info',
    inativo: 'warn',
    atrasada: 'warn',
    cancelada: 'erro',
    cancelado: 'erro',
    desistente: 'erro',
    reprovado: 'erro',
};

function Badge({ valor }: { valor: string }) {
    return <span className={`badge badge-${TOM[valor] ?? 'neutro'}`}>{valor.replaceAll('_', ' ')}</span>;
}

export default Badge;
