export type AnalisisTipo = "Externo" | "Interno";
export type ImpactoTipo = "Alto" | "Medio" | "Bajo";
export type HerramientaTipo = "PESTA" | "5 F. Porter" | "Cadena de Valor";
export type FodaTipo = "F" | "O" | "D" | "A";
export type CuadranteTipo = "FO" | "FA" | "DO" | "DA";

export interface FactorItem {
  numero: number;
  descripcion: string;
  analisis: AnalisisTipo;
  impacto: ImpactoTipo;
  herramienta: HerramientaTipo;
  foda: FodaTipo;
  justificacion: string;
}

export interface QuadrantScore {
  cuadrante: CuadranteTipo;
  etiqueta: "MAX-MAX" | "MAX-MIN" | "MIN-MAX" | "MIN-MIN";
  eje_interno: "F" | "D";
  eje_externo: "O" | "A";
  altos_interno: number;
  altos_externo: number;
  total_interno: number;
  total_externo: number;
  puntaje: number;
  valido: boolean;
}

export interface DecisionEngineResult {
  conteo_total: Record<FodaTipo, number>;
  conteo_altos: Record<FodaTipo, number>;
  puntajes: Record<CuadranteTipo, QuadrantScore>;
  cuadrante_ganador: CuadranteTipo;
  etiqueta_ganadora: "MAX-MAX" | "MAX-MIN" | "MIN-MAX" | "MIN-MIN";
  ejes_ganadores: [FodaTipo, FodaTipo];
  puntaje_ganador: number;
  hubo_empate: boolean;
  regla_desempate: string;
  factores_filtrados_alto: FactorItem[];
  factores_excluidos_ejes: FactorItem[];
  factores_excluidos_total: number;
  resumen_explicativo: string;
}

export interface StrategyItem {
  codigo: string;
  nombre_estrategia: string;
  factores_cruzados: number[];
  accion_concreta: string;
}

export interface CanvasItem {
  punto: string;
  trazabilidad: string[];
}

export interface BusinessModelCanvas {
  segmentos_clientes: CanvasItem[];
  propuesta_valor: CanvasItem[];
  canales: CanvasItem[];
  relacion_clientes: CanvasItem[];
  fuentes_ingresos: CanvasItem[];
  recursos_clave: CanvasItem[];
  actividades_clave: CanvasItem[];
  socios_clave: CanvasItem[];
  estructura_costos: CanvasItem[];
}

export interface ProjectSummary {
  id: string;
  tema_negocio: string;
  contexto_adicional: string;
  status: string;
  is_seed: boolean;
  cuadrante_ganador: CuadranteTipo | null;
  puntaje_ganador: number | null;
  factores_count: number;
  estrategias_count: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectDetail {
  id: string;
  tema_negocio: string;
  contexto_adicional: string;
  status: string;
  is_seed: boolean;
  factores: FactorItem[];
  decision: DecisionEngineResult | null;
  estrategias: StrategyItem[];
  canvas: BusinessModelCanvas | null;
  created_at: string;
  updated_at: string;
}

export interface HealthStatus {
  status: string;
  app: string;
  version: string;
  gemini_configured: boolean;
  models: {
    flash: string;
    pro: string;
  };
}
