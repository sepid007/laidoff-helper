import { useEffect, useState } from "react";
import { Profile, getProfile } from "./api";
import Checklist from "./components/Checklist";
import FileUpload from "./components/FileUpload";
import ProfileForm from "./components/ProfileForm";
import StatusMessage from "./components/shared/StatusMessage";

export default function App() {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState("");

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
      <main>
        <header className="page-header">
          <h1>LaidOff Helper</h1>
        </header>
        <StatusMessage kind="loading" message="Loading..." />
      </main>
    );
  }

  return (
    <main>
      <header className="page-header">
        <h1>LaidOff Helper</h1>
        <p className="hint">Keep your profile, termination papers, and first-week tasks in one place.</p>
      </header>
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
        <div className="page-side">
          <ProfileForm initial={profile} onSaved={setProfile} />
        </div>
        <div className="page-main">
          {profile ? (
            <>
              <FileUpload />
              <Checklist />
            </>
          ) : (
            <StatusMessage kind="empty" message="Save a profile with your name first." />
          )}
        </div>
      </div>
    </main>
  );
}
