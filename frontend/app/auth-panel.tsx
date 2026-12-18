"use client";

import { FormEvent, useEffect, useState } from "react";
import { browserClient } from "@/lib/supabase-browser";

export function AuthPanel({ children }: { children: React.ReactNode }) {
  const [signedIn, setSignedIn] = useState(false);
  const [ready, setReady] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    try {
      const client = browserClient();
      client.auth.getSession().then(({ data }) => { setSignedIn(!!data.session); setReady(true); });
      const { data } = client.auth.onAuthStateChange((_event, session) => { setSignedIn(!!session); setReady(true); });
      return () => data.subscription.unsubscribe();
    } catch {
      queueMicrotask(() => {
        setMessage("Configure Supabase to sign in.");
        setReady(true);
      });
    }
  }, []);
  async function authenticate(event: FormEvent, signup: boolean) {
    event.preventDefault();
    setBusy(true);
    try {
      const client = browserClient();
      const result = signup
        ? await client.auth.signUp({ email, password, options: { emailRedirectTo: `${window.location.origin}/auth/callback` } })
        : await client.auth.signInWithPassword({ email, password });
      setMessage(result.error?.message || (signup && !result.data.session ? "Check your email to confirm your account." : ""));
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Authentication failed.");
    } finally { setBusy(false); }
  }
  async function signInWithGoogle() {
    setBusy(true);
    try {
      const { error } = await browserClient().auth.signInWithOAuth({
        provider: "google", options: { redirectTo: `${window.location.origin}/auth/callback` },
      });
      if (error) setMessage(error.message);
    } catch (error) { setMessage(error instanceof Error ? error.message : "Sign in failed."); }
    finally { setBusy(false); }
  }
  if (!ready) return <p>Loading session…</p>;
  if (signedIn) return <>{children}<button className="signout" onClick={() => browserClient().auth.signOut()}>Sign out</button></>;
  return <main className="auth-page"><form className="panel" onSubmit={event => authenticate(event, false)}>
    <h1>Outreach workspace</h1>
    <label>Email<input type="email" required value={email} onChange={event => setEmail(event.target.value)} /></label>
    <label>Password<input type="password" required minLength={8} value={password} onChange={event => setPassword(event.target.value)} /></label>
    {message && <p role="status">{message}</p>}
    <button className="primary" disabled={busy}>Sign in</button>
    <button type="button" disabled={busy} onClick={event => authenticate(event, true)}>Create account</button>
    <button type="button" disabled={busy} onClick={signInWithGoogle}>Continue with Google</button>
  </form></main>;
}
