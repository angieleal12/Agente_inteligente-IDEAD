from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class MotorClasificadorNLP:
    def __init__(self, repositorio, sanitizador=None):
        self.repositorio = repositorio
        self.sanitizador = sanitizador
        
        # Extraemos los datos del corpus de manera totalmente segura
        if hasattr(self.repositorio, "obtener_todos"):
            self.items = self.repositorio.obtener_todos()
        elif hasattr(self.repositorio, "obtener_conocimiento"):
            self.items = self.repositorio.obtener_conocimiento()
        elif hasattr(self.repositorio, "items"):
            self.items = self.repositorio.items
        elif hasattr(self.repositorio, "conocimiento"):
            self.items = self.repositorio.conocimiento
        else:
            self.items = []
        
        self.corpus_textos = []
        self.mapping_items = []
        
        for item in self.items:
            frases = item.get("patterns", []) + [item.get("tag", "")]
            for frase in frases:
                self.corpus_textos.append(frase)
                self.mapping_items.append(item)
                
        if self.corpus_textos:
            self.vectorizer = TfidfVectorizer().fit(self.corpus_textos)
            self.matriz_corpus = self.vectorizer.transform(self.corpus_textos)
        else:
            self.vectorizer = None
            self.matriz_corpus = None

    def clasificar(self, texto_usuario: str):
        if self.sanitizador:
            texto_usuario = self.sanitizador.sanitizar(texto_usuario)

        if not self.vectorizer or not self.mapping_items:
            return None

        vector_usuario = self.vectorizer.transform([texto_usuario])
        similitudes = cosine_similarity(vector_usuario, self.matriz_corpus).flatten()
        
        mejor_indice = np.argmax(similitudes)
        mejor_score = similitudes[mejor_indice]
        
        # Umbral flexible para capturar la consulta
        if mejor_score < 0.15:
            return None 
            
        item_encontrado = self.mapping_items[mejor_indice]
        
        # Combinamos la respuesta y los pasos en un solo texto claro si existen
        texto_respuesta = item_encontrado["respuesta"]
        pasos = item_encontrado.get("pasos", [])
        if pasos:
            texto_respuesta += "\n\n" + "\n".join([f"{i+1}. {paso}" for i, paso in enumerate(pasos)])

        return {
            "reconocido": True,
            "tag_intencion": item_encontrado["tag"],
            "respuesta": texto_respuesta,
            "confianza": float(mejor_score)
        }