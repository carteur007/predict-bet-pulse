from fastapi import WebSocket, WebSocketDisconnect
import asyncio
import json
import random
from datetime import datetime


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
                await manager.send_personal_message("Websorket Connecte!", websocket)
                # Simuler l'envoi de données de value bets

                simulated_data = {
                    "type": "value_bet_update",
                    "data": {
                        "match_id": f"match_{random.randint(1000, 9999)}",
                        "sport": random.choice(["football", "basketball", "tennis"]),
                        "home_team": f"Team_{random.randint(1, 20)}",
                        "away_team": f"Team_{random.randint(1, 20)}",
                        "value": round(random.uniform(0.1, 0.5), 2),
                        "confidence": round(random.uniform(0.6, 0.9), 2),
                        "timestamp": datetime.now().isoformat(),
                    },
                }

                await self.send_personal_message(json.dumps(simulated_data), websocket)
                await asyncio.sleep(10)  # Envoyer toutes les 10 secondes pour les tests
        except WebSocketDisconnect:
            self.disconnect(websocket)
        except Exception as e:
            print(f"WebSocket error: {e}")
            self.disconnect(websocket)


# Créez une instance globale pour être utilisée dans toute l'application
manager = WebSocketManager()
