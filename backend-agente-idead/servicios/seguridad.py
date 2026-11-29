import re
import unicodedata
from typing import Pattern


class SanitizadorSeguridad:
    def __init__(self) -> None:
        self._patron_correo: Pattern = re.compile(r"[\w\.-]+@[\w\.-]+\.\w+")
        self._patron_clave: Pattern = re.compile(
            r"(?i)(clave|contraseña|password)\s*[:=]?\s*\S+"
        )
        self._patron_documento: Pattern = re.compile(r"\b\d{7,11}\b")
        self._patron_caracteres: Pattern = re.compile(r"[^a-z0-9\s]")
        self._patron_espacios: Pattern = re.compile(r"\s+")

    def ocultar_datos_sensibles(self, texto: str) -> str:
        """Enmascara correos, claves y documentos de identidad en memoria."""
        texto_limpio = self._patron_correo.sub("[CORREO_OCULTO]", texto)
        texto_limpio = self._patron_clave.sub(r"\1 [CLAVE_OCULTA]", texto_limpio)
        return self._patron_documento.sub("[DOCUMENTO_OCULTO]", texto_limpio)

    def normalizar_para_nlp(self, texto: str) -> str:
        """Remueve tildes, signos de puntuación y estandariza en minúsculas."""
        texto_seguro = self.ocultar_datos_sensibles(texto).lower().strip()
        sin_tildes = "".join(
            c for c in unicodedata.normalize("NFD", texto_seguro)
            if unicodedata.category(c) != "Mn"
        )
        solo_alfanumerico = self._patron_caracteres.sub(" ", sin_tildes)
        return self._patron_espacios.sub(" ", solo_alfanumerico).strip()