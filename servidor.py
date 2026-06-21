import argparse
import json
import queue
import socket
import threading
import uuid
from dataclasses import dataclass

from tareas import procesar_tarea


@dataclass
class Trabajo:
    id: str
    tarea: dict
    respuesta: queue.Queue


def recibir_json_linea(conn):
    partes = []

    while True:
        bloque = conn.recv(1024)
        if not bloque:
            break

        partes.append(bloque)
        if b"\n" in bloque:
            break

    if not partes:
        raise ValueError("No se recibieron datos")

    linea = b"".join(partes).split(b"\n", 1)[0]
    return json.loads(linea.decode("utf-8"))


def enviar_json_linea(conn, datos):
    mensaje = json.dumps(datos, ensure_ascii=False) + "\n"
    conn.sendall(mensaje.encode("utf-8"))


class ServidorTareas:
    def __init__(self, host="127.0.0.1", puerto=5000, cantidad_workers=4, timeout=20):
        self.host = host
        self.puerto = puerto
        self.cantidad_workers = cantidad_workers
        self.timeout = timeout
        self.trabajos = queue.Queue()
        self.detener = threading.Event()

    def iniciar(self):
        self._iniciar_workers()

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
            servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            servidor.bind((self.host, self.puerto))
            servidor.listen()

            print(f"Servidor escuchando en {self.host}:{self.puerto}")
            print(f"Workers activos: {self.cantidad_workers}")

            while not self.detener.is_set():
                conn, addr = servidor.accept()
                hilo = threading.Thread(target=self._atender_cliente, args=(conn, addr), daemon=True)
                hilo.start()

    def _iniciar_workers(self):
        for numero in range(1, self.cantidad_workers + 1):
            hilo = threading.Thread(target=self._worker, args=(numero,), daemon=True)
            hilo.start()

    def _worker(self, numero):
        nombre = f"worker-{numero}"

        while not self.detener.is_set():
            trabajo = self.trabajos.get()

            try:
                resultado = procesar_tarea(trabajo.tarea)
                respuesta = {
                    "id": trabajo.id,
                    "estado": "ok",
                    "resultado": resultado,
                    "worker": nombre,
                }
            except Exception as error:
                respuesta = {
                    "id": trabajo.id,
                    "estado": "error",
                    "error": str(error),
                    "worker": nombre,
                }

            trabajo.respuesta.put(respuesta)
            self.trabajos.task_done()

    def _atender_cliente(self, conn, addr):
        with conn:
            try:
                tarea = recibir_json_linea(conn)
                trabajo = Trabajo(
                    id=uuid.uuid4().hex[:8],
                    tarea=tarea,
                    respuesta=queue.Queue(maxsize=1),
                )

                print(f"Tarea {trabajo.id} recibida desde {addr}")
                self.trabajos.put(trabajo)

                respuesta = trabajo.respuesta.get(timeout=self.timeout)
                enviar_json_linea(conn, respuesta)
            except queue.Empty:
                enviar_json_linea(conn, {"estado": "error", "error": "La tarea tardo demasiado"})
            except Exception as error:
                enviar_json_linea(conn, {"estado": "error", "error": str(error)})


def leer_argumentos():
    parser = argparse.ArgumentParser(description="Servidor simple de tareas con pool de workers")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--puerto", type=int, default=5000)
    parser.add_argument("--workers", type=int, default=4)
    return parser.parse_args()


if __name__ == "__main__":
    args = leer_argumentos()
    servidor = ServidorTareas(args.host, args.puerto, args.workers)

    try:
        servidor.iniciar()
    except KeyboardInterrupt:
        print("\nServidor detenido")
