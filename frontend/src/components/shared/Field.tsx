import { ReactNode } from "react";

type Props = {
  id: string;
  label: string;
  children: ReactNode;
};

export default function Field({ id, label, children }: Props) {
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      {children}
    </div>
  );
}
