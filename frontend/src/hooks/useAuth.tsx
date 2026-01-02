import { createContext, useContext, useState, useEffect, type ReactNode } from "react";
import { type UserRole, canEdit, canApprove, canView } from "@/types";
import api from "@/lib/axios";

interface AuthUser {
  id: string;
  email: string;
  name: string;
  role: UserRole;
}

interface AuthContextType {
  user: AuthUser | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
  login: (email: string) => Promise<boolean>;
  logout: () => void;
  canEdit: boolean;
  canApprove: boolean;
  canView: boolean;
}

const AuthContext = createContext<AuthContextType | null>(null);

const STORAGE_KEY = "ratecard_auth";

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(() => {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) {
      try {
        return JSON.parse(stored);
      } catch {
        return null;
      }
    }
    return null;
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (user) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(user));
      localStorage.setItem("userId", user.id);
    } else {
      localStorage.removeItem(STORAGE_KEY);
      localStorage.removeItem("userId");
    }
  }, [user]);

  const login = async (email: string): Promise<boolean> => {
    setIsLoading(true);
    setError(null);

    try {
      const { data } = await api.post<AuthUser>("/auth/login", { email });
      setUser(data);
      return true;
    } catch (err: unknown) {
      const error = err as { response?: { data?: { error?: string } } };
      setError(error.response?.data?.error || "Login failed");
      return false;
    } finally {
      setIsLoading(false);
    }
  };

  const logout = () => {
    setUser(null);
    setError(null);
  };

  const value: AuthContextType = {
    user,
    isAuthenticated: !!user,
    isLoading,
    error,
    login,
    logout,
    canEdit: user ? canEdit(user.role) : false,
    canApprove: user ? canApprove(user.role) : false,
    canView: user ? canView(user.role) : false,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
