import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import { jsonResponse, mockFetch } from "./helpers";

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
});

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
});
