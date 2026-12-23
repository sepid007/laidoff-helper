import { useEffect, useState } from "react";
import { Profile, getProfile } from "./api";
import Checklist from "./components/Checklist";
import FileUpload from "./components/FileUpload";
import ProfileForm from "./components/ProfileForm";

export default function App() {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getProfile()
      .then((saved) => setProfile(saved))
      .catch((err) => {
        setError(err instanceof Error ? err.message : "Could not load profile");
      })
      .finally(() => setReady(true));
  }, []);

  if (!ready) {
    return (
      <main>
        <h1>LaidOff Helper</h1>
        <p>Loading...</p>
      </main>
    );
  }

  return (
    <main>
      <h1>LaidOff Helper</h1>
      <p>Keep your profile, termination papers, and first-week tasks in one place.</p>
      {error ? <p className="error">{error}</p> : null}
      <ProfileForm initial={profile} onSaved={setProfile} />
      {profile ? (
        <>
          <FileUpload />
          <Checklist />
        </>
      ) : (
        <p className="hint">Save a profile with your name first.</p>
      )}
    </main>
  );
}
