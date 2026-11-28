import {
    ResponsiveContainer,
    BarChart,
    Bar,
    PieChart,
    Pie,
    ScatterChart,
    Scatter,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
    Cell
} from 'recharts';

import './graphic.css';

// Tipos de gráficos disponíveis
type TipoGrafico = 'pizza' | 'barras' | 'pontos';

// Orientação das barras
type Orientacao = 'vertical' | 'horizontal';

interface DadoGrafico {
    categoria?: string;
    valor?: number;
    x?: number;
    y?: number;
}

// Propriedades do componente
interface GraficoProps {
    titulo: string;
    tipo: TipoGrafico;
    dados: DadoGrafico[];
    orientacao?: Orientacao;
    cor?: string;
}

const CORES = [
    '#ff6814',
    '#ed7900',
    '#ff9b50',
    '#d94f00',
    '#ffbd8a'
];

function Grafico({
    titulo,
    tipo,
    dados,
    orientacao = 'vertical',
    cor = '#ff6814'
}: GraficoProps) {

    // Verifica se existem dados
    if (dados.length === 0) {
        return (
            <div className="grafico-card">
                <h3>{titulo}</h3>
                <p>Não há dados disponíveis.</p>
            </div>
        );
    }

    return (
        <div className="grafico-card">

            <h3 className="grafico-titulo">{titulo}</h3>

            <div className="grafico-area">

                <ResponsiveContainer width="100%" height="100%">

                    {/* GRÁFICO DE PIZZA */}
                    {tipo === 'pizza' && (
                        <PieChart>
                            <Pie
                                data={dados}
                                dataKey="valor"
                                nameKey="categoria"
                                cx="50%"
                                cy="50%"
                                outerRadius="75%"
                                label
                            >
                                {dados.map((_, index) => (
                                    <Cell
                                        key={index}
                                        fill={CORES[index % CORES.length]}
                                    />
                                ))}
                            </Pie>

                            <Tooltip />
                            <Legend />
                        </PieChart>
                    )}

                    {/* GRÁFICO DE BARRAS */}
                    {tipo === 'barras' && (
                        <BarChart
                            data={dados}
                            layout={
                                orientacao === 'horizontal'
                                    ? 'vertical'
                                    : 'horizontal'
                            }
                        >
                            <CartesianGrid strokeDasharray="3 3" />

                            {orientacao === 'vertical' ? (
                                <>
                                    <XAxis dataKey="categoria" />
                                    <YAxis />
                                </>
                            ) : (
                                <>
                                    <XAxis type="number" />
                                    <YAxis
                                        type="category"
                                        dataKey="categoria"
                                        width="auto"
                                    />
                                </>
                            )}

                            <Tooltip />
                            <Legend />

                            <Bar
                                dataKey="valor"
                                name="Quantidade"
                                fill={cor}
                                radius={[5, 5, 0, 0]}
                            />
                        </BarChart>
                    )}

                    {/* GRÁFICO DE PONTOS */}
                    {tipo === 'pontos' && (
                        <ScatterChart>
                            <CartesianGrid />

                            <XAxis
                                type="number"
                                dataKey="x"
                                name="Eixo X"
                            />

                            <YAxis
                                type="number"
                                dataKey="y"
                                name="Eixo Y"
                            />

                            <Tooltip cursor={{ strokeDasharray: '3 3' }} />

                            <Scatter
                                name="Dados"
                                data={dados}
                                fill={cor}
                            />
                        </ScatterChart>
                    )}

                </ResponsiveContainer>

            </div>

        </div>
    );
}

export default Grafico;