import { ReactNode, TableHTMLAttributes } from "react";

type Props = TableHTMLAttributes<HTMLTableElement> & {
  children: ReactNode;
  wrapClassName?: string;
};

export default function Table({ children, className, wrapClassName, ...props }: Props) {
  const tableClass = ["data-table", className].filter(Boolean).join(" ");
  const wrapClass = ["data-table-wrap", wrapClassName].filter(Boolean).join(" ");
  return (
    <div className={wrapClass}>
      <table className={tableClass} {...props}>
        {children}
      </table>
    </div>
  );
}
