import json
import os
from aiohttp import ClientSession, WSMsgType, web

NODE_A_URL = os.getenv("NODE_A_URL", "ws://nodo-a:8080/ring")
NODE_A_LOG_URL = os.getenv("NODE_A_LOG_URL", "http://nodo-a:8080/logs")
HOST = "0.0.0.0"
PORT = 8080


async def send_to_node_a(message: dict) -> None:
    async with ClientSession() as session:
        async with session.ws_connect(NODE_A_URL) as ws:
            await ws.send_json(message)

async def send_log(entry: dict) -> None:
    async with ClientSession() as session:
        await session.post(NODE_A_LOG_URL, json=entry)


async def ws_handler(request: web.Request) -> web.WebSocketResponse:
    ws = web.WebSocketResponse()
    await ws.prepare(request)

    async for msg in ws:
        if msg.type == WSMsgType.TEXT:
            payload = json.loads(msg.data)
            payload["power_level"] = payload["power_level"] - 5
            payload["audit_trail"].append("C_verified")
            await send_log(
                {
                    "event": "C->A",
                    "payload": payload,
                    "detail": "Nodo C audita y devuelve al Nodo A",
                }
            )
            await send_to_node_a(payload)
        elif msg.type == WSMsgType.ERROR:
            print(f"WebSocket error: {ws.exception()}")

    return ws


app = web.Application()
app.router.add_route("GET", "/ring", ws_handler)
app.router.add_route("POST", "/ring", ws_handler)


if __name__ == "__main__":
    web.run_app(app, host=HOST, port=PORT)
