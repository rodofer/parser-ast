# parser-ast

Servicio que genera la traza de ejecución (JSON-LD) del Depurador Visual Interactivo a partir de código C.

## Instalación

Requiere Python 3.10 o superior

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest
```

## Integración

- El formato de la traza está especificado en `docs/traza.md`.
- Integrar solo vía API; no importar módulos internos.
- Reportar dudas o problemas como issues.


## Subconjunto de C admitido

Se acepta un programa completo (`#include`, `int main(void) { ... return 0; }`) o solo un fragmento con las instrucciones. Los números de línea de la traza corresponden al código enviado.

| se admite | ejemplo |
|---|---|
| declaración `int` con valor inicial | `int suma = 0;` |
| asignación | `x = 5;` `x += y;` `x -= 1;` `x *= 2;` |
| incremento y decremento como instrucción aparte | `x++;` `x--;` |
| ciclo `while` con una comparación | `<` `<=` `>` `>=` `==` `!=` |

No se admiten: `for`, `do-while`, `if`, `printf` u otras llamadas, otras funciones, variables globales, `int x;` sin valor inicial, declaraciones dentro del ciclo, operaciones como `x = x + 1`, división ni módulo. Las variables deben declararse antes de usarse, y una sola vez.


## API

Levantar el servidor:

```bash
uvicorn api.main:app --reload
```

Documentación interactiva: http://127.0.0.1:8000/docs

### POST /traza

Solicitud: `{"codigo": "<código C>"}`

| situación | HTTP | `detail.tipo` |
|---|---|---|
| código válido | 200 | (traza JSON-LD, ver `docs/traza.md`) |
| error de sintaxis | 422 | `ErrorDeSintaxis` |
| construcción no soportada | 422 | `NodoNoPermitido` |
| ciclo supera 1000 iteraciones | 422 | `LimiteDeIteraciones` |
| solicitud mal formada (falta `codigo` o supera 5000 caracteres) | 422 | `SolicitudInvalida` |

Los errores responden `{"detail": {"tipo": "...", "mensaje": "..."}}`.
