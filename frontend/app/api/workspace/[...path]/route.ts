async function forward(request: Request, context: { params: Promise<{ path: string[] }> }) {
  const authorization = request.headers.get("authorization") || "";
  const accessToken = authorization.match(/^Bearer\s+(.+)$/i)?.[1];
  if (!accessToken) return Response.json({ error: "Sign in required." }, { status: 401 });
  const { path } = await context.params;
  if (!path.length || !["generation", "emails", "prospects", "campaigns", "batches", "settings", "providers"].includes(path[0]) || path.some(p => !/^[a-zA-Z0-9_-]+$/.test(p))) {
    return Response.json({ error: "Invalid route." }, { status: 400 });
  }
  const target = new URL(`/api/v1/${path.join("/")}`, process.env.BACKEND_URL || "http://localhost:8000");
  target.search = new URL(request.url).search;
  const headers = new Headers({ Authorization: `Bearer ${accessToken}` });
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
