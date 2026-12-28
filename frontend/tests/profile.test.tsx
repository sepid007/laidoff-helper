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

  it("places the profile beside the files and checklist and reuses shared controls", async () => {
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
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await render(<App />);
    await act(async () => {
      await Promise.resolve();
    });
    const layout = container.querySelector(".page-layout");
    expect(layout?.querySelector(".page-side .profile-section")).toBeTruthy();
    expect(layout?.querySelector(".page-main #people")).toBeTruthy();
    expect(container.querySelector(".page-side .field")).toBeTruthy();
    expect(container.querySelector(".page-side button.button")).toBeTruthy();
  });

  it("shows a loading state before the profile is known", async () => {
    let release: (() => void) | null = null;
    mockFetch(
      () =>
        new Promise<Response>((resolve) => {
          release = () => resolve(jsonResponse({ detail: "Profile not found" }, 404));
        }),
    );
    const container = await render(<App />);
    expect(container.querySelector(".status-loading")?.textContent).toContain("Loading...");
    await act(async () => {
      release?.();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Save a profile with your name first.");
  });

  it("shows that a profile save is in progress", async () => {
    let release: (() => void) | null = null;
    mockFetch(async (input, init) => {
      const url = String(input);
      if (url === "/api/profile" && init?.method === "PUT") {
        await new Promise<void>((resolve) => {
          release = resolve;
        });
        return jsonResponse({ name: "Alex Rivera", updated_at: "now" });
      }
      if (url === "/api/profile") {
        return jsonResponse({ detail: "Profile not found" }, 404);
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
      await Promise.resolve();
    });
    await act(async () => {
      setInput(container.querySelector("#name") as HTMLInputElement, "Alex Rivera");
    });
    await act(async () => {
      container.querySelector("form")?.dispatchEvent(
        new Event("submit", { bubbles: true, cancelable: true }),
      );
    });
    expect(container.textContent).toContain("Saving profile...");
    await act(async () => {
      release?.();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Profile saved.");
  });

  it("shows an empty profile state before a profile is saved", async () => {
    mockFetch(async () => jsonResponse({ detail: "Profile not found" }, 404));
    const container = await render(<App />);
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.querySelector(".status-empty")?.textContent).toContain(
      "Save a profile with your name first.",
    );
  });

  it("shows an error when the profile cannot be loaded and retries", async () => {
    let fail = true;
    mockFetch(async (input) => {
      const url = String(input);
      if (url === "/api/profile" && fail) {
        return jsonResponse({ detail: "Could not load profile" }, 500);
      }
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", updated_at: "now" });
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
      await Promise.resolve();
    });
    expect(container.querySelector(".status-error")?.textContent).toContain("Could not load profile");
    fail = false;
    const retry = Array.from(container.querySelectorAll("button")).find(
      (button) => button.textContent === "Try again",
    );
    await act(async () => {
      retry?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
      await Promise.resolve();
    });
    expect(container.textContent).not.toContain("Could not load profile");
    expect((container.querySelector("#name") as HTMLInputElement).value).toBe("Alex Rivera");
  });

  it("keeps the last saved profile when a save fails", async () => {
    mockFetch(async (input, init) => {
      const url = String(input);
      if (url === "/api/profile" && init?.method === "PUT") {
        return jsonResponse({ detail: "Could not save profile" }, 500);
      }
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", updated_at: "now" });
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
      await Promise.resolve();
    });
    await act(async () => {
      container.querySelector("form")?.dispatchEvent(
        new Event("submit", { bubbles: true, cancelable: true }),
      );
      await Promise.resolve();
    });
    expect(container.querySelector(".status-error")?.textContent).toContain("Could not save profile");
    expect((container.querySelector("#name") as HTMLInputElement).value).toBe("Alex Rivera");
    expect(container.textContent).toContain("Your profile is saved.");
  });

  it("hides and shows the profile sidebar", async () => {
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
    const container = await render(<App />);
    await act(async () => {
      await Promise.resolve();
    });
    const hide = Array.from(container.querySelectorAll("button")).find(
      (button) => button.textContent === "Hide profile",
    );
    expect(hide).toBeTruthy();
    await act(async () => {
      hide?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });
    expect((container.querySelector("#profile") as HTMLElement).hidden).toBe(true);
    const show = Array.from(container.querySelectorAll("button")).find(
      (button) => button.textContent === "Show profile",
    );
    await act(async () => {
      show?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });
    expect((container.querySelector("#profile") as HTMLElement).hidden).toBe(false);
  });

  it("asks for an email address and keeps the saved address", async () => {
    const saved: { current: Record<string, string> | null } = { current: null };
    mockFetch(async (input, init) => {
      const url = String(input);
      if (url === "/api/profile" && init?.method === "PUT") {
        const body = JSON.parse(String(init.body));
        saved.current = { ...body, updated_at: "2026-12-23T16:00:00" };
        return jsonResponse(saved.current);
      }
      if (url === "/api/profile") {
        return saved.current
          ? jsonResponse(saved.current)
          : jsonResponse({ detail: "Profile not found" }, 404);
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await render(
      <ProfileForm initial={null} onSaved={() => undefined} />,
    );
    expect(container.querySelector("#email")).toBeTruthy();
    await act(async () => {
      setInput(container.querySelector("#name") as HTMLInputElement, "Alex Rivera");
      setInput(container.querySelector("#email") as HTMLInputElement, "alex@example.com");
    });
    await act(async () => {
      container.querySelector("form")?.dispatchEvent(
        new Event("submit", { bubbles: true, cancelable: true }),
      );
      await Promise.resolve();
    });
    expect(saved.current?.email).toBe("alex@example.com");
    expect((container.querySelector("#email") as HTMLInputElement).value).toBe("alex@example.com");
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

  it("saves optional job preference fields and leaves them empty", async () => {
    let saved: Record<string, unknown> | null = null;
    mockFetch(async (_input, init) => {
      if (init?.method === "PUT") {
        saved = JSON.parse(String(init.body));
        return jsonResponse({ ...saved, updated_at: "now" });
      }
      return jsonResponse({ detail: "Profile not found" }, 404);
    });
    const container = await render(<ProfileForm initial={null} onSaved={() => undefined} />);
    expect(container.querySelector("#career-goals")).toBeTruthy();
    expect(container.querySelector("#preferred-locations")).toBeTruthy();
    expect(container.querySelector("#remote-preference")).toBeTruthy();
    expect(container.querySelector("#work-authorization")).toBeTruthy();
    await act(async () => {
      setInput(container.querySelector("#name") as HTMLInputElement, "Alex Rivera");
    });
    await act(async () => {
      container.querySelector("form")?.dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
    });
    expect(saved).toMatchObject({ career_goals: "", preferred_locations: "" });
  });
});
