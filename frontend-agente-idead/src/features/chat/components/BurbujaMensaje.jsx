import { User } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { TarjetaSoporte } from './TarjetaSoporte';
import { ConfirmacionConsulta } from './ConfirmacionConsulta';
import { AvatarAngie } from '../../shared/AvatarAngie';

export function BurbujaMensaje({ mensaje, sesionId }) {
  const esUsuario = mensaje.emisor === 'user';

  return (
    <div
      className={`flex items-start gap-3 ${
        esUsuario ? 'flex-row-reverse' : 'flex-row'
      }`}
    >
      {esUsuario ? (
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[#009E6D] text-white shadow-sm">
          <User size={16} />
        </div>
      ) : (
        <AvatarAngie />
      )}

      <div
        className={`px-4 py-3.5 text-sm leading-relaxed shadow-sm ${
          esUsuario
            ? 'chat-message-user whitespace-pre-line'
            : 'chat-message-agent'
        }`}
      >
        {esUsuario ? (
          mensaje.texto
        ) : (
          <div className="space-y-2.5">
            <ReactMarkdown
              components={{
                p: ({ children }) => <p className="leading-relaxed">{children}</p>,
                ol: ({ children }) => (
                  <ol className="list-decimal space-y-1.5 pl-5">{children}</ol>
                ),
                ul: ({ children }) => (
                  <ul className="list-disc space-y-1 pl-5">{children}</ul>
                ),
                li: ({ children }) => <li className="leading-relaxed">{children}</li>,
                strong: ({ children }) => (
                  <strong className="font-semibold">{children}</strong>
                ),
              }}
            >
              {mensaje.texto}
            </ReactMarkdown>
          </div>
        )}

        {mensaje.contacto && <TarjetaSoporte contacto={mensaje.contacto} />}

        {mensaje.escalarHumano && (
          <ConfirmacionConsulta
            sesionId={sesionId}
            preguntaInicial={mensaje.preguntaOriginal}
          />
        )}
      </div>
    </div>
  );
}