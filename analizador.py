from flask import Flask, request, jsonify
from flask_cors import CORS
import re

app = Flask(__name__)
CORS(app)

# ── Palabras en español
PALABRAS_RESERVADAS = {
    "si", "sino", "mientras", "para", "retornar",
    "entero", "flotante", "booleano", "cadena",
    "verdadero", "falso", "nulo", "vacio", "clase", "nuevo"
}

# ── Operadores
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
    ":": "Dos puntos",
}


def analizar(expresion: str):
    tokens = []
    errores = []
    i = 0
    n = len(expresion)

    while i < n:
        c = expresion[i]

        # Espacio en blanco
        if c in (' ', '\t', '\n', '\r'):
            i += 1
            continue

        # Cadena entre comillas dobles o simples
        if c in ('"', "'"):
            comilla = c
            lex = c
            i += 1
            while i < n and expresion[i] != comilla:
                lex += expresion[i]
                i += 1
            if i < n:
                lex += expresion[i]
                i += 1
            tokens.append({
                "lexema": lex,
                "token": "Cadena",
                "descripcion": "Literal de texto entre comillas"
            })
            continue

        # Número
        if c.isdigit() or (c == '.' and i + 1 < n and expresion[i + 1].isdigit()):
            lex = ''
            es_flotante = False
            while i < n and (expresion[i].isdigit() or expresion[i] == '.'):
                if expresion[i] == '.':
                    if es_flotante:          # segundo punto → error
                        break
                    es_flotante = True
                lex += expresion[i]
                i += 1
            tokens.append({
                "lexema": lex,
                "token": "Flotante" if es_flotante else "Entero",
                "descripcion": "Número de punto flotante" if es_flotante else "Número entero"
            })
            continue

        # Identificador o palabra reservada
        if c.isalpha() or c == '_':
            lex = ''
            while i < n and (expresion[i].isalnum() or expresion[i] == '_'):
                lex += expresion[i]
                i += 1
            if lex in PALABRAS_RESERVADAS:
                tokens.append({
                    "lexema": lex,
                    "token": "Palabra reservada",
                    "descripcion": f'"{lex}" es una palabra reservada del lenguaje'
                })
            else:
                tokens.append({
                    "lexema": lex,
                    "token": "Identificador",
                    "descripcion": "Nombre definido por el programador"
                })
            continue

        # Operadores dobles
        dos = expresion[i:i+2]
        if dos in OPERADORES_DOBLES:
            tokens.append({
                "lexema": dos,
                "token": "Operador",
                "descripcion": OPERADORES_DOBLES[dos]
            })
            i += 2
            continue

        # Operadores simples
        if c in OPERADORES_SIMPLES:
            tokens.append({
                "lexema": c,
                "token": "Operador",
                "descripcion": OPERADORES_SIMPLES[c]
            })
            i += 1
            continue

        # Delimitadores
        if c in DELIMITADORES:
            tokens.append({
                "lexema": c,
                "token": "Delimitador",
                "descripcion": DELIMITADORES[c]
            })
            i += 1
            continue

        # Error léxico
        errores.append({
            "lexema": c,
            "posicion": i,
            "descripcion": f'El símbolo "{c}" no pertenece al alfabeto del lenguaje'
        })
        i += 1

    # Verificar paréntesis/llaves/corchetes
    pila = []
    pares = {')': '(', '}': '{', ']': '['}
    for tok in tokens:
        if tok["lexema"] in ('(', '{', '['):
            pila.append(tok["lexema"])
        elif tok["lexema"] in (')', '}', ']'):
            esperado = pares[tok["lexema"]]
            if not pila or pila[-1] != esperado:
                errores.append({
                    "lexema": tok["lexema"],
                    "posicion": -1,
                    "descripcion": f'"{tok["lexema"]}" no tiene su par de apertura correspondiente'
                })
            else:
                pila.pop()
    for c in pila:
        errores.append({
            "lexema": c,
            "posicion": -1,
            "descripcion": f'"{c}" fue abierto pero nunca cerrado'
        })

    estado = "Cadena inválida" if errores else "Análisis concluido satisfactoriamente. Cadena válida."
    return {"tokens": tokens, "errores": errores, "estado": estado}


@app.route("/analizar", methods=["POST"])
def ruta_analizar():
    datos = request.get_json()
    expresion = datos.get("expresion", "")
    resultado = analizar(expresion)
    return jsonify(resultado)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
