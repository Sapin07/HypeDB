import './footer.css';

function Footer() {
    return (
        <footer className="footer">

            {/* Identidade visual */}
            <div className="footer-brand">

                <a href="/" className="footer-logo">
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
                </a>

                <span className="footer-brand-name">HYPE</span>
                <p>IA e Dados</p>

            </div>

            {/* Acesso rápido */}
            <div className="footer-section">

                <div className="footer-title-center"><h3>Acesso rápido</h3></div>
                <div className="footer-divider"></div>

                <nav className="footer-links">
                    <a href="#inicio">Início</a>
                    <a href="#atividades">Atividades</a>
                    <a href="#pessoas">Pessoas</a>
                    <a href="#setores">Setores</a>
                    <a href="#posts">Posts</a>
                    </nav>
            </div>

            {/* Contato */}
            <div className="footer-section">

                <div className="footer-title-center"><h3>Contato</h3></div>
                <div className="footer-divider"></div>

                <div className="footer-social">

                    <a
                        href="https://www.linkedin.com/"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="footer-social-link"
                    >
                        <svg viewBox="0 0 24 24" aria-hidden="true">
                            <path
                                fill="currentColor"
                                d="M20.45 20.45h-3.56v-5.57c0-1.33-.03-3.04-1.85-3.04-1.85 0-2.13 1.45-2.13 2.94v5.67H9.35V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.26 2.37 4.26 5.46v6.28ZM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12ZM7.12 20.45H3.56V9h3.56v11.45ZM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0Z"
                            />
                        </svg>

                        <span>@linkedin</span>
                    </a>

                    <a
                        href="https://www.instagram.com/"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="footer-social-link"
                    >
                        <svg viewBox="0 0 24 24" aria-hidden="true">
                            <path
                                fill="currentColor"
                                d="M7 2h10a5 5 0 0 1 5 5v10a5 5 0 0 1-5 5H7a5 5 0 0 1-5-5V7a5 5 0 0 1 5-5Zm0 2a3 3 0 0 0-3 3v10a3 3 0 0 0 3 3h10a3 3 0 0 0 3-3V7a3 3 0 0 0-3-3H7Zm5 3a5 5 0 1 1 0 10 5 5 0 0 1 0-10Zm0 2a3 3 0 1 0 0 6 3 3 0 0 0 0-6Zm5.5-3a1.25 1.25 0 1 1 0 2.5 1.25 1.25 0 0 1 0-2.5Z"
                            />
                        </svg>

                        <span>@instagram</span>
                    </a>

                </div>

            </div>

            {/* Desenvolvedores */}
            <div className="footer-section">

                <div className="footer-title-center"><h3>Desenvolvedores</h3></div>
                <div className="footer-divider"></div>

                <div className="footer-developers">
                    <span>Flávio Augusto</span>
                    <span>Gustavo Neves</span>
                    <span>Kevin Vittorazzo</span>
                    <span>Vinicius Cunha</span>
                </div>

            </div>

            {/* Assinatura inferior */}
            <div className="footer-bottom">
                <span>© 2026 HYPE. Todos os direitos reservados.</span>
            </div>

        </footer>
    );
}

export default Footer;