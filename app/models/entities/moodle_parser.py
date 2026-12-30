# models/entities/moodle_parser.py
import html
import re
import xml.etree.ElementTree as ET

from models.entities.pregunta import pregunta
from models.entities.opcion import opcion


def limpiar_html(texto: str) -> str:
    """
    Limpia etiquetas HTML de Moodle (<p>, <span>, <strong>, <br>, etc.)
    y decodifica entidades (&lt;, &gt;, &nbsp;).
    """
    if not texto:
        return ""

    # 1. Decodificar entidades HTML (Moodle a veces las escapa doblemente)
    for _ in range(3):
        nuevo = html.unescape(texto)
        if nuevo == texto:
            break
        texto = nuevo

    # 2. Quitar bloques script/style si existieran
    texto = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", texto, flags=re.I | re.S)

    # 3. Convertir saltos y cierres de bloque en espacio
    texto = re.sub(r"<br\s*/?>", " ", texto, flags=re.I)
    texto = re.sub(r"</(p|div|li|tr|h[1-6])>", " ", texto, flags=re.I)

    # 4. Eliminar cualquier etiqueta HTML (<p ...>, <span ...>, <strong>, etc.)
    texto = re.sub(r"<[^>]*>", "", texto)

    # 5. Limpiar espacios no separables y espacios múltiples
    texto = texto.replace("\xa0", " ")
    texto = re.sub(r"\s+", " ", texto).strip()

    return texto


def _texto_limpio(elem) -> str:
    if elem is None:
        return ""
    crudo = "".join(elem.itertext())
    return limpiar_html(crudo)


def parse_moodle_xml(
    xml_content: bytes,
    ambito: str = "general",
    especialidad_id=None,
    creada_por: int = 1,
    mapeo_tipos: dict = None,
) -> list[dict]:
    if mapeo_tipos is None:
        mapeo_tipos = {
            "multichoice": "opcion_multiple",
            "truefalse": "verdadero_falso",
        }

    resultado = []

    try:
        root = ET.fromstring(xml_content)
    except ET.ParseError as e:
        raise ValueError(f"XML mal formado: {e}")

    for q_elem in root.findall("question"):
        q_type_xml = q_elem.get("type")
        if q_type_xml not in ("multichoice", "truefalse"):
            continue

        enunciado = _texto_limpio(q_elem.find("questiontext/text"))

        grade_elem = q_elem.find("defaultgrade")
        try:
            puntos = float(grade_elem.text) if grade_elem is not None and grade_elem.text else 1.0
        except ValueError:
            puntos = 1.0

        opciones = []
        answers = q_elem.findall("answer")

        for idx, ans_elem in enumerate(answers, start=1):
            fraction = float(ans_elem.get("fraction", 0) or 0)
            texto_resp = _texto_limpio(ans_elem.find("text"))

            if q_type_xml == "truefalse":
                lower = texto_resp.lower()
                if lower in ("true", "verdadero"):
                    texto_resp = "Verdadero"
                elif lower in ("false", "falso"):
                    texto_resp = "Falso"

            opciones.append(
                opcion(
                    id=None,
                    pregunta_id=None,
                    texto=texto_resp,
                    es_correcta=(fraction > 0),
                    orden=idx,
                )
            )

        if not opciones:
            raise ValueError(f"La pregunta '{enunciado[:50]}...' no tiene respuestas.")

        if q_type_xml == "truefalse":
            correctas = [o for o in opciones if o.es_correcta]
            if len(correctas) != 1:
                raise ValueError(
                    f"Pregunta truefalse inválida (debe tener 1 correcta): {enunciado[:50]}..."
                )

        p_obj = pregunta(
            id=None,
            enunciado=enunciado,
            tipo=mapeo_tipos[q_type_xml],
            ambito=ambito,
            especialidad_id=especialidad_id,
            imagen=None,
            puntos=puntos,
            activa=True,
            creada_por=creada_por,
        )

        resultado.append({"pregunta": p_obj, "opciones": opciones})

    return resultado