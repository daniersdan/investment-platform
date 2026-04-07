import asyncio
import json
import math
import random
from datetime import datetime

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from .routers import analysis, investments, portfolio, recommendations, simulator
from .services.market_data import MarketDataService

app = FastAPI(
    title="InvestCO - Plataforma de Inversiones Colombia",
    description="API para inversores colombianos: simulación, recomendaciones y mercado en tiempo real",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(investments.router, prefix="/api/inversiones", tags=["Inversiones"])
app.include_router(portfolio.router, prefix="/api/portafolio", tags=["Portafolio"])
app.include_router(recommendations.router, prefix="/api/recomendaciones", tags=["Recomendaciones"])
app.include_router(simulator.router, prefix="/api/simulador", tags=["Simulador"])
app.include_router(analysis.router, prefix="/api/analisis", tags=["Análisis de Mercado"])

market_service = MarketDataService()


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_to(self, websocket: WebSocket, message: str):
        try:
            await websocket.send_text(message)
        except Exception:
            self.disconnect(websocket)


manager = ConnectionManager()


@app.websocket("/ws/mercado")
async def websocket_mercado(websocket: WebSocket):
    """
    WebSocket que transmite actualizaciones de precios cada 3 segundos.
    Formato: { timestamp, actualizaciones: { ASSET_ID: { precio, cambio_pct, tendencia } } }
    """
    await manager.connect(websocket)
    try:
        while True:
            update = market_service.get_live_update()
            await manager.send_to(websocket, json.dumps(update))
            await asyncio.sleep(3)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)


@app.get("/", tags=["Estado"])
async def root():
    return {
        "servicio": "InvestCO API",
        "version": "1.0.0",
        "descripcion": "Plataforma de inversiones para Colombia",
        "documentacion": "/docs",
        "estado": "activo",
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/api/salud", tags=["Estado"])
async def health():
    return {"estado": "saludable", "timestamp": datetime.now().isoformat()}
