import csv
import io
from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash
from extensions import db
from models.modelUser import modelUser
from models.entities.user import user

# Creamos el Blueprint con el prefijo /usuarios
usuarios_bp = Blueprint('usuarios', __name__, url_prefix='/usuarios')

@usuarios_bp.route("/")
def lista():
    if session.get("rol") != "administrador":
        flash("No tienes permiso para acceder aquí.", "error")
        return redirect(url_for("auth.principal"))
    
    usuarios = modelUser.get_all(db)
    return render_template("usuarios/lista.html", usuarios=usuarios)

@usuarios_bp.route("/crear", methods=['GET', 'POST'])
def crear():
    if session.get("rol") != "administrador":
        return redirect(url_for("auth.principal"))

    if request.method == 'POST':
        nuevo_user = user(
            0, request.form['cedula'], request.form['nombres'], 
            request.form['apellidos'], request.form['correo'], 
            request.form['password'], request.form['rol'], 
            request.form['especialidad_id'], 1
        )
        try:
            modelUser.create(db, nuevo_user)
            flash("Usuario creado exitosamente.", "success")
            return redirect(url_for("usuarios.lista"))
        except Exception as ex:
            flash(f"Error al crear usuario: {str(ex)}", "error")
    
    cursor = db.connection.cursor()
    cursor.execute("SELECT id, nombre FROM especialidades WHERE activa = 1")
    especialidades = cursor.fetchall()
    return render_template("usuarios/crear.html", especialidades=especialidades)

@usuarios_bp.route("/editar/<int:id>", methods=['GET', 'POST'])
def editar(id):
    if session.get("rol") != "administrador":
        return redirect(url_for("auth.principal"))

    if request.method == 'POST':
        usuario_editado = user(
            id, request.form['cedula'], request.form['nombres'], 
            request.form['apellidos'], request.form['correo'], 
            request.form['password'], request.form['rol'], 
            request.form['especialidad_id'], request.form['activo']
        )
        try:
            modelUser.update(db, usuario_editado)
            flash("Usuario actualizado correctamente.", "success")
            return redirect(url_for("usuarios.lista"))
        except Exception as ex:
            flash(f"Error al actualizar: {str(ex)}", "error")

    usuario_actual = modelUser.get_by_id(db, id)
    cursor = db.connection.cursor()
    cursor.execute("SELECT id, nombre FROM especialidades WHERE activa = 1")
    especialidades = cursor.fetchall()
    return render_template("usuarios/editar.html", usuario=usuario_actual, especialidades=especialidades)

@usuarios_bp.route("/eliminar/<int:id>", methods=['POST'])
def eliminar(id):
    if session.get("rol") != "administrador":
        return redirect(url_for("auth.principal"))
    
    try:
        if id == session.get("usuario_id"):
            flash("No puedes eliminar tu propio usuario administrador.", "error")
        else:
            modelUser.delete(db, id)
            flash("Usuario eliminado del sistema.", "success")
    except Exception as ex:
        flash(f"Error al eliminar: {str(ex)}", "error")
    return redirect(url_for("usuarios.lista"))

@usuarios_bp.route("/cargar_csv", methods=['POST'])
def usuarios_cargar_csv():
    if session.get("rol") != "administrador":
        return redirect(url_for("principal"))

    if 'archivo_csv' not in request.files:
        flash("No se seleccionó ningún archivo.", "error")
        return redirect(url_for("usuarios_lista"))
    
    file = request.files['archivo_csv']
    if file.filename == '':
        flash("Archivo sin nombre.", "error")
        return redirect(url_for("usuarios_lista"))

    if file and file.filename.endswith('.csv'):
        errores = []
        exitos = 0
        
        try:
            raw_data = file.stream.read().decode("utf-8-sig")
            primera_linea = raw_data.split('\n')[0]
            delimitador = ';' if ';' in primera_linea else ','
            
            stream = io.StringIO(raw_data)
            csv_input = csv.reader(stream, delimiter=delimitador)
            
            #next(csv_input, None) # Saltar encabezados
            
            cursor = db.connection.cursor()
            
            # Obtenemos los IDs de especialidades válidos para verificar
            cursor.execute("SELECT id FROM especialidades")
            especialidades_validas = [row[0] for row in cursor.fetchall()]

            # enumerate empieza en 2 porque la fila 1 es el encabezado
            for num_fila, row in enumerate(csv_input, start=2):
                if len(row) < 5:
                    errores.append(f"Fila {num_fila}: Faltan columnas. Se esperaban 5 (Cédula, Nombres, Apellidos, Correo, ID Especialidad).")
                    continue

                cedula = row[0].strip()
                nombres = row[1].strip()
                apellidos = row[2].strip()
                correo = row[3].strip()
                especialidad_id = row[4].strip()

                # Validaciones
                if not cedula or not nombres or not apellidos or not correo or not especialidad_id:
                    errores.append(f"Fila {num_fila}: Contiene campos vacíos.")
                    continue

                if not especialidad_id.isdigit() or int(especialidad_id) not in especialidades_validas:
                    errores.append(f"Fila {num_fila} (Cédula {cedula}): La especialidad ID '{especialidad_id}' no existe en la base de datos.")
                    continue

                # Verificar si ya existe la cédula o el correo
                cursor.execute("SELECT id FROM usuarios WHERE cedula = %s OR correo = %s", (cedula, correo))
                if cursor.fetchone():
                    errores.append(f"Fila {num_fila} (Cédula {cedula}): El estudiante ya está registrado (cédula o correo duplicado).")
                    continue

                # Insertar el usuario
                try:
                    hashed_pw = generate_password_hash(cedula) 
                    sql = "INSERT INTO usuarios (cedula, nombres, apellidos, correo, password, rol, especialidad_id, activo) VALUES (%s, %s, %s, %s, %s, 'estudiante', %s, 1)"
                    cursor.execute(sql, (cedula, nombres, apellidos, correo, hashed_pw, especialidad_id))
                    db.connection.commit()
                    exitos += 1
                except Exception as ex:
                    db.connection.rollback()
                    errores.append(f"Fila {num_fila} (Cédula {cedula}): Error de base de datos - {str(ex)}")

            # Al finalizar, mostramos los resultados
            if exitos > 0:
                flash(f"Se guardaron {exitos} estudiantes correctamente.", "success")
            
            if errores:
                # Guardamos los errores en la sesión para mostrarlos en la vista
                session['errores_csv'] = errores
                flash("Algunos registros no se pudieron guardar. Revisa el listado de errores.", "error")
            
        except Exception as ex:
            flash(f"Error crítico al leer el archivo: {str(ex)}", "error")
    else:
        flash("El archivo debe tener formato .csv", "error")

    return redirect(url_for("usuarios_lista"))