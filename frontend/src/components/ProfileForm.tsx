import { FormEvent, useState } from "react";
import { Profile, saveProfile } from "../api";
import Button from "./shared/Button";
import Field from "./shared/Field";
import PageHeader from "./shared/PageHeader";
import StatusMessage from "./shared/StatusMessage";

type Props = {
  initial: Profile | null;
  onSaved: (profile: Profile) => void;
  onHide?: () => void;
};

export default function ProfileForm({ initial, onSaved, onHide }: Props) {
  const [name, setName] = useState(initial?.name ?? "");
  const [lastEmployer, setLastEmployer] = useState(initial?.last_employer ?? "");
  const [lastDay, setLastDay] = useState(initial?.last_day_of_work ?? "");
  const [contact, setContact] = useState(initial?.contact_information ?? "");
  const [email, setEmail] = useState(initial?.email ?? "");
  const [notes, setNotes] = useState(initial?.notes ?? "");
  const [careerGoals, setCareerGoals] = useState(initial?.career_goals ?? "");
  const [preferredLocations, setPreferredLocations] = useState(initial?.preferred_locations ?? "");
  const [remotePreference, setRemotePreference] = useState(initial?.remote_preference ?? "");
  const [workAuthorization, setWorkAuthorization] = useState(initial?.work_authorization ?? "");
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(Boolean(initial));
  const [justSaved, setJustSaved] = useState(false);
  const [savedAt, setSavedAt] = useState(initial?.updated_at ?? "");
  const [saving, setSaving] = useState(false);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError("");
    setJustSaved(false);
    if (!name.trim()) {
      setError("Name is required");
      return;
    }
    setSaving(true);
    try {
      const profile = await saveProfile({
        name: name.trim(),
        last_employer: lastEmployer,
        last_day_of_work: lastDay,
        contact_information: contact,
        email,
        notes,
        career_goals: careerGoals,
        preferred_locations: preferredLocations,
        remote_preference: remotePreference,
        work_authorization: workAuthorization,
      });
      setName(profile.name);
      setLastEmployer(profile.last_employer ?? "");
      setLastDay(profile.last_day_of_work ?? "");
      setContact(profile.contact_information ?? "");
      setEmail(profile.email ?? "");
      setNotes(profile.notes ?? "");
      setCareerGoals(profile.career_goals ?? "");
      setPreferredLocations(profile.preferred_locations ?? "");
      setRemotePreference(profile.remote_preference ?? "");
      setWorkAuthorization(profile.work_authorization ?? "");
      setSaved(true);
      setJustSaved(true);
      setSavedAt(profile.updated_at ?? "");
      onSaved(profile);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save profile");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="profile-section">
      <PageHeader
        title="Profile"
        description="Save your name first. Other details are optional."
        actions={
          onHide ? (
            <Button type="button" variant="secondary" onClick={onHide}>
              Hide profile
            </Button>
          ) : null
        }
      />
      <form className="profile-form" onSubmit={handleSubmit}>
        <Field id="name" label="Name">
          <input id="name" value={name} onChange={(event) => setName(event.target.value)} />
        </Field>
        <Field id="last-employer" label="Last employer">
          <input
            id="last-employer"
            value={lastEmployer}
            onChange={(event) => setLastEmployer(event.target.value)}
          />
        </Field>
        <Field id="last-day" label="Last day of work">
          <input
            id="last-day"
            type="date"
            value={lastDay}
            onChange={(event) => setLastDay(event.target.value)}
          />
        </Field>
        <Field id="contact" label="Contact information">
          <input
            id="contact"
            value={contact}
            onChange={(event) => setContact(event.target.value)}
          />
        </Field>
        <Field id="email" label="Email address">
          <input
            id="email"
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
        </Field>
        <p className="hint">Reminders go to this address. Saving it treats it as verified.</p>
        <Field id="notes" label="Notes">
          <textarea
            id="notes"
            rows={3}
            value={notes}
            onChange={(event) => setNotes(event.target.value)}
          />
        </Field>
        <Field id="career-goals" label="Career goals">
          <textarea
            id="career-goals"
            rows={3}
            value={careerGoals}
            onChange={(event) => setCareerGoals(event.target.value)}
          />
        </Field>
        <Field id="preferred-locations" label="Preferred locations">
          <input
            id="preferred-locations"
            value={preferredLocations}
            onChange={(event) => setPreferredLocations(event.target.value)}
          />
        </Field>
        <Field id="remote-preference" label="Remote preference">
          <input
            id="remote-preference"
            value={remotePreference}
            onChange={(event) => setRemotePreference(event.target.value)}
          />
        </Field>
        <Field id="work-authorization" label="Work authorization">
          <input
            id="work-authorization"
            value={workAuthorization}
            onChange={(event) => setWorkAuthorization(event.target.value)}
          />
        </Field>
        <Button type="submit" disabled={saving}>
          Save profile
        </Button>
      </form>
      {saving ? <StatusMessage kind="loading" message="Saving profile..." /> : null}
      {justSaved ? <StatusMessage kind="notice" message="Profile saved." /> : null}
      {saved && !justSaved ? <p>Your profile is saved.</p> : null}
      {savedAt ? <p className="hint">Last saved {savedAt}</p> : null}
      {error ? <StatusMessage kind="error" className="error" message={error} /> : null}
    </div>
  );
}
