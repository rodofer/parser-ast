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
