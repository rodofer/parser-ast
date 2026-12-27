import ast
import json

from parser.ejecucion import ejecutar_programa
from parser.serializacion import serializar_traza

CONTADOR_SUMA = (
    "contador = 0\n"
    "suma = 0\n"
    "while contador < 3:\n"
    "    contador += 1\n"
    "    suma += contador\n"
)


def test_traza_contador_suma_coincide_con_referencia():
    arbol = ast.parse(CONTADOR_SUMA)
    _, pasos = ejecutar_programa(arbol)
    with open('ejemplos/contador_suma.json', encoding='utf-8') as archivo:
        referencia = json.load(archivo)
    assert serializar_traza(pasos) == referencia
