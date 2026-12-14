"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  Calculator,
  Loader2,
  Plus,
  RefreshCw,
  Save,
  Sparkles,
  Trash2,
} from "lucide-react";
import type {
  AnalisisTipo,
  FactorItem,
  FodaTipo,
  HerramientaTipo,
  ImpactoTipo,
  ProjectDetail,
} from "@/types/stratcanvas";
import { cn, FODA_STYLES, IMPACT_STYLES } from "@/lib/utils";

interface FactorsTableTabProps {
  project: ProjectDetail;
  saving: boolean;
  generating: boolean;
  onSaveFactors: (factors: FactorItem[]) => Promise<void>;
  onGenerateStrategy: (factors: FactorItem[], isDirty: boolean) => Promise<void>;
}

export function FactorsTableTab({
  project,
  saving,
  generating,
  onSaveFactors,
  onGenerateStrategy,
}: FactorsTableTabProps) {
  const [draft, setDraft] = useState<FactorItem[]>(project.factores);
  const [isDirty, setIsDirty] = useState(false);

  useEffect(() => {
    setDraft(project.factores);
    setIsDirty(false);
  }, [project.id, project.factores]);

  const highCounts = useMemo(() => {
    const counts: Record<FodaTipo, number> = { F: 0, O: 0, D: 0, A: 0 };
    const totals: Record<FodaTipo, number> = { F: 0, O: 0, D: 0, A: 0 };
    for (const item of draft) {
      totals[item.foda] += 1;
      if (item.impacto === "Alto") {
        counts[item.foda] += 1;
      }
    }
    return { counts, totals };
  }, [draft]);

  const updateRow = <K extends keyof FactorItem>(
    index: number,
    field: K,
    value: FactorItem[K]
  ) => {
    setDraft((prev) => {
      const next = [...prev];
      const updated = { ...next[index], [field]: value };

      // Sincronía semántica conveniente al cambiar FODA o Herramienta
      if (field === "foda") {
        const fodaVal = value as FodaTipo;
        updated.analisis = fodaVal === "F" || fodaVal === "D" ? "Interno" : "Externo";
      } else if (field === "analisis") {
        const analVal = value as AnalisisTipo;
        if (analVal === "Interno" && (updated.foda === "O" || updated.foda === "A")) {
          updated.foda = "F";
        } else if (analVal === "Externo" && (updated.foda === "F" || updated.foda === "D")) {
          updated.foda = "O";
        }
      }
      next[index] = updated;
      return next;
    });
    setIsDirty(true);
  };

  const addFactor = () => {
    const nextNum = draft.length + 1;
    setDraft((prev) => [
      ...prev,
      {
        numero: nextNum,
        descripcion: "Nuevo factor estratégico (edita esta descripción)",
        analisis: "Interno",
        impacto: "Alto",
        herramienta: "Cadena de Valor",
        foda: "F",
        justificacion: "Indica brevemente el sustento de este impacto y clasificación.",
      },
    ]);
    setIsDirty(true);
  };

  const removeFactor = (index: number) => {
    if (draft.length <= 2) return;
    setDraft((prev) =>
      prev
        .filter((_, idx) => idx !== index)
        .map((item, idx) => ({ ...item, numero: idx + 1 }))
    );
    setIsDirty(true);
  };

  return (
    <div className="space-y-5">
      {/* Header + Action Controls */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xs font-semibold uppercase tracking-wider text-blue-600">
                Fase 2 — Matriz Interactiva de Factores
              </span>
              {isDirty && (
                <span className="rounded-full bg-amber-100 text-amber-800 border border-amber-200 px-2.5 py-0.5 text-[11px] font-semibold">
                  Cambios sin guardar
                </span>
              )}
            </div>
            <h2 className="mt-1 text-xl font-bold text-slate-900">
              {project.tema_negocio}
            </h2>
            <p className="mt-0.5 text-xs text-slate-500">
              Ajusta el nivel de impacto (Alto/Medio/Bajo), la letra FODA, el texto o
              agrega/elimina factores antes de ejecutar el motor determinista y generar el
              Canvas.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              onClick={addFactor}
              disabled={saving || generating}
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-300 bg-white hover:bg-slate-50 px-3.5 py-2 text-xs font-semibold text-slate-700 transition-colors"
            >
              <Plus className="h-3.5 w-3.5" />
              Agregar Factor
            </button>

            <button
              type="button"
              onClick={() => onSaveFactors(draft)}
              disabled={saving || generating}
              className="inline-flex items-center gap-1.5 rounded-xl border border-blue-200 bg-blue-50 hover:bg-blue-100 px-3.5 py-2 text-xs font-semibold text-blue-800 transition-colors"
            >
              {saving ? (
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
              ) : (
                <Save className="h-3.5 w-3.5" />
              )}
              Guardar y Recalcular Motor
            </button>

            <button
              type="button"
              onClick={() => onGenerateStrategy(draft, isDirty)}
              disabled={saving || generating}
              className="inline-flex items-center gap-2 rounded-xl bg-slate-900 hover:bg-slate-800 disabled:opacity-50 px-4 py-2 text-xs font-semibold text-white transition-colors shadow-sm"
            >
              {generating ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Formulando Estrategias y Canvas...
                </>
              ) : (
                <>
                  <Sparkles className="h-4 w-4 text-amber-300" />
                  Calcular Estrategias y Modelo de Negocio
                </>
              )}
            </button>
          </div>
        </div>

        {/* Live FODA Alto Counters Bar */}
        <div className="mt-4 pt-4 border-t border-slate-100 grid grid-cols-2 sm:grid-cols-5 gap-3">
          {(["F", "O", "D", "A"] as FodaTipo[]).map((letter) => (
            <div
              key={letter}
              className={cn(
                "rounded-xl border px-3 py-2 flex items-center justify-between",
                FODA_STYLES[letter].bgSoft,
                FODA_STYLES[letter].border
              )}
            >
              <div>
                <p className={cn("text-[11px] font-bold uppercase", FODA_STYLES[letter].text)}>
                  {FODA_STYLES[letter].label} ({letter})
                </p>
                <p className="text-[11px] text-slate-600">
                  Total: {highCounts.totals[letter]}
                </p>
              </div>
              <div className="text-right">
                <span className={cn("text-lg font-extrabold", FODA_STYLES[letter].text)}>
                  {highCounts.counts[letter]}
                </span>
                <p className="text-[10px] font-semibold text-slate-500">Alto</p>
              </div>
            </div>
          ))}

          <div className="col-span-2 sm:col-span-1 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 flex items-center justify-between">
            <div>
              <p className="text-[11px] font-bold uppercase text-slate-700 flex items-center gap-1">
                <Calculator className="h-3 w-3" />
                Ganador Actual
              </p>
              <p className="text-[11px] text-slate-500">
                {isDirty ? "Guarda para actualizar" : "Motor Python"}
              </p>
            </div>
            <div className="text-right">
              <span className="text-lg font-extrabold text-slate-900">
                {project.decision?.cuadrante_ganador ?? "—"}
              </span>
              <p className="text-[10px] font-semibold text-slate-500">
                {project.decision ? `${project.decision.puntaje_ganador} pts` : ""}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Editable Table */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse min-w-[960px]">
            <thead>
              <tr className="bg-slate-900 text-slate-100 text-[11px] uppercase tracking-wider">
                <th className="py-3 px-3 w-12 text-center">#</th>
                <th className="py-3 px-3 w-[34%]">Factor Estratégico</th>
                <th className="py-3 px-3 w-36">Herramienta</th>
                <th className="py-3 px-3 w-28">Análisis</th>
                <th className="py-3 px-3 w-28">Impacto</th>
                <th className="py-3 px-3 w-28">FODA</th>
                <th className="py-3 px-3 w-[24%]">Justificación</th>
                <th className="py-3 px-2 w-12 text-center">Acción</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-xs">
              {draft.map((factor, idx) => (
                <tr
                  key={`${factor.numero}-${idx}`}
                  className="hover:bg-slate-50/70 transition-colors align-top"
                >
                  <td className="py-3 px-3 text-center font-bold text-slate-500">
                    {idx + 1}
                  </td>

                  <td className="py-2.5 px-3">
                    <textarea
                      rows={3}
                      value={factor.descripcion}
                      onChange={(e) => updateRow(idx, "descripcion", e.target.value)}
                      className="w-full rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs text-slate-800 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/15 resize-y"
                    />
                  </td>

                  <td className="py-2.5 px-3">
                    <select
                      value={factor.herramienta}
                      onChange={(e) =>
                        updateRow(idx, "herramienta", e.target.value as HerramientaTipo)
                      }
                      className="w-full rounded-lg border border-slate-200 bg-white px-2 py-1.5 text-xs font-medium text-slate-700 focus:border-blue-500 focus:outline-none"
                    >
                      <option value="PESTA">PESTA</option>
                      <option value="5 F. Porter">5 F. Porter</option>
                      <option value="Cadena de Valor">Cadena de Valor</option>
                    </select>
                  </td>

                  <td className="py-2.5 px-3">
                    <select
                      value={factor.analisis}
                      onChange={(e) =>
                        updateRow(idx, "analisis", e.target.value as AnalisisTipo)
                      }
                      className="w-full rounded-lg border border-slate-200 bg-white px-2 py-1.5 text-xs font-medium text-slate-700 focus:border-blue-500 focus:outline-none"
                    >
                      <option value="Externo">Externo</option>
                      <option value="Interno">Interno</option>
                    </select>
                  </td>

                  <td className="py-2.5 px-3">
                    <select
                      value={factor.impacto}
                      onChange={(e) =>
                        updateRow(idx, "impacto", e.target.value as ImpactoTipo)
                      }
                      className={cn(
                        "w-full rounded-lg border px-2 py-1.5 text-xs focus:outline-none",
                        IMPACT_STYLES[factor.impacto]
                      )}
                    >
                      <option value="Alto">Alto</option>
                      <option value="Medio">Medio</option>
                      <option value="Bajo">Bajo</option>
                    </select>
                  </td>

                  <td className="py-2.5 px-3">
                    <select
                      value={factor.foda}
                      onChange={(e) =>
                        updateRow(idx, "foda", e.target.value as FodaTipo)
                      }
                      className={cn(
                        "w-full rounded-lg border px-2 py-1.5 text-xs font-bold focus:outline-none",
                        FODA_STYLES[factor.foda].badge
                      )}
                    >
                      <option value="F">F — Fortaleza</option>
                      <option value="O">O — Oportunidad</option>
                      <option value="D">D — Debilidad</option>
                      <option value="A">A — Amenaza</option>
                    </select>
                  </td>

                  <td className="py-2.5 px-3">
                    <textarea
                      rows={3}
                      value={factor.justificacion}
                      onChange={(e) => updateRow(idx, "justificacion", e.target.value)}
                      className="w-full rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs text-slate-600 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/15 resize-y"
                    />
                  </td>

                  <td className="py-2.5 px-2 text-center">
                    <button
                      type="button"
                      title="Eliminar factor"
                      disabled={draft.length <= 2}
                      onClick={() => removeFactor(idx)}
                      className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 disabled:opacity-30 transition-colors"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="bg-slate-50 px-5 py-3 border-t border-slate-200 flex flex-wrap items-center justify-between gap-3 text-xs text-slate-600">
          <div className="flex items-center gap-2">
            <RefreshCw className="h-3.5 w-3.5 text-slate-400" />
            <span>
              Total: <strong>{draft.length} factores</strong> • Impacto Alto:{" "}
              <strong>{draft.filter((f) => f.impacto === "Alto").length}</strong> (solo los
              factores <strong>Alto</strong> del cuadrante ganador entran al cruce estratégico).
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
