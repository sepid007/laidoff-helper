import { useState } from "react";
import { askForReset, resetPassword } from "../../api";
import Button from "../shared/Button";
import StatusMessage from "../shared/StatusMessage";
import AuthForm from "./AuthForm";

const COMMAND = ".venv/bin/python -m backend.app.accounts_cli reset-password YOUR_EMAIL";

type Props = {
  token: string;
  emailEnabled: boolean;
  onChanged: (message: string) => void;
};

export default function ResetPassword({ token, emailEnabled, onChanged }: Props) {
  return (
    <>
      {token ? (
        <NewPassword token={token} onChanged={onChanged} />
      ) : emailEnabled ? (
        <SendLink />
      ) : (
        <CommandHelp />
      )}
      <p className="auth-links">
        {token ? <a href="#reset">Ask for a new link</a> : null}
        <a href="#login">Log in</a>
      </p>
    </>
  );
}

function NewPassword({ token, onChanged }: { token: string; onChanged: (message: string) => void }) {
  return (
    <AuthForm
      password={{ label: "New password", autoComplete: "new-password", hint: "At least 12 characters" }}
      action="Change password"
      onSubmit={async (_email, password) => {
        const answer = await resetPassword(token, password);
        onChanged(answer.detail ?? "Your password was changed. Log in with the new one.");
      }}
    />
  );
}

function SendLink() {
  const [sent, setSent] = useState("");
  if (sent) {
    return <StatusMessage kind="notice" message={sent} />;
  }
  return (
    <AuthForm
      askEmail
      action="Send reset link"
      onSubmit={async (email) => {
        const answer = await askForReset(email);
        setSent(answer.detail ?? "If that address has an account, a reset link is on its way.");
      }}
    />
  );
}

function CommandHelp() {
  const [copied, setCopied] = useState("");

  async function copy() {
    try {
      await navigator.clipboard.writeText(COMMAND);
      setCopied("Copied.");
    } catch {
      setCopied("Could not copy. Select the command and copy it.");
    }
  }

  return (
    <div className="auth-command">
      <p>Run this on the computer where Dorood is running. Open a terminal in the project folder first.</p>
      <pre tabIndex={0} aria-label="Reset command">
        <code>{COMMAND}</code>
      </pre>
      <p>Put your own email in place of YOUR_EMAIL. It asks for a new password.</p>
      <Button variant="secondary" onClick={() => void copy()}>
        Copy command
      </Button>
      <p role="status" className="auth-hint">
        {copied}
      </p>
    </div>
  );
}
