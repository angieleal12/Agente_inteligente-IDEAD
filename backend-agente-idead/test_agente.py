import asyncio
import hashlib
import importlib
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock

import pytest
from fastapi import BackgroundTasks, HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from api.admin import (
    ControladorAdminAPI,
    RestablecerPasswordRequest,
    SolicitarRecuperacionRequest,
)
from dominio.entidades import (
    ContactoSoporte,
    ConsultaPendienteDTO,
    IntencionMoodle,
    PeticionChatDTO,
)
from dominio.historial import Historial, Turno
from servicios.autenticacion import ServicioAutenticacion
from servicios.clasificador import Prediccion
from servicios.motor_nlp import ClasificadorTfidf
from servicios.orquestador import Orquestador
from servicios.repositorio import RepositorioCorpusJSON


def test_clasificador_tfidf_entrena_y_predice_intencion_conocida():
    repositorio = Mock()
    repositorio.intenciones = [
        IntencionMoodle(
            tag="foro_restricciones_acceso",
            patrones=[
                "configurar acceso al foro",
                "restringir acceso al foro",
            ],
            respuesta="Puedes configurar las restricciones de acceso del foro.",
        )
    ]

    clasificador = ClasificadorTfidf(repositorio)

    prediccion = clasificador.predecir("¿Cómo configurar acceso al foro?")

    assert prediccion.reconocido is True
    assert prediccion.intencion == "foro_restricciones_acceso"
    assert prediccion.respuesta == repositorio.intenciones[0].respuesta
    assert prediccion.confianza > 0.28


def test_clasificador_tfidf_devuelve_baja_confianza_para_pregunta_desconocida():
    repositorio = Mock()
    repositorio.intenciones = [
        IntencionMoodle(
            tag="foro_restricciones_acceso",
            patrones=["configurar acceso al foro", "restringir acceso al foro"],
            respuesta="Puedes configurar las restricciones de acceso del foro.",
        )
    ]
    clasificador = ClasificadorTfidf(repositorio)

    prediccion = clasificador.predecir("telescopio cuántico intergaláctico")

    assert prediccion.reconocido is False
    assert prediccion.intencion == "no_identificada"
    assert prediccion.confianza < 0.28


def test_clasificador_tfidf_aplica_contexto_solo_a_apartados_compartidos():
    repositorio = RepositorioCorpusJSON(
        str(Path(__file__).with_name("corpus_moodle.json"))
    )
    clasificador = ClasificadorTfidf(repositorio)

    casos = [
        ("foro", "como importo un cuestionario", "no_identificada"),
        ("foro", "quiro saber como importo una evaluacion", "no_identificada"),
        ("archivo", "ajustes comunes del modulo", "archivo_ajustes_comunes"),
        ("archivo", "restriccion de acceso", "archivo_restricciones_acceso"),
        ("foro", "para que son las marcas en los foros", "foro_marcas"),
        ("foro", "como configuro la calificacion", "foro_calificaciones"),
    ]

    for tema, consulta, intencion_esperada in casos:
        contexto = [Turno(rol="usuario", mensaje="", tema=tema)]
        prediccion = clasificador.predecir(consulta, contexto)

        assert prediccion.intencion == intencion_esperada, consulta
        assert prediccion.reconocido is (intencion_esperada != "no_identificada")


def test_clasificador_reconoce_consulta_de_disponibilidad_del_foro():
    repositorio = RepositorioCorpusJSON(
        str(Path(__file__).with_name("corpus_moodle.json"))
    )
    clasificador = ClasificadorTfidf(repositorio)

    prediccion = clasificador.predecir("quiero configurar la disponibilidad")

    assert prediccion.reconocido is True
    assert prediccion.intencion == "foro_disponibilidad"


