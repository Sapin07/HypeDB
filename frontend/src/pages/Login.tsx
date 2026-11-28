import { useState } from 'react';

import Formulario from '../components/Forms/forms';
import Button from '../components/Button/button';


function Login() {

    const [email, setEmail] = useState('');
    const [senha, setSenha] = useState('');

    function realizarLogin(event: React.FormEvent<HTMLFormElement>) {
        event.preventDefault();

        const dadosLogin = {
            email,
            senha
        };

        console.log('Tentativa de login:', dadosLogin);
    }

    return (
        <main className="pagina-login">

            <Formulario
                titulo="Bem-vindo ao HYPE DB"
                cor="black"
                variante="default"
                tipoLabel="default"
                onSubmit={realizarLogin}
            >

                <div className="formulario-campo">
                    <label htmlFor="email">E-mail</label>

                    <input
                        type="email"
                        id="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        placeholder="Digite seu e-mail"
                        required
                    />
                </div>

                <div className="formulario-campo">
                    <label htmlFor="senha">Senha</label>

                    <input
                        type="password"
                        id="senha"
                        value={senha}
                        onChange={(e) => setSenha(e.target.value)}
                        placeholder="Digite sua senha"
                        required
                    />
                </div>

                <Button type='submit' variant='outline' color='white'>
                    Entrar
                </Button>

            </Formulario>

        </main>
    );
}

export default Login;