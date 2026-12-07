"""Punto de entrada principal y configuración de la API del Agente IDEAD."""

import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from api.admin import ControladorAdminAPI
from dominio.entidades import ConsultaPendienteDTO, PeticionChatDTO, RespuestaChatDTO
from dominio.historial import Historial
from infraestructura.adaptadores.postgres_repositorio import RepositorioConocimientoPostgres
from infraestructura.adaptadores.repositorio_admin_postgres import (
    RepositorioAdminPostgres,
)
from infraestructura.adaptadores.repositorio_consultas_postgres import (
    RepositorioConsultasPostgres,
)
from infraestructura.base_datos import GestorBaseDatos
from servicios.autenticacion import ServicioAutenticacion
from servicios.correo import ServicioCorreo
from servicios.limitador import limitador
from servicios.motor_nlp import ClasificadorTfidf
from servicios.orquestador import Orquestador
from servicios.seguridad import SanitizadorSeguridad
from servicios.aprendizaje import ServicioAprendizaje

load_dotenv()


class ControladorAgenteAPI:
    def __init__(self) -> None:
        es_produccion = os.getenv("ENTORNO", "desarrollo").lower() == "produccion"
        self._db = GestorBaseDatos()

        @asynccontextmanager
        async def lifespan(_app):
            try:
                yield
            finally:
                self._db.cerrar_pool()

        self.app = FastAPI(
            title="API Agente Inteligente IDEAD - Arquitectura POO",
            version="1.0.0",
            docs_url=None if es_produccion else "/docs",
            redoc_url=None if es_produccion else "/redoc",
            openapi_url=None if es_produccion else "/openapi.json",
            lifespan=lifespan,
        )
        self.app.state.limiter = limitador
        self.app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

        self.router = APIRouter(prefix="/api")
        
        self._sanitizador = SanitizadorSeguridad()
        self._repositorio_conocimiento = RepositorioConocimientoPostgres(self._db)
        self._repositorio_consultas = RepositorioConsultasPostgres(self._db)
        self._repositorio_admin = RepositorioAdminPostgres(self._db)
        self._historial = Historial()
        self._motor_nlp = ClasificadorTfidf(
            self._repositorio_conocimiento, self._sanitizador
        )
        self._orquestador = Orquestador(
            self._motor_nlp, self._repositorio_conocimiento, self._historial
        )
        self._auth = ServicioAutenticacion(repositorio=self._repositorio_admin)
        self._aprendizaje = ServicioAprendizaje(
            repositorio_conocimiento=self._repositorio_conocimiento,
            repositorio_consultas=self._repositorio_consultas,
            clasificador=self._motor_nlp,
        )
        self._controlador_admin = ControladorAdminAPI(
            repositorio_admin=self._repositorio_admin,
            repositorio_consultas=self._repositorio_consultas,
            auth=self._auth,
            aprendizaje=self._aprendizaje,
            servicio_correo=ServicioCorreo(),
        )

        self._configurar_middlewares()
        self._registrar_rutas()
        
    def _configurar_middlewares(self) -> None:
        origenes_env = os.getenv("ORIGENES_PERMITIDOS", "http://localhost:5173")
        origenes_permitidos = [
            origen.strip() for origen in origenes_env.split(",") if origen.strip()
        ]

        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=origenes_permitidos,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type"],
        )

    def _registrar_rutas(self) -> None:
        self.router.add_api_route(
            "/health", self.verificar_salud, methods=["GET"]
        )
        self.router.add_api_route(
            "/chat",
            self.atender_chat,
            methods=["POST"],
            response_model=RespuestaChatDTO,
        )
        self.router.add_api_route(
            "/consultas-pendientes",
            self.guardar_consulta_pendiente,
            methods=["POST"],
        )
        self.app.include_router(self.router)
        self.app.include_router(self._controlador_admin.router)

    def verificar_salud(self) -> dict:
        return {
            "estado": "operativo",
            "arquitectura": "Programación Orientada a Objetos (POO)",
            "precision_modelo": f"{self._motor_nlp.precision_porcentaje}%",
            "precision_modelo_es_estimado": (
                self._motor_nlp.precision_porcentaje_es_estimado
            ),
        }

    def atender_chat(self, peticion: PeticionChatDTO) -> RespuestaChatDTO:
        return self._orquestador.procesar_consulta(peticion)

    def guardar_consulta_pendiente(self, datos: ConsultaPendienteDTO) -> dict:
        pregunta_limpia = datos.pregunta.strip()
        if not pregunta_limpia:
            return {
                "guardado": False,
                "mensaje": "La pregunta no puede estar vacía.",
            }

        try:
            self._repositorio_consultas.registrar_consulta_pendiente(
                datos.sesion_id, pregunta_limpia
            )
        except Exception:
            raise HTTPException(
                status_code=500,
                detail="No fue posible registrar la consulta en este momento. Intenta nuevamente.",
            )

        return {
            "guardado": True,
            "mensaje": "¡Gracias! Tu consulta fue enviada al equipo de la UPMT.",
        }


servidor = ControladorAgenteAPI()
app = servidor.app