export type Draft = {
  id?: string;
  save_warning?: string | null;
  subject: string;
  email_body: string;
  follow_up: string;
  personalisation_points?: string[];
  assumptions_or_missing_information?: string[];
  provider_metadata: { provider: string; model: string };
};
export type Quality = { score: number; label: string; issues: string[]; word_count: number };

async function send(path: string, method: string, body?: unknown) {
  const response = await fetch(`/api/workspace/${path}`, {
    method, headers: { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) throw new Error("Operation failed. Your edits remain here.");
  return response;
}

export async function saveDraft(draft: Draft, campaignId?: string): Promise<Draft | undefined> {
  if (!draft.id) throw new Error("Draft ID is missing.");
  const fields = { subject: draft.subject, email_body: draft.email_body, follow_up: draft.follow_up };
  if (!draft.save_warning) {
    await send(`emails/${draft.id}`, "PATCH", fields);
    return;
  }
  const response = await send("emails", "POST", {
    ...fields, id: draft.id, ...draft.provider_metadata, campaign_id: campaignId || null,
    personalisation_points: draft.personalisation_points || [],
    assumptions_or_missing_information: draft.assumptions_or_missing_information || [],
  });
  return response.json();
}

export async function requestRevision(draft: Draft, instruction: string): Promise<Draft> {
  if (!draft.id || draft.save_warning) throw new Error("Save the draft first.");
  await saveDraft(draft);
  const response = await send(`emails/${draft.id}/rewrite`, "POST", {
    instruction, provider: draft.provider_metadata.provider,
  });
  return response.json();
}

export async function requestQuality(draft: Draft): Promise<Quality> {
  if (!draft.id || draft.save_warning) throw new Error("Save the draft first.");
  await saveDraft(draft);
  return (await send(`emails/${draft.id}/quality-check`, "POST")).json();
}

export function draftText(draft: Draft): string {
  return `${draft.subject}\n\n${draft.email_body}\n\nFollow-up\n${draft.follow_up}`;
}

export function downloadDraft(draft: Draft) {
  const url = URL.createObjectURL(new Blob([draftText(draft)], { type: "text/plain;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = "outreach-draft.txt";
  link.click();
  URL.revokeObjectURL(url);
}
