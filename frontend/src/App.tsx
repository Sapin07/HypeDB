import { createBrowserRouter, Navigate } from 'react-router';
import AppLayout from './components/AppLayout/appLayout';
import Atividades from './pages/externos/atividades';
import MetricasExternas from './pages/externos/metricas';
import Pessoas from './pages/externos/pessoas';
import AtividadesInternas from './pages/internos/atividades';
import Cadastros from './pages/internos/cadastros';
import Membro from './pages/internos/membro';
import MetricasInternas from './pages/internos/metricas';
import Setores from './pages/internos/setores';
import Social from './pages/internos/social';

// Nova página = rota aqui + item no menu (components/layout/sidebar.tsx)
export const router = createBrowserRouter([
    {
        element: <AppLayout />,
        children: [
            { index: true, element: <Navigate to="/internos/setores" replace /> },
            { path: 'internos/setores', element: <Setores /> },
            { path: 'internos/membros/:id', element: <Membro /> },
            { path: 'internos/atividades', element: <AtividadesInternas /> },
            { path: 'internos/social', element: <Social /> },
            { path: 'internos/metricas', element: <MetricasInternas /> },
            { path: 'internos/cadastros', element: <Cadastros /> },
            { path: 'externos/pessoas', element: <Pessoas /> },
            { path: 'externos/atividades', element: <Atividades /> },
            { path: 'externos/metricas', element: <MetricasExternas /> },
            { path: '*', element: <p className="muted">Página não encontrada.</p> },
        ],
    },
]);
