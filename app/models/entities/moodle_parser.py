# app/models/entities/moodle_parser.py
import xml.etree.ElementTree as ET
from models.entities.pregunta import pregunta
from models.entities.opcion import opcion

def _texto_limpio(elem):
    if elem is None:
        return ""
    return "".join(elem.itertext()).strip()

def parse_moodle_xml(
    xml_content: bytes,
    ambito: str = "general",
    especialidad_id=None,
    creada_por: int = 1,
    mapeo_tipos: dict = None,
) -> list[dict]:
    """
    Parsea un XML de Moodle y devuelve una lista de diccionarios:
      {"pregunta": <pregunta>, "opciones": [<opcion>, ...]}

    Parámetros que no vienen en el XML se asignan desde el formulario/sesión:
      - ambito
      - especialidad_id
      - creada_por
    """
    if mapeo_tipos is None:
        # Ajusta según los valores que maneje tu BD (ej. 'multiple', 'vf')
        mapeo_tipos = {
            "multichoice": "multichoice",
            "truefalse": "truefalse",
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

        # Enunciado
        qtext_elem = q_elem.find("questiontext/text")
        enunciado = (qtext_elem.text or "").strip() if qtext_elem is not None else ""

        # Puntos (defaultgrade en Moodle XML)
        grade_elem = q_elem.find("defaultgrade")
        try:
            puntos = float(grade_elem.text) if grade_elem is not None and grade_elem.text else 1
            # Si tu columna puntos es entera, puedes hacer int(float(...))
        except ValueError:
            puntos = 1

        # Opciones / respuestas
        opciones = []
        answers = q_elem.findall("answer")

        for idx, ans_elem in enumerate(answers, start=1):
            fraction = float(ans_elem.get("fraction", 0) or 0)
            text_elem = ans_elem.find("text")
            texto_resp = (text_elem.text or "").strip() if text_elem is not None else ""

            # Normalizar truefalse a Verdadero/Falso
            if q_type_xml == "truefalse":
                lower = texto_resp.lower()
                if lower == "true":
                    texto_resp = "Verdadero"
                elif lower == "false":
                    texto_resp = "Falso"

            opciones.append(
                opcion(
                    id=None,
                    pregunta_id=None,  # se asigna al insertar en BD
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

        # Crear entidad pregunta con los campos exactos de tu clase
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