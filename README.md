# Arquitectura de Anillo con WebSockets

Este proyecto implementa un sistema distribuido de tres nodos (A, B y C) que procesan un mensaje en un anillo cerrado usando WebSockets. El Nodo A expone el puerto 8080 al host, mientras que los nodos B y C son internos y se comunican por alias de servicio en Docker Compose.

## Servicios

- **Nodo A (Initiator)**: recibe el disparo, crea el JSON base, envía a B y recibe el resultado final.
- **Nodo B (Transformer)**: transforma el `power_level` según paridad y agrega `B_processed`.
- **Nodo C (Auditor)**: resta 5 al `power_level`, agrega `C_verified` y retorna a A.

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
