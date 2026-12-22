import axios from "axios";
import { createClient } from "@supabase/supabase-js";

export const supabase = createClient(
  import.meta.env.VITE_SUPABASE_URL,
  import.meta.env.VITE_SUPABASE_ANON_KEY
);

/* ---------- Auth ---------- */

export const signIn = (email, password) =>
  supabase.auth.signInWithPassword({ email, password });

export const signUp = (email, password) =>
  supabase.auth.signUp({ email, password });

export const signOut = () => supabase.auth.signOut();

export async function getUser() {
  const { data } = await supabase.auth.getUser();
  return data?.user ?? null;
}

/* ---------- API ---------- */

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

const api = axios.create({ baseURL: API_BASE, timeout: 60_000 });

// The backend derives the user from this token. The browser never sends a user id.
async function authHeaders() {
  const { data } = await supabase.auth.getSession();
  const token = data?.session?.access_token;
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export function errorMessage(err, fallback = "Something went wrong.") {
  return err?.response?.data?.detail || err?.message || fallback;
}

async function scan(kind, imageFile) {
  const formData = new FormData();
  formData.append("file", imageFile);

  const res = await api.post(`/predict/${kind}`, formData, {
    headers: await authHeaders(),
  });
  return res.data;
}

export const detectAI = (imageFile) => scan("ai", imageFile);
export const detectEdit = (imageFile) => scan("edit", imageFile);

export async function getHistory() {
  const res = await api.get("/history", { headers: await authHeaders() });
  return res.data.history ?? [];
}

export async function deleteHistoryItem(id) {
  await api.delete(`/history/${encodeURIComponent(id)}`, {
    headers: await authHeaders(),
  });
  return true;
}
