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

  it("uses dark text on a light page", () => {
    expect(styles).toContain("--text: #111827");
    expect(styles).toContain("--page-bg: #f5f6f8");
    expect(styles).toContain("--primary: #1d4ed8");
    expect(styles).toContain("background: var(--danger)");
  });
});
