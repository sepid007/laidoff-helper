import { useEffect, useState } from "react";
import { Profile, getProfile } from "./api";
import Button from "./components/shared/Button";
import Checklist from "./components/Checklist";
import FileUpload from "./components/FileUpload";
import Journals from "./components/Journals";
import NavBar from "./components/NavBar";
import ProfileForm from "./components/ProfileForm";
import StatusMessage from "./components/shared/StatusMessage";

export default function App() {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState("");
  const [profileHidden, setProfileHidden] = useState(false);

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
      <>
        <NavBar onProfile={() => setProfileHidden(false)} />
        <main>
          <header className="page-header">
            <h1>LaidOff Helper</h1>
          </header>
          <StatusMessage kind="loading" message="Loading..." />
        </main>
      </>
    );
  }

  return (
    <>
      <NavBar onProfile={() => setProfileHidden(false)} />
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
      <div className={profileHidden ? "page-layout profile-hidden" : "page-layout"}>
        <div id="profile" className="page-side" hidden={profileHidden}>
          <Button
            type="button"
            variant="secondary"
            onClick={() => setProfileHidden(true)}
          >
            Hide profile
          </Button>
          <ProfileForm initial={profile} onSaved={setProfile} />
        </div>
        <div className="page-main">
          {profileHidden ? (
            <Button
              type="button"
              variant="secondary"
              onClick={() => setProfileHidden(false)}
            >
              Show profile
            </Button>
          ) : null}
          {profile ? (
            <>
              <FileUpload />
              <Checklist />
              <Journals />
            </>
          ) : (
            <StatusMessage kind="empty" message="Save a profile with your name first." />
          )}
        </div>
      </div>
    </main>
    </>
  );
}
