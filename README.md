# Implementacion independiente del sistema de tareas distribuidas.

Crea un pool de workers internos usando hilos y reparte las tareas con una cola compartida.

## Archivos

- `servidor.py`: recibe tareas por socket, las encola y las entrega a workers.
- `cliente.py`: envia tareas al servidor y muestra el resultado.
- `tareas.py`: contiene las operaciones disponibles.

## Como ejecutar

En una terminal:

```cmd
py servidor.py
```

En otra terminal:

```cmd
py cliente.py --demo
```

Tambien se puede enviar una tarea puntual:

```cmd
py cliente.py --operacion sumar --datos "{\"a\": 4, \"b\": 9}"
```

## Operaciones disponibles

- `sumar`
- `restar`
- `multiplicar`
- `dividir`
- `invertir_texto`
- `contar_palabras`
- `esperar`

## Formato de tarea

El cliente envia un JSON terminado en salto de linea:

```json
{"operacion": "sumar", "datos": {"a": 2, "b": 3}}
```

El servidor responde con otro JSON:

```json
{"id": "a1b2c3d4", "estado": "ok", "resultado": 5, "worker": "worker-1"}
```
