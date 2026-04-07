from typing import Dict, List
from .market_data import ASSETS
from .calculator import calcular_tasa_requerida


# Mapeo perfil de riesgo → asignación de activos
PORTFOLIO_TEMPLATES = {
    "conservador": {
        "descripcion": "Preservar capital con crecimiento estable. Ideal para quien no tolera pérdidas.",
        "tasa_esperada": 0.09,
        "volatilidad_esperada": 0.04,
        "asignacion": [
            {"id": "CDT_BANCOLOMBIA", "peso": 0.35, "razon": "Tasa fija garantizada, base del portafolio"},
            {"id": "TES_2028",        "peso": 0.25, "razon": "Respaldo estatal, exento de retención"},
            {"id": "FIC_CONSERVADOR", "peso": 0.15, "razon": "Diversificación sin gestionar directamente"},
            {"id": "CDT_DAVIVIENDA",  "peso": 0.15, "razon": "Diversificación bancaria"},
            {"id": "ORO_IAU",         "peso": 0.05, "razon": "Cobertura contra devaluación del peso e inflación"},
            {"id": "SPY",             "peso": 0.05, "razon": "Pequeña exposición global para potencial de crecimiento"},
        ],
    },
    "moderado": {
        "descripcion": "Balance entre seguridad y crecimiento. Acepta fluctuaciones temporales.",
        "tasa_esperada": 0.13,
        "volatilidad_esperada": 0.10,
        "asignacion": [
            {"id": "FIC_MODERADO",    "peso": 0.25, "razon": "Gestión profesional con diversificación"},
            {"id": "SPY",             "peso": 0.25, "razon": "Exposición al mercado más grande del mundo"},
            {"id": "CDT_BANCOLOMBIA", "peso": 0.15, "razon": "Ancla estable del portafolio"},
            {"id": "PFBCOL",          "peso": 0.15, "razon": "Dividendos estables del sector financiero"},
            {"id": "ECOPETROL",       "peso": 0.10, "razon": "Mayor empresa colombiana con dividendos altos"},
            {"id": "ORO_GLD",         "peso": 0.05, "razon": "Refugio ante volatilidad — correlación negativa con renta variable"},
            {"id": "TES_2028",        "peso": 0.05, "razon": "Colchón de seguridad gubernamental"},
        ],
    },
    "agresivo": {
        "descripcion": "Maximizar retornos aceptando alta volatilidad. Horizonte mínimo 5-10 años.",
        "tasa_esperada": 0.18,
        "volatilidad_esperada": 0.18,
        "asignacion": [
            {"id": "SPY",        "peso": 0.30, "razon": "Base sólida con retorno histórico comprobado"},
            {"id": "QQQ",        "peso": 0.20, "razon": "Exposición a las mejores empresas tecnológicas"},
            {"id": "ECOPETROL",  "peso": 0.15, "razon": "Mayor dividendo del mercado colombiano"},
            {"id": "FIC_AGRESIVO","peso": 0.15, "razon": "Gestión activa enfocada en crecimiento"},
            {"id": "NUTRESA",    "peso": 0.10, "razon": "Empresa defensiva para estabilizar"},
            {"id": "ISA",        "peso": 0.05, "razon": "Flujos estables + potencial de revalorización"},
            {"id": "ORO_GLD",    "peso": 0.05, "razon": "Diversificador — el oro tiende a subir cuando las acciones caen"},
        ],
    },
    "muy_agresivo": {
        "descripcion": "Máximo potencial de crecimiento con riesgo muy alto. Solo para perfiles experimentados.",
        "tasa_esperada": 0.24,
        "volatilidad_esperada": 0.28,
        "asignacion": [
            {"id": "QQQ", "peso": 0.35, "razon": "Mayor exposición tecnológica para crecimiento explosivo"},
            {"id": "SPY", "peso": 0.25, "razon": "Base diversificada del mercado americano"},
            {"id": "FIC_AGRESIVO", "peso": 0.20, "razon": "Gestión activa en renta variable"},
            {"id": "ECOPETROL", "peso": 0.10, "razon": "Dividendos reinvertidos como combustible"},
            {"id": "PFBCOL", "peso": 0.10, "razon": "Sector financiero colombiano"},
        ],
    },
}

