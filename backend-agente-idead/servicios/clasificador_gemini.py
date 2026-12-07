import os
from typing import List, Optional
from google import genai
from google.genai import types
from pydantic import BaseModel

from dominio.historial import Turno
from servicios.clasificador import Clasificador, Prediccion
from servicios.repositorio import RepositorioCorpusJSON
from servicios.seguridad import SanitizadorSeguridad


class _RespuestaModelo(BaseModel):
    reconocido: bool
    intencion: str
    respuesta: str


class ClasificadorGemini(Clasificador):
    def __init__(
        self,
        repositorio: RepositorioCorpusJSON,
        sanitizador: Optional[SanitizadorSeguridad] = None,
        modelo: str = "gemini-3.8-flash",
    ) -> None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("Falta configurar la variable GEMINI_API_KEY en el archivo .env")

        self._cliente = genai.Client(api_key=api_key)
        self._modelo = modelo
        self._sanitizador = sanitizador
        self._instruccion_sistema = self._construir_instruccion(repositorio)
        self.precision_porcentaje: float = 95.0

    def _construir_instruccion(self, repositorio: RepositorioCorpusJSON) -> str:
        bloques = []
        for item in repositorio.intenciones:
            bloques.append(f"- Tag: {item.tag}\n  Info: {item.respuesta}")
        conocimiento = "\n".join(bloques)

        return (
            "Eres el asistente virtual de la UPMT (Universidad del Tolima - IDEAD) para "
            "acompañar a los docentes en Tu Aula Virtual (Moodle 3.9). "
            "Responde siempre en español de Colombia, con trato cercano y profesional ('profe'), "
            "de forma clara, natural y sin incluir marcas raras como ''.\n\n"
            "Reglas:\n"
            "1. Responde únicamente con base en la información de foros y archivos que tienes abajo.\n"
            "2. Usa el historial de la conversación para entender preguntas cortas o de seguimiento "
            "(por ejemplo, si ya venían hablando de un foro y preguntan 'tipos de calificación?', "
            "responde directamente sobre la calificación del foro).\n"
            "3. Si el docente escribe algo muy ambiguo como 'no' o 'qué?', pídele aclaración "
            "de forma natural según lo último que hablaron (marca reconocido=true e intencion='aclaracion_contextual').\n"
            "4. Si la consulta se sale por completo de foros o archivos en Moodle 3.9, marca "
            "reconocido=false e intencion='no_identificada'.\n\n"
            f"Base de conocimiento:\n{conocimiento}"
        )

    def _limpiar_entrada(self, texto: str) -> str:
        if self._sanitizador is None:
            return texto.strip()
        return self._sanitizador.ocultar_datos_sensibles(texto).strip()

    def _formatear_historial(self, contexto: Optional[List[Turno]]) -> str:
        if not contexto:
            return "Sin historial previo."
        lineas = [f"{t.rol}: {t.mensaje}" for t in contexto]
        return "\n".join(lineas)

    def predecir(
        self,
        texto: str,
        contexto: Optional[List[Turno]] = None,
    ) -> Prediccion:
        mensaje_seguro = self._limpiar_entrada(texto)
        if not mensaje_seguro:
            return Prediccion(False, "no_identificada", 0.0, None)

        prompt_usuario = (
            f"Historial reciente:\n{self._formatear_historial(contexto)}\n\n"
            f"Mensaje actual del docente:\n{mensaje_seguro}"
        )

        respuesta = self._cliente.models.generate_content(
            model=self._modelo,
            contents=prompt_usuario,
            config=types.GenerateContentConfig(
                system_instruction=self._instruccion_sistema,
                response_mime_type="application/json",
                response_schema=_RespuestaModelo,
                temperature=0.2,
            ),
        )

        datos = _RespuestaModelo.model_validate_json(respuesta.text)
        return Prediccion(
            reconocido=datos.reconocido,
            intencion=datos.intencion,
            confianza=0.95 if datos.reconocido else 0.0,
            respuesta=datos.respuesta if datos.reconocido else None,
        )