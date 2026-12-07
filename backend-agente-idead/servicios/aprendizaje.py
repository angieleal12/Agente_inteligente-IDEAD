"""Servicio de aprendizaje supervisado (Human-in-the-Loop) para el Agente IDEAD."""

import re
import unicodedata
from typing import Dict, List, Optional

from dominio.puertos.repositorio_conocimiento import RepositorioConocimiento
from dominio.puertos.repositorio_consultas import RepositorioConsultas
from servicios.clasificador import Clasificador


class ServicioAprendizaje:
    def __init__(
        self,
        repositorio_conocimiento: RepositorioConocimiento,
        repositorio_consultas: RepositorioConsultas,
        clasificador: Clasificador,
    ) -> None:
        self._repositorio_conocimiento = repositorio_conocimiento
        self._repositorio_consultas = repositorio_consultas
        self._clasificador = clasificador

    def _normalizar_tag(self, tag: str) -> str:
        texto = tag.strip().lower()
        texto = unicodedata.normalize("NFD", texto)
        texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
        texto = re.sub(r"[^a-z0-9]+", "_", texto).strip("_")
        return texto

    def listar_intenciones(self) -> List[Dict]:
        return self._repositorio_conocimiento.listar_intenciones_resumen()

    def aprender_en_intencion_existente(
        self, consulta_id: int, intencion_id: int, patron: str
    ) -> Dict:
        patron_limpio = patron.strip()
        if len(patron_limpio) < 3:
            raise ValueError("El patrón debe tener al menos 3 caracteres.")

        resultado = self._repositorio_consultas.asociar_patron_y_resolver(
            consulta_id=consulta_id,
            intencion_id=intencion_id,
            patron=patron_limpio,
        )
        self._repositorio_conocimiento.cargar_conocimiento()
        self._clasificador.recargar()
        return resultado

    def aprender_nueva_intencion(
        self,
        consulta_id: int,
        tag: str,
        tema: Optional[str],
        respuesta: str,
        patrones: List[str],
    ) -> Dict:
        tag_limpio = self._normalizar_tag(tag)
        respuesta_limpia = respuesta.strip()
        patrones_limpios = [p.strip() for p in patrones if p and p.strip()]

        if not tag_limpio:
            raise ValueError("Debes indicar un identificador (tag) válido para la intención.")
        if len(respuesta_limpia) < 10:
            raise ValueError("La respuesta oficial debe tener al menos 10 caracteres.")
        if not patrones_limpios:
            raise ValueError("Debes incluir al menos una frase o patrón de ejemplo.")

        resultado = self._repositorio_consultas.crear_intencion_y_resolver(
            consulta_id=consulta_id,
            tag=tag_limpio,
            tema=tema.strip() if tema and tema.strip() else None,
            respuesta=respuesta_limpia,
            patrones=patrones_limpios,
        )
        self._repositorio_conocimiento.cargar_conocimiento()
        self._clasificador.recargar()
        return resultado