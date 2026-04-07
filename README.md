# InvestCO – Plataforma de Inversiones Colombia

Plataforma full-stack para inversores colombianos. Combina datos reales de mercado (Yahoo Finance) con herramientas de análisis técnico, simulación Monte Carlo, recomendaciones personalizadas por perfil de riesgo y monitoreo en tiempo real.

## Stack

| Capa | Tecnología |
|------|-----------|
| Backend | Python 3.11+ · FastAPI · Uvicorn · WebSockets |
| Datos reales | yfinance · pandas · numpy |
| Frontend | React 18 · TypeScript · Vite · Tailwind CSS |
| Gráficos | Recharts |

## Instalación y arranque

### 1. Backend

```bash
cd investment-platform/backend

# Crear entorno virtual
python -m venv venv

# Activar (macOS/Linux)
source venv/bin/activate
# Activar (Windows)
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Arrancar servidor
python run.py
# → API en http://localhost:8000
# → Docs interactivos en http://localhost:8000/docs
```

### 2. Frontend

```bash
cd investment-platform/frontend

npm install
npm run dev
# → App en http://localhost:5173
```

> Arranca el backend **antes** del frontend. El frontend hace proxy automático a `localhost:8000`.

---

## Funcionalidades

### Proyecciones de mercado — datos reales
- Descarga precios históricos reales via **Yahoo Finance** (EC, CIB, SPY, QQQ y más)
- **Análisis técnico automático** con score compuesto 0–100:

  | Factor | Peso | Descripción |
  |--------|------|-------------|
  | Momentum | 30% | Retornos reales 1m / 3m / 6m / 1a |
  | Sharpe Ratio | 25% | Retorno anualizado ajustado por volatilidad |
  | Tendencia SMA | 20% | Precio vs SMA50 y SMA200 · Golden Cross |
  | RSI 14d | 10% | Sobrecompra / sobreventa |
  | Max Drawdown | 10% | Caída máxima desde máximo histórico |
  | Volumen | 5% | Interés institucional (volumen relativo) |

- Señales automáticas: **COMPRAR** (≥70) · **MANTENER** (52–69) · **CAUTELA** (<52)
- **Proyección Monte Carlo**: 1,000 simulaciones estocásticas → percentiles P10 / P50 / P90
- Horizonte configurable: 3 meses · 6 meses · 1 año · 2 años
- Caché de 15 minutos para no saturar la API de Yahoo Finance

### Simulador de inversiones
- Proyecta el crecimiento con capital inicial + aportes mensuales
- Calcula la tasa de retorno necesaria para cualquier objetivo (ej. 10x en 10 años)
- Compara capitalización diaria vs mensual vs anual
- Visualiza 4 escenarios simultáneos: conservador → muy agresivo

### Mercado en tiempo real
- Precios actualizados via WebSocket cada 3 segundos
- 13 activos: CDTs · TES · Acciones BVC · ETFs globales · Fondos de Inversión Colectiva
- Indicadores macro: ICOLCAP · TRM · IBR · DTF · Inflación IPC

### Asesor IA (perfil de riesgo)
- Cuestionario de 5 preguntas → 4 perfiles: Conservador / Moderado / Agresivo / Muy Agresivo
- Asignación recomendada con % por activo y capital sugerido
- Proyección a 10 años con gráfico
- Estrategias: DCA · reinversión de dividendos · rebalanceo semestral

### Portafolio personal
- Agregar / eliminar posiciones
- Seguimiento de ganancia/pérdida por activo en tiempo real
- Distribución actual vs peso objetivo

---

## Activos disponibles

