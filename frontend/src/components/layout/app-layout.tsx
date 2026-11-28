import { Outlet } from 'react-router';
import Sidebar from './sidebar';
import './app-layout.css';

function AppLayout() {
    return (
        <div className="app-layout">
            <Sidebar />
            <main className="app-conteudo">
                <Outlet />
            </main>
        </div>
    );
}

export default AppLayout;
