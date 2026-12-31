import { describe, expect, it } from "vitest";
import styles from "../src/styles.css?raw";

describe("page layout", () => {
  it("keeps the visible section full width on narrow and wide screens", () => {
    expect(styles).toMatch(/\.page-layout\s*\{[^}]*grid-template-columns:\s*minmax\(0,\s*1fr\)/);
    expect(styles).toMatch(
      /@media \(min-width: 900px\)\s*\{[\s\S]*\.page-layout\s*\{[^}]*grid-template-columns:\s*minmax\(0,\s*1fr\)/,
    );
    expect(styles).toMatch(/\.checklist-grid-wrap\s*\{[^}]*overflow-x:\s*auto/);
  });

  it("gives Jobs download links the same button border as other actions", () => {
    expect(styles).toMatch(/\.jobs-section a\.button\s*\{[^}]*border:\s*1px solid var\(--line\)/);
  });

  it("lets the application actions menu open outside the table", () => {
    expect(styles).toMatch(
      /\.jobs-section \.jobs-table-wrap:has\(\.row-menu-list\)[\s\S]*overflow:\s*visible/,
    );
    expect(styles).toMatch(
      /@media \(min-width: 768px\)\s*\{[\s\S]*\.jobs-section \.jobs-table-wrap:has\(\.jobs-applications-table\):has\(\.row-menu-list\)\s*\{[^}]*overflow:\s*visible/,
    );
  });

  it("uses dark text on a light page", () => {
    expect(styles).toContain("--text: #111827");
    expect(styles).toContain("--page-bg: #f5f6f8");
    expect(styles).toContain("--primary: #1d4ed8");
    expect(styles).toContain("background: var(--danger)");
  });

  it("uses the pale sidebar color", () => {
    expect(styles).toContain("--nav-bg: #e6f5f7");
    expect(styles).toMatch(/\.nav-bar\s*\{[^}]*background:\s*var\(--nav-bg\)/);
  });

  it("marks the current sidebar link and keyboard focus with the shared colors", () => {
    expect(styles).toContain("--nav-current: #c6e5e1");
    expect(styles).toContain("--nav-hover: #d6edeb");
    expect(styles).toContain("--focus-ring: #2f7f79");
    expect(styles).toMatch(/\.nav-bar a\[aria-current="page"\]\s*\{[^}]*background:\s*var\(--nav-current\)/);
    expect(styles).toMatch(/\.jobs-applications-table tbody tr:focus-visible\s*\{[^}]*box-shadow:\s*inset 0 0 0 2px var\(--focus-ring\)/);
  });

  it("keeps the Jobs table corners continuous and pads the page evenly", () => {
    expect(styles).toMatch(/\.jobs-section \.jobs-table-wrap,[\s\S]*border-radius:\s*12px/);
    expect(styles).toMatch(/main:has\(#jobs:not\(\[hidden\]\)\)\s*\{[^}]*padding-left:\s*36px/);
    expect(styles).toMatch(/main:has\(#jobs:not\(\[hidden\]\)\)\s*\{[^}]*padding-right:\s*36px/);
  });
});
