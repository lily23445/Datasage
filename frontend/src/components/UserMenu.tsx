import { GoogleLogin } from "@react-oauth/google";
import { LogOut, User as UserIcon } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function UserMenu() {
  const { user, loading, loginWithCredential, signOut, googleConfigured } =
    useAuth();

  if (loading) {
    return (
      <div className="border-t border-surface-border p-3">
        <div className="h-10 animate-pulse rounded-lg bg-surface-hover" />
      </div>
    );
  }

  if (user) {
    return (
      <div className="border-t border-surface-border p-3">
        <div className="flex items-center gap-2 rounded-xl bg-surface-card px-3 py-2">
          {user.picture ? (
            <img
              src={user.picture}
              alt={user.name}
              className="h-8 w-8 rounded-full"
            />
          ) : (
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-sage-600/20">
              <UserIcon className="h-4 w-4 text-sage-400" />
            </div>
          )}
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-medium text-white">{user.name}</p>
            <p className="truncate text-[10px] text-gray-500">{user.email}</p>
          </div>
          <button
            onClick={signOut}
            className="rounded-lg p-1.5 text-gray-500 hover:bg-surface-hover hover:text-red-400"
            title="Sign out"
          >
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="border-t border-surface-border p-3">
      {googleConfigured ? (
        <div className="flex justify-center [&>div]:w-full">
          <GoogleLogin
            onSuccess={(res) => {
              if (res.credential) loginWithCredential(res.credential);
            }}
            onError={() => alert("Google sign in failed")}
            theme="filled_black"
            size="medium"
            text="signin_with"
            shape="pill"
            width="240"
          />
        </div>
      ) : (
        <p className="text-center text-[10px] text-gray-600">
          Sign-in disabled — set VITE_GOOGLE_CLIENT_ID
        </p>
      )}
      <p className="mt-2 text-center text-[10px] text-gray-600">
        Sign in to upload CSV files
      </p>
    </div>
  );
}
