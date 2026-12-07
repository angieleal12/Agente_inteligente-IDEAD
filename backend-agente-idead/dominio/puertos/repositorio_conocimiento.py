from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from dominio.entidades import ContactoSoporte, IntencionMoodle


class RepositorioConocimiento(ABC):
    @abstractmethod
    def cargar_conocimiento(self) -> None:
        pass

    @abstractmethod
    def listar_intenciones_resumen(self) -> List[Dict]:
        pass

    @property
    @abstractmethod
    def intenciones(self) -> List[IntencionMoodle]:
        pass

    @property
    @abstractmethod
    def contacto_soporte(self) -> ContactoSoporte:
        pass

    @abstractmethod
    def obtener_respuesta_por_tag(self, tag: str) -> Optional[str]:
        pass