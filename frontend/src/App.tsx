import { useCallback, useEffect, useRef, useState } from "react";
import { Session, getSession, logOut, setSessionEndedHandler } from "./api";
import AuthPage from "./components/auth/AuthPage";
import SignedIn, { SECTIONS } from "./components/SignedIn";
import StatusMessage from "./components/shared/StatusMessage";

const AUTH_PAGES = ["#login", "#signup", "#reset", "#confirm"];
const HOME = "#profile";
const SIGNED_OUT = "You were signed out. Log in to continue.";

function page(hash: string) {
  return hash.split("?")[0];
}

export default function App() {
  const [session, setSession] = useState<Session | null>(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [hash, setHash] = useState(window.location.hash);
  const wanted = useRef(HOME);

  const replaceHash = useCallback((next: string) => {
    window.history.replaceState(null, "", next);
    setHash(next);
  }, []);

  const loadSession = useCallback(async () => {
    setError("");
    try {
      setSession(await getSession());
    } catch {
      setSession(null);
      setError("Dorood could not be reached. Check that it is running, then try again.");
    }
  }, []);

  useEffect(() => {
    void loadSession();
    setSessionEndedHandler(() => {
      setNotice(SIGNED_OUT);
      setSession((current) => ({ signed_in: false, email_enabled: current?.email_enabled ?? false }));
    });
    const syncHash = () => setHash(window.location.hash);
    // A page the browser kept in memory may belong to a session that has ended
    const restored = (event: PageTransitionEvent) => {
      if (event.persisted) {
        setSession(null);
        void loadSession();
      }
    };
    // Another tab may have logged out or signed in as someone else
    const returned = () => {
      if (document.visibilityState === "visible") {
        getSession().then(setSession, () => undefined);
      }
    };
    window.addEventListener("hashchange", syncHash);
    window.addEventListener("popstate", syncHash);
    window.addEventListener("sectionchange", syncHash);
    window.addEventListener("pageshow", restored);
    document.addEventListener("visibilitychange", returned);
    return () => {
      setSessionEndedHandler(() => undefined);
      window.removeEventListener("hashchange", syncHash);
      window.removeEventListener("popstate", syncHash);
      window.removeEventListener("sectionchange", syncHash);
      window.removeEventListener("pageshow", restored);
      document.removeEventListener("visibilitychange", returned);
    };
  }, [loadSession]);

  const signedIn = session?.signed_in ?? null;
  const onAuthPage = AUTH_PAGES.includes(page(hash));

  useEffect(() => {
    if (signedIn === false && !onAuthPage) {
      wanted.current = SECTIONS.includes(page(hash)) ? hash : HOME;
      replaceHash("#login");
    }
    if (signedIn && ["#login", "#signup"].includes(page(hash))) {
      replaceHash(HOME);
    }
  }, [signedIn, onAuthPage, hash, replaceHash]);

  async function handleSignedIn() {
    setNotice("");
    replaceHash(wanted.current);
    wanted.current = HOME;
    setSession(null);
    await loadSession();
  }

  async function handleLogOut() {
    setError("");
    try {
      await logOut();
    } catch {
      setError("Could not log out. You are still signed in. Try again.");
      return;
    }
    setNotice("");
    wanted.current = HOME;
    replaceHash("#login");
    setSession({ signed_in: false, email_enabled: session?.email_enabled ?? false });
  }

  if (!session) {
    return (
      <main className="auth-page">
        {error ? (
          <StatusMessage kind="error" message={error} onRetry={() => void loadSession()} />
        ) : (
          <StatusMessage kind="loading" message="Loading..." />
        )}
      </main>
    );
  }

  if (onAuthPage && !(session.signed_in && ["#login", "#signup"].includes(page(hash)))) {
    return (
      <AuthPage
        hash={hash}
        emailEnabled={session.email_enabled}
        notice={notice}
        onSignedIn={handleSignedIn}
        onPasswordChanged={(message) => {
          setNotice(message);
          setSession({ ...session, signed_in: false });
          replaceHash("#login");
        }}
      />
    );
  }

  if (!session.signed_in) {
    return null; // The effect above is changing the address to login
  }

  return (
    <SignedIn key={session.email} email={session.email ?? ""} error={error} onLogOut={() => void handleLogOut()} />
  );
}
