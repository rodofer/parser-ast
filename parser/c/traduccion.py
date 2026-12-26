import ast

from pycparser import c_ast, c_generator

from parser.c.validacion import cuerpo_de_main, cuerpo_del_ciclo

GENERADOR = c_generator.CGenerator()
OPERACIONES = {'+=': ast.Add, '-=': ast.Sub, '*=': ast.Mult}
INCREMENTOS = {'p++': ast.Add, '++': ast.Add, 'p--': ast.Sub, '--': ast.Sub}
COMPARACIONES = {'<': ast.Lt, '<=': ast.LtE, '>': ast.Gt, '>=': ast.GtE, '==': ast.Eq, '!=': ast.NotEq}


def traducir(arbol: c_ast.FileAST) -> ast.Module:
    """Traduce un programa C ya validado a los nodos AST que ejecuta parser.ejecucion."""
    cuerpo = [_traducir_instruccion(nodo) for nodo in cuerpo_de_main(arbol)]
    return ast.fix_missing_locations(ast.Module(body=cuerpo, type_ignores=[]))


def _traducir_instruccion(nodo):
    traducido = _traducir_nodo(nodo)
    if not isinstance(nodo, c_ast.While):
        traducido.texto_original = GENERADOR.visit(nodo)
    return traducido


def _traducir_nodo(nodo):
    match nodo:
        case c_ast.Decl():
            destino = _ubicar(ast.Name(id=nodo.name, ctx=ast.Store()), nodo)
            return _ubicar(ast.Assign(targets=[destino], value=_traducir_expresion(nodo.init)), nodo)
        case c_ast.Assignment(op='='):
            destino = _variable(nodo.lvalue, ast.Store())
            return _ubicar(ast.Assign(targets=[destino], value=_traducir_expresion(nodo.rvalue)), nodo)
        case c_ast.Assignment():
            destino = _variable(nodo.lvalue, ast.Store())
            operacion = OPERACIONES[nodo.op]()
            return _ubicar(ast.AugAssign(target=destino, op=operacion, value=_traducir_expresion(nodo.rvalue)), nodo)
        case c_ast.While():
            cuerpo = [_traducir_instruccion(i) for i in cuerpo_del_ciclo(nodo.stmt)]
            return _ubicar(ast.While(test=_traducir_condicion(nodo.cond), body=cuerpo, orelse=[]), nodo)
        case c_ast.UnaryOp(op=op) if op in INCREMENTOS:
            destino = _variable(nodo.expr, ast.Store())
            uno = _ubicar(ast.Constant(1), nodo)
            return _ubicar(ast.AugAssign(target=destino, op=INCREMENTOS[op](), value=uno), nodo)
        case _:
            raise NotImplementedError(f'traducir no implementa {type(nodo).__name__}')


def _traducir_condicion(nodo: c_ast.BinaryOp):
    comparacion = ast.Compare(
        left=_traducir_expresion(nodo.left),
        ops=[COMPARACIONES[nodo.op]()],
        comparators=[_traducir_expresion(nodo.right)],
    )
    comparacion.texto_original = GENERADOR.visit(nodo)
    return _ubicar(comparacion, nodo)


def _traducir_expresion(nodo):
    match nodo:
        case c_ast.Constant():
            return _ubicar(ast.Constant(_entero(nodo.value)), nodo)
        case c_ast.ID():
            return _variable(nodo, ast.Load())
        case c_ast.UnaryOp(op='-'):
            return _ubicar(ast.Constant(-_entero(nodo.expr.value)), nodo)
        case _:
            raise NotImplementedError(f'traducir no implementa {type(nodo).__name__}')


def _variable(nodo: c_ast.ID, contexto):
    return _ubicar(ast.Name(id=nodo.name, ctx=contexto), nodo)


def _entero(texto):
    """Convierte una constante entera de C (decimal, octal 010 o hexadecimal 0x10)."""
    texto = texto.rstrip('uUlL')
    if len(texto) > 1 and texto[0] == '0' and texto.isdigit():
        return int(texto, 8)
    return int(texto, 0)


def _ubicar(nuevo, original):
    """Copia la línea y la columna del nodo de C al nodo ast."""
    nuevo.lineno = original.coord.line
    nuevo.col_offset = original.coord.column - 1
    return nuevo
