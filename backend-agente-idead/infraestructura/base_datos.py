import os
from contextlib import contextmanager
from typing import Iterator

from dotenv import load_dotenv
from psycopg2.extensions import connection as PsycopgConnection
from psycopg2.pool import ThreadedConnectionPool


class GestorBaseDatos:
    def __init__(self, minconn: int = 1, maxconn: int = 10) -> None:
        load_dotenv()
        db_password = os.getenv("POSTGRES_PASSWORD")
        if not db_password:
            raise RuntimeError("POSTGRES_PASSWORD no está configurada en el archivo .env.")

        self._pool = ThreadedConnectionPool(
            minconn,
            maxconn,
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=int(os.getenv("POSTGRES_PORT", "5432")),
            dbname=os.getenv("POSTGRES_DB", "agente_idead_db"),
            user=os.getenv("POSTGRES_USER", "idead_admin"),
            password=db_password,
        )

    @contextmanager
    def obtener_conexion(self) -> Iterator[PsycopgConnection]:
        conexion = self._pool.getconn()
        try:
            yield conexion
        except Exception:
            conexion.rollback()
            raise
        finally:
            self._pool.putconn(conexion)

    def cerrar_pool(self) -> None:
        self._pool.closeall()
