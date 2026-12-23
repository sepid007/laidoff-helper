import { ReactNode } from "react";

type Props = {
  id?: string;
  title: string;
  children: ReactNode;
  className?: string;
};

export default function Panel({ id, title, children, className }: Props) {
  return (
    <section id={id} className={className ? `panel ${className}` : "panel"}>
      <h2>{title}</h2>
      {children}
    </section>
  );
}
