import { useEffect, useState } from "react";

type Props = {
  onProfile?: () => void;
};

const LINKS = [
  { href: "#profile", label: "Profile" },
  { href: "#files", label: "Termination files" },
  { href: "#checklist", label: "First-week checklist" },
  { href: "#journals", label: "Journals" },
];

export default function NavBar({ onProfile }: Props) {
  const [current, setCurrent] = useState(() => window.location.hash || "#profile");
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const sync = () => setCurrent(window.location.hash || "#profile");
    sync();
    window.addEventListener("hashchange", sync);
    return () => window.removeEventListener("hashchange", sync);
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
            onClick={() => {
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
      </div>
    </nav>
  );
}
