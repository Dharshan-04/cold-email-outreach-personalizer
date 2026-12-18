"use client";

import { useState } from "react";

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

export function DraftEditor({ draft, onChange, campaignId }: { draft: Draft; onChange: (draft: Draft) => void; campaignId?: string }) {
  const [status, setStatus] = useState("");
  const [instruction, setInstruction] = useState("Make it clearer and more natural.");
  const [busy, setBusy] = useState(false);
  const [original, setOriginal] = useState<Draft | null>(null);
  const [quality, setQuality] = useState<{ score: number; label: string; issues: string[]; word_count: number } | null>(null);
  const text = () => `${draft.subject}\n\n${draft.email_body}\n\nFollow-up\n${draft.follow_up}`;
  async function save() {
    if (!draft.id) return;
    try {
      if (draft.save_warning) {
        const response = await fetch("/api/workspace/emails", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ id: draft.id, subject: draft.subject, email_body: draft.email_body,
            follow_up: draft.follow_up, ...draft.provider_metadata, campaign_id: campaignId || null,
            personalisation_points: draft.personalisation_points || [],
            assumptions_or_missing_information: draft.assumptions_or_missing_information || [] }),
        });
        if (!response.ok) throw new Error("Save failed. Your edits remain here.");
        onChange(await response.json()); setStatus("Saved."); return;
      }
      const response = await fetch(`/api/workspace/emails/${draft.id}`, {
        method: "PATCH", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ subject: draft.subject, email_body: draft.email_body, follow_up: draft.follow_up }),
      });
      if (!response.ok) throw new Error("Save failed. Your edits remain here.");
      setStatus("Saved.");
    } catch (error) { setStatus(error instanceof Error ? error.message : "Save failed."); }
  }
  async function copy() {
    try { await navigator.clipboard.writeText(text()); setStatus("Copied."); }
    catch { setStatus("Clipboard unavailable."); }
  }
  function download() {
    const url = URL.createObjectURL(new Blob([text()], { type: "text/plain;charset=utf-8" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = "outreach-draft.txt";
    link.click();
    URL.revokeObjectURL(url);
  }
  async function rewrite() {
    if (!draft.id || draft.save_warning) return;
    setBusy(true);
    try {
      const saved = await fetch(`/api/workspace/emails/${draft.id}`, {
        method: "PATCH", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ subject: draft.subject, email_body: draft.email_body, follow_up: draft.follow_up }),
      });
      if (!saved.ok) throw new Error("Could not save the original draft.");
      const response = await fetch(`/api/workspace/emails/${draft.id}/rewrite`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ instruction, provider: draft.provider_metadata.provider }),
      });
      if (!response.ok) throw new Error("Rewrite failed. Your original is saved.");
      const revision: Draft = await response.json();
      setOriginal(draft);
      onChange(revision);
      setStatus("Revision created. The original remains in history.");
    } catch (error) { setStatus(error instanceof Error ? error.message : "Rewrite failed."); }
    finally { setBusy(false); }
  }
  async function checkQuality() {
    if (!draft.id || draft.save_warning) return;
    setBusy(true);
    try {
      const saved = await fetch(`/api/workspace/emails/${draft.id}`, {
        method: "PATCH", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ subject: draft.subject, email_body: draft.email_body, follow_up: draft.follow_up }),
      });
      if (!saved.ok) throw new Error("Could not save the draft.");
      const response = await fetch(`/api/workspace/emails/${draft.id}/quality-check`, { method: "POST" });
      if (!response.ok) throw new Error("Quality check failed.");
      setQuality(await response.json());
      setStatus("");
    } catch (error) { setStatus(error instanceof Error ? error.message : "Quality check failed."); }
    finally { setBusy(false); }
  }
  return <>
    <p className="provider">Model: {draft.provider_metadata.provider} / {draft.provider_metadata.model}</p>
    {draft.save_warning && <p role="alert" className="error">{draft.save_warning}</p>}
    <label>Subject<input value={draft.subject} onChange={event => onChange({ ...draft, subject: event.target.value })} /></label>
    <label>Email<textarea className="email" value={draft.email_body} onChange={event => onChange({ ...draft, email_body: event.target.value })} /></label>
    <label>Follow-up<textarea value={draft.follow_up} onChange={event => onChange({ ...draft, follow_up: event.target.value })} /></label>
    <div className="actions">
      <button disabled={!draft.id} onClick={save}>Save edits</button>
      <button onClick={copy}>Copy</button><button onClick={download}>Download</button>
    </div>
    {status && <p role="status">{status}</p>}
    <label>Rewrite instruction<input value={instruction} maxLength={1000} onChange={event => setInstruction(event.target.value)} /></label>
    <button className="secondary" disabled={!draft.id || busy || !!draft.save_warning} onClick={rewrite}>{busy ? "Working…" : "Create revision"}</button>
    <button className="secondary" disabled={!draft.id || busy || !!draft.save_warning} onClick={checkQuality}>Check quality</button>
    {quality && <section><h2>Quality {quality.score}/100 · {quality.label}</h2><p>{quality.word_count} words</p><ul>{quality.issues.map((issue, index) => <li key={index}>{issue}</li>)}</ul></section>}
    {original && <details><summary>Compare original</summary><p>{original.subject}</p><pre className="comparison">{original.email_body}</pre><button onClick={() => { onChange(original); setOriginal(null); }}>Restore original</button></details>}
    {!!draft.personalisation_points?.length && <section><h2>Profile evidence</h2><ul>{draft.personalisation_points.map((point, index) => <li key={index}>{point}</li>)}</ul></section>}
    {!!draft.assumptions_or_missing_information?.length && <section><h2>Missing information</h2><ul>{draft.assumptions_or_missing_information.map((point, index) => <li key={index}>{point}</li>)}</ul></section>}
  </>;
}
