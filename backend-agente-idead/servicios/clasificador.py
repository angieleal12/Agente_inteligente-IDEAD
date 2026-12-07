from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional

from dominio.historial import Turno


@dataclass(frozen=True)
class Prediccion:
    reconocido: bool
    intencion: str
    confianza: float
    respuesta: Optional[str] = None


class Clasificador(ABC):
    def recargar(self) -> None:
        """Recarga el modelo en memoria cuando cambia la base de conocimiento."""
        pass
    @abstractmethod
    def predecir(
        self,
        texto: str,
        contexto: Optional[List[Turno]] = None,
    ) -> Prediccion:
        """Clasifica el mensaje del usuario apoyándose en el historial reciente."""
        raise NotImplementedError
class ClasificadorConRespaldo(Clasificador):
    def recargar(self) -> None:
        self._principal.recargar()
        self._respaldo.recargar()
    def __init__(self, principal: Clasificador, respaldo: Clasificador) -> None:
        self._principal = principal
        self._respaldo = respaldo

    def predecir(
        self,
        texto: str,
        contexto: Optional[List[Turno]] = None,
    ) -> Prediccion:
        try:
            return self._principal.predecir(texto, contexto)
        except Exception as error:
            print(f"Motor principal no disponible ({type(error).__name__}), usando respaldo local...")
            return self._respaldo.predecir(texto, contexto)