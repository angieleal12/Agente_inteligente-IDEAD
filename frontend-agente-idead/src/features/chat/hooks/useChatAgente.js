import { useState, useRef, useEffect } from 'react';
import { enviarMensaje } from '../../../api/agenteService';

const MENSAJE_ERROR_CONEXION =
  'En este momento estoy presentando inconvenientes de conexión para responderte. Por favor, intenta de nuevo en unos segundos o comunícate con la Unidad de Pedagogía y Mediaciones Tecnológicas si el problema continúa.';

const CONTACTO_SOPORTE_FALLBACK = {
  dependencia: 'Unidad de Pedagogía y Mediaciones Tecnológicas (UPMT) - IDEAD',
  correo: 'virtual@ut.edu.co',
  whatsapp: '3216475364',
  horario: 'Lunes a viernes de 8:00 a.m. a 12:00 m. y de 2:00 p.m. a 6:00 p.m.',
};

const MENSAJE_INICIAL = {
  id: 'bienvenida',
  emisor: 'bot',
  texto:
    '¡Hola, profe! Soy Angie IA. Puedo orientarte únicamente por texto en dos procesos dentro de tus cursos de Tu Aula Virtual: configurar foros y subir archivos a la plataforma. En este chat no se suben ni adjuntan documentos. ¿Qué proceso necesitas consultar?',
  contacto: null,
  escalarHumano: false,
  preguntaOriginal: '',
};

export function useChatAgente() {
  const [sesionId] = useState(() => crypto.randomUUID());
  const [mensajes, setMensajes] = useState([MENSAJE_INICIAL]);
  const [inputTexto, setInputTexto] = useState('');
  const [intentosFallidos, setIntentosFallidos] = useState(0);
  const [cargando, setCargando] = useState(false);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [mensajes, cargando]);

  const manejarEnvio = async (e) => {
    e.preventDefault();
    if (!inputTexto.trim() || cargando) return;

    const mensajeUsuario = inputTexto.trim();
    setInputTexto('');

    setMensajes((prev) => [
      ...prev,
      { id: crypto.randomUUID(), emisor: 'user', texto: mensajeUsuario },
    ]);
    setCargando(true);

    try {
      const datos = await enviarMensaje(sesionId, mensajeUsuario, intentosFallidos);
      setIntentosFallidos(datos.intentos_fallidos ?? 0);

      setMensajes((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          emisor: 'bot',
          texto: datos.respuesta,
          contacto: datos.contacto_soporte || null,
          escalarHumano: Boolean(datos.escalar_humano || datos.contacto_soporte),
          preguntaOriginal: mensajeUsuario,
        },
      ]);
    } catch (error) {
      console.error('Error de conexión con el backend:', error);
      setMensajes((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          emisor: 'bot',
          texto: MENSAJE_ERROR_CONEXION,
          contacto: CONTACTO_SOPORTE_FALLBACK,
          escalarHumano: false,
          preguntaOriginal: '',
        },
      ]);
    } finally {
      setCargando(false);
    }
  };

  return {
    sesionId,
    mensajes,
    inputTexto,
    setInputTexto,
    cargando,
    chatEndRef,
    manejarEnvio,
  };
}