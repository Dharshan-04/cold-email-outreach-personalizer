"use client";

import { useGeneration } from "@/lib/use-generation";

type Workspace = ReturnType<typeof useGeneration>;
const providers = ["openai", "mistral", "groq", "gemini"];

export function GenerationForm({ workspace }: { workspace: Workspace }) {
  const { form, update, campaigns, selectCampaign, generate, error, loading } = workspace;
  return <form className="panel" onSubmit={generate}>
    <label>Campaign<select value={form.campaignId} onChange={e => selectCampaign(e.target.value)}>
      <option value="">No campaign</option>{campaigns.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
    </select></label>
    <label>Prospect profile<textarea required minLength={10} maxLength={20000} value={form.profile} onChange={e => update({ profile: e.target.value })} /></label>
    <label>Sender and offer context<textarea maxLength={10000} value={form.sender} onChange={e => update({ sender: e.target.value })} /></label>
    <div className="fields">
      <label>Provider<select value={form.provider} onChange={e => update({ provider: e.target.value, fallback: "" })}>
        {providers.map(p => <option key={p}>{p}</option>)}
      </select></label>
      <label>Tone<select value={form.tone} onChange={e => update({ tone: e.target.value })}>
        {["Professional", "Friendly", "Conversational", "Confident", "Warm"].map(t => <option key={t}>{t}</option>)}
      </select></label>
    </div>
    <label>Fallback provider<select value={form.fallback} onChange={e => update({ fallback: e.target.value })}>
      <option value="">Disabled</option>{providers.filter(p => p !== form.provider).map(p => <option key={p}>{p}</option>)}
    </select></label>
    {form.fallback && <p>Transient failures may use {form.fallback} and incur its provider charges.</p>}
    <label>Goal<input value={form.goal} onChange={e => update({ goal: e.target.value })} /></label>
    <label className="check"><input type="checkbox" checked={form.useBrand} onChange={e => update({ useBrand: e.target.checked })} /> Use saved brand settings</label>
    {error && <p className="error" role="alert">{error}</p>}
    <button className="primary" disabled={loading} type="submit">{loading ? "Generating..." : "Generate outreach"}</button>
  </form>;
}
