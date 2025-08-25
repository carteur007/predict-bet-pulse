from fastapi import WebSocket, WebSocketDisconnect
import asyncio


class WebSocketManager:
    def __init__(self):
        self.active_connections = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

    async def websocket_endpoint(websocket: WebSocket):
        await self.connect(websocket)
        try:
            while True:
                # Envoi périodique des value bets mis à jour
                await manager.send_personal_message("Test message", websocket)
                await asyncio.sleep(10)
        except WebSocketDisconnect:
            self.disconnect(websocket)
        except Exception as e:
            print(f"WebSocket error: {e}")
            self.disconnect(websocket)


# Créez une instance globale pour être utilisée dans toute l'application
manager = WebSocketManager()
