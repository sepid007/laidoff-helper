import { useEffect, useRef } from "react";
import StatusMessage from "../shared/StatusMessage";
import ConfirmEmail from "./ConfirmEmail";
import Login from "./Login";
import ResetPassword from "./ResetPassword";
import Signup from "./Signup";

const HEADINGS: Record<string, string> = {
  "#login": "Dorood",
  "#signup": "Create an account",
  "#reset": "Reset your password",
  "#confirm": "Confirm your account",
};

type Props = {
  hash: string;
  emailEnabled: boolean;
  notice: string;
  onSignedIn: () => Promise<void>;
  onPasswordChanged: (message: string) => void;
};

export default function AuthPage({ hash, emailEnabled, notice, onSignedIn, onPasswordChanged }: Props) {
  const [page, query] = hash.split("?");
  const token = new URLSearchParams(query ?? "").get("token") ?? "";
  const heading = useRef<HTMLHeadingElement>(null);

  useEffect(() => {
    window.scrollTo(0, 0);
    heading.current?.focus();
  }, [page, token]);

  return (
    <main className="auth-page">
      <h1 ref={heading} tabIndex={-1}>
        {HEADINGS[page]}
      </h1>
      {page === "#login" ? <p className="auth-line">For the days after a layoff.</p> : null}
      {page === "#login" && notice ? <StatusMessage kind="notice" message={notice} /> : null}
      {page === "#login" ? <Login onSignedIn={onSignedIn} /> : null}
      {page === "#signup" ? <Signup onSignedIn={onSignedIn} /> : null}
      {page === "#confirm" ? <ConfirmEmail token={token} onSignedIn={onSignedIn} /> : null}
      {page === "#reset" ? (
        <ResetPassword key={token} token={token} emailEnabled={emailEnabled} onChanged={onPasswordChanged} />
      ) : null}
    </main>
  );
}
