import './header.css';
import { Link } from 'react-router-dom';

function Header() {
    return (
        <header className="header">

            {/* Moldura decorativa */}
            <div className="header-frame-top" />
            <div className="header-frame-bottom" />

            {/* Identidade visual */}
            <Link to="/" className="header-brand">

                <div className="header-logo">
                    <svg
                        viewBox="0 0 100 100"
                        fill="none"
                        xmlns="http://www.w3.org/2000/svg"
                    >
                        <path
                            d="M50 12 L85 32 L50 52 L15 32 Z"
                            stroke="white"
                            strokeWidth="6"
                            strokeLinejoin="miter"
                        />

                        <path
                            d="M15 32 V72 L32 82"
                            stroke="white"
                            strokeWidth="6"
                            strokeLinejoin="miter"
                        />

                        <path
                            d="M50 52 V91"
                            stroke="white"
                            strokeWidth="6"
                        />
                    </svg>
                </div>

                <span className="header-title">HYPE</span>

            </Link>

            {/* Navegação */}
            <nav className="header-nav">

                <Link to="/">INÍCIO</Link>
                <Link to="/atividades">ATIVIDADES</Link>
                <Link to="/pessoas">PESSOAS</Link>
                <Link to="/setores">SETORES</Link>
                <Link to="/posts">POSTS</Link>

            </nav>
        </header>
    );
}

export default Header;