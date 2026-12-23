import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import { jsonResponse, mockFetch } from "./helpers";

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
});

async function renderApp() {
  const container = document.createElement("div");
  document.body.appendChild(container);
  const root = createRoot(container);
  await act(async () => {
    root.render(<App />);
  });
  await act(async () => {
    await Promise.resolve();
  });
  return container;
}

describe("navigation", () => {
  it("links to profile, files, checklist, and journals", async () => {
    mockFetch(async (input) => {
      const url = String(input);
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", updated_at: "now" });
      }
      if (url === "/api/files") {
        return jsonResponse({ files: [] });
      }
      if (url === "/api/checklist") {
        return jsonResponse({ tasks: [] });
      }
      if (url === "/api/journals/status") {
        return jsonResponse({ configured: false });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await renderApp();
    expect(container.querySelector(".nav-brand")?.textContent).toBe("Dorood");
    const links = Array.from(container.querySelectorAll("nav a")).map((link) => [
      link.textContent,
      link.getAttribute("href"),
    ]);
    expect(links).toEqual([
      ["Profile", "#profile"],
      ["Termination files", "#files"],
      ["First-week checklist", "#checklist"],
      ["Journals", "#journals"],
    ]);
    expect(container.querySelector("nav")?.textContent).not.toContain("Sign in");
    expect(container.querySelector("nav input")).toBeNull();
    expect(container.querySelector(".nav-menu")?.textContent).toBe("Menu");
    expect(container.querySelector("#profile")).toBeTruthy();
    expect(container.querySelector("#files")).toBeTruthy();
    expect(container.querySelector("#checklist")).toBeTruthy();
    expect(container.querySelector("#journals")).toBeTruthy();
  });
});
