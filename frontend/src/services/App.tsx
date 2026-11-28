import Header from '../components/Header/header';
import Footer from '../components/Footer/footer';

import { BrowserRouter, Routes, Route } from 'react-router-dom';

import Login from '../pages/Login';
import Home from '../pages/Home';

function App() {
    return (
    <BrowserRouter>
        <Header />

            <Routes>
                <Route path="/" element={<Home />} />
                <Route path="/login" element={<Login />} />

            </Routes>

        <Footer />
    </BrowserRouter>
    );

}

export default App;