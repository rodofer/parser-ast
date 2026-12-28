import pytest
from pycparser import c_ast

from parser.c.construccion import ErrorDeSintaxis, generar_arbol


def buscar_while(arbol):
    encontrados = []

    class Visitante(c_ast.NodeVisitor):
        def visit_While(self, nodo):
            encontrados.append(nodo)
            self.generic_visit(nodo)
    
    Visitante().visit(arbol)
    return encontrados[0]


def test_fragmento_conserva_lineas():
    codigo = "int contador = 0;\nwhile (contador < 3){\n    contador++;\n}\n"
    assert buscar_while(generar_arbol(codigo)).coord.line == 2


def test_programa_completo_con_include_conserva_lineas():
    codigo = (
        "#include <stdio.h>\n"
        "int main(void) {\n"
        "    int contador = 0;\n"
        "    while (contador < 3) {\n"
        "        contador++;\n"
        "    }\n"
        "    return 0;\n"
        "}\n"
    )
    assert buscar_while(generar_arbol(codigo)).coord.line == 4


def test_error_de_sintaxis_informa_linea():
    codigo = "int contador = 0;\nwhile (contador < 3 {\n    contador++;\n}\n"
    with pytest.raises(ErrorDeSintaxis, match='línea 2'):
        generar_arbol(codigo)


def test_error_de_sintaxis_en_espanol():
    codigo = "int contador = 0;\nwhile (contador < 3 {\n    contador++;\n}\n"
    with pytest.raises(ErrorDeSintaxis, match='antes de «{»'):
        generar_arbol(codigo)
