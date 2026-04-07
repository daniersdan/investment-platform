from fastapi import APIRouter, HTTPException
from typing import Dict, List
from pydantic import BaseModel
from ..services.market_data import ASSETS

router = APIRouter()

# Portafolio en memoria (en producción usaría una base de datos)
_portafolio: Dict[str, Dict] = {}


class AgregarActivoRequest(BaseModel):
    asset_id: str
    cantidad: float
    precio_compra: float
    peso_objetivo: float = 0.0  # porcentaje en decimal, ej: 0.25


class ActualizarPesoRequest(BaseModel):
    asset_id: str
    peso_objetivo: float


@router.get("/")
async def obtener_portafolio():
    """Retorna el portafolio actual del usuario con valorización actualizada."""
    if not _portafolio:
        return {
            "activos": [],
            "valor_total": 0,
            "mensaje": "El portafolio está vacío. Agrega activos para comenzar.",
        }

    activos_valorados = []
    valor_total = 0

    for asset_id, pos in _portafolio.items():
        asset_info = ASSETS.get(asset_id, {})
        precio_actual = asset_info.get("precio_actual", pos["precio_compra"])
        valor_actual = pos["cantidad"] * precio_actual
        valor_compra = pos["cantidad"] * pos["precio_compra"]
        ganancia_perdida = valor_actual - valor_compra
        retorno_pct = (ganancia_perdida / valor_compra * 100) if valor_compra > 0 else 0

        activos_valorados.append({
            "asset_id": asset_id,
            "nombre": asset_info.get("nombre", asset_id),
            "tipo": asset_info.get("tipo", ""),
            "cantidad": pos["cantidad"],
            "precio_compra": pos["precio_compra"],
            "precio_actual": precio_actual,
            "valor_compra": round(valor_compra, 0),
            "valor_actual": round(valor_actual, 0),
            "ganancia_perdida": round(ganancia_perdida, 0),
            "retorno_porcentual": round(retorno_pct, 2),
            "peso_objetivo": pos.get("peso_objetivo", 0),
        })
        valor_total += valor_actual

    # Calcular pesos actuales
    for activo in activos_valorados:
        activo["peso_actual"] = round(activo["valor_actual"] / valor_total * 100, 2) if valor_total > 0 else 0

    ganancia_total = valor_total - sum(p["cantidad"] * p["precio_compra"] for p in _portafolio.values())

    return {
        "activos": sorted(activos_valorados, key=lambda x: x["valor_actual"], reverse=True),
        "valor_total": round(valor_total, 0),
        "ganancia_perdida_total": round(ganancia_total, 0),
        "retorno_total_pct": round(ganancia_total / (valor_total - ganancia_total) * 100, 2) if valor_total > 0 else 0,
        "num_activos": len(activos_valorados),
    }


@router.post("/agregar")
async def agregar_activo(req: AgregarActivoRequest):
    """Agrega o actualiza un activo en el portafolio."""
    if req.asset_id not in ASSETS:
        raise HTTPException(status_code=404, detail=f"Activo '{req.asset_id}' no existe")

    if req.asset_id in _portafolio:
        # Promedio ponderado del precio de compra
        pos_actual = _portafolio[req.asset_id]
        total_cantidad = pos_actual["cantidad"] + req.cantidad
        precio_prom = (
            pos_actual["cantidad"] * pos_actual["precio_compra"]
            + req.cantidad * req.precio_compra
        ) / total_cantidad
        _portafolio[req.asset_id] = {
            "cantidad": total_cantidad,
            "precio_compra": precio_prom,
            "peso_objetivo": req.peso_objetivo or pos_actual.get("peso_objetivo", 0),
        }
        accion = "actualizado"
    else:
        _portafolio[req.asset_id] = {
            "cantidad": req.cantidad,
            "precio_compra": req.precio_compra,
            "peso_objetivo": req.peso_objetivo,
        }
        accion = "agregado"

    asset_name = ASSETS[req.asset_id]["nombre"]
    return {
        "mensaje": f"Activo '{asset_name}' {accion} exitosamente",
        "asset_id": req.asset_id,
        "posicion": _portafolio[req.asset_id],
    }


@router.delete("/{asset_id}")
async def eliminar_activo(asset_id: str):
    """Elimina un activo del portafolio."""
    if asset_id not in _portafolio:
        raise HTTPException(status_code=404, detail=f"Activo '{asset_id}' no está en el portafolio")
    del _portafolio[asset_id]
    return {"mensaje": f"Activo '{asset_id}' eliminado del portafolio"}


@router.get("/resumen")
async def resumen_portafolio():
    """Resumen del portafolio con métricas clave."""
    if not _portafolio:
        return {"mensaje": "Portafolio vacío"}

    tipos = {}
    for asset_id in _portafolio:
        tipo = ASSETS.get(asset_id, {}).get("tipo", "otro")
        tipos[tipo] = tipos.get(tipo, 0) + 1

    return {
        "num_activos": len(_portafolio),
        "distribucion_por_tipo": tipos,
        "activos_ids": list(_portafolio.keys()),
    }
