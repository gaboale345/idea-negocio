---
name: strategic-canvas-generator
description: Ejecuta el pipeline completo de diagnóstico estratégico (PESTA, 5 Fuerzas de Porter, Cadena de Valor -> Motor Determinista FODA -> Estrategias Cruzadas -> Business Model Canvas -> Exportación Excel/Word) desde CLI o API REST de StratCanvas AI.
---

# Skill: Strategic Canvas Generator (FODA -> Business Model Canvas)

## Propósito
Esta skill documenta cómo ejecutar de punta a punta el flujo metodológico de **StratCanvas AI** para cualquier tema o idea de negocio (por ejemplo, *Delivery Catering para Eventos de Comida Tradicional Camba*), garantizando trazabilidad matemática y exportación nativa a `.xlsx` y `.docx`.

## Prerrequisitos
1. Variable de entorno `GEMINI_API_KEY` configurada en `.env` (o en el entorno del shell).
2. Dependencias del backend instaladas (`pip install -r backend/requirements.txt`).
3. Para uso por API: servidor FastAPI activo en `http://localhost:8000`.

## Reglas Metodológicas Aplicadas Automáticamente
1. **Fase 2 (Extracción - `gemini-2.5-flash`)**: Genera 14 factores exactos:
   - 1–3: `PESTA` (`Externo`, `O`/`A`)
   - 4–7: `5 F. Porter` (`Externo`, `O`/`A`)
   - 8–14: `Cadena de Valor` (`Interno`, `F`/`D`)
2. **Fase 3 (Motor Determinista - Python puro en `strategy_engine.py`)**:
   - Cuenta factores `Alto` por categoría (`F`, `O`, `D`, `A`).
   - Evalúa `FO = altos_F + altos_O`, `FA = altos_F + altos_A`, `DO = altos_D + altos_O`, `DA = altos_D + altos_A` verificando existencia en ambos ejes.
   - Selecciona el cuadrante ganador (desempate: `FA > FO > DO > DA`).
   - Filtra estrictamente **solo** los factores con `impacto == "Alto"` de los dos ejes ganadores.
3. **Fase 4 (Síntesis - `gemini-2.5-pro`)**:
   - Recibe únicamente los factores filtrados de impacto Alto.
   - Genera 3–4 estrategias cruzadas y el Business Model Canvas de 9 bloques con trazabilidad.

## Instrucciones de Ejecución

### Opción A: Ejecución desde CLI (Pipeline Completo + Exportación)
Ejecuta el pipeline completo y genera automáticamente los reportes `.xlsx` y `.docx`:

```bash
cd backend
python -m cli \
  --tema "Delivery Catering para Eventos de Comida Tradicional Camba en Santa Cruz, Bolivia" \
  --contexto "Bodas y graduaciones; packs desayuno (cuñapé, pan de arroz, empanada de queso, café, té Windsor) y almuerzo-bufet (majadito, keperí, lechón, lengua picante, pastas, somó, chicha, mocochinchi); camioneta y furgón isotérmico; SENASAG y Alcaldía." \
  --output-dir ./exports
```

Opciones del CLI:
- `--tema` (obligatorio): Idea o rubro de negocio a diagnosticar.
- `--contexto` (opcional): Información interna, ventajas, ubicación o capital disponible.
- `--output-dir` (opcional, default `./exports`): Carpeta de salida para `reporte_estrategico.xlsx`, `reporte_estrategico.docx` y `resultado.json`.
- `--use-demo` (flag opcional): Ejecuta el motor determinista y exportadores sobre el caso semilla del proyecto sin consumir cuota de Gemini.

### Opción B: Ejecución vía API REST (Paso a Paso con Edición Interactiva)

1. **Crear diagnóstico inicial de 14 factores (Fase 1 y 2):**
```bash
curl -X POST http://localhost:8000/api/projects/diagnose \
  -H "Content-Type: application/json" \
  -d '{
    "tema_negocio": "Delivery Catering para Eventos de Comida Tradicional Camba",
    "contexto_adicional": "Operación en Santa Cruz enfocada en bodas y graduaciones con furgón isotérmico y registro SENASAG."
  }'
```

2. **(Opcional) Ajustar impactos o letras FODA y previsualizar el motor determinista (Fase 3):**
```bash
curl -X PUT http://localhost:8000/api/projects/{PROJECT_ID}/factors \
  -H "Content-Type: application/json" \
  -d '{ "factores": [ ... ] }'
```

3. **Generar estrategias cruzadas y Business Model Canvas (Fase 3 + Fase 4):**
```bash
curl -X POST http://localhost:8000/api/projects/{PROJECT_ID}/generate-strategy
```

4. **Descargar reportes nativos:**
```bash
# Excel (.xlsx con fórmulas COUNTIF, SUM, IF y 2 gráficos de barras)
curl -o stratcanvas.xlsx http://localhost:8000/api/projects/{PROJECT_ID}/export/excel

# Word (.docx ejecutivo)
curl -o stratcanvas.docx http://localhost:8000/api/projects/{PROJECT_ID}/export/word
```

## Validación de Integridad
Para verificar que el motor determinista y los exportadores cumplen todas las reglas de negocio:
```bash
cd backend
pytest -v
```