@pytest.mark.parametrize(
    "consulta",
    [
        "quiero configurar la disponibilidad de un archivo",
        "apariencia de un foro",
    ],
)
def test_clasificador_rechaza_intenciones_de_tema_contrario(consulta):
    repositorio = RepositorioCorpusJSON(
        str(Path(__file__).with_name("corpus_moodle.json"))
    )
    clasificador = ClasificadorTfidf(repositorio)

    prediccion = clasificador.predecir(consulta)

    assert prediccion.reconocido is False
    assert prediccion.intencion == "no_identificada"


@pytest.mark.parametrize(
    "consulta",
    [
        "como importar una evaluacion",
        "exportar calificaciones",
        "matricular estudiantes en un foro",
    ],
)
def test_clasificador_rechaza_consultas_con_terminos_oov_y_evidencia_debil(consulta):
    repositorio = RepositorioCorpusJSON(
        str(Path(__file__).with_name("corpus_moodle.json"))
    )
    clasificador = ClasificadorTfidf(repositorio)

    prediccion = clasificador.predecir(consulta)

    assert prediccion.reconocido is False
    assert prediccion.intencion == "no_identificada"
    assert prediccion.confianza < clasificador._umbral


def test_clasificador_tolera_error_ortografico_con_evidencia_suficiente():
    repositorio = RepositorioCorpusJSON(
        str(Path(__file__).with_name("corpus_moodle.json"))
    )
    clasificador = ClasificadorTfidf(repositorio)

    prediccion = clasificador.predecir("como funcion evaluacion del foro")

    assert prediccion.reconocido is True
    assert prediccion.intencion == "foro_evaluacion_completo"


@pytest.mark.parametrize(
    ("consulta", "intencion_esperada"),
    [
        ("hola", "saludo"),
        ("gracias", "despedida"),
        ("hasta luego", "despedida"),
        ("foro", "configuracion_de_un_foro_general"),
        ("archivo", "archivo_subida_general"),
    ],
)
def test_clasificador_preserva_saludos_despedidas_y_consultas_de_una_palabra(
    consulta, intencion_esperada
):
    repositorio = RepositorioCorpusJSON(
        str(Path(__file__).with_name("corpus_moodle.json"))
    )
    clasificador = ClasificadorTfidf(repositorio)

    prediccion = clasificador.predecir(consulta)

    assert prediccion.reconocido is True
    assert prediccion.intencion == intencion_esperada


def test_clasificador_rechaza_consulta_sin_terminos_significativos():
    repositorio = RepositorioCorpusJSON(
        str(Path(__file__).with_name("corpus_moodle.json"))
    )
    clasificador = ClasificadorTfidf(repositorio)

    prediccion = clasificador.predecir("x")

    assert prediccion.reconocido is False
    assert prediccion.intencion == "no_identificada"


def test_mensaje_de_respaldo_no_duplica_datos_de_contacto():
    clasificador = Mock()
    clasificador.predecir.return_value = Prediccion(
        reconocido=False,
        intencion="no_identificada",
        confianza=0.1,
    )
    contacto = ContactoSoporte(
        dependencia="UPMT",
        correo="virtual@ut.edu.co",
        whatsapp="3216475364",
        horario="Lunes a viernes",
        mensaje_escalamiento="",
    )
    repositorio = Mock()
    repositorio.contacto_soporte = contacto
    orquestador = Orquestador(clasificador, repositorio, Historial())

    respuesta = orquestador.procesar_consulta(
        PeticionChatDTO(
            sesion_id="sesion-prueba",
            mensaje="consulta no reconocida",
            intentos_fallidos=1,
        )
    )

    assert respuesta.respuesta == (
        "De momento tu pregunta no la puedo responder, comunícate con el personal "
        "de la UPMT en los siguientes canales:"
    )
    assert respuesta.contacto_soporte.correo == "virtual@ut.edu.co"
    assert respuesta.contacto_soporte.whatsapp == "3216475364"


