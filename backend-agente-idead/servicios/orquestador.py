import time
from typing import Optional

from dominio.entidades import (
    ContactoSoporteDTO,
    PeticionChatDTO,
    RespuestaChatDTO,
)
from dominio.historial import Historial
from servicios.clasificador import Clasificador
from dominio.puertos.repositorio_conocimiento import RepositorioConocimiento


class Orquestador:
    def __init__(
        self,
        clasificador: Clasificador,
        repositorio: RepositorioConocimiento,
        historial: Historial,
        max_intentos: int = 2,
    ) -> None:
        self._clasificador = clasificador
        self._repositorio = repositorio
        self._historial = historial
        self._max_intentos = max_intentos

        
    def _obtener_sesion(self, peticion: PeticionChatDTO) -> str:
        return peticion.sesion_id.strip()

    def _tema_desde_intencion(self, intencion: str) -> Optional[str]:
        if intencion.startswith("foro"):
            return "foro"
        if intencion.startswith("archivo"):
            return "archivo"
        return None

    def procesar_consulta(self, peticion: PeticionChatDTO) -> RespuestaChatDTO:
        inicio = time.perf_counter()
        sesion_id = self._obtener_sesion(peticion)

        try:
            contexto = self._historial.recientes(sesion_id)
            prediccion = self._clasificador.predecir(peticion.mensaje, contexto)
            tiempo_ms = round((time.perf_counter() - inicio) * 1000, 2)

            if prediccion.reconocido and prediccion.respuesta:
                tema = self._tema_desde_intencion(prediccion.intencion)
                self._historial.agregar(
                    sesion_id, "usuario", peticion.mensaje, prediccion.intencion, tema
                )
                self._historial.agregar(
                    sesion_id, "asistente", prediccion.respuesta, prediccion.intencion, tema
                )
                if prediccion.intencion == "despedida":
                    self._historial.limpiar(sesion_id)

                return RespuestaChatDTO(
                    exito=True,
                    intencion=prediccion.intencion,
                    confianza=prediccion.confianza,
                    respuesta=prediccion.respuesta,
                    intentos_fallidos=0,
                    escalar_humano=False,
                    contacto_soporte=None,
                    tiempo_respuesta_ms=tiempo_ms,
                )

            nuevos_fallos = peticion.intentos_fallidos + 1
            if nuevos_fallos >= self._max_intentos:
                
                contacto = self._repositorio.contacto_soporte
                mensaje_soporte = (
                    "De momento tu pregunta no la puedo responder, comunícate con el personal "
                    "de la UPMT en los siguientes canales:"
                )
                return RespuestaChatDTO(
                    exito=False,
                    intencion="escalamiento_soporte_upmt",
                    confianza=prediccion.confianza,
                    respuesta=mensaje_soporte,
                    intentos_fallidos=nuevos_fallos,
                    escalar_humano=True,
                    contacto_soporte=ContactoSoporteDTO(
                        dependencia=contacto.dependencia,
                        correo=contacto.correo,
                        whatsapp=contacto.whatsapp,
                        horario=contacto.horario,
                    ),
                    tiempo_respuesta_ms=tiempo_ms,
                )

            return RespuestaChatDTO(
                exito=False,
                intencion="no_identificada_intento_1",
                confianza=prediccion.confianza,
                respuesta="¡Ups! No te he entendido, escribe nuevamente tu pregunta.",
                intentos_fallidos=nuevos_fallos,
                escalar_humano=False,
                contacto_soporte=None,
                tiempo_respuesta_ms=tiempo_ms,
            )

        except Exception as error:
            print(f"ERROR EN ORQUESTADOR: {type(error).__name__} -> {error}")
            return RespuestaChatDTO(
                exito=False,
                intencion="error_controlado_servidor",
                confianza=0.0,
                respuesta="Se presentó un inconveniente procesando la solicitud. Intenta nuevamente.",
                intentos_fallidos=peticion.intentos_fallidos,
                escalar_humano=False,
                contacto_soporte=None,
                tiempo_respuesta_ms=0.0,
            )