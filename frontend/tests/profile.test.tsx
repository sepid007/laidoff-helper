import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import ProfileForm from "../src/components/ProfileForm";
import { jsonResponse, mockFetch } from "./helpers";

afterEach(() => {
  vi.unstubAllGlobals();
});

function setInput(element: HTMLInputElement, value: string) {
  const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")?.set;
  setter?.call(element, value);
  element.dispatchEvent(new Event("input", { bubbles: true }));
}

async function render(node: JSX.Element) {
  const container = document.createElement("div");
  document.body.appendChild(container);
  const root = createRoot(container);
  await act(async () => {
    root.render(node);
  });
  return container;
}

describe("profile", () => {
  it("saves a profile and redisplays it after reload", async () => {
    let saved: Record<string, string> | null = null;
    mockFetch(async (input, init) => {
      const url = String(input);
      if (url === "/api/profile" && (!init || init.method === undefined)) {
        return saved ? jsonResponse(saved) : jsonResponse({ detail: "Profile not found" }, 404);
      }
      if (url === "/api/profile" && init?.method === "PUT") {
        const body = JSON.parse(String(init.body));
        saved = { ...body, updated_at: "2026-12-22T16:00:00" };
        return jsonResponse(saved);
      }
      if (url === "/api/files") {
        return jsonResponse({ files: [] });
      }
      if (url === "/api/checklist") {
        return jsonResponse({ tasks: [] });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });

    const container = await render(<App />);
    await act(async () => {
      setInput(container.querySelector("#name") as HTMLInputElement, "Alex Rivera");
      setInput(container.querySelector("#last-employer") as HTMLInputElement, "Example Co");
    });
    await act(async () => {
      container.querySelector("form")?.dispatchEvent(
        new Event("submit", { bubbles: true, cancelable: true }),
      );
    });

    expect(container.textContent).toContain("Profile saved.");

    const reloaded = await render(<App />);
    await act(async () => {
      await Promise.resolve();
    });
    expect((reloaded.querySelector("#name") as HTMLInputElement).value).toBe("Alex Rivera");
  });

  it("shows an error when name is blank", async () => {
    mockFetch(async () => jsonResponse({ detail: "Profile not found" }, 404));
    const container = await render(
      <ProfileForm initial={null} onSaved={() => undefined} />,
    );
    await act(async () => {
      container.querySelector("form")?.dispatchEvent(
        new Event("submit", { bubbles: true, cancelable: true }),
      );
    });
    expect(container.textContent).toContain("Name is required");
  });
});
