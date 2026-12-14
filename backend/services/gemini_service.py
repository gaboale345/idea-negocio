from __future__ import annotations

import asyncio
import json

from google import genai
from google.genai import types

from config import settings
from schemas.diagnostic import (
    DecisionEngineResult,
    DiagnosticFactorsResponse,
    FactorItem,
    StrategyCanvasResponse,
)


class GeminiServiceError(RuntimeError):
    """Error controlado en llamadas a la API de Google Gemini."""


class GeminiService:
    """Servicio de IA estructurada usando el SDK oficial google-genai."""

    def __init__(self, api_key: str | None = None) -> None:
        self._api_key = (api_key if api_key is not None else settings.gemini_api_key).strip()

    def _get_client(self) -> genai.Client:
        if not self._api_key:
            raise GeminiServiceError(
                "No se encontró GEMINI_API_KEY configurada. Define GEMINI_API_KEY en tu archivo .env "
                "para generar diagnósticos con Google Gemini, o explora el proyecto precargado de "
                "Delivery Catering Comida Tradicional Camba."
            )
        return genai.Client(api_key=self._api_key)

    @staticmethod
    def _enforce_factor_structure(factors: list[FactorItem]) -> list[FactorItem]:
        """Garantiza invariantes estrictos de los 14 ítems (herramienta, análisis y letra FODA)."""
        if len(factors) != 14:
            raise GeminiServiceError(
                f"Gemini devolvió {len(factors)} factores en lugar de exactamente 14."
            )

        normalized: list[FactorItem] = []
        for idx, factor in enumerate(factors, start=1):
            if 1 <= idx <= 3:
                herramienta = "PESTA"
                analisis = "Externo"
                foda = factor.foda if factor.foda in ("O", "A") else "O"
            elif 4 <= idx <= 7:
                herramienta = "5 F. Porter"
                analisis = "Externo"
                foda = factor.foda if factor.foda in ("O", "A") else "A"
            else:
                herramienta = "Cadena de Valor"
                analisis = "Interno"
                foda = factor.foda if factor.foda in ("F", "D") else "F"

            normalized.append(
                FactorItem(
                    numero=idx,
                    descripcion=factor.descripcion.strip(),
                    analisis=analisis,  # type: ignore[arg-type]
                    impacto=factor.impacto,
                    herramienta=herramienta,  # type: ignore[arg-type]
                    foda=foda,  # type: ignore[arg-type]
                    justificacion=factor.justificacion.strip(),
                )
            )
        return normalized

    async def generate_diagnostic_factors(
        self, tema_negocio: str, contexto_adicional: str = ""
    ) -> list[FactorItem]:
        """Fase 2: Genera exactamente 14 factores con gemini-2.5-flash y Structured Outputs."""
        client = self._get_client()

        contexto_block = (
            f"\nContexto adicional proporcionado por el usuario:\n{contexto_adicional.strip()}\n"
            if contexto_adicional.strip()
            else "\nContexto adicional: No especificado (asume condiciones realistas del sector).\n"
        )

        prompt = f"""
Actúa como un Consultor Senior de Estrategia Empresarial. Analiza el siguiente tema de negocio y genera un diagnóstico estratégico riguroso en español con EXACTAMENTE 14 factores concretos, realistas y basados en dinámicas reales del sector.

Tema de negocio: {tema_negocio.strip()}
{contexto_block}

REGLAS OBLIGATORIAS DE DISTRIBUCIÓN EXACTA (14 ítems numerados del 1 al 14):
- Ítems 1, 2 y 3:
  * herramienta = "PESTA"
  * analisis = "Externo"
  * foda = SOLO puede ser "O" (Oportunidad) o "A" (Amenaza)
  * Cubre variables macroeconómicas, regulatorias/legales, socioculturales, tecnológicas o ambientales relevantes.
- Ítems 4, 5, 6 y 7:
  * herramienta = "5 F. Porter"
  * analisis = "Externo"
  * foda = SOLO puede ser "O" (Oportunidad) o "A" (Amenaza)
  * Cubre rivalidad competitiva, poder de clientes, poder de proveedores, amenaza de sustitutos o nuevos entrantes.
- Ítems 8, 9, 10, 11, 12, 13 y 14:
  * herramienta = "Cadena de Valor"
  * analisis = "Interno"
  * foda = SOLO puede ser "F" (Fortaleza) o "D" (Debilidad)
  * Cubre logística interna/externa, operaciones, producto/portafolio, marketing/ventas, servicio postventa, infraestructura, talento, compras o cumplimiento formal.

REGLAS DE CALIDAD:
1. Usa una mezcla realista de impactos ("Alto", "Medio", "Bajo"), asegurándote de incluir suficientes factores "Alto" tanto en ejes internos (F/D) como externos (O/A), y también factores "Medio" y "Bajo" donde corresponda.
2. Asegúrate de incluir al menos un factor de cada categoría relevante (F, O, D, A) para que la matriz FODA cruzada sea equilibrada y útil.
3. Cada descripción debe ser específica para el tema (evita frases genéricas) y cada justificación debe explicar brevemente por qué tiene ese impacto y clasificación FODA.
""".strip()

        def _invoke() -> DiagnosticFactorsResponse:
            response = client.models.generate_content(
                model=settings.gemini_flash_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=DiagnosticFactorsResponse,
                    temperature=0.35,
                ),
            )
            if response.parsed is not None and isinstance(
                response.parsed, DiagnosticFactorsResponse
            ):
                return response.parsed
            raw_text = response.text or ""
            return DiagnosticFactorsResponse.model_validate_json(raw_text)

        try:
            parsed = await asyncio.to_thread(_invoke)
        except GeminiServiceError:
            raise
        except Exception as exc:
            raise GeminiServiceError(
                f"Error al generar los 14 factores con {settings.gemini_flash_model}: {exc}"
            ) from exc

        return self._enforce_factor_structure(parsed.factores)

    async def generate_strategies_and_canvas(
        self,
        tema_negocio: str,
        contexto_adicional: str,
        decision: DecisionEngineResult,
    ) -> StrategyCanvasResponse:
        """
        Fase 4: Genera 3-4 estrategias cruzadas y el Business Model Canvas de 9 bloques
        con gemini-2.5-pro, recibiendo ÚNICAMENTE los factores de impacto Alto filtrados
        en la Fase 3 por el motor determinista.
        """
        if not decision.factores_filtrados_alto:
            raise GeminiServiceError(
                f"El cuadrante ganador {decision.cuadrante_ganador} no tiene factores con impacto 'Alto'. "
                "Ajusta el impacto de al menos un factor interno y uno externo a 'Alto' antes de generar estrategias."
            )

        client = self._get_client()

        filtered_payload = [
            {
                "numero": f.numero,
                "foda": f.foda,
                "herramienta": f.herramienta,
                "descripcion": f.descripcion,
                "justificacion": f.justificacion,
            }
            for f in decision.factores_filtrados_alto
        ]
        valid_numbers = [f.numero for f in decision.factores_filtrados_alto]

        contexto_block = (
            f"\nContexto adicional del negocio:\n{contexto_adicional.strip()}\n"
            if contexto_adicional.strip()
            else ""
        )

        prompt = f"""
Actúa como un Director de Estrategia y Especialista Certificado en Business Model Canvas (Alexander Osterwalder).

Tema de negocio: {tema_negocio.strip()}
{contexto_block}
RESULTADO DEL MOTOR DETERMINISTA (NO MODIFICAR):
- Cuadrante ganador: {decision.cuadrante_ganador} ({decision.etiqueta_ganadora})
- Ejes del cuadrante ganador: {decision.ejes_ganadores[0]} × {decision.ejes_ganadores[1]}
- Puntaje matemático: {decision.puntaje_ganador} puntos (factores de impacto Alto)

ÚNICOS FACTORES AUTORIZADOS PARA EL CRUCE ESTRATÉGICO (Impacto = Alto exclusivamente):
{json.dumps(filtered_payload, ensure_ascii=False, indent=2)}

TAREA 1 — ESTRATEGIAS PRIORITARIAS (3 a 4 estrategias):
- Formula entre 3 y 4 estrategias específicas del cuadrante {decision.cuadrante_ganador}.
- Usa códigos secuenciales: "{decision.cuadrante_ganador}1", "{decision.cuadrante_ganador}2", "{decision.cuadrante_ganador}3" (y opcionalmente "{decision.cuadrante_ganador}4").
- En `factores_cruzados`, incluye ÚNICAMENTE números pertenecientes a esta lista autorizada: {valid_numbers}, combinando al menos un factor de {decision.ejes_ganadores[0]} y uno de {decision.ejes_ganadores[1]} cuando ambos existan en la lista.
- `accion_concreta` debe explicar el plan práctico, medible y ejecutable en español.

TAREA 2 — BUSINESS MODEL CANVAS COMPLETO (9 BLOQUES):
Traduce el 100 % de las estrategias anteriores a los 9 bloques obligatorios:
1. segmentos_clientes
2. propuesta_valor
3. canales
4. relacion_clientes
5. fuentes_ingresos
6. recursos_clave
7. actividades_clave
8. socios_clave
9. estructura_costos

REGLAS DEL CANVAS:
- Cada bloque debe tener entre 3 y 5 puntos (`CanvasItem`).
- Cada punto debe ser concreto, operativo y 100 % coherente con el negocio y las estrategias generadas.
- En `trazabilidad`, incluye las etiquetas exactas de la(s) estrategia(s) y factor(es) FODA que respaldan ese punto, por ejemplo: ["{decision.cuadrante_ganador}1", "{decision.ejes_ganadores[0]}#{valid_numbers[0]}"].
""".strip()

        def _invoke() -> StrategyCanvasResponse:
            response = client.models.generate_content(
                model=settings.gemini_pro_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=StrategyCanvasResponse,
                    temperature=0.35,
                ),
            )
            if response.parsed is not None and isinstance(response.parsed, StrategyCanvasResponse):
                return response.parsed
            raw_text = response.text or ""
            return StrategyCanvasResponse.model_validate_json(raw_text)

        try:
            parsed = await asyncio.to_thread(_invoke)
        except GeminiServiceError:
            raise
        except Exception as exc:
            raise GeminiServiceError(
                f"Error al generar estrategias y Canvas con {settings.gemini_pro_model}: {exc}"
            ) from exc

        # Garantizar que factores_cruzados solo referencie factores autorizados de impacto Alto
        allowed_set = set(valid_numbers)
        sanitized_strategies = []
        for idx, strat in enumerate(parsed.estrategias, start=1):
            clean_refs = [n for n in strat.factores_cruzados if n in allowed_set]
            if len(clean_refs) < 2 and len(valid_numbers) >= 2:
                clean_refs = valid_numbers[:2]
            elif not clean_refs:
                clean_refs = valid_numbers[:1]
            code = strat.codigo.strip() or f"{decision.cuadrante_ganador}{idx}"
            sanitized_strategies.append(
                strat.model_copy(
                    update={
                        "codigo": code,
                        "factores_cruzados": clean_refs,
                    }
                )
            )

        return StrategyCanvasResponse(estrategias=sanitized_strategies, canvas=parsed.canvas)
