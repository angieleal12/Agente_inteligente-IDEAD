from servicios.repositorio import RepositorioCorpusJSON
from servicios.seguridad import SanitizadorSeguridad
from servicios.motor_nlp import MotorClasificadorNLP
from dominio.entidades import PeticionChatDTO

def test_clasificacion_foro():
    repositorio = RepositorioCorpusJSON("corpus_moodle.json")
    sanitizador = SanitizadorSeguridad()
    motor = MotorClasificadorNLP(repositorio, sanitizador)
    
    # probamos una variante con error tipográfico
    resultado = motor.clasificar("como restrigir el foro")
    assert resultado.reconocido == True
    assert resultado.tag_intencion == "foro_restricciones_acceso"
    assert resultado.confianza > 0.38