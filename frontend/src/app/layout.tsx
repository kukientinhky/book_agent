import type { Metadata } from "next";
import { DM_Mono, Playfair_Display, Source_Serif_4 } from "next/font/google";
import "./globals.css";

const fontDisplay = Playfair_Display({
  subsets: ["latin", "vietnamese"],
  variable: "--font-display",
});

const fontBody = Source_Serif_4({
  subsets: ["latin", "vietnamese"],
  variable: "--font-body",
});

const fontMono = DM_Mono({
  subsets: ["latin"],
  weight: ["400", "500"],
  variable: "--font-mono",
});

export const metadata: Metadata = {
  title: "Thư Viện AI — Book Intelligence Agent",
  description: "AI-powered Vietnamese book guide with RAG, MCP tools, and guardrails",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="vi">
      <body className={`${fontDisplay.variable} ${fontBody.variable} ${fontMono.variable}`}>
        {children}
      </body>
    </html>
  );
}
