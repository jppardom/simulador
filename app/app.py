import csv
import io
from flask import send_file

from flask import Flask, flash, render_template, redirect, url_for, request, session
from flask_mysqldb import MySQL
from config import config

from models.modelUser import modelUser
from models.entities.user import user


app = Flask(__name__)
app.config.from_object(config['development'])
db = MySQL(app)

@app.route("/")
def index():
    return redirect(url_for("login"))

@app.route("/login", methods=['GET', 'POST'])
def login():
    
    if request.method == 'POST':
        # print(f"Usuario: {request.form['correo']}, Contraseña: {request.form['password']}")
        User = user(0,"","","",request.form['correo'],request.form['password'], "",0,0)
        logged_user = modelUser.login(db, User)
        if logged_user != None:
            if logged_user.password:
                session["usuario_id"] = logged_user.id
                session["nombres"] = logged_user.nombres
                session["apellidos"] = logged_user.apellidos
                session["correo"] = logged_user.correo
                session["rol"] = logged_user.rol
                session["especialidad"] = logged_user.especialidad
                session["estado"] = logged_user.estado
                return redirect(url_for("principal"))
            else:
                flash('Contraseña incorrecta', 'error')
                return render_template('auth/login.html')
        else:
            flash('Usuario no encontrado', 'error')
            return render_template('auth/login.html')
    else:
        return render_template("/auth/login.html")

@app.route("/logout")
def logout():
    # Limpiar toda la sesión
    session.clear()
    flash("Has cerrado sesión exitosamente.", "success")
    return redirect(url_for("login"))

@app.route("/principal")
def principal():
    if "rol" not in session:
        flash("Debes iniciar sesión para acceder al panel principal.", "info")
        return redirect(url_for("login"))
    return render_template("/principal.html")

@app.route("/usuarios")
def usuarios_lista():
    if session.get("rol") != "administrador":
        flash("No tienes permiso para acceder aquí.", "error")
        return redirect(url_for("principal"))
    
    usuarios = modelUser.get_all(db)
    return render_template("usuarios/lista.html", usuarios=usuarios)

@app.route("/usuarios/crear", methods=['GET', 'POST'])
def usuarios_crear():
    if session.get("rol") != "administrador":
        return redirect(url_for("principal"))

    if request.method == 'POST':
        # Obtenemos datos del formulario
        nuevo_user = user(
            0,
            request.form['cedula'],
            request.form['nombres'],
            request.form['apellidos'],
            request.form['correo'],
            request.form['password'],
            request.form['rol'],
            request.form['especialidad_id'],
            1 # Activo por defecto
        )
        try:
            modelUser.create(db, nuevo_user)
            flash("Usuario creado exitosamente.", "success")
            return redirect(url_for("usuarios_lista"))
        except Exception as ex:
            flash(f"Error al crear usuario: {str(ex)}", "error")
    
    # Si es GET, mostrar el formulario
    # Consultamos las especialidades para el select
    cursor = db.connection.cursor()
    cursor.execute("SELECT id, nombre FROM especialidades WHERE activa = 1")
    especialidades = cursor.fetchall()
    
    return render_template("usuarios/crear.html", especialidades=especialidades)

@app.route("/usuarios/cargar_csv", methods=['POST'])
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
        try:
            # Leer archivo respetando codificación (utf-8 o latin-1 para Excel)
            stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
            csv_input = csv.reader(stream)
            
            # Ignorar encabezados
            next(csv_input, None) 
            
            contador = 0
            cursor = db.connection.cursor()
            
            for row in csv_input:
                # Formato esperado del CSV: cedula, nombres, apellidos, correo, especialidad_id
                if len(row) >= 5:
                    cedula, nombres, apellidos, correo, especialidad_id = row[0:5]
                    # Contraseña por defecto será la cédula
                    hashed_pw = generate_password_hash(cedula) 
                    
                    sql = "INSERT INTO usuarios (cedula, nombres, apellidos, correo, password, rol, especialidad_id, activo) VALUES (%s, %s, %s, %s, %s, 'estudiante', %s, 1)"
                    cursor.execute(sql, (cedula, nombres, apellidos, correo, hashed_pw, especialidad_id))
                    contador += 1
            
            db.connection.commit()
            flash(f"Se cargaron {contador} estudiantes exitosamente. Contraseña por defecto: su cédula.", "success")
            
        except Exception as ex:
            db.connection.rollback()
            flash(f"Error al procesar CSV: {str(ex)}", "error")
    else:
        flash("El archivo debe ser formato .csv", "error")

    return redirect(url_for("usuarios_lista"))
if __name__ == "__main__":
    app.config.from_object(config['development'])
    app.run()