from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Turno:
    rol: str
    mensaje: str
    intencion: Optional[str] = None
    tema: Optional[str] = None


class Historial:
    def __init__(self, limite_turnos: int = 10) -> None:
        self._limite = limite_turnos
        self._sesiones: Dict[str, List[Turno]] = {}

    def agregar(
        self,
        sesion_id: str,
        rol: str,
        mensaje: str,
        intencion: Optional[str] = None,
        tema: Optional[str] = None,
    ) -> None:
        turnos = self._sesiones.setdefault(sesion_id, [])
        turnos.append(Turno(rol=rol, mensaje=mensaje, intencion=intencion, tema=tema))
        if len(turnos) > self._limite:
            self._sesiones[sesion_id] = turnos[-self._limite :]

    def recientes(self, sesion_id: str, cantidad: int = 4) -> List[Turno]:
        return self._sesiones.get(sesion_id, [])[-cantidad:]

    def ultimo_tema(self, sesion_id: str) -> Optional[str]:
        for turno in reversed(self._sesiones.get(sesion_id, [])):
            if turno.tema:
                return turno.tema
        return None

    def limpiar(self, sesion_id: str) -> None:
        self._sesiones.pop(sesion_id, None)