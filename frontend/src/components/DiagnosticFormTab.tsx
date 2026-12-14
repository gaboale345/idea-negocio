"use client";

import React, { useState } from "react";
import {
  ArrowRight,
  Compass,
  Expand,
  Image as ImageIcon,
  Loader2,
  Sparkles,
  X,
} from "lucide-react";

const CAMBA_PRESET = {
  tema: "Delivery Catering para Eventos de Comida Tradicional Camba (Santa Cruz, Bolivia)",
  contexto:
    "Servicio especializado en bodas y graduaciones. Pack Desayuno: horneados (cuñapé, pan de arroz, empanada de queso) y bebidas (café, té Windsor, café con leche / capuchino). Pack Almuerzo-Bufet: platos principales (majadito, keperí al horno, lechón, lengua picante), pastas (Victoria, Lazzaroni, Famosa) y bebidas típicas (somó, limonada, chicha, tamarindo, mocochinchi). Publicidad en Facebook, Instagram, WhatsApp y página web con menú online y cotizaciones. Logística con camioneta utilitaria, furgón isotérmico para cadena de frío y calor, contenedores térmicos/conservadoras, cajas de estiba segura antiderrames, carritos y rampas, rutas GPS y logística de retorno (recogida de ollas, termos y vajilla). Cumplimiento legal: registro sanitario SENASAG / Alcaldía, licencia de funcionamiento y normas de higiene y manipulación.",
};

const QUICK_EXAMPLES = [
  {
    label: "Producción y venta de pollo (Santa Cruz)",
    tema: "Producción y venta de pollo en Santa Cruz, Bolivia",
    contexto:
      "Granja avícola mediana con galpones climatizados, distribución directa a mercados y supermercados locales.",
  },
  {
    label: "SaaS de gestión para gimnasios",
    tema: "Plataforma SaaS de gestión integral para gimnasios y centros fitness",
    contexto:
      "Suscripción mensual B2B con control de acceso QR, cobros recurrentes, app para socios y analítica de retención.",
  },
];

interface DiagnosticFormTabProps {
  loading: boolean;
  geminiConfigured: boolean;
  onSubmitDiagnose: (tema: string, contexto: string) => Promise<void>;
  onLoadSeedDemo: () => Promise<void>;
}

