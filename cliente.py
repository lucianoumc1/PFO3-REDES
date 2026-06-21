import argparse
import json
import socket


def enviar_tarea(operacion, datos, host="127.0.0.1", puerto=5000):
    tarea = {
        "operacion": operacion,
        "datos": datos,
    }

    with socket.create_connection((host, puerto), timeout=10) as sock:
        mensaje = json.dumps(tarea, ensure_ascii=False) + "\n"
        sock.sendall(mensaje.encode("utf-8"))
        return recibir_respuesta(sock)


def recibir_respuesta(sock):
    partes = []

    while True:
        bloque = sock.recv(1024)
        if not bloque:
            break

        partes.append(bloque)
        if b"\n" in bloque:
            break

    if not partes:
        raise ConnectionError("El servidor cerro la conexion sin responder")

    linea = b"".join(partes).split(b"\n", 1)[0]
    return json.loads(linea.decode("utf-8"))


def mostrar_respuesta(respuesta):
    if respuesta.get("estado") == "ok":
        print(f"Resultado: {respuesta.get('resultado')}")
        print(f"Procesado por: {respuesta.get('worker')}")
        print(f"Id de tarea: {respuesta.get('id')}")
        return

    print(f"Error: {respuesta.get('error', 'respuesta invalida')}")


def leer_datos_json(texto):
    texto = texto.strip()

    if len(texto) >= 2 and texto[0] == texto[-1] == "'":
        texto = texto[1:-1]

    return json.loads(texto)


def ejecutar_demo(host, puerto):
    tareas = [
        ("sumar", {"a": 10, "b": 7}),
        ("multiplicar", {"a": 6, "b": 8}),
        ("dividir", {"a": 21, "b": 3}),
        ("invertir_texto", {"texto": "redes con python"}),
        ("contar_palabras", {"texto": "un servidor reparte tareas"}),
    ]

    for operacion, datos in tareas:
        print(f"\nTarea: {operacion} {datos}")
        respuesta = enviar_tarea(operacion, datos, host, puerto)
        mostrar_respuesta(respuesta)


def leer_argumentos():
    parser = argparse.ArgumentParser(description="Cliente para enviar tareas al servidor")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--puerto", type=int, default=5000)
    parser.add_argument("--operacion")
    parser.add_argument("--datos", default="{}")
    parser.add_argument("--demo", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    args = leer_argumentos()

    try:
        if args.demo:
            ejecutar_demo(args.host, args.puerto)
        elif args.operacion:
            datos = leer_datos_json(args.datos)
            respuesta = enviar_tarea(args.operacion, datos, args.host, args.puerto)
            mostrar_respuesta(respuesta)
        else:
            print("Usa --demo o envia una tarea con --operacion y --datos")
            print('Ejemplo: python cliente.py --operacion sumar --datos \'{"a": 2, "b": 3}\'')
    except ConnectionRefusedError:
        print("No se pudo conectar al servidor")
    except json.JSONDecodeError:
        print("El campo --datos debe ser un JSON valido")
    except Exception as error:
        print(f"Error: {error}")
