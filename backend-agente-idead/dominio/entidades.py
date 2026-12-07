from dataclasses import dataclass
from typing import List, Optional
from pydantic import BaseModel, Field


@dataclass(frozen=True)
class ContactoSoporte:
    dependencia: str
    correo: str
    whatsapp: str
    horario: str
    mensaje_escalamiento: str


@dataclass(frozen=True)
class IntencionMoodle:
    tag: str
    patrones: List[str]
    respuesta: str


@dataclass(frozen=True)
class ResultadoPrediccion:
    reconocido: bool
    tag_intencion: str
    confianza: float
    respuesta_asociada: Optional[str]


class PeticionChatDTO(BaseModel):
    sesion_id: str = Field(..., min_length=1, max_length=100)
    mensaje: str = Field(..., min_length=1, max_length=500)
    intentos_fallidos: int = Field(default=0, ge=0)

class ContactoSoporteDTO(BaseModel):
    dependencia: str
    correo: str
    whatsapp: str
    horario: str


class RespuestaChatDTO(BaseModel):
    exito: bool
    intencion: str
    confianza: float
    respuesta: str
    intentos_fallidos: int
    escalar_humano: bool
    contacto_soporte: Optional[ContactoSoporteDTO] = None
    tiempo_respuesta_ms: float
class ConsultaPendienteDTO(BaseModel):
    sesion_id: str
    pregunta: str = Field(..., min_length=5, max_length=500)