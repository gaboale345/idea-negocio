import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
import type { FodaTipo, ImpactoTipo } from "@/types/stratcanvas";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export const FODA_STYLES: Record<
  FodaTipo,
  {
    label: string;
    short: string;
    badge: string;
    border: string;
    bgSoft: string;
    text: string;
  }
> = {
  F: {
    label: "Fortaleza",
    short: "F",
    badge: "bg-blue-100 text-blue-800 border-blue-200",
    border: "border-blue-200",
    bgSoft: "bg-blue-50/70",
    text: "text-blue-700",
  },
  O: {
    label: "Oportunidad",
    short: "O",
    badge: "bg-emerald-100 text-emerald-800 border-emerald-200",
    border: "border-emerald-200",
    bgSoft: "bg-emerald-50/70",
    text: "text-emerald-700",
  },
  D: {
    label: "Debilidad",
    short: "D",
    badge: "bg-amber-100 text-amber-800 border-amber-200",
    border: "border-amber-200",
    bgSoft: "bg-amber-50/70",
    text: "text-amber-700",
  },
  A: {
    label: "Amenaza",
    short: "A",
    badge: "bg-rose-100 text-rose-800 border-rose-200",
    border: "border-rose-200",
    bgSoft: "bg-rose-50/70",
    text: "text-rose-700",
  },
};

export const IMPACT_STYLES: Record<ImpactoTipo, string> = {
  Alto: "bg-rose-50 text-rose-800 border-rose-200 font-semibold",
  Medio: "bg-amber-50 text-amber-800 border-amber-200 font-medium",
  Bajo: "bg-slate-100 text-slate-600 border-slate-200 font-medium",
};

export function formatShortDate(iso: string): string {
  try {
    return new Intl.DateTimeFormat("es-BO", {
      day: "2-digit",
      month: "short",
      hour: "2-digit",
      minute: "2-digit",
    }).format(new Date(iso));
  } catch {
    return iso;
  }
}
