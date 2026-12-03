def test_login_pagina_carga(client):
    """Prueba que la ruta /login responda con un código 200 (Éxito)"""
    respuesta = client.get('/login')
    assert respuesta.status_code == 200
    # Verificamos que en el HTML aparezca la palabra "credenciales"
    assert b'credenciales' in respuesta.data

def test_acceso_denegado_sin_sesion(client):
    """Prueba que si alguien intenta entrar a /principal sin loguearse, lo redirija"""
    respuesta = client.get('/principal')
    # 302 significa "Redirección" (al login)
    assert respuesta.status_code == 302 
    assert b'/login' in respuesta.headers['Location']

def test_ruta_inexistente(client):
    """Prueba que una ruta que no existe devuelva 404"""
    respuesta = client.get('/esta-ruta-no-existe')
    assert respuesta.status_code == 404