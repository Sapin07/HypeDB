import type { ReactNode } from 'react';
import './tabs.css';

export interface Tab {
    id: string;
    rotulo: string;
    icone?: ReactNode;
}

interface TabsProps {
    tabs: Tab[];
    valor: string;
    onChange: (id: string) => void;
}

function Tabs({ tabs, valor, onChange }: TabsProps) {
    return (
        <div className="tabs" role="tablist">
            {tabs.map((t) => (
                <button
                    key={t.id}
                    type="button"
                    role="tab"
                    aria-selected={t.id === valor}
                    className="tab"
                    onClick={() => onChange(t.id)}
                >
                    {t.icone}
                    {t.rotulo}
                </button>
            ))}
        </div>
    );
}

export default Tabs;
