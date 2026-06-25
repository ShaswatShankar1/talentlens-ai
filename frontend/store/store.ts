import { create } from "zustand";

interface UserState {
  token: string | null;
  role: "admin" | "recruiter" | "candidate" | null;
  name: string | null;
  email: string | null;
  login: (token: string, role: "admin" | "recruiter" | "candidate", name: string, email: string) => void;
  logout: () => void;
}

interface AppState {
  theme: "light" | "dark";
  toggleTheme: () => void;
  blindRecruitment: boolean;
  toggleBlindRecruitment: () => void;
  selectedJobId: string | null;
  setSelectedJobId: (id: string | null) => void;
}

export const useUserStore = create<UserState>((set) => ({
  token: typeof window !== "undefined" ? localStorage.getItem("tl_token") : null,
  role: (typeof window !== "undefined" ? localStorage.getItem("tl_role") : null) as any,
  name: typeof window !== "undefined" ? localStorage.getItem("tl_name") : null,
  email: typeof window !== "undefined" ? localStorage.getItem("tl_email") : null,
  
  login: (token, role, name, email) => {
    localStorage.setItem("tl_token", token);
    localStorage.setItem("tl_role", role);
    localStorage.setItem("tl_name", name);
    localStorage.setItem("tl_email", email);
    set({ token, role, name, email });
  },
  
  logout: () => {
    localStorage.removeItem("tl_token");
    localStorage.removeItem("tl_role");
    localStorage.removeItem("tl_name");
    localStorage.removeItem("tl_email");
    set({ token: null, role: null, name: null, email: null });
  }
}));

export const useAppState = create<AppState>((set) => ({
  theme: "dark", // Defaulting to premium dark theme
  toggleTheme: () => set((state) => {
    const next = state.theme === "light" ? "dark" : "light";
    if (typeof document !== "undefined") {
      document.documentElement.classList.toggle("dark", next === "dark");
    }
    return { theme: next };
  }),
  blindRecruitment: false,
  toggleBlindRecruitment: () => set((state) => ({ blindRecruitment: !state.blindRecruitment })),
  selectedJobId: null,
  setSelectedJobId: (id) => set({ selectedJobId: id })
}));
