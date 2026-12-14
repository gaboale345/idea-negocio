"use client";

import React from "react";
import {
  CheckCircle2,
  Clock,
  Layers,
  Plus,
  Sparkles,
  Trash2,
  Wifi,
  WifiOff,
} from "lucide-react";
import type { HealthStatus, ProjectSummary } from "@/types/stratcanvas";
import { cn, formatShortDate } from "@/lib/utils";

interface SidebarProps {
  projects: ProjectSummary[];
  activeProjectId: string | null;
  health: HealthStatus | null;
  onSelectProject: (projectId: string) => void;
  onNewProject: () => void;
  onDeleteProject: (projectId: string) => void;
}

export function Sidebar({
  projects,
  activeProjectId,
  health,
  onSelectProject,
  onNewProject,
  onDeleteProject,
}: SidebarProps) {
  return (
    <aside className="w-full lg:w-80 shrink-0 bg-slate-900 text-slate-100 flex flex-col border-b lg:border-b-0 lg:border-r border-slate-800">
      {/* Brand Header */}
      <div className="px-5 py-5 border-b border-slate-800/80">
        <div className="flex items-center gap-2.5">
          <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center shadow-sm">
            <Layers className="h-5 w-5 text-white" />
          </div>
          <div>
            <h1 className="text-base font-bold tracking-tight text-white">
              StratCanvas AI
            </h1>
            <p className="text-[11px] text-slate-400">
              Diagnóstico FODA → Modelo Canvas
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={onNewProject}
          className="mt-4 w-full inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 hover:bg-blue-500 active:bg-blue-700 px-3.5 py-2.5 text-sm font-semibold text-white transition-colors shadow-sm"
        >
          <Plus className="h-4 w-4" />
          Nuevo Diagnóstico
        </button>
      </div>

      {/* History List */}
      <div className="flex-1 overflow-y-auto px-3 py-4 space-y-1.5 max-h-64 lg:max-h-none">
        <div className="px-2 pb-1.5 flex items-center justify-between">
          <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
            Historial SQLite ({projects.length})
          </span>
        </div>

        {projects.length === 0 ? (
          <div className="rounded-lg border border-dashed border-slate-700/80 p-4 text-center text-xs text-slate-400">
            Aún no hay proyectos guardados. Crea tu primer diagnóstico estratégico.
          </div>
        ) : (
          projects.map((proj) => {
            const isActive = proj.id === activeProjectId;
            return (
              <div
                key={proj.id}
                onClick={() => onSelectProject(proj.id)}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    onSelectProject(proj.id);
                  }
                }}
                className={cn(
                  "group relative rounded-xl p-3 cursor-pointer transition-all border",
                  isActive
                    ? "bg-slate-800 border-blue-500/60 shadow-sm"
                    : "bg-transparent border-transparent hover:bg-slate-800/60 hover:border-slate-700/60"
                )}
              >
                <div className="flex items-start justify-between gap-2">
                  <p className="text-sm font-medium text-slate-100 line-clamp-2 leading-snug">
                    {proj.tema_negocio}
                  </p>
                  <button
                    type="button"
                    title="Eliminar proyecto"
                    onClick={(e) => {
                      e.stopPropagation();
                      onDeleteProject(proj.id);
                    }}
                    className="opacity-60 hover:opacity-100 p-1 rounded-md text-slate-400 hover:text-rose-400 hover:bg-slate-700/70 transition-colors shrink-0"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>

                <div className="mt-2 flex flex-wrap items-center gap-1.5">
                  {proj.is_seed && (
                    <span className="inline-flex items-center gap-1 rounded-md bg-amber-500/15 border border-amber-500/30 px-1.5 py-0.5 text-[10px] font-semibold text-amber-300">
                      <Sparkles className="h-2.5 w-2.5" />
                      Foto Proyecto
                    </span>
                  )}
                  {proj.cuadrante_ganador && (
                    <span className="inline-flex items-center rounded-md bg-blue-500/15 border border-blue-500/30 px-1.5 py-0.5 text-[10px] font-semibold text-blue-300">
                      {proj.cuadrante_ganador} • {proj.puntaje_ganador ?? 0} pts
                    </span>
                  )}
                  <span
                    className={cn(
                      "inline-flex items-center gap-1 rounded-md px-1.5 py-0.5 text-[10px] font-medium",
                      proj.status === "completed"
                        ? "bg-emerald-500/15 text-emerald-300"
                        : "bg-slate-700 text-slate-300"
                    )}
                  >
                    {proj.status === "completed" ? (
                      <>
                        <CheckCircle2 className="h-2.5 w-2.5" />
                        Canvas listo
                      </>
                    ) : (
                      <>
                        <Clock className="h-2.5 w-2.5" />
                        Diagnóstico
                      </>
                    )}
                  </span>
                </div>

                <p className="mt-1.5 text-[10px] text-slate-500">
                  {formatShortDate(proj.updated_at)} • {proj.factores_count} factores
                </p>
              </div>
            );
          })
        )}
      </div>

      {/* Footer Backend / Gemini Status */}
      <div className="px-4 py-3 border-t border-slate-800 bg-slate-950/50 text-xs">
        <div className="flex items-center justify-between">
          <span className="text-slate-400 font-medium">Motor Gemini API</span>
          {health ? (
            health.gemini_configured ? (
              <span className="inline-flex items-center gap-1 text-emerald-400 font-medium">
                <Wifi className="h-3.5 w-3.5" />
                Conectado
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 text-amber-400 font-medium">
                <WifiOff className="h-3.5 w-3.5" />
                Sin API Key
              </span>
            )
          ) : (
            <span className="text-slate-500">Verificando...</span>
          )}
        </div>
        {health && (
          <p className="mt-1 text-[10px] text-slate-500 truncate">
            {health.models.flash} + {health.models.pro}
          </p>
        )}
      </div>
    </aside>
  );
}
