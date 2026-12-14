# StratCanvas AI

**StratCanvas AI** es una aplicación web full-stack de diagnóstico estratégico y generación automatizada de **Modelos de Negocio (Business Model Canvas)** a partir de cualquier tema, rubro o idea empresarial.

Incluye precargado en base de datos el diagnóstico completo basado en el mapa mental del proyecto (`foto/Gemini_Generated_Image_ulzywuulzywuulzy.jpeg`): **Delivery Catering para Eventos de Comida Tradicional Camba (Santa Cruz, Bolivia)**, listo para explorar, editar, recalcular y exportar a **Excel (`.xlsx`)** y **Word (`.docx`)**.

---

## Arquitectura y Flujo Metodológico

1. **Fase 1 — Entrada de Datos**: El usuario ingresa `tema_negocio` y `contexto_adicional` (o carga el caso base de la foto).
2. **Fase 2 — Diagnóstico de 14 Factores (`gemini-2.5-flash` con Structured Outputs)**:
   - Ítems **1–3**: `PESTA` (`Externo`, `O` o `A`)
   - Ítems **4–7**: `5 F. Porter` (`Externo`, `O` o `A`)
   - Ítems **8–14**: `Cadena de Valor` (`Interno`, `F` o `D`)
   - **Edición Interactiva**: Tabla en vivo para modificar `Impacto`, `FODA`, textos o agregar/eliminar factores antes de avanzar.
3. **Fase 3 — Motor Determinista de Priorización (`backend/services/strategy_engine.py`, Python puro)**:
   - Agrupa en `F`, `O`, `D`, `A` y cuenta factores de impacto **`Alto`**.
   - Calcula puntajes `FO` (MAX-MAX), `FA` (MAX-MIN), `DO` (MIN-MAX) y `DA` (MIN-MIN) verificando existencia en ambos ejes.
   - Selecciona automáticamente el cuadrante ganador (desempate estricto: `FA > FO > DO > DA`).
   - **Filtrado estricto**: envía a la Fase 4 **únicamente** los factores de impacto `Alto` del cuadrante ganador (descartando `Medio` y `Bajo`).
4. **Fase 4 — Estrategias Cruzadas y Business Model Canvas (`gemini-2.5-pro` con Structured Outputs)**:
   - Formula 3–4 estrategias cruzadas con trazabilidad a los ítems `Alto`.
   - Construye el **Business Model Canvas** de 9 bloques con 3–5 puntos accionables y etiquetas de trazabilidad por bloque.
5. **Exportación Nativa**:
   - **Excel (`.xlsx` con `openpyxl`)**: 4 pestañas, validación de datos, fórmulas dinámicas `=IF(...)`, `=COUNTIF(...)`, `=COUNTIFS(...)`, `=SUM(...)` y 2 gráficos de barras nativos (`BarChart`).
   - **Word (`.docx` con `python-docx`)**: Documento ejecutivo con encabezado/portada, metodología, tabla de 14 factores, motor determinista, estrategias cruzadas y tabla completa del Canvas.

---

## Estructura del Proyecto

```text
.
├── AGENTS.md
├── .cursorrules
├── .env.example
├── docker-compose.yml
├── README.md
├── foto/
│   └── Gemini_Generated_Image_ulzywuulzywuulzy.jpeg
├── .github/
│   ├── skills/
│   │   └── strategic-canvas-generator/
│   │       └── SKILL.md
│   └── workflows/
│       └── ci.yml
├── backend/
│   ├── Dockerfile
│   ├── alembic.ini
│   ├── alembic/
│   ├── cli.py
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── exporters/
│   │   ├── excel_exporter.py
│   │   └── word_exporter.py
│   ├── models/
│   │   └── project.py
│   ├── routers/
│   │   └── projects.py
│   ├── schemas/
│   │   └── diagnostic.py
│   ├── services/
│   │   ├── gemini_service.py
│   │   ├── seed_data.py
│   │   └── strategy_engine.py
│   └── tests/
│       ├── test_api.py
│       ├── test_exporters.py
│       └── test_strategy_engine.py
└── frontend/
    ├── Dockerfile
    ├── next.config.ts
    ├── package.json
    ├── public/
    │   └── business-mindmap.jpeg
    └── src/
        ├── app/
        │   ├── globals.css
        │   ├── layout.tsx
        │   └── page.tsx
        ├── components/
        │   ├── BusinessCanvasTab.tsx
        │   ├── DiagnosticFormTab.tsx
        │   ├── FactorsTableTab.tsx
        │   ├── Sidebar.tsx
        │   ├── StratCanvasApp.tsx
        │   └── SwotDecisionTab.tsx
        ├── lib/
        │   ├── api.ts
        │   └── utils.ts
        └── types/
            └── stratcanvas.ts
```

---

## Configuración de `GEMINI_API_KEY`

1. Obtén tu clave en Google AI Studio: https://aistudio.google.com/apikey
2. Copia el archivo de ejemplo y agrega tu clave en la raíz del proyecto:

```bash
# Windows (PowerShell)
Copy-Item .env.example .env

# macOS / Linux
cp .env.example .env
```

3. Edita `.env` y coloca tu clave real:

```env
GEMINI_API_KEY=AIzaSy...tu_clave_real...
```

> **Nota:** Incluso antes de configurar `GEMINI_API_KEY`, la aplicación inicia con el proyecto completo de **Delivery Catering para Eventos de Comida Tradicional Camba** precargado en SQLite, permitiéndote probar la edición de factores, el motor determinista FODA y las descargas nativas de Excel y Word de inmediato.

---

## Ejecución Local (Desarrollo)

### 1. Backend (FastAPI + SQLite)

```powershell
# Windows (PowerShell)
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

```bash
# macOS / Linux
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

- API disponible en: `http://localhost:8000`
- Documentación interactiva Swagger UI: `http://localhost:8000/docs`

### 2. Frontend (Next.js 15 + React 19)

En una segunda terminal:

```bash
cd frontend
npm install
npm run dev
```

- Aplicación web disponible en: `http://localhost:3000`

---

## Ejecución con Docker (Un Solo Comando)

Asegúrate de tener `.env` configurado en la raíz (con `GEMINI_API_KEY`) y ejecuta:

```bash
docker compose up --build
```

- Frontend: `http://localhost:3000`
- Backend FastAPI: `http://localhost:8000/docs`

Para detener los contenedores:

```bash
docker compose down
```

---

## Ejecución desde CLI (Skill `strategic-canvas-generator`)

```bash
cd backend

# Ejecutar sobre el caso modelo de la foto (sin consumir cuota de Gemini)
python -m cli --use-demo --output-dir ./exports

# Ejecutar sobre cualquier nueva idea de negocio (requiere GEMINI_API_KEY)
python -m cli \
  --tema "Delivery Catering para Eventos de Comida Tradicional Camba en Santa Cruz, Bolivia" \
  --contexto "Bodas y graduaciones; Pack Desayuno y Pack Almuerzo-Bufet; furgón isotérmico; SENASAG y Alcaldía." \
  --output-dir ./exports
```

---

## Pruebas Unitarias y Linting

### Backend (`pytest` + `ruff`)
```bash
cd backend
pytest -v
ruff check .
```

### Frontend (`TypeScript` + `ESLint` + `Next.js Build`)
```bash
cd frontend
npm run typecheck
npm run lint
npm run build
```
