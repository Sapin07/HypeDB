import { useState } from 'react';
import FormDialog, { useCampos } from '../../components/FormDialog/formDialog';
import { useAtividadesExtensao, useChamadasAe } from '../../hooks/atividades';
import { usePapeis } from '../../hooks/participacoes';
import { usePessoas } from '../../hooks/pessoa';
import { useRequisitos } from '../../hooks/requisitos';
import { useSetores } from '../../hooks/setores';
import type { AtividadeDetalhe, AtividadeIn, SubtipoAtividade, TipoProjeto } from '../../interfaces/atividades';
import type { ParticipacaoIn, ParticipanteAtividade, StatusParticipacao } from '../../interfaces/participacoes';
import { atualizarAtividade, criarAtividade } from '../../services/atividades';
import { criarFeedback } from '../../services/feedbacks';
import { atualizarParticipacao, criarParticipacao } from '../../services/participacoes';
import { adicionarRequisitoAtividade } from '../../services/requisitos';
import { hoje } from '../../utils/formato';

type Base = { onFechar: () => void; onSalvo: () => void };

const SUBTIPOS: [SubtipoAtividade, string][] = [
    ['PROJETO', 'Projeto'],
    ['REUNIAO', 'Reunião'],
    ['ATIVIDADE_SETOR', 'Atividade de setor'],
    ['EVENTO', 'Evento'],
    ['OFERECIMENTO_AEX', 'Oferecimento de AEX'],
];
const TIPOS_PROJETO: TipoProjeto[] = ['artigo', 'documentacao', 'pratico', 'evento'];

type Campos = Record<string, string | number | boolean | null | TipoProjeto[]> & { subtipo: SubtipoAtividade };
const CAMPOS_DO_SUBTIPO: Record<SubtipoAtividade, string[]> = {
    EVENTO: ['tipo_evento', 'capacidade'],
    REUNIAO: ['pauta', 'link_ata', 'id_setor'],
    ATIVIDADE_SETOR: ['tipo', 'id_setor'],
    PROJETO: ['min_membros', 'max_membros', 'id_chamada', 'tipo'],
    OFERECIMENTO_AEX: ['id_ae', 'periodo', 'vagas', 'carga_horaria'],
};
const BASE = ['nome', 'descricao', 'data_inicio', 'data_fim', 'status'];

