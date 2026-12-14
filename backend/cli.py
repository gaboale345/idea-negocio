from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from exporters.excel_exporter import generate_excel_report
from exporters.word_exporter import generate_word_report
from schemas.diagnostic import BusinessModelCanvas, FactorItem, StrategyItem
from services.gemini_service import GeminiService
from services.seed_data import build_camba_catering_seed_project
from services.strategy_engine import evaluate_strategic_quadrant


async def run_pipeline(
    tema: str | None,
    contexto: str,
    output_dir: Path,
    use_demo: bool,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    if use_demo:
        seed = build_camba_catering_seed_project()
        tema_final = tema or seed["tema_negocio"]
        contexto_final = contexto or seed["contexto_adicional"]
        factores = [FactorItem.model_validate(f) for f in seed["factores_json"]]
        decision = evaluate_strategic_quadrant(factores)
        estrategias = [StrategyItem.model_validate(s) for s in seed["estrategias_json"]]
        canvas = BusinessModelCanvas.model_validate(seed["canvas_json"])
    else:
        if not tema:
            raise SystemExit("Error: debes indicar --tema o usar --use-demo.")
        tema_final = tema
        contexto_final = contexto
        gemini = GeminiService()
        print("[1/4] Generando diagnóstico de 14 factores con Gemini Flash...")
        factores = await gemini.generate_diagnostic_factors(tema_final, contexto_final)
        print("[2/4] Ejecutando motor determinista FODA en Python puro...")
        decision = evaluate_strategic_quadrant(factores)
        print(
            f"      -> Cuadrante ganador: {decision.cuadrante_ganador} ({decision.etiqueta_ganadora}) "
            f"con {decision.puntaje_ganador} puntos ({len(decision.factores_filtrados_alto)} factores Alto)."
        )
        print("[3/4] Formulando estrategias y Business Model Canvas con Gemini Pro...")
        ai_result = await gemini.generate_strategies_and_canvas(
            tema_negocio=tema_final,
            contexto_adicional=contexto_final,
            decision=decision,
        )
        estrategias = ai_result.estrategias
        canvas = ai_result.canvas

    print("[4/4] Exportando Excel (.xlsx), Word (.docx) y JSON...")
    xlsx_bytes = generate_excel_report(
        tema_negocio=tema_final,
        contexto_adicional=contexto_final,
        factores=factores,
        decision=decision,
        estrategias=estrategias,
        canvas=canvas,
    )
    docx_bytes = generate_word_report(
        tema_negocio=tema_final,
        contexto_adicional=contexto_final,
        factores=factores,
        decision=decision,
        estrategias=estrategias,
        canvas=canvas,
    )

    xlsx_path = output_dir / "reporte_estrategico.xlsx"
    docx_path = output_dir / "reporte_estrategico.docx"
    json_path = output_dir / "resultado.json"

    xlsx_path.write_bytes(xlsx_bytes)
    docx_path.write_bytes(docx_bytes)
    json_path.write_text(
        json.dumps(
            {
                "tema_negocio": tema_final,
                "contexto_adicional": contexto_final,
                "factores": [f.model_dump() for f in factores],
                "decision": decision.model_dump(),
                "estrategias": [s.model_dump() for s in estrategias],
                "canvas": canvas.model_dump(),
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"Listo. Archivos generados en: {output_dir.resolve()}")
    print(f" - {xlsx_path.name}")
    print(f" - {docx_path.name}")
    print(f" - {json_path.name}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="StratCanvas AI CLI — Pipeline FODA determinista -> Business Model Canvas"
    )
    parser.add_argument("--tema", type=str, default=None, help="Tema o idea de negocio a analizar")
    parser.add_argument(
        "--contexto", type=str, default="", help="Contexto adicional interno o de mercado"
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("./exports"),
        help="Directorio de salida para .xlsx, .docx y .json",
    )
    parser.add_argument(
        "--use-demo",
        action="store_true",
        help="Ejecuta el pipeline con el caso semilla del proyecto (Delivery Catering Comida Tradicional Camba)",
    )
    args = parser.parse_args()
    asyncio.run(run_pipeline(args.tema, args.contexto, args.output_dir, args.use_demo))


if __name__ == "__main__":
    main()
