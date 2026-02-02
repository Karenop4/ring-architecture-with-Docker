# Arquitectura de Anillo con WebSockets

Este proyecto implementa un sistema distribuido de tres nodos (A, B y C) que procesan un mensaje en un anillo cerrado usando WebSockets. El Nodo A expone el puerto 8080 al host, mientras que los nodos B y C son internos y se comunican por alias de servicio en Docker Compose.

## Servicios

- **Nodo A (Initiator)**: recibe el disparo, crea el JSON base, envía a B y recibe el resultado final.
- **Nodo B (Transformer)**: transforma el `power_level` según paridad y agrega `B_processed`.
- **Nodo C (Auditor)**: resta 5 al `power_level`, agrega `C_verified` y retorna a A.

## Cómo funciona el flujo (paso a paso)

1. El usuario presiona **Empezar proceso** en el cliente web.
2. El cliente hace un `POST /trigger` al Nodo A con el `power_level` inicial.
3. El Nodo A crea el JSON con `_id`, `power_level` y `audit_trail` vacío.
4. El Nodo A envía el mensaje por WebSocket al Nodo B (`/ring`).
5. El Nodo B aplica la regla:
  - Si es par: *power_level = power_level × 2*
  - Si es impar: *power_level = power_level + 1*
  Agrega `B_processed` al `audit_trail`.
6. El Nodo B reenvía el mensaje al Nodo C.
7. El Nodo C audita:
  - *power_level = power_level − 5*
  Agrega `C_verified` al `audit_trail`.
8. El Nodo C devuelve el mensaje al Nodo A (cierra el anillo).
9. El Nodo A recibe el mensaje final y lo publica al cliente por WebSocket.

## Canales y endpoints

### Nodo A (Initiator)
- `POST /trigger`: inicia el flujo con un `power_level`.
- `GET|POST /ring`: recibe el mensaje final desde el Nodo C.
- `GET /client`: WebSocket para el panel web (logs y resultado).
- `POST /logs`: endpoint para que los nodos B y C registren eventos.

### Nodo B (Transformer)
- `GET|POST /ring`: recibe desde A, transforma y envía a C.

### Nodo C (Auditor)
- `GET|POST /ring`: recibe desde B, audita y devuelve a A.

## Cliente web

El archivo [Cliente/index.html](Cliente/index.html) abre un WebSocket contra `ws://localhost:8080/client` y muestra:
- Eventos del anillo (A->B, B->C, C->A).
- El resultado final (evento `RESULTADO`).

Cuando se presiona el botón, se hace un `POST` al Nodo A con el valor inicial.

## Requisitos

- Docker
- Docker Compose

## Uso

1. Levanta el sistema:

```bash
docker-compose up --build
```

2. Abre la interfaz:

- Abre `Cliente/index.html` en el navegador.
- Presiona **Empezar proceso** para disparar el flujo.

## Formato del mensaje

El mensaje que viaja por el anillo mantiene estrictamente esta estructura:

```json
{
  "_id": "UUID-generado-en-A",
  "power_level": 10,
  "audit_trail": []
}
```

## Flujo

1. **Nodo A** crea el JSON y lo envía a B.
2. **Nodo B** transforma el `power_level` (par: *2, impar: +1) y agrega `B_processed`.
3. **Nodo C** resta 5 y agrega `C_verified`.
4. **Nodo A** recibe y muestra el resultado final.

## UI

La interfaz muestra el botón **Empezar proceso**, los mensajes de cada nodo y el valor final devuelto por el anillo.
