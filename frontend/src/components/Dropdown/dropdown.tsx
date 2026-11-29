import { ChevronDown } from 'lucide-react';
import { useState } from 'react';
import './dropdown.css';

interface DropdownProps {
    titulo: string;
    opcoes: {
        nome: string;
        acao: () => void;
    }[];
}

function Dropdown({
    titulo,
    opcoes
}: DropdownProps) {

    const [aberto, setAberto] = useState(false);

    return (
        <div className="dropdown-container">

            <button
                type="button"
                className="dropdown-button"
                onClick={() => setAberto(!aberto)}
                aria-expanded={aberto}
            >
                {titulo} <ChevronDown size={14} aria-hidden />
            </button>

            {aberto && (
                <div className="dropdown-menu">

                    {opcoes.map((opcao, index) => (
                        <button
                            type="button"
                            key={index}
                            onClick={() => {
                                opcao.acao();
                                setAberto(false);
                            }}
                        >
                            {opcao.nome}
                        </button>
                    ))}

                </div>
            )}

        </div>
    );
}

export default Dropdown;