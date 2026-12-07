from datetime import datetime
from typing import Dict, Optional

from dominio.puertos.repositorio_admin import RepositorioAdmin
from infraestructura.base_datos import GestorBaseDatos


class RepositorioAdminPostgres(RepositorioAdmin):
    def __init__(self, db: GestorBaseDatos) -> None:
        self._db = db

    def obtener_admin_por_correo(self, correo: str) -> Optional[Dict]:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, nombre, correo, password_hash, activo
                    FROM usuarios_admin
                    WHERE correo = %s;
                    """,
                    (correo,),
                )
                fila = cursor.fetchone()
                if not fila:
                    return None
                return {
                    "id": fila[0],
                    "nombre": fila[1],
                    "correo": fila[2],
                    "password_hash": fila[3],
                    "activo": fila[4],
                }

    def verificar_admin_activo(self, usuario_id: int) -> bool:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT activo FROM usuarios_admin WHERE id = %s;",
                    (usuario_id,),
                )
                fila = cursor.fetchone()
                return bool(fila and fila[0])

    def obtener_admin_activo_por_correo(self, correo: str) -> Optional[Dict]:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, nombre, correo
                    FROM usuarios_admin
                    WHERE correo = %s AND activo = TRUE;
                    """,
                    (correo,),
                )
                fila = cursor.fetchone()
                if not fila:
                    return None
                return {"id": fila[0], "nombre": fila[1], "correo": fila[2]}

    def guardar_token_recuperacion(
        self, usuario_id: int, token_hash: str, expira_en: datetime
    ) -> None:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE tokens_recuperacion
                    SET usado = TRUE
                    WHERE usuario_id = %s AND usado = FALSE;
                    """,
                    (usuario_id,),
                )
                cursor.execute(
                    """
                    INSERT INTO tokens_recuperacion (usuario_id, token_hash, expira_en)
                    VALUES (%s, %s, %s);
                    """,
                    (usuario_id, token_hash, expira_en),
                )
                conexion.commit()

    def restablecer_password_con_token(
        self, token_hash: str, nuevo_password_hash: str
    ) -> bool:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT t.id, t.usuario_id
                    FROM tokens_recuperacion t
                    INNER JOIN usuarios_admin u ON u.id = t.usuario_id
                    WHERE t.token_hash = %s
                      AND t.usado = FALSE
                      AND t.expira_en > NOW()
                      AND u.activo = TRUE
                    FOR UPDATE;
                    """,
                    (token_hash,),
                )
                fila = cursor.fetchone()
                if not fila:
                    conexion.rollback()
                    return False

                token_id, usuario_id = fila
                cursor.execute(
                    "UPDATE usuarios_admin SET password_hash = %s WHERE id = %s;",
                    (nuevo_password_hash, usuario_id),
                )
                cursor.execute(
                    "UPDATE tokens_recuperacion SET usado = TRUE WHERE id = %s;",
                    (token_id,),
                )
                conexion.commit()
                return True

    def crear_admin(
        self, nombre: str, correo: str, password_hash: str
    ) -> Optional[int]:
        with self._db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO usuarios_admin (nombre, correo, password_hash)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (correo) DO NOTHING
                    RETURNING id;
                    """,
                    (nombre, correo, password_hash),
                )
                resultado = cursor.fetchone()
                conexion.commit()
                return resultado[0] if resultado else None
