import asyncio
import websockets
import os

clients = set()
admins = set()

async def handler(websocket):
    role = None
    client_name = None
    try:
        init_data = await websocket.recv()
        
        if init_data == "ADMIN_PANEL":
            role = "admin"
            admins.add(websocket)
            print("[+] Подключилась панель управления (Админ)")
            # Отправляем админу список уже подключенных клиентов
            for c in clients:
                await websocket.send(f"CONNECTED:{c}")
        else:
            role = "client"
            client_name = init_data
            clients.add(websocket)
            print(f"[+] Подключился клиент: {client_name}")
            # Оповещаем всех админов о новом клиенте
            for a in admins:
                await a.send(f"CONNECTED:{client_name}")

        async for message in websocket:
            if role == "admin" and message.startswith("CMD:"):
                # Формат: CMD:ИмяКлиента:КОМАНДА
                parts = message.split(":", 2)
                if len(parts) == 3:
                    target_name = parts[1]
                    command = parts[2]
                    # Ищем нужного клиента и отправляем ему команду
                    for c in clients:
                        # (В реальности нужно хранить соответствие сокета и имени, 
                        # но для простоты шлем всем, они проигнорируют)
                        try:
                            await c.send(command)
                        except:
                            pass
            elif role == "client":
                if message.startswith("SCREENSHOT:") or message.startswith("STREAM:"):
                    # Пересылаем скрины админам (если нужно)
                    for a in admins:
                        await a.send(message)
                elif message == "PING":
                    pass

    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        if role == "admin" and websocket in admins:
            admins.remove(websocket)
            print("[-] Панель отключилась")
        elif role == "client" and websocket in clients:
            clients.remove(websocket)
            print(f"[-] Клиент {client_name} отключился")
            for a in admins:
                await a.send(f"DISCONNECTED:{client_name}")

async def main():
    port = int(os.environ.get("PORT", 8080))
    async with websockets.serve(handler, "0.0.0.0", port):
        print(f"[*] Сервер запущен на порту {port}")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
