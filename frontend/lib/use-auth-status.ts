"use client";

import { useEffect, useState } from "react";
import { browserClient } from "@/lib/supabase-browser";

export function useAuthStatus() {
  const [signedIn, setSignedIn] = useState(false);
  const [ready, setReady] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    let active = true;
    let authChanged = false;
    try {
      const client = browserClient();
      const { data } = client.auth.onAuthStateChange((event, session) => {
        if (event === "INITIAL_SESSION") return;
        authChanged = true;
        setSignedIn(Boolean(session));
        setMessage("");
        setReady(true);
      });
      client.auth.getUser().then(({ data: result, error }) => {
        if (!active || authChanged) return;
        setSignedIn(Boolean(result.user && !error));
        setMessage(error ? "Your saved session expired. Sign in again." : "");
        setReady(true);
        if (error) void client.auth.signOut({ scope: "local" });
      }).catch(() => {
        if (!active || authChanged) return;
        setSignedIn(false);
        setMessage("Could not verify your session. Sign in again.");
        setReady(true);
      });
      return () => { active = false; data.subscription.unsubscribe(); };
    } catch {
      setMessage("Configure Supabase to sign in.");
      setReady(true);
      return () => { active = false; };
    }
  }, []);

  return { signedIn, ready, message };
}
