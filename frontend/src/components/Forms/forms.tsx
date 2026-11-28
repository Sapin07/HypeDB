import './forms.css';

type CorFormulario = 'orange' | 'white' | 'black';

type VarianteFormulario = 'default' | 'outline' | 'filled';

type TipoLabel = 'default' | 'floating' | 'highlight';

interface FormularioProps {
    titulo?: string;
    cor?: CorFormulario;
    variante?: VarianteFormulario;
    tipoLabel?: TipoLabel;
    children: React.ReactNode;
    onSubmit?: (event: React.FormEvent<HTMLFormElement>) => void;
}

function Formulario({
    titulo,
    cor = 'orange',
    variante = 'default',
    tipoLabel = 'default',
    children,
    onSubmit
}: FormularioProps) {

    return (
        <form onSubmit={onSubmit} className={`formulario formulario-${cor} formulario-${variante} label-${tipoLabel}`} >
            {titulo && (
                <h2 className="formulario-titulo">
                    {titulo}
                </h2>
            )}

            {children}

        </form>
    );
}

export default Formulario;