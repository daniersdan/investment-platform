import random
import math
from datetime import datetime, timedelta
from typing import Dict, List, Any

# ─────────────────────────────────────────────
# Activos colombianos y globales con datos
# realistas para el mercado colombiano (2024)
# ─────────────────────────────────────────────

ASSETS: Dict[str, Dict] = {
    # CDTs ─ riesgo muy bajo
    "CDT_BANCOLOMBIA": {
        "id": "CDT_BANCOLOMBIA",
        "nombre": "CDT Bancolombia 360 días",
        "ticker": "CDT-BCOL",
        "tipo": "CDT",
        "precio_actual": 1_000_000,
        "tasa_anual": 0.1175,
        "volatilidad": 0.001,
        "riesgo": "muy_bajo",
        "moneda": "COP",
        "inversion_minima": 1_000_000,
        "sector": "Bancario",
        "descripcion": "CDT del banco más grande de Colombia. Capital garantizado con tasa fija.",
        "pros": ["Capital garantizado", "Tasa fija conocida", "Garantizado por el Fogafín"],
        "contras": ["Baja liquidez", "Penalización por retiro anticipado"],
        "retorno_historico_5a": 0.098,
    },
    "CDT_DAVIVIENDA": {
        "id": "CDT_DAVIVIENDA",
        "nombre": "CDT Davivienda 180 días",
        "ticker": "CDT-DAVI",
        "tipo": "CDT",
        "precio_actual": 1_000_000,
        "tasa_anual": 0.1150,
        "volatilidad": 0.001,
        "riesgo": "muy_bajo",
        "moneda": "COP",
        "inversion_minima": 500_000,
        "sector": "Bancario",
        "descripcion": "CDT Davivienda con plazo flexible de 180 días.",
        "pros": ["Inversión mínima baja", "Renovación automática", "Garantizado Fogafín"],
        "contras": ["Plazo corto", "Tasa menor a largo plazo"],
        "retorno_historico_5a": 0.090,
    },
    "CDT_BBVA": {
        "id": "CDT_BBVA",
        "nombre": "CDT BBVA Colombia",
        "ticker": "CDT-BBVA",
        "tipo": "CDT",
        "precio_actual": 1_000_000,
        "tasa_anual": 0.1200,
        "volatilidad": 0.001,
        "riesgo": "muy_bajo",
        "moneda": "COP",
        "inversion_minima": 1_000_000,
        "sector": "Bancario",
        "descripcion": "CDT BBVA con una de las tasas más competitivas del mercado.",
        "pros": ["Tasa competitiva", "Banco internacional", "Garantizado Fogafín"],
        "contras": ["Inversión mínima de 1M COP"],
        "retorno_historico_5a": 0.095,
    },

    # TES ─ riesgo muy bajo
    "TES_2028": {
        "id": "TES_2028",
        "nombre": "TES Tasa Fija 2028",
        "ticker": "TES-2028",
        "tipo": "TES",
        "precio_actual": 98_500,
        "tasa_anual": 0.0985,
        "volatilidad": 0.008,
        "riesgo": "muy_bajo",
        "moneda": "COP",
        "inversion_minima": 1_000_000,
        "sector": "Gobierno",
        "descripcion": "Bono del Tesoro colombiano con vencimiento 2028. Respaldado por el Estado.",
        "pros": ["Respaldado por el Estado", "Exento de retención en la fuente", "Líquido en mercado secundario"],
        "contras": ["Riesgo de tasa de interés", "Precio fluctúa con el mercado"],
        "retorno_historico_5a": 0.088,
    },

    # Acciones BVC ─ riesgo moderado/alto
    "ECOPETROL": {
        "id": "ECOPETROL",
        "nombre": "Ecopetrol S.A.",
        "ticker": "ECOPETROL",
        "tipo": "accion",
        "precio_actual": 2_480.00,
        "tasa_anual": 0.14,
        "volatilidad": 0.28,
        "riesgo": "moderado_alto",
        "moneda": "COP",
        "inversion_minima": 25_000,
        "sector": "Energía / Petróleo",
        "descripcion": "Mayor empresa de Colombia y una de las más grandes de América Latina. Dividendos históricamente altos.",
        "pros": ["Dividendos altos", "Mayor empresa del país", "Exposición al petróleo"],
        "contras": ["Riesgo precio del petróleo", "Riesgo regulatorio", "Alta volatilidad"],
        "retorno_historico_5a": 0.12,
    },
    "PFBCOL": {
        "id": "PFBCOL",
        "nombre": "Bancolombia Pref.",
        "ticker": "PFBCOL",
        "tipo": "accion",
        "precio_actual": 44_200.00,
        "tasa_anual": 0.12,
        "volatilidad": 0.20,
        "riesgo": "moderado",
        "moneda": "COP",
        "inversion_minima": 45_000,
        "sector": "Financiero",
        "descripcion": "Acción preferencial de Bancolombia. Dividendos estables y buen gobierno corporativo.",
        "pros": ["Dividendos estables", "Buen gobierno corporativo", "Exposición al sector financiero colombiano"],
        "contras": ["Limitado derecho a voto", "Riesgo sector financiero"],
        "retorno_historico_5a": 0.10,
    },
    "NUTRESA": {
        "id": "NUTRESA",
        "nombre": "Grupo Nutresa",
        "ticker": "NUTRESA",
        "tipo": "accion",
        "precio_actual": 78_000.00,
        "tasa_anual": 0.11,
        "volatilidad": 0.18,
        "riesgo": "moderado",
        "moneda": "COP",
        "inversion_minima": 78_000,
        "sector": "Consumo / Alimentos",
        "descripcion": "Líder en alimentos en Colombia y Latinoamérica. Empresa defensiva y estable.",
        "pros": ["Negocio defensivo", "Expansión regional", "Dividendos regulares"],
        "contras": ["Bajo potencial de crecimiento explosivo", "Márgenes comprimidos por inflación"],
        "retorno_historico_5a": 0.09,
    },
    "ISA": {
        "id": "ISA",
        "nombre": "InterConexión Eléctrica S.A.",
        "ticker": "ISA",
        "tipo": "accion",
        "precio_actual": 19_500.00,
        "tasa_anual": 0.13,
        "volatilidad": 0.16,
        "riesgo": "moderado",
        "moneda": "COP",
        "inversion_minima": 20_000,
        "sector": "Utilities / Energía",
        "descripcion": "Empresa de transmisión eléctrica con presencia en 7 países. Flujos de caja estables.",
        "pros": ["Ingresos regulados y estables", "Presencia regional", "Dividendos predecibles"],
        "contras": ["Controlada por Ecopetrol", "Riesgo regulatorio en múltiples países"],
        "retorno_historico_5a": 0.115,
    },

    # Oro – físico y ETFs respaldados por metal real
    "ORO_GLD": {
        "id": "ORO_GLD",
        "nombre": "SPDR Gold Shares (GLD)",
        "ticker": "GLD",
        "tipo": "oro",
        "precio_actual": 1_857_000,      # ~$432 USD × 4 300 COP/USD (abril 2026)
        "tasa_anual": 0.082,
        "volatilidad": 0.155,
        "riesgo": "moderado",
        "moneda": "USD",
        "inversion_minima": 500_000,
        "sector": "Metales Preciosos",
        "descripcion": (
            "El ETF de oro más grande del mundo. Cada acción representa ~1/10 oz de oro físico "
            "custodiado en bóvedas auditadas de HSBC Londres. Emitido por State Street (SPDR). "
            "Precio de referencia: NYSE."
        ),
        "pros": [
            "Respaldado por oro físico real auditado",
            "Máxima liquidez (NYSE, +15M acciones/día)",
            "Regulado por la SEC",
            "Cobertura histórica contra inflación y crisis sistémicas",
        ],
        "contras": [
            "Requiere cuenta en el exterior (Interactive Brokers, Schwab)",
            "Riesgo cambiario COP/USD",
            "Comisión anual 0.40%",
            "Retención en la fuente 10% sobre dividendos para no residentes EE.UU.",
        ],
        "retorno_historico_5a": 0.092,
        "donde_comprar": ["Interactive Brokers", "Charles Schwab International", "Fidelity"],
    },
    "ORO_IAU": {
        "id": "ORO_IAU",
        "nombre": "iShares Gold Trust (IAU)",
        "ticker": "IAU",
        "tipo": "oro",
        "precio_actual": 380_000,        # ~$88 USD × 4 300 COP/USD (abril 2026)
        "tasa_anual": 0.082,
        "volatilidad": 0.155,
        "riesgo": "moderado",
        "moneda": "USD",
        "inversion_minima": 100_000,
        "sector": "Metales Preciosos",
        "descripcion": (
            "ETF de oro de BlackRock/iShares. Cada acción representa 1/100 oz de oro físico "
            "almacenado en bóvedas auditadas. Menor comisión que GLD y precio por acción más "
            "accesible (~$30 USD). BlackRock es la mayor gestora de activos del mundo."
        ),
        "pros": [
            "Menor comisión anual (0.25% vs 0.40% del GLD)",
            "Precio por acción accesible (~$30 USD)",
            "Respaldado por oro físico con auditorías independientes",
            "Emitido por BlackRock, la gestora más grande del mundo",
        ],
        "contras": [
            "Requiere cuenta en el exterior",
            "Riesgo cambiario COP/USD",
            "Menor volumen diario que GLD",
        ],
        "retorno_historico_5a": 0.092,
        "donde_comprar": ["Interactive Brokers", "Charles Schwab International", "Fidelity"],
    },
    "ORO_FISICO": {
        "id": "ORO_FISICO",
        "nombre": "Oro Físico – Casa de Moneda de Colombia",
        "ticker": "ORO-FISICO",
        "tipo": "oro",
        "precio_actual": 595_000,        # ~$138 USD/gramo × 4 300 COP/USD (abril 2026)
        "tasa_anual": 0.075,
        "volatilidad": 0.165,
        "riesgo": "moderado",
        "moneda": "COP",
        "inversion_minima": 595_000,     # 1 gramo aprox.
        "sector": "Metales Preciosos",
        "descripcion": (
            "Oro físico en monedas o lingotes certificados adquirido en Colombia. "
            "La Casa de Moneda de Colombia (entidad adscrita al Ministerio de Hacienda) "
            "comercializa monedas de oro 22k y 24k con certificación oficial de pureza. "
            "Precio de referencia: spot internacional XAU/USD + prima ~3-5%."
        ),
        "pros": [
            "Activo físico tangible sin riesgo de contraparte",
            "Sin riesgo cambiario (transacción en COP)",
            "Certificación oficial del Estado colombiano",
            "Cobertura histórica comprobada contra inflación y devaluación del peso",
        ],
        "contras": [
            "Requiere almacenamiento seguro (bóveda bancaria o caja fuerte)",
            "No genera ingresos pasivos (sin dividendos ni intereses)",
            "Prima de 3-5% sobre el precio spot al momento de compra",
            "Menor liquidez que ETFs para ventas parciales",
        ],
        "retorno_historico_5a": 0.088,
        "donde_comprar": [
            "Casa de Moneda de Colombia – lacasademoneda.co",
            "Banco de la República (monedas coleccionables)",
            "Joyerías certificadas UPME con certificado de origen",
        ],
    },

    # ETFs globales (disponibles en Colombia vía comisionistas)
    "SPY": {
        "id": "SPY",
        "nombre": "SPDR S&P 500 ETF",
        "ticker": "SPY",
        "tipo": "ETF",
        "precio_actual": 52_800_000,
        "tasa_anual": 0.102,
        "volatilidad": 0.155,
        "riesgo": "moderado",
        "moneda": "USD",
        "inversion_minima": 500_000,
        "sector": "Diversificado EE.UU.",
        "descripcion": "ETF que replica el S&P 500, las 500 mayores empresas de EE.UU. Retorno histórico ~10% anual en USD.",
        "pros": ["Diversificación máxima", "Retorno histórico sólido", "Alta liquidez"],
        "contras": ["Riesgo cambiario COP/USD", "Retención en la fuente 10%", "Requiere cuenta en el exterior"],
        "retorno_historico_5a": 0.115,
    },
    "QQQ": {
        "id": "QQQ",
        "nombre": "Invesco QQQ (Nasdaq-100)",
        "ticker": "QQQ",
        "tipo": "ETF",
        "precio_actual": 64_200_000,
        "tasa_anual": 0.135,
        "volatilidad": 0.22,
        "riesgo": "moderado_alto",
        "moneda": "USD",
        "inversion_minima": 500_000,
        "sector": "Tecnología EE.UU.",
        "descripcion": "ETF que sigue las 100 mayores empresas del Nasdaq. Alta exposición a tecnología.",
        "pros": ["Alto potencial de crecimiento", "Exposición a tecnología global", "Alta liquidez"],
        "contras": ["Alta volatilidad", "Concentración en tecnología", "Riesgo cambiario"],
        "retorno_historico_5a": 0.195,
    },

    # Fondos de inversión colectiva
    "FIC_CONSERVADOR": {
        "id": "FIC_CONSERVADOR",
        "nombre": "FIC Conservador Fiduciaria Bancolombia",
        "ticker": "FIC-CONS",
        "tipo": "fondo",
        "precio_actual": 10_000,
        "tasa_anual": 0.088,
        "volatilidad": 0.02,
        "riesgo": "bajo",
        "moneda": "COP",
        "inversion_minima": 100_000,
        "sector": "Renta Fija",
        "descripcion": "Fondo que invierte principalmente en CDTs, TES y otros instrumentos de renta fija en Colombia.",
        "pros": ["Diversificación automática", "Gestión profesional", "Baja volatilidad"],
        "contras": ["Comisiones de administración", "Retorno menor que mercado de renta variable"],
        "retorno_historico_5a": 0.082,
    },
    "FIC_MODERADO": {
        "id": "FIC_MODERADO",
        "nombre": "FIC Moderado Skandia",
        "ticker": "FIC-MOD",
        "tipo": "fondo",
        "precio_actual": 10_000,
        "tasa_anual": 0.115,
        "volatilidad": 0.08,
        "riesgo": "moderado",
        "moneda": "COP",
        "inversion_minima": 100_000,
        "sector": "Mixto",
        "descripcion": "Mezcla de renta fija y variable colombiana e internacional. Balance entre seguridad y crecimiento.",
        "pros": ["Balance riesgo/retorno", "Gestión activa", "Acceso a mercados internacionales"],
        "contras": ["Comisiones moderadas", "Rendimiento variable"],
        "retorno_historico_5a": 0.105,
    },
    "FIC_AGRESIVO": {
        "id": "FIC_AGRESIVO",
        "nombre": "FIC Agresivo Credicorp Capital",
        "ticker": "FIC-AGR",
        "tipo": "fondo",
        "precio_actual": 10_000,
        "tasa_anual": 0.155,
        "volatilidad": 0.18,
        "riesgo": "alto",
        "moneda": "COP",
        "inversion_minima": 500_000,
        "sector": "Renta Variable",
        "descripcion": "Fondo orientado a renta variable global. Alta exposición a acciones internacionales para máximo crecimiento.",
        "pros": ["Alto potencial de retorno", "Diversificación global", "Gestión profesional activa"],
        "contras": ["Alta volatilidad", "Comisiones altas", "Puede perder valor en el corto plazo"],
        "retorno_historico_5a": 0.142,
    },
}

