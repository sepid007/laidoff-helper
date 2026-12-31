import { ReactNode } from "react";

type Props = {
  title: string;
  titleId: string;
  onClose: () => void;
  children: ReactNode;
  className?: string;
  wide?: boolean;
};

export default function SidePanel({ title, titleId, onClose, children, className, wide = false }: Props) {
  const panelClass = ["side-panel", wide ? "side-panel-wide" : "", className].filter(Boolean).join(" ");
  return (
    <>
      <button type="button" className="side-panel-backdrop" aria-label="Close panel" onClick={onClose} />
      <aside className={panelClass} role="dialog" aria-modal="true" aria-labelledby={titleId}>
        <div className="side-panel-header">
          <h3 id={titleId}>{title}</h3>
          <button type="button" className="side-panel-close" aria-label="Close" onClick={onClose}>
            ×
          </button>
        </div>
        {children}
      </aside>
    </>
  );
}