@pytest.mark.parametrize("repositorio_configurado", [True, False])
def test_autenticacion_rechaza_token_valido_si_admin_no_esta_activo(
    monkeypatch, repositorio_configurado
):
    monkeypatch.setenv("JWT_SECRET_KEY", "s" * 40)
    repositorio = Mock() if repositorio_configurado else None
    if repositorio is not None:
        repositorio.verificar_admin_activo.return_value = False

    autenticacion = ServicioAutenticacion(repositorio=repositorio)
    token = autenticacion.generar_token(123, "admin@example.com")
    credenciales = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

    with pytest.raises(HTTPException) as error:
        autenticacion.interceptar_peticion(None, credenciales)

    assert error.value.status_code == 401
    if repositorio is not None:
        repositorio.verificar_admin_activo.assert_called_once_with(123)


def test_guardar_consulta_pendiente_devuelve_500_si_falla_el_repositorio(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "s" * 40)
    db = Mock()
    repositorio_conocimiento = Mock(intenciones=[])
    repositorio_consultas = Mock()
    repositorio_consultas.registrar_consulta_pendiente.side_effect = RuntimeError(
        "fallo simulado de persistencia"
    )
    repositorio_admin = Mock()

    import infraestructura.base_datos as modulo_base_datos
    import infraestructura.adaptadores.postgres_repositorio as modulo_conocimiento
    import infraestructura.adaptadores.repositorio_admin_postgres as modulo_admin
    import infraestructura.adaptadores.repositorio_consultas_postgres as modulo_consultas

    monkeypatch.setattr(
        modulo_base_datos,
        "GestorBaseDatos",
        lambda: db,
    )
    monkeypatch.setattr(
        modulo_conocimiento,
        "RepositorioConocimientoPostgres",
        lambda _db: repositorio_conocimiento,
    )
    monkeypatch.setattr(
        modulo_consultas,
        "RepositorioConsultasPostgres",
        lambda _db: repositorio_consultas,
    )
    monkeypatch.setattr(
        modulo_admin,
        "RepositorioAdminPostgres",
        lambda _db: repositorio_admin,
    )
    modulo_main = importlib.import_module("main")
    datos = ConsultaPendienteDTO(
        sesion_id="sesion-prueba",
        pregunta="¿Cómo accedo al foro?",
    )

    with pytest.raises(HTTPException) as error:
        modulo_main.servidor.guardar_consulta_pendiente(datos)

    assert error.value.status_code == 500
    repositorio_consultas.registrar_consulta_pendiente.assert_called_once_with(
        "sesion-prueba", "¿Cómo accedo al foro?"
    )
    salud = modulo_main.servidor.verificar_salud()
    assert salud["precision_modelo"] == "92.0%"
    assert salud["precision_modelo_es_estimado"] is True

    async def apagar_aplicacion():
        app = modulo_main.servidor.app
        async with app.router.lifespan_context(app):
            pass

    asyncio.run(apagar_aplicacion())
    db.cerrar_pool.assert_called_once_with()


def test_gestor_base_datos_hace_rollback_y_devuelve_conexion(monkeypatch):
    from infraestructura.base_datos import GestorBaseDatos

    pool = Mock()
    conexion = Mock()
    pool.getconn.return_value = conexion
    monkeypatch.setattr(
        "infraestructura.base_datos.ThreadedConnectionPool",
        Mock(return_value=pool),
    )
    monkeypatch.setenv("POSTGRES_PASSWORD", "test-password")

    gestor = GestorBaseDatos()

    with pytest.raises(RuntimeError, match="error de prueba"):
        with gestor.obtener_conexion():
            raise RuntimeError("error de prueba")

    conexion.rollback.assert_called_once_with()
    pool.putconn.assert_called_once_with(conexion)
    gestor.cerrar_pool()
    pool.closeall.assert_called_once_with()


