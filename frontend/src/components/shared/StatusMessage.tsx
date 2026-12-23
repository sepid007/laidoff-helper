export type PageStateKind = "loading" | "empty" | "ready" | "error";

type Props = {
  kind: PageStateKind | "notice" | "restriction";
  message: string;
  onRetry?: () => void;
  className?: string;
};

export default function StatusMessage({ kind, message, onRetry, className }: Props) {
  const classes = ["status-message", `status-${kind}`, className].filter(Boolean).join(" ");
  const role = kind === "error" || kind === "restriction" ? "alert" : "status";
  return (
    <div className={classes} role={role}>
      <p>{message}</p>
      {onRetry ? (
        <button type="button" className="button secondary" onClick={onRetry}>
          Try again
        </button>
      ) : null}
    </div>
  );
}
