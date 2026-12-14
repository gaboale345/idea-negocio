import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

export const metadata: Metadata = {
  title: "StratCanvas AI — Diagnóstico Estratégico FODA & Business Model Canvas",
  description:
    "Sistema inteligente de diagnóstico estratégico (PESTA, 5 Fuerzas de Porter, Cadena de Valor), motor determinista FODA y generación de Business Model Canvas con exportación Excel y Word.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es" className={inter.variable}>
      <body className="font-sans min-h-screen bg-slate-50 text-slate-900">
        {children}
      </body>
    </html>
  );
}
