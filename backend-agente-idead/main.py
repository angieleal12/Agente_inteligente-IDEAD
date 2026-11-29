from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from dominio.entidades import PeticionChatDTO, RespuestaChatDTO
from servicios.seguridad import SanitizadorSeguridad
from servicios.repositorio import RepositorioCorpusJSON
from servicios.motor_nlp import MotorClasificadorNLP
from servicios.orquestador import OrquestadorAgenteIDEAD


class ControladorAgenteAPI:
    def __init__(self) -> None:
        self.app = FastAPI(
            title="API Agente Inteligente IDEAD - Arquitectura POO",
            version="1.0.0",
        )
        self.router = APIRouter(prefix="/api")

        
        self._sanitizador = SanitizadorSeguridad()
        self._repositorio = RepositorioCorpusJSON("corpus_moodle.json")
        self._motor_nlp = MotorClasificadorNLP(self._repositorio, self._sanitizador)
        self._orquestador = OrquestadorAgenteIDEAD(self._motor_nlp, self._repositorio)

        self._configurar_middlewares()
        self._registrar_rutas()

    def _configurar_middlewares(self) -> None:
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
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
        self.app.include_router(self.router)

    def verificar_salud(self) -> dict:
        return {
            "estado": "operativo",
            "arquitectura": "Programación Orientada a Objetos (POO)",
            "precision_modelo": f"{self._motor_nlp.precision_porcentaje}%",
        }

    def atender_chat(self, peticion: PeticionChatDTO) -> RespuestaChatDTO:
        return self._orquestador.procesar_consulta(peticion)



servidor = ControladorAgenteAPI()
app = servidor.app