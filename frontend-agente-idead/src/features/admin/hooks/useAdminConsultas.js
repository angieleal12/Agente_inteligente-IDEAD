import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  obtenerConsultasPendientes,
  actualizarEstadoConsulta,
  cerrarSesionAdmin,
} from '../../../api/adminService';

export function useAdminConsultas() {
  const [consultas, setConsultas] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');
  const [actualizandoId, setActualizandoId] = useState(null);
  const [filtroEstado, setFiltroEstado] = useState('todas');
  const navigate = useNavigate();

  const cargarConsultas = useCallback(async () => {
    setCargando(true);
    setError('');
    try {
      const datos = await obtenerConsultasPendientes();
      const lista = Array.isArray(datos) ? datos : datos.consultas || [];
      setConsultas(lista);
    } catch (err) {
      if (err.message === 'SESION_EXPIRADA') {
        navigate('/admin/login', { replace: true });
        return;
      }
      setError(err.message || 'No se pudieron cargar las consultas');
    } finally {
      setCargando(false);
    }
  }, [navigate]);

  useEffect(() => {
    let activo = true;

    async function cargaInicial() {
      try {
        const datos = await obtenerConsultasPendientes();
        if (!activo) return;
        const lista = Array.isArray(datos) ? datos : datos.consultas || [];
        setConsultas(lista);
      } catch (err) {
        if (!activo) return;
        if (err.message === 'SESION_EXPIRADA') {
          navigate('/admin/login', { replace: true });
          return;
        }
        setError(err.message || 'No se pudieron cargar las consultas');
      } finally {
        if (activo) setCargando(false);
      }
    }

    cargaInicial();

    return () => {
      activo = false;
    };
  }, [navigate]);

  const cambiarEstado = async (id, nuevoEstado) => {
    setActualizandoId(id);
    setError('');
    try {
      await actualizarEstadoConsulta(id, nuevoEstado);
      setConsultas((prev) =>
        prev.map((item) =>
          item.id === id ? { ...item, estado: nuevoEstado } : item
        )
      );
    } catch (err) {
      if (err.message === 'SESION_EXPIRADA') {
        navigate('/admin/login', { replace: true });
        return;
      }
      setError(err.message || 'No se pudo actualizar el estado');
    } finally {
      setActualizandoId(null);
    }
  };

  const cerrarSesion = () => {
    cerrarSesionAdmin();
    navigate('/admin/login', { replace: true });
  };

  const consultasFiltradas = consultas.filter((c) => {
    if (filtroEstado === 'todas') return true;
    return (c.estado || 'pendiente').toLowerCase() === filtroEstado;
  });

  const totalPendientes = consultas.filter(
    (c) => (c.estado || 'pendiente').toLowerCase() === 'pendiente'
  ).length;

  return {
    consultas: consultasFiltradas,
    total: consultas.length,
    totalPendientes,
    cargando,
    error,
    actualizandoId,
    filtroEstado,
    setFiltroEstado,
    cargarConsultas,
    cambiarEstado,
    cerrarSesion,
  };
}