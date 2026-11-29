import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, PhoneCall, Mail, Clock, AlertCircle } from 'lucide-react';

export default function ChatAgenteIDEAD() {
  const [mensajes, setMensajes] = useState([
    {
      emisor: 'bot',
      texto: '¡Hola, profe! Qué gusto saludarte. Soy tu asistente virtual de la UPMT. ¿En qué te puedo colaborar hoy sobre Tu Aula Virtual (Moodle 3.9)?',
      contacto: null
    }
  ]);
  const [inputTexto, setInputTexto] = useState('');
  const [intentosFallidos, setIntentosFallidos] = useState(0);
  const [cargando, setCargando] = useState(false);
  const chatEndRef = useRef(null);

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [mensajes, cargando]);

  const manejarEnvio = async (e) => {
    e.preventDefault();
    if (!inputTexto.trim() || cargando) return;

    const mensajeUsuario = inputTexto.trim();
    setInputTexto('');

    setMensajes((prev) => [...prev, { emisor: 'user', texto: mensajeUsuario }]);
    setCargando(true);

    try {
      const respuesta = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          mensaje: mensajeUsuario,
          intentos_fallidos: intentosFallidos,
        }),
      });

      const datos = await respuesta.json();
      setIntentosFallidos(datos.intentos_fallidos);

      setMensajes((prev) => [
        ...prev,
        {
          emisor: 'bot',
          texto: datos.respuesta,
          contacto: datos.contacto_soporte || null,
        },
      ]);
    } catch (error) {
      setMensajes((prev) => [
        ...prev,
        {
          emisor: 'bot',
          texto: 'Ocurrió un error de conexión con el servidor local. Por favor verifica que el backend en Python esté encendido.',
          contacto: null,
        },
      ]);
    } finally {
      setCargando(false);
    }
  };

  return (
    <div className="flex flex-col h-screen bg-slate-900 text-slate-100 font-sans">
      <header className="bg-slate-950 border-b border-slate-800 p-4 shadow-md flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="bg-red-700 text-white p-2 rounded-lg font-bold text-sm tracking-wider shadow">
            IDEAD
          </div>
          <div>
            <h1 className="font-semibold text-base text-slate-100">Soporte Virtual IDEAD</h1>
            <p className="text-xs text-slate-400">Asistencia para docentes - Tu Aula Virtual (Moodle 3.9)</p>
          </div>
        </div>
        <div className="text-xs bg-slate-800 text-emerald-400 px-3 py-1 rounded-full border border-emerald-900/50 flex items-center gap-1.5">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
          Sistema Operativo (MVP)
        </div>
      </header>

      <div className="flex-1 overflow-y-auto p-4 space-y-4 max-w-4xl w-full mx-auto">
        {mensajes.map((msg, index) => (
          <div
            key={index}
            className={`flex items-start space-x-3 ${
              msg.emisor === 'user' ? 'flex-row-reverse space-x-reverse' : 'flex-row'
            }`}
          >
            <div
              className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 shadow ${
                msg.emisor === 'user' ? 'bg-red-600 text-white' : 'bg-slate-800 text-emerald-400 border border-slate-700'
              }`}
            >
              {msg.emisor === 'user' ? <User size={16} /> : <Bot size={16} />}
            </div>

            <div
              className={`p-4 rounded-2xl max-w-xl text-sm leading-relaxed shadow-sm whitespace-pre-line ${
                msg.emisor === 'user'
                  ? 'bg-red-700 text-white rounded-tr-none'
                  : 'bg-slate-800 text-slate-200 border border-slate-700/80 rounded-tl-none'
              }`}
            >
              {msg.texto}

              {msg.contacto && (
                <div className="mt-4 p-4 bg-slate-900/90 border border-red-500/40 rounded-xl space-y-2.5 shadow-inner">
                  <div className="flex items-center gap-2 text-red-400 font-semibold text-xs uppercase tracking-wider">
                    <AlertCircle size={15} />
                    {msg.contacto.dependencia}
                  </div>
                  <div className="space-y-1.5 text-xs text-slate-300">
                    <div className="flex items-center gap-2">
                      <Mail size={14} className="text-slate-400 shrink-0" />
                      <span>{msg.contacto.correo}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <PhoneCall size={14} className="text-slate-400 shrink-0" />
                      <span>{msg.contacto.whatsapp}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Clock size={14} className="text-slate-400 shrink-0" />
                      <span className="text-slate-400">{msg.contacto.horario}</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}

        {cargando && (
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 rounded-full bg-slate-800 text-emerald-400 border border-slate-700 flex items-center justify-center">
              <Bot size={16} />
            </div>
            <div className="bg-slate-800 border border-slate-700 p-3 rounded-2xl rounded-tl-none text-xs text-slate-400 flex items-center space-x-2">
              <div className="w-2 h-2 bg-emerald-400 rounded-full animate-bounce"></div>
              <div className="w-2 h-2 bg-emerald-400 rounded-full animate-bounce [animation-delay:0.2s]"></div>
              <div className="w-2 h-2 bg-emerald-400 rounded-full animate-bounce [animation-delay:0.4s]"></div>
              <span className="ml-1">El agente está consultando el corpus...</span>
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      <footer className="bg-slate-950 border-t border-slate-800 p-4 shadow-lg">
        <form onSubmit={manejarEnvio} className="max-w-4xl mx-auto flex items-center space-x-3">
          <input
            type="text"
            value={inputTexto}
            onChange={(e) => setInputTexto(e.target.value)}
            placeholder="Escribe tu consulta sobre foros o archivos en Moodle 3.9..."
            className="flex-1 bg-slate-900 border border-slate-700 rounded-xl px-4 py-3 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-red-600 transition"
          />
          <button
            type="submit"
            disabled={cargando || !inputTexto.trim()}
            className="bg-red-700 hover:bg-red-600 disabled:opacity-50 text-white px-5 py-3 rounded-xl font-medium text-sm transition flex items-center space-x-2 shadow"
          >
            <span>Enviar</span>
            <Send size={16} />
          </button>
        </form>
      </footer>
    </div>
  );
}