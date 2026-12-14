import type {
  DecisionEngineResult,
  FactorItem,
  HealthStatus,
  ProjectDetail,
  ProjectSummary,
} from "@/types/stratcanvas";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers || {}),
    },
    cache: "no-store",
  });

  if (!res.ok) {
    let message = `Error HTTP ${res.status}`;
    try {
      const errBody = await res.json();
      if (typeof errBody?.detail === "string") {
        message = errBody.detail;
      } else if (Array.isArray(errBody?.detail)) {
        message = errBody.detail
          .map((d: { msg?: string }) => d.msg || "Error de validación")
          .join("; ");
      }
    } catch {
      // Fallback al mensaje HTTP estándar
    }
    throw new Error(message);
  }

  if (res.status === 204) {
    return undefined as T;
  }

  return (await res.json()) as T;
}

export const api = {
  health: () => apiFetch<HealthStatus>("/api/health"),

  listProjects: () => apiFetch<ProjectSummary[]>("/api/projects"),

  getProject: (projectId: string) =>
    apiFetch<ProjectDetail>(`/api/projects/${projectId}`),

  diagnose: (tema_negocio: string, contexto_adicional: string) =>
    apiFetch<ProjectDetail>("/api/projects/diagnose", {
      method: "POST",
      body: JSON.stringify({ tema_negocio, contexto_adicional }),
    }),

  createSeedDemo: () =>
    apiFetch<ProjectDetail>("/api/projects/seed-demo", {
      method: "POST",
    }),

  updateFactors: (projectId: string, factores: FactorItem[]) =>
    apiFetch<ProjectDetail>(`/api/projects/${projectId}/factors`, {
      method: "PUT",
      body: JSON.stringify({ factores }),
    }),

  evaluateDecision: (projectId: string) =>
    apiFetch<DecisionEngineResult>(`/api/projects/${projectId}/evaluate`, {
      method: "POST",
    }),

  generateStrategy: (projectId: string) =>
    apiFetch<ProjectDetail>(`/api/projects/${projectId}/generate-strategy`, {
      method: "POST",
    }),

  deleteProject: (projectId: string) =>
    apiFetch<void>(`/api/projects/${projectId}`, {
      method: "DELETE",
    }),

  getExcelExportUrl: (projectId: string) =>
    `${API_BASE_URL}/api/projects/${projectId}/export/excel`,

  getWordExportUrl: (projectId: string) =>
    `${API_BASE_URL}/api/projects/${projectId}/export/word`,
};
