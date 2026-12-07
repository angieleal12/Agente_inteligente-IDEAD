import { Send } from 'lucide-react';

export function EntradaMensaje({ valor, onChange, onSubmit, cargando }) {
  return (
    <footer className="chat-composer px-4 py-4 sm:px-7">
      <form
        onSubmit={onSubmit}
        className="mx-auto flex max-w-5xl items-center gap-3"
      >
        <input
          type="text"
          value={valor}
          onChange={(e) => onChange(e.target.value)}
          aria-label="Escribe tu consulta para Angie IA"
          placeholder="Escribe tu consulta sobre foros o archivos en Tu Aula Virtual..."
          className="chat-composer-input min-w-0 flex-1 rounded-full px-5 py-3 text-sm transition"
        />
        <button
          type="submit"
          disabled={cargando || !valor.trim()}
          className="inline-flex items-center gap-2 rounded-full bg-[#009E6D] px-5 py-3 text-sm font-medium text-white shadow-sm transition hover:bg-[#00875D] disabled:cursor-not-allowed disabled:opacity-50"
        >
          <span className="hidden sm:inline">Enviar</span>
          <Send size={16} />
        </button>
      </form>
    </footer>
  );
}