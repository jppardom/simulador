import pytest
from app import app

@pytest.fixture
def client():
    # Configuramos la app en modo de pruebas
    app.config['TESTING'] = True
    with app.test_client() as client:
        # 'with' asegura que se limpie todo después de cada prueba
        yield client