import math
from typing import Dict, List, Tuple


def calcular_crecimiento_portafolio(
    capital_inicial: float,
    aporte_mensual: float,
    tasa_anual: float,
    anos: int = 10,
    capitalizacion: str = "mensual",  # "diaria", "mensual", "anual"
) -> Dict:
    """
    Calcula el crecimiento de un portafolio con aportes periódicos.

    Fórmula:
        VF = P × (1 + r)^n  +  PMT × [(1 + r)^n - 1] / r
    """
    if capitalizacion == "diaria":
        n_periodos_por_ano = 365
    elif capitalizacion == "mensual":
        n_periodos_por_ano = 12
    else:
        n_periodos_por_ano = 1

    tasa_periodo = tasa_anual / n_periodos_por_ano
    total_periodos = anos * n_periodos_por_ano
    aporte_por_periodo = aporte_mensual * (12 / n_periodos_por_ano)

    saldo = capital_inicial
    total_invertido = capital_inicial
    datos_anuales = []
    datos_mensuales = []

    periodo_en_meses = n_periodos_por_ano / 12

    for p in range(1, total_periodos + 1):
        interes = saldo * tasa_periodo
        saldo += interes + aporte_por_periodo
        total_invertido += aporte_por_periodo

        mes_equivalente = round(p * (12 / n_periodos_por_ano))

        if mes_equivalente % 1 == 0 and mes_equivalente > 0:
            datos_mensuales.append({
                "mes": mes_equivalente,
                "saldo": round(saldo, 0),
                "total_invertido": round(total_invertido, 0),
                "intereses_acumulados": round(saldo - total_invertido, 0),
            })

        if p % n_periodos_por_ano == 0:
            ano = p // n_periodos_por_ano
            datos_anuales.append({
                "ano": ano,
                "saldo": round(saldo, 0),
                "total_invertido": round(total_invertido, 0),
                "intereses_acumulados": round(saldo - total_invertido, 0),
                "roi_sobre_invertido": round((saldo / total_invertido - 1) * 100, 2),
                "multiplicador": round(saldo / total_invertido, 2),
            })

    roi_total = (saldo / total_invertido - 1) * 100
    multiplicador_final = saldo / total_invertido

    return {
        "capital_inicial": capital_inicial,
        "aporte_mensual": aporte_mensual,
        "tasa_anual_pct": round(tasa_anual * 100, 2),
        "anos": anos,
        "capitalizacion": capitalizacion,
        "saldo_final": round(saldo, 0),
        "total_invertido": round(total_invertido, 0),
        "intereses_totales": round(saldo - total_invertido, 0),
        "roi_porcentaje": round(roi_total, 2),
        "multiplicador_final": round(multiplicador_final, 2),
        "meta_10x_alcanzada": multiplicador_final >= 10,
        "datos_anuales": datos_anuales,
        "datos_mensuales": datos_mensuales[::6],  # cada 6 meses para no sobrecargar
    }


def calcular_tasa_requerida(
    capital_inicial: float,
    aporte_mensual: float,
    multiplicador_objetivo: float = 10.0,
    anos: int = 10,
) -> Dict:
    """
    Calcula la tasa de retorno anual requerida para alcanzar
    el multiplicador objetivo en el plazo dado.
    Usa método de bisección numérica.
    """
    total_invertido = capital_inicial + aporte_mensual * anos * 12
    objetivo_balance = total_invertido * multiplicador_objetivo

    def balance_con_tasa(tasa_anual: float) -> float:
        tasa_mensual = tasa_anual / 12
        meses = anos * 12
        if tasa_mensual == 0:
            return capital_inicial + aporte_mensual * meses
        vf = capital_inicial * (1 + tasa_mensual) ** meses
        vf += aporte_mensual * ((1 + tasa_mensual) ** meses - 1) / tasa_mensual
        return vf

    # Bisección entre 0% y 150% anual
    low, high = 0.0, 1.5
    for _ in range(100):
        mid = (low + high) / 2
        if balance_con_tasa(mid) < objetivo_balance:
            low = mid
        else:
            high = mid
        if high - low < 1e-8:
            break

    tasa_requerida = (low + high) / 2

    # Clasificar la dificultad
    if tasa_requerida <= 0.10:
        dificultad = "muy_facil"
        descripcion = "Alcanzable con CDTs o bonos del gobierno"
    elif tasa_requerida <= 0.15:
        dificultad = "facil"
        descripcion = "Alcanzable con fondos moderados y algunas acciones"
    elif tasa_requerida <= 0.20:
        dificultad = "moderado"
        descripcion = "Requiere portafolio agresivo con alta exposición a renta variable"
    elif tasa_requerida <= 0.30:
        dificultad = "dificil"
        descripcion = "Requiere alta concentración en acciones volátiles y activos de alto riesgo"
    else:
        dificultad = "muy_dificil"
        descripcion = "Casi imposible con inversiones tradicionales. Implica riesgo extremo."

    return {
        "capital_inicial": capital_inicial,
        "aporte_mensual": aporte_mensual,
        "total_invertido": round(total_invertido, 0),
        "objetivo_balance": round(objetivo_balance, 0),
        "multiplicador_objetivo": multiplicador_objetivo,
        "tasa_anual_requerida_pct": round(tasa_requerida * 100, 2),
        "tasa_anual_requerida": round(tasa_requerida, 4),
        "dificultad": dificultad,
        "descripcion_dificultad": descripcion,
        "balance_proyectado": round(balance_con_tasa(tasa_requerida), 0),
    }


