"""Controlador de rutas administrativas y autenticación del panel UPMT."""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import List, Optional
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from pydantic import BaseModel, EmailStr, Field

from dominio.puertos.repositorio_admin import RepositorioAdmin
from dominio.puertos.repositorio_consultas import RepositorioConsultas
from servicios.aprendizaje import ServicioAprendizaje
from servicios.autenticacion import ServicioAutenticacion
from servicios.correo import ServicioCorreo
from servicios.limitador import limitador


class AprenderExistenteRequest(BaseModel):
    intencion_id: int
    patron: str


class AprenderNuevaIntencionRequest(BaseModel):
    tag: str
    tema: Optional[str] = None
    respuesta: str
    patrones: List[str]


class LoginRequest(BaseModel):
    correo: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    nombre: str
    correo: str


class ActualizarEstadoRequest(BaseModel):
    estado: str


class SolicitarRecuperacionRequest(BaseModel):
    correo: EmailStr


class RestablecerPasswordRequest(BaseModel):
    codigo: str
    nueva_password: str = Field(..., min_length=8)


class ControladorAdminAPI:
    """Expone el login administrativo y las rutas protegidas de gestión de consultas."""

    def __init__(
        self,
        repositorio_admin: RepositorioAdmin,
        repositorio_consultas: RepositorioConsultas,
        auth: ServicioAutenticacion,
        aprendizaje: ServicioAprendizaje,
        servicio_correo: ServicioCorreo,
    ) -> None:
        self._repositorio_admin = repositorio_admin
        self._repositorio_consultas = repositorio_consultas
        self._auth = auth
        self._aprendizaje = aprendizaje
        self._servicio_correo = servicio_correo
        self.router = APIRouter(prefix="/api/admin", tags=["Administración"])
        self._registrar_rutas()

    def _registrar_rutas(self) -> None:
        protegido = [Depends(self._auth.interceptar_peticion)]

        @self.router.post("/login", response_model=TokenResponse)
        @limitador.limit("5/minute")
        def login_endpoint(request: Request, datos: LoginRequest) -> TokenResponse:
            return self.iniciar_sesion(datos)

        @self.router.post("/solicitar-recuperacion")
        @limitador.limit("3/minute")
        def solicitar_recuperacion_endpoint(
            request: Request,
            datos: SolicitarRecuperacionRequest,
            background_tasks: BackgroundTasks,
        ) -> dict:
            return self.solicitar_recuperacion_password(datos, background_tasks)

        @self.router.post("/restablecer-password")
        @limitador.limit("5/minute")
        def restablecer_password_endpoint(
            request: Request, datos: RestablecerPasswordRequest
        ) -> dict:
            return self.restablecer_password(datos)

        self.router.get("/consultas-pendientes", dependencies=protegido)(
            self.listar_consultas_pendientes
        )
        self.router.patch(
            "/consultas-pendientes/{consulta_id}", dependencies=protegido
        )(self.actualizar_estado_consulta)
        self.router.get("/intenciones", dependencies=protegido)(
            self.listar_intenciones
        )
        self.router.post(
            "/consultas-pendientes/{consulta_id}/aprender-existente",
            dependencies=protegido,
        )(self.aprender_existente)
        self.router.post(
            "/consultas-pendientes/{consulta_id}/aprender-nueva",
            dependencies=protegido,
        )(self.aprender_nueva)
        self.router.delete(
            "/consultas-pendientes/{consulta_id}", dependencies=protegido
        )(self.eliminar_consulta)

    def solicitar_recuperacion_password(
        self,
        datos: SolicitarRecuperacionRequest,
        background_tasks: BackgroundTasks,
    ) -> dict:
        mensaje = {
            "mensaje": "Si el correo está registrado, recibirás un código de recuperación."
        }
        admin = self._repositorio_admin.obtener_admin_activo_por_correo(
            datos.correo.strip().lower()
        )
        if not admin:
            return mensaje

        codigo = f"{secrets.randbelow(1_000_000):06d}"
        token_hash = hashlib.sha256(codigo.encode("utf-8")).hexdigest()
        expira_en = datetime.now(timezone.utc) + timedelta(minutes=15)
        self._repositorio_admin.guardar_token_recuperacion(
            admin["id"], token_hash, expira_en
        )
        background_tasks.add_task(
            self._servicio_correo.enviar_recuperacion_password,
            admin["correo"],
            codigo,
        )
        return mensaje

    def restablecer_password(self, datos: RestablecerPasswordRequest) -> dict:
        token_hash = hashlib.sha256(datos.codigo.encode("utf-8")).hexdigest()
        password_hash = self._auth.encriptar_password(datos.nueva_password)
        if not self._repositorio_admin.restablecer_password_con_token(
            token_hash, password_hash
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El código es inválido o ya expiró.",
            )
        return {"mensaje": "Contraseña actualizada correctamente."}

    def iniciar_sesion(self, datos: LoginRequest) -> TokenResponse:
        correo_normalizado = datos.correo.strip().lower()
        usuario = self._repositorio_admin.obtener_admin_por_correo(
            correo_normalizado
        )

        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Correo o contraseña incorrectos.",
            )

        if not usuario["activo"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Esta cuenta administrativa se encuentra desactivada.",
            )

        if not self._auth.verificar_password(
            datos.password, usuario["password_hash"]
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Correo o contraseña incorrectos.",
            )

        token = self._auth.generar_token(
            usuario_id=usuario["id"], correo=usuario["correo"]
        )
        return TokenResponse(
            access_token=token,
            nombre=usuario["nombre"],
            correo=usuario["correo"],
        )

    def listar_consultas_pendientes(self, request: Request) -> dict:
        return {
            "admin": request.state.usuario_actual["correo"],
            "consultas": self._repositorio_consultas.listar_consultas_pendientes(),
        }

    def actualizar_estado_consulta(
        self,
        consulta_id: int,
        datos: ActualizarEstadoRequest,
        request: Request,
    ) -> dict:
        estados_validos = {"pendiente", "resuelta", "descartada"}
        if datos.estado not in estados_validos:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Estado inválido. Usa uno de: {', '.join(estados_validos)}.",
            )

        actualizada = self._repositorio_consultas.actualizar_estado_consulta(
            consulta_id, datos.estado
        )

        if not actualizada:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontró la consulta solicitada.",
            )

        return {
            "id": actualizada["id"],
            "estado": actualizada["estado"],
            "actualizado_por": request.state.usuario_actual["correo"],
        }

    def listar_intenciones(self, request: Request) -> dict:
        return {
            "admin": request.state.usuario_actual["correo"],
            "intenciones": self._aprendizaje.listar_intenciones(),
        }

    def aprender_existente(
        self,
        consulta_id: int,
        datos: AprenderExistenteRequest,
        request: Request,
    ) -> dict:
        try:
            resultado = self._aprendizaje.aprender_en_intencion_existente(
                consulta_id=consulta_id,
                intencion_id=datos.intencion_id,
                patron=datos.patron,
            )
            return {
                **resultado,
                "aprobado_por": request.state.usuario_actual["correo"],
            }
        except ValueError as err:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=str(err)
            )
        except LookupError as err:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=str(err)
            )

    def aprender_nueva(
        self,
        consulta_id: int,
        datos: AprenderNuevaIntencionRequest,
        request: Request,
    ) -> dict:
        try:
            resultado = self._aprendizaje.aprender_nueva_intencion(
                consulta_id=consulta_id,
                tag=datos.tag,
                tema=datos.tema,
                respuesta=datos.respuesta,
                patrones=datos.patrones,
            )
            return {
                **resultado,
                "aprobado_por": request.state.usuario_actual["correo"],
            }
        except ValueError as err:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=str(err)
            )
        except LookupError as err:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=str(err)
            )

    def eliminar_consulta(
        self,
        consulta_id: int,
        request: Request,
    ) -> dict:
        eliminada_id = self._repositorio_consultas.eliminar_consulta(consulta_id)

        if eliminada_id is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontró la consulta que intentas eliminar.",
            )

        return {
            "id": eliminada_id,
            "eliminada": True,
            "eliminada_por": request.state.usuario_actual["correo"],
        }