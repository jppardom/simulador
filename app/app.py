import re

from flask import Flask, flash, render_template, redirect, url_for, request, session
from flask_mysqldb import MySQL
from config import config

from models.modelUser import modelUser
from models.entities.user import user


app = Flask(__name__)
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
                print('Contraseña incorrecta')
                return render_template('auth/login.html')
        else:
            print('Usuario no encontrado')
            return render_template('auth/login.html')
    else:
        return render_template("/auth/login.html")

@app.route("/principal")
def principal():
    if "rol" not in session:
        flash("Debes iniciar sesión para acceder al panel principal.", "info")
        return redirect(url_for("login"))
    usuario_actual = {
        "id": session.get("usuario_id"),
        "nombres": session.get("nombres", ""),
        "apellidos": session.get("apellidos", ""),
        "correo": session.get("correo", ""),
        "rol": session.get("correo", ""),
        "especialidad": session.get("especialidad_id"),
        "estado": session.get("estado"),
    }
    return render_template("/principal.html", usuario=usuario_actual)
if __name__ == "__main__":
    app.config.from_object(config['development'])
    app.run()