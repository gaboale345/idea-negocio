"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  AlertCircle,
  CheckCircle2,
  Compass,
  Grid3X3,
  LayoutGrid,
  Loader2,
  Table2,
  X,
} from "lucide-react";
import type {
  FactorItem,
  HealthStatus,
  ProjectDetail,
  ProjectSummary,
} from "@/types/stratcanvas";
import { api } from "@/lib/api";
import { cn } from "@/lib/utils";
import { Sidebar } from "./Sidebar";
import { DiagnosticFormTab } from "./DiagnosticFormTab";
import { FactorsTableTab } from "./FactorsTableTab";
import { SwotDecisionTab } from "./SwotDecisionTab";
import { BusinessCanvasTab } from "./BusinessCanvasTab";

type ActiveTab = "new" | "factors" | "swot" | "canvas";

export function StratCanvasApp() {
  const [projects, setProjects] = useState<ProjectSummary[]>([]);
  const [activeProject, setActiveProject] = useState<ProjectDetail | null>(null);
  const [activeTab, setActiveTab] = useState<ActiveTab>("new");
  const [health, setHealth] = useState<HealthStatus | null>(null);

  const [bootstrapping, setBootstrapping] = useState(true);
  const [diagnosing, setDiagnosing] = useState(false);
  const [savingFactors, setSavingFactors] = useState(false);
  const [generatingStrategy, setGeneratingStrategy] = useState(false);

  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  const showToast = (kind: "error" | "success", msg: string) => {
    if (kind === "error") {
      setErrorMsg(msg);
      setSuccessMsg(null);
    } else {
      setSuccessMsg(msg);
      setErrorMsg(null);
    }
  };

  const refreshProjectsList = useCallback(async () => {
    const list = await api.listProjects();
    setProjects(list);
    return list;
  }, []);

  const selectProject = useCallback(async (projectId: string, preferredTab?: ActiveTab) => {
    try {
      const detail = await api.getProject(projectId);
      setActiveProject(detail);
      if (preferredTab) {
        setActiveTab(preferredTab);
      } else {
        setActiveTab(detail.canvas ? "canvas" : "factors");
      }
      setErrorMsg(null);
    } catch (err) {
      showToast(
        "error",
        err instanceof Error ? err.message : "No se pudo cargar el proyecto."
      );
    }
  }, []);

  useEffect(() => {
    let mounted = true;
    async function bootstrap() {
      try {
        const [healthRes, list] = await Promise.all([
          api.health().catch(() => null),
          api.listProjects(),
        ]);
        if (!mounted) return;
        setHealth(healthRes);
        setProjects(list);
        if (list.length > 0) {
          const detail = await api.getProject(list[0].id);
          if (!mounted) return;
          setActiveProject(detail);
          setActiveTab(detail.canvas ? "swot" : "factors");
        }
      } catch (err) {
        if (!mounted) return;
        showToast(
          "error",
          err instanceof Error
            ? `No se pudo conectar al backend FastAPI (${err.message}). Verifica que uvicorn esté corriendo en el puerto 8000.`
            : "Error conectando con el servidor."
        );
      } finally {
        if (mounted) setBootstrapping(false);
      }
    }
    bootstrap();
    return () => {
      mounted = false;
    };
  }, []);

  const handleDiagnose = async (tema: string, contexto: string) => {
    setDiagnosing(true);
    setErrorMsg(null);
    try {
      const created = await api.diagnose(tema, contexto);
      setActiveProject(created);
      await refreshProjectsList();
      setActiveTab("factors");
      showToast(
        "success",
        "Diagnóstico de 14 factores generado con éxito. Revisa o ajusta los impactos antes de calcular estrategias."
      );
    } catch (err) {
      showToast(
        "error",
        err instanceof Error ? err.message : "Error generando diagnóstico."
      );
    } finally {
      setDiagnosing(false);
    }
  };

  const handleCreateSeedDemo = async () => {
    setDiagnosing(true);
    setErrorMsg(null);
    try {
      const seeded = await api.createSeedDemo();
      setActiveProject(seeded);
      await refreshProjectsList();
      setActiveTab("factors");
      showToast(
        "success",
        "Proyecto modelo 'Delivery Catering Comida Tradicional Camba' clonado y listo para editar o exportar."
      );
    } catch (err) {
      showToast(
        "error",
        err instanceof Error ? err.message : "No se pudo clonar el caso modelo."
      );
    } finally {
      setDiagnosing(false);
    }
  };

  const handleSaveFactors = async (factors: FactorItem[]) => {
    if (!activeProject) return;
    setSavingFactors(true);
    setErrorMsg(null);
    try {
      const updated = await api.updateFactors(activeProject.id, factors);
      setActiveProject(updated);
      await refreshProjectsList();
      showToast(
        "success",
        `Factores guardados. Motor determinista recalculado: Cuadrante ganador ${updated.decision?.cuadrante_ganador} (${updated.decision?.puntaje_ganador} pts).`
      );
    } catch (err) {
      showToast(
        "error",
        err instanceof Error ? err.message : "Error al guardar los factores."
      );
    } finally {
      setSavingFactors(false);
    }
  };

  const handleGenerateStrategy = async (
    editedFactors?: FactorItem[],
    isDirty?: boolean
  ) => {
    if (!activeProject) return;
    setGeneratingStrategy(true);
    setErrorMsg(null);
    try {
      if (editedFactors && isDirty) {
        const saved = await api.updateFactors(activeProject.id, editedFactors);
        setActiveProject(saved);
      }
      const completed = await api.generateStrategy(activeProject.id);
      setActiveProject(completed);
      await refreshProjectsList();
      setActiveTab("swot");
      showToast(
        "success",
        `Estrategias (${completed.estrategias.length}) y Business Model Canvas de 9 bloques generados para el cuadrante ${completed.decision?.cuadrante_ganador}.`
      );
    } catch (err) {
      showToast(
        "error",
        err instanceof Error
          ? err.message
          : "Error al generar estrategias y Business Model Canvas."
      );
    } finally {
      setGeneratingStrategy(false);
    }
  };

  const handleDeleteProject = async (projectId: string) => {
    try {
      await api.deleteProject(projectId);
      const updatedList = await refreshProjectsList();
      if (activeProject?.id === projectId) {
        if (updatedList.length > 0) {
          await selectProject(updatedList[0].id);
        } else {
          setActiveProject(null);
          setActiveTab("new");
        }
      }
      showToast("success", "Proyecto eliminado del historial.");
    } catch (err) {
      showToast(
        "error",
        err instanceof Error ? err.message : "No se pudo eliminar el proyecto."
      );
    }
  };

  const tabs: {
    id: ActiveTab;
    label: string;
    icon: React.ReactNode;
    disabled: boolean;
    badge?: string;
  }[] = [
    {
      id: "new",
      label: "1. Nuevo Diagnóstico",
      icon: <Compass className="h-4 w-4" />,
      disabled: false,
    },
    {
      id: "factors",
      label: "2. Matriz 14 Factores",
      icon: <Table2 className="h-4 w-4" />,
      disabled: !activeProject,
      badge: activeProject ? `${activeProject.factores.length}` : undefined,
    },
    {
      id: "swot",
      label: "3. FODA Cruzada & Motor",
      icon: <Grid3X3 className="h-4 w-4" />,
      disabled: !activeProject,
      badge: activeProject?.decision?.cuadrante_ganador,
    },
    {
      id: "canvas",
      label: "4. Business Model Canvas",
      icon: <LayoutGrid className="h-4 w-4" />,
      disabled: !activeProject,
      badge: activeProject?.canvas ? "9 bloques" : undefined,
    },
  ];

  return (
    <div className="min-h-screen flex flex-col lg:flex-row bg-slate-50">
      <Sidebar
        projects={projects}
        activeProjectId={activeProject?.id ?? null}
        health={health}
        onSelectProject={(id) => selectProject(id)}
        onNewProject={() => setActiveTab("new")}
        onDeleteProject={handleDeleteProject}
      />

      <main className="flex-1 min-w-0 flex flex-col">
        {/* Top Navigation Tabs */}
        <header className="sticky top-0 z-30 bg-white/95 backdrop-blur border-b border-slate-200 px-4 sm:px-6 py-3">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <nav className="flex flex-wrap items-center gap-1.5" aria-label="Vistas principales">
              {tabs.map((tab) => {
                const isActive = activeTab === tab.id;
                return (
                  <button
                    key={tab.id}
                    type="button"
                    disabled={tab.disabled}
                    onClick={() => setActiveTab(tab.id)}
                    className={cn(
                      "inline-flex items-center gap-2 rounded-xl px-3.5 py-2 text-xs font-semibold transition-all",
                      isActive
                        ? "bg-slate-900 text-white shadow-sm"
                        : tab.disabled
                        ? "text-slate-300 cursor-not-allowed"
                        : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                    )}
                  >
                    {tab.icon}
                    <span>{tab.label}</span>
                    {tab.badge && (
                      <span
                        className={cn(
                          "rounded-md px-1.5 py-0.5 text-[10px] font-bold",
                          isActive
                            ? "bg-white/20 text-white"
                            : "bg-slate-200 text-slate-700"
                        )}
                      >
                        {tab.badge}
                      </span>
                    )}
                  </button>
                );
              })}
            </nav>
          </div>
        </header>

        {/* Feedback Banners */}
        <div className="px-4 sm:px-6 pt-4 space-y-2">
          {errorMsg && (
            <div className="rounded-xl bg-rose-50 border border-rose-200 px-4 py-3 flex items-start justify-between gap-3 text-xs text-rose-800">
              <div className="flex items-start gap-2">
                <AlertCircle className="h-4 w-4 text-rose-600 shrink-0 mt-0.5" />
                <span>{errorMsg}</span>
              </div>
              <button
                type="button"
                onClick={() => setErrorMsg(null)}
                className="text-rose-500 hover:text-rose-700"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          )}

          {successMsg && (
            <div className="rounded-xl bg-emerald-50 border border-emerald-200 px-4 py-3 flex items-start justify-between gap-3 text-xs text-emerald-800">
              <div className="flex items-start gap-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0 mt-0.5" />
                <span>{successMsg}</span>
              </div>
              <button
                type="button"
                onClick={() => setSuccessMsg(null)}
                className="text-emerald-500 hover:text-emerald-700"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          )}
        </div>

        {/* Workspace Content */}
        <div className="flex-1 px-4 sm:px-6 py-5 max-w-[1600px] w-full mx-auto">
          {bootstrapping ? (
            <div className="py-24 flex flex-col items-center justify-center gap-3 text-slate-500">
              <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
              <p className="text-sm font-medium">
                Cargando StratCanvas AI y proyectos guardados...
              </p>
            </div>
          ) : activeTab === "new" ? (
            <DiagnosticFormTab
              loading={diagnosing}
              geminiConfigured={health?.gemini_configured ?? false}
              onSubmitDiagnose={handleDiagnose}
              onLoadSeedDemo={handleCreateSeedDemo}
            />
          ) : activeTab === "factors" && activeProject ? (
            <FactorsTableTab
              project={activeProject}
              saving={savingFactors}
              generating={generatingStrategy}
              onSaveFactors={handleSaveFactors}
              onGenerateStrategy={handleGenerateStrategy}
            />
          ) : activeTab === "swot" && activeProject ? (
            <SwotDecisionTab
              project={activeProject}
              generating={generatingStrategy}
              onGenerateStrategy={() => handleGenerateStrategy()}
              onGoToCanvas={() => setActiveTab("canvas")}
            />
          ) : activeTab === "canvas" && activeProject ? (
            <BusinessCanvasTab
              project={activeProject}
              generating={generatingStrategy}
              onGenerateStrategy={() => handleGenerateStrategy()}
            />
          ) : (
            <DiagnosticFormTab
              loading={diagnosing}
              geminiConfigured={health?.gemini_configured ?? false}
              onSubmitDiagnose={handleDiagnose}
              onLoadSeedDemo={handleCreateSeedDemo}
            />
          )}
        </div>
      </main>
    </div>
  );
}
