"""
Motor de análisis técnico y ranking de acciones.
Usa datos reales de Yahoo Finance para calcular métricas y proyecciones.
"""
import logging
from datetime import datetime
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from .real_market_data import REAL_TICKERS, fetch_history
from .market_data import ASSETS

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Indicadores técnicos
# ─────────────────────────────────────────────────────────────────────────────

def _get_close_series(df: pd.DataFrame) -> pd.Series:
    """Extrae la serie de precios de cierre de forma robusta."""
    col = df["Close"]
    if isinstance(col, pd.DataFrame):
        return col.iloc[:, 0].astype(float)
    return col.astype(float)


def _calculate_rsi(prices: pd.Series, period: int = 14) -> float:
    delta = prices.diff()
    gains = delta.clip(lower=0).rolling(period).mean()
    losses = (-delta.clip(upper=0)).rolling(period).mean()
    last_gain = gains.iloc[-1]
    last_loss = losses.iloc[-1]
    if last_loss == 0 or pd.isna(last_loss):
        return 100.0
    rs = last_gain / last_loss
    return float(100 - (100 / (1 + rs)))


def _calculate_sma(prices: pd.Series, window: int) -> Optional[float]:
    if len(prices) < window:
        return None
    return float(prices.rolling(window).mean().iloc[-1])


# ─────────────────────────────────────────────────────────────────────────────
# Análisis individual
# ─────────────────────────────────────────────────────────────────────────────

