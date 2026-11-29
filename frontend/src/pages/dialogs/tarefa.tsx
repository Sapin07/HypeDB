import FormDialog, { useCampos } from '../../components/FormDialog/formDialog';
import type { StatusTarefa, Tarefa, TarefaIn } from '../../interfaces/tarefas';
import { atualizarTarefa, criarTarefa } from '../../services/tarefas';

type Opcao = { id: number; nome: string };

export function TarefaDialog({ tarefa, idAtividade, idMembro, projetos, membros, onFechar, onSalvo }: {
    tarefa?: Tarefa;
    idAtividade?: number;
    idMembro?: number;
    projetos?: Opcao[];
    membros?: Opcao[];
    onFechar: () => void;
    onSalvo: () => void;
}) {
    const c = useCampos<Omit<TarefaIn, 'id_atividade'> & { id_atividade: number | null }>(
        tarefa ?? { titulo: '', id_atividade: idAtividade ?? null, id_membro: idMembro ?? null, status: 'a_fazer' },
    );
    const concluida = c.valores.status === 'concluida';

    return (
        <FormDialog
            titulo={tarefa ? 'Editar tarefa' : 'Nova tarefa'}
            onFechar={onFechar}
            onSalvar={async () => {
                // data_conclusao acompanha o status (CHECK do banco)
                const corpo = { ...c.valores, id_atividade: c.valores.id_atividade!, data_conclusao: concluida ? c.valores.data_conclusao : null };
                if (tarefa) await atualizarTarefa(tarefa.id_tarefa, corpo);
                else await criarTarefa(corpo);
                onSalvo();
            }}
        >
            <label className="inteiro">Título<input required {...c.texto('titulo')} /></label>
            {projetos && (
                <label className="inteiro">
                    Projeto
                    <select required {...c.numero('id_atividade')}>
                        <option value="">Escolha…</option>
                        {projetos.map((p) => <option key={p.id} value={p.id}>{p.nome}</option>)}
                    </select>
                </label>
            )}
            {membros && (
                <label className="inteiro">
                    Responsável
                    <select {...c.numero('id_membro')}>
                        <option value="">Sem responsável</option>
                        {membros.map((m) => <option key={m.id} value={m.id}>{m.nome}</option>)}
                    </select>
                </label>
            )}
            <label>Prazo<input type="date" {...c.texto('prazo')} /></label>
            <label>
                Status
                <select required value={c.valores.status} onChange={(e) => c.set('status', e.target.value as StatusTarefa)}>
                    <option value="a_fazer">a fazer</option>
                    <option value="em_andamento">em andamento</option>
                    <option value="concluida">concluída</option>
                </select>
            </label>
            {concluida && <label>Concluída em<input type="date" required {...c.texto('data_conclusao')} /></label>}
        </FormDialog>
    );
}
