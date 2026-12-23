import { ButtonHTMLAttributes } from "react";

type Props = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "danger";
};

export default function Button({ variant = "primary", className, type = "button", ...props }: Props) {
  const classes = ["button", variant, className].filter(Boolean).join(" ");
  return <button type={type} className={classes} {...props} />;
}