def analyze_asset(asset_id: str) -> Optional[Dict]:
    """
    Análisis técnico completo de un activo.
    Score compuesto de 0–100 basado en 6 factores.
    """
    df = fetch_history(asset_id, period="1y")
    if df is None or len(df) < 30:
        logger.debug(f"Datos insuficientes para analizar {asset_id}")
        return None

    closes = _get_close_series(df)
    n = len(closes)
    price_now = float(closes.iloc[-1])

    # ── 1. Momentum ───────────────────────────────────────────────────────────
    def pct_return(lookback: int) -> Optional[float]:
        if n < lookback:
            return None
        base = float(closes.iloc[-lookback])
        return (price_now / base - 1) * 100 if base > 0 else None

    ret_1m = pct_return(22)
    ret_3m = pct_return(66)
    ret_6m = pct_return(126)
    ret_1y = pct_return(min(252, n - 1))

    # Normalizar retornos: +20% → ~8/10, 0% → 5/10, -20% → ~2/10
    def momentum_norm(r: Optional[float]) -> float:
        if r is None:
            return 5.0
        return float(np.clip(5 + r / 4, 0, 10))

    momentum_score = (
        momentum_norm(ret_1m) * 0.15 +
        momentum_norm(ret_3m) * 0.25 +
        momentum_norm(ret_6m) * 0.30 +
        momentum_norm(ret_1y) * 0.30
    )

    # ── 2. RSI ────────────────────────────────────────────────────────────────
    rsi = _calculate_rsi(closes) if n >= 28 else 50.0
    if 40 <= rsi <= 60:
        rsi_score = 8.0
    elif 30 <= rsi < 40 or 60 < rsi <= 70:
        rsi_score = 6.5
    elif rsi < 30:
        rsi_score = 7.5   # sobrevendido → oportunidad de compra
    else:
        rsi_score = 3.5   # sobrecomprado → precaución

    # ── 3. Tendencia SMA ──────────────────────────────────────────────────────
    sma50 = _calculate_sma(closes, 50)
    sma200 = _calculate_sma(closes, 200)

    above_sma50 = bool(sma50 and price_now > sma50)
    above_sma200 = bool(sma200 and price_now > sma200)
    golden_cross = bool(sma50 and sma200 and sma50 > sma200)

    sma_score = 4.0
    if above_sma50:
        sma_score += 2.0
    if above_sma200:
        sma_score += 2.5
    if golden_cross:
        sma_score += 1.5
    sma_score = min(sma_score, 10.0)

    # ── 4. Sharpe Ratio ───────────────────────────────────────────────────────
    daily_ret = closes.pct_change().dropna()
    if len(daily_ret) >= 20:
        ann_return = float(daily_ret.mean()) * 252
        ann_vol = float(daily_ret.std()) * (252 ** 0.5)
        risk_free = 0.045  # ~4.5% USD tasa libre de riesgo
        sharpe = (ann_return - risk_free) / ann_vol if ann_vol > 0 else 0.0
        # Normalizar: Sharpe 2 → 10, 0 → 5, -1 → ~2
        sharpe_score = float(np.clip(5 + sharpe * 2.5, 0, 10))
    else:
        ann_return = 0.0
        ann_vol = 0.0
        sharpe = 0.0
        sharpe_score = 5.0

    # ── 5. Max Drawdown ───────────────────────────────────────────────────────
    roll_max = closes.cummax()
    drawdown_series = (closes - roll_max) / roll_max
    max_dd = float(drawdown_series.min()) * 100  # valor negativo
    # -10% → ~8, -30% → ~4, -50% → ~0
    dd_score = float(np.clip(10 + max_dd / 5, 0, 10))

    # ── 6. Volumen relativo ───────────────────────────────────────────────────
    if "Volume" in df.columns:
        vol_series = df["Volume"]
        if isinstance(vol_series, pd.DataFrame):
            vol_series = vol_series.iloc[:, 0]
        vol_series = vol_series.astype(float)
        avg_vol = float(vol_series.mean())
        recent_vol = float(vol_series.iloc[-10:].mean())
        vol_ratio = recent_vol / avg_vol if avg_vol > 0 else 1.0
        vol_score = float(np.clip(5 + (vol_ratio - 1) * 5, 0, 10))
    else:
        vol_score = 5.0

    # ── Score compuesto ───────────────────────────────────────────────────────
    composite = (
        momentum_score * 0.30 +
        rsi_score       * 0.10 +
        sma_score       * 0.20 +
        sharpe_score    * 0.25 +
        dd_score        * 0.10 +
        vol_score       * 0.05
    ) * 10  # escala 0–100

    asset_meta = ASSETS.get(asset_id, {})

    return {
        "asset_id": asset_id,
        "nombre": asset_meta.get("nombre", asset_id),
        "ticker_real": REAL_TICKERS[asset_id],
        "tipo": asset_meta.get("tipo", "accion"),
        "riesgo": asset_meta.get("riesgo", "moderado"),
        "moneda": asset_meta.get("moneda", "USD"),
        "sector": asset_meta.get("sector", ""),
        # Score y señal
        "score": round(composite, 1),
        # Precio
        "precio_actual": round(price_now, 2),
        # Retornos históricos
        "retorno_1m": round(ret_1m, 2) if ret_1m is not None else None,
        "retorno_3m": round(ret_3m, 2) if ret_3m is not None else None,
        "retorno_6m": round(ret_6m, 2) if ret_6m is not None else None,
        "retorno_1y": round(ret_1y, 2) if ret_1y is not None else None,
        # Métricas de riesgo/retorno
        "retorno_anualizado_pct": round(ann_return * 100, 2),
        "volatilidad_anualizada_pct": round(ann_vol * 100, 2),
        "sharpe_ratio": round(sharpe, 3),
        "rsi": round(rsi, 1),
        "max_drawdown_pct": round(max_dd, 2),
        # Tendencia
        "sobre_sma50": above_sma50,
        "sobre_sma200": above_sma200,
        "golden_cross": golden_cross,
        # Desglose de métricas (0–10 cada una)
        "metricas": {
            "momentum":    round(momentum_score, 2),
            "rsi":         round(rsi_score, 2),
            "tendencia":   round(sma_score, 2),
            "sharpe":      round(sharpe_score, 2),
            "drawdown":    round(dd_score, 2),
            "volumen":     round(vol_score, 2),
        },
        "analizado_en": datetime.now().isoformat(),
    }


