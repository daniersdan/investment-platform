from fastapi import APIRouter
from ..schemas import RecomendacionRequest, PerfilRiesgoRequest, RebalanceoRequest
from ..services.recommendation_engine import (
    PREGUNTAS_PERFIL,
    PORTFOLIO_TEMPLATES,
    evaluar_perfil_riesgo,
    generar_recomendacion,
)
from ..services.calculator import calcular_rebalanceo

router = APIRouter()


@router.get("/cuestionario")
async def obtener_cuestionario():
    """Retorna el cuestionario para determinar el perfil de riesgo."""
    return {
        "titulo": "Cuestionario de Perfil de Inversión",
        "descripcion": "Responde estas 5 preguntas para recibir una recomendación personalizada",
        "preguntas": PREGUNTAS_PERFIL,
    }


@router.post("/perfil")
async def calcular_perfil(req: PerfilRiesgoRequest):
    """Evalúa las respuestas del cuestionario y retorna el perfil de riesgo."""
    return evaluar_perfil_riesgo(req.respuestas)


@router.post("/portafolio")
async def recomendar_portafolio(req: RecomendacionRequest):
    """
    Genera una recomendación de portafolio completa con:
    - Asignación de activos con porcentajes
    - Proyección a 10 años
    - Consejo sobre capitalización
    - Estrategia de aportes
    - Alertas si la meta es difícil de alcanzar
    """
    return generar_recomendacion(
        req.capital_inicial,
        req.aporte_mensual,
        req.perfil,
        req.anos,
        req.multiplicador_objetivo,
    )


@router.get("/perfiles")
async def listar_perfiles():
    """Describe los 4 perfiles de inversión disponibles."""
    perfiles = []
    for perfil_id, template in PORTFOLIO_TEMPLATES.items():
        perfiles.append({
            "id": perfil_id,
            "descripcion": template["descripcion"],
            "tasa_esperada_pct": round(template["tasa_esperada"] * 100, 2),
            "volatilidad_esperada_pct": round(template["volatilidad_esperada"] * 100, 2),
            "num_activos": len(template["asignacion"]),
        })
    return {"perfiles": perfiles}


@router.post("/rebalanceo")
async def calcular_rebalanceo_portafolio(req: RebalanceoRequest):
    """
    Calcula cómo rebalancear el portafolio actual hacia los pesos objetivo.
    Indica qué activos comprar, vender o mantener.
    """
    recomendaciones = calcular_rebalanceo(req.portafolio, req.nuevo_aporte)
    valor_total = sum(p["valor"] for p in req.portafolio) + req.nuevo_aporte
    return {
        "valor_total_portafolio": round(valor_total, 0),
        "nuevo_aporte": req.nuevo_aporte,
        "recomendaciones": recomendaciones,
        "explicacion": (
            "El rebalanceo consiste en volver a los pesos objetivo cuando el mercado "
            "ha desplazado las proporciones. Esto fuerza a 'vender caro y comprar barato' automáticamente."
        ),
    }
