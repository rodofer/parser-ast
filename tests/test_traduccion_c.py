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


def test_while_contador_suma():
    memoria, pasos = ejecutar(
        "int contador = 0;\n"
        "int suma = 0;\n"
        "while (contador < 3) {\n"
        "    contador++;\n"
        "    suma += contador;\n"
        "}\n"
    )
    assert memoria == {'contador': 3, 'suma': 6}
    evaluaciones = [p for p in pasos if p['tipo'] == 'evalua']
    assert [(p['linea'], p['iteracion'], p['resultado']) for p in evaluaciones] == [
        (3, 0, True), (3, 1, True), (3, 2, True), (3, 3, False)
    ]
    assert evaluaciones[0]['expresion'] == 'contador < 3'
    assert evaluaciones[0]['bloque'] == 'while_linea3'
    assert evaluaciones[0]['depende_de'] == ['contador']


@pytest.mark.parametrize('condicion, vueltas', [
    ('x < 3', 3), ('x <= 3', 4), ('x > 0', 0), ('x >= 1', 0), ('x == 0', 1), ('x != 3', 3),
])
def test_while_comparaciones(condicion, vueltas):
    _, pasos = ejecutar(
        "int x = 0;\n"
        f"while ({condicion}) {{\n"
        "    x++;\n"
        "}\n"
    )
    assert sum(1 for p in pasos if p['tipo'] == 'evalua' and p['resultado']) == vueltas


def test_while_anidado():
    memoria, pasos = ejecutar(
        "int i = 0;\n"
        "int total = 0;\n"
        "int j = 0;\n"
        "while (i < 2) {\n"
        "    j = 0;\n"
        "    while (j < 2)\n"
        "        j++;\n"
        "    total += j;\n"
        "    i++;\n"
        "}\n"
    )
    assert memoria == {'i': 2, 'total': 4, 'j': 2}
    assert {p['bloque'] for p in pasos if p['tipo'] == 'evalua'} == {'while_linea4', 'while_linea6'}


def test_instruccion_con_texto_de_c():
    _, pasos = ejecutar(
        "int x = 5;\n"
        "x++;\n"
        "--x;\n"
        "x += 2;\n"
        "while (x != 8)\n"
        "    x++;\n"
    )
    assert [p['instruccion'] for p in pasos[:4]] == ['int x = 5', 'x++', '--x', 'x += 2']
    assert pasos[4]['instruccion'] == 'evaluar x != 8'
    assert pasos[4]['expresion'] == 'x != 8'
