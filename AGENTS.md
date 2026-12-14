# AGENTS.md — StratCanvas AI

Este documento define las reglas arquitectónicas, de dominio y de ingeniería obligatorias para cualquier desarrollador o agente de IA que trabaje en **StratCanvas AI**.

## 1. Propósito del Sistema
**StratCanvas AI** es una plataforma de diagnóstico estratégico empresarial que transforma cualquier idea o rubro de negocio en:
1. Diagnóstico estructurado de **14 factores** (PESTA, 5 Fuerzas de Porter y Cadena de Valor).
2. Priorización matemática determinista en matriz **FODA Cruzada (`FO`, `FA`, `DO`, `DA`)**.
3. Formulación de estrategias cruzadas y traducción a un **Business Model Canvas** completo de 9 bloques con trazabilidad.
4. Exportación nativa a **Excel (`.xlsx` con fórmulas y gráficos)** y **Word (`.docx` ejecutivo)**.

## 2. Reglas Estrictas del Dominio (INVIOLABLES)

### 2.1 Separación Determinismo vs. IA Generativa
- **NUNCA** delegar al LLM el conteo de factores, el cálculo de puntajes de cuadrantes (`FO`, `FA`, `DO`, `DA`), la selección del cuadrante ganador ni el filtrado de factores de impacto `"Alto"`.
- Toda la lógica matemática de la Fase 3 vive exclusivamente en `backend/services/strategy_engine.py` como funciones puras de Python, respaldadas por pruebas unitarias en `backend/tests/test_strategy_engine.py`.

### 2.2 Distribución Obligatoria de los 14 Factores (Fase 2)
Cuando Gemini genera el diagnóstico inicial, debe respetar estrictamente:
- **Ítems 1 al 3**: `herramienta = "PESTA"` → `analisis = "Externo"` → `foda ∈ {"O", "A"}`.
- **Ítems 4 al 7**: `herramienta = "5 F. Porter"` → `analisis = "Externo"` → `foda ∈ {"O", "A"}`.
- **Ítems 8 al 14**: `herramienta = "Cadena de Valor"` → `analisis = "Interno"` → `foda ∈ {"F", "D"}`.

### 2.3 Fórmulas Exactas del Motor Determinista (Fase 3)
1. Agrupar factores por categoría FODA: `F`, `O`, `D`, `A`.
2. Contar únicamente factores con `impacto == "Alto"` por cada categoría: `altos_F`, `altos_O`, `altos_D`, `altos_A`.
3. Calcular puntajes de los 4 cuadrantes:
   - `FO` (MAX-MAX): `altos_F + altos_O` (válido solo si `len(F) > 0` y `len(O) > 0`)
   - `FA` (MAX-MIN): `altos_F + altos_A` (válido solo si `len(F) > 0` y `len(A) > 0`)
   - `DO` (MIN-MAX): `altos_D + altos_O` (válido solo si `len(D) > 0` y `len(O) > 0`)
   - `DA` (MIN-MIN): `altos_D + altos_A` (válido solo si `len(D) > 0` y `len(A) > 0`)
4. Seleccionar el cuadrante válido con mayor puntaje. En caso de empate exacto, desempatar en el orden estricto:
   `FA > FO > DO > DA`.
5. **Filtrado estricto**: únicamente los factores con `impacto == "Alto"` pertenecientes a los dos ejes del cuadrante ganador pasan a la Fase 4 (generación de estrategias y Canvas). Los factores con impacto `"Medio"` o `"Bajo"` se excluyen del cruce estratégico.

### 2.4 Salidas Estructuradas de Gemini
- Usar exclusivamente el SDK oficial `google-genai`.
- `gemini-2.5-flash` para extracción rápida de los 14 factores (Fase 2).
- `gemini-2.5-pro` para síntesis estratégica y Business Model Canvas (Fase 4).
- Configurar siempre `response_mime_type="application/json"` y `response_schema` con modelos Pydantic v2.

## 3. Estándares Técnicos
- **Backend**: Python 3.12, FastAPI, SQLAlchemy 2.0 asíncrono (`aiosqlite` / PostgreSQL-ready), Pydantic v2, `openpyxl`, `python-docx`, `pytest`, `ruff`.
- **Frontend**: Next.js 15 (App Router), React 19, TypeScript estricto, Tailwind CSS, Lucide Icons.
- **Exportación Excel**: Las fórmulas (`=IF(...)`, `=COUNTIF(...)`, `=SUM(...)`) deben escribirse en sintaxis inglesa estándar de OpenXML (`openpyxl`), nunca valores hardcodeados en las celdas resumen.

## 4. Verificación Obligatoria antes de Entregar Cambios
1. Backend: `pytest` en `backend/` y `ruff check .`.
2. Frontend: `npm run lint` y `npm run build` en `frontend/`.
