import time
from dominio.entidades import (
    ContactoSoporteDTO,
    PeticionChatDTO,
    RespuestaChatDTO,
)
from servicios.motor_nlp import MotorClasificadorNLP
from servicios.repositorio import RepositorioCorpusJSON


class OrquestadorAgenteIDEAD:
    def __init__(
        self,
        motor_nlp: MotorClasificadorNLP,
        repositorio: RepositorioCorpusJSON,
        max_intentos_fallidos: int = 2,
    ) -> None:
        self._motor_nlp: MotorClasificadorNLP = motor_nlp
        self._repositorio: RepositorioCorpusJSON = repositorio
        self._max_intentos: int = max_intentos_fallidos

    def procesar_consulta(self, peticion: PeticionChatDTO) -> RespuestaChatDTO:
        inicio = time.perf_counter()
        try:
            prediccion = self._motor_nlp.clasificar(peticion.mensaje)
            tiempo_ms = round((time.perf_counter() - inicio) * 1000, 2)

            if prediccion.reconocido and prediccion.respuesta_asociada:
                return RespuestaChatDTO(
                    exito=True,
                    intencion=prediccion.tag_intencion,
                    confianza=prediccion.confianza,
                    respuesta=prediccion.respuesta_asociada,
                    intentos_fallidos=0,
                    escalar_humano=False,
                    contacto_soporte=None,
                    tiempo_respuesta_ms=tiempo_ms,
                )

            nuevos_fallos = peticion.intentos_fallidos + 1

            if nuevos_fallos >= self._max_intentos:
                contacto = self._repositorio.contacto_soporte
                return RespuestaChatDTO(
                    exito=False,
                    intencion="escalamiento_soporte_upmt",
                    confianza=prediccion.confianza,
                    respuesta=contacto.mensaje_escalamiento,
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
                respuesta=(
                    "No logré identificar tu consulta. Recuerda que en esta prueba piloto "
                    "puedo orientarte exclusivamente sobre cómo configurar un foro o subir "
                    "un archivo en Moodle 3.9 (Tu Aula Virtual). ¿Podrías reformular tu pregunta?"
                ),
                intentos_fallidos=nuevos_fallos,
                escalar_humano=False,
                contacto_soporte=None,
                tiempo_respuesta_ms=tiempo_ms,
            )

        except Exception:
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