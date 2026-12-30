from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from extensions import db
from models.modelPregunta import modelPregunta
from models.entities.pregunta import pregunta
from models.entities.opcion import opcion

preguntas_bp = Blueprint('preguntas', __name__, url_prefix='/preguntas')

@preguntas_bp.route("/")
def lista():
    # Admin y Coordinador pueden ver
    if session.get("rol") not in ["administrador", "coordinador"]:
        flash("No tienes permiso.", "error")
        return redirect(url_for("auth.principal"))
    
    preguntas = modelPregunta.get_all(db)
    especialidades = modelPregunta.get_especialidades(db)

    return render_template("preguntas/lista.html", preguntas=preguntas, especialidades=especialidades)

@preguntas_bp.route("/crear", methods=['GET', 'POST'])
def crear():
    if session.get("rol") not in ["administrador", "coordinador"]:
        return redirect(url_for("auth.principal"))

    if request.method == 'POST':
        # 1. Recibir datos de la pregunta
        ambito = request.form['ambito']
        especialidad_id = request.form['especialidad_id'] if ambito == 'especifica' else None
        
        nueva_pregunta = pregunta(
            0,
            request.form['enunciado'],
            request.form['tipo'],
            ambito,
            especialidad_id,
            None, # Imagen (lo dejamos para después)
            request.form['puntos'],
            1, # Activa
            session.get("usuario_id")
        )

        # 2. Procesar opciones (si el tipo no es abierta)
        lista_opciones = []
        if request.form['tipo'] != 'abierta':
            textos_opciones = request.form.getlist('opcion_texto[]')
            # El valor de la opción correcta llegará como un índice
            indice_correcta = int(request.form.get('opcion_correcta', 0))
            
            for i, texto in enumerate(textos_opciones):
                if texto.strip() != "":
                    es_correcta = 1 if i == indice_correcta else 0
                    lista_opciones.append(opcion(0, 0, texto, es_correcta, i))
        
        try:
            modelPregunta.create(db, nueva_pregunta, lista_opciones)
            flash("Pregunta creada exitosamente.", "success")
            return redirect(url_for("preguntas.lista"))
        except Exception as ex:
            flash(f"Error al crear: {str(ex)}", "error")

    # Para el formulario (GET)
    cursor = db.connection.cursor()
    cursor.execute("SELECT id, nombre FROM especialidades WHERE activa = 1")
    especialidades = cursor.fetchall()
    return render_template("preguntas/crear.html", especialidades=especialidades)

@preguntas_bp.route("/importar-xml", methods=["POST"])
def importar_xml():
    from models.entities.moodle_parser import parse_moodle_xml
    from app import db

    endpoint_lista = "preguntas.lista"

    file = request.files.get("xml_file")
    if not file or file.filename == "":
        flash("Selecciona un archivo XML.", "danger")
        return redirect(url_for(endpoint_lista))

    if not file.filename.lower().endswith(".xml"):
        flash("Solo se permiten archivos con extensión .xml", "danger")
        return redirect(url_for(endpoint_lista))

    ambito = (request.form.get("ambito") or "general").strip().lower()

    especialidad_id = None
    if ambito != "general":
        especialidad_raw = (request.form.get("especialidad_id") or "").strip()
        if not especialidad_raw:
            flash("Debes seleccionar una especialidad para el ámbito Específica.", "danger")
            return redirect(url_for(endpoint_lista))
        try:
            especialidad_id = int(especialidad_raw)
        except ValueError:
            flash("La especialidad seleccionada no es válida.", "danger")
            return redirect(url_for(endpoint_lista))

    creada_por = session.get("user_id") or session.get("id_usuario") or 1

    try:
        items = parse_moodle_xml(
            xml_content=file.read(),
            ambito=ambito,
            especialidad_id=especialidad_id,
            creada_por=creada_por,
        )

        if not items:
            flash("No se encontraron preguntas válidas en el XML.", "warning")
            return redirect(url_for(endpoint_lista))

        total = modelPregunta.importar_masivo(db, items)
        flash(f"Se importaron correctamente {total} preguntas.", "success")
    except Exception as e:
        flash(f"Error al importar el XML: {e}", "danger")

    return redirect(url_for(endpoint_lista))


@preguntas_bp.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    from app import db

    if request.method == "POST":
        enunciado = (request.form.get("enunciado") or "").strip()
        tipo = (request.form.get("tipo") or "opcion_multiple").strip()
        ambito = (request.form.get("ambito") or "General").strip()
        especialidad_raw = (request.form.get("especialidad_id") or "").strip()
        especialidad_id = int(especialidad_raw) if especialidad_raw else None
        puntos = float(request.form.get("puntos") or 1)
        activa = 1 if request.form.get("activa") == "1" else 0

        p_obj = pregunta(
            id=id,
            enunciado=enunciado,
            tipo=tipo,
            ambito=ambito,
            especialidad_id=especialidad_id,
            imagen=None,
            puntos=puntos,
            activa=activa,
            creada_por=session.get("user_id") or session.get("id_usuario") or 1,
        )

        textos = request.form.getlist("opcion_texto")
        correctas_idx = request.form.getlist("opcion_correcta")  # índices marcados

        lista_opciones = []
        for i, texto in enumerate(textos):
            if not texto.strip():
                continue
            lista_opciones.append(
                opcion(
                    id=None,
                    pregunta_id=id,
                    texto=texto.strip(),
                    es_correcta=(str(i) in correctas_idx),
                    orden=len(lista_opciones) + 1,
                )
            )

        try:
            modelPregunta.update(db, p_obj, lista_opciones)
            flash("Pregunta actualizada correctamente.", "success")
            return redirect(url_for("preguntas.lista"))
        except Exception as e:
            flash(f"Error al actualizar: {e}", "danger")
            return redirect(url_for("preguntas.editar", id=id))

    # GET
    p_obj, opciones = modelPregunta.get_by_id(db, id)
    if not p_obj:
        flash("Pregunta no encontrada.", "warning")
        return redirect(url_for("preguntas.lista"))

    return render_template("preguntas/editar.html", pregunta=p_obj, opciones=opciones)


@preguntas_bp.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    from app import db

    try:
        modelPregunta.delete(db, id)
        flash("Pregunta eliminada correctamente.", "success")
    except Exception as e:
        flash(f"Error al eliminar: {e}", "danger")

    return redirect(url_for("preguntas.lista"))