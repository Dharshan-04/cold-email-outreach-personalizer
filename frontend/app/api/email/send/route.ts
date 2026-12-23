type SendPayload = { to?: unknown; subject?: unknown; body?: unknown };

function validEmail(value: unknown): value is string {
  return typeof value === "string" && value.length <= 320 &&
    /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
}

function validText(value: unknown, max: number): value is string {
  return typeof value === "string" && value.trim().length > 0 && value.length <= max;
}

async function verifiedUser(token: string): Promise<boolean> {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
  if (!url || !key) return false;
  try {
    const response = await fetch(`${url}/auth/v1/user`, {
      headers: { apikey: key, Authorization: `Bearer ${token}` },
      cache: "no-store",
      signal: AbortSignal.timeout(8000),
    });
    return response.ok;
  } catch {
    return false;
  }
}

export async function POST(request: Request) {
  const token = request.headers.get("authorization")?.match(/^Bearer\s+(.+)$/i)?.[1];
  if (!token || !(await verifiedUser(token))) {
    return Response.json({ error: "Sign in with a valid account before sending." }, { status: 401 });
  }
  const webhook = process.env.N8N_EMAIL_WEBHOOK_URL;
  const secret = process.env.N8N_EMAIL_WEBHOOK_SECRET;
  if (!webhook || !secret) {
    return Response.json({ error: "Email sending is not configured. Add the n8n webhook settings." }, { status: 503 });
  }
  const idempotencyKey = request.headers.get("idempotency-key");
  if (!idempotencyKey || !/^[a-zA-Z0-9-]{16,80}$/.test(idempotencyKey)) {
    return Response.json({ error: "A valid send request ID is required." }, { status: 400 });
  }
  let payload: SendPayload;
  try { payload = await request.json(); } catch {
    return Response.json({ error: "Invalid email request." }, { status: 400 });
  }
  if (!validEmail(payload.to) || !validText(payload.subject, 998) || !validText(payload.body, 20000)) {
    return Response.json({ error: "Enter a valid recipient, subject, and message." }, { status: 422 });
  }
  try {
    const result = await fetch(webhook, {
      method: "POST",
      headers: { "content-type": "application/json", "x-outreach-secret": secret, "idempotency-key": idempotencyKey },
      body: JSON.stringify({ to: payload.to.trim(), subject: payload.subject.trim(), body: payload.body }),
      cache: "no-store",
      signal: AbortSignal.timeout(15000),
    });
    if (!result.ok) return Response.json({ error: "n8n could not confirm the email send." }, { status: 502 });
    return Response.json({ sent: true });
  } catch {
    return Response.json({ error: "Send status is unknown. Check n8n execution history before retrying." }, { status: 504 });
  }
}
