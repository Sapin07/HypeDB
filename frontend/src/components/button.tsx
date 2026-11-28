import type { ButtonHTMLAttributes } from 'react';
import './button.css';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
    variant?: 'primary' | 'secondary' | 'outline' | 'ghost';
    color?: 'orange' | 'black' | 'white' | 'red';
    size?: 'md' | 'sm';
}

function Button({
    variant = 'primary',
    color = 'orange',
    size = 'md',
    type = 'button',
    className = '',
    ...rest
}: ButtonProps) {
    return (
        <button
            type={type}
            className={`button button-${variant} button-${color} button-${size} ${className}`}
            {...rest}
        />
    );
}

export default Button;
