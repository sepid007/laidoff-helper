import { confirmEmail } from "../../api";
import StatusMessage from "../shared/StatusMessage";
import AuthForm from "./AuthForm";

type Props = {
  token: string;
  onSignedIn: () => Promise<void>;
};

export default function ConfirmEmail({ token, onSignedIn }: Props) {
  return (
    <>
      {token ? (
        <AuthForm
          password={{ label: "Password", autoComplete: "current-password", hint: "The one you chose when you signed up" }}
          action="Confirm account"
          onSubmit={async (_email, password) => {
            await confirmEmail(token, password);
            await onSignedIn();
          }}
        />
      ) : (
        <StatusMessage kind="error" message="This link is not complete. Open it from the email again, or sign up again." />
      )}
      <p className="auth-links">
        <a href="#signup">Create an account</a>
        <a href="#login">Log in</a>
      </p>
    </>
  );
}
