const API_URL = (
  import.meta.env.VITE_API_URL
  || (import.meta.env.DEV ? 'http://localhost:8000/api' : '/api')
).replace(/\/+$/, '');
const TOKEN_KEY = 'idead_admin_token';

export function obtenerToken() {
  return sessionStorage.getItem(TOKEN_KEY);
}

export function guardarToken(token) {
  sessionStorage.setItem(TOKEN_KEY, token);
}

export function cerrarSesionAdmin() {
  sessionStorage.removeItem(TOKEN_KEY);
}

export async function iniciarSesionAdmin(correo, password) {
  const respuesta = await fetch(`${API_URL}/admin/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ correo, password }),
  });

  const datos = await respuesta.json();

  if (!respuesta.ok) {
    throw new Error(datos.detail || 'Credenciales incorrectas');
  }

  guardarToken(datos.access_token);
  return datos;
}

export async function solicitarRecuperacionPassword(correo) {
  const respuesta = await fetch(`${API_URL}/admin/solicitar-recuperacion`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ correo }),
  });

  const datos = await respuesta.json();

  if (!respuesta.ok) {
    throw new Error(datos.detail || 'No se pudo solicitar el código de recuperación.');
  }

  return datos;
}

export async function restablecerPassword(codigo, nuevaPassword) {
  const respuesta = await fetch(`${API_URL}/admin/restablecer-password`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ codigo, nueva_password: nuevaPassword }),
  });

  const datos = await respuesta.json();

  if (!respuesta.ok) {
    throw new Error(datos.detail || 'No se pudo actualizar la contraseña.');
  }

  return datos;
}

export async function obtenerConsultasPendientes() {
  const token = obtenerToken();
  const respuesta = await fetch(`${API_URL}/admin/consultas-pendientes`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  if (respuesta.status === 401) {
    cerrarSesionAdmin();
    throw new Error('SESION_EXPIRADA');
  }

  const datos = await respuesta.json();

  if (!respuesta.ok) {
    throw new Error(datos.detail || 'No se pudieron cargar las consultas');
  }

  return datos;
}

export async function actualizarEstadoConsulta(consultaId, estado) {
  const token = obtenerToken();
  const respuesta = await fetch(`${API_URL}/admin/consultas-pendientes/${consultaId}`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ estado }),
  });

  if (respuesta.status === 401) {
    cerrarSesionAdmin();
    throw new Error('SESION_EXPIRADA');
  }

  const datos = await respuesta.json();

  if (!respuesta.ok) {
    throw new Error(datos.detail || 'No se pudo actualizar el estado');
  }

  return datos;
}
function obtenerHeadersAuth() {
  const token = obtenerToken();
  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${token}`,
  };
}

export async function obtenerIntenciones() {
  const res = await fetch(`${API_URL}/admin/intenciones`, {
    headers: obtenerHeadersAuth(),
  });

  if (res.status === 401) {
    cerrarSesionAdmin();
    throw new Error('SESION_EXPIRADA');
  }

  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || 'No se pudieron cargar las intenciones');
  }

  return data.intenciones || [];
}

export async function aprenderEnIntencionExistente(consultaId, intencionId, patron) {
  const res = await fetch(
    `${API_URL}/admin/consultas-pendientes/${consultaId}/aprender-existente`,
    {
      method: 'POST',
      headers: obtenerHeadersAuth(),
      body: JSON.stringify({
        intencion_id: Number(intencionId),
        patron,
      }),
    }
  );

  if (res.status === 401) {
    cerrarSesionAdmin();
    throw new Error('SESION_EXPIRADA');
  }

  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || 'Error al asociar el patrón');
  }

  return data;
}

export async function aprenderNuevaIntencion(consultaId, { tag, tema, respuesta, patrones }) {
  const res = await fetch(
    `${API_URL}/admin/consultas-pendientes/${consultaId}/aprender-nueva`,
    {
      method: 'POST',
      headers: obtenerHeadersAuth(),
      body: JSON.stringify({ tag, tema, respuesta, patrones }),
    }
  );

  if (res.status === 401) {
    cerrarSesionAdmin();
    throw new Error('SESION_EXPIRADA');
  }

  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || 'Error al crear la nueva intención');
  }

  return data;
}

export async function eliminarConsulta(consultaId) {
  const res = await fetch(`${API_URL}/admin/consultas-pendientes/${consultaId}`, {
    method: 'DELETE',
    headers: obtenerHeadersAuth(),
  });

  if (res.status === 401) {
    cerrarSesionAdmin();
    throw new Error('SESION_EXPIRADA');
  }

  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || 'No se pudo eliminar la consulta');
  }

  return data;
}