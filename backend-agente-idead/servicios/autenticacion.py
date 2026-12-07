import os
from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash

from dominio.puertos.repositorio_admin import RepositorioAdmin

load_dotenv()


class ServicioAutenticacion:
    """Gestiona el cifrado de contraseñas, tokens JWT y protección de rutas del panel admin."""

    def __init__(self, repositorio: Optional[RepositorioAdmin] = None) -> None:
        secret_key = os.getenv("JWT_SECRET_KEY")
        if not secret_key or len(secret_key) < 32:
            raise RuntimeError(
                "JWT_SECRET_KEY no está configurada o es demasiado corta."
            )

        self._repositorio = repositorio
        self._secret_key = secret_key
        self._algoritmo = "HS256"
        self._expiracion_minutos = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))
        self._hasher = PasswordHash.recommended()
        self._esquema_bearer = HTTPBearer()

    def encriptar_password(self, password_plano: str) -> str:
        return self._hasher.hash(password_plano)

    def verificar_password(self, password_plano: str, password_hash: str) -> bool:
        return self._hasher.verify(password_plano, password_hash)

    def generar_token(self, usuario_id: int, correo: str) -> str:
        expiracion = datetime.now(timezone.utc) + timedelta(
            minutes=self._expiracion_minutos
        )
        payload = {
            "sub": str(usuario_id),
            "correo": correo,
            "rol": "admin",
            "type": "access",
            "exp": expiracion,
        }
        return jwt.encode(payload, self._secret_key, algorithm=self._algoritmo)

    def interceptar_peticion(
        self,
        request: Request,
        credenciales: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    ) -> dict:
        token = credenciales.credentials
        try:
            payload = jwt.decode(
                token, self._secret_key, algorithms=[self._algoritmo]
            )
            if payload.get("rol") != "admin" or payload.get("type") != "access":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Permisos insuficientes para acceder a este recurso.",
                )

            try:
                usuario_id = int(payload.get("sub", ""))
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token inválido o alterado.",
                )

            if self._repositorio is None or not self._repositorio.verificar_admin_activo(
                usuario_id
            ):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Tu cuenta fue desactivada o ya no existe.",
                )

            request.state.usuario_actual = payload
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Tu sesión ha expirado. Inicia sesión nuevamente.",
            )
        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido o alterado.",
            )