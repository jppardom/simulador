from flask import Flask, flash, redirect, url_for
from flask_mysqldb import MySQL
from config import config
from extensions import db

from routers.auth import auth_bp
from routers.usuarios import usuarios_bp
from routers.preguntas import preguntas_bp
from routers.import_questions import import_bp



app = Flask(__name__)
app.config.from_object(config['development'])
db.init_app(app)


app.register_blueprint(auth_bp)
app.register_blueprint(usuarios_bp)
app.register_blueprint(preguntas_bp)
app.register_blueprint(import_bp)


if __name__ == "__main__":
    app.config.from_object(config['development'])
    app.run()