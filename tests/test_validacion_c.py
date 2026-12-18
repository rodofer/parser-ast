import pytest

from parser.c.construccion import generar_arbol
from parser.c.validacion import revisar
from parser.errores import NodoNoPermitidoError


def test_declaracion_int_con_valor_inicial():
    revisar(generar_arbol("int contador = 0;\nint suma = -1;\nint copia = contador;\n"))


def test_declaracion_sin_valor_inicial():
    with pytest.raises(NodoNoPermitidoError, match='línea 2'):
        revisar(generar_arbol("int contador = 0;\nint suma;\n"))


def test_tipo_distinto_de_int():
    with pytest.raises(NodoNoPermitidoError, match='línea 1'):
        revisar(generar_arbol("float promedio = 0;\n"))


def test_asignaciones_admitidas():
    revisar(generar_arbol(
        "int x = 0;\nint y = 2;\nx = 5;\nx = y;\nx += 1;\nx -= y;\nx *= 3;\n"
    ))


def test_incrementos_como_instruccion():
    revisar(generar_arbol("int x = 0;\nx++;\nx--;\n++x;\n--x;\n"))


def test_asignacion_compuesta_no_admitida():
    with pytest.raises(NodoNoPermitidoError, match='línea 2'):
        revisar(generar_arbol("int x = 8;\nx /= 2;\n"))


def test_incremento_dentro_de_expresion():
    with pytest.raises(NodoNoPermitidoError, match='línea 3'):
        revisar(generar_arbol("int x = 0;\nint y = 0;\ny = x++;\n"))


@pytest.mark.parametrize('condicion', ['x < 3', 'x <= 3', 'x > 0', 'x >= 0', 'x == 3', 'x != 3'])
def test_while_con_comparaciones(condicion):
    revisar(generar_arbol(f"int x = 0;\nwhile ({condicion}) {{\n    x++;\n}}\n"))


def test_while_anidado_y_sin_llaves():
    revisar(generar_arbol(
        "int i = 0;\nint j = 0;\nwhile (i < 2) {\n    j = 0;\n    while (j < 2)\n        j++;\n    i++;\n}\n"
    ))


def test_declaracion_dentro_del_ciclo():
    with pytest.raises(NodoNoPermitidoError, match='línea 3'):
        revisar(generar_arbol("int i = 0;\nwhile (i < 3) {\n    int x = 0;\n    i++;\n}\n"))


def test_incremento_en_la_condicion():
    with pytest.raises(NodoNoPermitidoError, match='línea 2'):
        revisar(generar_arbol("int i = 0;\nwhile (i++ < 3) {\n}\n"))


@pytest.mark.parametrize('codigo, linea', [
    ("int i = 0;\nfor (i = 0; i < 3; i++) {\n}\n", 'línea 2'),
    ("int i = 0;\nif (i < 3) {\n    i++;\n}\n", 'línea 2'),
    ('int i = 0;\nwhile (i < 3) {\n    printf("%d", i);\n    i++;\n}\n', 'línea 3'),
])
def test_instrucciones_no_admitidas(codigo, linea):
    with pytest.raises(NodoNoPermitidoError, match=linea):
        revisar(generar_arbol(codigo))
