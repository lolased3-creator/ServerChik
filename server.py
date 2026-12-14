import asyncio
import websockets
import os

connected_clients = set()

async def handler(websocket):
    try:
        # Ждем, пока клиент отправит имя
        init_data = await websocket.recv()
        client_name = init_data
        connected_clients.add(websocket)
        print(f"[+] Подключился: {client_name}")

        # Слушаем клиента и пересылаем данные
        async for message in websocket:
            if message.startswith("SCREENSHOT:") or message.startswith("STREAM:"):
                # В будущем тут можно сохранять скрины. Пока просто логируем.
                pass 
            elif message == "PING":
                pass
            else:
                print(f"[{client_name}]: {message}")

    except websockets.exceptions.ConnectionClosed:
        print(f"[-] Отключился клиент")
    finally:
        if websocket in connected_clients:
            connected_clients.remove(websocket)

async def main():
    # Render автоматически выдает порт
    port = int(os.environ.get("PORT", 8080))
    async with websockets.serve(handler, "0.0.0.0", port):
        print(f"[*] WebSocket Сервер запущен на порту {port}")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
