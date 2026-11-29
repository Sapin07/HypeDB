import { Building, CalendarDays, ChartColumn, ChartNoAxesCombined, Database, Globe, Users, type LucideIcon } from 'lucide-react';
import { NavLink, useLocation } from 'react-router';
import logoHype from '../../assets/logo_original_com_fundo.png';
import './sideBar.css';

const SECOES: { titulo: string; itens: { para: string; rotulo: string; icone: LucideIcon; tambem?: string }[] }[] = [
    {
        titulo: 'Internos',
        itens: [
            { para: '/internos/setores', rotulo: 'Setores', icone: Building, tambem: '/internos/membros' },
            { para: '/internos/atividades', rotulo: 'Atividades', icone: CalendarDays },
            { para: '/internos/social', rotulo: 'Social', icone: ChartColumn },
            { para: '/internos/metricas', rotulo: 'Métricas', icone: ChartNoAxesCombined },
            { para: '/internos/cadastros', rotulo: 'Cadastros', icone: Database },
        ],
    },
    {
        titulo: 'Externos',
        itens: [
            { para: '/externos/pessoas', rotulo: 'Pessoas', icone: Users },
            { para: '/externos/atividades', rotulo: 'Atividades abertas', icone: Globe },
            { para: '/externos/metricas', rotulo: 'Métricas', icone: ChartNoAxesCombined },
        ],
    },
];

function Sidebar() {
    const { pathname } = useLocation();
    return (
        <aside className="sidebar">
            <NavLink to="/" className="sidebar-marca">
                <img className="sidebar-logo" src={logoHype} alt="" width={36} height={36} />
                <span>
                    <span className="sidebar-nome">HYPE</span>
                    <span className="sidebar-sub">painel administrativo</span>
                </span>
            </NavLink>

            <nav>
                {SECOES.map((s) => (
                    <div key={s.titulo} className="sidebar-secao">
                        <span className="sidebar-secao-titulo">{s.titulo}</span>
                        {s.itens.map((i) => (
                            <NavLink
                                key={i.para}
                                to={i.para}
                                className={({ isActive }) =>
                                    `sidebar-link ${isActive || (i.tambem && pathname.startsWith(i.tambem)) ? 'active' : ''}`}
                            >
                                <i.icone aria-hidden size={18} strokeWidth={1.8} />
                                {i.rotulo}
                            </NavLink>
                        ))}
                    </div>
                ))}
            </nav>
        </aside>
    );
}

export default Sidebar;
