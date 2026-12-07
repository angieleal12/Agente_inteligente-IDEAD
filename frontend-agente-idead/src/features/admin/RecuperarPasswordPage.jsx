import { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ArrowLeft,
  CheckCircle2,
  Eye,
  EyeOff,
  KeyRound,
  Lock,
  Mail,
  ShieldCheck,
} from 'lucide-react';
import {
  restablecerPassword,
  solicitarRecuperacionPassword,
} from '../../api/adminService';
import { ThemeToggle } from '../shared/ThemeToggle';

export function RecuperarPasswordPage() {
  const [paso, setPaso] = useState(1);
  const [correo, setCorreo] = useState('');
  const [codigo, setCodigo] = useState('');
  const [nuevaPassword, setNuevaPassword] = useState('');
  const [confirmarPassword, setConfirmarPassword] = useState('');
  const [mostrarNuevaPassword, setMostrarNuevaPassword] = useState(false);
  const [mostrarConfirmarPassword, setMostrarConfirmarPassword] = useState(false);
  const [mensaje, setMensaje] = useState('');
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(false);
  const [completado, setCompletado] = useState(false);

  const manejarSolicitud = async (e) => {
    e.preventDefault();
    setError('');
    setMensaje('');
    setCargando(true);

    try {
      const resultado = await solicitarRecuperacionPassword(correo.trim());
      setMensaje(resultado.mensaje);
      setPaso(2);
    } catch (err) {
      setError(err.message || 'No se pudo solicitar el código de recuperación.');
    } finally {
      setCargando(false);
    }
  };

  const manejarRestablecimiento = async (e) => {
    e.preventDefault();
    setError('');
    setMensaje('');

    if (nuevaPassword !== confirmarPassword) {
      setError('Las contraseñas no coinciden.');
      return;
    }

    setCargando(true);
    try {
      const resultado = await restablecerPassword(codigo, nuevaPassword);
      setMensaje(resultado.mensaje);
      setCompletado(true);
    } catch (err) {
      setError(err.message || 'No se pudo actualizar la contraseña.');
    } finally {
      setCargando(false);
    }
  };

  const volverASolicitud = () => {
    setPaso(1);
    setMensaje('');
    setError('');
  };

  return (
    <div className="app-canvas relative flex min-h-screen items-center justify-center p-4">
      <div className="absolute right-5 top-5">
        <ThemeToggle />
      </div>
      <div className="w-full max-w-md bg-white rounded-2xl shadow-sm border border-slate-200 p-8">
        <div className="flex flex-col items-center text-center mb-6">
          <div className="w-12 h-12 rounded-xl bg-[#009E6D]/10 text-[#009E6D] flex items-center justify-center mb-3">
            {completado ? (
              <CheckCircle2 className="w-6 h-6" />
            ) : (
              <ShieldCheck className="w-6 h-6" />
            )}
          </div>
          <h1 className="text-xl font-semibold text-slate-900">
            {completado ? 'Contraseña actualizada' : 'Recuperar contraseña'}
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            {completado
              ? 'Ya puedes ingresar al panel con tu nueva contraseña.'
              : paso === 1
                ? 'Te enviaremos un código al correo de tu cuenta administrativa.'
                : 'Ingresa el código recibido y crea una nueva contraseña.'}
          </p>
        </div>

        {error && (
          <div className="mb-4 flex items-center gap-2 rounded-lg bg-red-50 border border-red-200 px-3 py-2.5 text-sm text-red-700">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {mensaje && (
          <div className="mb-4 flex items-center gap-2 rounded-lg bg-[#009E6D]/10 border border-[#009E6D]/20 px-3 py-2.5 text-sm text-[#009E6D]">
            <CheckCircle2 className="w-4 h-4 shrink-0" />
            <span>{mensaje}</span>
          </div>
        )}

        {!completado && paso === 1 && (
          <form onSubmit={manejarSolicitud} className="space-y-4">
            <div>
              <label
                htmlFor="correo-recuperacion"
                className="block text-sm font-medium text-slate-700 mb-1"
              >
                Correo institucional
              </label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  id="correo-recuperacion"
                  type="email"
                  autoComplete="email"
                  required
                  value={correo}
                  onChange={(e) => setCorreo(e.target.value)}
                  placeholder="admin@ut.edu.co"
                  className="w-full pl-9 pr-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#009E6D] focus:border-[#009E6D]"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={cargando}
              className="w-full py-2.5 px-4 rounded-lg bg-[#009E6D] hover:bg-[#00875D] disabled:opacity-60 text-white text-sm font-medium transition-colors cursor-pointer"
            >
              {cargando ? 'Enviando...' : 'Enviar código'}
            </button>
          </form>
        )}

        {!completado && paso === 2 && (
          <form onSubmit={manejarRestablecimiento} className="space-y-4">
            <div>
              <label
                htmlFor="codigo-recuperacion"
                className="block text-sm font-medium text-slate-700 mb-1"
              >
                Código de 6 dígitos
              </label>
              <div className="relative">
                <KeyRound className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  id="codigo-recuperacion"
                  type="text"
                  inputMode="numeric"
                  pattern="[0-9]{6}"
                  maxLength={6}
                  required
                  value={codigo}
                  onChange={(e) => setCodigo(e.target.value)}
                  placeholder="123456"
                  className="w-full pl-9 pr-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#009E6D] focus:border-[#009E6D]"
                />
              </div>
            </div>

            <div>
              <label
                htmlFor="nueva-password"
                className="block text-sm font-medium text-slate-700 mb-1"
              >
                Nueva contraseña
              </label>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  id="nueva-password"
                  type={mostrarNuevaPassword ? 'text' : 'password'}
                  autoComplete="new-password"
                  minLength={8}
                  required
                  value={nuevaPassword}
                  onChange={(e) => setNuevaPassword(e.target.value)}
                  placeholder="Mínimo 8 caracteres"
                  className="w-full pl-9 pr-10 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#009E6D] focus:border-[#009E6D]"
                />
                <button
                  type="button"
                  onClick={() => setMostrarNuevaPassword((mostrar) => !mostrar)}
                  aria-label={
                    mostrarNuevaPassword
                      ? 'Ocultar nueva contraseña'
                      : 'Mostrar nueva contraseña'
                  }
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#009E6D] rounded cursor-pointer"
                >
                  {mostrarNuevaPassword ? (
                    <EyeOff className="w-4 h-4" aria-hidden="true" />
                  ) : (
                    <Eye className="w-4 h-4" aria-hidden="true" />
                  )}
                </button>
              </div>
            </div>

            <div>
              <label
                htmlFor="confirmar-password"
                className="block text-sm font-medium text-slate-700 mb-1"
              >
                Confirmar contraseña
              </label>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  id="confirmar-password"
                  type={mostrarConfirmarPassword ? 'text' : 'password'}
                  autoComplete="new-password"
                  minLength={8}
                  required
                  value={confirmarPassword}
                  onChange={(e) => setConfirmarPassword(e.target.value)}
                  placeholder="Repite la nueva contraseña"
                  className="w-full pl-9 pr-10 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#009E6D] focus:border-[#009E6D]"
                />
                <button
                  type="button"
                  onClick={() =>
                    setMostrarConfirmarPassword((mostrar) => !mostrar)
                  }
                  aria-label={
                    mostrarConfirmarPassword
                      ? 'Ocultar confirmación de contraseña'
                      : 'Mostrar confirmación de contraseña'
                  }
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#009E6D] rounded cursor-pointer"
                >
                  {mostrarConfirmarPassword ? (
                    <EyeOff className="w-4 h-4" aria-hidden="true" />
                  ) : (
                    <Eye className="w-4 h-4" aria-hidden="true" />
                  )}
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={cargando}
              className="w-full py-2.5 px-4 rounded-lg bg-[#009E6D] hover:bg-[#00875D] disabled:opacity-60 text-white text-sm font-medium transition-colors cursor-pointer"
            >
              {cargando ? 'Actualizando...' : 'Actualizar contraseña'}
            </button>
          </form>
        )}

        <div className="mt-6 pt-4 border-t border-slate-100 text-center space-y-3">
          {paso === 2 && !completado && (
            <button
              type="button"
              onClick={volverASolicitud}
              className="block w-full text-sm text-slate-500 hover:text-[#009E6D] transition-colors cursor-pointer"
            >
              Volver a solicitar el código
            </button>
          )}
          <Link
            to="/admin/login"
            className="inline-flex items-center gap-1.5 text-sm text-slate-500 hover:text-[#009E6D] transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            Volver al inicio de sesión
          </Link>
        </div>
      </div>
    </div>
  );
}
