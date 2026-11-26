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