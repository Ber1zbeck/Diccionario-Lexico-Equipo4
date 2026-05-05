# Lenguaje de Programación en Español - Equipo 4

Este proyecto implementa un mini lenguaje de programación en español. El sistema analiza instrucciones, detecta errores de sintaxis, reconoce tokens y ejecuta comandos básicos como imprimir texto, guardar variables y resolver operaciones matemáticas.

## Sintaxis principal

Todas las instrucciones deben terminar con dos puntos `:`.

### Imprimir texto

```txt
imprimir (hola mundo):
```

Salida:

```txt
hola mundo
```

### Declarar variables

```txt
entero x = 10:
flotante y = 3.5:
cadena saludo = hola mundo:
```

### Realizar operaciones matemáticas

```txt
calcular (x + y * 2):
```

También se puede imprimir una operación directamente:

```txt
imprimir (5 + 3 * 2):
```

## Errores detectados

El programa puede detectar:

- Instrucciones sin dos puntos al final.
- Uso incorrecto de `imprimir`.
- Uso incorrecto de `calcular`.
- Variables no declaradas.
- Operaciones matemáticas inválidas.
- Paréntesis, llaves o corchetes sin cerrar.
- Símbolos que no pertenecen al lenguaje.

## Tecnologías utilizadas

- Python
- Flask
- Flask-CORS
- HTML
- CSS
- JavaScript
- Bootstrap

## Instalación

Instala las dependencias:

```bash
pip install flask flask-cors
```

Ejecuta el servidor:

```bash
python analizador.py
```

Abre el archivo `index.html` en el navegador.

## Ejemplo completo

```txt
imprimir (hola mundo):
entero x = 10:
flotante y = 3.5:
calcular (x + y * 2):
```

Salida esperada:

```txt
hola mundo
Variable "x" guardada con valor: 10
Variable "y" guardada con valor: 3.5
17.0
```
