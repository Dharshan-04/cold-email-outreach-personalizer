"use client";

import Link from "next/link";
import { AuthPanel } from "./auth-panel";
import { DraftEditor } from "./draft-editor";
import { GenerationForm } from "./generation-form";
import { useGeneration } from "@/lib/use-generation";

export default function Home() {
  return <AuthPanel><GenerationWorkspace /></AuthPanel>;
}

function GenerationWorkspace() {
  const workspace = useGeneration();
  return <main className="shell">
    <aside className="sidebar"><div className="brand">COP</div>
      <nav aria-label="Primary navigation">
        <Link className="nav-item active" href="/">Generate</Link>
        <Link className="nav-item" href="/bulk">Bulk</Link>
        <Link className="nav-item" href="/history">History</Link>
        <Link className="nav-item" href="/settings">Settings</Link>
        <Link className="nav-item" href="/campaigns">Campaigns</Link>
      </nav>
    </aside>
    <section className="workspace">
      <header><p className="eyebrow">Workspace</p><h1>Cold outreach</h1></header>
      <div className="grid">
        <GenerationForm workspace={workspace} />
        <article className="panel result" aria-live="polite">
          {workspace.result ? <DraftEditor draft={workspace.result} onChange={workspace.setResult} campaignId={workspace.form.campaignId} />
            : <div className="empty"><span>Draft preview</span><p>Your generated subject, email and follow-up will appear here.</p></div>}
        </article>
      </div>
    </section>
  </main>;
}
