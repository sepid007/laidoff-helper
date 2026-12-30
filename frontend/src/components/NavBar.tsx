import { useEffect, useState } from "react";
import Button from "./shared/Button";

type Props = {
  onProfile?: () => void;
  email?: string;
  onLogOut?: () => void;
};

const LINKS = [
  { href: "#profile", label: "Profile" },
  { href: "#files", label: "Termination files" },
  { href: "#checklist", label: "First-week checklist" },
  { href: "#journals", label: "Journals" },
  { href: "#calendar", label: "Calendar" },
  { href: "#money", label: "Money" },
  { href: "#people", label: "People" },
  { href: "#jobs", label: "Jobs" },
];

export default function NavBar({ onProfile, email, onLogOut }: Props) {
  const [current, setCurrent] = useState(() => window.location.hash || "#profile");
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const sync = () => {
      const hash = window.location.hash;
      setCurrent(LINKS.some((link) => link.href === hash) ? hash : "#profile");
    };
    sync();
    window.addEventListener("hashchange", sync);
    window.addEventListener("popstate", sync);
    window.addEventListener("sectionchange", sync);
    return () => {
      window.removeEventListener("hashchange", sync);
      window.removeEventListener("popstate", sync);
      window.removeEventListener("sectionchange", sync);
    };
  }, []);

  return (
    <nav className="nav-bar" aria-label="Page sections">
      <span className="nav-brand">Dorood</span>
      <button
        type="button"
        className="nav-menu"
        aria-expanded={menuOpen}
        aria-controls="nav-links"
        onClick={() => setMenuOpen((open) => !open)}
      >
        Menu
      </button>
      <div id="nav-links" className={menuOpen ? "nav-links is-open" : "nav-links"}>
        {LINKS.map((link) => (
          <a
            key={link.href}
            href={link.href}
            aria-current={current === link.href ? "page" : undefined}
              onClick={(event) => {
              if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) {
                return;
              }
              event.preventDefault();
              if (window.location.hash !== link.href) {
                window.history.pushState(null, "", link.href);
              }
              window.dispatchEvent(new Event("sectionchange"));
              setCurrent(link.href);
              setMenuOpen(false);
              if (link.href === "#profile") {
                onProfile?.();
              }
            }}
          >
            {link.label}
          </a>
        ))}
        {onLogOut ? (
          <div className="nav-account">
            {email ? (
              <span className="nav-email" title={email}>
                {email}
              </span>
            ) : null}
            <Button onClick={onLogOut}>Log out</Button>
          </div>
        ) : null}
      </div>
    </nav>
  );
}
