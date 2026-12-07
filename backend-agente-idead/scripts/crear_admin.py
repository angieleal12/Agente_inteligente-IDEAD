
"""Script CLI para registrar el administrador inicial del panel UPMT en PostgreSQL."""

from getpass import getpass
from dotenv import load_dotenv
from servicios.autenticacion import ServicioAutenticacion
from infraestructura.adaptadores.repositorio_admin_postgres import (
    RepositorioAdminPostgres,
)
from infraestructura.base_datos import GestorBaseDatos


load_dotenv()


class CreadorAdminInicial:

    def __init__(self, repositorio: RepositorioAdminPostgres) -> None:
        self._auth = ServicioAutenticacion()
        self._repo = repositorio

    def ejecutar(self) -> None:
        print("=== Registro de Administrador Inicial (UPMT - IDEAD) ===")
        nombre = input("Nombre completo: ").strip()
        correo = input("Correo institucional: ").strip().lower()
        password = getpass("Contraseña (no se verá al escribir): ").strip()

        if not nombre or not correo or len(password) < 8:
            print("Error: completa todos los campos y usa una contraseña de mínimo 8 caracteres.")
            return

        password_hash = self._auth.encriptar_password(password)

        try:
            administrador_id = self._repo.crear_admin(
                nombre, correo, password_hash
            )
            if administrador_id:
                print(f"Administrador creado con éxito (ID: {administrador_id}).")
            else:
                print("Ya existe un administrador registrado con ese correo.")
        except Exception as e:
            print(f"Error al guardar en PostgreSQL: {e}")


if __name__ == "__main__":
    repo = RepositorioAdminPostgres(GestorBaseDatos())
    CreadorAdminInicial(repo).ejecutar()