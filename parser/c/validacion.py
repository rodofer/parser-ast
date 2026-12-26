from pycparser import c_ast

from parser.errores import NodoNoPermitidoError


ASIGNACIONES = ('=', '+=', '-=', '*=')
INCREMENTOS = ('p++', 'p--', '++', '--')
COMPARACIONES = ('<', '<=', '>', '>=', '==', '!=')


def revisar(arbol: c_ast.FileAST):
    """Comprueba que el programa use solo el subconjunto de C admitido."""
    declaradas = set()
    for instruccion in cuerpo_de_main(arbol):
        _revisar_instruccion(instruccion, declaradas)


def cuerpo_de_main(arbol):
    for nodo in arbol.ext:
        if not (isinstance(nodo, c_ast.FuncDef) and nodo.decl.name == 'main'):
            raise NodoNoPermitidoError(
                f'Solo se admite la función main, sin otras funciones ni variables fuera de ella (línea {nodo.coord.line}).'
            )
    if len(arbol.ext) != 1:
        raise NodoNoPermitidoError('El programa debe tener una sola función main.')
    instrucciones = arbol.ext[0].body.block_items or []
    if instrucciones and _es_return_cero(instrucciones[-1]):
        instrucciones = instrucciones[:-1]
    return instrucciones


def _es_return_cero(nodo):
    return isinstance(nodo, c_ast.Return) and nodo.expr is not None and \
    isinstance(nodo.expr, c_ast.Constant) and nodo.expr.value == '0'


def _revisar_instruccion(nodo, declaradas, dentro_de_ciclo=False):
    match nodo:
        case c_ast.Decl() if not dentro_de_ciclo:
            _revisar_declaracion(nodo, declaradas)
        case c_ast.Decl():
            raise NodoNoPermitidoError(
                f'Declara la variable {nodo.name} antes del ciclo (línea {nodo.coord.line}).'
            )
        case c_ast.While():
            _revisar_condicion(nodo.cond, declaradas)
            for instruccion in cuerpo_del_ciclo(nodo.stmt):
                _revisar_instruccion(instruccion, declaradas, dentro_de_ciclo=True)
        case c_ast.Assignment(op=op, lvalue=c_ast.ID()) if op in ASIGNACIONES:
            _revisar_variable(nodo.lvalue, declaradas)
            _revisar_expresion(nodo.rvalue, declaradas)
        case c_ast.UnaryOp(op=op, expr=c_ast.ID()) if op in INCREMENTOS:
            _revisar_variable(nodo.expr, declaradas)
        case _:
            _no_permitido(nodo)


def _revisar_declaracion(nodo: c_ast.Decl, declaradas):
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
    _revisar_expresion(nodo.init, declaradas)
    if nodo.name in declaradas:
        raise NodoNoPermitidoError(
            f'La variable {nodo.name} (línea {nodo.coord.line}) ya fue declarada.'
        )
    declaradas.add(nodo.name)


def cuerpo_del_ciclo(nodo):
    if isinstance(nodo, c_ast.Compound):
        return nodo.block_items or []
    return [nodo]


def _revisar_condicion(nodo, declaradas):
    match nodo:
        case c_ast.BinaryOp(op=op) if op in COMPARACIONES:
            _revisar_expresion(nodo.left, declaradas)
            _revisar_expresion(nodo.right, declaradas)
        case _:
            _no_permitido(nodo)


def _revisar_expresion(nodo, declaradas):
    match nodo:
        case c_ast.Constant(type='int'):
            return
        case c_ast.ID():
            _revisar_variable(nodo, declaradas)
        case c_ast.UnaryOp(op='-', expr=c_ast.Constant(type='int')):
            return
        case _:
            _no_permitido(nodo)


def _revisar_variable(nodo: c_ast.ID, declaradas):
    if nodo.name not in declaradas:
        raise NodoNoPermitidoError(
            f'La variable {nodo.name} (línea {nodo.coord.line}) no está declarada.'
        )


def _no_permitido(nodo):
    raise NodoNoPermitidoError(
        f'La instrucción {type(nodo).__name__} (línea {nodo.coord.line}) no está permitida.'
    )
