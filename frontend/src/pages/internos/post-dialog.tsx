import { X } from 'lucide-react';
import { useState } from 'react';
import Button from '../../components/Button/button';
import Dialog from '../../components/Dialog/dialog';
import { useAtividades } from '../../hooks/atividades';
import { useAtividadesPost } from '../../hooks/posts';
import type { Post, PostIn } from '../../interfaces/posts';
import { atualizarPost, criarPost, desvincularAtividadePost, vincularAtividadePost } from '../../services/posts';

interface PostDialogProps {
    post: Post | 'novo' | undefined; // undefined = fechado
    redes: string[];
    onFechar: () => void;
    onSalvo: () => void;
}

function PostDialog({ post, redes, onFechar, onSalvo }: PostDialogProps) {
    return (
        <Dialog aberto={!!post} onFechar={onFechar} titulo={post === 'novo' ? 'Novo post' : 'Editar post'} largo>
            {/* key remonta o formulário com os dados do post aberto */}
            {post && <Formulario key={post === 'novo' ? 'novo' : post.id_post} post={post} redes={redes} onFechar={onFechar} onSalvo={onSalvo} />}
        </Dialog>
    );
}

const VAZIO: PostIn = { rede: '', url: '', data_publicacao: '', visualizacoes: 0, curtidas: 0, comentarios: 0, compartilhamentos: 0 };
const NUMEROS = [
    ['visualizacoes', 'Visualizações'],
    ['curtidas', 'Curtidas'],
    ['comentarios', 'Comentários'],
    ['compartilhamentos', 'Compartilhamentos'],
] as const;

function Formulario({ post, redes, onFechar, onSalvo }: { post: Post | 'novo'; redes: string[]; onFechar: () => void; onSalvo: () => void }) {
    const [form, setForm] = useState<PostIn>(post === 'novo' ? VAZIO : post);
    const [erro, setErro] = useState<string>();
    const [salvando, setSalvando] = useState(false);
    const set = (campo: keyof PostIn, valor: string | number) => setForm((f) => ({ ...f, [campo]: valor }));

    const salvar = async (e: React.FormEvent) => {
        e.preventDefault();
        setSalvando(true);
        setErro(undefined);
        const corpo: PostIn = { ...form, url: form.url || null, data_publicacao: form.data_publicacao || null };
        try {
            if (post === 'novo') await criarPost(corpo);
            else await atualizarPost(post.id_post, corpo);
            onSalvo();
        } catch (err) {
            setErro((err as Error).message);
        } finally {
            setSalvando(false);
        }
    };

    return (
        <>
            <form className="form" onSubmit={salvar}>
                <label>
                    Rede
                    <input required list="redes" value={form.rede} onChange={(e) => set('rede', e.target.value)} />
                    <datalist id="redes">{redes.map((r) => <option key={r} value={r} />)}</datalist>
                </label>
                <label>
                    Publicado em
                    <input type="date" value={form.data_publicacao ?? ''} onChange={(e) => set('data_publicacao', e.target.value)} />
                </label>
                <label className="inteiro">
                    Link
                    <input type="url" placeholder="https://" value={form.url ?? ''} onChange={(e) => set('url', e.target.value)} />
                </label>
                {NUMEROS.map(([campo, rotulo]) => (
                    <label key={campo}>
                        {rotulo}
                        <input type="number" min={0} required value={form[campo] ?? 0} onChange={(e) => set(campo, Number(e.target.value))} />
                    </label>
                ))}
                {erro && <p className="erro-texto inteiro">{erro}</p>}
                <div className="inteiro form-acoes">
                    <Button variant="secondary" onClick={onFechar}>Cancelar</Button>
                    <Button type="submit" disabled={salvando}>{post === 'novo' ? 'Criar' : 'Salvar'}</Button>
                </div>
            </form>
            {post !== 'novo' && <Vinculos idPost={post.id_post} />}
        </>
    );
}

function Vinculos({ idPost }: { idPost: number }) {
    const vinculos = useAtividadesPost(idPost);
    const atividades = useAtividades({ limit: 1000 });
    const [escolha, setEscolha] = useState('');
    const [erro, setErro] = useState<string>();

    const nome = (id: number) => atividades.data?.find((a) => a.id_atividade === id)?.nome ?? `#${id}`;
    const rotulo = (id: number) => `${nome(id)} (#${id})`;
    const escolhida = atividades.data?.find((a) => rotulo(a.id_atividade) === escolha);

    const executar = async (acao: () => Promise<unknown>) => {
        setErro(undefined);
        try {
            await acao();
            setEscolha('');
            vinculos.reload();
        } catch (e) {
            setErro((e as Error).message);
        }
    };

    return (
        <div className="vinculos">
            <h2>Atividades divulgadas</h2>
            <div className="pilulas">
                {vinculos.data?.map((v) => (
                    <span key={v.id_atividade} className="pilula">
                        {nome(v.id_atividade)}{' '}
                        <button
                            type="button"
                            className="pilula-remover"
                            aria-label={`Desvincular ${nome(v.id_atividade)}`}
                            onClick={() => executar(() => desvincularAtividadePost(idPost, v.id_atividade))}
                        ><X size={12} /></button>
                    </span>
                ))}
                {vinculos.data?.length === 0 && <span className="muted">Nenhuma atividade vinculada.</span>}
            </div>
            <div className="filtros vinculos-add">
                <label>
                    Vincular atividade
                    <input list="atividades-post" placeholder="Digite o nome" value={escolha} onChange={(e) => setEscolha(e.target.value)} />
                    <datalist id="atividades-post">
                        {atividades.data?.map((a) => <option key={a.id_atividade} value={rotulo(a.id_atividade)} />)}
                    </datalist>
                </label>
                <Button
                    variant="secondary"
                    disabled={!escolhida}
                    onClick={() => escolhida && executar(() => vincularAtividadePost(idPost, escolhida.id_atividade))}
                >Vincular</Button>
            </div>
            {erro && <p className="erro-texto">{erro}</p>}
        </div>
    );
}

export default PostDialog;
