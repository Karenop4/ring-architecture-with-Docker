import json
import os
from aiohttp import ClientSession, WSMsgType, web

NODE_C_URL = os.getenv("NODE_C_URL", "ws://nodo-c:8080/ring")
NODE_A_LOG_URL = os.getenv("NODE_A_LOG_URL", "http://nodo-a:8080/logs")
HOST = "0.0.0.0"
PORT = 8080


def transform_power_level(power_level: int) -> int:
    if power_level % 2 == 0:
        return power_level * 2
    return power_level + 1


async def send_to_node_c(message: dict) -> None:
    async with ClientSession() as session:
        async with session.ws_connect(NODE_C_URL) as ws:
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
            payload["power_level"] = transform_power_level(payload["power_level"])
            payload["audit_trail"].append("B_processed")
            await send_log(
                {
                    "event": "B->C",
                    "payload": payload,
                    "detail": "Nodo B transforma y envia al Nodo C",
                }
            )
            await send_to_node_c(payload)
        elif msg.type == WSMsgType.ERROR:
            print(f"WebSocket error: {ws.exception()}")

    return ws


app = web.Application()
app.router.add_route("GET", "/ring", ws_handler)
app.router.add_route("POST", "/ring", ws_handler)


if __name__ == "__main__":
    web.run_app(app, host=HOST, port=PORT)
