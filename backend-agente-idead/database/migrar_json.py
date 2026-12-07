import json
from pathlib import Path
from dotenv import load_dotenv

from infraestructura.base_datos import GestorBaseDatos

load_dotenv()


def obtener_tema(tag: str):
    if tag.startswith("foro"):
        return "foro"
    if tag.startswith("archivo"):
        return "archivo"
    return None


def migrar():
    ruta_json = Path("corpus_moodle.json")
    if not ruta_json.exists():
        print("No se encontró corpus_moodle.json en la raíz del proyecto.")
        return

    with ruta_json.open("r", encoding="utf-8") as archivo:
        datos = json.load(archivo)

    total_intenciones = 0
    total_patrones = 0

    try:
        db = GestorBaseDatos()
        with db.obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                for item in datos.get("intents", []):
                    tag = item["tag"]
                    respuesta = item["response"]
                    tema = obtener_tema(tag)

                    cursor.execute(
                        """
                        INSERT INTO intenciones (tag, tema, respuesta)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (tag) DO UPDATE
                        SET tema = EXCLUDED.tema,
                            respuesta = EXCLUDED.respuesta,
                            actualizado_en = CURRENT_TIMESTAMP
                        RETURNING id;
                        """,
                        (tag, tema, respuesta),
                    )
                    intencion_id = cursor.fetchone()[0]
                    total_intenciones += 1

                    cursor.execute(
                        "DELETE FROM patrones WHERE intencion_id = %s;",
                        (intencion_id,),
                    )

                    for patron in item.get("patterns", []):
                        cursor.execute(
                            "INSERT INTO patrones (intencion_id, texto) VALUES (%s, %s);",
                            (intencion_id, patron),
                        )
                        total_patrones += 1
                    tags_actuales = [item["tag"] for item in datos.get("intents", [])]
                
                if tags_actuales:
                    cursor.execute(
                        """
                        DELETE FROM patrones
                        WHERE intencion_id IN (
                            SELECT id FROM intenciones WHERE NOT (tag = ANY(%s))
                        );
                        """,
                        (tags_actuales,),
                    )
                    cursor.execute(
                        "DELETE FROM intenciones WHERE NOT (tag = ANY(%s));",
                        (tags_actuales,),
                    )

                conexion.commit()

        print(f"Migración exitosa: {total_intenciones} intenciones y {total_patrones} patrones cargados.")

    except Exception as error:
        print(f"Error durante la migración: {error}")


if __name__ == "__main__":
    migrar()