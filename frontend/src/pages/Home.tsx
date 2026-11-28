import { useState, type FormEvent } from 'react';

import './Home.css';

// Componentes antigos
import Button from '../components/Button/button';
import Formulario from '../components/Forms/forms';
import Grafico from '../components/Graphic/graphic';

// Componentes novos
import Input from '../components/Input/input';
import Select from '../components/Select/select';
import Modal from '../components/Modal/modal';
import Card from '../components/Card/card';
import Table from '../components/Table/table';
import SearchBar from '../components/SearchBar/searchBar';
import Pagination from '../components/Pagination/pagination';
import Badge from '../components/Badge/badge';
import Sidebar from '../components/SideBar/sideBar';
import Dropdown from '../components/Dropdown/dropdown';
import Notification from '../components/Notification/notification';
import Loading from '../components/Loading/loading';

interface Pessoa {
    nome: string;
    email: string;
    setor: string;
    cargo: string;
}

function Home() {

    // Estados dos componentes
    const [nome, setNome] = useState('');
    const [email, setEmail] = useState('');
    const [setor, setSetor] = useState('');

    const [pesquisa, setPesquisa] = useState('');
    const [pagina, setPagina] = useState(1);

    const [modalAberto, setModalAberto] = useState(false);
    const [notificacao, setNotificacao] = useState('');
    const [carregando, setCarregando] = useState(false);

    // Dados fictícios para a tabela
    const pessoas: Pessoa[] = [
        { nome: 'Ana Silva', email: 'ana@email.com', setor: 'TI', cargo: 'Desenvolvedora' },
        { nome: 'Carlos Souza', email: 'carlos@email.com', setor: 'RH', cargo: 'Analista' },
        { nome: 'Mariana Costa', email: 'mariana@email.com', setor: 'Marketing', cargo: 'Designer' },
        { nome: 'Pedro Oliveira', email: 'pedro@email.com', setor: 'TI', cargo: 'Programador' },
        { nome: 'Julia Santos', email: 'julia@email.com', setor: 'Financeiro', cargo: 'Contadora' },
        { nome: 'Lucas Ferreira', email: 'lucas@email.com', setor: 'RH', cargo: 'Gerente' },
        { nome: 'Beatriz Lima', email: 'beatriz@email.com', setor: 'Marketing', cargo: 'Social Media' },
        { nome: 'Gabriel Alves', email: 'gabriel@email.com', setor: 'TI', cargo: 'Desenvolvedor' },
        { nome: 'Rafael Mendes', email: 'rafael@email.com', setor: 'Financeiro', cargo: 'Analista' },
        { nome: 'Camila Rocha', email: 'camila@email.com', setor: 'RH', cargo: 'Assistente' },
        { nome: 'Felipe Gomes', email: 'felipe@email.com', setor: 'TI', cargo: 'Estagiário' },
        { nome: 'Isabela Martins', email: 'isabela@email.com', setor: 'Marketing', cargo: 'Designer' }
    ];

    // Pesquisa da tabela
    const pessoasFiltradas = pessoas.filter((pessoa) =>
        pessoa.nome.toLowerCase().includes(pesquisa.toLowerCase()) ||
        pessoa.email.toLowerCase().includes(pesquisa.toLowerCase()) ||
        pessoa.setor.toLowerCase().includes(pesquisa.toLowerCase()) ||
        pessoa.cargo.toLowerCase().includes(pesquisa.toLowerCase())
    );

    // Paginação
    const itensPorPagina = 5;
    const totalPaginas = Math.ceil(pessoasFiltradas.length / itensPorPagina);

    const pessoasExibidas = pessoasFiltradas.slice(
        (pagina - 1) * itensPorPagina,
        pagina * itensPorPagina
    );

    // Colunas da tabela
    const colunas = [
        { titulo: 'Nome', campo: 'nome' },
        { titulo: 'E-mail', campo: 'email' },
        { titulo: 'Setor', campo: 'setor' },
        { titulo: 'Cargo', campo: 'cargo' }
    ] satisfies { titulo: string; campo: keyof Pessoa }[];

    // Cadastro fictício
    function cadastrarPessoa(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();

        console.log('Pessoa cadastrada:', {
            nome,
            email,
            setor
        });

        setNotificacao('Pessoa cadastrada com sucesso!');

        setNome('');
        setEmail('');
        setSetor('');
    }

    // Teste de carregamento
    function testarLoading() {
        setCarregando(true);

        setTimeout(() => {
            setCarregando(false);
            setNotificacao('Carregamento concluído!');
        }, 2000);
    }

    // Links da Sidebar
    const linksSidebar = [
        { nome: 'Início', caminho: '/' },
        { nome: 'Dashboard', caminho: '/dashboard' },
        { nome: 'Pessoas', caminho: '/pessoas' },
        { nome: 'Setores', caminho: '/setores' },
        { nome: 'Atividades', caminho: '/atividades' },
        { nome: 'Posts', caminho: '/posts' }
    ];

    return (
        <main className="pagina-home">

            {/* SIDEBAR */}
            <Sidebar links={linksSidebar} />

            <div className="home-conteudo">

                <header className="home-header">
                    <h1>Bem-vindo ao Hype DB</h1>
                    <p>Ambiente de testes dos componentes.</p>
                </header>

                {/* BOTÕES */}
                <section className="home-secao">
                    <h2>Buttons</h2>

                    <div className="home-componentes">

                        <Button variant="primary" color="orange">
                            Entrar
                        </Button>

                        <Button variant="primary" color="black">
                            Cancelar
                        </Button>

                        <Button variant="primary" color="white">
                            Continuar
                        </Button>

                        <Button variant="secondary" color="orange">
                            Saiba mais
                        </Button>

                        <Button variant="secondary" color="black">
                            Configurações
                        </Button>

                        <Button variant="outline" color="orange">
                            Ver detalhes
                        </Button>

                        <Button variant="outline" color="white">
                            Acessar
                        </Button>

                        <Button variant="outline" color="black">
                            Voltar
                        </Button>

                    </div>
                </section>

                {/* CARDS */}
                <section className="home-secao">
                    <h2>Cards</h2>

                    <div className="home-cards">

                        <Card
                            titulo="Pessoas cadastradas"
                            valor={150}
                            descricao="Total de pessoas"
                        />

                        <Card
                            titulo="Atividades"
                            valor={85}
                            descricao="Atividades registradas"
                        />

                        <Card
                            titulo="Setores"
                            valor={8}
                            descricao="Setores cadastrados"
                        />

                        <Card
                            titulo="Posts"
                            valor={42}
                            descricao="Publicações realizadas"
                        />

                    </div>
                </section>

                {/* FORMULÁRIO E INPUTS */}
                <section className="home-secao">
                    <h2>Formulário e Inputs</h2>

                    <Formulario
                        titulo="Cadastrar pessoa"
                        cor="black"
                        variante="default"
                        tipoLabel="default"
                        onSubmit={cadastrarPessoa}
                    >

                        <Input
                            label="Nome"
                            name="nome"
                            placeholder="Digite o nome"
                            value={nome}
                            onChange={(event) => setNome(event.target.value)}
                            required
                        />

                        <Input
                            label="E-mail"
                            name="email"
                            type="email"
                            placeholder="Digite o e-mail"
                            value={email}
                            onChange={(event) => setEmail(event.target.value)}
                            required
                        />

                        <Select
                            label="Setor"
                            name="setor"
                            value={setor}
                            onChange={(event) => setSetor(event.target.value)}
                            placeholder="Selecione um setor"
                            options={[
                                { label: 'TI', value: 'TI' },
                                { label: 'RH', value: 'RH' },
                                { label: 'Marketing', value: 'Marketing' },
                                { label: 'Financeiro', value: 'Financeiro' }
                            ]}
                            required
                        />

                        <Button
                            variant="primary"
                            color="orange"
                            type="submit"
                        >
                            Cadastrar
                        </Button>

                    </Formulario>
                </section>

                {/* BADGES */}
                <section className="home-secao">
                    <h2>Badges</h2>

                    <div className="home-componentes">

                        <Badge variante="success" texto="Concluído" />

                        <Badge variante="warning" texto="Pendente" />

                        <Badge variante="danger" texto="Cancelado" />

                        <Badge variante="info" texto="Em andamento" />

                    </div>
                </section>

                {/* TABELA E PESQUISA */}
                <section className="home-secao">
                    <h2>Table e SearchBar</h2>

                    <SearchBar
                        valor={pesquisa}
                        onChange={(valor) => {
                            setPesquisa(valor);
                            setPagina(1);
                        }}
                        placeholder="Pesquisar pessoas..."
                    />

                    <Table
                        colunas={colunas}
                        dados={pessoasExibidas}
                    />

                    <Pagination
                        paginaAtual={pagina}
                        totalPaginas={totalPaginas}
                        onChange={setPagina}
                    />
                </section>

                {/* MODAL */}
                <section className="home-secao">
                    <h2>Modal</h2>

                    <Button
                        variant="primary"
                        color="orange"
                        onClick={() => setModalAberto(true)}
                    >
                        Abrir modal
                    </Button>

                    <Modal
                        titulo="Modal de teste"
                        aberto={modalAberto}
                        onClose={() => setModalAberto(false)}
                    >
                        <p>
                            Este é um exemplo de utilização do componente Modal.
                        </p>

                        <p>
                            Ele pode conter textos, formulários, botões e outros componentes.
                        </p>

                        <Button
                            variant="primary"
                            color="orange"
                            onClick={() => setModalAberto(false)}
                        >
                            Fechar
                        </Button>
                    </Modal>
                </section>

                {/* DROPDOWN */}
                <section className="home-secao">
                    <h2>Dropdown</h2>

                    <Dropdown
                        titulo="Minha conta"
                        opcoes={[
                            {
                                nome: 'Meu perfil',
                                acao: () => console.log('Perfil selecionado')
                            },
                            {
                                nome: 'Configurações',
                                acao: () => console.log('Configurações selecionadas')
                            },
                            {
                                nome: 'Sair',
                                acao: () => console.log('Sair selecionado')
                            }
                        ]}
                    />
                </section>

                {/* NOTIFICAÇÕES */}
                <section className="home-secao">
                    <h2>Notifications</h2>

                    <div className="home-notificacoes">

                        <Notification
                            mensagem="Operação realizada com sucesso!"
                            tipo="success"
                        />

                        <Notification
                            mensagem="Ocorreu um erro na operação."
                            tipo="error"
                        />

                        <Notification
                            mensagem="Atenção: verifique os dados."
                            tipo="warning"
                        />

                        <Notification
                            mensagem="Você possui uma nova informação."
                            tipo="info"
                        />

                        {notificacao && (
                            <Notification
                                mensagem={notificacao}
                                tipo="success"
                                onClose={() => setNotificacao('')}
                            />
                        )}

                    </div>
                </section>

                {/* LOADING */}
                <section className="home-secao">
                    <h2>Loading</h2>

                    <Button
                        variant="primary"
                        color="orange"
                        onClick={testarLoading}
                    >
                        Testar carregamento
                    </Button>

                    {carregando && (
                        <Loading mensagem="Carregando informações..." />
                    )}
                </section>

                {/* GRÁFICOS */}
                <section className="home-secao">
                    <h2>Graphics</h2>

                    <div className="home-graficos">

                        <Grafico
                            titulo="Atividades por setor"
                            tipo="pizza"
                            dados={[
                                { categoria: 'TI', valor: 35 },
                                { categoria: 'RH', valor: 20 },
                                { categoria: 'Marketing', valor: 25 },
                                { categoria: 'Financeiro', valor: 20 }
                            ]}
                        />

                        <Grafico
                            titulo="Atividades por mês"
                            tipo="barras"
                            orientacao="vertical"
                            dados={[
                                { categoria: 'Janeiro', valor: 20 },
                                { categoria: 'Fevereiro', valor: 35 },
                                { categoria: 'Março', valor: 25 },
                                { categoria: 'Abril', valor: 45 },
                                { categoria: 'Maio', valor: 30 }
                            ]}
                        />

                        <Grafico
                            titulo="Atividades por funcionário"
                            tipo="barras"
                            orientacao="horizontal"
                            dados={[
                                { categoria: 'Ana', valor: 15 },
                                { categoria: 'Carlos', valor: 25 },
                                { categoria: 'Mariana', valor: 10 },
                                { categoria: 'Pedro', valor: 30 }
                            ]}
                        />

                        <Grafico
                            titulo="Distribuição de atividades"
                            tipo="pontos"
                            dados={[
                                { x: 10, y: 20 },
                                { x: 20, y: 35 },
                                { x: 30, y: 25 },
                                { x: 40, y: 45 },
                                { x: 50, y: 30 }
                            ]}
                        />

                    </div>
                </section>

            </div>
        </main>
    );
}

export default Home;