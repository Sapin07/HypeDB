import { useState } from 'react';
import FormDialog, { useCampos } from '../../../components/FormDialog/formDialog';
import Table from '../../../components/Table/table';
import { usePapeis } from '../../../hooks/participacoes';
import { useAreas, useExpertises } from '../../../hooks/pessoa';
import { useRequisitos } from '../../../hooks/requisitos';
import { useCargos, useSetores } from '../../../hooks/setores';
import type { Expertise, ExpertiseIn } from '../../../interfaces/pessoa';
import { atualizarPapel, criarPapel, removerPapel } from '../../../services/participacoes';
import {
    atualizarArea, atualizarExpertise, criarArea, criarExpertise, removerArea, removerExpertise,
} from '../../../services/pessoa';
import { atualizarRequisito, criarRequisito, removerRequisito } from '../../../services/requisitos';
import { atualizarCargo, atualizarSetor, criarCargo, criarSetor, removerCargo, removerSetor } from '../../../services/setores';
import { AcoesLinha, apagar, CadastroNome, Cabecalho } from './comum';

export function Estrutura() {
    const setores = useSetores();
    const cargos = useCargos();
    const papeis = usePapeis();
    return (
        <div className="cadastros-grid">
            <CadastroNome titulo="Setores" singular="setor" comDescricao lista={setores} chave={(s) => s.id_setor}
                criar={criarSetor} atualizar={atualizarSetor} remover={removerSetor} />
            <div>
                <CadastroNome titulo="Cargos" singular="cargo" lista={cargos} chave={(c) => c.id_cargo}
                    criar={criarCargo} atualizar={atualizarCargo} remover={removerCargo} />
                <p className="pequeno">Cargo é a posição no setor (Diretor, Supervisor, Membro).</p>
            </div>
            <div>
                <CadastroNome titulo="Papéis em atividade" singular="papel" comDescricao lista={papeis} chave={(p) => p.id_papel}
                    criar={criarPapel} atualizar={atualizarPapel} remover={removerPapel} />
                <p className="pequeno">Papel é o que a pessoa faz numa atividade (Supervisor, Organizador, Participante…).</p>
            </div>
        </div>
    );
}

export function Conhecimento() {
    const areas = useAreas();
    const requisitos = useRequisitos();
    return (
        <div className="cadastros-grid">
            <CadastroNome titulo="Áreas" singular="área" lista={areas} chave={(a) => a.id_area}
                criar={criarArea} atualizar={atualizarArea} remover={removerArea} />
            <Expertises />
            <CadastroNome titulo="Requisitos" singular="requisito" comDescricao lista={requisitos} chave={(r) => r.id_requisito}
                criar={criarRequisito} atualizar={atualizarRequisito} remover={removerRequisito} />
        </div>
    );
}

function Expertises() {
    const areas = useAreas();
    const expertises = useExpertises();
    const [aberta, setAberta] = useState<Expertise | 'nova'>();
    const area = (id: number) => areas.data?.find((a) => a.id_area === id)?.nome ?? `#${id}`;
    const linhas = expertises.data?.toSorted((a, b) => area(a.id_area).localeCompare(area(b.id_area)) || a.nome.localeCompare(b.nome));
    return (
        <section>
            <Cabecalho titulo="Expertises" rotulo="Nova expertise" onNovo={() => setAberta('nova')} />
            <Table
                colunas={[
                    { titulo: 'Expertise', render: (e) => <span className="cel-principal">{e.nome}</span> },
                    { titulo: 'Área', render: (e) => area(e.id_area) },
                    {
                        titulo: '',
                        render: (e) => (
                            <AcoesLinha
                                onEditar={() => setAberta(e)}
                                onApagar={() => apagar(`Apagar a expertise "${e.nome}"?`, () => removerExpertise(e.id_expertise), expertises.reload)}
                            />
                        ),
                    },
                ]}
                linhas={linhas}
                chave={(e) => e.id_expertise}
                loading={expertises.loading}
                error={expertises.error}
            />
            {aberta && (
                <ExpertiseDialog
                    expertise={aberta === 'nova' ? undefined : aberta}
                    areas={areas.data ?? []}
                    onFechar={() => setAberta(undefined)}
                    onSalvo={() => { setAberta(undefined); expertises.reload(); }}
                />
            )}
        </section>
    );
}

function ExpertiseDialog({ expertise, areas, onFechar, onSalvo }: {
    expertise?: Expertise; areas: { id_area: number; nome: string }[]; onFechar: () => void; onSalvo: () => void;
}) {
    const c = useCampos<Omit<ExpertiseIn, 'id_area'> & { id_area: number | null }>(expertise ?? { nome: '', id_area: null });
    return (
        <FormDialog
            titulo={expertise ? 'Editar expertise' : 'Nova expertise'}
            onFechar={onFechar}
            onSalvar={async () => {
                const body = { nome: c.valores.nome, id_area: c.valores.id_area! };
                if (expertise) await atualizarExpertise(expertise.id_expertise, body);
                else await criarExpertise(body);
                onSalvo();
            }}
        >
            <label className="inteiro">Nome<input required {...c.texto('nome')} /></label>
            <label className="inteiro">
                Área
                <select required {...c.numero('id_area')}>
                    <option value="">Escolha…</option>
                    {areas.map((a) => <option key={a.id_area} value={a.id_area}>{a.nome}</option>)}
                </select>
            </label>
        </FormDialog>
    );
}
