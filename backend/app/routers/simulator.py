from fastapi import APIRouter
from ..schemas import SimuladorRequest, TasaRequeridaRequest
from ..services.calculator import (
    calcular_crecimiento_portafolio,
    calcular_tasa_requerida,
    comparar_capitalizaciones,
    proyectar_escenarios,
)

router = APIRouter()


@router.post("/proyeccion")
async def proyectar_inversion(req: SimuladorRequest):
    """
    Proyecta el crecimiento de una inversión con aportes mensuales.
    Incluye tabla anual y comparativa de capitalización.
    """
    resultado = calcular_crecimiento_portafolio(
        req.capital_inicial,
        req.aporte_mensual,
        req.tasa_anual,
        req.anos,
        req.capitalizacion,
    )
    return resultado


@router.post("/tasa-requerida")
async def tasa_para_meta(req: TasaRequeridaRequest):
    """
    Calcula qué tasa de retorno anual necesitas para multiplicar
    tu capital por el objetivo en el plazo dado.
    """
    return calcular_tasa_requerida(
        req.capital_inicial,
        req.aporte_mensual,
        req.multiplicador_objetivo,
        req.anos,
    )


@router.post("/comparar-capitalizacion")
async def comparar_tipos_capitalizacion(req: SimuladorRequest):
    """
    Compara el impacto de la capitalización diaria vs mensual vs anual.
    Muestra cuánto dinero extra genera cada frecuencia.
    """
    return {
        "capital_inicial": req.capital_inicial,
        "aporte_mensual": req.aporte_mensual,
        "tasa_anual_pct": req.tasa_anual * 100,
        "anos": req.anos,
        "comparacion": comparar_capitalizaciones(
            req.capital_inicial, req.aporte_mensual, req.tasa_anual, req.anos
        ),
        "explicacion": (
            "La capitalización compuesta hace que los intereses generen más intereses. "
            "Con capitalización diaria, el interés se calcula y suma cada día. "
            "Con mensual, cada mes. Con anual, una vez al año. "
            "A mayor frecuencia, mayor saldo final, aunque la diferencia a 10 años "
            "con tasas similares suele ser menos del 1%."
        ),
    }


@router.get("/escenarios")
async def escenarios_retorno(
    capital_inicial: float = 10_000_000,
    aporte_mensual: float = 500_000,
    anos: int = 10,
):
    """
    Muestra 4 escenarios de retorno (conservador → muy agresivo)
    para visualizar el rango de posibilidades con los mismos parámetros.
    """
    return {
        "capital_inicial": capital_inicial,
        "aporte_mensual": aporte_mensual,
        "anos": anos,
        "escenarios": proyectar_escenarios(capital_inicial, aporte_mensual, anos),
        "nota": (
            "Los retornos son proyecciones basadas en tasas esperadas históricas. "
            "Los rendimientos pasados no garantizan resultados futuros. "
            "Todos los valores están en COP y sin ajuste por inflación."
        ),
    }
