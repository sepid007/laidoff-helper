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
      if (url === "/api/events") {
        return jsonResponse({ events: [] });
      }
      if (url === "/api/reminders/failed") {
        return jsonResponse({ reminders: [] });
      }
      if (url === "/api/jobs/applications") {
        return jsonResponse({ applications: [] });
      }
      if (url === "/api/jobs/resumes") {
        return jsonResponse({ resumes: [] });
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
      ["Calendar", "#calendar"],
      ["Money", "#money"],
      ["People", "#people"],
      ["Jobs", "#jobs"],
    ]);
    expect(container.querySelector("nav")?.textContent).not.toContain("Sign in");
    expect(container.querySelector("nav input")).toBeNull();
    expect(container.querySelector(".nav-menu")?.textContent).toBe("Menu");
    expect(container.querySelector("#profile")).toBeTruthy();
    expect(container.querySelector("#files")).toBeTruthy();
    expect(container.querySelector("#checklist")).toBeTruthy();
    expect(container.querySelector("#journals")).toBeTruthy();
    expect(container.querySelector("#calendar")).toBeTruthy();
    expect(container.querySelector("#money")).toBeTruthy();
    expect(container.querySelector("#people")).toBeTruthy();
    expect(container.querySelector("#jobs")).toBeTruthy();
  });

  it("shows only Calendar when Calendar is chosen", async () => {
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
      if (url === "/api/events") {
        return jsonResponse({ events: [] });
      }
      if (url === "/api/reminders/failed") {
        return jsonResponse({ reminders: [] });
      }
      if (url === "/api/jobs/applications") {
        return jsonResponse({ applications: [] });
      }
      if (url === "/api/jobs/resumes") {
        return jsonResponse({ resumes: [] });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    window.location.hash = "#profile";
    const container = await renderApp();
    await act(async () => {
      (container.querySelector('nav a[href="#calendar"]') as HTMLAnchorElement).click();
      await Promise.resolve();
    });
    const visible = ["#profile", "#files", "#checklist", "#journals", "#calendar", "#money", "#people", "#jobs"].filter((id) => {
      const element = container.querySelector(id) as HTMLElement | null;
      return element !== null && element.closest("[hidden]") === null;
    });
    expect(visible).toEqual(["#calendar"]);
    expect(container.querySelector("#calendar")?.textContent).toContain("Calendar");
    window.history.replaceState(null, "", "#profile");
  });

  it("shows only the section named by the current URL", async () => {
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
      if (url === "/api/events") {
        return jsonResponse({ events: [] });
      }
      if (url === "/api/reminders/failed") {
        return jsonResponse({ reminders: [] });
      }
      if (url === "/api/jobs/applications") {
        return jsonResponse({ applications: [] });
      }
      if (url === "/api/jobs/resumes") {
        return jsonResponse({ resumes: [] });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    window.location.hash = "#profile";
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });

    const visible = () =>
      ["#profile", "#files", "#checklist", "#journals", "#calendar", "#money", "#people", "#jobs"].filter((id) => {
        const element = container.querySelector(id) as HTMLElement | null;
        return element !== null && element.closest("[hidden]") === null;
      });

    const scrollTo = vi.spyOn(window, "scrollTo");
    for (const id of ["#profile", "#files", "#checklist", "#journals", "#calendar", "#money", "#people", "#jobs", "#checklist", "#files", "#profile"]) {
      scrollTo.mockClear();
      await act(async () => {
        (container.querySelector(`nav a[href="${id}"]`) as HTMLAnchorElement).click();
        await Promise.resolve();
      });
      expect(window.location.hash).toBe(id);
      expect(visible()).toEqual([id]);
      const current = container.querySelector(`nav a[href="${id}"]`);
      expect(current?.getAttribute("aria-current")).toBe("page");
      expect(container.querySelectorAll('nav a[aria-current="page"]')).toHaveLength(1);
      expect(scrollTo).toHaveBeenCalledWith(0, 0);
    }

    await act(async () => {
      window.location.hash = "#journals";
      window.dispatchEvent(new PopStateEvent("popstate"));
      await Promise.resolve();
    });
    expect(visible()).toEqual(["#journals"]);
    expect(container.querySelector('nav a[href="#journals"]')?.getAttribute("aria-current")).toBe("page");
    scrollTo.mockRestore();
    window.history.replaceState(null, "", "#profile");
  });
});
