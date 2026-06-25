import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "TalentLens AI — Enterprise AI Resume Intelligence Platform",
  description: "Screen resumes contextually, understand candidate experience semantically, detect overlaps, conduct blind screenings, and explain recruitment decisions.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="bg-background-light dark:bg-background-dark min-h-screen text-slate-900 dark:text-slate-100 font-sans">
        {children}
      </body>
    </html>
  );
}
