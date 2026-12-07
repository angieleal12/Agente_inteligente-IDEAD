import { AlertCircle, Mail, PhoneCall, Clock } from 'lucide-react';

export function TarjetaSoporte({ contacto }) {
  return (
    <div className="mt-4 space-y-2.5 rounded-xl border border-[var(--border)] bg-[var(--surface-soft)] p-4 shadow-inner">
      <div className="flex items-center gap-2 text-[var(--emerald)] font-semibold text-xs uppercase tracking-wider">
        <AlertCircle size={15} />
        {contacto.dependencia}
      </div>
      <div className="space-y-1.5 text-xs text-slate-600">
        <div className="flex items-center gap-2">
          <Mail size={14} className="text-slate-400 shrink-0" />
          <span>{contacto.correo}</span>
        </div>
        <div className="flex items-center gap-2">
          <PhoneCall size={14} className="text-slate-400 shrink-0" />
          <span>{contacto.whatsapp}</span>
        </div>
        <div className="flex items-center gap-2">
          <Clock size={14} className="text-slate-500 shrink-0" />
          <span className="text-slate-500">{contacto.horario}</span>
        </div>
      </div>
    </div>
  );
}