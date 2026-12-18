"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { AuthPanel } from "../auth-panel";

type Brand = { company_name: string; product_description: string; target_audience: string; brand_voice: string; avoided_terms: string[] };
const empty: Brand = { company_name: "", product_description: "", target_audience: "", brand_voice: "", avoided_terms: [] };
export default function SettingsPage() { return <AuthPanel><SettingsWorkspace /></AuthPanel>; }
function SettingsWorkspace() {
  const [brand, setBrand] = useState<Brand>(empty);
  const [status, setStatus] = useState("");
  useEffect(() => {
    fetch("/api/workspace/settings/brand-voice").then(async response => {
      if (!response.ok) throw new Error();
      setBrand(await response.json());
    }).catch(() => setStatus("Could not load brand settings."));
  }, []);
  async function save(event: FormEvent) {
    event.preventDefault();
    try {
      const response = await fetch("/api/workspace/settings/brand-voice", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(brand) });
      if (!response.ok) throw new Error();
      setBrand(await response.json()); setStatus("Brand settings saved.");
    } catch { setStatus("Could not save settings."); }
  }
  return <main className="shell"><aside className="sidebar"><div className="brand">COP</div><nav><Link className="nav-item" href="/">Generate</Link><Link className="nav-item" href="/bulk">Bulk</Link><Link className="nav-item" href="/history">History</Link><Link className="nav-item active" href="/settings">Settings</Link></nav></aside>
    <section className="workspace"><header><h1>Brand settings</h1></header><form className="panel" onSubmit={save}>
      {([['company_name','Company'], ['product_description','Product description'], ['target_audience','Target audience'], ['brand_voice','Brand voice']] as const).map(([field, label]) => <label key={field}>{label}<textarea value={brand[field]} onChange={event => setBrand({ ...brand, [field]: event.target.value })} /></label>)}
      <label>Terms to avoid, separated by commas<input value={brand.avoided_terms.join(",")} onChange={event => setBrand({ ...brand, avoided_terms: event.target.value.split(",").map(s => s.trim()) })} /></label>
      <button className="primary">Save settings</button>{status && <p role="status">{status}</p>}
    </form></section></main>;
}
