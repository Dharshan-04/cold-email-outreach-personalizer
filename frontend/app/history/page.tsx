"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AuthPanel } from "../auth-panel";
import { DraftEditor, type Draft } from "../draft-editor";

type Saved = { id: string; subject: string; body: string; follow_up: string; provider: string; model: string; personalisation_points?: string[]; assumptions?: string[] };
const toDraft = (row: Saved): Draft => ({ id: row.id, subject: row.subject, email_body: row.body, follow_up: row.follow_up, provider_metadata: { provider: row.provider, model: row.model }, personalisation_points: row.personalisation_points, assumptions_or_missing_information: row.assumptions });

export default function HistoryPage() {
  return <AuthPanel><HistoryWorkspace /></AuthPanel>;
}

function HistoryWorkspace() {
  const [rows, setRows] = useState<Saved[]>([]);
  const [offset, setOffset] = useState(0);
  const [selected, setSelected] = useState<Draft | null>(null);
  const [status, setStatus] = useState("");
  useEffect(() => {
    let active = true;
    fetch(`/api/workspace/emails?limit=20&offset=${offset}`).then(async response => {
      if (!response.ok) throw new Error("Could not load history.");
      const data = await response.json();
      if (active) { setRows(data.items); setStatus(""); }
    }).catch(() => { if (active) setStatus("Could not load history."); });
    return () => { active = false; };
  }, [offset]);
  async function remove(id: string) {
    if (!window.confirm("Delete this saved draft?")) return;
    const response = await fetch(`/api/workspace/emails/${id}`, { method: "DELETE" });
    if (!response.ok) { setStatus("Delete failed."); return; }
    setRows(current => current.filter(row => row.id !== id));
    if (selected?.id === id) setSelected(null);
    setStatus("Draft deleted.");
  }
  return <main className="shell"><aside className="sidebar"><div className="brand">COP</div><nav><Link className="nav-item" href="/">Generate</Link><Link className="nav-item" href="/bulk">Bulk</Link><Link className="nav-item active" href="/history">History</Link></nav></aside>
    <section className="workspace"><header><p className="eyebrow">Workspace</p><h1>Draft history</h1></header><div className="grid"><article className="panel result">
      {status && <p role="status">{status}</p>}{rows.length === 0 && <p>No drafts on this page.</p>}
      {rows.map(row => <div className="actions" key={row.id}><button className="secondary" onClick={() => setSelected(toDraft(row))}>{row.subject}</button><button onClick={() => remove(row.id)}>Delete</button></div>)}
      <div className="actions"><button disabled={!offset} onClick={() => setOffset(Math.max(0, offset - 20))}>Previous</button><button disabled={rows.length < 20} onClick={() => setOffset(offset + 20)}>Next</button></div>
    </article><article className="panel result">{selected ? <DraftEditor key={selected.id} draft={selected} onChange={setSelected} /> : <p>Select a draft to view it.</p>}</article></div></section></main>;
}
