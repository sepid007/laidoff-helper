import { FormEvent, useEffect, useRef, useState } from "react";
import Button from "../shared/Button";
import Field from "../shared/Field";
import StatusMessage from "../shared/StatusMessage";

type PasswordField = {
  label: string;
  autoComplete: "current-password" | "new-password";
  hint?: string;
};

type Props = {
  askEmail?: boolean;
  password?: PasswordField;
  action: string;
  onSubmit: (email: string, password: string) => Promise<void>;
};

const ERROR_ID = "auth-error";

export default function AuthForm({ askEmail = false, password: passwordField, action, onSubmit }: Props) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const errorBox = useRef<HTMLDivElement>(null);
  const shown = useRef(true);

  useEffect(() => {
    shown.current = true;
    return () => {
      shown.current = false;
    };
  }, []);

  useEffect(() => {
    if (error) {
      errorBox.current?.focus();
    }
  }, [error]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (busy) {
      return;
    }
    setBusy(true);
    setError("");
    try {
      await onSubmit(email, password);
    } catch (err) {
      if (shown.current) {
        setError(err instanceof Error ? err.message : "Something went wrong. Please try again.");
      }
    } finally {
      if (shown.current) {
        setPassword("");
        setBusy(false);
      }
    }
  }

  return (
    <form className="auth-form" onSubmit={submit} aria-describedby={error ? ERROR_ID : undefined} noValidate>
      {error ? (
        <div id={ERROR_ID} ref={errorBox} tabIndex={-1}>
          <StatusMessage kind="error" message={error} />
        </div>
      ) : null}
      {askEmail ? (
        <Field id="auth-email" label="Email">
          <input
            id="auth-email"
            type="email"
            autoComplete="username"
            autoCapitalize="none"
            spellCheck={false}
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
        </Field>
      ) : null}
      {passwordField ? (
        <Field id="auth-password" label={passwordField.label}>
          <input
            id="auth-password"
            type="password"
            autoComplete={passwordField.autoComplete}
            aria-describedby={passwordField.hint ? "auth-password-hint" : undefined}
            required
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
          {passwordField.hint ? (
            <p id="auth-password-hint" className="auth-hint">
              {passwordField.hint}
            </p>
          ) : null}
        </Field>
      ) : null}
      <Button type="submit" disabled={busy}>
        {action}
      </Button>
    </form>
  );
}
