import re

from pycparser import c_parser

ENVOLTURA = 'int main(void) { '
PATRON_MAIN = re.compile(r'\bmain\s*\(')
PATRON_UBICACION = re.compile(r'^:(\d+):(\d+):\s*(.*)$')


class ErrorDeSintaxis(Exception):
    def __init__(self, mensaje, linea=None, columna=None):
        super().__init__(mensaje)
        self.linea = linea
        self.columna = columna


def quitar_directivas(codigo):
    """Reemplaza las líneas de preprocesador por líneas vacías."""
    return '\n'.join(
        '' if linea.lstrip().startswith('#') else linea
        for linea in codigo.split('\n')
    )


def generar_arbol(codigo):
    texto = quitar_directivas(codigo)
    envuelto = not PATRON_MAIN.search(texto)
    if envuelto:
        texto = ENVOLTURA + texto + '\n}'
    try:
        return c_parser.CParser().parse(texto)
    except c_parser.ParseError as e:
        raise _error_de_sintaxis(str(e), envuelto) from e


def _error_de_sintaxis(detalle: str, envuelto):
    coincidencia = PATRON_UBICACION.match(detalle)
    if not coincidencia:
        return ErrorDeSintaxis(f'Error de sintaxis: {detalle.lstrip(": ")}')
    linea, columna, resto = int(coincidencia[1]), int(coincidencia[2]), _traducir_detalle(coincidencia[3])
    if envuelto and linea == 1:
        columna -= len(ENVOLTURA)
    return ErrorDeSintaxis(
        f'Error de sintaxis en la línea {linea}, columna {columna}: {resto}',
        linea, columna,
    )


def _traducir_detalle(detalle: str):
    """Traduce el detalle de pycparser: 'before: {' para a ser 'antes de «{»'."""
    if detalle.startswith('before: '):
        return f'antes de «{detalle[len("before: "):]}»'
    return detalle
