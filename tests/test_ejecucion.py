import ast

import pytest

from parser.construccion import leer_archivo, generar_arbol
from parser.ejecucion import (
    MAX_ITERACIONES,
    LimiteIteracionesError,
    ejecutar_instruccion,
    ejecutar_programa,
    evaluar_expresion,
)


def test_contador_suma_memoria_final():
    codigo = leer_archivo('ejemplos/contador_suma.py')
    arbol = generar_arbol(codigo)
    memoria, _ = ejecutar_programa(arbol)
    assert memoria == {'contador': 3, 'suma': 6}


def test_contador_suma_genera_doce_pasos():
    codigo = leer_archivo('ejemplos/contador_suma.py')
    arbol = generar_arbol(codigo)
    _, pasos = ejecutar_programa(arbol)
    assert len(pasos) == 12


def test_ultima_evaluacion_termina_el_ciclo():
    codigo = leer_archivo('ejemplos/contador_suma.py')
    arbol = generar_arbol(codigo)
    _, pasos = ejecutar_programa(arbol)
    ultimo = pasos[-1]
    assert ultimo['tipo'] == 'evalua'
    assert ultimo['resultado'] is False
    assert ultimo['iteracion'] == 3


def test_comparacion_verdadera_y_falsa():
    nodo = ast.parse('contador < 3', mode='eval').body
    assert evaluar_expresion(nodo, {'contador': 2}) is True
    assert evaluar_expresion(nodo, {'contador': 3}) is False


@pytest.mark.parametrize('expresion, memoria, esperado', [
    ('x <= 3', {'x': 3}, True),
    ('x <= 3', {'x': 4}, False),
    ('x > 0', {'x': 1}, True),
    ('x > 0', {'x': 0}, False),
    ('x >= 2', {'x': 2}, True),
    ('x >= 2', {'x': 1}, False),
    ('x == 6', {'x': 6}, True),
    ('x != 6', {'x': 6}, False),
])
def test_comparaciones_admitidas(expresion, memoria, esperado):
    nodo = ast.parse(expresion, mode='eval').body
    assert evaluar_expresion(nodo, memoria) is esperado


def test_asignacion_compuesta_usa_valor_anterior():
    memoria = {'contador': 4}
    pasos = []
    nodo = ast.parse('contador += 1').body[0]
    ejecutar_instruccion(nodo, memoria, pasos)
    assert memoria == {'contador': 5}
    assert pasos[0]['valor_anterior'] == 4
    assert pasos[0]['valor_nuevo'] == 5


@pytest.mark.parametrize('instruccion, anterior, nuevo', [
    ('x -= 1', 4, 3),
    ('x *= 3', 4, 12),
])
def test_asignaciones_compuestas_admitidas(instruccion, anterior, nuevo):
    memoria = {'x': anterior}
    pasos = []
    ejecutar_instruccion(ast.parse(instruccion).body[0], memoria, pasos)
    assert memoria == {'x': nuevo}
    assert pasos[0]['valor_anterior'] == anterior
    assert pasos[0]['valor_nuevo'] == nuevo


def test_ciclo_en_limite_termina():
    codigo = f"""x = 0
while x < {MAX_ITERACIONES}:
    x += 1
"""
    memoria, _ = ejecutar_programa(generar_arbol(codigo))
    assert memoria == {'x': MAX_ITERACIONES}


def test_ciclo_supera_limite_se_detiene():
    codigo = f"""x = 0
while x < {MAX_ITERACIONES + 1}:
    x += 1
"""
    arbol = generar_arbol(codigo)
    with pytest.raises(LimiteIteracionesError, match='posible ciclo infinito'):
        ejecutar_programa(arbol)


def test_expresion_no_implementada():
    nodo = ast.parse('contador + 1', mode='eval').body
    with pytest.raises(NotImplementedError, match='BinOp'):
        evaluar_expresion(nodo, {'contador': 0})


def test_instruccion_usa_texto_original():
    nodo = ast.parse('x = 1').body[0]
    nodo.texto_original = 'int x = 1'
    pasos = []
    ejecutar_instruccion(nodo, {}, pasos)
    assert pasos[0]['instruccion'] == 'int x = 1'
