"use client";

import React, { useState } from "react";
import {
  Activity,
  Briefcase,
  Coins,
  Download,
  FileSpreadsheet,
  FileText,
  Gift,
  Handshake,
  HeartHandshake,
  Layers,
  Loader2,
  Sparkles,
  Truck,
  Users,
  Wallet,
} from "lucide-react";
import type {
  BusinessModelCanvas,
  CanvasItem,
  ProjectDetail,
} from "@/types/stratcanvas";
import { api } from "@/lib/api";
import { cn } from "@/lib/utils";

interface BusinessCanvasTabProps {
  project: ProjectDetail;
  generating: boolean;
  onGenerateStrategy: () => Promise<void>;
}

interface BlockCardProps {
  title: string;
  subtitle: string;
  icon: React.ReactNode;
  accentClass: string;
  headerBg: string;
  items: CanvasItem[];
  activeFilter: string | null;
  className?: string;
}

function CanvasBlockCard({
  title,
  subtitle,
  icon,
  accentClass,
  headerBg,
  items,
  activeFilter,
  className,
}: BlockCardProps) {
  return (
    <div
      className={cn(
        "bg-white rounded-xl border border-slate-200 shadow-sm flex flex-col overflow-hidden",
        className
      )}
    >
      <div className={cn("px-3.5 py-2.5 border-b border-slate-200/80 flex items-center gap-2", headerBg)}>
        <span className={cn("shrink-0", accentClass)}>{icon}</span>
        <div className="min-w-0">
          <h4 className="text-xs font-extrabold uppercase tracking-wide text-slate-900 truncate">
            {title}
          </h4>
          <p className="text-[10px] text-slate-500 truncate">{subtitle}</p>
        </div>
      </div>

      <ul className="p-3 space-y-2.5 flex-1 overflow-y-auto">
        {items.map((item, idx) => {
          const matchesFilter =
            !activeFilter ||
            item.trazabilidad.some((t) =>
              t.toUpperCase().includes(activeFilter.toUpperCase())
            );

          return (
            <li
              key={idx}
              className={cn(
                "rounded-lg border p-2.5 text-xs transition-all",
                matchesFilter
                  ? activeFilter
                    ? "bg-blue-50/70 border-blue-300 shadow-sm"
                    : "bg-slate-50/70 border-slate-100"
                  : "bg-slate-50/30 border-slate-100 opacity-35"
              )}
            >
              <p className="text-slate-800 leading-snug">{item.punto}</p>
              <div className="mt-1.5 flex flex-wrap gap-1">
                {item.trazabilidad.map((tag, tIdx) => (
                  <span
                    key={`${tag}-${tIdx}`}
                    className={cn(
                      "inline-flex items-center rounded px-1.5 py-0.5 text-[10px] font-bold border",
                      tag.startsWith("F#")
                        ? "bg-blue-50 text-blue-700 border-blue-200"
                        : tag.startsWith("O#")
                        ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                        : tag.startsWith("D#")
                        ? "bg-amber-50 text-amber-700 border-amber-200"
                        : tag.startsWith("A#")
                        ? "bg-rose-50 text-rose-700 border-rose-200"
                        : "bg-slate-900 text-amber-300 border-slate-800"
                    )}
                  >
                    {tag}
                  </span>
                ))}
              </div>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

export function BusinessCanvasTab({
  project,
  generating,
  onGenerateStrategy,
}: BusinessCanvasTabProps) {
  const [activeStrategyFilter, setActiveStrategyFilter] = useState<string | null>(null);
  const [downloading, setDownloading] = useState<"excel" | "word" | null>(null);

  const handleDownload = async (kind: "excel" | "word") => {
    setDownloading(kind);
    try {
      const url =
        kind === "excel"
          ? api.getExcelExportUrl(project.id)
          : api.getWordExportUrl(project.id);
      const res = await fetch(url);
      if (!res.ok) {
        throw new Error(`No se pudo descargar el archivo (${res.status})`);
      }
      const blob = await res.blob();
      const disp = res.headers.get("Content-Disposition") || "";
      const match = disp.match(/filename="([^"]+)"/);
      const filename =
        match?.[1] ||
        `stratcanvas.${kind === "excel" ? "xlsx" : "docx"}`;

      const link = document.createElement("a");
      link.href = URL.createObjectURL(blob);
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(link.href);
    } finally {
      setDownloading(null);
    }
  };

  if (!project.canvas) {
    return (
      <div className="bg-white rounded-2xl border border-dashed border-slate-300 p-10 text-center space-y-3">
        <Layers className="h-10 w-10 text-slate-400 mx-auto" />
        <h3 className="text-lg font-bold text-slate-900">
          Business Model Canvas pendiente de generación
        </h3>
        <p className="text-sm text-slate-600 max-w-lg mx-auto">
          Ejecuta el cálculo estratégico para traducir automáticamente los factores de
          impacto Alto del cuadrante ganador en los 9 bloques del Business Model Canvas.
        </p>
        <button
          type="button"
          disabled={generating}
          onClick={onGenerateStrategy}
          className="inline-flex items-center gap-2 rounded-xl bg-slate-900 hover:bg-slate-800 disabled:opacity-50 px-5 py-2.5 text-sm font-semibold text-white transition-colors"
        >
          {generating ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              Generando Canvas...
            </>
          ) : (
            <>
              <Sparkles className="h-4 w-4 text-amber-300" />
              Calcular Estrategias y Modelo de Negocio
            </>
          )}
        </button>
      </div>
    );
  }

  const canvas: BusinessModelCanvas = project.canvas;

  return (
    <div className="space-y-4">
      {/* Top Toolbar + Native Export Buttons */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-blue-600">
              Fase 4 — Lienzo Business Model Canvas (9 Bloques)
            </span>
            {project.decision && (
              <span className="rounded-full bg-amber-100 border border-amber-300 px-2.5 py-0.5 text-[11px] font-bold text-amber-900">
                Alineado a {project.decision.cuadrante_ganador} ({project.decision.etiqueta_ganadora})
              </span>
            )}
          </div>
          <h2 className="mt-0.5 text-lg font-bold text-slate-900">
            {project.tema_negocio}
          </h2>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            type="button"
            disabled={downloading !== null}
            onClick={() => handleDownload("excel")}
            className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 disabled:opacity-60 px-4 py-2.5 text-xs font-semibold text-white transition-colors shadow-sm"
          >
            {downloading === "excel" ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <FileSpreadsheet className="h-4 w-4" />
            )}
            Descargar Excel (.xlsx)
            <Download className="h-3.5 w-3.5 opacity-80" />
          </button>

          <button
            type="button"
            disabled={downloading !== null}
            onClick={() => handleDownload("word")}
            className="inline-flex items-center gap-2 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:opacity-60 px-4 py-2.5 text-xs font-semibold text-white transition-colors shadow-sm"
          >
            {downloading === "word" ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <FileText className="h-4 w-4" />
            )}
            Descargar Word (.docx)
            <Download className="h-3.5 w-3.5 opacity-80" />
          </button>
        </div>
      </div>

      {/* Strategy Traceability Filter Bar */}
      {project.estrategias.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 px-4 py-2.5 flex flex-wrap items-center gap-2 text-xs">
          <span className="font-semibold text-slate-600 mr-1">
            Resaltar trazabilidad por estrategia:
          </span>
          <button
            type="button"
            onClick={() => setActiveStrategyFilter(null)}
            className={cn(
              "rounded-full px-3 py-1 font-semibold transition-colors",
              activeStrategyFilter === null
                ? "bg-slate-900 text-white"
                : "bg-slate-100 text-slate-700 hover:bg-slate-200"
            )}
          >
            Todas
          </button>
          {project.estrategias.map((strat) => (
            <button
              key={strat.codigo}
              type="button"
              onClick={() =>
                setActiveStrategyFilter(
                  activeStrategyFilter === strat.codigo ? null : strat.codigo
                )
              }
              title={strat.nombre_estrategia}
              className={cn(
                "rounded-full px-3 py-1 font-semibold transition-colors border",
                activeStrategyFilter === strat.codigo
                  ? "bg-amber-500 text-white border-amber-600"
                  : "bg-amber-50 text-amber-900 border-amber-200 hover:bg-amber-100"
              )}
            >
              {strat.codigo}: {strat.nombre_estrategia.slice(0, 32)}
              {strat.nombre_estrategia.length > 32 ? "…" : ""}
            </button>
          ))}
        </div>
      )}

      {/* Classic Osterwalder 9-Block Grid */}
      <div className="space-y-3">
        {/* Top 5-Column Section (7 blocks) */}
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-10 gap-3 items-stretch">
          {/* 1. Socios Clave */}
          <CanvasBlockCard
            title="Socios Clave"
            subtitle="Alianzas y proveedores estratégicos"
            icon={<Handshake className="h-4 w-4" />}
            accentClass="text-purple-700"
            headerBg="bg-purple-50/80"
            items={canvas.socios_clave}
            activeFilter={activeStrategyFilter}
            className="xl:col-span-2 xl:min-h-[500px]"
          />

          {/* 2 & 3. Actividades Clave + Recursos Clave */}
          <div className="xl:col-span-2 flex flex-col gap-3">
            <CanvasBlockCard
              title="Actividades Clave"
              subtitle="Operaciones críticas"
              icon={<Activity className="h-4 w-4" />}
              accentClass="text-orange-700"
              headerBg="bg-orange-50/80"
              items={canvas.actividades_clave}
              activeFilter={activeStrategyFilter}
              className="flex-1"
            />
            <CanvasBlockCard
              title="Recursos Clave"
              subtitle="Activos físicos, humanos y legales"
              icon={<Briefcase className="h-4 w-4" />}
              accentClass="text-pink-700"
              headerBg="bg-pink-50/80"
              items={canvas.recursos_clave}
              activeFilter={activeStrategyFilter}
              className="flex-1"
            />
          </div>

          {/* 4. Propuesta de Valor (Focal Center) */}
          <CanvasBlockCard
            title="Propuesta de Valor"
            subtitle="Diferenciador central para el cliente"
            icon={<Gift className="h-4 w-4" />}
            accentClass="text-amber-700"
            headerBg="bg-amber-50"
            items={canvas.propuesta_valor}
            activeFilter={activeStrategyFilter}
            className="xl:col-span-2 xl:min-h-[500px] ring-1 ring-amber-300/80"
          />

          {/* 5 & 6. Relación con Clientes + Canales */}
          <div className="xl:col-span-2 flex flex-col gap-3">
            <CanvasBlockCard
              title="Relación con Clientes"
              subtitle="Captación, fidelización y soporte"
              icon={<HeartHandshake className="h-4 w-4" />}
              accentClass="text-indigo-700"
              headerBg="bg-indigo-50/80"
              items={canvas.relacion_clientes}
              activeFilter={activeStrategyFilter}
              className="flex-1"
            />
            <CanvasBlockCard
              title="Canales"
              subtitle="Comunicación, venta y entrega"
              icon={<Truck className="h-4 w-4" />}
              accentClass="text-emerald-700"
              headerBg="bg-emerald-50/80"
              items={canvas.canales}
              activeFilter={activeStrategyFilter}
              className="flex-1"
            />
          </div>

          {/* 7. Segmentos de Clientes */}
          <CanvasBlockCard
            title="Segmentos de Clientes"
            subtitle="Mercados y audiencias objetivo"
            icon={<Users className="h-4 w-4" />}
            accentClass="text-blue-700"
            headerBg="bg-blue-50/80"
            items={canvas.segmentos_clientes}
            activeFilter={activeStrategyFilter}
            className="xl:col-span-2 xl:min-h-[500px]"
          />
        </div>

        {/* Bottom 2-Column Section (Costos & Ingresos) */}
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-3">
          <CanvasBlockCard
            title="Estructura de Costos"
            subtitle="Principales egresos fijos y variables"
            icon={<Wallet className="h-4 w-4" />}
            accentClass="text-rose-700"
            headerBg="bg-rose-50/80"
            items={canvas.estructura_costos}
            activeFilter={activeStrategyFilter}
          />
          <CanvasBlockCard
            title="Fuentes de Ingresos"
            subtitle="Mecanismos de monetización y precios"
            icon={<Coins className="h-4 w-4" />}
            accentClass="text-teal-700"
            headerBg="bg-teal-50/80"
            items={canvas.fuentes_ingresos}
            activeFilter={activeStrategyFilter}
          />
        </div>
      </div>
    </div>
  );
}
