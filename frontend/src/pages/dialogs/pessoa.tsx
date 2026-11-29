import FormDialog, { useCampos } from '../../components/FormDialog/formDialog';
import { useCargos, useSetores } from '../../hooks/setores';
import type { Colaborador, ColaboradorIn, Membro, MembroIn, Pessoa, PessoaIn } from '../../interfaces/pessoa';
import {
    atualizarColaborador, atualizarMembro, atualizarPessoa, criarColaborador, criarMembro, criarPessoa, tornarColaborador,
} from '../../services/pessoa';
import { hoje } from '../../utils/formato';

const PESSOA_VAZIA: PessoaIn = { nome: '' };
const pessoaIn = ({ id_pessoa: _, ...p }: Pessoa): PessoaIn => p;

function CamposPessoa({ c }: { c: ReturnType<typeof useCampos<PessoaIn>> }) {
    return (
        <>
            <label className="inteiro">Nome<input required {...c.texto('nome')} /></label>
            <label>Email<input type="email" {...c.texto('email')} /></label>
            <label>Telefone<input type="tel" {...c.texto('telefone')} /></label>
            <label>Nascimento<input type="date" {...c.texto('data_nascimento')} /></label>
            <label>Cidade<input {...c.texto('cidade')} /></label>
            <label>Instituição<input {...c.texto('instituicao')} /></label>
            <label>Escolaridade<input {...c.texto('escolaridade')} /></label>
        </>
    );
}

function CamposMembro({ c }: { c: ReturnType<typeof useCampos<MembroIn>> }) {
    return (
        <>
            <label>NUSP<input {...c.texto('nusp')} /></label>
            <label>Curso<input {...c.texto('curso_graduacao')} /></label>
            <label>Ingresso na graduação<input type="number" min={1990} max={2100} {...c.numero('ano_ingresso_graduacao')} /></label>
            <label>Formação<input {...c.texto('nivel_formacao')} placeholder="graduação, mestrado…" /></label>
            <label>Discord<input {...c.texto('discord')} /></label>
            <label>Telegram<input {...c.texto('telegram')} /></label>
            <label>Entrada no Hype<input type="date" required {...c.texto('data_entrada')} /></label>
        </>
    );
}

function CamposColaborador({ c }: { c: ReturnType<typeof useCampos<ColaboradorIn>> }) {
    return (
        <>
            <label>Vínculo<input {...c.texto('tipo_vinculo')} placeholder="professor, mentor, empresa…" /></label>
            <label>Organização<input {...c.texto('organizacao')} /></label>
            <label className="inteiro">Lattes / LinkedIn<input type="url" {...c.texto('link_lattes_linkedin')} /></label>
        </>
    );
}

const Secao = ({ children }: { children: string }) => <h3 className="inteiro form-secao">{children}</h3>;

export function NovoMembroDialog({ idSetor, onFechar, onSalvo }: { idSetor?: number; onFechar: () => void; onSalvo: () => void }) {
    const setores = useSetores();
    const cargos = useCargos();
    const pessoa = useCampos(PESSOA_VAZIA);
    const membro = useCampos<MembroIn>({ data_entrada: hoje() });
    const ocupa = useCampos<{ id_setor: number | null; id_cargo: number | null }>({ id_setor: idSetor ?? null, id_cargo: null });
    const idCargo = ocupa.valores.id_cargo ?? cargos.data?.find((c) => c.nome === 'Membro')?.id_cargo ?? null;

    return (
        <FormDialog
            titulo="Novo membro"
            largo
            onFechar={onFechar}
            onSalvar={async () => {
                await criarMembro(pessoa.valores, membro.valores, { id_setor: ocupa.valores.id_setor!, id_cargo: idCargo! });
                onSalvo();
            }}
        >
            <Secao>Pessoa</Secao>
            <CamposPessoa c={pessoa} />
            <Secao>Membro</Secao>
            <CamposMembro c={membro} />
            <label>
                Setor
                <select required {...ocupa.numero('id_setor')}>
                    <option value="">Escolha…</option>
                    {setores.data?.map((s) => <option key={s.id_setor} value={s.id_setor}>{s.nome}</option>)}
                </select>
            </label>
            <label>
                Cargo
                <select required value={idCargo ?? ''} onChange={(e) => ocupa.set('id_cargo', Number(e.target.value))}>
                    {cargos.data?.map((c) => <option key={c.id_cargo} value={c.id_cargo}>{c.nome}</option>)}
                </select>
            </label>
        </FormDialog>
    );
}

export function EditarMembroDialog({ pessoa: p, membro: m, onFechar, onSalvo }: {
    pessoa: Pessoa; membro: Membro; onFechar: () => void; onSalvo: () => void;
}) {
    const pessoa = useCampos(pessoaIn(p));
    const { id_pessoa: _, ...mIn } = m;
    const membro = useCampos<MembroIn>(mIn);
    return (
        <FormDialog
            titulo="Editar membro"
            largo
            onFechar={onFechar}
            onSalvar={async () => {
                await atualizarPessoa(p.id_pessoa, pessoa.valores);
                await atualizarMembro(p.id_pessoa, membro.valores);
                onSalvo();
            }}
        >
            <Secao>Pessoa</Secao>
            <CamposPessoa c={pessoa} />
            <Secao>Membro</Secao>
            <CamposMembro c={membro} />
        </FormDialog>
    );
}

export function PessoaDialog({ pessoa: p, colaborador: col, novoColaborador, onFechar, onSalvo }: {
    pessoa?: Pessoa; colaborador?: Colaborador; novoColaborador?: boolean; onFechar: () => void; onSalvo: () => void;
}) {
    const pessoa = useCampos(p ? pessoaIn(p) : PESSOA_VAZIA);
    const colab = useCampos<ColaboradorIn>(col ?? {});
    const comColaborador = !!col || novoColaborador;
    return (
        <FormDialog
            titulo={p ? `Editar ${p.nome}` : novoColaborador ? 'Novo colaborador' : 'Nova pessoa'}
            largo
            onFechar={onFechar}
            onSalvar={async () => {
                if (!p && novoColaborador) await criarColaborador(pessoa.valores, colab.valores);
                else if (!p) await criarPessoa(pessoa.valores);
                else {
                    await atualizarPessoa(p.id_pessoa, pessoa.valores);
                    if (col) await atualizarColaborador(p.id_pessoa, colab.valores);
                }
                onSalvo();
            }}
        >
            <CamposPessoa c={pessoa} />
            {comColaborador && <><Secao>Colaborador</Secao><CamposColaborador c={colab} /></>}
        </FormDialog>
    );
}

export function TornarColaboradorDialog({ pessoa, onFechar, onSalvo }: { pessoa: Pessoa; onFechar: () => void; onSalvo: () => void }) {
    const colab = useCampos<ColaboradorIn>({});
    return (
        <FormDialog
            titulo={`Tornar ${pessoa.nome} colaborador`}
            rotulo="Tornar colaborador"
            onFechar={onFechar}
            onSalvar={async () => { await tornarColaborador(pessoa.id_pessoa, colab.valores); onSalvo(); }}
        >
            <CamposColaborador c={colab} />
        </FormDialog>
    );
}
