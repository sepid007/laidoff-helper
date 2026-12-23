import { FormEvent, useState } from "react";
import { Profile, saveProfile } from "../api";

type Props = {
  initial: Profile | null;
  onSaved: (profile: Profile) => void;
};

export default function ProfileForm({ initial, onSaved }: Props) {
  const [name, setName] = useState(initial?.name ?? "");
  const [lastEmployer, setLastEmployer] = useState(initial?.last_employer ?? "");
  const [lastDay, setLastDay] = useState(initial?.last_day_of_work ?? "");
  const [contact, setContact] = useState(initial?.contact_information ?? "");
  const [notes, setNotes] = useState(initial?.notes ?? "");
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(Boolean(initial));
  const [justSaved, setJustSaved] = useState(false);
  const [savedAt, setSavedAt] = useState(initial?.updated_at ?? "");

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError("");
    setJustSaved(false);
    if (!name.trim()) {
      setError("Name is required");
      return;
    }
    try {
      const profile = await saveProfile({
        name: name.trim(),
        last_employer: lastEmployer,
        last_day_of_work: lastDay,
        contact_information: contact,
        notes,
      });
      setName(profile.name);
      setLastEmployer(profile.last_employer ?? "");
      setLastDay(profile.last_day_of_work ?? "");
      setContact(profile.contact_information ?? "");
      setNotes(profile.notes ?? "");
      setSaved(true);
      setJustSaved(true);
      setSavedAt(profile.updated_at ?? "");
      onSaved(profile);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save profile");
    }
  }

  return (
    <section>
      <h2>Profile</h2>
      <p className="hint">Save your name first. Other details are optional.</p>
      <form onSubmit={handleSubmit}>
        <label htmlFor="name">Name</label>
        <input id="name" value={name} onChange={(event) => setName(event.target.value)} />
        <label htmlFor="last-employer">Last employer</label>
        <input
          id="last-employer"
          value={lastEmployer}
          onChange={(event) => setLastEmployer(event.target.value)}
        />
        <label htmlFor="last-day">Last day of work</label>
        <input
          id="last-day"
          type="date"
          value={lastDay}
          onChange={(event) => setLastDay(event.target.value)}
        />
        <label htmlFor="contact">Contact information</label>
        <input
          id="contact"
          value={contact}
          onChange={(event) => setContact(event.target.value)}
        />
        <label htmlFor="notes">Notes</label>
        <textarea
          id="notes"
          rows={3}
          value={notes}
          onChange={(event) => setNotes(event.target.value)}
        />
        <button type="submit">Save profile</button>
      </form>
      {justSaved ? <p>Profile saved.</p> : null}
      {saved && !justSaved ? <p>Your profile is saved.</p> : null}
      {savedAt ? <p className="hint">Last saved {savedAt}</p> : null}
      {error ? <p className="error">{error}</p> : null}
    </section>
  );
}
