import { ArrowLeft } from 'lucide-react';
import { InstitutionalLogos } from '../../shared/InstitutionalLogos';
import { ThemeToggle } from '../../shared/ThemeToggle';

export function EncabezadoChat({ onVolverInicio }) {
  return (
    <header className="border-b border-[var(--border)] bg-[var(--surface)]/95 px-1 py-3 shadow-sm sm:px-7">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4">
        <div className="flex min-w-0 items-center gap-2 sm:gap-5">
          <button
            type="button"
            onClick={onVolverInicio}
            className="inline-flex h-10 w-10 shrink-0 items-center justify-center text-slate-600 transition-colors hover:text-[#009E6D] focus-visible:scale-110 focus-visible:text-[#009E6D] focus-visible:outline-none"
            aria-label="Volver a la pantalla de inicio"
            title="Volver al inicio"
          >
            <ArrowLeft size={17} />
          </button>
          <InstitutionalLogos compacto />
        </div>
        <div className="flex shrink-0 items-center gap-1.5 sm:gap-3">
          <span className="inline-flex items-center gap-1.5 text-[11px] font-medium text-[#009E6D] sm:gap-2 sm:text-xs">
            <span className="h-2 w-2 animate-pulse rounded-full bg-[#009E6D]" />
            En línea
          </span>
          <ThemeToggle />
        </div>
      </div>
    </header>
  );
}