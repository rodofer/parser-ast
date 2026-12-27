from parser.c.construccion import generar_arbol
from parser.c.traduccion import traducir
from parser.c.validacion import revisar
from parser.ejecucion import ejecutar_programa
from parser.serializacion import serializar_traza


def generar_traza(codigo: str) -> dict:
    """Genera la traza JSON-LD de un programa en C."""
    arbol = generar_arbol(codigo)
    revisar(arbol)
    _, pasos = ejecutar_programa(traducir(arbol))
    return serializar_traza(pasos)
