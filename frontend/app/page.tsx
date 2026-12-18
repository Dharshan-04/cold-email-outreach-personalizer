"use client";

import { FormEvent, useState } from "react";
import { AuthPanel } from "./auth-panel";

type GeneratedEmail = {
  subject: string;
  email_body: string;
  follow_up: string;
  provider_metadata: { provider: string; model: string };
};

export default function Home() {
  const [profileText, setProfileText] = useState("");
  const [senderContext, setSenderContext] = useState("");
  const [provider, setProvider] = useState("groq");
  const [tone, setTone] = useState("Professional");
  const [goal, setGoal] = useState("Start a conversation");
  const [result, setResult] = useState<GeneratedEmail | null>(null);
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
            tone,
            goal,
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
    <AuthPanel><main className="shell">
      <aside className="sidebar">
        <div className="brand">COP</div>
        <nav aria-label="Primary navigation">
          <button className="nav-item active">Generate</button>
          <button className="nav-item" disabled>Bulk</button>
          <button className="nav-item" disabled>Rewrite</button>
          <button className="nav-item" disabled>Quality</button>
        </nav>
      </aside>
      <section className="workspace">
        <header>
          <p className="eyebrow">Workspace</p>
          <h1>Cold outreach</h1>
        </header>
        <div className="grid">
          <form className="panel" onSubmit={generate}>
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
            <label>
              Goal
              <input value={goal} onChange={(event) => setGoal(event.target.value)} />
            </label>
            {error && <p className="error" role="alert">{error}</p>}
            <button className="primary" disabled={loading} type="submit">{loading ? "Generating..." : "Generate outreach"}</button>
          </form>
          <article className="panel result" aria-live="polite">
            {!result ? <div className="empty"><span>Draft preview</span><p>Your generated subject, email and follow-up will appear here.</p></div> : <>
              <p className="provider">Model: {result.provider_metadata.provider} / {result.provider_metadata.model}</p>
              <label>Subject<input value={result.subject} onChange={(event) => setResult({ ...result, subject: event.target.value })} /></label>
              <label>Email<textarea className="email" value={result.email_body} onChange={(event) => setResult({ ...result, email_body: event.target.value })} /></label>
              <label>Follow-up<textarea value={result.follow_up} onChange={(event) => setResult({ ...result, follow_up: event.target.value })} /></label>
            </>}
          </article>
        </div>
      </section>
    </main></AuthPanel>
  );
}
