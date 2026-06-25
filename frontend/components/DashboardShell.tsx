"use client";

import React, { useEffect } from "react";
import { useUserStore, useAppState } from "../store/store";
import { useRouter, usePathname } from "next/navigation";
import { 
  Layout, Briefcase, Users, TrendingUp, LogOut, 
  Moon, Sun, EyeOff, Eye, Sparkles, ShieldCheck 
} from "lucide-react";

export default function DashboardShell({ children }: { children: React.ReactNode }) {
  const { name, role, logout, token } = useUserStore();
  const { theme, toggleTheme, blindRecruitment, toggleBlindRecruitment } = useAppState();
  const router = useRouter();
  const pathname = usePathname();

  // Route protection
  useEffect(() => {
    if (!token) {
      router.push("/");
    }
  }, [token, router]);

  // Sync theme class on mount
  useEffect(() => {
    if (typeof document !== "undefined") {
      document.documentElement.classList.toggle("dark", theme === "dark");
    }
  }, [theme]);

  if (!token) return null;

  const recruiterNav = [
    { name: "Dashboard Overview", href: "/dashboard/recruiter", icon: Layout },
    { name: "Post New Job", href: "/dashboard/recruiter/create-job", icon: Briefcase },
  ];

  const candidateNav = [
    { name: "Candidate Dashboard", href: "/dashboard/candidate", icon: Sparkles },
  ];

  const currentNav = role === "candidate" ? candidateNav : recruiterNav;

  return (
    <div className="min-h-screen bg-background-light dark:bg-background-dark text-slate-800 dark:text-slate-100 transition-colors duration-300 flex">
      
      {/* SIDEBAR */}
      <aside className="w-64 border-r border-border-light dark:border-border-dark glass-panel flex flex-col justify-between p-6 z-10">
        <div>
          {/* Logo */}
          <div className="flex items-center gap-2 mb-8 cursor-pointer" onClick={() => router.push("/")}>
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-brand-500 to-violet-600 flex items-center justify-center text-white font-bold text-lg shadow-md shadow-indigo-500/20">
              TL
            </div>
            <span className="font-bold text-xl tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-slate-900 to-slate-700 dark:from-white dark:to-slate-300">
              TalentLens<span className="text-brand-500">.AI</span>
            </span>
          </div>

          {/* Nav Items */}
          <nav className="space-y-2">
            {currentNav.map((item) => {
              const Icon = item.icon;
              const isActive = pathname === item.href;
              return (
                <button
                  key={item.name}
                  onClick={() => router.push(item.href)}
                  className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200 ${
                    isActive 
                      ? "bg-brand-600 text-white shadow-lg shadow-indigo-500/25 scale-[1.02]" 
                      : "text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800/60 hover:text-slate-900 dark:hover:text-slate-200"
                  }`}
                >
                  <Icon className="w-4.5 h-4.5" />
                  {item.name}
                </button>
              );
            })}
          </nav>
        </div>

        {/* Footer info & Logout */}
        <div className="pt-6 border-t border-border-light dark:border-border-dark space-y-4">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-full bg-slate-200 dark:bg-slate-800 flex items-center justify-center font-bold text-sm text-brand-600 dark:text-brand-500">
              {name ? name[0] : "U"}
            </div>
            <div className="truncate">
              <p className="text-xs font-semibold text-slate-800 dark:text-slate-200 truncate">{name}</p>
              <p className="text-[10px] uppercase tracking-wider text-slate-500 font-bold">{role}</p>
            </div>
          </div>

          <button
            onClick={() => {
              logout();
              router.push("/");
            }}
            className="w-full flex items-center gap-3 px-4 py-2.5 rounded-xl text-sm font-medium text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-950/20 transition-all duration-200"
          >
            <LogOut className="w-4.5 h-4.5" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* MAIN CONTENT WORKSPACE */}
      <div className="flex-1 flex flex-col min-w-0 overflow-y-auto">
        
        {/* HEADER */}
        <header className="h-16 border-b border-border-light dark:border-border-dark glass-panel px-8 flex items-center justify-between z-20 sticky top-0">
          
          {/* Dashboard Context Title */}
          <div>
            <h1 className="text-sm font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-widest">
              Talent Intelligence Suite
            </h1>
          </div>

          {/* Header Controls */}
          <div className="flex items-center gap-4">
            
            {/* Blind Recruitment Shield (Only for Recruiter) */}
            {role === "recruiter" && (
              <button
                onClick={toggleBlindRecruitment}
                className={`flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold border transition-all duration-300 shadow-sm ${
                  blindRecruitment
                    ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-600 dark:text-emerald-400 hover:bg-emerald-500/20"
                    : "bg-slate-100 dark:bg-slate-800 border-border-light dark:border-border-dark text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700/60"
                }`}
              >
                {blindRecruitment ? (
                  <>
                    <ShieldCheck className="w-4 h-4 text-emerald-500 animate-pulse" />
                    <span>Blind Recruitment Active</span>
                  </>
                ) : (
                  <>
                    <EyeOff className="w-4 h-4" />
                    <span>Toggle Blind Recruitment</span>
                  </>
                )}
              </button>
            )}

            {/* Dark Mode Toggle */}
            <button
              onClick={toggleTheme}
              className="w-9 h-9 rounded-xl border border-border-light dark:border-border-dark bg-slate-50 dark:bg-slate-900 flex items-center justify-center text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition-all duration-200"
            >
              {theme === "light" ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}
            </button>
          </div>
        </header>

        {/* WORKSPACE CONTENT AREA */}
        <main className="p-8 flex-1 max-w-[1400px] w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
