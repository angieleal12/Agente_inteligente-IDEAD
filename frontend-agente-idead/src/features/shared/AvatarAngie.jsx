import { useState } from 'react';
import { Bot } from 'lucide-react';
import avatarAngie from '../../assets/angie-avatar.png';

export function AvatarAngie({ grande = false }) {
  const [errorCarga, setErrorCarga] = useState(false);

  return (
    <div
      className={`angie-avatar ${grande ? 'angie-avatar-large' : ''}`}
      aria-label="Angie IA"
    >
      {errorCarga ? (
        <Bot className={grande ? 'h-10 w-10' : 'h-4 w-4'} aria-hidden="true" />
      ) : (
        <img
          src={avatarAngie}
          alt="Avatar de Angie IA"
          onError={() => setErrorCarga(true)}
          className="h-full w-full object-cover object-top"
        />
      )}
    </div>
  );
}
