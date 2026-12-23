# app/routers/import_questions.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, session

# from models.entities.moodle_parser import parse_moodle_xml
# from models.modelPregunta import modelPregunta



import_bp = Blueprint("import_questions", __name__, url_prefix="/import")


@import_bp.route("/", methods=["GET", "POST"])
def importar_preguntas():
    if request.method == "POST":
        from models.entities.moodle_parser import parse_moodle_xml
        from models.modelPregunta import modelPregunta
        from app import db
        file = request.files.get("xml_file")
        if not file or file.filename == "":
            flash("Selecciona un archivo XML.", "error")
            return redirect(request.url)

        if not file.filename.lower().endswith(".xml"):
            flash("Solo se permiten archivos .xml", "error")
            return redirect(request.url)

        ambito = (request.form.get("ambito") or "").strip() or "General"

        especialidad_id_raw = request.form.get("especialidad_id")
        try:
            especialidad_id = int(especialidad_id_raw) if especialidad_id_raw else None
        except ValueError:
            flash("La especialidad seleccionada no es válida.", "error")
            return redirect(request.url)

        # Ajusta la clave de sesión según como guardes al usuario en auth.py
        creada_por = session.get("user_id") or session.get("id_usuario")
        if not creada_por:
            flash("Debes iniciar sesión para importar preguntas.", "error")
            return redirect(request.url)

        # 1. Parsear XML
        try:
            items = parse_moodle_xml(
                xml_content=file.read(),
                ambito=ambito,
                especialidad_id=especialidad_id,
                creada_por=creada_por,
            )
        except ValueError as e:
            flash(f"Error en el XML: {e}", "error")
            return redirect(request.url)
        except Exception as e:
            flash(f"Error inesperado al procesar el XML: {e}", "error")
            return redirect(request.url)

        if not items:
            flash("No se encontraron preguntas de tipo opción múltiple o verdadero/falso.", "warning")
            return redirect(request.url)

        # 2. Guardar en BD en una sola transacción
        try:
            from app import db
            total = modelPregunta.importar_masivo(db, items)
            flash(f"Se importaron {total} preguntas correctamente.", "success")
            return redirect(url_for("import_questions.importar_preguntas"))
        except Exception as e:
            flash(f"Error al guardar en la base de datos: {e}", "error")
            return redirect(request.url)

    return render_template("preguntas/import_questions.html")