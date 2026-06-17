import { createContext, useContext, useEffect, useState } from "react";
import { api, login as apiLogin, tokens } from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [isAuthed, setIsAuthed] = useState(Boolean(tokens.access));
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(tokens.access));

  // Restore the user profile on reload when a token is already present.
  useEffect(() => {
    if (tokens.access && !user) {
      api("/auth/me/")
        .then(setUser)
        .catch(() => { tokens.clear(); setIsAuthed(false); })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  async function login(username, password) {
    await apiLogin(username, password);
    const me = await api("/auth/me/");
    setUser(me);
    setIsAuthed(true);
  }

  function logout() {
    tokens.clear();
    setUser(null);
    setIsAuthed(false);
  }

  return (
    <AuthContext.Provider value={{ isAuthed, user, loading, login, logout, updateUser: setUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
