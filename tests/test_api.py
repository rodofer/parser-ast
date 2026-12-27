from fastapi.testclient import TestClient

from api.main import app, MAX_LARGO_CODIGO

cliente = TestClient(app)


def leer(ruta):
    with open(ruta, encoding='utf-8') as archivo:
        return archivo.read()


def test_traza_contador_suma():
    respuesta = cliente.post('/traza', json={'codigo': leer('ejemplos/contador_suma_completo.c')})
    assert respuesta.status_code == 200
    traza = respuesta.json()
    assert traza['versionFormato'] == '1.0'
    assert [p['instruccion'] for p in traza['@graph'][:4]] == [
        'int contador = 0', 'int suma = 0', 'evaluar contador < 3', 'contador++'
    ]


def test_codigo_no_permitido_devuelve_422():
    codigo = (
        "int i = 0;\n"
        "for (i = 0; i < 3; i++) {\n"
        "}\n"
    )
    respuesta = cliente.post('/traza', json={'codigo': codigo})
    assert respuesta.status_code == 422
    assert respuesta.json()['detail']['tipo'] == "NodoNoPermitido"
    assert 'línea 2' in respuesta.json()['detail']['mensaje']


def test_error_de_sintaxis_devuelve_422():
    respuesta = cliente.post('/traza', json={'codigo': 'int contador 2;\n'})
    assert respuesta.status_code == 422
    assert respuesta.json()['detail']['tipo'] == "ErrorDeSintaxis"
    assert 'línea 1' in respuesta.json()['detail']['mensaje']


def test_codigo_python_devuelve_422():
    codigo = "contador = 0\nwhile contador < 3:\n    contador += 1\n"
    respuesta = cliente.post('/traza', json={'codigo': codigo})
    assert respuesta.status_code == 422
    assert respuesta.json()['detail']['tipo'] == "ErrorDeSintaxis"


def test_ciclo_sin_fin_devuelve_422():
    codigo = (
        "int x = 0;\n"
        "while (x < 1) {\n"
        "    x += 0;\n"
        "}\n"
    )
    respuesta = cliente.post('/traza', json={'codigo': codigo})
    assert respuesta.status_code == 422
    assert respuesta.json()['detail']['tipo'] == "LimiteDeIteraciones"


def test_peticion_sin_codigo_devuelve_422():
    respuesta = cliente.post('/traza', json={})
    assert respuesta.status_code == 422
    assert respuesta.json()['detail']['tipo'] == "SolicitudInvalida"


def test_codigo_demasiado_largo_devuelve_422():
    codigo = "int x = 0;\n" * (MAX_LARGO_CODIGO // 11 + 1)
    respuesta = cliente.post('/traza', json={'codigo': codigo})
    assert respuesta.status_code == 422
    assert respuesta.json()['detail']['tipo'] == "SolicitudInvalida"