export function AtividadeDialog({ atividade, subtipoInicial, onFechar, onSalvo }: Base & {
    atividade?: AtividadeDetalhe; subtipoInicial?: SubtipoAtividade;
}) {
    const setores = useSetores();
    const aexs = useAtividadesExtensao();
    const chamadas = useChamadasAe();
    const c = useCampos<Campos>((atividade as unknown as Campos) ?? {
        subtipo: subtipoInicial ?? 'PROJETO', nome: '', data_inicio: hoje(), status: 'planejada', tipo: [],
    });
    const st = c.valores.subtipo;
    const tiposProjeto = Array.isArray(c.valores.tipo) ? c.valores.tipo : [];

    const salvar = async () => {
        const corpo = Object.fromEntries(
            [...BASE, ...CAMPOS_DO_SUBTIPO[st]].map((k) => [k, c.valores[k] ?? null]),
        );
        if (st === 'PROJETO') corpo.tipo = tiposProjeto;
        const body = { ...corpo, subtipo: st } as unknown as AtividadeIn;
        if (atividade) await atualizarAtividade(atividade.id_atividade, body);
        else await criarAtividade(body);
        onSalvo();
    };

    const selectSetor = (obrigatorio: boolean) => (
        <label>
            Setor
            <select required={obrigatorio} {...c.numero('id_setor')}>
                <option value="">{obrigatorio ? 'Escolha…' : 'Reunião geral (todos)'}</option>
                {setores.data?.map((s) => <option key={s.id_setor} value={s.id_setor}>{s.nome}</option>)}
            </select>
        </label>
    );

    return (
        <FormDialog titulo={atividade ? `Editar ${atividade.nome}` : 'Nova atividade'} largo onFechar={onFechar} onSalvar={salvar}>
            <label>
                Tipo
                <select
                    disabled={!!atividade}
                    value={st}
                    onChange={(e) => { c.set('subtipo', e.target.value as SubtipoAtividade); c.set('tipo', e.target.value === 'PROJETO' ? [] : null); }}
                >
                    {SUBTIPOS.map(([v, r]) => <option key={v} value={v}>{r}</option>)}
                </select>
            </label>
            <label>
                Status
                <select {...c.texto('status')}>
                    <option value="planejada">planejada</option>
                    <option value="em_andamento">em andamento</option>
                    <option value="concluida">concluída</option>
                    <option value="cancelada">cancelada</option>
                </select>
            </label>
            <label className="inteiro">Nome<input required {...c.texto('nome')} /></label>
            <label className="inteiro">Descrição<textarea rows={2} {...c.texto('descricao')} /></label>
            <label>Início<input type="date" required {...c.texto('data_inicio')} /></label>
            <label>Fim<input type="date" min={String(c.valores.data_inicio ?? '')} {...c.texto('data_fim')} /></label>

            {st === 'EVENTO' && <>
                <label>Tipo de evento<input {...c.texto('tipo_evento')} placeholder="palestra, workshop…" /></label>
                <label>Capacidade<input type="number" min={1} {...c.numero('capacidade')} /></label>
            </>}
            {st === 'REUNIAO' && <>
                {selectSetor(false)}
                <label>Ata (link)<input type="url" {...c.texto('link_ata')} /></label>
                <label className="inteiro">Pauta<textarea rows={2} {...c.texto('pauta')} /></label>
            </>}
            {st === 'ATIVIDADE_SETOR' && <>
                {selectSetor(true)}
                <label>Tipo<input {...c.texto('tipo')} placeholder="capacitação, planejamento…" /></label>
            </>}
            {st === 'PROJETO' && <>
                <label>Mín. de membros<input type="number" min={1} {...c.numero('min_membros')} /></label>
                <label>Máx. de membros<input type="number" min={1} {...c.numero('max_membros')} /></label>
                <label>
                    Chamada
                    <select {...c.numero('id_chamada')}>
                        <option value="">Sem chamada</option>
                        {chamadas.data?.map((ch) => <option key={ch.id_chamada} value={ch.id_chamada}>{ch.periodo}</option>)}
                    </select>
                </label>
                <fieldset className="checks">
                    <legend>Tipo do projeto</legend>
                    {TIPOS_PROJETO.map((t) => (
                        <label key={t}>
                            <input
                                type="checkbox"
                                checked={tiposProjeto.includes(t)}
                                onChange={(e) => c.set('tipo', e.target.checked ? [...tiposProjeto, t] : tiposProjeto.filter((x) => x !== t))}
                            />
                            {t}
                        </label>
                    ))}
                </fieldset>
            </>}
            {st === 'OFERECIMENTO_AEX' && <>
                <label>
                    AEX
                    <select required {...c.numero('id_ae')}>
                        <option value="">Escolha…</option>
                        {aexs.data?.map((a) => <option key={a.id_ae} value={a.id_ae}>{a.nome}</option>)}
                    </select>
                </label>
                <label>Período<input {...c.texto('periodo')} placeholder="2026.2" /></label>
                <label>Vagas<input type="number" min={1} {...c.numero('vagas')} /></label>
                <label>Carga horária (h)<input type="number" min={1} step="0.5" {...c.numero('carga_horaria')} /></label>
            </>}
        </FormDialog>
    );
}

export function EscolherPessoa({ valor, onChange }: { valor: number | null; onChange: (id: number | null) => void }) {
    const [busca, setBusca] = useState('');
    const pessoas = usePessoas({ q: busca.trim() || undefined, limit: 30 });
    return (
        <>
            <label>Buscar pessoa<input type="search" placeholder="Nome ou email" value={busca} onChange={(e) => setBusca(e.target.value)} /></label>
            <label>
                Pessoa
                <select required value={valor ?? ''} onChange={(e) => onChange(e.target.value ? Number(e.target.value) : null)}>
                    <option value="">{pessoas.loading ? 'Carregando…' : `Escolha (${pessoas.data?.length ?? 0})`}</option>
                    {pessoas.data?.map((p) => <option key={p.id_pessoa} value={p.id_pessoa}>{p.nome}{p.email ? ` · ${p.email}` : ''}</option>)}
                </select>
            </label>
        </>
    );
}

const STATUS_PARTICIPACAO: StatusParticipacao[] = ['inscrito', 'confirmado', 'concluido', 'desistente', 'cancelado'];