def comparar_capitalizaciones(
    capital_inicial: float,
    aporte_mensual: float,
    tasa_anual: float,
    anos: int = 10,
) -> List[Dict]:
    """Compara el impacto de la frecuencia de capitalización."""
    resultados = []
    for cap in ["anual", "mensual", "diaria"]:
        res = calcular_crecimiento_portafolio(
            capital_inicial, aporte_mensual, tasa_anual, anos, cap
        )
        resultados.append({
            "tipo": cap,
            "saldo_final": res["saldo_final"],
            "intereses_totales": res["intereses_totales"],
            "multiplicador_final": res["multiplicador_final"],
        })
    return resultados


def calcular_rebalanceo(
    portafolio_actual: List[Dict],  # [{"id": str, "valor": float, "peso_objetivo": float}]
    total_nuevo_aporte: float = 0,
) -> List[Dict]:
    """
    Determina cómo redistribuir el portafolio y los nuevos aportes
    para mantener los pesos objetivo.
    """
    valor_total = sum(p["valor"] for p in portafolio_actual) + total_nuevo_aporte
    recomendaciones = []

    for activo in portafolio_actual:
        peso_actual = activo["valor"] / (valor_total - total_nuevo_aporte) if valor_total > total_nuevo_aporte else 0
        peso_objetivo = activo["peso_objetivo"]
        valor_objetivo = valor_total * peso_objetivo
        diferencia = valor_objetivo - activo["valor"]

        if diferencia > 0:
            accion = "comprar"
        elif diferencia < -0.01 * valor_total:
            accion = "vender"
        else:
            accion = "mantener"

        recomendaciones.append({
            "activo_id": activo["id"],
            "valor_actual": round(activo["valor"], 0),
            "peso_actual_pct": round(peso_actual * 100, 2),
            "peso_objetivo_pct": round(peso_objetivo * 100, 2),
            "valor_objetivo": round(valor_objetivo, 0),
            "diferencia": round(diferencia, 0),
            "accion": accion,
        })

    return sorted(recomendaciones, key=lambda x: abs(x["diferencia"]), reverse=True)


def proyectar_escenarios(
    capital_inicial: float,
    aporte_mensual: float,
    anos: int = 10,
) -> List[Dict]:
    """
    Proyecta 4 escenarios de retorno para visualizar el rango de posibilidades.
    """
    escenarios = [
        {"nombre": "Conservador", "tasa": 0.09, "color": "#3B82F6", "descripcion": "CDTs + TES (9% anual)"},
        {"nombre": "Moderado", "tasa": 0.13, "color": "#10B981", "descripcion": "Mix renta fija/variable (13% anual)"},
        {"nombre": "Agresivo", "tasa": 0.18, "color": "#F59E0B", "descripcion": "Predominio acciones/ETFs (18% anual)"},
        {"nombre": "Muy Agresivo", "tasa": 0.25, "color": "#EF4444", "descripcion": "Acciones y activos alternativos (25% anual)"},
    ]

    resultados = []
    for esc in escenarios:
        res = calcular_crecimiento_portafolio(
            capital_inicial, aporte_mensual, esc["tasa"], anos
        )
        resultados.append({
            **esc,
            "saldo_final": res["saldo_final"],
            "total_invertido": res["total_invertido"],
            "intereses_totales": res["intereses_totales"],
            "multiplicador_final": res["multiplicador_final"],
            "meta_10x": res["meta_10x_alcanzada"],
            "datos_anuales": res["datos_anuales"],
        })

    return resultados
