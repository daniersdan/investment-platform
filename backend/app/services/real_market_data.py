"""
Servicio de datos reales de mercado via Yahoo Finance (yfinance).
Caché de 15 minutos para no sobrecargar la API.
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

import pandas as pd
import yfinance as yf

logger = logging.getLogger(__name__)

# Mapeo de nuestro asset_id → ticker de Yahoo Finance
REAL_TICKERS: Dict[str, str] = {
    "ECOPETROL": "EC",        # Ecopetrol S.A. ADR (NYSE)
    "PFBCOL": "CIB",          # Bancolombia Pref. ADR (NYSE)
    "SPY": "SPY",             # SPDR S&P 500 ETF
    "QQQ": "QQQ",             # Invesco QQQ Nasdaq-100 ETF
    "NUTRESA": "NUTRESA.CL",  # Grupo Nutresa (Bolsa Santiago)
    "ISA": "ISA.CL",          # ISA (Bolsa Santiago – puede no estar disponible)
    # Oro
    "ORO_GLD": "GLD",         # SPDR Gold Shares ETF (NYSE)
    "ORO_IAU": "IAU",         # iShares Gold Trust ETF (NYSE)
    # ORO_FISICO no tiene ticker bursátil — precio simulado basado en spot gold
}

# Caché: asset_id → (timestamp, precio_actual, DataFrame_historico)
_cache: Dict[str, Tuple[datetime, float, pd.DataFrame]] = {}
CACHE_TTL = timedelta(minutes=15)


def _is_cache_valid(asset_id: str) -> bool:
    if asset_id not in _cache:
        return False
    cached_at, _, df = _cache[asset_id]
    return datetime.now() - cached_at < CACHE_TTL and not df.empty


def _download_safe(ticker: str, period: str = "1y") -> Optional[pd.DataFrame]:
    """Descarga datos de yfinance de forma segura con manejo de errores."""
    try:
        df = yf.download(ticker, period=period, progress=False, auto_adjust=True)
        if df is None or df.empty:
            return None
        # Normalizar columnas multi-nivel (yfinance a veces las genera)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        return df
    except Exception as e:
        logger.warning(f"yfinance error para {ticker}: {e}")
        return None


def fetch_history(asset_id: str, period: str = "1y") -> Optional[pd.DataFrame]:
    """Retorna DataFrame con historial OHLCV para un activo con ticker real."""
    ticker = REAL_TICKERS.get(asset_id)
    if not ticker:
        return None

    # Usar caché si está vigente
    if _is_cache_valid(asset_id):
        _, _, df = _cache[asset_id]
        return df

    df = _download_safe(ticker, period)
    if df is None or df.empty:
        logger.warning(f"Sin datos para {asset_id} ({ticker})")
        return None

    price = float(df["Close"].iloc[-1])
    _cache[asset_id] = (datetime.now(), price, df)
    logger.info(f"Precio real obtenido: {asset_id} ({ticker}) = {price:.2f}")
    return df


def fetch_current_price(asset_id: str) -> Optional[float]:
    """Retorna el precio actual de un activo con ticker real."""
    ticker = REAL_TICKERS.get(asset_id)
    if not ticker:
        return None

    if _is_cache_valid(asset_id):
        _, price, _ = _cache[asset_id]
        return price

    df = fetch_history(asset_id, period="5d")
    if df is None:
        return None
    return float(df["Close"].iloc[-1])


def get_all_real_prices() -> Dict[str, float]:
    """Descarga precios actuales para todos los activos con ticker real."""
    prices: Dict[str, float] = {}
    for asset_id in REAL_TICKERS:
        price = fetch_current_price(asset_id)
        if price is not None:
            prices[asset_id] = price
    return prices


def get_cache_status() -> List[Dict]:
    """Retorna el estado del caché para diagnóstico."""
    result = []
    for asset_id, ticker in REAL_TICKERS.items():
        if asset_id in _cache:
            cached_at, price, df = _cache[asset_id]
            result.append({
                "asset_id": asset_id,
                "ticker": ticker,
                "precio": round(price, 2),
                "registros": len(df),
                "actualizado": cached_at.isoformat(),
                "expira_en_min": round((cached_at + CACHE_TTL - datetime.now()).seconds / 60, 1),
            })
        else:
            result.append({"asset_id": asset_id, "ticker": ticker, "estado": "no_cargado"})
    return result
