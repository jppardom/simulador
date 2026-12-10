from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from extensions import db
from models.modelUser import modelUser
from models.entities.user import user

# Creamos el Blueprint de autenticación
auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/")
def index():
    return redirect(url_for("auth.login"))

@auth_bp.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        User = user(0, "", "", "", request.form['correo'], request.form['password'], "", 0, 0)
        logged_user = modelUser.login(db, User)
        
        if logged_user != None:
            if logged_user.password:
                session["usuario_id"] = logged_user.id
                session["nombres"] = logged_user.nombres
                session["apellidos"] = logged_user.apellidos
                session["correo"] = logged_user.correo
                session["rol"] = logged_user.rol
                session["especialidad_id"] = logged_user.especialidad
                session["estado"] = logged_user.estado
                return redirect(url_for("auth.principal"))
            else:
                flash('Contraseña incorrecta', 'error')
        else:
            flash('Usuario no encontrado', 'error')
    else:
        if "rol" in session:
            return redirect(url_for("auth.principal"))
    
    return render_template("auth/login.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Has cerrado sesión exitosamente.", "success")
    return redirect(url_for("auth.login"))

@auth_bp.route("/principal")
def principal():
    if "rol" not in session:
        flash("Debes iniciar sesión para acceder al panel principal.", "info")
        return redirect(url_for("auth.login"))
    return render_template("principal.html")