PREGUNTAS_PERFIL = [
    {
        "id": "q1",
        "pregunta": "¿Cuánto tiempo planeas mantener tus inversiones sin tocarlas?",
        "opciones": [
            {"valor": 1, "texto": "Menos de 2 años"},
            {"valor": 2, "texto": "Entre 2 y 5 años"},
            {"valor": 3, "texto": "Entre 5 y 10 años"},
            {"valor": 4, "texto": "Más de 10 años"},
        ],
    },
    {
        "id": "q2",
        "pregunta": "Si tu portafolio cae un 20% en un mes, ¿qué harías?",
        "opciones": [
            {"valor": 1, "texto": "Vendería todo inmediatamente"},
            {"valor": 2, "texto": "Vendería una parte para reducir pérdidas"},
            {"valor": 3, "texto": "No haría nada, esperaría recuperación"},
            {"valor": 4, "texto": "Compraría más, es una oportunidad"},
        ],
    },
    {
        "id": "q3",
        "pregunta": "¿Cuál describe mejor tu conocimiento financiero?",
        "opciones": [
            {"valor": 1, "texto": "Básico: sé que existen CDTs y acciones"},
            {"valor": 2, "texto": "Intermedio: entiendo diversificación y riesgo"},
            {"valor": 3, "texto": "Avanzado: analizo estados financieros"},
            {"valor": 4, "texto": "Experto: trabajo o estudio en finanzas"},
        ],
    },
    {
        "id": "q4",
        "pregunta": "¿Qué porcentaje de tus ingresos mensuales estás dispuesto a invertir?",
        "opciones": [
            {"valor": 1, "texto": "Menos del 10%"},
            {"valor": 2, "texto": "Entre 10% y 20%"},
            {"valor": 3, "texto": "Entre 20% y 30%"},
            {"valor": 4, "texto": "Más del 30%"},
        ],
    },
    {
        "id": "q5",
        "pregunta": "¿Cuál es tu principal objetivo de inversión?",
        "opciones": [
            {"valor": 1, "texto": "No perder dinero ante todo"},
            {"valor": 2, "texto": "Crecer un poco más que la inflación"},
            {"valor": 3, "texto": "Crecer significativamente en el largo plazo"},
            {"valor": 4, "texto": "Maximizar ganancias sin importar el riesgo"},
        ],
    },
]


def evaluar_perfil_riesgo(respuestas: Dict[str, int]) -> Dict:
    """
    Evalúa el perfil de riesgo basado en las respuestas del cuestionario.
    respuestas: {"q1": 3, "q2": 2, ...}
    """
    if len(respuestas) == 0:
        return {"perfil": "moderado", "puntaje": 10, "descripcion": "Perfil por defecto"}

    puntaje_total = sum(respuestas.values())
    max_puntaje = len(PREGUNTAS_PERFIL) * 4
    porcentaje = puntaje_total / max_puntaje

    if porcentaje <= 0.35:
        perfil = "conservador"
    elif porcentaje <= 0.55:
        perfil = "moderado"
    elif porcentaje <= 0.75:
        perfil = "agresivo"
    else:
        perfil = "muy_agresivo"

    descripciones = {
        "conservador": "Priorizas la seguridad. Prefieres certeza sobre altos retornos.",
        "moderado": "Buscas balance. Aceptas algo de riesgo por mejor retorno.",
        "agresivo": "Te enfocas en el largo plazo. Toleras volatilidad para crecer más.",
        "muy_agresivo": "Maximizas retornos. Entiendes y aceptas altas oscilaciones.",
    }

    return {
        "perfil": perfil,
        "puntaje": puntaje_total,
        "puntaje_maximo": max_puntaje,
        "porcentaje": round(porcentaje * 100, 1),
        "descripcion": descripciones[perfil],
    }