export function ParticipacaoDialog({ idAtividade, participante, onFechar, onSalvo }: Base & {
    idAtividade: number; participante?: ParticipanteAtividade;
}) {
    const papeis = usePapeis();
    const c = useCampos<Omit<ParticipacaoIn, 'id_pessoa' | 'id_papel'> & { id_pessoa: number | null; id_papel: number | null }>(
        participante
            ? { ...participante, id_atividade: idAtividade }
            : { id_pessoa: null, id_papel: null, id_atividade: idAtividade, data_inscricao: hoje(), status: 'inscrito' },
    );
    return (
        <FormDialog
            titulo={participante ? `Inscrição de ${participante.nome}` : 'Inscrever pessoa'}
            onFechar={onFechar}
            onSalvar={async () => {
                const body = { ...c.valores, id_pessoa: c.valores.id_pessoa!, id_papel: c.valores.id_papel! };
                if (participante) await atualizarParticipacao(participante.id_participacao, body);
                else await criarParticipacao(body);
                onSalvo();
            }}
        >
            {!participante && <EscolherPessoa valor={c.valores.id_pessoa} onChange={(id) => c.set('id_pessoa', id)} />}
            <label>
                Papel
                <select required {...c.numero('id_papel')}>
                    <option value="">Escolha…</option>
                    {papeis.data?.map((p) => <option key={p.id_papel} value={p.id_papel}>{p.nome}</option>)}
                </select>
            </label>
            <label>
                Situação
                <select {...c.texto('status')}>
                    {STATUS_PARTICIPACAO.map((s) => <option key={s} value={s}>{s}</option>)}
                </select>
            </label>
            <label>Inscrição em<input type="date" required {...c.texto('data_inscricao')} /></label>
            <label>Horas<input type="number" min={0} step="0.5" {...c.numero('horas')} /></label>
            <label>Frequência (%)<input type="number" min={0} max={100} {...c.numero('frequencia')} /></label>
            <fieldset className="checks">
                <legend>Resultado</legend>
                <label><input type="checkbox" {...c.marcado('presente')} />presente</label>
                <label><input type="checkbox" {...c.marcado('concluiu')} />concluiu</label>
            </fieldset>
        </FormDialog>
    );
}

export function RequisitoAtividadeDialog({ idAtividade, jaTem, onFechar, onSalvo }: Base & { idAtividade: number; jaTem: number[] }) {
    const requisitos = useRequisitos();
    const c = useCampos<{ id_requisito: number | null; nivel: number | null; obrigatorio: boolean }>({ id_requisito: null, nivel: null, obrigatorio: false });
    return (
        <FormDialog
            titulo="Adicionar requisito"
            onFechar={onFechar}
            onSalvar={async () => {
                await adicionarRequisitoAtividade(idAtividade, c.valores.id_requisito!, { nivel: c.valores.nivel, obrigatorio: c.valores.obrigatorio });
                onSalvo();
            }}
        >
            <label className="inteiro">
                Requisito
                <select required {...c.numero('id_requisito')}>
                    <option value="">Escolha…</option>
                    {requisitos.data?.filter((r) => !jaTem.includes(r.id_requisito)).map((r) => (
                        <option key={r.id_requisito} value={r.id_requisito}>{r.nome}</option>
                    ))}
                </select>
            </label>
            <label>Nível (1 a 5)<input type="number" min={1} max={5} {...c.numero('nivel')} /></label>
            <label className="check"><input type="checkbox" {...c.marcado('obrigatorio')} />obrigatório</label>
        </FormDialog>
    );
}

export function FeedbackDialog({ idAtividade, onFechar, onSalvo }: Base & { idAtividade: number }) {
    const c = useCampos<{ data: string; nota: number | null; comentario: string | null; origem: string | null }>({
        data: hoje(), nota: null, comentario: null, origem: 'formulario',
    });
    return (
        <FormDialog
            titulo="Registrar feedback"
            onFechar={onFechar}
            onSalvar={async () => { await criarFeedback({ ...c.valores, id_atividade: idAtividade }); onSalvo(); }}
        >
            <label>Data<input type="date" required {...c.texto('data')} /></label>
            <label>Nota (0 a 10)<input type="number" min={0} max={10} {...c.numero('nota')} /></label>
            <label className="inteiro">
                Origem
                <select {...c.texto('origem')}>
                    <option value="formulario">formulário</option>
                    <option value="email">email</option>
                    <option value="presencial">presencial</option>
                </select>
            </label>
            <label className="inteiro">Comentário<textarea rows={3} {...c.texto('comentario')} /></label>
        </FormDialog>
    );
}
