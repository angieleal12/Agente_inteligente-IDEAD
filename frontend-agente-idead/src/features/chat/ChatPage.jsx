import { useState } from 'react';
import { ArrowRight } from 'lucide-react';
import { useChatAgente } from './hooks/useChatAgente';
import { EncabezadoChat } from './components/EncabezadoChat';
import { BurbujaMensaje } from './components/BurbujaMensaje';
import { EntradaMensaje } from './components/EntradaMensaje';
import { AvatarAngie } from '../shared/AvatarAngie';
import { InstitutionalLogos } from '../shared/InstitutionalLogos';
import { ThemeToggle } from '../shared/ThemeToggle';

export function ChatPage() {
  const [chatIniciado, setChatIniciado] = useState(false);
  const {
    sesionId,
    mensajes,
    inputTexto,
    setInputTexto,
    cargando,
    chatEndRef,
    manejarEnvio,
  } = useChatAgente();

  if (!chatIniciado) {
    return (
      <div className="app-canvas flex min-h-screen flex-col">
        <header className="mx-auto flex w-full max-w-7xl items-center justify-between gap-4 px-5 py-5 sm:px-8 sm:py-7">
          <InstitutionalLogos />
          <ThemeToggle />
        </header>

        <main className="flex flex-1 items-center justify-center px-5 pb-12 pt-5 sm:px-8 sm:pb-16">
          <section className="welcome-entrance flex w-full max-w-5xl flex-col items-center text-center">
            <div className="welcome-composition flex w-full flex-col items-center gap-7 md:flex-row md:gap-12 md:text-left">
              <AvatarAngie grande />
              <div className="welcome-bubble relative w-full rounded-[2.25rem] rounded-bl-md px-6 py-7 backdrop-blur-md sm:px-10 sm:py-9">
                <svg
                  className="welcome-tail"
                  viewBox="0 0 56 56"
                  aria-hidden="true"
                >
                  <defs>
                    <linearGradient id="welcome-bubble-fill" x1="0" y1="0" x2="1" y2="1">
                      <stop offset="0%" stopColor="var(--welcome-bubble-start)" />
                      <stop offset="100%" stopColor="var(--welcome-bubble-end)" />
                    </linearGradient>
                  </defs>
                  <path
                    className="welcome-tail-mobile"
                    d="M2 44 C12 30 22 23 28 2 C34 23 44 30 54 44 Z"
                    fill="url(#welcome-bubble-fill)"
                  />
                  <path
                    className="welcome-tail-mobile"
                    d="M2 44 C12 30 22 23 28 2 C34 23 44 30 54 44"
                    fill="none"
                    stroke="var(--welcome-bubble-border)"
                  />
                  <path
                    className="welcome-tail-desktop"
                    d="M54 2 C35 11 28 30 2 54 C28 46 41 41 54 39 Z"
                    fill="url(#welcome-bubble-fill)"
                  />
                  <path
                    className="welcome-tail-desktop"
                    d="M54 2 C35 11 28 30 2 54 C28 46 41 41 54 39"
                    fill="none"
                    stroke="var(--welcome-bubble-border)"
                  />
                </svg>
                <h1 className="relative z-10 font-editorial text-2xl font-extrabold leading-tight sm:text-4xl md:text-5xl">
                  <span className="block">Hola, soy Angie IA,</span>
                  <span className="block">conversemos hoy</span>
                </h1>
              </div>
            </div>

            <p className="mt-8 max-w-2xl text-center text-sm leading-6 text-slate-600 sm:text-lg sm:leading-8">
              Angie IA brinda orientación únicamente por texto sobre dos
              procesos de los cursos en Tu Aula Virtual: la configuración de
              foros y la subida de archivos a la plataforma. En este chat no se
              suben ni adjuntan documentos.
            </p>

            <button
              type="button"
              onClick={() => setChatIniciado(true)}
              className="mt-9 inline-flex items-center gap-2 rounded-full bg-[#009E6D] px-8 py-3.5 text-sm font-medium text-white shadow-lg shadow-black/10 transition duration-200 hover:-translate-y-0.5 hover:bg-[#00875D] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-[#009E6D]"
            >
              Iniciar chat
              <ArrowRight size={17} />
            </button>
          </section>
        </main>

        <footer className="px-5 pb-5 text-center text-xs text-slate-400">
          Instituto de Educación a Distancia · Universidad del Tolima
        </footer>
      </div>
    );
  }

  return (
    <div className="app-canvas chat-view-enter flex h-screen flex-col">
      <EncabezadoChat onVolverInicio={() => setChatIniciado(false)} />

      <main
        className="mx-auto w-full max-w-5xl flex-1 space-y-5 overflow-y-auto px-4 py-6 sm:px-8 sm:py-8"
        aria-live="polite"
      >
        {mensajes.map((msg) => (
          <BurbujaMensaje key={msg.id} mensaje={msg} sesionId={sesionId} />
        ))}

        {cargando && (
          <div className="flex items-center gap-3">
            <AvatarAngie />
            <div className="chat-message-agent flex items-center gap-2 px-4 py-3 text-sm text-slate-500">
              <span className="h-2 w-2 animate-bounce rounded-full bg-[#009E6D]" />
              <span className="h-2 w-2 animate-bounce rounded-full bg-[#009E6D] [animation-delay:0.2s]" />
              <span className="h-2 w-2 animate-bounce rounded-full bg-[#009E6D] [animation-delay:0.4s]" />
              <span className="ml-1">Angie está preparando una orientación...</span>
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </main>

      <EntradaMensaje
        valor={inputTexto}
        onChange={setInputTexto}
        onSubmit={manejarEnvio}
        cargando={cargando}
      />
    </div>
  );
}
