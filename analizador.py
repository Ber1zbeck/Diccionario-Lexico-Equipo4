from flask import Flask, request, jsonify
from flask_cors import CORS
import re
import ast
import operator as op

app = Flask(__name__)
CORS(app)

# ─────────────────────────────────────────────
# MINI LENGUAJE EN ESPAÑOL - EQUIPO 4
# Sintaxis principal:
#   imprimir (hola mundo):
#   entero x = 10:
#   flotante y = 3.5:
#   cadena saludo = hola mundo:
#   calcular (x + y * 2):
# ─────────────────────────────────────────────

PALABRAS_RESERVADAS = {
    "imprimir", "calcular", "entero", "flotante", "cadena", "booleano",
    "si", "sino", "mientras", "para", "retornar",
    "verdadero", "falso", "nulo", "vacio", "clase", "nuevo"
}

OPERADORES_DOBLES = {
    "==": "Operador de igualdad",
    "!=": "Operador de diferencia",
    "<=": "Operador menor o igual",
    ">=": "Operador mayor o igual",
    "&&": "Operador AND lógico",
    "||": "Operador OR lógico",
    "++": "Operador incremento",
    "--": "Operador decremento",
    "+=": "Operador suma-asignación",
    "-=": "Operador resta-asignación",
}

OPERADORES_SIMPLES = {
    "+": "Operador suma",
    "-": "Operador resta",
    "*": "Operador multiplicación",
    "/": "Operador división",
    "%": "Operador módulo",
    "=": "Operador de asignación",
    "<": "Operador menor que",
    ">": "Operador mayor que",
    "!": "Operador negación",
    "^": "Operador potencia",
}

DELIMITADORES = {
    ";": "Punto y coma",
    ",": "Coma",
    "(": "Paréntesis izquierdo",
    ")": "Paréntesis derecho",
    "{": "Llave izquierda",
    "}": "Llave derecha",
    "[": "Corchete izquierdo",
    "]": "Corchete derecho",
    ".": "Punto",
    ":": "Dos puntos / fin de instrucción",
}

# Memoria de variables durante una ejecución
variables = {}

# Operaciones permitidas para evaluar matemáticas de forma segura
OPERACIONES_SEGURAS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
    ast.USub: op.neg,
}


def agregar_error(errores, lexema, posicion, descripcion):
    errores.append({
        "lexema": lexema,
        "posicion": posicion,
        "descripcion": descripcion
    })


def tokenizar(expresion: str):
    tokens = []
    errores = []
    i = 0
    n = len(expresion)

    while i < n:
        c = expresion[i]

        if c in (' ', '\t', '\n', '\r'):
            i += 1
            continue

        if c in ('"', "'"):
            comilla = c
            lex = c
            inicio = i
            i += 1
            while i < n and expresion[i] != comilla:
                lex += expresion[i]
                i += 1
            if i < n:
                lex += expresion[i]
                i += 1
                tokens.append({"lexema": lex, "token": "Cadena", "descripcion": "Literal de texto entre comillas"})
            else:
                agregar_error(errores, lex, inicio, "Cadena sin cerrar. Falta la comilla final")
            continue

        if c.isdigit() or (c == '.' and i + 1 < n and expresion[i + 1].isdigit()):
            lex = ''
            inicio = i
            es_flotante = False
            while i < n and (expresion[i].isdigit() or expresion[i] == '.'):
                if expresion[i] == '.':
                    if es_flotante:
                        agregar_error(errores, expresion[i], i, "Número inválido: tiene más de un punto decimal")
                        break
                    es_flotante = True
                lex += expresion[i]
                i += 1
            tokens.append({
                "lexema": lex,
                "token": "Flotante" if es_flotante else "Entero",
                "descripcion": "Número decimal" if es_flotante else "Número entero"
            })
            continue

        if c.isalpha() or c == '_':
            lex = ''
            while i < n and (expresion[i].isalnum() or expresion[i] == '_'):
                lex += expresion[i]
                i += 1
            if lex in PALABRAS_RESERVADAS:
                tokens.append({"lexema": lex, "token": "Palabra reservada", "descripcion": f'"{lex}" es una instrucción o palabra reservada del lenguaje'})
            else:
                tokens.append({"lexema": lex, "token": "Identificador", "descripcion": "Nombre definido por el programador o texto"})
            continue

        dos = expresion[i:i+2]
        if dos in OPERADORES_DOBLES:
            tokens.append({"lexema": dos, "token": "Operador", "descripcion": OPERADORES_DOBLES[dos]})
            i += 2
            continue

        if c in OPERADORES_SIMPLES:
            tokens.append({"lexema": c, "token": "Operador", "descripcion": OPERADORES_SIMPLES[c]})
            i += 1
            continue

        if c in DELIMITADORES:
            tokens.append({"lexema": c, "token": "Delimitador", "descripcion": DELIMITADORES[c]})
            i += 1
            continue

        agregar_error(errores, c, i, f'El símbolo "{c}" no pertenece al alfabeto del lenguaje')
        i += 1

    validar_pares(tokens, errores)
    return tokens, errores


def validar_pares(tokens, errores):
    pila = []
    pares = {')': '(', '}': '{', ']': '['}
    for tok in tokens:
        if tok["lexema"] in ('(', '{', '['):
            pila.append(tok["lexema"])
        elif tok["lexema"] in (')', '}', ']'):
            esperado = pares[tok["lexema"]]
            if not pila or pila[-1] != esperado:
                agregar_error(errores, tok["lexema"], -1, f'"{tok["lexema"]}" no tiene apertura correspondiente')
            else:
                pila.pop()
    for c in pila:
        agregar_error(errores, c, -1, f'"{c}" fue abierto pero nunca cerrado')


