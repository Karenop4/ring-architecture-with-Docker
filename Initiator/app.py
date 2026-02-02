import asyncio
import json
import os
import uuid
from aiohttp import ClientSession, WSMsgType, web

NODE_B_URL = os.getenv("NODE_B_URL", "ws://nodo-b:8080/ring")
HOST = "0.0.0.0"
PORT = 8080

client_sockets = set()


@web.middleware
async def cors_middleware(request: web.Request, handler):
    if request.method == "OPTIONS":
        response = web.Response(status=204)
    else:
        response = await handler(request)
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


async def broadcast_log(entry: dict) -> None:
    if not client_sockets:
        return
    message = json.dumps(entry)
    awaitables = [client.send_str(message) for client in client_sockets]
    if awaitables:
        await asyncio.gather(*awaitables, return_exceptions=True)


async def send_to_node_b(message: dict) -> None:
    await broadcast_log(
        {"event": "A->B", "payload": message, "detail": "Nodo A envia al Nodo B"}
    )
    async with ClientSession() as session:
        async with session.ws_connect(NODE_B_URL) as ws:
            await ws.send_json(message)


def parse_power_level(request_data) -> int:
    if isinstance(request_data, dict):
        for key in ("power_level", "value"):
            if key in request_data:
                return int(request_data[key])
    return int(request_data)


async def trigger(request: web.Request) -> web.Response:
    if request.content_type == "application/json":
        data = await request.json()
        power_level = parse_power_level(data)
    else:
        text = await request.text()
        if text.strip():
            power_level = int(text.strip())
        else:
            power_level = int(request.query.get("power_level", "0"))

    message = {
        "_id": str(uuid.uuid4()),
        "power_level": power_level,
        "audit_trail": [],
    }

    await send_to_node_b(message)

    return web.json_response({"status": "sent", "power_level": power_level})


async def ring_handler(request: web.Request) -> web.WebSocketResponse:
    ws = web.WebSocketResponse()
    await ws.prepare(request)

    async for msg in ws:
        if msg.type == WSMsgType.TEXT:
            payload = json.loads(msg.data)
            final_value = payload["power_level"]
            print(f"CICLO COMPLETADO: {final_value}")
            await broadcast_log(
                {
                    "event": "C->A",
                    "payload": payload,
                    "detail": "Nodo C devuelve el mensaje a Nodo A",
                }
            )
            await broadcast_log(
                {
                    "event": "RESULTADO",
                    "payload": {"power_level": final_value},
                    "detail": f"Valor final: {final_value}",
                }
            )
        elif msg.type == WSMsgType.ERROR:
            print(f"WebSocket error: {ws.exception()}")

    return ws


async def client_handler(request: web.Request) -> web.WebSocketResponse:
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    client_sockets.add(ws)
    try:
        async for msg in ws:
            if msg.type == WSMsgType.ERROR:
                print(f"Client WebSocket error: {ws.exception()}")
    finally:
        client_sockets.remove(ws)
    return ws


async def log_handler(request: web.Request) -> web.Response:
    data = await request.json()
    await broadcast_log(data)
    return web.json_response({"status": "ok"})


app = web.Application(middlewares=[cors_middleware])
app.router.add_post("/trigger", trigger)
app.router.add_route("GET", "/ring", ring_handler)
app.router.add_route("POST", "/ring", ring_handler)
app.router.add_route("GET", "/client", client_handler)
app.router.add_post("/logs", log_handler)


if __name__ == "__main__":
    web.run_app(app, host=HOST, port=PORT)