import FormDialog, { useCampos } from '../../components/FormDialog/formDialog';
import { useAreas, useExpertises } from '../../hooks/pessoa';
import type { Cargo, Ocupa, Setor } from '../../interfaces/setores';
import { adicionarExpertisePessoa, desligarMembro } from '../../services/pessoa';
import { criarOcupa, encerrarOcupa, transferirOcupa } from '../../services/setores';
import { data, hoje } from '../../utils/formato';

type Base = { onFechar: () => void; onSalvo: () => void };
type Nomes = { setores: Setor[]; cargos: Cargo[] };

const OpcoesSetor = ({ setores }: { setores: Setor[] }) => <>{setores.map((s) => <option key={s.id_setor} value={s.id_setor}>{s.nome}</option>)}</>;
const OpcoesCargo = ({ cargos }: { cargos: Cargo[] }) => <>{cargos.map((c) => <option key={c.id_cargo} value={c.id_cargo}>{c.nome}</option>)}</>;
const rotulo = (o: Ocupa, { setores, cargos }: Nomes) =>
    `${setores.find((s) => s.id_setor === o.id_setor)?.nome} · ${cargos.find((c) => c.id_cargo === o.id_cargo)?.nome}`;

export function NovoCargoDialog({ idMembro, setores, cargos, onFechar, onSalvo }: Base & Nomes & { idMembro: number }) {
    const c = useCampos<{ id_setor: number | null; id_cargo: number | null; data_inicio: string }>({ id_setor: null, id_cargo: null, data_inicio: hoje() });
    return (
        <FormDialog
            titulo="Novo cargo"
            onFechar={onFechar}
            onSalvar={async () => {
                await criarOcupa({ id_membro: idMembro, id_setor: c.valores.id_setor!, id_cargo: c.valores.id_cargo!, data_inicio: c.valores.data_inicio });
                onSalvo();
            }}
        >
            <p className="inteiro muted">Soma um cargo aos atuais. Para trocar de setor ou cargo, use Transferir.</p>
            <label>Setor<select required {...c.numero('id_setor')}><option value="">Escolha…</option><OpcoesSetor setores={setores} /></select></label>
            <label>Cargo<select required {...c.numero('id_cargo')}><option value="">Escolha…</option><OpcoesCargo cargos={cargos} /></select></label>
            <label className="inteiro">Início<input type="date" required {...c.texto('data_inicio')} /></label>
        </FormDialog>
    );
}

export function TransferirDialog({ atual, setores, cargos, onFechar, onSalvo }: Base & Nomes & { atual: Ocupa }) {
    const c = useCampos({ id_setor: atual.id_setor, id_cargo: atual.id_cargo, data: hoje() });
    const igual = c.valores.id_setor === atual.id_setor && c.valores.id_cargo === atual.id_cargo;
    return (
        <FormDialog
            titulo="Transferir de setor ou cargo"
            rotulo="Transferir"
            desabilitado={igual}
            onFechar={onFechar}
            onSalvar={async () => { await transferirOcupa(atual, c.valores); onSalvo(); }}
        >
            <p className="inteiro muted">
                Atual: <strong>{rotulo(atual, { setores, cargos })}</strong> desde {data(atual.data_inicio)}.
                O cargo atual termina na véspera da data da transferência.
            </p>
            <label>Novo setor<select {...c.numero('id_setor')}><OpcoesSetor setores={setores} /></select></label>
            <label>Cargo<select {...c.numero('id_cargo')}><OpcoesCargo cargos={cargos} /></select></label>
            <label className="inteiro">A partir de<input type="date" required min={atual.data_inicio} {...c.texto('data')} /></label>
        </FormDialog>
    );
}

export function EncerrarCargoDialog({ atual, setores, cargos, onFechar, onSalvo }: Base & Nomes & { atual: Ocupa }) {
    const c = useCampos({ data_fim: hoje() });
    return (
        <FormDialog
            titulo="Encerrar cargo"
            rotulo="Encerrar"
            perigo
            onFechar={onFechar}
            onSalvar={async () => { await encerrarOcupa(atual, c.valores.data_fim); onSalvo(); }}
        >
            <p className="inteiro muted"><strong>{rotulo(atual, { setores, cargos })}</strong> desde {data(atual.data_inicio)}.</p>
            <label className="inteiro">Último dia<input type="date" required min={atual.data_inicio} {...c.texto('data_fim')} /></label>
        </FormDialog>
    );
}

export function ExpertiseDialog({ idPessoa, jaTem, onFechar, onSalvo }: Base & { idPessoa: number; jaTem: number[] }) {
    const areas = useAreas();
    const expertises = useExpertises();
    const c = useCampos<{ id_area: number | null; id_expertise: number | null; nivel: number | null }>({ id_area: null, id_expertise: null, nivel: null });
    const opcoes = expertises.data?.filter((e) => e.id_area === c.valores.id_area && !jaTem.includes(e.id_expertise));
    return (
        <FormDialog
            titulo="Adicionar expertise"
            onFechar={onFechar}
            onSalvar={async () => { await adicionarExpertisePessoa(idPessoa, c.valores.id_expertise!, { nivel: c.valores.nivel }); onSalvo(); }}
        >
            <label>
                Área
                <select required {...c.numero('id_area')}>
                    <option value="">Escolha…</option>
                    {areas.data?.map((a) => <option key={a.id_area} value={a.id_area}>{a.nome}</option>)}
                </select>
            </label>
            <label>
                Expertise
                <select required {...c.numero('id_expertise')}>
                    <option value="">Escolha…</option>
                    {opcoes?.map((e) => <option key={e.id_expertise} value={e.id_expertise}>{e.nome}</option>)}
                </select>
            </label>
            <label>Nível (1 a 5)<input type="number" min={1} max={5} {...c.numero('nivel')} /></label>
        </FormDialog>
    );
}

export function DesligarDialog({ idPessoa, onFechar, onSalvo }: Base & { idPessoa: number }) {
    const c = useCampos<{ data_saida: string; motivo: string | null }>({ data_saida: hoje(), motivo: null });
    return (
        <FormDialog
            titulo="Desligar membro"
            rotulo="Desligar"
            perigo
            onFechar={onFechar}
            onSalvar={async () => { await desligarMembro(idPessoa, c.valores.data_saida, c.valores.motivo ?? undefined); onSalvo(); }}
        >
            <p className="inteiro muted">O membro vira ex-membro e os cargos em aberto terminam na data de saída.</p>
            <label className="inteiro">Data de saída<input type="date" required {...c.texto('data_saida')} /></label>
            <label className="inteiro">Motivo<textarea rows={3} {...c.texto('motivo')} /></label>
        </FormDialog>
    );
}