@pytest.fixture
def controlador_recuperacion(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "s" * 40)
    repositorio_admin = Mock()
    auth = ServicioAutenticacion(repositorio_admin)
    auth.encriptar_password = Mock(return_value="hash-password")
    servicio_correo = Mock()
    controlador = ControladorAdminAPI(
        repositorio_admin=repositorio_admin,
        repositorio_consultas=Mock(),
        auth=auth,
        aprendizaje=Mock(),
        servicio_correo=servicio_correo,
    )
    return controlador, repositorio_admin, auth, servicio_correo


def test_solicitar_recuperacion_guarda_hash_y_agenda_correo(
    controlador_recuperacion, monkeypatch
):
    controlador, repositorio, _, servicio_correo = controlador_recuperacion
    repositorio.obtener_admin_activo_por_correo.return_value = {
        "id": 12,
        "correo": "admin@example.com",
    }
    monkeypatch.setattr("api.admin.secrets.randbelow", Mock(return_value=7))
    tareas = BackgroundTasks()

    resultado = controlador.solicitar_recuperacion_password(
        SolicitarRecuperacionRequest(correo="admin@example.com"), tareas
    )

    assert resultado == {
        "mensaje": "Si el correo está registrado, recibirás un código de recuperación."
    }
    repositorio.obtener_admin_activo_por_correo.assert_called_once_with(
        "admin@example.com"
    )
    codigo_hash = hashlib.sha256(b"000007").hexdigest()
    repositorio.guardar_token_recuperacion.assert_called_once()
    usuario_id, hash_guardado, expira_en = (
        repositorio.guardar_token_recuperacion.call_args.args
    )
    assert usuario_id == 12
    assert hash_guardado == codigo_hash
    assert timedelta(minutes=14) < expira_en - datetime.now(timezone.utc) <= timedelta(
        minutes=15
    )
    assert len(tareas.tasks) == 1
    tarea = tareas.tasks[0]
    tarea.func(*tarea.args)
    servicio_correo.enviar_recuperacion_password.assert_called_once_with(
        "admin@example.com", "000007"
    )


def test_solicitar_recuperacion_no_revela_correo_inexistente(
    controlador_recuperacion,
):
    controlador, repositorio, _, servicio_correo = controlador_recuperacion
    repositorio.obtener_admin_activo_por_correo.return_value = None
    tareas = BackgroundTasks()

    resultado = controlador.solicitar_recuperacion_password(
        SolicitarRecuperacionRequest(correo="desconocido@example.com"), tareas
    )

    assert resultado == {
        "mensaje": "Si el correo está registrado, recibirás un código de recuperación."
    }
    repositorio.guardar_token_recuperacion.assert_not_called()
    assert tareas.tasks == []
    servicio_correo.enviar_recuperacion_password.assert_not_called()


def test_restablecer_password_actualiza_password_con_codigo_valido(
    controlador_recuperacion,
):
    controlador, repositorio, auth, _ = controlador_recuperacion
    repositorio.restablecer_password_con_token.return_value = True
    datos = RestablecerPasswordRequest(
        codigo="012345",
        nueva_password="clave-nueva-segura",
    )

    resultado = controlador.restablecer_password(datos)

    assert resultado == {"mensaje": "Contraseña actualizada correctamente."}
    auth.encriptar_password.assert_called_once_with("clave-nueva-segura")
    repositorio.restablecer_password_con_token.assert_called_once_with(
        hashlib.sha256(b"012345").hexdigest(), "hash-password"
    )


def test_restablecer_password_rechaza_codigo_invalido(controlador_recuperacion):
    controlador, repositorio, _, _ = controlador_recuperacion
    repositorio.restablecer_password_con_token.return_value = False

    with pytest.raises(HTTPException) as error:
        controlador.restablecer_password(
            RestablecerPasswordRequest(
                codigo="999999",
                nueva_password="clave-nueva-segura",
            )
        )

    assert error.value.status_code == 400
    assert error.value.detail == "El código es inválido o ya expiró."
