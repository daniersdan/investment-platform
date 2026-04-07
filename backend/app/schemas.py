from pydantic import BaseModel, Field
from typing import Dict, List, Optional


class SimuladorRequest(BaseModel):
    capital_inicial: float = Field(..., gt=0, description="Capital inicial en COP")
    aporte_mensual: float = Field(..., ge=0, description="Aporte mensual en COP")
    tasa_anual: float = Field(..., gt=0, le=2.0, description="Tasa anual decimal (ej: 0.12 para 12%)")
    anos: int = Field(10, ge=1, le=40)
    capitalizacion: str = Field("mensual", pattern="^(diaria|mensual|anual)$")


class TasaRequeridaRequest(BaseModel):
    capital_inicial: float = Field(..., gt=0)
    aporte_mensual: float = Field(..., ge=0)
    multiplicador_objetivo: float = Field(10.0, ge=1.0)
    anos: int = Field(10, ge=1, le=40)


class RecomendacionRequest(BaseModel):
    capital_inicial: float = Field(..., gt=0)
    aporte_mensual: float = Field(..., ge=0)
    perfil: str = Field("moderado", pattern="^(conservador|moderado|agresivo|muy_agresivo)$")
    anos: int = Field(10, ge=1, le=40)
    multiplicador_objetivo: float = Field(10.0, ge=1.0)


class PerfilRiesgoRequest(BaseModel):
    respuestas: Dict[str, int]


class RebalanceoRequest(BaseModel):
    portafolio: List[Dict]
    nuevo_aporte: float = Field(0, ge=0)
