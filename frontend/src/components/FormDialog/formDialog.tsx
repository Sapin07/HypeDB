import { useId, useState, type ChangeEvent, type ReactNode } from 'react';
import Button from '../Button/button';
import Dialog from '../Dialog/dialog';

interface FormDialogProps {
    titulo: ReactNode;
    onFechar: () => void;
    onSalvar: () => Promise<void>;
    rotulo?: string;
    perigo?: boolean;
    desabilitado?: boolean;
    largo?: boolean;
    children: ReactNode;
}

function FormDialog({ titulo, onFechar, onSalvar, rotulo = 'Salvar', perigo, desabilitado, largo, children }: FormDialogProps) {
    const id = useId();
    const [erro, setErro] = useState<string>();
    const [salvando, setSalvando] = useState(false);

    const enviar = async (e: React.FormEvent) => {
        e.preventDefault();
        setSalvando(true);
        setErro(undefined);
        try {
            await onSalvar();
        } catch (err) {
            setErro((err as Error).message);
            setSalvando(false);
        }
    };

    return (
        <Dialog
            aberto
            onFechar={onFechar}
            titulo={titulo}
            largo={largo}
            acoes={<>
                <Button variant="secondary" onClick={onFechar}>Cancelar</Button>
                <Button type="submit" form={id} color={perigo ? 'red' : 'orange'} disabled={salvando || desabilitado}>{rotulo}</Button>
            </>}
        >
            <form id={id} className="form" onSubmit={enviar}>
                {children}
                {erro && <p className="erro-texto inteiro">{erro}</p>}
            </form>
        </Dialog>
    );
}

type Evento = ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>;

export function useCampos<T extends object>(inicial: T) {
    const [valores, setValores] = useState(inicial);
    const set = <K extends keyof T>(k: K, v: T[K]) => setValores((f) => ({ ...f, [k]: v }));
    const ligar = (k: keyof T, conv: (s: string) => unknown) => ({
        value: (valores[k] ?? '') as string | number,
        onChange: (e: Evento) => set(k, (e.target.value === '' ? null : conv(e.target.value)) as T[keyof T]),
    });
    return {
        valores,
        set,
        texto: (k: keyof T) => ligar(k, String),
        numero: (k: keyof T) => ligar(k, Number),
        marcado: (k: keyof T) => ({
            checked: !!valores[k],
            onChange: (e: ChangeEvent<HTMLInputElement>) => set(k, e.target.checked as T[keyof T]),
        }),
    };
}

export default FormDialog;
