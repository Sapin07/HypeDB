import logoAcademico from '../../assets/logoArredondadaAcademico.png';
import logoComunicacoes from '../../assets/logoArredondadaComunicacoes.png';
import logoEventos from '../../assets/logoArredondadaEventos.png';
import logoGP from '../../assets/logoArredondadaGP.png';
import logoHype from '../../assets/logo_original_com_fundo.png';
import './setorLogo.css';

const LOGOS: Record<string, string> = {
    'Acadêmico': logoAcademico,
    'Criação': logoComunicacoes,
    'Eventos': logoEventos,
    'Gestão de Pessoas': logoGP,
};

export const logoDoSetor = (nome: string) => LOGOS[nome] ?? logoHype;

function SetorLogo({ nome, tamanho = 16 }: { nome: string; tamanho?: number }) {
    return <img className="setor-logo" src={logoDoSetor(nome)} width={tamanho} height={tamanho} alt="" />;
}

export default SetorLogo;
