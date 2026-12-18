"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { AuthPanel } from "../auth-panel";
import { mappedCsv, prospectFields as fields } from "@/lib/csv-mapping";

type Preview = { columns: string[]; rows: Record<string, string>[] };
type Batch = { batch_id: string; succeeded: number; failed: number; results: { row_number: number; status: string; error_code?: string }[] };

export default function BulkPage() {
  const [preview, setPreview] = useState<Preview | null>(null);
  const [mapping, setMapping] = useState<Record<string, string>>({});
  const [provider, setProvider] = useState("groq");
  const [sender, setSender] = useState("");
  const [batch, setBatch] = useState<Batch | null>(null);
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);
  async function inspect(file?: File) {
    setPreview(null); setBatch(null); setStatus("");
    if (!file) return;
    const form = new FormData(); form.set("file", file);
    try {
      const response = await fetch("/api/workspace/batches/preview", { method: "POST", body: form });
      if (!response.ok) throw new Error("CSV could not be read. Check the file and limits.");
      const data: Preview = await response.json();
      setPreview(data);
      setMapping(Object.fromEntries(fields.map(field => [field, data.columns.find(c => c.trim().toLowerCase() === field) || ""])));
    } catch (error) { setStatus(error instanceof Error ? error.message : "Preview failed."); }
  }
  async function process(event: FormEvent) {
    event.preventDefault();
    if (!preview) return;
    if (!["name", "company", "role"].every(field => mapping[field])) { setStatus("Map name, company and role first."); return; }
    setBusy(true); setStatus(""); setBatch(null);
    try {
      const csv = mappedCsv(preview.rows, mapping);
      const form = new FormData();
      form.set("file", new Blob([csv], { type: "text/csv" }), "mapped.csv");
      form.set("provider", provider); form.set("sender_context", sender);
      const response = await fetch("/api/workspace/batches", { method: "POST", body: form });
      if (!response.ok) throw new Error("Batch processing failed.");
      setBatch(await response.json());
    } catch (error) { setStatus(error instanceof Error ? error.message : "Batch failed."); }
    finally { setBusy(false); }
  }
  async function exportBatch(failures = false) {
    if (!batch) return;
    const response = await fetch(`/api/workspace/batches/${batch.batch_id}/${failures ? "failures" : "export"}`);
    if (!response.ok) { setStatus("Export failed."); return; }
    const url = URL.createObjectURL(await response.blob());
    const link = document.createElement("a"); link.href = url; link.download = failures ? "batch-failures.csv" : "outreach-batch.csv"; link.click(); URL.revokeObjectURL(url);
  }
  return <AuthPanel><main className="shell"><aside className="sidebar"><div className="brand">COP</div><nav><Link className="nav-item" href="/">Generate</Link><Link className="nav-item active" href="/bulk">Bulk</Link></nav></aside>
    <section className="workspace"><header><p className="eyebrow">Workspace</p><h1>Bulk outreach</h1></header>
      <form className="panel" onSubmit={process}>
        <label>CSV file<input type="file" accept=".csv,text/csv" onChange={event => inspect(event.target.files?.[0])} /></label>
        {preview && <><h2>Map columns</h2>{fields.map(field => <label key={field}>{field}<select value={mapping[field] || ""} onChange={event => setMapping({ ...mapping, [field]: event.target.value })}><option value="">Unmapped</option>{preview.columns.map(column => <option key={column}>{column}</option>)}</select></label>)}
          <p>{preview.rows.length} rows. First row: {Object.values(preview.rows[0]).join(" · ")}</p>
          <label>Provider<select value={provider} onChange={event => setProvider(event.target.value)}>{["openai", "mistral", "groq", "gemini"].map(p => <option key={p}>{p}</option>)}</select></label>
          <label>Sender context<textarea value={sender} onChange={event => setSender(event.target.value)} /></label>
          <button className="primary" disabled={busy}>{busy ? "Processing…" : "Generate batch"}</button></>}
        {status && <p role="status">{status}</p>}
        {batch && <section><h2>{batch.succeeded} succeeded, {batch.failed} failed</h2><ul>{batch.results.map(row => <li key={row.row_number}>Row {row.row_number} · {row.status} {row.error_code}</li>)}</ul><button type="button" onClick={() => exportBatch()}>Export drafts</button>{batch.failed > 0 && <button type="button" onClick={() => exportBatch(true)}>Export failures</button>}</section>}
      </form></section></main></AuthPanel>;
}
