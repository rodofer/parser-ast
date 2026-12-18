from pycparser import c_ast

from parser.errores import NodoNoPermitidoError


ASIGNACIONES = ('=', '+=', '-=', '*=')
INCREMENTOS = ('p++', 'p--', '++', '--')


def revisar(arbol: c_ast.FileAST):
    """Comprueba que el programa use solo el subconjunto de C admitido."""
    for instruccion in _cuerpo_de_main(arbol):
        _revisar_instruccion(instruccion)


def _cuerpo_de_main(arbol):
    funcion = arbol.ext[0]
    return funcion.body.block_items or []


def _revisar_instruccion(nodo):
    match nodo:
        case c_ast.Decl():
            _revisar_declaracion(nodo)
        case c_ast.Assignment(op=op, lvalue=c_ast.ID()) if op in ASIGNACIONES:
            _revisar_expresion(nodo.rvalue)
        case c_ast.UnaryOp(op=op, expr=c_ast.ID()) if op in INCREMENTOS:
            return
        case _:
            _no_permitido(nodo)


def _revisar_declaracion(nodo: c_ast.Decl):
    tipo = nodo.type
    if not (isinstance(tipo, c_ast.TypeDecl)
            and isinstance(tipo.type, c_ast.IdentifierType)
            and tipo.type.names == ['int']):
        raise NodoNoPermitidoError(
            f'Solo se admiten variables int (línea {nodo.coord.line}).'
        )
    if nodo.init is None:
        raise NodoNoPermitidoError(
            f'La variable {nodo.name} (línea {nodo.coord.line}) debe tener un valor inicial.'
        )
    _revisar_expresion(nodo.init)


def _revisar_expresion(nodo):
    match nodo:
        case c_ast.Constant(type='int'):
            return
        case c_ast.ID():
            return
        case c_ast.UnaryOp(op='-', expr=c_ast.Constant(type='int')):
            return
        case _:
            _no_permitido(nodo)


def _no_permitido(nodo):
    raise NodoNoPermitidoError(
        f'La instrucción {type(nodo).__name__} (línea {nodo.coord.line}) no está permitida.'
    )
