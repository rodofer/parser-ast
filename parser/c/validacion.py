from pycparser import c_ast

from parser.errores import NodoNoPermitidoError


ASIGNACIONES = ('=', '+=', '-=', '*=')
INCREMENTOS = ('p++', 'p--', '++', '--')
COMPARACIONES = ('<', '<=', '>', '>=', '==', '!=')


def revisar(arbol: c_ast.FileAST):
    """Comprueba que el programa use solo el subconjunto de C admitido."""
    for instruccion in _cuerpo_de_main(arbol):
        _revisar_instruccion(instruccion)


def _cuerpo_de_main(arbol):
    funcion = arbol.ext[0]
    return funcion.body.block_items or []


def _revisar_instruccion(nodo, dentro_de_ciclo=False):
    match nodo:
        case c_ast.Decl() if not dentro_de_ciclo:
            _revisar_declaracion(nodo)
        case c_ast.Decl():
            raise NodoNoPermitidoError(
                f'Declara la variable {nodo.name} antes del ciclo (línea {nodo.coord.line}).'
            )
        case c_ast.While():
            _revisar_condicion(nodo.cond)
            for instruccion in _cuerpo(nodo.stmt):
                _revisar_instruccion(instruccion, dentro_de_ciclo=True)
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


def _cuerpo(nodo):
    if isinstance(nodo, c_ast.Compound):
        return nodo.block_items or []
    return [nodo]


def _revisar_condicion(nodo):
    match nodo:
        case c_ast.BinaryOp(op=op) if op in COMPARACIONES:
            _revisar_expresion(nodo.left)
            _revisar_expresion(nodo.right)
        case _:
            _no_permitido(nodo)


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
