import './loading.css';

interface LoadingProps {
    mensagem?: string;
}

function Loading({
    mensagem = 'Carregando...'
}: LoadingProps) {
    return (
        <div className="loading-container">

            <div className="loading-spinner"></div>

            <p>{mensagem}</p>

        </div>
    );
}

export default Loading;