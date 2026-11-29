import json
from pathlib import Path
from typing import Dict, List, Optional
from dominio.entidades import ContactoSoporte, IntencionMoodle


class RepositorioCorpusJSON:
    def __init__(self, ruta_json: str = "corpus_moodle.json") -> None:
        self._ruta_archivo: Path = Path(ruta_json)
        self._intenciones: List[IntencionMoodle] = []
        self._mapa_respuestas: Dict[str, str] = {}
        self._contacto_soporte: Optional[ContactoSoporte] = None
        self.cargar_conocimiento()

    def cargar_conocimiento(self) -> None:
        if not self._ruta_archivo.exists():
            raise FileNotFoundError(f"No se encontró el corpus en {self._ruta_archivo}")

        with open(self._ruta_archivo, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        info_upmt = datos.get("soporte_upmt", {})
        self._contacto_soporte = ContactoSoporte(
            dependencia="Unidad de Pedagogía y Mediaciones Tecnológicas (UPMT) - IDEAD",
            correo=info_upmt.get("correo", "upmt@ut.edu.co"),
            whatsapp=info_upmt.get("whatsapp", "+57 300 000 0000"),
            horario=info_upmt.get("horario", "Lunes a viernes 8:00 a.m. - 6:00 p.m."),
            mensaje_escalamiento=info_upmt.get("mensaje", ""),
        )

        self._intenciones.clear()
        self._mapa_respuestas.clear()

        for item in datos.get("intents", []):
            intencion = IntencionMoodle(
                tag=item["tag"],
                patrones=item["patterns"],
                respuesta=item["response"],
            )
            self._intenciones.append(intencion)
            self._mapa_respuestas[intencion.tag] = intencion.respuesta

    @property
    def intenciones(self) -> List[IntencionMoodle]:
        return self._intenciones

    @property
    def contacto_soporte(self) -> ContactoSoporte:
        if not self._contacto_soporte:
            raise RuntimeError("El contacto de soporte no ha sido inicializado.")
        return self._contacto_soporte

    def obtener_respuesta_por_tag(self, tag: str) -> Optional[str]:
        return self._mapa_respuestas.get(tag)