def generar_recomendacion(
    capital_inicial: float,
    aporte_mensual: float,
    perfil: str,
    anos: int = 10,
    multiplicador_objetivo: float = 10.0,
) -> Dict:
    """
    Genera una recomendación de portafolio completa.
    """
    if perfil not in PORTFOLIO_TEMPLATES:
        perfil = "moderado"

    template = PORTFOLIO_TEMPLATES[perfil]
    tasa_esperada = template["tasa_esperada"]

    # Calcular proyección con la tasa esperada
    from .calculator import calcular_crecimiento_portafolio, proyectar_escenarios

    proyeccion = calcular_crecimiento_portafolio(
        capital_inicial, aporte_mensual, tasa_esperada, anos
    )
    tasa_req = calcular_tasa_requerida(
        capital_inicial, aporte_mensual, multiplicador_objetivo, anos
    )

    # Enriquecer asignación con datos del activo
    asignacion_detallada = []
    for item in template["asignacion"]:
        activo = ASSETS.get(item["id"], {})
        asignacion_detallada.append({
            **item,
            "nombre": activo.get("nombre", item["id"]),
            "tipo": activo.get("tipo", ""),
            "tasa_anual_pct": round(activo.get("tasa_anual", 0) * 100, 2),
            "riesgo": activo.get("riesgo", ""),
            "moneda": activo.get("moneda", "COP"),
            "inversion_sugerida": round(capital_inicial * item["peso"], 0),
            "aporte_mensual_sugerido": round(aporte_mensual * item["peso"], 0),
        })

    # Estrategia de capitalización recomendada
    consejo_capitalizacion = _consejo_capitalizacion(perfil, tasa_esperada)

    # Brecha entre tasa esperada y tasa requerida
    brecha = tasa_req["tasa_anual_requerida"] - tasa_esperada
    puede_alcanzar_meta = brecha <= 0.02  # tolerancia de 2%

    alertas = []
    if not puede_alcanzar_meta:
        alertas.append({
            "tipo": "warning",
            "mensaje": (
                f"Con perfil {perfil}, se espera ~{round(tasa_esperada*100, 1)}% anual. "
                f"Para 10x necesitas {round(tasa_req['tasa_anual_requerida_pct'], 1)}%. "
                f"Considera aumentar aportes mensuales o extender el plazo."
            ),
        })
    if capital_inicial < 5_000_000:
        alertas.append({
            "tipo": "info",
            "mensaje": "Con capital inicial menor a $5M COP, los fondos de inversión colectiva son ideales por su baja inversión mínima.",
        })

    return {
        "perfil": perfil,
        "descripcion_perfil": template["descripcion"],
        "tasa_esperada_anual_pct": round(tasa_esperada * 100, 2),
        "volatilidad_esperada_pct": round(template["volatilidad_esperada"] * 100, 2),
        "asignacion": asignacion_detallada,
        "proyeccion_10_anos": proyeccion,
        "tasa_requerida_para_meta": tasa_req,
        "puede_alcanzar_meta_10x": puede_alcanzar_meta,
        "consejo_capitalizacion": consejo_capitalizacion,
        "estrategia_aportes": _estrategia_aportes(capital_inicial, aporte_mensual),
        "alertas": alertas,
        "proximos_pasos": _proximos_pasos(perfil, capital_inicial),
    }


def _consejo_capitalizacion(perfil: str, tasa_anual: float) -> Dict:
    return {
        "frecuencia_recomendada": "mensual",
        "explicacion": (
            "La capitalización mensual es la más práctica para inversores colombianos, "
            "ya que coincide con el ciclo de salario. Aunque la capitalización diaria "
            "genera un poco más de retorno, la diferencia a 10 años es menor al 0.5%."
        ),
        "impacto_frecuencia": {
            "anual": "Base de referencia",
            "mensual": f"+0.3% en el saldo final aproximadamente",
            "diaria": f"+0.6% en el saldo final aproximadamente",
        },
        "tasa_efectiva_anual": f"{round((pow(1 + tasa_anual/12, 12) - 1) * 100, 2)}% EA (capitalización mensual)",
        "tasa_nominal": f"{round(tasa_anual * 100, 2)}% nominal anual",
    }


def _estrategia_aportes(capital_inicial: float, aporte_mensual: float) -> List[Dict]:
    estrategias = [
        {
            "nombre": "Incremento anual del 10%",
            "descripcion": "Aumenta tu aporte mensual un 10% cada año. Esto amplifica masivamente el resultado.",
            "impacto": "Alto",
        },
        {
            "nombre": "Reinversión de dividendos",
            "descripcion": "Reinvierte el 100% de dividendos y cupones en lugar de retirarlos.",
            "impacto": "Alto",
        },
        {
            "nombre": "Costo promedio (DCA)",
            "descripcion": "Invierte la misma cantidad cada mes independientemente del precio del mercado.",
            "impacto": "Medio - reduce el riesgo de invertir en un mal momento",
        },
        {
            "nombre": "Rebalanceo semestral",
            "descripcion": "Cada 6 meses, ajusta los pesos de tu portafolio a los objetivos originales.",
            "impacto": "Medio - controla el riesgo y aprovecha las caídas",
        },
    ]
    return estrategias


def _proximos_pasos(perfil: str, capital_inicial: float) -> List[str]:
    pasos_base = [
        "1. Completa tu perfil de riesgo con el cuestionario completo",
        "2. Abre una cuenta en una comisionista de bolsa (Bancolombia, Corficolombiana, Davivienda Corredores)",
        "3. Comienza con CDTs para el capital de emergencia (3-6 meses de gastos)",
        "4. Invierte el capital restante según la asignación recomendada",
        "5. Configura transferencias automáticas para tus aportes mensuales",
        "6. Revisa y rebalancea tu portafolio cada 6 meses",
    ]

    if perfil in ["agresivo", "muy_agresivo"]:
        pasos_base.append("7. Para ETFs internacionales, evalúa cuentas en Interactive Brokers o Charles Schwab")
    if capital_inicial > 50_000_000:
        pasos_base.append("8. Considera asesoría de un profesional financiero certificado (CFP)")

    return pasos_base
