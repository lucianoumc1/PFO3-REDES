import time


def sumar(datos):
    return datos["a"] + datos["b"]


def restar(datos):
    return datos["a"] - datos["b"]


def multiplicar(datos):
    return datos["a"] * datos["b"]


def dividir(datos):
    divisor = datos["b"]
    if divisor == 0:
        raise ValueError("No se puede dividir por cero")
    return datos["a"] / divisor


def contar_palabras(datos):
    return len(datos.get("texto", "").split())


def invertir_texto(datos):
    return datos.get("texto", "")[::-1]


def esperar(datos):
    segundos = float(datos.get("segundos", 1))
    if segundos < 0:
        raise ValueError("El tiempo de espera no puede ser negativo")
    time.sleep(segundos)
    return f"Trabajo pausado durante {segundos:g} segundos"


OPERACIONES = {
    "sumar": sumar,
    "restar": restar,
    "multiplicar": multiplicar,
    "dividir": dividir,
    "contar_palabras": contar_palabras,
    "invertir_texto": invertir_texto,
    "esperar": esperar,
}


def procesar_tarea(tarea):
    operacion = tarea.get("operacion")
    datos = tarea.get("datos", {})

    if operacion not in OPERACIONES:
        raise ValueError(f"Operacion no soportada: {operacion}")

    return OPERACIONES[operacion](datos)
