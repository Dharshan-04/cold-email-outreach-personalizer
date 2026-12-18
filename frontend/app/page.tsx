"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { AuthPanel } from "./auth-panel";
import { DraftEditor, type Draft } from "./draft-editor";

export default function Home() {
  return <AuthPanel><GenerationWorkspace /></AuthPanel>;
}

function GenerationWorkspace() {
  const [profileText, setProfileText] = useState("");
  const [senderContext, setSenderContext] = useState("");
  const [provider, setProvider] = useState("groq");
  const [fallback, setFallback] = useState("");
  const [tone, setTone] = useState("Professional");
  const [goal, setGoal] = useState("Start a conversation");
  const [useBrand, setUseBrand] = useState(false);
  const [campaigns, setCampaigns] = useState<{ id: string; name: string; goal: string; tone: string; sender_context: string }[]>([]);
  const [campaignId, setCampaignId] = useState("");
  useEffect(() => {
    fetch("/api/workspace/campaigns").then(response => response.ok ? response.json() : null)
      .then(data => { if (data) setCampaigns(data.items); }).catch(() => {});
  }, []);
  const [result, setResult] = useState<Draft | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function generate(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        "/api/workspace/generation/emails",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            profile_text: profileText,
            sender_context: senderContext,
            provider,
            fallback_provider: fallback && fallback !== provider ? fallback : null,
            campaign_id: campaignId || null,
            tone,
            goal,
            use_brand_voice: useBrand,
          }),
        },
      );
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error?.message || data.error || "Generation failed");
      }
      setResult(data);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Generation failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="shell">
      <aside className="sidebar">
        <div className="brand">COP</div>
        <nav aria-label="Primary navigation">
          <button className="nav-item active">Generate</button>
          <Link className="nav-item" href="/bulk">Bulk</Link>
          <Link className="nav-item" href="/history">History</Link>
          <Link className="nav-item" href="/settings">Settings</Link>
          <Link className="nav-item" href="/campaigns">Campaigns</Link>
        </nav>
      </aside>
      <section className="workspace">
        <header>
          <p className="eyebrow">Workspace</p>
          <h1>Cold outreach</h1>
        </header>
        <div className="grid">
          <form className="panel" onSubmit={generate}>
            <label>Campaign<select value={campaignId} onChange={event => {
              const id = event.target.value; setCampaignId(id);
              const campaign = campaigns.find(item => item.id === id);
              if (campaign) { setGoal(campaign.goal); setTone(campaign.tone); setSenderContext(campaign.sender_context); }
            }}><option value="">No campaign</option>{campaigns.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
            <label>
              Prospect profile
              <textarea value={profileText} onChange={(event) => setProfileText(event.target.value)} minLength={10} maxLength={20000} required />
            </label>
            <label>
              Sender and offer context
              <textarea value={senderContext} onChange={(event) => setSenderContext(event.target.value)} maxLength={10000} />
            </label>
            <div className="fields">
              <label>Provider<select value={provider} onChange={(event) => setProvider(event.target.value)}><option>openai</option><option>mistral</option><option>groq</option><option>gemini</option></select></label>
              <label>Tone<select value={tone} onChange={(event) => setTone(event.target.value)}><option>Professional</option><option>Friendly</option><option>Conversational</option><option>Confident</option><option>Warm</option></select></label>
            </div>
            <label>Fallback provider<select value={fallback} onChange={event => setFallback(event.target.value)}><option value="">Disabled</option>{["openai", "mistral", "groq", "gemini"].filter(p => p !== provider).map(p => <option key={p}>{p}</option>)}</select></label>
            {fallback && fallback !== provider && <p>Transient failures may use {fallback} and incur its provider charges.</p>}
            <label>
              Goal
              <input value={goal} onChange={(event) => setGoal(event.target.value)} />
            </label>
            <label className="check"><input type="checkbox" checked={useBrand} onChange={event => setUseBrand(event.target.checked)} /> Use saved brand settings</label>
            {error && <p className="error" role="alert">{error}</p>}
            <button className="primary" disabled={loading} type="submit">{loading ? "Generating..." : "Generate outreach"}</button>
          </form>
          <article className="panel result" aria-live="polite">
            {!result ? <div className="empty"><span>Draft preview</span><p>Your generated subject, email and follow-up will appear here.</p></div> : <DraftEditor draft={result} onChange={setResult} campaignId={campaignId} />}
          </article>
        </div>
      </section>
    </main>
  );
}
