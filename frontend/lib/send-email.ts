import { browserClient } from "@/lib/supabase-browser";

type SendEmail = { to: string; subject: string; body: string; requestId: string };

export async function sendEmail(message: SendEmail): Promise<void> {
  const { data: { session } } = await browserClient().auth.getSession();
  if (!session?.access_token) throw new Error("Sign in before sending an email.");
  const response = await fetch("/api/email/send", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${session.access_token}`,
      "Content-Type": "application/json",
      "Idempotency-Key": message.requestId,
    },
    body: JSON.stringify({ to: message.to, subject: message.subject, body: message.body }),
  });
  if (response.ok) return;
  let error = "Email could not be sent.";
  try {
    const result: { error?: unknown } = await response.json();
    if (typeof result.error === "string") error = result.error;
  } catch { /* Keep the safe fallback. */ }
  throw new Error(error);
}
