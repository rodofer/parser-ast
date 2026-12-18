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