# Precios con estado mutable para simulación en tiempo real
_current_prices: Dict[str, float] = {k: v["precio_actual"] for k, v in ASSETS.items()}
_price_history: Dict[str, List[float]] = {k: [v["precio_actual"]] for k, v in ASSETS.items()}


class MarketDataService:
    def __init__(self):
        self._prices = dict(_current_prices)
        self._changes: Dict[str, float] = {k: 0.0 for k in ASSETS}

    def get_all_assets(self) -> List[Dict]:
        assets = []
        for asset_id, asset in ASSETS.items():
            price = self._prices[asset_id]
            prev_price = _price_history[asset_id][-2] if len(_price_history[asset_id]) > 1 else price
            change_pct = ((price - prev_price) / prev_price * 100) if prev_price != 0 else 0
            assets.append({
                **asset,
                "precio_actual": round(price, 2),
                "cambio_porcentual": round(change_pct, 3),
                "cambio_valor": round(price - prev_price, 2),
                "tendencia": "up" if change_pct > 0 else ("down" if change_pct < 0 else "neutral"),
            })
        return assets

    def get_asset(self, asset_id: str) -> Dict | None:
        if asset_id not in ASSETS:
            return None
        asset = ASSETS[asset_id].copy()
        price = self._prices[asset_id]
        asset["precio_actual"] = round(price, 2)
        asset["historial_precios"] = [round(p, 2) for p in _price_history[asset_id][-50:]]
        return asset

    def get_live_update(self) -> Dict:
        """Genera una actualización de precios simulada en tiempo real."""
        updates = {}
        for asset_id, asset in ASSETS.items():
            vol = asset["volatilidad"]
            # Movimiento browniano geométrico simplificado
            drift = asset["tasa_anual"] / (252 * 24)  # drift por hora
            random_shock = random.gauss(0, vol / math.sqrt(252 * 24))
            factor = math.exp(drift + random_shock)
            new_price = self._prices[asset_id] * factor
            self._prices[asset_id] = new_price
            _price_history[asset_id].append(new_price)
            if len(_price_history[asset_id]) > 200:
                _price_history[asset_id].pop(0)

            prev = _price_history[asset_id][-2] if len(_price_history[asset_id]) > 1 else new_price
            change_pct = (new_price - prev) / prev * 100

            updates[asset_id] = {
                "precio": round(new_price, 2),
                "cambio_pct": round(change_pct, 4),
                "tendencia": "up" if change_pct > 0 else "down",
            }

        return {
            "timestamp": datetime.now().isoformat(),
            "actualizaciones": updates,
        }

    def get_historical_data(self, asset_id: str, days: int = 365) -> List[Dict]:
        """Genera datos históricos simulados para un activo."""
        if asset_id not in ASSETS:
            return []
        asset = ASSETS[asset_id]
        base_price = asset["precio_actual"]
        annual_rate = asset["tasa_anual"]
        vol = asset["volatilidad"]

        prices = []
        price = base_price * math.exp(-annual_rate * days / 365)  # partir del precio actual hacia atrás
        start_date = datetime.now() - timedelta(days=days)

        for i in range(days):
            drift = annual_rate / 365
            shock = random.gauss(0, vol / math.sqrt(365))
            price *= math.exp(drift + shock)
            date = start_date + timedelta(days=i)
            prices.append({
                "fecha": date.strftime("%Y-%m-%d"),
                "precio": round(price, 2),
            })

        return prices

    def get_market_summary(self) -> Dict:
        """Resumen del mercado colombiano."""
        icolcap_change = round(random.gauss(0.0003, 0.008) * 100, 2)
        trm = round(random.gauss(4100, 15), 0)
        return {
            "ICOLCAP": {
                "valor": round(1_850 * (1 + icolcap_change / 100), 2),
                "cambio": icolcap_change,
            },
            "TRM": {
                "valor": trm,
                "descripcion": "Tasa Representativa del Mercado (COP/USD)",
            },
            "IBR_overnight": {
                "valor": 10.25,
                "descripcion": "Indicador Bancario de Referencia",
            },
            "DTF": {
                "valor": 10.43,
                "descripcion": "Depósito a Término Fijo 90 días",
            },
            "inflacion_anual": {
                "valor": 7.36,
                "descripcion": "Inflación anual IPC Colombia",
            },
            "timestamp": datetime.now().isoformat(),
        }
