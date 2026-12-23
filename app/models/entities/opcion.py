class opcion:
    def __init__(self, id, pregunta_id, texto, es_correcta, orden):
        self.id = id
        self.pregunta_id = pregunta_id
        self.texto = texto
        self.es_correcta = es_correcta
        self.orden = orden
        
    def to_dict(self):
        return {
            "id": self.id,
            "pregunta_id": self.pregunta_id,
            "texto": self.texto,
            "es_correcta": self.es_correcta,
            "orden": self.orden,
        }