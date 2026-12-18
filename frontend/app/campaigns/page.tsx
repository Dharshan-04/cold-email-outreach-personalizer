"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { AuthPanel } from "../auth-panel";

type Campaign = { id: string; name: string; goal: string; tone: string; sender_context: string };
export default function CampaignsPage() { return <AuthPanel><CampaignWorkspace /></AuthPanel>; }
function CampaignWorkspace() {
  const [items, setItems] = useState<Campaign[]>([]);
  const [name, setName] = useState("");
  const [goal, setGoal] = useState("Start a conversation");
  const [tone, setTone] = useState("Professional");
  const [sender, setSender] = useState("");
  const [status, setStatus] = useState("");
  useEffect(() => {
    fetch("/api/workspace/campaigns").then(async response => {
      if (!response.ok) throw new Error();
      setItems((await response.json()).items);
    }).catch(() => setStatus("Could not load campaigns."));
  }, []);
  async function create(event: FormEvent) {
    event.preventDefault();
    try {
      const response = await fetch("/api/workspace/campaigns", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name, goal, tone, sender_context: sender }) });
      if (!response.ok) throw new Error();
      const item: Campaign = await response.json();
      setItems(current => [item, ...current]); setName(""); setStatus("Campaign created.");
    } catch { setStatus("Could not create campaign."); }
  }
  async function remove(id: string) {
    if (!window.confirm("Delete this campaign?")) return;
    const response = await fetch(`/api/workspace/campaigns/${id}`, { method: "DELETE" });
    if (!response.ok) { setStatus("Could not delete campaign."); return; }
    setItems(current => current.filter(item => item.id !== id)); setStatus("Campaign deleted.");
  }
  return <main className="shell"><aside className="sidebar"><div className="brand">COP</div><nav><Link className="nav-item" href="/">Generate</Link><Link className="nav-item" href="/bulk">Bulk</Link><Link className="nav-item" href="/history">History</Link><Link className="nav-item" href="/settings">Settings</Link><Link className="nav-item active" href="/campaigns">Campaigns</Link></nav></aside>
    <section className="workspace"><header><h1>Campaigns</h1></header><div className="grid"><form className="panel" onSubmit={create}>
      <label>Name<input required maxLength={200} value={name} onChange={e => setName(e.target.value)} /></label>
      <label>Goal<input required minLength={2} maxLength={100} value={goal} onChange={e => setGoal(e.target.value)} /></label>
      <label>Tone<input required minLength={2} maxLength={50} value={tone} onChange={e => setTone(e.target.value)} /></label>
      <label>Sender context<textarea maxLength={10000} value={sender} onChange={e => setSender(e.target.value)} /></label>
      <button className="primary">Create campaign</button>{status && <p role="status">{status}</p>}
    </form><article className="panel result">{items.length === 0 && <p>No campaigns yet.</p>}{items.map(item => <section key={item.id}><h2>{item.name}</h2><p>{item.goal} · {item.tone}</p><button onClick={() => remove(item.id)}>Delete</button></section>)}</article></div></section></main>;
}
