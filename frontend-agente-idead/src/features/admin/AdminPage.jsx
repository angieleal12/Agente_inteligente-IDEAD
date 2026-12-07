import { useState } from 'react';
import {
  LogOut,
  RefreshCw,
  CheckCircle2,
  Clock,
  AlertCircle,
  Inbox,
  Brain,
  XCircle,
  Trash2,
} from 'lucide-react';
import { eliminarConsulta } from '../../api/adminService';
import { ThemeToggle } from '../shared/ThemeToggle';
import { useAdminConsultas } from './hooks/useAdminConsultas';
import { ModalAprendizaje } from './components/ModalAprendizaje';

function formatearFecha(fecha) {
  if (!fecha) return 'Sin fecha';
  const d = new Date(fecha);
  if (Number.isNaN(d.getTime())) return fecha;
  return d.toLocaleString('es-CO', {
    dateStyle: 'short',
    timeStyle: 'short',
  });
}

export function AdminPage() {
  const [consultaAEnseñar, setConsultaAEnseñar] = useState(null);

  const {
    consultas,
    total,
    totalPendientes,
    cargando,
    error,
    actualizandoId,
    filtroEstado,
    setFiltroEstado,
    cargarConsultas,
    cambiarEstado,
    cerrarSesion,
  } = useAdminConsultas();

  const manejarEliminar = async (consultaId) => {
    const confirmado = window.confirm(
      `¿Seguro que quieres eliminar definitivamente la consulta #${consultaId}?`
    );
    if (!confirmado) return;

    try {
      await eliminarConsulta(consultaId);
      cargarConsultas();
    } catch (err) {
      alert(err.message || 'No se pudo eliminar la consulta');
    }
  };

  return (
    <div className="app-canvas min-h-screen p-4 md:p-8">
      <div className="max-w-6xl mx-auto space-y-6">
        {/* Encabezado */}
        <header className="flex flex-col gap-4 py-2 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-xl font-semibold text-slate-900">
              Panel Administrativo UPMT
            </h1>
            <p className="text-sm text-slate-500 mt-0.5">
              Gestión de consultas escaladas por docentes ({totalPendientes} pendientes de {total})
            </p>
          </div>

          <div className="flex items-center gap-5">
            <button
              onClick={cargarConsultas}
              disabled={cargando}
              className="inline-flex items-center gap-2 text-sm text-slate-600 transition-colors hover:text-[#009E6D] focus-visible:text-[#009E6D] focus-visible:underline disabled:opacity-50 cursor-pointer"
            >
              <RefreshCw className={`w-4 h-4 ${cargando ? 'animate-spin' : ''}`} />
              Actualizar
            </button>
            <button
              onClick={cerrarSesion}
              className="inline-flex items-center gap-2 text-sm text-slate-600 transition-colors hover:text-red-500 focus-visible:text-red-500 focus-visible:underline cursor-pointer"
            >
              <LogOut className="w-4 h-4" />
              Cerrar sesión
            </button>
            <ThemeToggle />
          </div>
        </header>

        {/* Filtros */}
        <div className="flex flex-wrap items-center gap-4 border-b border-slate-200">
          {[
            { id: 'todas', label: 'Todas' },
            { id: 'pendiente', label: 'Pendientes' },
            { id: 'resuelta', label: 'Resueltas' },
            { id: 'descartada', label: 'Descartadas' },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setFiltroEstado(tab.id)}
              className={`-mb-px border-b-2 px-1 py-2 text-sm transition-colors cursor-pointer focus-visible:border-[#009E6D] focus-visible:outline-none ${
                filtroEstado === tab.id
                  ? 'border-[#009E6D] font-semibold text-[#009E6D]'
                  : 'border-transparent text-slate-500 hover:text-[#009E6D]'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Error */}
        {error && (
          <div className="flex items-center gap-2 rounded-xl bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Tabla */}
        <div className="bg-white rounded-2xl border border-slate-200 overflow-hidden">
          {cargando ? (
            <div className="p-12 text-center text-sm text-slate-500">
              Cargando consultas...
            </div>
          ) : consultas.length === 0 ? (
            <div className="p-12 flex flex-col items-center text-center text-slate-500">
              <Inbox className="w-10 h-10 text-slate-300 mb-2" />
              <p className="text-sm font-medium text-slate-700">
                No hay consultas para mostrar
              </p>
              <p className="text-xs text-slate-400 mt-1">
                Cuando un docente escale una pregunta desde el chat aparecerá aquí.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-xs font-semibold uppercase tracking-wider text-slate-500">
                    <th className="py-3 px-4">ID</th>
                    <th className="py-3 px-4">Sesión</th>
                    <th className="py-3 px-4">Pregunta del docente</th>
                    <th className="py-3 px-4">Fecha</th>
                    <th className="py-3 px-4">Estado</th>
                    <th className="py-3 px-4 text-right">Acción</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-sm">
                  {consultas.map((item) => {
                    const estadoActual = (item.estado || 'pendiente').toLowerCase();
                    const esPendiente = estadoActual === 'pendiente';
                    const esDescartada = estadoActual === 'descartada';
                    const cargandoFila = actualizandoId === item.id;

                    return (
                      <tr key={item.id} className="hover:bg-slate-50/70">
                        <td className="py-3.5 px-4 font-mono text-xs text-slate-500">
                          #{item.id}
                        </td>
                        <td className="py-3.5 px-4 font-mono text-xs text-slate-600">
                          {item.sesion_id}
                        </td>
                        <td className="py-3.5 px-4 text-slate-800 max-w-md">
                          {item.pregunta}
                        </td>
                        <td className="py-3.5 px-4 text-xs text-slate-500 whitespace-nowrap">
                          {formatearFecha(item.creado_en || item.fecha_creacion)}
                        </td>
                        <td className="py-3.5 px-4 whitespace-nowrap">
                          {esPendiente ? (
                            <span className="inline-flex items-center gap-1 text-xs font-medium text-amber-700">
                              <Clock className="w-3.5 h-3.5" />
                              Pendiente
                            </span>
                          ) : esDescartada ? (
                            <span className="inline-flex items-center gap-1 text-xs font-medium text-slate-500">
                              <XCircle className="w-3.5 h-3.5" />
                              Descartada
                            </span>
                          ) : (
                            <span className="inline-flex items-center gap-1 text-xs font-medium text-[#009E6D]">
                              <CheckCircle2 className="w-3.5 h-3.5" />
                              Resuelta
                            </span>
                          )}
                        </td>
                        <td className="py-3.5 px-4 text-right whitespace-nowrap">
                          <div className="inline-flex items-center gap-2">
                            {esPendiente && (
                              <button
                                type="button"
                                onClick={() => setConsultaAEnseñar(item)}
                                className="inline-flex items-center gap-1.5 text-xs font-medium text-[#009E6D] transition-colors hover:text-[#00875D] hover:underline focus-visible:underline underline-offset-4 focus-visible:outline-none cursor-pointer"
                              >
                                <Brain className="w-3.5 h-3.5" />
                                Enseñar
                              </button>
                            )}
                            <button
                              disabled={cargandoFila}
                              onClick={() =>
                                cambiarEstado(
                                  item.id,
                                  esPendiente ? 'descartada' : 'pendiente'
                                )
                              }
                              className="text-xs font-medium text-slate-600 transition-colors hover:text-slate-900 hover:underline focus-visible:underline focus-visible:outline-none cursor-pointer disabled:opacity-50"
                            >
                              {cargandoFila
                                ? 'Guardando...'
                                : esPendiente
                                ? 'Descartar'
                                : 'Reabrir'}
                            </button>
                            <button
                              type="button"
                              disabled={cargandoFila}
                              onClick={() => manejarEliminar(item.id)}
                              title="Eliminar consulta"
                              className="p-1.5 text-slate-400 transition-colors hover:text-red-500 focus-visible:text-red-500 focus-visible:scale-110 focus-visible:outline-none cursor-pointer disabled:opacity-50"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {consultaAEnseñar && (
        <ModalAprendizaje
          consulta={consultaAEnseñar}
          onCerrar={() => setConsultaAEnseñar(null)}
          onExito={() => {
            setConsultaAEnseñar(null);
            cargarConsultas();
          }}
        />
      )}
    </div>
  );
}