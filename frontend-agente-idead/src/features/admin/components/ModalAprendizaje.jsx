import { useEffect, useState } from 'react';
import { X, Brain, PlusCircle, Link2, AlertCircle } from 'lucide-react';
import {
  obtenerIntenciones,
  aprenderEnIntencionExistente,
  aprenderNuevaIntencion,
} from '../../../api/adminService';

export function ModalAprendizaje({ consulta, onCerrar, onExito }) {
  const [modo, setModo] = useState('existente'); // 'existente' | 'nueva'
  const [intenciones, setIntenciones] = useState([]);
  const [cargandoIntenciones, setCargandoIntenciones] = useState(true);
  const [guardando, setGuardando] = useState(false);
  const [error, setError] = useState('');

  // Campos para intención existente
  const [intencionId, setIntencionId] = useState('');
  const [patronExistente, setPatronExistente] = useState(consulta?.pregunta || '');

  // Campos para nueva intención
  const [tag, setTag] = useState('');
  const [tema, setTema] = useState('');
  const [respuesta, setRespuesta] = useState('');
  const [patronesTexto, setPatronesTexto] = useState(consulta?.pregunta || '');

  useEffect(() => {
    let activo = true;
    async function cargar() {
      setCargandoIntenciones(true);
      try {
        const lista = await obtenerIntenciones();
        if (activo) {
          setIntenciones(lista);
          if (lista.length > 0) setIntencionId(String(lista[0].id));
        }
      } catch (err) {
        if (activo) setError(err.message || 'No se pudieron cargar las intenciones');
      } finally {
        if (activo) setCargandoIntenciones(false);
      }
    }
    cargar();
    return () => {
      activo = false;
    };
  }, []);

  const intencionSeleccionada = intenciones.find(
    (i) => String(i.id) === String(intencionId)
  );

  const manejarEnvio = async (e) => {
    e.preventDefault();
    setError('');
    setGuardando(true);

    try {
      if (modo === 'existente') {
        if (!intencionId) throw new Error('Selecciona una intención de la lista.');
        await aprenderEnIntencionExistente(
          consulta.id,
          intencionId,
          patronExistente
        );
      } else {
        const patrones = patronesTexto
          .split('\n')
          .map((linea) => linea.trim())
          .filter(Boolean);

        await aprenderNuevaIntencion(consulta.id, {
          tag,
          tema,
          respuesta,
          patrones,
        });
      }

      onExito(consulta.id);
    } catch (err) {
      setError(err.message || 'Ocurrió un error al guardar el aprendizaje.');
    } finally {
      setGuardando(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-xs p-4">
      <div className="bg-white rounded-2xl border border-slate-200 shadow-xl w-full max-w-xl overflow-hidden">
        {/* Encabezado */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-[#009E6D]/10 text-[#009E6D]">
              <Brain className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-semibold text-slate-900">
                Enseñar al Agente IDEAD
              </h2>
              <p className="text-xs text-slate-500">
                Consulta #{consulta.id} · El modelo se actualizará en vivo
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onCerrar}
            className="p-1.5 text-slate-400 transition-colors hover:text-[#009E6D] focus-visible:text-[#009E6D] focus-visible:scale-110 focus-visible:outline-none cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Selector de modo */}
        <div className="px-6 pt-4">
          <div className="grid grid-cols-2 gap-3 border-b border-slate-200">
            <button
              type="button"
              onClick={() => {
                setModo('existente');
                setError('');
              }}
              className={`-mb-px flex items-center justify-center gap-2 border-b-2 px-1 py-2 text-xs font-medium transition-colors cursor-pointer focus-visible:border-[#009E6D] focus-visible:outline-none ${
                modo === 'existente'
                  ? 'border-[#009E6D] text-[#009E6D]'
                  : 'border-transparent text-slate-600 hover:text-[#009E6D]'
              }`}
            >
              <Link2 className="w-4 h-4" />
              Asociar a intención existente
            </button>
            <button
              type="button"
              onClick={() => {
                setModo('nueva');
                setError('');
              }}
              className={`-mb-px flex items-center justify-center gap-2 border-b-2 px-1 py-2 text-xs font-medium transition-colors cursor-pointer focus-visible:border-[#009E6D] focus-visible:outline-none ${
                modo === 'nueva'
                  ? 'border-[#009E6D] text-[#009E6D]'
                  : 'border-transparent text-slate-600 hover:text-[#009E6D]'
              }`}
            >
              <PlusCircle className="w-4 h-4" />
              Crear nueva intención
            </button>
          </div>
        </div>

        <form onSubmit={manejarEnvio} className="p-6 space-y-4">
          {error && (
            <div className="flex items-center gap-2 rounded-xl bg-red-50 border border-red-200 px-3.5 py-2.5 text-xs text-red-700">
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {modo === 'existente' ? (
            <>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1.5">
                  Intención de destino
                </label>
                {cargandoIntenciones ? (
                  <p className="text-xs text-slate-400">Cargando intenciones...</p>
                ) : (
                  <select
                    value={intencionId}
                    onChange={(e) => setIntencionId(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-[#009E6D]"
                    required
                  >
                    {intenciones.map((item) => (
                      <option key={item.id} value={item.id}>
                        {item.tag} {item.tema ? `(${item.tema})` : ''}
                      </option>
                    ))}
                  </select>
                )}
              </div>

              {intencionSeleccionada && (
                <div className="rounded-xl bg-slate-50 border border-slate-200 p-3">
                  <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400 mb-1">
                    Respuesta oficial actual
                  </p>
                  <p className="text-xs text-slate-600 line-clamp-3">
                    {intencionSeleccionada.respuesta}
                  </p>
                </div>
              )}

              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1.5">
                  Frase o patrón a aprender
                </label>
                <input
                  type="text"
                  value={patronExistente}
                  onChange={(e) => setPatronExistente(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-[#009E6D]"
                  placeholder="Ej: cómo importo un cuestionario"
                  required
                />
              </div>
            </>
          ) : (
            <>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-slate-700 mb-1.5">
                    Identificador (tag)
                  </label>
                  <input
                    type="text"
                    value={tag}
                    onChange={(e) => setTag(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-[#009E6D]"
                    placeholder="Ej: importar_cuestionario"
                    required
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-700 mb-1.5">
                    Tema (opcional)
                  </label>
                  <input
                    type="text"
                    value={tema}
                    onChange={(e) => setTema(e.target.value)}
                    className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-[#009E6D]"
                    placeholder="Ej: evaluaciones"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1.5">
                  Patrones de ejemplo (uno por línea)
                </label>
                <textarea
                  rows={3}
                  value={patronesTexto}
                  onChange={(e) => setPatronesTexto(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-[#009E6D]"
                  placeholder="Escribe una o varias formas en que el docente podría preguntar esto"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1.5">
                  Respuesta oficial del agente
                </label>
                <textarea
                  rows={4}
                  value={respuesta}
                  onChange={(e) => setRespuesta(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-[#009E6D]"
                  placeholder="Redacta el paso a paso claro para Tu Aula Virtual..."
                  required
                />
              </div>
            </>
          )}

          {/* Botones */}
          <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-100">
            <button
              type="button"
              onClick={onCerrar}
              disabled={guardando}
              className="px-1 py-2 text-xs font-medium text-slate-600 transition-colors hover:text-slate-900 hover:underline focus-visible:underline focus-visible:outline-none cursor-pointer"
            >
              Cancelar
            </button>
            <button
              type="submit"
              disabled={guardando}
              className="px-1 py-2 text-xs font-medium text-[#009E6D] transition-colors hover:text-[#00875D] hover:underline focus-visible:underline underline-offset-4 focus-visible:outline-none disabled:opacity-50 cursor-pointer"
            >
              {guardando ? 'Entrenando agente...' : 'Guardar y entrenar'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}