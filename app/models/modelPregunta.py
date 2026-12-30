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
        from models.entities.moodle_parser import limpiar_html
        try:
            cursor = db.connection.cursor()
            total_insertadas = 0

            for item in lista_items:
                Pregunta = item["pregunta"]
                lista_opciones = item["opciones"]

                enunciado_limpio = limpiar_html(Pregunta.enunciado)

                sql = """
                    INSERT INTO preguntas
                        (enunciado, tipo, ambito, especialidad_id, imagen, puntos, activa, creada_por)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (
                    enunciado_limpio,
                    Pregunta.tipo,
                    Pregunta.ambito,
                    Pregunta.especialidad_id,
                    Pregunta.imagen,
                    Pregunta.puntos,
                    1 if Pregunta.activa else 0,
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
                            limpiar_html(op.texto),
                            1 if op.es_correcta else 0,
                            op.orden,
                        ))

                total_insertadas += 1

            db.connection.commit()
            return total_insertadas
        except Exception as ex:
            db.connection.rollback()
            raise Exception(ex)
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
    @classmethod
    def get_by_id(cls, db, pregunta_id):
        try:
            cursor = db.connection.cursor()
            cursor.execute(
                """
                SELECT id, enunciado, tipo, ambito, especialidad_id, imagen, puntos, activa, creada_por
                FROM preguntas WHERE id = %s
                """,
                (pregunta_id,),
            )
            row = cursor.fetchone()
            if not row:
                return None, []

            p_obj = pregunta(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8])

            cursor.execute(
                """
                SELECT id, pregunta_id, texto, es_correcta, orden
                FROM opciones WHERE pregunta_id = %s ORDER BY orden ASC
                """,
                (pregunta_id,),
            )
            op_rows = cursor.fetchall()
            opciones = [
                opcion(o[0], o[1], o[2], bool(o[3]), o[4])
                for o in op_rows
            ]
            return p_obj, opciones
        except Exception as ex:
            raise Exception(ex)

    @classmethod
    def update(cls, db, Pregunta, lista_opciones):
        try:
            cursor = db.connection.cursor()
            sql = """
                UPDATE preguntas
                SET enunciado = %s, tipo = %s, ambito = %s, especialidad_id = %s,
                    imagen = %s, puntos = %s, activa = %s
                WHERE id = %s
            """
            cursor.execute(sql, (
                Pregunta.enunciado,
                Pregunta.tipo,
                Pregunta.ambito,
                Pregunta.especialidad_id,
                Pregunta.imagen,
                Pregunta.puntos,
                Pregunta.activa,
                Pregunta.id,
            ))

            # Reemplazar opciones anteriores
            cursor.execute("DELETE FROM opciones WHERE pregunta_id = %s", (Pregunta.id,))

            if lista_opciones:
                for op in lista_opciones:
                    sql_op = """
                        INSERT INTO opciones (pregunta_id, texto, es_correcta, orden)
                        VALUES (%s, %s, %s, %s)
                    """
                    cursor.execute(sql_op, (
                        Pregunta.id,
                        op.texto,
                        op.es_correcta,
                        op.orden,
                    ))

            db.connection.commit()
            return True
        except Exception as ex:
            db.connection.rollback()
            raise Exception(ex)

    @classmethod
    def delete(cls, db, pregunta_id):
        try:
            cursor = db.connection.cursor()
            cursor.execute("DELETE FROM opciones WHERE pregunta_id = %s", (pregunta_id,))
            cursor.execute("DELETE FROM preguntas WHERE id = %s", (pregunta_id,))
            db.connection.commit()
            return True
        except Exception as ex:
            db.connection.rollback()
            raise Exception(ex)
    @classmethod
    def limpiar_html_bd(cls, db):
        from models.entities.moodle_parser import limpiar_html
        try:
            cursor = db.connection.cursor()

            # Limpiar preguntas
            cursor.execute("SELECT id, enunciado FROM preguntas")
            for pid, enunciado in cursor.fetchall():
                limpio = limpiar_html(enunciado)
                if limpio != enunciado:
                    cursor.execute(
                        "UPDATE preguntas SET enunciado = %s WHERE id = %s",
                        (limpio, pid)
                    )

            # Limpiar opciones
            cursor.execute("SELECT id, texto FROM opciones")
            for oid, texto in cursor.fetchall():
                limpio = limpiar_html(texto)
                if limpio != texto:
                    cursor.execute(
                        "UPDATE opciones SET texto = %s WHERE id = %s",
                        (limpio, oid)
                    )

            db.connection.commit()
            return True
        except Exception as ex:
            db.connection.rollback()
            raise Exception(ex)
        
    @classmethod
    def get_especialidades(cls, db):
        try:
            cursor = db.connection.cursor()
            cursor.execute("SELECT id, nombre FROM especialidades ORDER BY nombre ASC")
            return cursor.fetchall()
        except Exception as ex:
            raise Exception(ex)