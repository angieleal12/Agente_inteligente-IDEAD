const API_URL = import.meta.env.VITE_API_URL
  || (import.meta.env.DEV ? 'http://localhost:8000/api' : '/api');

export async function enviarMensaje(sesionId, mensaje, intentosFallidos) {
  const respuesta = await fetch(`${API_URL}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      sesion_id: sesionId,
      mensaje,
      intentos_fallidos: intentosFallidos,
    }),
  });

  if (!respuesta.ok) {
    throw new Error('No se pudo obtener respuesta del agente.');
  }

  return respuesta.json();
}

export async function guardarConsultaPendiente(sesionId, pregunta) {
  const respuesta = await fetch(`${API_URL}/consultas-pendientes`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      sesion_id: sesionId,
      pregunta,
    }),
  });

  if (!respuesta.ok) {
    throw new Error('No se pudo guardar la consulta pendiente.');
  }

  return respuesta.json();
}