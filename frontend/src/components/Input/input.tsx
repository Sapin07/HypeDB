import './input.css';

interface InputProps {
    label?: string;
    placeholder?: string;
    type?: string;
    value: string;
    name?: string;
    onChange: (event: React.ChangeEvent<HTMLInputElement>) => void;
    required?: boolean;
    disabled?: boolean;
}

function Input({
    label,
    placeholder,
    type = 'text',
    value,
    name,
    onChange,
    required = false,
    disabled = false
}: InputProps) {
    return (
        <div className="input-container">

            {label && (
                <label htmlFor={name}>
                    {label}
                </label>
            )}

            <input
                id={name}
                name={name}
                type={type}
                placeholder={placeholder}
                value={value}
                onChange={onChange}
                required={required}
                disabled={disabled}
                className="custom-input"
            />

        </div>
    );
}

export default Input;