
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from "react";

import { authService } from "../api/authService";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    try {
      // Restore an access token using the HttpOnly refresh cookie.
      await authService.refreshSession();

      const profile = await authService.getMe();
      setUser(profile);

      return profile;
    } catch {
      authService.clearLocalSession();
      setUser(null);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshUser();

    const handleUnauthorized = () => {
      setUser(null);
    };

    window.addEventListener(
      "recruiter:unauthorized",
      handleUnauthorized
    );

    return () => {
      window.removeEventListener(
        "recruiter:unauthorized",
        handleUnauthorized
      );
    };
  }, [refreshUser]);

  const login = async (email, password) => {
    await authService.login({ email, password });

    const profile = await authService.getMe();
    setUser(profile);

    return profile;
  };

  const register = async (payload) => {
    await authService.register(payload);

    const profile = await authService.getMe();
    setUser(profile);

    return profile;
  };

  const logout = async () => {
    try {
      await authService.logout();
    } finally {
      setUser(null);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        login,
        register,
        logout,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }

  return context;
}
