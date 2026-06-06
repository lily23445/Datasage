import { GoogleOAuthProvider } from "@react-oauth/google";
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { clearToken, fetchMe, googleLogin, saveToken } from "../api/client";
import type { User } from "../types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  loginWithCredential: (credential: string) => Promise<void>;
  signOut: () => void;
  googleConfigured: boolean;
}

const AuthContext = createContext<AuthContextValue | null>(null);

const CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID || "";

function AuthInner({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchMe().then(setUser).finally(() => setLoading(false));
  }, []);

  const loginWithCredential = useCallback(async (credential: string) => {
    const auth = await googleLogin(credential);
    saveToken(auth.access_token);
    setUser(auth.user);
  }, []);

  const signOut = () => {
    clearToken();
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        loginWithCredential,
        signOut,
        googleConfigured: true,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function AuthProvider({ children }: { children: ReactNode }) {
  if (!CLIENT_ID) {
    return (
      <AuthContext.Provider
        value={{
          user: null,
          loading: false,
          loginWithCredential: async () => {
            throw new Error("Google OAuth not configured");
          },
          signOut: () => clearToken(),
          googleConfigured: false,
        }}
      >
        {children}
      </AuthContext.Provider>
    );
  }
  return (
    <GoogleOAuthProvider clientId={CLIENT_ID}>
      <AuthInner>{children}</AuthInner>
    </GoogleOAuthProvider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
