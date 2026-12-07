from difflib import SequenceMatcher
import re
import threading
import unicodedata
from typing import List, Optional

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from dominio.historial import Turno
from servicios.clasificador import Clasificador, Prediccion
from servicios.repositorio import RepositorioCorpusJSON
from servicios.seguridad import SanitizadorSeguridad


STOPWORDS_ES = {
    "a", "al", "algo", "algun", "alguna", "algunas", "alguno", "algunos",
    "ante", "como", "con", "contra", "cual", "cuales", "cuando", "de", "del",
    "desde", "donde", "el", "ella", "ellas", "ellos", "en", "entre", "era",
    "es", "esa", "esas", "ese", "eso", "esos", "esta", "estas", "este", "esto",
    "estos", "forma", "formas", "hace", "hacen", "hacer", "hago", "hay", "la",
    "las", "le", "les", "lo", "los", "mas", "me", "mi", "mis", "mucho", "muy",
    "necesito", "nos", "o", "para", "pero", "por", "porque", "puedo", "que",
    "quien", "quiero", "se", "ser", "si", "sin", "sobre", "son", "su", "sus",
    "te", "tengo", "tu", "tus", "un", "una", "unas", "uno",
    "unos", "y", "ya", "yo",
}

APARTADOS_COMPARTIDOS = {
    "ajustes",
    "modulo",
    "restriccion",
    "restricciones",
    "acceso",
    "finalizacion",
    "marcas",
    "etiquetas",
    "competencias",
}


