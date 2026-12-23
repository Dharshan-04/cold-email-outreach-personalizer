"use client";

import { useState } from "react";
import { saveDraft, requestRevision, requestQuality, draftText, downloadDraft, type Draft, type Quality } from "@/lib/draft-actions";
import { sendEmail } from "@/lib/send-email";
export type { Draft } from "@/lib/draft-actions";

type Props = { draft: Draft; onChange: (draft: Draft) => void; campaignId?: string };

function useDraftActions({ draft, onChange, campaignId }: Props) {
  const [status, setStatus] = useState("");
  const [instruction, setInstruction] = useState("Make it clearer and more natural.");
  const [busy, setBusy] = useState(false);
  const [original, setOriginal] = useState<Draft | null>(null);
  const [quality, setQuality] = useState<Quality | null>(null);
  const [recipient, setRecipient] = useState("");
  const [requestId, setRequestId] = useState("");

  async function run(action: () => Promise<void>) {
    setBusy(true);
    try { await action(); } catch (error) {
      setStatus(error instanceof Error ? error.message : "Operation failed.");
    } finally { setBusy(false); }
  }
  const save = () => run(async () => {
    const saved = await saveDraft(draft, campaignId);
    if (saved) onChange(saved);
    setStatus("Saved.");
  });
  const rewrite = () => run(async () => {
    const revision = await requestRevision(draft, instruction);
    setOriginal(draft); onChange(revision);
    setStatus("Revision created. The original remains in history.");
  });
  const checkQuality = () => run(async () => {
    setQuality(await requestQuality(draft)); setStatus("");
  });
  const copy = () => run(async () => {
    await navigator.clipboard.writeText(draftText(draft)); setStatus("Copied.");
  });
  const send = () => run(async () => {
    const id = requestId || crypto.randomUUID();
    setRequestId(id);
    await sendEmail({ to: recipient, subject: draft.subject, body: draft.email_body, requestId: id });
    setRequestId("");
    setStatus("Email sent through n8n.");
  });
  function changeDraft(next: Draft) {
    setRequestId("");
    onChange(next);
  }
  function changeRecipient(value: string) {
    setRequestId("");
    setRecipient(value);
  }
  return { status, instruction, setInstruction, busy, original, setOriginal, quality, recipient,
    changeRecipient, changeDraft, save, rewrite, checkQuality, copy, send };
}

export function DraftEditor(props: Props) {
  const { draft, onChange } = props;
  const actions = useDraftActions(props);
  return <>
    <p className="provider">Model: {draft.provider_metadata.provider} / {draft.provider_metadata.model}</p>
    {draft.save_warning && <p role="alert" className="error">{draft.save_warning}</p>}
    <label>Subject<input value={draft.subject} onChange={e => actions.changeDraft({ ...draft, subject: e.target.value })} /></label>
    <label>Email<textarea className="email" value={draft.email_body} onChange={e => actions.changeDraft({ ...draft, email_body: e.target.value })} /></label>
    <label>Follow-up<textarea value={draft.follow_up} onChange={e => actions.changeDraft({ ...draft, follow_up: e.target.value })} /></label>
    <label>Recipient email<input type="email" required value={actions.recipient} onChange={e => actions.changeRecipient(e.target.value)} placeholder="name@company.com" /></label>
    <div className="actions">
      <button disabled={!draft.id || actions.busy} onClick={actions.save}>Save edits</button>
      <button onClick={actions.copy}>Copy</button><button onClick={() => downloadDraft(draft)}>Download</button>
      <button className="primary" disabled={!actions.recipient || actions.busy} onClick={actions.send}>Send email</button>
    </div>
    {actions.status && <p role="status">{actions.status}</p>}
    <label>Rewrite instruction<textarea rows={3} value={actions.instruction} maxLength={1000} onChange={e => actions.setInstruction(e.target.value)} /></label>
    <button className="secondary" disabled={!draft.id || actions.busy || !!draft.save_warning} onClick={actions.rewrite}>Create revision</button>
    <button className="secondary" disabled={!draft.id || actions.busy || !!draft.save_warning} onClick={actions.checkQuality}>Check quality</button>
    <DraftDetails draft={draft} quality={actions.quality} original={actions.original} restore={() => {
      if (actions.original) onChange(actions.original);
      actions.setOriginal(null);
    }} />
  </>;
}

function DraftDetails({ draft, quality, original, restore }: { draft: Draft; quality: Quality | null; original: Draft | null; restore: () => void }) {
  return <>
    {quality && <section><h2>Quality {quality.score}/100 · {quality.label}</h2><p>{quality.word_count} words</p><ul>{quality.issues.map((issue, i) => <li key={i}>{issue}</li>)}</ul></section>}
    {original && <details><summary>Compare original</summary><p>{original.subject}</p><pre className="comparison">{original.email_body}</pre><button onClick={restore}>Restore original</button></details>}
    {!!draft.personalisation_points?.length && <section><h2>Profile evidence</h2><ul>{draft.personalisation_points.map((p, i) => <li key={i}>{p}</li>)}</ul></section>}
    {!!draft.assumptions_or_missing_information?.length && <section><h2>Missing information</h2><ul>{draft.assumptions_or_missing_information.map((p, i) => <li key={i}>{p}</li>)}</ul></section>}
  </>;
}
