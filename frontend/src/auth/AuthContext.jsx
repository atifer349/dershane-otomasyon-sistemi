import { createContext, useContext, useEffect, useState } from "react";
import { loginRequest, getCurrentUserRequest } from "../api/authApi";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);
  const [yukleniyor, setYukleniyor] = useState(true);

  useEffect(() => {
    async function oturumuKontrolEt() {
      const kayitliToken = localStorage.getItem("access_token");

      if (!kayitliToken) {
        setYukleniyor(false);
        return;
      }

      try {
        setToken(kayitliToken);

        const guncelUser = await getCurrentUserRequest();

        localStorage.setItem("user", JSON.stringify(guncelUser));
        setUser(guncelUser);
      } catch (error) {
        console.error("Oturum doğrulanamadı:", error);

        localStorage.removeItem("access_token");
        localStorage.removeItem("user");

        setToken(null);
        setUser(null);
      } finally {
        setYukleniyor(false);
      }
    }

    oturumuKontrolEt();
  }, []);

  async function login(email, sifre) {
    const response = await loginRequest({
      email,
      sifre,
    });

    localStorage.setItem("access_token", response.access_token);
    localStorage.setItem("user", JSON.stringify(response.user));

    setToken(response.access_token);
    setUser(response.user);

    return response.user;
  }

  function logout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("user");

    setToken(null);
    setUser(null);
  }

  const girisYapildiMi = Boolean(user && token);

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        yukleniyor,
        girisYapildiMi,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth sadece AuthProvider içinde kullanılabilir.");
  }

  return context;
}