def evaluar_ast(nodo):
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
        return nodo.value
    if isinstance(nodo, ast.Name):
        if nodo.id not in variables:
            raise NameError(f'La variable "{nodo.id}" no existe')
        valor = variables[nodo.id]["valor"]
        if not isinstance(valor, (int, float)):
            raise TypeError(f'La variable "{nodo.id}" no es numérica')
        return valor
    if isinstance(nodo, ast.BinOp):
        tipo_op = type(nodo.op)
        if tipo_op not in OPERACIONES_SEGURAS:
            raise ValueError("Operador matemático no permitido")
        return OPERACIONES_SEGURAS[tipo_op](evaluar_ast(nodo.left), evaluar_ast(nodo.right))
    if isinstance(nodo, ast.UnaryOp):
        tipo_op = type(nodo.op)
        if tipo_op not in OPERACIONES_SEGURAS:
            raise ValueError("Operador unario no permitido")
        return OPERACIONES_SEGURAS[tipo_op](evaluar_ast(nodo.operand))
    raise ValueError("Expresión matemática inválida")


def evaluar_matematica(expresion):
    # El usuario puede usar ^ para potencia, pero Python usa **
    expresion = expresion.replace("^", "**")
    arbol = ast.parse(expresion, mode="eval")
    return evaluar_ast(arbol.body)


def procesar_instruccion(linea, numero_linea):
    salida = []
    errores = []

    original = linea
    linea = linea.strip()

    if not linea:
        return salida, errores

    if not linea.endswith(":"):
        agregar_error(errores, original, numero_linea, "Error de sintaxis: toda instrucción debe terminar con dos puntos (:)")
        return salida, errores

    cuerpo = linea[:-1].strip()

    # imprimir (algo):
    match_imprimir = re.fullmatch(r"imprimir\s*\((.*)\)", cuerpo)
    if cuerpo.startswith("imprimir"):
        if not match_imprimir:
            agregar_error(errores, "imprimir", numero_linea, "Sintaxis incorrecta. Usa: imprimir (texto):")
            return salida, errores

        contenido = match_imprimir.group(1).strip()
        if contenido == "":
            agregar_error(errores, "imprimir", numero_linea, "No se puede imprimir contenido vacío")
            return salida, errores

        # Si existe una variable con ese nombre, imprime su valor
        if contenido in variables:
            salida.append(str(variables[contenido]["valor"]))
        else:
            # Si parece operación matemática, intenta calcularla
            if re.search(r"[+\-*/%^]", contenido):
                try:
                    salida.append(str(evaluar_matematica(contenido)))
                except Exception as e:
                    agregar_error(errores, contenido, numero_linea, f"No se pudo evaluar la operación: {str(e)}")
            else:
                # Texto plano: imprimir (hola mundo):
                salida.append(contenido)
        return salida, errores

    # calcular (operación):
    match_calcular = re.fullmatch(r"calcular\s*\((.*)\)", cuerpo)
    if cuerpo.startswith("calcular"):
        if not match_calcular:
            agregar_error(errores, "calcular", numero_linea, "Sintaxis incorrecta. Usa: calcular (2 + 3):")
            return salida, errores
        expresion = match_calcular.group(1).strip()
        try:
            salida.append(str(evaluar_matematica(expresion)))
        except Exception as e:
            agregar_error(errores, expresion, numero_linea, f"Operación matemática inválida: {str(e)}")
        return salida, errores

    # Declaración de variable:
    # entero x = 10:
    # flotante precio = 9.5:
    # cadena saludo = hola mundo:
    match_variable = re.fullmatch(r"(entero|flotante|cadena)\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*(.+)", cuerpo)
    if match_variable:
        tipo, nombre, valor_texto = match_variable.groups()
        valor_texto = valor_texto.strip()

        try:
            if tipo == "entero":
                if not re.fullmatch(r"-?\d+", valor_texto):
                    raise ValueError("un entero solo acepta números sin punto decimal")
                valor = int(valor_texto)
            elif tipo == "flotante":
                if not re.fullmatch(r"-?\d+(\.\d+)?", valor_texto):
                    raise ValueError("un flotante debe ser un número, por ejemplo 3.5")
                valor = float(valor_texto)
            else:
                valor = valor_texto

            variables[nombre] = {"tipo": tipo, "valor": valor}
            salida.append(f'Variable "{nombre}" guardada con valor: {valor}')
        except Exception as e:
            agregar_error(errores, nombre, numero_linea, f"Valor inválido para variable de tipo {tipo}: {str(e)}")
        return salida, errores

    agregar_error(
        errores,
        cuerpo.split()[0] if cuerpo.split() else cuerpo,
        numero_linea,
        "Instrucción no reconocida. Usa imprimir (...):, calcular (...): o declara variables con entero/flotante/cadena"
    )
    return salida, errores


def analizar(expresion: str):
    tokens, errores_lexicos = tokenizar(expresion)
    salida_programa = []
    errores_sintaxis = []

    lineas = expresion.splitlines() if "\n" in expresion else [expresion]
    for idx, linea in enumerate(lineas, start=1):
        salida, errores = procesar_instruccion(linea, idx)
        salida_programa.extend(salida)
        errores_sintaxis.extend(errores)

    errores = errores_lexicos + errores_sintaxis
    estado = "Cadena inválida" if errores else "Programa ejecutado correctamente. Cadena válida."

    return {
        "tokens": tokens,
        "errores": errores,
        "estado": estado,
        "salida": salida_programa,
        "variables": variables
    }


@app.route("/analizar", methods=["POST"])
def ruta_analizar():
    datos = request.get_json()
    expresion = datos.get("expresion", "")
    reiniciar = datos.get("reiniciar", True)

    if reiniciar:
        variables.clear()

    resultado = analizar(expresion)
    return jsonify(resultado)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
