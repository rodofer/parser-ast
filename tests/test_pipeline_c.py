import json

import pytest

from parser.c.construccion import ErrorDeSintaxis
from parser.c.pipeline import generar_traza
from parser.errores import NodoNoPermitidoError


def leer(ruta):
    with open(ruta, encoding='utf-8') as archivo:
        return archivo.read()


def sin_instruccion(traza):
    return [{k: v for k, v in paso.items() if k != 'instruccion'} for paso in traza['@graph']]


def test_traza_c_equivalente_python():
    traza = generar_traza(leer('ejemplos/contador_suma.c'))
    referencia = json.loads(leer('ejemplos/contador_suma.json'))
    assert traza['versionFormato'] == referencia['versionFormato']
    assert sin_instruccion(traza) == sin_instruccion(referencia)


def test_traza_c_muestra_instrucciones_c():
    traza = generar_traza(leer('ejemplos/contador_suma.c'))
    instrucciones = [paso['instruccion'] for paso in traza['@graph']]
    assert instrucciones[:5] == [
        "int contador = 0",
        "int suma = 0",
        "evaluar contador < 3",
        "contador++",
        "suma += contador",
    ]


def test_pipeline_rechaza_codigo_no_permitido():
    with pytest.raises(NodoNoPermitidoError, match='línea 2'):
        generar_traza(
            "int i = 0;\n"
            "for (i = 0; i < 3; i++) {\n"
            "}\n"
        )


def test_pipeline_propaga_error_sintaxis():
    with pytest.raises(ErrorDeSintaxis):
        generar_traza("int contador 2;\n")


def test_programa_completo_genera_misma_traza():
    fragmento = generar_traza(leer('ejemplos/contador_suma.c'))
    completo = generar_traza(leer('ejemplos/contador_suma_completo.c'))
    assert [p['linea'] for p in completo['@graph']] == [p['linea'] + 3 for p in fragmento['@graph']]
    assert [p['instruccion'] for p in completo['@graph']] == [p['instruccion'] for p in fragmento['@graph']]