| Activo | Tipo | Ticker real | Tasa esperada | Riesgo |
|--------|------|-------------|--------------|--------|
| CDT Bancolombia | CDT | — (simulado) | 11.75% EA | Muy Bajo |
| CDT Davivienda | CDT | — (simulado) | 11.50% EA | Muy Bajo |
| CDT BBVA | CDT | — (simulado) | 12.00% EA | Muy Bajo |
| TES 2028 | TES | — (simulado) | 9.85% EA | Muy Bajo |
| FIC Conservador | Fondo | — (simulado) | 8.80% EA | Bajo |
| FIC Moderado | Fondo | — (simulado) | 11.50% EA | Moderado |
| FIC Agresivo | Fondo | — (simulado) | 15.50% EA | Alto |
| Ecopetrol | Acción | **EC** (NYSE) | datos reales | Mod. Alto |
| Bancolombia Pref. | Acción | **CIB** (NYSE) | datos reales | Moderado |
| Grupo Nutresa | Acción | NUTRESA.CL | datos reales* | Moderado |
| ISA | Acción | ISA.CL | datos reales* | Moderado |
| SPY (S&P 500) | ETF | **SPY** (NYSE) | datos reales | Moderado |
| QQQ (Nasdaq-100) | ETF | **QQQ** (Nasdaq) | datos reales | Mod. Alto |

> \* Disponibilidad sujeta a Yahoo Finance. Si no hay datos, el activo se omite del análisis técnico.
> Precios de EC, CIB, SPY y QQQ en **USD**.

---

## Arquitectura

```
investment-platform/
├── backend/
│   ├── app/
│   │   ├── main.py                      # FastAPI app + WebSocket + CORS
│   │   ├── schemas.py                   # Pydantic models
│   │   ├── services/
│   │   │   ├── market_data.py           # 13 activos + simulación precios
│   │   │   ├── real_market_data.py      # Yahoo Finance (yfinance) + caché 15min
│   │   │   ├── stock_analyzer.py        # Análisis técnico + Monte Carlo
│   │   │   ├── calculator.py            # Interés compuesto, proyecciones
│   │   │   └── recommendation_engine.py # Perfiles y portafolios recomendados
│   │   └── routers/
│   │       ├── analysis.py              # GET mejores-acciones, proyeccion, analizar
│   │       ├── investments.py           # GET activos, histórico, mercado
│   │       ├── simulator.py             # POST proyección, tasa requerida
│   │       ├── recommendations.py       # Cuestionario, portafolio recomendado
│   │       └── portfolio.py             # CRUD portafolio usuario
│   ├── requirements.txt
│   └── run.py
└── frontend/
    └── src/
        ├── pages/
        │   ├── Analysis.tsx             # Ranking + Monte Carlo + métricas
        │   ├── Dashboard.tsx            # Inicio con escenarios
        │   ├── Calculator.tsx           # Simulador interactivo
        │   ├── MarketData.tsx           # Mercado en tiempo real (WebSocket)
        │   ├── Recommendations.tsx      # Asesor IA
        │   └── Portfolio.tsx            # Mi portafolio
        ├── services/api.ts              # Llamadas HTTP (Axios)
        ├── hooks/useWebSocket.ts        # Conexión WebSocket
        └── types/index.ts               # TypeScript interfaces
```

## Endpoints principales

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/analisis/mejores-acciones` | Ranking de activos con score y señal (datos reales) |
| GET | `/api/analisis/proyeccion/{id}` | Proyección Monte Carlo para un activo |
| GET | `/api/analisis/analizar/{id}` | Análisis técnico detallado |
| GET | `/api/inversiones/` | Lista de todos los activos |
| POST | `/api/simulador/proyeccion` | Proyección con interés compuesto |
| POST | `/api/recomendaciones/portafolio` | Portafolio según perfil de riesgo |
| WS | `/ws/mercado` | Precios en tiempo real (cada 3s) |

Documentación completa en `http://localhost:8000/docs`.

---

## Disclaimer

Esta plataforma es **únicamente educativa**. Los precios de CDTs, TES y Fondos son simulados. Los precios de acciones y ETFs provienen de Yahoo Finance con fines informativos. No constituye asesoría financiera profesional. Consulta con un asesor certificado antes de tomar decisiones de inversión con dinero real.
