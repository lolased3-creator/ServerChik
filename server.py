import asyncio
import websockets
import os

clients = {}  # {websocket: name}
admins = set()

async def handler(websocket):
    role = None
    client_name = None
    try:
        init_data = await websocket.recv()
        init_str = str(init_data)

        if init_str == "ADMIN_PANEL":
            role = "admin"
            admins.add(websocket)
            print("[+] Подключилась панель управления")
            for name in clients.values():
                await websocket.send(f"CONNECTED:{name}")
        else:
            role = "client"
            client_name = init_str
            clients[websocket] = client_name
            print(f"[+] Подключился клиент: {client_name}")
            for a in admins:
                await a.send(f"CONNECTED:{client_name}")

        async for message in websocket:
            if role == "admin" and message.startswith("CMD:"):
                parts = message.split(":", 2)
                if len(parts) == 3:
                    target_name = parts[1]
                    command = parts[2]
                    for ws, name in clients.items():
                        if name == target_name:
                            try:
                                await ws.send(command)
                            except:
                                pass
            elif role == "client":
                if message.startswith("SCREENSHOT:") or message.startswith("STREAM:") or message.startswith("GPS:") or message.startswith("SMS:"):
                    for a in admins:
                        await a.send(message)
                elif message == "PING":
                    pass

    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        if role == "admin" and websocket in admins:
            admins.remove(websocket)
        elif role == "client" and websocket in clients:
            del clients[websocket]
            for a in admins:
                await a.send(f"DISCONNECTED:{client_name}")

async def main():
    port = int(os.environ.get("PORT", 8080))
    async with websockets.serve(handler, "0.0.0.0", port):
        print(f"[*] Сервер запущен на порту {port}")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
