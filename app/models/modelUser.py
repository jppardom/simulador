from werkzeug.security import generate_password_hash
from .entities.user import user

class modelUser:
    @classmethod
    def login (self, db, User):
        
        try:
            cursor = db.connection.cursor()
            sql = "SELECT * FROM usuarios WHERE correo = '{}'".format(User.correo)
            cursor.execute(sql)
            row = cursor.fetchone()
            if row is not None:
                User = user(row[0], row[1], row[2], row[3], row[4], user.check_password(row[5], User.password), row[6], row[7], row[8])
                return User
            else:
                return None
        except Exception as e:
            print(f"Error in login: {e}")
            raise Exception (e)
        
    #Traer todos los usuarios
    @classmethod
    def get_all(cls, db):
        try:
            cursor = db.connection.cursor()
            sql = "SELECT id, cedula, nombres, apellidos, correo, rol, especialidad_id, activo FROM usuarios"
            cursor.execute(sql)
            rows = cursor.fetchall()
            usuarios = []
            for row in rows:
                usuarios.append(user(row[0], row[1], row[2], row[3], row[4], None, row[5], row[6], row[7]))
            return usuarios
        except Exception as ex:
            raise Exception(ex)

    #Insertar un nuevo usuario
    @classmethod
    def create(cls, db, User):
        try:
            cursor = db.connection.cursor()
            # Encriptar contraseña
            hashed_password = generate_password_hash(User.password)
            sql = "INSERT INTO usuarios (cedula, nombres, apellidos, correo, password, rol, especialidad_id, activo) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
            cursor.execute(sql, (User.cedula, User.nombres, User.apellidos, User.correo, hashed_password, User.rol, User.especialidad, User.estado))
            db.connection.commit()
            return True
        except Exception as ex:
            db.connection.rollback()
            raise Exception(ex)
    @classmethod
    def get_by_id(cls, db, id):
        try:
            cursor = db.connection.cursor()
            sql = "SELECT id, cedula, nombres, apellidos, correo, rol, especialidad_id, activo FROM usuarios WHERE id = %s"
            cursor.execute(sql, (id,))
            row = cursor.fetchone()
            if row:
                return user(row[0], row[1], row[2], row[3], row[4], None, row[5], row[6], row[7])
            return None
        except Exception as ex:
            raise Exception(ex)
    @classmethod
    def update(cls, db, User):
        try:
            cursor = db.connection.cursor()
            # Si el usuario escribió una nueva contraseña, la actualizamos. Si no, dejamos la anterior.
            if User.password and User.password.strip() != "":
                hashed_password = generate_password_hash(User.password)
                sql = "UPDATE usuarios SET cedula=%s, nombres=%s, apellidos=%s, correo=%s, password=%s, rol=%s, especialidad_id=%s, activo=%s WHERE id=%s"
                cursor.execute(sql, (User.cedula, User.nombres, User.apellidos, User.correo, hashed_password, User.rol, User.especialidad, User.estado, User.id))
            else:
                sql = "UPDATE usuarios SET cedula=%s, nombres=%s, apellidos=%s, correo=%s, rol=%s, especialidad_id=%s, activo=%s WHERE id=%s"
                cursor.execute(sql, (User.cedula, User.nombres, User.apellidos, User.correo, User.rol, User.especialidad, User.estado, User.id))
            db.connection.commit()
            return True
        except Exception as ex:
            db.connection.rollback()
            raise Exception(ex)

    @classmethod
    def delete(cls, db, id):
        try:
            cursor = db.connection.cursor()
            sql = "DELETE FROM usuarios WHERE id = %s"
            cursor.execute(sql, (id,))
            db.connection.commit()
            return True
        except Exception as ex:
            db.connection.rollback()
            raise Exception(ex)