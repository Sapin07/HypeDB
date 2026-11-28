import './button.css';

interface ButtonProps {
    children: React.ReactNode;
    variant?: 'primary' | 'secondary' | 'outline';
    color?: 'orange' | 'black' | 'white';
    onClick?: () => void;
}

function Button({
    children,
    variant = 'primary',
    color = 'orange',
    onClick
}: ButtonProps) {

    return (
        <button
            className={`button button-${variant} button-${color}`}
            onClick={onClick}
        >
            {children}
        </button>
    );
}

export default Button;