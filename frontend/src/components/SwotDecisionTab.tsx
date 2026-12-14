"use client";

import React from "react";
import {
  AlertTriangle,
  ArrowRight,
  Award,
  CheckCircle2,
  Filter,
  Loader2,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import type {
  CuadranteTipo,
  FodaTipo,
  ProjectDetail,
} from "@/types/stratcanvas";
import { cn, FODA_STYLES } from "@/lib/utils";

interface SwotDecisionTabProps {
  project: ProjectDetail;
  generating: boolean;
  onGenerateStrategy: () => Promise<void>;
  onGoToCanvas: () => void;
}

const QUADRANT_ORDER: CuadranteTipo[] = ["FO", "FA", "DO", "DA"];

const QUADRANT_DESCRIPTIONS: Record<CuadranteTipo, string> = {
  FO: "Estrategia Ofensiva: usar Fortalezas para aprovechar Oportunidades",
  FA: "Estrategia Defensiva: usar Fortalezas para neutralizar Amenazas",
  DO: "Estrategia de Reorientación: superar Debilidades aprovechando Oportunidades",
  DA: "Estrategia de Supervivencia: minimizar Debilidades y evitar Amenazas",
};

export function SwotDecisionTab({
  project,
  generating,
  onGenerateStrategy,
  onGoToCanvas,
}: SwotDecisionTabProps) {
  const decision = project.decision;
  const winningAxes = new Set<FodaTipo>(decision?.ejes_ganadores ?? []);

  if (!decision) {
    return (
      <div className="bg-white rounded-2xl border border-slate-200 p-8 text-center">
        <AlertTriangle className="h-10 w-10 text-amber-500 mx-auto" />
        <h3 className="mt-3 text-lg font-bold text-slate-900">
          Motor Determinista pendiente
        </h3>
        <p className="mt-1 text-sm text-slate-600 max-w-md mx-auto">
          Asegúrate de contar con al menos un factor interno (F o D) y un factor externo (O o
          A) en la matriz de factores para calcular los cuadrantes.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Banner del Veredicto Determinista */}
      <div className="rounded-2xl bg-gradient-to-r from-slate-900 via-slate-800 to-slate-900 text-white p-6 shadow-md border border-slate-700">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div className="space-y-1.5">
            <div className="inline-flex items-center gap-2 rounded-full bg-amber-400/15 border border-amber-400/30 px-3 py-1 text-xs font-semibold text-amber-300">
              <Award className="h-3.5 w-3.5" />
              Fase 3 — Motor Determinista en Python Puro (Sin LLM)
            </div>
            <h2 className="text-2xl font-bold tracking-tight">
              Cuadrante Ganador: {decision.cuadrante_ganador} ({decision.etiqueta_ganadora}) —{" "}
              <span className="text-amber-300">{decision.puntaje_ganador} puntos</span>
            </h2>
            <p className="text-sm text-slate-300 max-w-3xl leading-relaxed">
              {decision.resumen_explicativo}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5 shrink-0">
            <button
              type="button"
              onClick={onGenerateStrategy}
              disabled={generating}
              className="inline-flex items-center gap-2 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:opacity-50 px-4 py-2.5 text-xs font-semibold text-white transition-colors"
            >
              {generating ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Generando con Gemini Pro...
                </>
              ) : (
                <>
                  <Sparkles className="h-4 w-4" />
                  {project.estrategias.length > 0
                    ? "Regenerar Estrategias y Canvas"
                    : "Generar Estrategias y Canvas"}
                </>
              )}
            </button>

            {project.canvas && (
              <button
                type="button"
                onClick={onGoToCanvas}
                className="inline-flex items-center gap-1.5 rounded-xl bg-white/10 hover:bg-white/20 border border-white/20 px-4 py-2.5 text-xs font-semibold text-white transition-colors"
              >
                Ver Lienzo Canvas
                <ArrowRight className="h-4 w-4" />
              </button>
            )}
          </div>
        </div>
      </div>

      {/* 4 Tarjetas de Puntajes Matemáticos */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {QUADRANT_ORDER.map((code) => {
          const q = decision.puntajes[code];
          const isWinner = code === decision.cuadrante_ganador;
          return (
            <div
              key={code}
              className={cn(
                "rounded-2xl border p-5 transition-all relative",
                isWinner
                  ? "bg-amber-50/80 border-amber-400 ring-2 ring-amber-300/60 shadow-md"
                  : q.valido
                  ? "bg-white border-slate-200 shadow-sm"
                  : "bg-slate-100/80 border-slate-200 opacity-70"
              )}
            >
              {isWinner && (
                <span className="absolute top-3.5 right-3.5 inline-flex items-center gap-1 rounded-full bg-amber-500 text-white px-2.5 py-0.5 text-[10px] font-bold uppercase tracking-wider shadow-sm">
                  <Award className="h-3 w-3" />
                  Ganador
                </span>
              )}

              <div className="flex items-baseline gap-2">
                <span
                  className={cn(
                    "text-2xl font-black",
                    isWinner ? "text-amber-900" : "text-slate-900"
                  )}
                >
                  {q.cuadrante}
                </span>
                <span className="text-xs font-semibold text-slate-500">
                  {q.etiqueta}
                </span>
              </div>

              <div className="mt-3 flex items-end justify-between">
                <div>
                  <p className="text-xs text-slate-600 font-medium">
                    Altos {q.eje_interno} ({q.altos_interno}) + Altos {q.eje_externo} (
                    {q.altos_externo})
                  </p>
                  <p className="text-[11px] text-slate-400 mt-0.5">
                    {q.valido
                      ? `Válido (${q.total_interno} ${q.eje_interno} y ${q.total_externo} ${q.eje_externo})`
                      : "Inválido (requiere >0 en ambos ejes)"}
                  </p>
                </div>
                <span
                  className={cn(
                    "text-3xl font-black leading-none",
                    isWinner ? "text-amber-700" : "text-slate-800"
                  )}
                >
                  {q.puntaje}
                </span>
              </div>

              <p className="mt-3 pt-3 border-t border-slate-200/70 text-[11px] text-slate-600">
                {QUADRANT_DESCRIPTIONS[code]}
              </p>
            </div>
          );
        })}
      </div>

      {/* Matriz FODA 2x2 con Resaltado del Filtro Estricto */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
          <div>
            <h3 className="text-base font-bold text-slate-900">
              Matriz FODA 2×2 y Filtro Estricto de Impacto Alto
            </h3>
            <p className="text-xs text-slate-500">
              Regla de desempate: <strong>{decision.regla_desempate}</strong>. Los factores{" "}
              <strong className="text-slate-700">Medio</strong> y{" "}
              <strong className="text-slate-700">Bajo</strong> se descartan automáticamente
              del cruce estratégico.
            </p>
          </div>
          <div className="inline-flex items-center gap-1.5 rounded-lg bg-slate-100 px-3 py-1.5 text-xs font-medium text-slate-700">
            <Filter className="h-3.5 w-3.5 text-blue-600" />
            <span>
              <strong>{decision.factores_filtrados_alto.length}</strong> factores Alto pasan
              a Fase 4 • <strong>{decision.factores_excluidos_total}</strong> excluidos
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {(["F", "O", "D", "A"] as FodaTipo[]).map((letter) => {
            const items = project.factores.filter((f) => f.foda === letter);
            const isAxisWinner = winningAxes.has(letter);
            return (
              <div
                key={letter}
                className={cn(
                  "rounded-xl border p-4",
                  isAxisWinner
                    ? cn(FODA_STYLES[letter].bgSoft, FODA_STYLES[letter].border, "ring-1 ring-inset")
                    : "bg-slate-50/70 border-slate-200"
                )}
              >
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <span
                      className={cn(
                        "inline-flex h-6 w-6 items-center justify-center rounded-md border text-xs font-extrabold",
                        FODA_STYLES[letter].badge
                      )}
                    >
                      {letter}
                    </span>
                    <h4 className="text-sm font-bold text-slate-900">
                      {FODA_STYLES[letter].label}s ({items.length})
                    </h4>
                  </div>
                  {isAxisWinner && (
                    <span className="rounded-full bg-slate-900 text-white px-2 py-0.5 text-[10px] font-semibold">
                      Eje Ganador ({decision.cuadrante_ganador})
                    </span>
                  )}
                </div>

                <ul className="space-y-2">
                  {items.length === 0 ? (
                    <li className="text-xs text-slate-400 italic">
                      Sin factores clasificados en {letter}.
                    </li>
                  ) : (
                    items.map((item) => {
                      const included = isAxisWinner && item.impacto === "Alto";
                      return (
                        <li
                          key={item.numero}
                          className={cn(
                            "rounded-lg border p-2.5 text-xs transition-all",
                            included
                              ? "bg-white border-slate-300 shadow-sm"
                              : "bg-white/50 border-slate-200/70 opacity-65"
                          )}
                        >
                          <div className="flex items-center justify-between gap-2 mb-1">
                            <span className="font-bold text-slate-700">
                              #{item.numero} • {item.herramienta}
                            </span>
                            <div className="flex items-center gap-1.5">
                              <span
                                className={cn(
                                  "rounded-md px-1.5 py-0.5 text-[10px] font-bold",
                                  item.impacto === "Alto"
                                    ? "bg-rose-100 text-rose-800"
                                    : "bg-slate-200 text-slate-600"
                                )}
                              >
                                {item.impacto}
                              </span>
                              {included ? (
                                <span className="inline-flex items-center gap-0.5 rounded-md bg-emerald-100 text-emerald-800 px-1.5 py-0.5 text-[10px] font-semibold">
                                  <CheckCircle2 className="h-2.5 w-2.5" />
                                  Incluido
                                </span>
                              ) : (
                                <span className="rounded-md bg-slate-100 text-slate-500 px-1.5 py-0.5 text-[10px]">
                                  Excluido
                                </span>
                              )}
                            </div>
                          </div>
                          <p className="text-slate-700 leading-snug">{item.descripcion}</p>
                        </li>
                      );
                    })
                  )}
                </ul>
              </div>
            );
          })}
        </div>
      </div>

      {/* Estrategias Cruzadas Generadas */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-blue-600" />
              Estrategias Cruzadas Prioritarias ({decision.cuadrante_ganador})
            </h3>
            <p className="text-xs text-slate-500">
              Formuladas exclusivamente a partir de los{" "}
              {decision.factores_filtrados_alto.length} factores de impacto Alto del cuadrante{" "}
              {decision.cuadrante_ganador}.
            </p>
          </div>
        </div>

        {project.estrategias.length === 0 ? (
          <div className="bg-white rounded-2xl border border-dashed border-slate-300 p-8 text-center">
            <p className="text-sm font-medium text-slate-700">
              Aún no se han formulado estrategias cruzadas para este diagnóstico.
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Presiona &ldquo;Generar Estrategias y Canvas&rdquo; arriba para enviar solo los
              factores Alto filtrados a Gemini 2.5 Pro.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {project.estrategias.map((strat) => (
              <div
                key={strat.codigo}
                className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 flex flex-col justify-between hover:border-blue-300 transition-colors"
              >
                <div>
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-center gap-2.5">
                      <span className="inline-flex items-center justify-center rounded-xl bg-amber-100 border border-amber-300 px-3 py-1 text-sm font-black text-amber-900">
                        {strat.codigo}
                      </span>
                      <h4 className="text-base font-bold text-slate-900 leading-snug">
                        {strat.nombre_estrategia}
                      </h4>
                    </div>
                  </div>

                  <p className="mt-3 text-sm text-slate-600 leading-relaxed">
                    {strat.accion_concreta}
                  </p>
                </div>

                <div className="mt-4 pt-3 border-t border-slate-100 flex flex-wrap items-center gap-1.5">
                  <span className="text-[11px] font-semibold text-slate-500 mr-1">
                    Factores Alto cruzados:
                  </span>
                  {strat.factores_cruzados.map((num) => {
                    const matched = project.factores.find((f) => f.numero === num);
                    const fodaKey = matched?.foda ?? "F";
                    return (
                      <span
                        key={num}
                        title={matched?.descripcion}
                        className={cn(
                          "inline-flex items-center rounded-md border px-2 py-0.5 text-[11px] font-bold",
                          FODA_STYLES[fodaKey].badge
                        )}
                      >
                        {fodaKey}#{num}
                      </span>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
