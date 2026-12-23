import { browserClient } from "@/lib/supabase-browser";

type ApiError = { detail?: unknown; error?: unknown; message?: unknown };

export async function apiRequest(path: string, init?: RequestInit): Promise<Response> {
  try {
    const { data: { session } } = await browserClient().auth.getSession();
    const headers = new Headers(init?.headers);
    if (session?.access_token) headers.set("authorization", `Bearer ${session.access_token}`);
    const response = await fetch(`/api/workspace/${path}`, { ...init, headers });
    return response;
  } catch {
    throw new Error("Could not reach the workspace. Check that the frontend and backend are running.");
  }
}

export async function responseError(response: Response, fallback: string): Promise<Error> {
  let data: ApiError = {};
  try { data = await response.json(); } catch { return new Error(fallback); }
  const detail = data.detail ?? data.message ?? data.error;
  if (typeof detail === "string") return new Error(detail);
  if (Array.isArray(detail)) {
    const messages = detail.map(item => typeof item?.msg === "string" ? item.msg : "").filter(Boolean);
    if (messages.length) return new Error(messages.join(" "));
  }
  return new Error(fallback);
}

export async function requireOk(response: Response, fallback: string): Promise<Response> {
  if (!response.ok) throw await responseError(response, fallback);
  return response;
}
