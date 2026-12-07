from abc import ABC, abstractmethod
from typing import Dict, List, Optional


class RepositorioConsultas(ABC):
    @abstractmethod
    def registrar_consulta_pendiente(self, sesion_id: str, pregunta: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def listar_consultas_pendientes(self) -> List[Dict]:
        raise NotImplementedError

    @abstractmethod
    def actualizar_estado_consulta(
        self, consulta_id: int, estado: str
    ) -> Optional[Dict]:
        raise NotImplementedError

    @abstractmethod
    def eliminar_consulta(self, consulta_id: int) -> Optional[int]:
        raise NotImplementedError

    @abstractmethod
    def asociar_patron_y_resolver(
        self, consulta_id: int, intencion_id: int, patron: str
    ) -> Dict:
        raise NotImplementedError

    @abstractmethod
    def crear_intencion_y_resolver(
        self,
        consulta_id: int,
        tag: str,
        tema: Optional[str],
        respuesta: str,
        patrones: List[str],
    ) -> Dict:
        raise NotImplementedError
