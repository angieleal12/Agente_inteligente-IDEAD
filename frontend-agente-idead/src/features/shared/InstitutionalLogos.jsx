import logoUniversidad from '../../assets/UT.png';
import logoIdead from '../../assets/idead.png';

export function InstitutionalLogos({ compacto = false }) {
  return (
    <div
      className={`brand-lockup ${compacto ? 'brand-lockup-compact' : ''}`}
      role="group"
      aria-label="Universidad del Tolima e IDEAD"
    >
      <img
        src={logoUniversidad}
        alt="Universidad del Tolima"
        className="brand-logo-universidad"
      />
      <span className="brand-divider" aria-hidden="true" />
      <img src={logoIdead} alt="IDEAD en los territorios" className="brand-logo-idead" />
    </div>
  );
}
