"""
Router de análisis técnico y proyecciones de mercado con datos reales.
"""
import asyncio
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from ..services.real_market_data import REAL_TICKERS, get_cache_status
from ..services.stock_analyzer import analyze_asset, monte_carlo_projection, rank_assets

router = APIRouter()


@router.get("/mejores-acciones")
async def get_mejores_acciones():
    """
    Rankea los activos según análisis técnico con datos reales (Yahoo Finance).
    Score compuesto 0–100 basado en: Momentum (30%), Sharpe (25%),
    Tendencia SMA (20%), RSI (10%), Max Drawdown (10%), Volumen (5%).
    """
    ranking = await asyncio.to_thread(rank_assets)
    if not ranking:
        raise HTTPException(
            status_code=503,
            detail="No hay datos de mercado disponibles en este momento. Reintenta en unos segundos.",
        )
    return {
        "total": len(ranking),
        "generado_en": datetime.now().isoformat(),
        "fuente": "Yahoo Finance (yfinance)",
        "ranking": ranking,
        "metodologia": [
            {"factor": "Momentum",       "peso": "30%", "descripcion": "Retornos 1m / 3m / 6m / 1y"},
            {"factor": "Sharpe Ratio",   "peso": "25%", "descripcion": "Retorno anualizado ajustado por volatilidad"},
            {"factor": "Tendencia SMA",  "peso": "20%", "descripcion": "Precio vs SMA50 y SMA200 / Golden Cross"},
            {"factor": "RSI 14",         "peso": "10%", "descripcion": "Fuerza relativa — zonas óptimas 40–60"},
            {"factor": "Max Drawdown",   "peso": "10%", "descripcion": "Caída máxima desde máximo histórico (1 año)"},
            {"factor": "Volumen",        "peso": "5%",  "descripcion": "Volumen reciente vs promedio (interés institucional)"},
        ],
    }


@router.get("/proyeccion/{asset_id}")
async def get_proyeccion_montecarlo(
    asset_id: str,
    dias: int = Query(252, ge=30, le=504, description="Días a proyectar (máx 2 años)"),
    simulaciones: int = Query(1000, ge=200, le=5000, description="Número de simulaciones"),
):
    """
    Proyección estocástica Monte Carlo para un activo con datos reales.
    Retorna percentiles P10, P50, P90 del precio futuro y trayectorias para gráfico.
    """
    if asset_id not in REAL_TICKERS:
        raise HTTPException(
            status_code=404,
            detail=f"No hay datos reales disponibles para '{asset_id}'. "
                   f"Activos disponibles: {list(REAL_TICKERS.keys())}",
        )

    result = await asyncio.to_thread(
        monte_carlo_projection, asset_id, dias, simulaciones
    )
    if result is None:
        raise HTTPException(
            status_code=503,
            detail=f"No se pudo obtener historial suficiente para {asset_id}. "
                   "Se necesitan al menos 60 días de datos.",
        )
    return result


@router.get("/analizar/{asset_id}")
async def get_analisis_activo(asset_id: str):
    """Análisis técnico detallado de un activo específico."""
    if asset_id not in REAL_TICKERS:
        raise HTTPException(
            status_code=404,
            detail=f"No hay datos reales disponibles para '{asset_id}'.",
        )

    analysis = await asyncio.to_thread(analyze_asset, asset_id)
    if analysis is None:
        raise HTTPException(
            status_code=503,
            detail=f"No se pudo obtener datos para analizar {asset_id}.",
        )
    return analysis


@router.get("/tickers")
async def get_tickers_disponibles():
    """Lista los activos con datos reales disponibles y su estado de caché."""
    return {
        "tickers": REAL_TICKERS,
        "cache": await asyncio.to_thread(get_cache_status),
    }
