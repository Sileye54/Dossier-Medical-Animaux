import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

const API_BASE = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [roleDetails, setRoleDetails] = useState([]);
  const [loading, setLoading] = useState(true);
  const [mustChangePassword, setMustChangePassword] = useState(false);

  const clearSession = useCallback(() => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
  }, []);

  const logout = useCallback(() => {
    clearSession();
    setUser(null);
    setRoleDetails([]);
    setMustChangePassword(false);
  }, [clearSession]);

  const authFetch = useCallback(
    async (url, options = {}) => {
      const token = localStorage.getItem("access_token");
      const headers = {
        ...(options.headers || {}),
      };
      if (token) {
        headers.Authorization = `Bearer ${token}`;
      }
      const response = await fetch(url, { ...options, headers });
      if (response.status === 401) {
        logout();
      }
      return response;
    },
    [logout]
  );

  const refreshProfile = useCallback(async () => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      logout();
      setLoading(false);
      return null;
    }
    try {
      const res = await authFetch(`${API_BASE}/auth/me/`);
      if (!res.ok) {
        throw new Error("Non autorisé");
      }
      const data = await res.json();
      const codes = data.role_codes || (data.roles || []).map((r) => r.code);
      const normalizedRoles =
        (data.roles && data.roles.length > 0)
          ? data.roles
          : (codes || []).map((c) => ({ code: c, nom: c }));
      setUser(data.user || null);
      setRoleDetails(normalizedRoles);
      setMustChangePassword(Boolean(data.must_change_password));
      return { user: data.user, roleCodes: codes, mustChangePassword: Boolean(data.must_change_password) };
    } catch (err) {
      logout();
      return null;
    } finally {
      setLoading(false);
    }
  }, [authFetch, logout]);

  useEffect(() => {
    refreshProfile();
  }, [refreshProfile]);

  const roleCodes = useMemo(
    () =>
      (roleDetails || [])
        .map((r) => (typeof r === "string" ? r : r?.code))
        .filter(Boolean)
        .map((c) => c.toUpperCase()),
    [roleDetails]
  );

  const hasRole = useCallback(
    (code) => roleCodes.includes((code || "").toUpperCase()),
    [roleCodes]
  );

  const permissions = useMemo(() => {
    const isAdmin = hasRole("ADMIN");
    const isVet = hasRole("VETO") || hasRole("VETERINAIRE");
    const isAssistant = hasRole("ASSISTANT");
    return {
      canManageUsers: isAdmin,
      canCreateDossier: isAdmin || isVet || isAssistant,
      canEditDossier: isAdmin || isVet || isAssistant,
      canConsult: isAdmin || isVet || isAssistant,
      canAddConsultation: isAdmin || isVet,
      canAddPrescription: isAdmin || isVet,
      canDeleteDossier: isAdmin || isVet,
    };
  }, [hasRole]);

  const value = useMemo(
    () => ({
      user,
      roleDetails,
      roleCodes,
      permissions,
      isAuthenticated: Boolean(user),
      mustChangePassword,
      loading,
      refreshProfile,
      logout,
      authFetch,
      hasRole,
    }),
    [user, roleDetails, roleCodes, permissions, mustChangePassword, loading, refreshProfile, logout, authFetch, hasRole]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth doit être utilisé à l'intérieur de AuthProvider");
  }
  return ctx;
}
