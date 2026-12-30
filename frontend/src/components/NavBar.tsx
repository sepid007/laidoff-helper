import { ReactNode, useEffect, useState } from "react";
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

function Icon({ children }: { children: ReactNode }) {
  return (
    <svg className="nav-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
      {children}
    </svg>
  );
}

const ICONS: Record<string, ReactNode> = {
  "#profile": (
    <Icon>
      <circle cx="12" cy="8" r="3.2" />
      <path d="M5.5 19c1.2-3 3.4-4.5 6.5-4.5s5.3 1.5 6.5 4.5" />
    </Icon>
  ),
  "#files": (
    <Icon>
      <path d="M7 4.5h7l4 4V19.5H7z" />
      <path d="M14 4.5V9h4.5" />
    </Icon>
  ),
  "#checklist": (
    <Icon>
      <path d="M8 7h11M8 12h11M8 17h11" />
      <path d="M4.5 7.2 5.6 8.3 7.4 6.2M4.5 12.2 5.6 13.3 7.4 11.2M4.5 17.2 5.6 18.3 7.4 16.2" />
    </Icon>
  ),
  "#journals": (
    <Icon>
      <path d="M6 4.5h10.5A1.5 1.5 0 0 1 18 6v13.5H7.5A1.5 1.5 0 0 1 6 18z" />
      <path d="M6 4.5A1.5 1.5 0 0 0 4.5 6v12" />
    </Icon>
  ),
  "#calendar": (
    <Icon>
      <rect x="4" y="5.5" width="16" height="14" rx="1.5" />
      <path d="M8 3.5v4M16 3.5v4M4 10h16" />
    </Icon>
  ),
  "#money": (
    <Icon>
      <rect x="3.5" y="6.5" width="17" height="11" rx="1.5" />
      <circle cx="12" cy="12" r="2.2" />
    </Icon>
  ),
  "#people": (
    <Icon>
      <circle cx="9" cy="9" r="2.6" />
      <circle cx="16" cy="10" r="2.1" />
      <path d="M4.5 18c.8-2.4 2.4-3.6 4.5-3.6s3.7 1.2 4.5 3.6" />
      <path d="M13.2 15.2c1.5-.3 2.8.4 3.6 2.3" />
    </Icon>
  ),
  "#jobs": (
    <Icon>
      <rect x="3.5" y="8" width="17" height="11" rx="1.5" />
      <path d="M9 8V6.5A1.5 1.5 0 0 1 10.5 5h3A1.5 1.5 0 0 1 15 6.5V8" />
    </Icon>
  ),
};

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
            {ICONS[link.href]}
            <span>{link.label}</span>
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
