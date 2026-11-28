import './card.css';
interface CardProps {
    titulo: string;
    valor: string | number;
    descricao?: string;
    children?: React.ReactNode;
}

function Card({
    titulo,
    valor,
    descricao,
    children
}: CardProps) {
    return (
        <div className="custom-card">

            <h3>{titulo}</h3>

            <strong className="card-value">
                {valor}
            </strong>

            {descricao && (
                <p>{descricao}</p>
            )}

            {children}

        </div>
    );
}

export default Card;