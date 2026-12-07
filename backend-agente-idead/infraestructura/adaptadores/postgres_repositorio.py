from typing import Dict, List, Optional

from dominio.entidades import ContactoSoporte, IntencionMoodle
from dominio.puertos.repositorio_conocimiento import RepositorioConocimiento
from infraestructura.base_datos import GestorBaseDatos


class RepositorioConocimientoPostgres(RepositorioConocimiento):
    def __init__(self, db: GestorBaseDatos) -> None:
        self._db = db
        self._intenciones: List[IntencionMoodle] = []
        self._mapa_respuestas: Dict[str, str] = {}
        self._contacto_soporte: Optional[ContactoSoporte] = None
        self.cargar_conocimiento()

    def cargar_conocimiento(self) -> None:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT dependencia, correo, whatsapp, horario, mensaje_escalamiento
                    FROM soporte_config
                    ORDER BY id ASC
                    LIMIT 1;
                    """
                )
                fila_soporte = cursor.fetchone()
                if fila_soporte:
                    self._contacto_soporte = ContactoSoporte(
                        dependencia=fila_soporte[0],
                        correo=fila_soporte[1],
                        whatsapp=fila_soporte[2],
                        horario=fila_soporte[3],
                        mensaje_escalamiento=fila_soporte[4],
                    )

                cursor.execute(
                    """
                    SELECT id, tag, respuesta
                    FROM intenciones
                    WHERE activo = TRUE
                    ORDER BY id ASC;
                    """
                )
                filas_intenciones = cursor.fetchall()
                nuevas_intenciones = []
                nuevas_respuestas = {}

                for intencion_id, tag, respuesta in filas_intenciones:
                    cursor.execute(
                        "SELECT texto FROM patrones WHERE intencion_id = %s;",
                        (intencion_id,),
                    )
                    patrones = [fila[0] for fila in cursor.fetchall()]
                    nuevas_intenciones.append(
                        IntencionMoodle(
                            tag=tag,
                            patrones=patrones,
                            respuesta=respuesta,
                        )
                    )
                    nuevas_respuestas[tag] = respuesta

        self._intenciones = nuevas_intenciones
        self._mapa_respuestas = nuevas_respuestas

    def listar_intenciones_resumen(self) -> List[Dict]:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, tag, tema, respuesta
                    FROM intenciones
                    WHERE activo = TRUE
                    ORDER BY tag ASC;
                    """
                )
                return [
                    {
                        "id": fila[0],
                        "tag": fila[1],
                        "tema": fila[2] or "",
                        "respuesta": fila[3],
                    }
                    for fila in cursor.fetchall()
                ]

    @property
    def intenciones(self) -> List[IntencionMoodle]:
        return self._intenciones

    @property
    def contacto_soporte(self) -> ContactoSoporte:
        if not self._contacto_soporte:
            raise RuntimeError(
                "El contacto de soporte no ha sido inicializado en PostgreSQL."
            )
        return self._contacto_soporte

    def obtener_respuesta_por_tag(self, tag: str) -> Optional[str]:
        return self._mapa_respuestas.get(tag)