class ClasificadorTfidf(Clasificador):
    def __init__(
        self,
        repositorio: RepositorioCorpusJSON,
        sanitizador: Optional[SanitizadorSeguridad] = None,
        umbral_confianza: float = 0.42,
    ) -> None:
        self._repositorio = repositorio
        self._sanitizador = sanitizador
        self._umbral = umbral_confianza
        self.precision_porcentaje: float = 92.0
        self.precision_porcentaje_es_estimado = True

        self._lock = threading.Lock()
        self._patrones_limpios: List[str] = []
        self._etiquetas: List[str] = []
        self._respuestas_por_tag: dict[str, str] = {}

        self._vectorizador = TfidfVectorizer(
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        self._matriz_tfidf = None
        self._entrenar()

    def _normalizar(self, texto: str) -> str:
        texto = texto.lower().strip()
        texto = unicodedata.normalize("NFD", texto)
        texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
        texto = re.sub(r"[^a-z0-9\s]", " ", texto)
        palabras = [p for p in texto.split() if p not in STOPWORDS_ES]
        return " ".join(palabras)

    def _entrenar(self) -> None:
        patrones_limpios: List[str] = []
        etiquetas: List[str] = []
        respuestas_por_tag: dict[str, str] = {}

        for intencion in self._repositorio.intenciones:
            respuestas_por_tag[intencion.tag] = intencion.respuesta
            for patron in intencion.patrones:
                limpio = self._normalizar(patron)
                if limpio:
                    patrones_limpios.append(limpio)
                    etiquetas.append(intencion.tag)

        nuevo_vectorizador = TfidfVectorizer(
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        nueva_matriz = (
            nuevo_vectorizador.fit_transform(patrones_limpios)
            if patrones_limpios
            else None
        )

        with self._lock:
            self._patrones_limpios = patrones_limpios
            self._etiquetas = etiquetas
            self._respuestas_por_tag = respuestas_por_tag
            self._vectorizador = nuevo_vectorizador
            self._matriz_tfidf = nueva_matriz

    def recargar(self) -> None:
        self._entrenar()

    def _limpiar_entrada(self, texto: str) -> str:
        if self._sanitizador and hasattr(self._sanitizador, "ocultar_datos_sensibles"):
            return self._sanitizador.ocultar_datos_sensibles(texto)
        return texto

    def _obtener_tema_reciente(self, contexto: Optional[List[Turno]]) -> Optional[str]:
        if not contexto:
            return None
        for turno in reversed(contexto):
            tema = getattr(turno, "tema", None)
            if tema:
                return tema
        return None

    @staticmethod
    def _tema_de_intencion(tag: str) -> Optional[str]:
        temas = set(tag.split("_")).intersection({"foro", "archivo"})
        return temas.pop() if len(temas) == 1 else None

    def _buscar_mejor(self, consulta: str) -> tuple[int, float]:
        vector = self._vectorizador.transform([consulta])
        similitudes = cosine_similarity(vector, self._matriz_tfidf).flatten()
        indice = int(similitudes.argmax())
        return indice, float(similitudes[indice])

    @staticmethod
    def _es_error_ortografico_probable(
        palabra: str, vocabulario: dict[str, int]
    ) -> bool:
        if len(palabra) < 4:
            return False
        return any(
            " " not in candidato
            and abs(len(palabra) - len(candidato)) <= 1
            and SequenceMatcher(None, palabra, candidato).ratio() >= 0.9
            for candidato in vocabulario
        )

    def predecir(
        self,
        texto: str,
        contexto: Optional[List[Turno]] = None,
    ) -> Prediccion:
        texto_seguro = self._limpiar_entrada(texto)
        consulta = self._normalizar(texto_seguro)
        if not consulta:
            return Prediccion(False, "no_identificada", 0.0, None)

        with self._lock:
            if self._matriz_tfidf is None:
                return Prediccion(False, "no_identificada", 0.0, None)

            mejor_indice, mejor_puntaje = self._buscar_mejor(consulta)

            tema_activo = self._obtener_tema_reciente(contexto)
            palabras_consulta = set(consulta.split())
            menciona_foro = bool(palabras_consulta.intersection({"foro", "foros"}))
            menciona_archivo = bool(
                palabras_consulta.intersection({"archivo", "archivos"})
            )
            menciona_tema = menciona_foro or menciona_archivo
            pregunta_por_apartado_compartido = bool(
                palabras_consulta.intersection(APARTADOS_COMPARTIDOS)
            )

            if (
                tema_activo in {"foro", "archivo"}
                and pregunta_por_apartado_compartido
                and not menciona_tema
            ):
                idx_ctx, puntaje_ctx = self._buscar_mejor(f"{tema_activo} {consulta}")
                if puntaje_ctx >= self._umbral and puntaje_ctx >= mejor_puntaje * 0.85:
                    mejor_indice, mejor_puntaje = idx_ctx, puntaje_ctx

            tag = self._etiquetas[mejor_indice]
            tema_consultado = None
            if menciona_foro != menciona_archivo:
                tema_consultado = "foro" if menciona_foro else "archivo"
            tema_intencion = self._tema_de_intencion(tag)
            if (
                tema_consultado is not None
                and tema_intencion is not None
                and tema_consultado != tema_intencion
            ):
                return Prediccion(
                    reconocido=False,
                    intencion="no_identificada",
                    confianza=round(mejor_puntaje, 4),
                    respuesta=None,
                )

            terminos_significativos = [
                palabra for palabra in consulta.split() if len(palabra) >= 2
            ]
            terminos_consulta = set(terminos_significativos)
            palabras_patron = set(self._patrones_limpios[mejor_indice].split())
            coincidencias_consulta = terminos_consulta.intersection(palabras_patron)
            vocabulario = self._vectorizador.vocabulary_
            terminos_representados = sum(
                1
                for palabra in terminos_significativos
                if (
                    palabra in vocabulario
                    or palabra in palabras_patron
                    or self._es_error_ortografico_probable(palabra, vocabulario)
                )
            )
            total_terminos = len(terminos_significativos)
            proporcion_vocabulario = (
                terminos_representados / total_terminos if total_terminos else 0.0
            )
            proporcion_coincidencia = (
                sum(
                    1
                    for palabra in terminos_significativos
                    if palabra in palabras_patron
                )
                / total_terminos
                if total_terminos
                else 0.0
            )
            evidencia_insuficiente = (
                len(terminos_consulta) > 2 and len(coincidencias_consulta) < 2
            )
            puntaje_ajustado = mejor_puntaje

            if (
                len(terminos_significativos) > 1
                and proporcion_vocabulario < 1
                and proporcion_coincidencia < 0.75
                and tag not in {"saludo", "despedida"}
            ):
                puntaje_ajustado *= proporcion_vocabulario**2

            if puntaje_ajustado >= self._umbral and not evidencia_insuficiente:
                return Prediccion(
                    reconocido=True,
                    intencion=tag,
                    confianza=round(puntaje_ajustado, 4),
                    respuesta=self._respuestas_por_tag[tag],
                )

            return Prediccion(
                reconocido=False,
                intencion="no_identificada",
                confianza=round(puntaje_ajustado, 4),
                respuesta=None,
            )