import './select.css';

interface Opcao {
    label: string;
    value: string;
}

interface SelectProps {
    label?: string;
    name?: string;
    value: string;
    options: Opcao[];
    onChange: (event: React.ChangeEvent<HTMLSelectElement>) => void;
    placeholder?: string;
    required?: boolean;
}

function Select({
    label,
    name,
    value,
    options,
    onChange,
    placeholder = 'Selecione uma opção',
    required = false
}: SelectProps) {
    return (
        <div className="select-container">

            {label && (
                <label htmlFor={name}>
                    {label}
                </label>
            )}

            <select
                id={name}
                name={name}
                value={value}
                onChange={onChange}
                required={required}
                className="custom-select"
            >
                <option value="">
                    {placeholder}
                </option>

                {options.map((opcao) => (
                    <option key={opcao.value} value={opcao.value}>
                        {opcao.label}
                    </option>
                ))}
            </select>

        </div>
    );
}

export default Select;