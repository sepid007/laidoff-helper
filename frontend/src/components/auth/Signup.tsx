import { useState } from "react";
import { signUp } from "../../api";
import StatusMessage from "../shared/StatusMessage";
import AuthForm from "./AuthForm";

type Props = {
  onSignedIn: () => Promise<void>;
};

export default function Signup({ onSignedIn }: Props) {
  const [sent, setSent] = useState("");

  return (
    <>
      {sent ? (
        <StatusMessage kind="notice" message={sent} />
      ) : (
        <AuthForm
          askEmail
          password={{ label: "Password", autoComplete: "new-password", hint: "At least 12 characters" }}
          action="Create account"
          onSubmit={async (email, password) => {
            const answer = await signUp(email, password);
            if (answer.signed_in) {
              await onSignedIn();
            } else {
              setSent(answer.detail ?? "Check your email to finish creating your account.");
            }
          }}
        />
      )}
      <p className="auth-links">
        <a href="#login">Log in</a>
      </p>
    </>
  );
}
