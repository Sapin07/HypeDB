import type { TooltipContentProps } from 'recharts';
import './chart-tooltip.css';

/** Tooltip dos gráficos valor em destaque, nome depois, série identificada por um traço da cor */
function ChartTooltip({ active, payload, label, formatar = String }: Partial<TooltipContentProps> & {
    formatar?: (v: number) => string;
}) {
    if (!active || !payload?.length) return null;
    return (
        <div className="chart-tooltip">
            {label != null && <div className="chart-tooltip-titulo">{label}</div>}
            {payload.map((p) => (
                <div key={String(p.dataKey ?? p.name)} className="chart-tooltip-linha">
                    <span className="chart-tooltip-chave" style={{ background: p.color ?? p.payload?.fill }} />
                    <strong>{formatar(Number(p.value))}</strong>
                    <span>{p.name}</span>
                </div>
            ))}
        </div>
    );
}

export default ChartTooltip;
