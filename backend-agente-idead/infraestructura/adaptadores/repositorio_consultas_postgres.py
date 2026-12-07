from typing import Dict, List, Optional

import psycopg2

from dominio.puertos.repositorio_consultas import RepositorioConsultas
from infraestructura.base_datos import GestorBaseDatos


class RepositorioConsultasPostgres(RepositorioConsultas):
    def __init__(self, db: GestorBaseDatos) -> None:
        self._db = db

    def registrar_consulta_pendiente(self, sesion_id: str, pregunta: str) -> None:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO consultas_pendientes (sesion_id, pregunta_docente)
                    VALUES (%s, %s);
                    """,
                    (sesion_id, pregunta),
                )
                conexion.commit()

    def listar_consultas_pendientes(self) -> List[Dict]:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, sesion_id, pregunta_docente, estado, creado_en
                    FROM consultas_pendientes
                    ORDER BY creado_en DESC;
                    """
                )
                return [
                    {
                        "id": fila[0],
                        "sesion_id": fila[1],
                        "pregunta": fila[2],
                        "estado": fila[3],
                        "fecha_creacion": fila[4].isoformat() if fila[4] else None,
                    }
                    for fila in cursor.fetchall()
                ]

    def actualizar_estado_consulta(
        self, consulta_id: int, estado: str
    ) -> Optional[Dict]:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE consultas_pendientes
                    SET estado = %s
                    WHERE id = %s
                    RETURNING id, estado;
                    """,
                    (estado, consulta_id),
                )
                actualizada = cursor.fetchone()
                if not actualizada:
                    conexion.rollback()
                    return None

                conexion.commit()
                return {"id": actualizada[0], "estado": actualizada[1]}

    def eliminar_consulta(self, consulta_id: int) -> Optional[int]:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM consultas_pendientes
                    WHERE id = %s
                    RETURNING id;
                    """,
                    (consulta_id,),
                )
                eliminada = cursor.fetchone()
                if not eliminada:
                    conexion.rollback()
                    return None

                conexion.commit()
                return eliminada[0]

    def asociar_patron_y_resolver(
        self, consulta_id: int, intencion_id: int, patron: str
    ) -> Dict:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT tag, respuesta FROM intenciones WHERE id = %s AND activo = TRUE;",
                    (intencion_id,),
                )
                fila_intencion = cursor.fetchone()
                if not fila_intencion:
                    raise LookupError(
                        "La intención seleccionada no existe o está inactiva."
                    )

                tag, respuesta_oficial = fila_intencion
                cursor.execute(
                    "INSERT INTO patrones (intencion_id, texto) VALUES (%s, %s);",
                    (intencion_id, patron),
                )
                cursor.execute(
                    """
                    UPDATE consultas_pendientes
                    SET estado = 'resuelta', respuesta_sugerida = %s
                    WHERE id = %s
                    RETURNING id, estado;
                    """,
                    (respuesta_oficial, consulta_id),
                )
                actualizada = cursor.fetchone()
                if not actualizada:
                    raise LookupError(
                        "No se encontró la consulta pendiente indicada."
                    )

                conexion.commit()
                return {
                    "consulta_id": actualizada[0],
                    "estado": actualizada[1],
                    "intencion_tag": tag,
                    "patron_agregado": patron,
                }

    def crear_intencion_y_resolver(
        self,
        consulta_id: int,
        tag: str,
        tema: Optional[str],
        respuesta: str,
        patrones: List[str],
    ) -> Dict:
        try:
            with self._db.obtener_conexion() as conexion:
                with conexion.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO intenciones (tag, tema, respuesta, activo)
                        VALUES (%s, %s, %s, TRUE)
                        RETURNING id;
                        """,
                        (tag, tema, respuesta),
                    )
                    nueva_intencion_id = cursor.fetchone()[0]

                    for texto_patron in patrones:
                        cursor.execute(
                            "INSERT INTO patrones (intencion_id, texto) VALUES (%s, %s);",
                            (nueva_intencion_id, texto_patron),
                        )

                    cursor.execute(
                        """
                        UPDATE consultas_pendientes
                        SET estado = 'resuelta', respuesta_sugerida = %s
                        WHERE id = %s
                        RETURNING id, estado;
                        """,
                        (respuesta, consulta_id),
                    )
                    actualizada = cursor.fetchone()
                    if not actualizada:
                        raise LookupError(
                            "No se encontró la consulta pendiente indicada."
                        )

                    conexion.commit()
                    return {
                        "consulta_id": actualizada[0],
                        "estado": actualizada[1],
                        "intencion_id": nueva_intencion_id,
                        "intencion_tag": tag,
                        "patrones_agregados": len(patrones),
                    }
        except psycopg2.errors.UniqueViolation as error:
            raise ValueError(
                f"Ya existe una intención registrada con el tag '{tag}'."
            ) from error
