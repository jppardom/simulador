from werkzeug.security import check_password_hash,generate_password_hash

class user:
    def __init__(self, id, cedula, nombres, apellidos, correo, password, rol="", especidad=None, estado=None)-> None:
        self.id = id
        self.cedula = cedula
        self.nombres = nombres
        self.apellidos = apellidos
        self.correo = correo
        self.password = password
        self.rol = rol
        self.especialidad = especidad
        self.estado = estado

    @classmethod
    def check_password(self, hashed_password, password):
        print(F"Hashed Password: {hashed_password}, Password: {password}")
        return check_password_hash(hashed_password, password)

# print(generate_password_hash('123'))