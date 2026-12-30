import { logIn } from "../../api";
import AuthForm from "./AuthForm";

type Props = {
  onSignedIn: () => Promise<void>;
};

export default function Login({ onSignedIn }: Props) {
  return (
    <>
      <AuthForm
        askEmail
        password={{ label: "Password", autoComplete: "current-password" }}
        action="Log in"
        onSubmit={async (email, password) => {
          await logIn(email, password);
          await onSignedIn();
        }}
      />
      <p className="auth-links">
        <a href="#signup">Create an account</a>
        <a href="#reset">Forgot password?</a>
      </p>
    </>
  );
}
