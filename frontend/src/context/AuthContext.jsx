import { createContext, useContext, useState } from "react";
import { login as apiLogin, tokens } from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [isAuthed, setIsAuthed] = useState(Boolean(tokens.access));

  async function login(username, password) {
    await apiLogin(username, password);
    setIsAuthed(true);
  }

  function logout() {
    tokens.clear();
    setIsAuthed(false);
  }

  return (
    <AuthContext.Provider value={{ isAuthed, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
