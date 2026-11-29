import { useState } from 'react';
import type { ISODate } from '../../interfaces/comum';
import { hoje } from '../../utils/formato';

export type Periodo = { de: ISODate; ate: ISODate };

const umAnoAtras = () => {
    const d = new Date();
    d.setFullYear(d.getFullYear() - 1);
    return d.toLocaleDateString('sv');
};

export function usePeriodo() {
    return useState<Periodo>(() => ({ de: umAnoAtras(), ate: hoje() }));
}

function CamposPeriodo({ valor, onChange }: { valor: Periodo; onChange: (p: Periodo) => void }) {
    return (
        <>
            <label>De<input type="date" value={valor.de} required onChange={(e) => e.target.value && onChange({ ...valor, de: e.target.value })} /></label>
            <label>Até<input type="date" value={valor.ate} required onChange={(e) => e.target.value && onChange({ ...valor, ate: e.target.value })} /></label>
        </>
    );
}

export default CamposPeriodo;