# ─────────────────────────────────────────────────────────────────────────────
# Ranking
# ─────────────────────────────────────────────────────────────────────────────

def _classify_signal(score: float) -> Dict[str, str]:
    if score >= 70:
        return {"señal": "COMPRAR", "color": "green", "descripcion": "Momentum positivo con buen riesgo/retorno"}
    elif score >= 52:
        return {"señal": "MANTENER", "color": "yellow", "descripcion": "Desempeño estable, sin catalizador claro"}
    else:
        return {"señal": "CAUTELA", "color": "red", "descripcion": "Presión bajista o volatilidad elevada"}


def rank_assets() -> List[Dict]:
    """Analiza y rankea todos los activos con datos reales."""
    results = []
    for asset_id in REAL_TICKERS:
        if asset_id not in ASSETS:
            continue
        analysis = analyze_asset(asset_id)
        if analysis:
            signal = _classify_signal(analysis["score"])
            analysis.update(signal)
            results.append(analysis)

    results.sort(key=lambda x: x["score"], reverse=True)
    for i, r in enumerate(results):
        r["ranking"] = i + 1

    return results


# ─────────────────────────────────────────────────────────────────────────────
# Proyección Monte Carlo
# ─────────────────────────────────────────────────────────────────────────────

def monte_carlo_projection(
    asset_id: str,
    days: int = 252,
    simulations: int = 1000,
) -> Optional[Dict]:
    """
    Proyección estocástica de precios futuros via simulación Monte Carlo.
    Usa retornos históricos reales para estimar μ y σ del activo.
    """
    df = fetch_history(asset_id, period="2y")
    if df is None or len(df) < 60:
        return None

    closes = _get_close_series(df)
    daily_ret = closes.pct_change().dropna().values
    mu = float(np.mean(daily_ret))
    sigma = float(np.std(daily_ret))
    current_price = float(closes.iloc[-1])

    rng = np.random.default_rng()
    shocks = rng.normal(mu, sigma, (simulations, days))
    # Precio como proceso multiplicativo
    price_paths = current_price * np.exp(np.cumsum(shocks, axis=1))

    final_prices = price_paths[:, -1]

    # Trayectorias para el gráfico (muestreo cada N días)
    step = max(1, days // 60)
    sampled = price_paths[:, ::step]
    t_axis = list(range(0, days, step))

    p10_path = [round(v, 4) for v in np.percentile(sampled, 10, axis=0)]
    p50_path = [round(v, 4) for v in np.percentile(sampled, 50, axis=0)]
    p90_path = [round(v, 4) for v in np.percentile(sampled, 90, axis=0)]

    asset_meta = ASSETS.get(asset_id, {})

    return {
        "asset_id": asset_id,
        "nombre": asset_meta.get("nombre", asset_id),
        "ticker_real": REAL_TICKERS[asset_id],
        "precio_actual": round(current_price, 4),
        "dias_proyectados": days,
        "simulaciones": simulations,
        # Precios finales proyectados
        "precio_p10": round(float(np.percentile(final_prices, 10)), 4),
        "precio_p50": round(float(np.percentile(final_prices, 50)), 4),
        "precio_p90": round(float(np.percentile(final_prices, 90)), 4),
        # Retornos esperados
        "retorno_esperado_pct": round(
            (float(np.median(final_prices)) / current_price - 1) * 100, 2
        ),
        "retorno_p10_pct": round(
            (float(np.percentile(final_prices, 10)) / current_price - 1) * 100, 2
        ),
        "retorno_p90_pct": round(
            (float(np.percentile(final_prices, 90)) / current_price - 1) * 100, 2
        ),
        "probabilidad_ganancia_pct": round(
            float(np.mean(final_prices > current_price)) * 100, 1
        ),
        # Trayectorias para gráfico
        "eje_tiempo": t_axis,
        "trayectorias": {
            "p10": p10_path,
            "p50": p50_path,
            "p90": p90_path,
        },
        "generado_en": datetime.now().isoformat(),
    }
