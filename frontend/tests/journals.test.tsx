import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import { jsonResponse, mockFetch } from "./helpers";

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
  vi.useRealTimers();
  vi.restoreAllMocks();
  window.history.replaceState(null, "", "#profile");
});

function localDay(offset = 0) {
  const now = new Date();
  now.setDate(now.getDate() + offset);
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${now.getFullYear()}-${month}-${day}`;
}

async function wait(ms: number) {
  await act(async () => {
    await new Promise((resolve) => setTimeout(resolve, ms));
  });
}

function setInput(element: HTMLInputElement | HTMLTextAreaElement, value: string) {
  const proto = element instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
  const setter = Object.getOwnPropertyDescriptor(proto, "value")?.set;
  setter?.call(element, value);
  element.dispatchEvent(new Event("input", { bubbles: true }));
}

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

function button(container: HTMLElement, label: string) {
  return Array.from(container.querySelectorAll("button")).find((item) => item.textContent === label) as
    | HTMLButtonElement
    | undefined;
}

describe("journals", () => {
  it("sets a password, saves a journal, and locks journals", async () => {
    let configured = false;
    let journals: Array<{ entry_date: string; body: string; word_count: number; updated_at: string }> = [];
    mockFetch(async (input, init) => {
      const url = String(input);
      const method = init?.method ?? "GET";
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
        return jsonResponse({ configured });
      }
      if (url === "/api/journals/setup" && method === "POST") {
        configured = true;
        return jsonResponse({ token: "token-1" }, 201);
      }
      if (url === "/api/journals/unlock" && method === "POST") {
        const body = JSON.parse(String(init?.body));
        if (body.password !== "quiet-harbor") {
          return jsonResponse({ detail: "Incorrect journal password" }, 401);
        }
        return jsonResponse({ token: "token-1" });
      }
      if (url === "/api/journals" && method === "GET") {
        return jsonResponse({ journals });
      }
      if (url.startsWith("/api/journals/") && method === "PUT") {
        const body = JSON.parse(String(init?.body));
        const entry = {
          entry_date: url.split("/").pop() as string,
          body: body.body,
          word_count: String(body.body).trim().split(/\s+/).length,
          updated_at: "now",
        };
        journals = [entry];
        return jsonResponse(entry);
      }
      return jsonResponse({ detail: "not found" }, 404);
    });

    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Set a journal password");

    await act(async () => {
      setInput(container.querySelector("#journal-password") as HTMLInputElement, "quiet-harbor");
      setInput(container.querySelector("#journal-password-confirm") as HTMLInputElement, "quiet-harbor");
    });
    await act(async () => {
      button(container, "Set journal password")?.click();
      await Promise.resolve();
    });
    await act(async () => {
      await Promise.resolve();
    });

    const entry = container.querySelector("#journal-body") as HTMLTextAreaElement;
    expect(entry).toBeTruthy();
    await act(async () => {
      setInput(entry, "Called references today");
    });
    await act(async () => {
      button(container, "Save journal")?.click();
      await Promise.resolve();
    });
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Called references today");

    await act(async () => {
      button(container, "Lock journals")?.click();
    });
    expect(container.textContent).not.toContain("Called references today");
    expect(container.textContent).toContain("Journals are locked");

    await act(async () => {
      setInput(container.querySelector("#journal-password") as HTMLInputElement, "wrong-secret");
    });
    await act(async () => {
      button(container, "Unlock journals")?.click();
      await Promise.resolve();
    });
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Incorrect journal password");
    expect(container.textContent).not.toContain("Called references today");

    await act(async () => {
      setInput(container.querySelector("#journal-password") as HTMLInputElement, "quiet-harbor");
    });
    await act(async () => {
      button(container, "Unlock journals")?.click();
      await Promise.resolve();
    });
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Called references today");
  });

  it("refuses a journal longer than 1,000 words", async () => {
    mockFetch(async (input, init) => {
      const url = String(input);
      const method = init?.method ?? "GET";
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
        return jsonResponse({ configured: true });
      }
      if (url === "/api/journals/unlock" && method === "POST") {
        return jsonResponse({ token: "token-1" });
      }
      if (url === "/api/journals") {
        return jsonResponse({ journals: [] });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    await act(async () => {
      setInput(container.querySelector("#journal-password") as HTMLInputElement, "quiet-harbor");
    });
    await act(async () => {
      button(container, "Unlock journals")?.click();
      await Promise.resolve();
    });
    await act(async () => {
      await Promise.resolve();
    });
    await act(async () => {
      setInput(container.querySelector("#journal-body") as HTMLTextAreaElement, Array(1001).fill("word").join(" "));
    });
    await act(async () => {
      button(container, "Save journal")?.click();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("A journal can have up to 1,000 words.");
  });

  function mockJournals(
    initial: Array<{ entry_date: string; body: string; word_count: number; updated_at: string }> = [],
  ) {
    let journals = [...initial];
    const calls: Array<{ method: string; date: string; body?: string }> = [];
    mockFetch(async (input, init) => {
      const url = String(input);
      const method = init?.method ?? "GET";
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
        return jsonResponse({ configured: true });
      }
      if (url === "/api/journals/unlock" && method === "POST") {
        return jsonResponse({ token: "token-1" });
      }
      if (url === "/api/journals" && method === "GET") {
        return jsonResponse({ journals });
      }
      if (url.startsWith("/api/journals/") && method === "PUT") {
        const payload = JSON.parse(String(init?.body));
        const date = url.split("/").pop() as string;
        calls.push({ method, date, body: payload.body });
        if (payload.local_today && date > payload.local_today) {
          return jsonResponse({ detail: "Journals cannot be written for a future date." }, 400);
        }
        journals = journals.filter((item) => item.entry_date !== date);
        if (!String(payload.body).trim()) {
          return new Response(null, { status: 204 });
        }
        const entry = {
          entry_date: date,
          body: payload.body,
          word_count: String(payload.body).trim().split(/\s+/).length,
          updated_at: "now",
        };
        journals = [entry, ...journals];
        return jsonResponse(entry);
      }
      if (url.startsWith("/api/journals/") && method === "DELETE") {
        const date = url.split("/").pop() as string;
        calls.push({ method, date });
        journals = journals.filter((item) => item.entry_date !== date);
        return new Response(null, { status: 204 });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    return calls;
  }

  async function unlock(container: HTMLElement) {
    await act(async () => {
      setInput(container.querySelector("#journal-password") as HTMLInputElement, "quiet-harbor");
    });
    await act(async () => {
      button(container, "Unlock journals")?.click();
      await Promise.resolve();
    });
    await act(async () => {
      await Promise.resolve();
    });
  }

  async function openSection(container: HTMLElement, hash: string) {
    await act(async () => {
      (container.querySelector(`nav a[href="${hash}"]`) as HTMLAnchorElement).click();
      await Promise.resolve();
    });
    await act(async () => {
      await Promise.resolve();
    });
  }

  it("opens today's blank entry and saves only after Save journal", async () => {
    window.history.replaceState(null, "", "#journals");
    const calls = mockJournals();
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    await unlock(container);
    expect((container.querySelector("#journal-date") as HTMLInputElement).value).toBe(localDay());
    const entry = container.querySelector("#journal-body") as HTMLTextAreaElement;
    expect(entry.value).toBe("");
    await act(async () => {
      setInput(entry, "Called references today");
    });
    await wait(500);
    expect(calls).toEqual([]);
    await act(async () => {
      button(container, "Save journal")?.click();
      await Promise.resolve();
    });
    await wait(20);
    expect(calls).toEqual([{ method: "PUT", date: localDay(), body: "Called references today" }]);
    expect(container.textContent).toContain("Journal saved.");
  });

  it("keeps the started day after midnight and shows the new day when Journals is opened again", async () => {
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date(2026, 11, 23, 23, 50));
    window.history.replaceState(null, "", "#journals");
    const calls = mockJournals();
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    await unlock(container);
    vi.setSystemTime(new Date(2026, 11, 24, 0, 10));
    await act(async () => {
      setInput(container.querySelector("#journal-body") as HTMLTextAreaElement, "Still yesterday");
    });
    await act(async () => {
      button(container, "Save journal")?.click();
      await Promise.resolve();
    });
    await wait(20);
    expect((container.querySelector("#journal-date") as HTMLInputElement).value).toBe("2026-12-23");
    expect(calls[calls.length - 1]).toEqual({ method: "PUT", date: "2026-12-23", body: "Still yesterday" });
    expect(button(container, "Go to today")).toBeTruthy();

    await openSection(container, "#profile");
    await openSection(container, "#journals");
    expect((container.querySelector("#journal-date") as HTMLInputElement).value).toBe("2026-12-24");
    expect((container.querySelector("#journal-body") as HTMLTextAreaElement).value).toBe("");
  });

  it("updates and deletes earlier entries and refuses future dates", async () => {
    window.history.replaceState(null, "", "#journals");
    const yesterday = localDay(-1);
    const calls = mockJournals([
      { entry_date: yesterday, body: "Earlier day", word_count: 2, updated_at: "now" },
    ]);
    const confirm = vi.spyOn(window, "confirm").mockReturnValue(false);
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    await unlock(container);
    expect(container.textContent).toContain("Earlier day");

    await act(async () => {
      button(container, yesterday)?.click();
      await Promise.resolve();
    });
    const entry = container.querySelector("#journal-body") as HTMLTextAreaElement;
    expect(entry.value).toBe("Earlier day");

    await act(async () => {
      setInput(entry, "Earlier day, revised");
    });
    await wait(500);
    expect(calls).toEqual([]);
    await act(async () => {
      button(container, "Save journal")?.click();
      await Promise.resolve();
    });
    await wait(20);
    expect(calls[calls.length - 1]).toEqual({ method: "PUT", date: yesterday, body: "Earlier day, revised" });

    await act(async () => {
      button(container, "Delete entry")?.click();
      await Promise.resolve();
    });
    expect(confirm).toHaveBeenCalled();
    expect(calls.some((call) => call.method === "DELETE")).toBe(false);

    confirm.mockReturnValue(true);
    await act(async () => {
      button(container, "Delete entry")?.click();
      await Promise.resolve();
    });
    await wait(20);
    expect(calls[calls.length - 1]).toEqual({ method: "DELETE", date: yesterday });

    await act(async () => {
      setInput(container.querySelector("#journal-date") as HTMLInputElement, localDay(1));
    });
    expect(container.textContent).toContain("Journals cannot be written for a future date.");
    expect((container.querySelector("#journal-date") as HTMLInputElement).value).toBe(yesterday);
  });

  it("deletes an entry when all of its text is cleared", async () => {
    window.history.replaceState(null, "", "#journals");
    const calls = mockJournals([
      { entry_date: localDay(), body: "Today", word_count: 1, updated_at: "now" },
    ]);
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    await unlock(container);
    await act(async () => {
      setInput(container.querySelector("#journal-body") as HTMLTextAreaElement, "   ");
    });
    await wait(500);
    expect(calls).toEqual([]);
    await act(async () => {
      button(container, "Save journal")?.click();
      await Promise.resolve();
    });
    await wait(20);
    expect(calls[calls.length - 1]).toEqual({ method: "PUT", date: localDay(), body: "   " });
    expect(container.textContent).toContain("Journal deleted.");
  });

  it("keeps existing journal text on its assigned date", async () => {
    window.history.replaceState(null, "", "#journals");
    mockJournals([{ entry_date: localDay(), body: "Already written", word_count: 2, updated_at: "now" }]);
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    await unlock(container);
    expect((container.querySelector("#journal-date") as HTMLInputElement).value).toBe(localDay());
    expect((container.querySelector("#journal-body") as HTMLTextAreaElement).value).toBe("Already written");
  });
});
