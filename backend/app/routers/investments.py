from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from ..services.market_data import MarketDataService

router = APIRouter()
market_service = MarketDataService()


@router.get("/")
async def listar_inversiones(
    tipo: Optional[str] = Query(None, description="Filtrar por tipo: CDT, TES, accion, ETF, fondo"),
    riesgo: Optional[str] = Query(None, description="Filtrar por riesgo: muy_bajo, bajo, moderado, alto"),
):
    """Lista todos los activos disponibles con filtros opcionales."""
    assets = market_service.get_all_assets()

    if tipo:
        assets = [a for a in assets if a["tipo"].lower() == tipo.lower()]
    if riesgo:
        assets = [a for a in assets if a["riesgo"].lower() == riesgo.lower()]

    return {"total": len(assets), "activos": assets}


@router.get("/mercado/resumen")
async def resumen_mercado():
    """Indicadores macroeconómicos del mercado colombiano."""
    return market_service.get_market_summary()


@router.get("/tipos")
async def tipos_disponibles():
    """Retorna los tipos de inversión disponibles con descripción educativa."""
    return {
        "tipos": [
            {
                "id": "CDT",
                "nombre": "Certificado de Depósito a Término",
                "descripcion": "Depósito a plazo fijo en un banco. Capital 100% garantizado por Fogafín hasta 50M COP.",
                "riesgo": "Muy Bajo",
                "liquidez": "Baja (penalización por retiro anticipado)",
                "retorno_tipico": "10% - 12% EA",
                "para_quien": "Inversores que no pueden perder dinero y buscan certeza",
            },
            {
                "id": "TES",
                "nombre": "Títulos de Tesorería (Bonos del Gobierno)",
                "descripcion": "Deuda del gobierno colombiano. Prácticamente sin riesgo de impago.",
                "riesgo": "Muy Bajo",
                "liquidez": "Media (mercado secundario BVC)",
                "retorno_tipico": "9% - 11% EA",
                "para_quien": "Inversores conservadores que quieren diversificar del sistema bancario",
            },
            {
                "id": "accion",
                "nombre": "Acciones BVC",
                "descripcion": "Participación en empresas colombianas como Ecopetrol, Bancolombia, Nutresa.",
                "riesgo": "Moderado - Alto",
                "liquidez": "Alta (mercado bursátil)",
                "retorno_tipico": "8% - 20% anual (variable)",
                "para_quien": "Inversores con horizonte de 5+ años que toleran volatilidad",
            },
            {
                "id": "ETF",
                "nombre": "Exchange Traded Funds",
                "descripcion": "Fondos que replican índices globales como el S&P 500. Diversificación instantánea.",
                "riesgo": "Moderado",
                "liquidez": "Alta",
                "retorno_tipico": "10% - 15% anual en USD (histórico)",
                "para_quien": "Inversores que quieren exposición global con bajo costo",
            },
            {
                "id": "fondo",
                "nombre": "Fondos de Inversión Colectiva (FIC)",
                "descripcion": "Vehículos gestionados profesionalmente que invierten en múltiples activos.",
                "riesgo": "Bajo - Alto (según tipo)",
                "liquidez": "Media - Alta",
                "retorno_tipico": "8% - 18% anual",
                "para_quien": "Inversores que prefieren delegar la gestión a profesionales",
            },
            {
                "id": "oro",
                "nombre": "Oro (Físico y ETFs respaldados)",
                "descripcion": (
                    "Exposición al precio del oro vía ETFs regulados (GLD, IAU) o metal físico "
                    "certificado. GLD e IAU están respaldados 100% por oro en bóvedas auditadas. "
                    "El oro físico puede adquirirse en la Casa de Moneda de Colombia."
                ),
                "riesgo": "Moderado",
                "liquidez": "Alta (ETFs) / Baja (físico)",
                "retorno_tipico": "7% - 12% anual en USD (histórico)",
                "para_quien": (
                    "Inversores que buscan cobertura contra inflación, devaluación del peso "
                    "y crisis sistémicas. Complemento de cualquier portafolio diversificado."
                ),
                "opciones_disponibles": [
                    {
                        "id": "ORO_GLD",
                        "nombre": "SPDR Gold Shares (GLD)",
                        "tipo": "ETF regulado NYSE",
                        "comision_anual": "0.40%",
                        "respaldo": "Oro físico en bóvedas HSBC Londres",
                        "donde_comprar": "Interactive Brokers, Charles Schwab",
                    },
                    {
                        "id": "ORO_IAU",
                        "nombre": "iShares Gold Trust (IAU)",
                        "tipo": "ETF regulado NYSE",
                        "comision_anual": "0.25%",
                        "respaldo": "Oro físico en bóvedas auditadas",
                        "donde_comprar": "Interactive Brokers, Charles Schwab",
                    },
                    {
                        "id": "ORO_FISICO",
                        "nombre": "Oro Físico – Casa de Moneda de Colombia",
                        "tipo": "Metal físico certificado",
                        "comision_anual": "0% (prima 3-5% al comprar)",
                        "respaldo": "Metal tangible con certificado de pureza",
                        "donde_comprar": "lacasademoneda.co / Banco de la República",
                    },
                ],
            },
        ]
    }


@router.get("/{asset_id}")
async def obtener_inversion(asset_id: str):
    """Detalle completo de un activo específico."""
    asset = market_service.get_asset(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail=f"Activo '{asset_id}' no encontrado")
    return asset


@router.get("/{asset_id}/historico")
async def historico_precio(
    asset_id: str,
    dias: int = Query(365, ge=30, le=1825),
):
    """Historial de precios simulado para un activo."""
    from ..services.market_data import MarketDataService
    svc = MarketDataService()
    data = svc.get_historical_data(asset_id, dias)
    if not data:
        raise HTTPException(status_code=404, detail=f"Activo '{asset_id}' no encontrado")
    return {"asset_id": asset_id, "dias": dias, "datos": data}
