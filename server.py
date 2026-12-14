import asyncio
import websockets
import os

connected_clients = {}

async def handler(websocket):
    client_name = "Unknown"
    try:
        init_data = await websocket.recv()
        client_name = init_data
        connected_clients[websocket] = client_name
        print(f"[+] Подключился: {client_name}")

        async for message in websocket:
            if message.startswith("SCREENSHOT:"):
                print(f"[!] {client_name} прислал скриншот")
            elif message == "PING":
                pass
            else:
                print(f"[{client_name}]: {message}")

    except websockets.exceptions.ConnectionClosed:
        print(f"[-] Отключился: {client_name}")
    finally:
        if websocket in connected_clients:
            del connected_clients[websocket]

async def console_input():
    loop = asyncio.get_event_loop()
    while True:
        cmd = await loop.run_in_executor(None, input, "\n[Сервер] Введите команду: ")
        if not cmd.strip(): continue
            
        if cmd == "list":
            print("\n--- Онлайн клиенты ---")
            for i, (ws, name) in enumerate(connected_clients.items()):
                print(f"[{i}] {name}")
            continue

        if cmd.startswith("send "):
            parts = cmd.split(" ", 2)
            if len(parts) == 3:
                idx = int(parts[1])
                command = parts[2]
                if 0 <= idx < len(connected_clients):
                    target_ws = list(connected_clients.keys())[idx]
                    await target_ws.send(command)
                    print(f"[+] Отправлено '{command}' клиенту {connected_clients[target_ws]}")
            continue

        if cmd.startswith("broadcast "):
            command = cmd.replace("broadcast ", "")
            for ws in connected_clients.keys():
                await ws.send(command)
            print(f"[+] Команда '{command}' отправлена всем.")
            continue

async def main():
    asyncio.create_task(console_input())
    port = int(os.environ.get("PORT", 8080))
    async with websockets.serve(handler, "0.0.0.0", port):
        print(f"[*] Сервер слушает на порту {port}")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())