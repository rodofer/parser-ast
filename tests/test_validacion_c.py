import pytest

from parser.c.construccion import generar_arbol
from parser.c.validacion import revisar
from parser.errores import NodoNoPermitidoError


def test_declaracion_int_con_valor_inicial():
    revisar(generar_arbol(
        "int contador = 0;\n"
        "int suma = -1;\n"
        "int copia = contador;\n"
    ))


def test_declaracion_sin_valor_inicial():
    with pytest.raises(NodoNoPermitidoError, match='línea 2'):
        revisar(generar_arbol(
            "int contador = 0;\n"
            "int suma;\n"
        ))


def test_tipo_distinto_de_int():
    with pytest.raises(NodoNoPermitidoError, match='línea 1'):
        revisar(generar_arbol("float promedio = 0;\n"))


def test_asignaciones_admitidas():
    revisar(generar_arbol(
        "int x = 0;\n"
        "int y = 2;\n"
        "x = 5;\n"
        "x = y;\n"
        "x += 1;\n"
        "x -= y;\n"
        "x *= 3;\n"
    ))


def test_incrementos_como_instruccion():
    revisar(generar_arbol(
        "int x = 0;\n"
        "x++;\n"
        "x--;\n"
        "++x;\n"
        "--x;\n"
    ))


def test_asignacion_compuesta_no_admitida():
    with pytest.raises(NodoNoPermitidoError, match='línea 2'):
        revisar(generar_arbol(
            "int x = 8;\n"
            "x /= 2;\n"
        ))


def test_incremento_dentro_de_expresion():
    with pytest.raises(NodoNoPermitidoError, match='línea 3'):
        revisar(generar_arbol(
            "int x = 0;\n"
            "int y = 0;\n"
            "y = x++;\n"
        ))


@pytest.mark.parametrize('condicion', ['x < 3', 'x <= 3', 'x > 0', 'x >= 0', 'x == 3', 'x != 3'])
def test_while_con_comparaciones(condicion):
    revisar(generar_arbol(
        "int x = 0;\n"
        f"while ({condicion}) {{\n"
        "    x++;\n"
        "}\n"
    ))


def test_while_anidado_y_sin_llaves():
    revisar(generar_arbol(
        "int i = 0;\n"
        "int j = 0;\n"
        "while (i < 2) {\n"
        "    j = 0;\n"
        "    while (j < 2)\n"
        "        j++;\n"
        "    i++;\n"
        "}\n"
    ))


def test_declaracion_dentro_del_ciclo():
    with pytest.raises(NodoNoPermitidoError, match='línea 3'):
        revisar(generar_arbol(
            "int i = 0;\n"
            "while (i < 3) {\n"
            "    int x = 0;\n"
            "    i++;\n"
            "}\n"
        ))


def test_incremento_en_la_condicion():
    with pytest.raises(NodoNoPermitidoError, match='línea 2'):
        revisar(generar_arbol(
            "int i = 0;\n"
            "while (i++ < 3) {\n"
            "}\n"
        ))


@pytest.mark.parametrize('codigo, linea', [
    (
        "int i = 0;\n"
        "for (i = 0; i < 3; i++) {\n"
        "}\n",
        'línea 2'
    ),
    (
        "int i = 0;\n"
        "if (i < 3) {\n"
        "    i++;\n"
        "}\n",
        'línea 2'
    ),
    (
        'int i = 0;\n'
        'while (i < 3) {\n'
        '    printf("%d", i);\n'
        '    i++;\n'
        '}\n',
        'línea 3'
    ),
])
def test_instrucciones_no_admitidas(codigo, linea):
    with pytest.raises(NodoNoPermitidoError, match=linea):
        revisar(generar_arbol(codigo))


def test_programa_completo_con_return():
    revisar(generar_arbol(
        "#include <stdio.h>\n"
        "int main(void) {\n"
        "    int contador = 0;\n"
        "    while (contador < 3) {\n"
        "        contador++;\n"
        "    }\n"
        "    return 0;\n"
        "}\n"
    ))


def test_return_antes_del_final():
    with pytest.raises(NodoNoPermitidoError, match='línea 3'):
        revisar(generar_arbol(
            "int main(void) {\n"
            "    int x = 0;\n"
            "    return 0;\n"
            "    x++;\n"
            "}\n"
        ))


def test_return_dentro_del_ciclo():
    with pytest.raises(NodoNoPermitidoError, match='línea 4'):
        revisar(generar_arbol(
            "int main(void) {\n"
            "    int x = 0;\n"
            "    while (x < 3) {\n"
            "        return 0;\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        ))


def test_otra_funcion_ademas_de_main():
    with pytest.raises(NodoNoPermitidoError, match='línea 1'):
        revisar(generar_arbol(
            "int doble(int n) {\n"
            "    return n;\n"
            "}\n"
            "int main(void) {\n"
            "    return 0;\n"
            "}\n"
        ))


def test_variable_global():
    with pytest.raises(NodoNoPermitidoError, match='línea 1'):
        revisar(generar_arbol(
            "int total = 0;\n"
            "int main(void) {\n"
            "    return 0;\n"
            "}\n"
        ))


@pytest.mark.parametrize('codigo, linea', [
    (
        "int x = 0;\n"
        "y = 1;\n",
        'línea 2'
    ),
    (
        "int x = 0;\n"
        "x = y;\n",
        'línea 2'
    ),
    (
        "int x = 0;\n"
        "y++;\n",
        'línea 2'
    ),
    (
        "int x = 0;\n"
        "while (y < 3) {\n"
        "    x++;\n"
        "}\n",
        'línea 2'
    ),
    (
        "int x = x;\n",
        'línea 1'
    ),
])
def test_variable_no_declarada(codigo, linea):
    with pytest.raises(NodoNoPermitidoError, match=f'{linea}.*no está declarada'):
        revisar(generar_arbol(codigo))


def test_variable_declarada_dos_veces():
    with pytest.raises(NodoNoPermitidoError, match='línea 2'):
        revisar(generar_arbol(
            "int x = 0;\n"
            "int x = 1;\n"
        ))


@pytest.mark.parametrize('codigo, mensaje', [
    (
        "int i = 0;\n"
        "for (i = 0; i < 3; i++) {\n"
        "}\n",
        'La instrucción for (línea 2) no está disponible; usa un ciclo while.'
    ),
    (
        "int i = 0;\n"
        "if (i < 3) {\n"
        "    i++;\n"
        "}\n",
        'La instrucción if (línea 2) no está disponible en estos ejercicios.'
    ),
    (
        'int i = 0;\n'
        'printf("%d", i);\n',
        'La llamada a printf (línea 2) no está disponible en estos ejercicios.'
    ),
    (
        "int x = 8;\n"
        "x /= 2;\n",
        'La asignación /= (línea 2) no está disponible; usa =, +=, -= o *=.'
    ),
    (
        "int x = 0;\n"
        "int y = 0;\n"
        "y = x++;\n",
        'El incremento o decremento de la línea 3 solo se admite como instrucción aparte, por ejemplo x++;'
    ),
    (
        "int x = 0;\n"
        "x = x + 1;\n",
        'La operación + (línea 2) no está disponible en esta parte del código.'
    ),
])
def test_mensajes_para_estudiantes(codigo, mensaje):
    with pytest.raises(NodoNoPermitidoError) as error:
        revisar(generar_arbol(codigo))
    assert str(error.value) == mensaje