export function DiagnosticFormTab({
  loading,
  geminiConfigured,
  onSubmitDiagnose,
  onLoadSeedDemo,
}: DiagnosticFormTabProps) {
  const [tema, setTema] = useState("");
  const [contexto, setContexto] = useState("");
  const [showLightbox, setShowLightbox] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!tema.trim() || loading) return;
    await onSubmitDiagnose(tema.trim(), contexto.trim());
  };

  return (
    <div className="space-y-6">
      {/* Hero + Idea de la Foto */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
        {/* Formulario Principal */}
        <div className="xl:col-span-7 bg-white rounded-2xl border border-slate-200 shadow-sm p-6">
          <div className="flex items-center gap-2 text-blue-600 text-xs font-semibold uppercase tracking-wider">
            <Compass className="h-4 w-4" />
            Fase 1 &amp; 2 — Entrada de Datos y Diagnóstico de 14 Factores
          </div>
          <h2 className="mt-1.5 text-2xl font-bold text-slate-900">
            Inicia un Diagnóstico Estratégico
          </h2>
          <p className="mt-1 text-sm text-slate-600">
            Ingresa cualquier tema, rubro o idea empresarial. Gemini 2.5 Flash extraerá
            exactamente 14 factores (3 PESTA, 4 de 5 Fuerzas de Porter y 7 de Cadena de
            Valor) listos para editar antes del cálculo matemático FODA.
          </p>

          <form onSubmit={handleSubmit} className="mt-5 space-y-4">
            <div>
              <label
                htmlFor="tema_negocio"
                className="block text-sm font-semibold text-slate-800 mb-1.5"
              >
                Tema o Idea de Negocio <span className="text-rose-500">*</span>
              </label>
              <input
                id="tema_negocio"
                type="text"
                required
                minLength={3}
                value={tema}
                onChange={(e) => setTema(e.target.value)}
                placeholder="Ej. Delivery Catering para Eventos de Comida Tradicional Camba..."
                className="w-full rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
              />
            </div>

            <div>
              <label
                htmlFor="contexto_adicional"
                className="block text-sm font-semibold text-slate-800 mb-1.5"
              >
                Contexto Adicional{" "}
                <span className="font-normal text-slate-400">(opcional)</span>
              </label>
              <textarea
                id="contexto_adicional"
                rows={5}
                value={contexto}
                onChange={(e) => setContexto(e.target.value)}
                placeholder="Describe ubicación, capital, equipamiento, menú/productos, permisos o ventajas actuales que ya conozcas..."
                className="w-full rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
              />
            </div>

            {/* Quick presets */}
            <div className="flex flex-wrap items-center gap-2 pt-1">
              <span className="text-xs font-medium text-slate-500">
                Ejemplos rápidos:
              </span>
              <button
                type="button"
                onClick={() => {
                  setTema(CAMBA_PRESET.tema);
                  setContexto(CAMBA_PRESET.contexto);
                }}
                className="text-xs rounded-full bg-amber-50 hover:bg-amber-100 text-amber-800 border border-amber-200 px-3 py-1 font-medium transition-colors"
              >
                ★ Delivery Catering Comida Tradicional Camba (Foto)
              </button>
              {QUICK_EXAMPLES.map((ex) => (
                <button
                  key={ex.label}
                  type="button"
                  onClick={() => {
                    setTema(ex.tema);
                    setContexto(ex.contexto);
                  }}
                  className="text-xs rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 px-3 py-1 font-medium transition-colors"
                >
                  {ex.label}
                </button>
              ))}
            </div>

            {!geminiConfigured && (
              <div className="rounded-xl bg-amber-50 border border-amber-200 px-4 py-3 text-xs text-amber-900">
                <strong>Nota sobre GEMINI_API_KEY:</strong> El backend detectó que aún no
                hay una clave configurada en <code>.env</code>. Puedes explorar, editar,
                recalcular y exportar a Excel/Word el proyecto completo precargado de la
                foto, o añadir tu <code>GEMINI_API_KEY</code> para generar nuevos diagnósticos
                con IA en vivo.
              </div>
            )}

            <div className="pt-2 flex flex-wrap items-center gap-3">
              <button
                type="submit"
                disabled={loading || tema.trim().length < 3}
                className="inline-flex items-center gap-2 rounded-xl bg-slate-900 hover:bg-slate-800 disabled:opacity-50 px-5 py-2.5 text-sm font-semibold text-white transition-colors shadow-sm"
              >
                {loading ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Generando 14 factores con Gemini...
                  </>
                ) : (
                  <>
                    <Sparkles className="h-4 w-4 text-blue-400" />
                    Generar Diagnóstico (14 Factores)
                    <ArrowRight className="h-4 w-4" />
                  </>
                )}
              </button>

              <button
                type="button"
                disabled={loading}
                onClick={onLoadSeedDemo}
                className="inline-flex items-center gap-2 rounded-xl bg-white hover:bg-slate-50 border border-slate-300 px-4 py-2.5 text-sm font-semibold text-slate-800 transition-colors"
              >
                Clonar Caso Completo de la Foto
              </button>
            </div>
          </form>
        </div>

        {/* Tarjeta del Mapa Mental de la Foto del Proyecto */}
        <div className="xl:col-span-5 bg-white rounded-2xl border border-slate-200 shadow-sm p-5 flex flex-col">
          <div className="flex items-center justify-between gap-2 mb-3">
            <div className="flex items-center gap-2">
              <div className="h-8 w-8 rounded-lg bg-amber-100 text-amber-700 flex items-center justify-center">
                <ImageIcon className="h-4 w-4" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  Idea Base del Proyecto (Foto)
                </h3>
                <p className="text-xs text-slate-500">
                  Delivery Catering para Eventos — Comida Tradicional Camba
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setShowLightbox(true)}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
            >
              <Expand className="h-3.5 w-3.5" />
              Ampliar
            </button>
          </div>

          <div
            onClick={() => setShowLightbox(true)}
            className="relative rounded-xl overflow-hidden border border-slate-200 bg-amber-50/40 cursor-zoom-in flex-1 flex items-center justify-center min-h-[260px]"
          >
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/business-mindmap.jpeg"
              alt="Mapa mental: Delivery Catering para Eventos - Comida Tradicional Camba"
              className="w-full h-full max-h-[340px] object-contain"
            />
          </div>

          <div className="mt-3 grid grid-cols-3 gap-2 text-[11px]">
            <div className="rounded-lg bg-purple-50 border border-purple-100 p-2">
              <p className="font-semibold text-purple-800">Eventos</p>
              <p className="text-purple-700/80">Bodas, Graduaciones</p>
            </div>
            <div className="rounded-lg bg-amber-50 border border-amber-100 p-2">
              <p className="font-semibold text-amber-800">Packs Camba</p>
              <p className="text-amber-700/80">Desayuno y Almuerzo-Bufet</p>
            </div>
            <div className="rounded-lg bg-sky-50 border border-sky-100 p-2">
              <p className="font-semibold text-sky-800">Logística + Legal</p>
              <p className="text-sky-700/80">Furgón isotérmico, SENASAG</p>
            </div>
          </div>
        </div>
      </div>

      {/* Explicación Metodológica en 4 pasos */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {[
          {
            step: "01",
            title: "14 Factores Estructurados",
            desc: "3 PESTA (Externo), 4 de 5 F. Porter (Externo) y 7 de Cadena de Valor (Interno).",
          },
          {
            step: "02",
            title: "Motor Determinista (Python)",
            desc: "Suma factores Alto en FO, FA, DO y DA con desempate estricto FA > FO > DO > DA.",
          },
          {
            step: "03",
            title: "Filtro Estricto Alto",
            desc: "Descarta impactos Medio y Bajo antes de formular 3–4 estrategias cruzadas.",
          },
          {
            step: "04",
            title: "Canvas + Excel/Word",
            desc: "Lienzo de 9 bloques con trazabilidad FODA, Excel con fórmulas/gráficos y Word ejecutivo.",
          },
        ].map((item) => (
          <div
            key={item.step}
            className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm"
          >
            <span className="text-xs font-bold text-blue-600">FASE {item.step}</span>
            <h4 className="mt-1 text-sm font-bold text-slate-900">{item.title}</h4>
            <p className="mt-1 text-xs text-slate-600 leading-relaxed">{item.desc}</p>
          </div>
        ))}
      </div>

      {/* Lightbox para la imagen del mapa mental */}
      {showLightbox && (
        <div
          className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4"
          onClick={() => setShowLightbox(false)}
        >
          <div
            className="relative max-w-4xl w-full bg-white rounded-2xl p-3 shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <button
              type="button"
              onClick={() => setShowLightbox(false)}
              className="absolute top-4 right-4 z-10 h-9 w-9 rounded-full bg-slate-900/80 text-white flex items-center justify-center hover:bg-slate-900"
            >
              <X className="h-5 w-5" />
            </button>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/business-mindmap.jpeg"
              alt="Mapa mental completo del proyecto"
              className="w-full max-h-[85vh] object-contain rounded-xl"
            />
          </div>
        </div>
      )}
    </div>
  );
}
