import './button.css';

interface ButtonProps {
    children: React.ReactNode;
    variant?: 'primary' | 'secondary' | 'outline';
    color?: 'orange' | 'black' | 'white';
    type?: 'button' | 'submit' | 'reset';
    onClick?: () => void;
}

function Button({
    children,
    variant = 'primary',
    color = 'orange',
    type = 'button',
    onClick
}: ButtonProps) {

    return (
        <button
            type={type}
            className={`button button-${variant} button-${color}`}
            onClick={onClick}
        >
            {children}
        </button>
    );
}


export default Button;