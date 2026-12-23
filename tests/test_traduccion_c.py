import pytest

from parser.c.construccion import generar_arbol
from parser.c.traduccion import traducir
from parser.c.validacion import revisar
from parser.ejecucion import ejecutar_programa


def ejecutar(codigo):
    arbol = generar_arbol(codigo)
    revisar(arbol)
    return ejecutar_programa(traducir(arbol))


def test_declaraciones():
    memoria, pasos = ejecutar(
        "int a = 5;\n"
        "int b = -2;\n"
        "int c = a;\n"
    )
    assert memoria == {'a': 5, 'b': -2, 'c': 5}
    assert [p['linea'] for p in pasos] == [1, 2, 3]
    assert all(p['valor_anterior'] is None for p in pasos)


def test_asignaciones():
    memoria, pasos = ejecutar(
        "int x = 1;\n"
        "int y = 3;\n"
        "x = y;\n"
        "x += 2;\n"
        "x -= 1;\n"
        "x *= 4;\n"
    )
    assert memoria == {'x': 16, 'y': 3}
    assert [(p['linea'], p['valor_nuevo']) for p in pasos[2:]] == [(3, 3), (4, 5), (5, 4), (6, 16)]


@pytest.mark.parametrize('constante, valor', [('42', 42), ('010', 8), ('0x10', 16)])
def test_constantes_enteras(constante, valor):
    memoria, _ = ejecutar(f"int x = {constante};\n")
    assert memoria == {'x': valor}


def test_incrementos():
    memoria, pasos = ejecutar(
        "int x = 5;\n"
        "x++;\n"
        "++x;\n"
        "x--;\n"
        "--x;\n"
    )
    assert memoria == {'x': 5}
    assert [(p['linea'], p['valor_anterior'], p['valor_nuevo']) for p in pasos[1:]] == [
        (2, 5, 6), (3, 6, 7), (4, 7, 6), (5, 6, 5)
    ]
