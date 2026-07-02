import type { User } from "@/types";
import { apiFetch } from "./api";

export const authService = {
  me: () => apiFetch<User>("/auth/me"),
  signIn: (email: string, password: string) =>
    apiFetch<User>("/auth/sign-in", { method: "POST", body: JSON.stringify({ email, password }) }),
  signOut: () => apiFetch<void>("/auth/sign-out", { method: "POST" }),
};
