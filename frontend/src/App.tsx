import Header from './components/header';
import Footer from './components/footer';
import Button from './components/button';

function App() {
    return (
        <>
            <Header />

            <main>
                <h1>Bem-vindo ao Hype DB</h1>
                <Button variant="primary">
                Entrar
            </Button>

            <Button variant="secondary">
                Cancelar
            </Button>

            <Button variant="outline" color='black'>
                Saiba mais
            </Button>
            <Button variant="outline" color='orange'>
                Saiba mais
            </Button>
            <Button variant="outline" color='white'>
                Saiba mais
            </Button>
            </main>

            <Footer />
        </>
    );
}

export default App;