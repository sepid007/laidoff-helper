import { useEffect, useState } from "react";
import { Profile, getProfile } from "../api";
import Checklist from "./Checklist";
import FileUpload from "./FileUpload";
import Calendar from "./Calendar";
import Money from "./Money";
import People from "./People";
import Jobs from "./Jobs";
import Journals from "./Journals";
import NavBar from "./NavBar";
import ProfileForm from "./ProfileForm";
import StatusMessage from "./shared/StatusMessage";

export const SECTIONS = ["#profile", "#files", "#checklist", "#journals", "#calendar", "#money", "#people", "#jobs"];

function currentSection() {
  const hash = window.location.hash.split("?")[0];
  return SECTIONS.includes(hash) ? hash : "#profile";
}

type SignedInProps = {
  email: string;
  error: string;
  onLogOut: () => void;
};

export default function SignedIn({ email, error: logOutError, onLogOut }: SignedInProps) {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState("");
  const [section, setSection] = useState(currentSection());

  useEffect(() => {
    const toTop = () => {
      window.scrollTo(0, 0);
    };
    const sync = () => {
      setSection(currentSection());
      toTop();
      window.requestAnimationFrame(toTop);
    };
    if ("scrollRestoration" in window.history) {
      window.history.scrollRestoration = "manual";
    }
    toTop();
    window.addEventListener("hashchange", sync);
    window.addEventListener("popstate", sync);
    window.addEventListener("sectionchange", sync);
    return () => {
      window.removeEventListener("hashchange", sync);
      window.removeEventListener("popstate", sync);
      window.removeEventListener("sectionchange", sync);
    };
  }, []);

  useEffect(() => {
    window.scrollTo(0, 0);
    const frame = window.requestAnimationFrame(() => window.scrollTo(0, 0));
    return () => window.cancelAnimationFrame(frame);
  }, [section, ready]);

  async function loadProfile() {
    setError("");
    setReady(false);
    try {
      setProfile(await getProfile());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load profile");
    } finally {
      setReady(true);
    }
  }

  useEffect(() => {
    void loadProfile();
  }, []);

  if (!ready) {
    return (
      <div className="app-shell">
        <NavBar email={email} onLogOut={onLogOut} />
        <main>
          <header className="page-header">
            <h1>LaidOff Helper</h1>
          </header>
          <StatusMessage kind="loading" message="Loading..." />
        </main>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <NavBar email={email} onLogOut={onLogOut} />
    <main
      className={
        section === "#profile"
          ? "profile-page"
          : section === "#files"
            ? "files-page"
            : section === "#checklist"
              ? "checklist-page"
              : section === "#journals"
                ? "journals-page"
                : section === "#calendar"
                  ? "calendar-page"
                  : section === "#money"
                    ? "money-page"
                    : section === "#people"
                      ? "people-page"
                      : undefined
      }
    >
      <header className="page-header">
        <h1>LaidOff Helper</h1>
        <p className="hint">Keep your profile, termination papers, and first-week tasks in one place.</p>
      </header>
      {logOutError ? <StatusMessage kind="error" className="error" message={logOutError} /> : null}
      {error ? (
        <StatusMessage
          kind="error"
          className="error"
          message={error}
          onRetry={() => {
            void loadProfile();
          }}
        />
      ) : null}
      <div className="page-layout">
        <div id="profile" className="page-side" hidden={section !== "#profile"}>
          <ProfileForm initial={profile} onSaved={setProfile} />
        </div>
        <div className="page-main" hidden={section === "#profile"}>
          {profile ? (
            <>
              <div hidden={section !== "#files"}>
                <FileUpload />
              </div>
              <div hidden={section !== "#checklist"}>
                <Checklist />
              </div>
              <div hidden={section !== "#journals"}>
                <Journals active={section === "#journals"} />
              </div>
              <div hidden={section !== "#calendar"}>
                <Calendar active={section === "#calendar"} />
              </div>
              <div id="money" hidden={section !== "#money"}>
                <Money active={section === "#money"} />
              </div>
              <div id="people" hidden={section !== "#people"}>
                <People active={section === "#people"} />
              </div>
              <div id="jobs" hidden={section !== "#jobs"}>
                <Jobs active={section === "#jobs"} />
              </div>
            </>
          ) : (
            <StatusMessage kind="empty" message="Save a profile with your name first." />
          )}
        </div>
      </div>
    </main>
    </div>
  );
}
