import { FormEvent, useEffect, useState } from "react";
import type { Draft } from "./draft-actions";

type Campaign = { id: string; name: string; goal: string; tone: string; sender_context: string };
const initial = { profile: "", sender: "", provider: "groq", fallback: "", tone: "Professional",
  goal: "Start a conversation", useBrand: false, campaignId: "" };
type Form = typeof initial;

async function generateDraft(form: Form): Promise<Draft> {
  const response = await fetch("/api/workspace/generation/emails", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ profile_text: form.profile, sender_context: form.sender,
      provider: form.provider, fallback_provider: form.fallback !== form.provider ? form.fallback || null : null,
      campaign_id: form.campaignId || null, tone: form.tone, goal: form.goal, use_brand_voice: form.useBrand }),
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error?.message || data.error || "Generation failed.");
  return data;
}

export function useGeneration() {
  const [form, setForm] = useState(initial);
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [result, setResult] = useState<Draft | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  useEffect(() => {
    fetch("/api/workspace/campaigns").then(r => r.ok ? r.json() : null)
      .then(data => { if (data) setCampaigns(data.items); }).catch(() => {});
  }, []);
  function update(values: Partial<Form>) { setForm(current => ({ ...current, ...values })); }
  function selectCampaign(id: string) {
    const campaign = campaigns.find(item => item.id === id);
    update(campaign ? { campaignId: id, goal: campaign.goal, tone: campaign.tone, sender: campaign.sender_context } : { campaignId: id });
  }
  async function generate(event: FormEvent) {
    event.preventDefault(); setLoading(true); setError("");
    try { setResult(await generateDraft(form)); }
    catch (caught) { setError(caught instanceof Error ? caught.message : "Generation failed."); }
    finally { setLoading(false); }
  }
  return { form, update, campaigns, selectCampaign, result, setResult, error, loading, generate };
}
