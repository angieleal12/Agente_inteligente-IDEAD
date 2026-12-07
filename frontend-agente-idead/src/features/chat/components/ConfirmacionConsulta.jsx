import { useState } from 'react';
import { guardarConsultaPendiente } from '../../../api/agenteService';

export function ConfirmacionConsulta({ sesionId, preguntaInicial }) {
  const [pregunta, setPregunta] = useState(preguntaInicial || '');
  const [estado, setEstado] = useState('pendiente');
  const [error, setError] = useState('');

  const manejarEnvio = async () => {
    const textoLimpio = pregunta.trim();
    if (textoLimpio.length < 5) {
      setError('Escribe al menos 5 caracteres para poder enviarla.');
      return;
    }

    setError('');
    setEstado('enviando');

    try {
      await guardarConsultaPendiente(sesionId, textoLimpio);
      setEstado('enviado');
    } catch {
      setError('Ocurrió un error al enviar tu consulta. Intenta de nuevo.');
      setEstado('pendiente');
    }
  };

  if (estado === 'enviado') {
    return (
      <div className="mt-3 rounded-lg border border-[#009E6D]/20 bg-[#009E6D]/10 p-3 text-xs text-[var(--emerald)]">
        ¡Gracias! Tu consulta fue enviada al equipo de la UPMT para mejorar nuestras respuestas.
      </div>
    );
  }

  if (estado === 'descartado') {
    return (
      <div className="mt-3 text-xs text-slate-400">
        Entendido, no enviaremos esta consulta.
      </div>
    );
  }

  return (
    <div className="mt-3 rounded-xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-xs text-[var(--foreground)]">
      <p className="mb-1.5 font-medium">
        ¿Deseas enviar esta consulta al equipo de la UPMT para ayudarnos a mejorar?
      </p>
      <p className="mb-2 text-slate-500">
        Puedes editarla antes de enviarla si quieres precisar mejor tu duda:
      </p>

      <textarea
        rows={2}
        value={pregunta}
        onChange={(e) => setPregunta(e.target.value)}
        disabled={estado === 'enviando'}
        className="w-full rounded-lg border border-[var(--border)] bg-[var(--surface)] p-2 text-xs text-[var(--foreground)] focus:border-[#009E6D] focus:outline-none"
      />

      {error && <p className="mt-1 text-red-600 dark:text-red-300">{error}</p>}

      <div className="mt-2.5 flex gap-2">
        <button
          type="button"
          onClick={manejarEnvio}
          disabled={estado === 'enviando'}
          className="rounded-lg bg-[#009E6D] px-3 py-1.5 font-medium text-white transition hover:bg-[#00875D] disabled:opacity-50"
        >
          {estado === 'enviando' ? 'Enviando...' : 'Sí, enviar'}
        </button>

        <button
          type="button"
          onClick={() => setEstado('descartado')}
          disabled={estado === 'enviando'}
          className="rounded-lg border border-[var(--border)] bg-[var(--surface)] px-3 py-1.5 font-medium text-slate-600 transition hover:border-[#009E6D]"
        >
          No, gracias
        </button>
      </div>
    </div>
  );
}