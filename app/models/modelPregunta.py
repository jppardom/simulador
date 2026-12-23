from models.entities.pregunta import pregunta
from models.entities.opcion import opcion
import xml.etree.ElementTree as ET

class modelPregunta:
    @classmethod
    def get_all(cls, db):
        try:
            cursor = db.connection.cursor()
            sql = """
                SELECT p.id, p.enunciado, p.tipo, p.ambito, p.especialidad_id, p.imagen, p.puntos, p.activa, p.creada_por, e.nombre 
                FROM preguntas p 
                LEFT JOIN especialidades e ON p.especialidad_id = e.id
            """
            cursor.execute(sql)
            rows = cursor.fetchall()
            preguntas = []
            for row in rows:
                preguntas.append(pregunta(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8]))
            return preguntas
        except Exception as ex:
            raise Exception(ex)

    @classmethod
    def create(cls, db, Pregunta, lista_opciones):
        try:
            cursor = db.connection.cursor()
            sql = "INSERT INTO preguntas (enunciado, tipo, ambito, especialidad_id, imagen, puntos, activa, creada_por) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
            cursor.execute(sql, (Pregunta.enunciado, Pregunta.tipo, Pregunta.ambito, Pregunta.especialidad_id, Pregunta.imagen, Pregunta.puntos, Pregunta.activa, Pregunta.creada_por))
            
            pregunta_id = cursor.lastrowid # Obtenemos el ID de la pregunta recién creada
            
            # Guardar las opciones
            if lista_opciones:
                for op in lista_opciones:
                    sql_op = "INSERT INTO opciones (pregunta_id, texto, es_correcta, orden) VALUES (%s, %s, %s, %s)"
                    cursor.execute(sql_op, (pregunta_id, op.texto, op.es_correcta, op.orden))
            
            db.connection.commit()
            return True
        except Exception as ex:
            db.connection.rollback()
            raise Exception(ex)

    @classmethod
    def importar_masivo(cls, db, lista_items):
        """
        Inserta varias preguntas y sus opciones en una sola transacción.
        lista_items: [{"pregunta": pregunta(...), "opciones": [opcion(...), ...]}, ...]
        Retorna la cantidad de preguntas insertadas.
        """
        try:
            cursor = db.connection.cursor()
            total_insertadas = 0

            for item in lista_items:
                Pregunta = item["pregunta"]
                lista_opciones = item["opciones"]

                sql = """
                    INSERT INTO preguntas
                        (enunciado, tipo, ambito, especialidad_id, imagen, puntos, activa, creada_por)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (
                    Pregunta.enunciado,
                    Pregunta.tipo,
                    Pregunta.ambito,
                    Pregunta.especialidad_id,
                    Pregunta.imagen,
                    Pregunta.puntos,
                    Pregunta.activa,
                    Pregunta.creada_por,
                ))

                pregunta_id = cursor.lastrowid
                Pregunta.id = pregunta_id

                if lista_opciones:
                    for op in lista_opciones:
                        sql_op = """
                            INSERT INTO opciones (pregunta_id, texto, es_correcta, orden)
                            VALUES (%s, %s, %s, %s)
                        """
                        cursor.execute(sql_op, (
                            pregunta_id,
                            op.texto,
                            op.es_correcta,
                            op.orden,
                        ))
                        op.pregunta_id = pregunta_id

                total_insertadas += 1

            db.connection.commit()
            return total_insertadas

        except Exception as ex:
            db.connection.rollback()
            raise Exception(ex)