from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Optional


class RepositorioAdmin(ABC):
    @abstractmethod
    def obtener_admin_por_correo(self, correo: str) -> Optional[Dict]:
        raise NotImplementedError

    @abstractmethod
    def verificar_admin_activo(self, usuario_id: int) -> bool:
        raise NotImplementedError

    @abstractmethod
    def obtener_admin_activo_por_correo(self, correo: str) -> Optional[Dict]:
        raise NotImplementedError

    @abstractmethod
    def guardar_token_recuperacion(
        self, usuario_id: int, token_hash: str, expira_en: datetime
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def restablecer_password_con_token(
        self, token_hash: str, nuevo_password_hash: str
    ) -> bool:
        raise NotImplementedError

    @abstractmethod
    def crear_admin(
        self, nombre: str, correo: str, password_hash: str
    ) -> Optional[int]:
        raise NotImplementedError
