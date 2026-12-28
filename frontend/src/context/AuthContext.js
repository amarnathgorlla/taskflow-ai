import React, { createContext, useContext, useEffect, useState } from "react";
import { api } from "../services/api";
import {
  firebaseLogin,
  firebaseLogout,
  firebaseRegister,
  isFirebaseConfigured,
} from "../services/firebase";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("taskflow_token");
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .me()
      .then((u) => setUser(u))
      .catch(() => {
        localStorage.removeItem("taskflow_token");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  async function login(email, password) {
    if (isFirebaseConfigured) {
      const idToken = await firebaseLogin(email, password);
      localStorage.setItem("taskflow_token", idToken);
      const me = await api.me();
      setUser(me);
      return me;
    }
    const res = await api.login({ email, password });
    localStorage.setItem("taskflow_token", res.access_token);
    setUser(res.user);
    return res.user;
  }

  async function register(email, password, fullName) {
    if (isFirebaseConfigured) {
      const idToken = await firebaseRegister(email, password, fullName);
      localStorage.setItem("taskflow_token", idToken);
      const me = await api.me();
      setUser(me);
      return me;
    }
    const res = await api.register({ email, password, full_name: fullName });
    localStorage.setItem("taskflow_token", res.access_token);
    setUser(res.user);
    return res.user;
  }

  async function logout() {
    await firebaseLogout();
    localStorage.removeItem("taskflow_token");
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
