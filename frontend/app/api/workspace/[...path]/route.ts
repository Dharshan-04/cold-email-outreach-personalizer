import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";

async function forward(request: Request, context: { params: Promise<{ path: string[] }> }) {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
  if (!url || !key) return Response.json({ error: "Authentication is not configured." }, { status: 503 });
  const jar = await cookies();
  const client = createServerClient(url, key, {
    cookies: {
      getAll: () => jar.getAll(),
      setAll: (values) => values.forEach(({ name, value, options }) => jar.set(name, value, options)),
    },
  });
  const { data: { user }, error } = await client.auth.getUser();
  if (error || !user) return Response.json({ error: "Sign in required." }, { status: 401 });
  const { data: { session } } = await client.auth.getSession();
  if (!session) return Response.json({ error: "Sign in required." }, { status: 401 });
  const { path } = await context.params;
  if (!path.length || !["generation", "emails", "prospects", "campaigns", "batches", "settings", "providers"].includes(path[0]) || path.some(p => !/^[a-zA-Z0-9_-]+$/.test(p))) {
    return Response.json({ error: "Invalid route." }, { status: 400 });
  }
  const target = new URL(`/api/v1/${path.join("/")}`, process.env.BACKEND_URL || "http://localhost:8000");
  target.search = new URL(request.url).search;
  const headers = new Headers({ Authorization: `Bearer ${session.access_token}` });
  const contentType = request.headers.get("content-type");
  if (contentType) headers.set("content-type", contentType);
  try {
    const response = await fetch(target, { method: request.method, headers, cache: "no-store", body: ["GET", "HEAD"].includes(request.method) ? undefined : await request.arrayBuffer() });
    const resultHeaders = new Headers();
    for (const name of ["content-type", "content-disposition"]) {
      const value = response.headers.get(name);
      if (value) resultHeaders.set(name, value);
    }
    return new Response(response.body, { status: response.status, headers: resultHeaders });
  } catch {
    return Response.json({ error: "Backend unavailable." }, { status: 503 });
  }
}

export { forward as GET, forward as POST, forward as PATCH, forward as PUT, forward as DELETE };
