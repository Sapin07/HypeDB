import { NavLink } from 'react-router-dom';
import './sideBar.css';

interface SidebarProps {
    links: {
        nome: string;
        caminho: string;
    }[];
}

function Sidebar({ links }: SidebarProps) {
    return (
        <aside className="sidebar">

            <h2 className="sidebar-title">
                HYPE DB
            </h2>

            <nav className="sidebar-nav">

                {links.map((link) => (
                    <NavLink
                        key={link.caminho}
                        to={link.caminho}
                        className={({ isActive }) =>
                            isActive
                                ? 'sidebar-link active'
                                : 'sidebar-link'
                        }
                    >
                        {link.nome}
                    </NavLink>
                ))}

            </nav>

        </aside>
    );
}

export default Sidebar;