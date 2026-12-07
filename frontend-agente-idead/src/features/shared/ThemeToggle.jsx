import { Moon, Sun } from 'lucide-react';
import { useTheme } from './useTheme';

export function ThemeToggle() {
  const { theme, alternarTema } = useTheme();
  const temaSiguiente = theme === 'light' ? 'oscuro' : 'claro';

  return (
    <button
      type="button"
      onClick={alternarTema}
      aria-label={`Cambiar a modo ${temaSiguiente}`}
      title={`Cambiar a modo ${temaSiguiente}`}
      className="theme-toggle"
    >
      {theme === 'light' ? <Moon size={18} /> : <Sun size={18} />}
    </button>
  );
}
