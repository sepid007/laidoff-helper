import { act } from "react";
import { Root, createRoot } from "react-dom/client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import { jsonResponse, mockFetchAsIs, sessionAnswer } from "./helpers";

const SECTIONS = ["#profile", "#files", "#checklist", "#journals", "#calendar", "#money", "#people", "#jobs"];
const PASSWORD = "a quiet river stone";
const SIGNED_OUT = "You were signed out. Log in to continue.";

type Answers = Record<string, (body: Record<string, string>) => Response>;

let email: string | null = null;
let emailEnabled = false;
let requests: string[] = [];
let answers: Answers = {};
let root: Root | null = null;

function privateAnswer(url: string): Response {
  if (!email) {
    return jsonResponse({ detail: "Log in to continue." }, 401);
  }
  const lists: Record<string, unknown> = {
    "/api/profile": { name: `Name of ${email}`, updated_at: "now" },
    "/api/files": { files: [] },
    "/api/checklist": { tasks: [] },
    "/api/journals/status": { configured: false },
    "/api/events": { events: [] },
    "/api/reminders/failed": { reminders: [] },
    "/api/jobs/applications": { applications: [] },
    "/api/jobs/resumes": { resumes: [] },
  };
  return url in lists ? jsonResponse(lists[url]) : jsonResponse({ detail: "not found" }, 404);
}

beforeEach(() => {
  email = null;
  emailEnabled = false;
  requests = [];
  answers = {
    "/api/auth/login": (body) => {
      if (body.password !== PASSWORD) {
        return jsonResponse({ detail: "Email or password is incorrect." }, 401);
      }
      email = body.email;
      return jsonResponse({ signed_in: true });
    },
    "/api/auth/signup": (body) => {
      email = body.email;
      return jsonResponse({ signed_in: true }, 201);
    },
    "/api/auth/logout": () => {
      email = null;
      return new Response(null, { status: 204 });
    },
  };
  mockFetchAsIs(async (input, init) => {
    const url = String(input);
    requests.push(url);
    if (url === "/api/auth/session") {
      return sessionAnswer(email, emailEnabled);
    }
    if (url in answers) {
      return answers[url](init?.body ? JSON.parse(String(init.body)) : {});
    }
    return privateAnswer(url);
  });
  window.history.replaceState(null, "", "/");
});

afterEach(async () => {
  await act(async () => root?.unmount());
  root = null;
  vi.unstubAllGlobals();
  window.history.replaceState(null, "", "/");
});

async function settle() {
  for (let turn = 0; turn < 5; turn += 1) {
    await act(async () => {
      await Promise.resolve();
    });
  }
}

async function open(hash = "") {
  if (hash) {
    window.history.replaceState(null, "", hash);
  }
  const container = document.createElement("div");
  document.body.appendChild(container);
  root = createRoot(container);
  await act(async () => {
    root?.render(<App />);
  });
  await settle();
  return container;
}

async function go(hash: string) {
  await act(async () => {
    window.history.pushState(null, "", hash);
    window.dispatchEvent(new PopStateEvent("popstate"));
  });
  await settle();
}

function input(container: HTMLElement, label: string) {
  const found = Array.from(container.querySelectorAll("label")).find((item) => item.textContent === label);
  expect(found, label).toBeTruthy();
  return container.querySelector(`#${found?.htmlFor}`) as HTMLInputElement;
}

async function type(field: HTMLInputElement, value: string) {
  await act(async () => {
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")?.set?.call(field, value);
    field.dispatchEvent(new Event("input", { bubbles: true }));
  });
}

async function submit(container: HTMLElement) {
  await act(async () => {
    container.querySelector("form")?.dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
  });
  await settle();
}

async function logIn(container: HTMLElement, address = "alex@example.com", password = PASSWORD) {
  await type(input(container, "Email"), address);
  await type(input(container, "Password"), password);
  await submit(container);
}

function button(container: HTMLElement, text: string) {
  return Array.from(container.querySelectorAll("button")).find((item) => item.textContent === text);
}

async function click(target: HTMLElement | undefined) {
  expect(target).toBeTruthy();
  await act(async () => target?.click());
  await settle();
}

describe("signed out", () => {
  it("shows only the loading message until the session is known", async () => {
    let answer: (value: Response) => void = () => undefined;
    mockFetchAsIs(() => new Promise<Response>((resolve) => (answer = resolve)));
    const container = await open("#money");
    expect(container.textContent).toBe("Loading...");
    await act(async () => answer(sessionAnswer(null)));
    expect(window.location.hash).toBe("#login");
  });

  it.each(SECTIONS)("sends %s to login without asking for private data", async (section) => {
    const container = await open(section);
    expect(window.location.hash).toBe("#login");
    expect(container.querySelector("h1")?.textContent).toBe("Dorood");
    expect(container.textContent).toContain("For the days after a layoff.");
    expect(container.querySelector("nav")).toBeNull();
    expect(new Set(requests)).toEqual(new Set(["/api/auth/session"]));
  });

  it("can try again when the app cannot be reached", async () => {
    mockFetchAsIs(async () => {
      throw new Error("Failed to fetch");
    });
    const container = await open();
    expect(container.querySelector('[role="alert"]')).toBeTruthy();
    mockFetchAsIs(async () => sessionAnswer(null));
    await click(button(container, "Try again"));
    expect(window.location.hash).toBe("#login");
  });
});

describe("login", () => {
  it.each(["#jobs", "#calendar?event=1"])("returns to %s", async (section) => {
    const container = await open(section);
    await logIn(container);
    expect(window.location.hash).toBe(section);
    expect(container.querySelector(".nav-bar")?.textContent).toContain("alex@example.com");
  });

  it.each(["#https://evil.example", "#//evil.example", "#unknown"])("goes to Profile for %s", async (hash) => {
    const container = await open(hash);
    await logIn(container);
    expect(window.location.hash).toBe("#profile");
  });

  it("keeps the email, clears the password, and focuses the message after an error", async () => {
    const container = await open("#login");
    await logIn(container, "alex@example.com", "wrong");
    const message = container.querySelector('[role="alert"]') as HTMLElement;
    expect(message.textContent).toBe("Email or password is incorrect.");
    expect(document.activeElement?.contains(message)).toBe(true);
    expect(container.querySelector("form")?.getAttribute("aria-describedby")).toBe(document.activeElement?.id);
    expect(input(container, "Email").value).toBe("alex@example.com");
    expect(input(container, "Password").value).toBe("");
  });

  it("shows the limit message", async () => {
    answers["/api/auth/login"] = () => jsonResponse({ detail: "Too many attempts. Try again in 15 minutes." }, 429);
    const container = await open("#login");
    await logIn(container);
    expect(container.textContent).toContain("Too many attempts. Try again in 15 minutes.");
  });

  it("sends one request at a time", async () => {
    let answer: (value: Response) => void = () => undefined;
    const container = await open("#login");
    mockFetchAsIs((url) => {
      requests.push(String(url));
      return new Promise<Response>((resolve) => (answer = resolve));
    });
    await logIn(container);
    expect(button(container, "Log in")?.disabled).toBe(true);
    await submit(container);
    expect(requests.filter((url) => url === "/api/auth/login")).toHaveLength(1);
    await act(async () => answer(jsonResponse({ detail: "Email or password is incorrect." }, 401)));
  });

  it.each(["#login", "#signup"])("sends a signed-in visit to %s to Profile", async (page) => {
    email = "alex@example.com";
    await open(page);
    expect(window.location.hash).toBe("#profile");
  });
});

describe("pages", () => {
  it("labels fields so password managers work", async () => {
    const container = await open("#login");
    expect(input(container, "Email").autocomplete).toBe("username");
    expect(input(container, "Email").type).toBe("email");
    expect(input(container, "Password").autocomplete).toBe("current-password");
    await go("#signup");
    expect(input(container, "Email").autocomplete).toBe("username");
    expect(input(container, "Password").autocomplete).toBe("new-password");
    expect(container.textContent).toContain("At least 12 characters");
  });

  it("focuses the heading when the page changes", async () => {
    const container = await open("#login");
    await go("#signup");
    expect(document.activeElement).toBe(container.querySelector("h1"));
    expect(container.querySelector("h1")?.textContent).toBe("Create an account");
  });

  it("links the pages to each other", async () => {
    const container = await open("#login");
    const links = () => Array.from(container.querySelectorAll("a")).map((a) => [a.textContent, a.getAttribute("href")]);
    expect(links()).toEqual([
      ["Create an account", "#signup"],
      ["Forgot password?", "#reset"],
    ]);
    await go("#signup");
    expect(links()).toEqual([["Log in", "#login"]]);
  });
});

describe("signup", () => {
  it("signs in at once when email is off", async () => {
    const container = await open("#signup");
    await logIn(container, "new@example.com");
    expect(window.location.hash).toBe("#profile");
    expect(container.textContent).toContain("new@example.com");
  });

  it("asks to check email when email is on", async () => {
    emailEnabled = true;
    answers["/api/auth/signup"] = () =>
      jsonResponse({ detail: "Check your email to finish creating your account." }, 202);
    const container = await open("#signup");
    await logIn(container, "new@example.com");
    expect(container.querySelector('[role="status"]')?.textContent).toBe(
      "Check your email to finish creating your account.",
    );
    expect(container.querySelector("form")).toBeNull();
  });
});

describe("confirming an email", () => {
  it("sends the link and password, then signs in", async () => {
    let sent: Record<string, string> = {};
    answers["/api/auth/confirm"] = (body) => {
      sent = body;
      email = "new@example.com";
      return jsonResponse({ signed_in: true });
    };
    const container = await open("#confirm?token=abc.def");
    await type(input(container, "Password"), PASSWORD);
    await submit(container);
    expect(sent).toEqual({ token: "abc.def", password: PASSWORD });
    expect(window.location.hash).toBe("#profile");
    expect(container.textContent).toContain("new@example.com");
  });

  it("points to signup when the link is missing", async () => {
    const container = await open("#confirm");
    expect(container.querySelector("form")).toBeNull();
    expect(container.querySelector('a[href="#signup"]')).toBeTruthy();
  });
});

describe("forgotten password", () => {
  it("shows the command when email is off", async () => {
    const container = await open("#reset");
    expect(container.querySelector("code")?.textContent).toBe(
      ".venv/bin/python -m backend.app.accounts_cli reset-password YOUR_EMAIL",
    );
    expect(container.textContent).toContain("Run this on the computer where Dorood is running.");
    expect(container.querySelector("form")).toBeNull();
  });

  it("asks for an email when email is on", async () => {
    emailEnabled = true;
    const detail = "If that address has an account, a reset link is on its way.";
    answers["/api/auth/forgot-password"] = () => jsonResponse({ detail }, 202);
    const container = await open("#reset");
    await type(input(container, "Email"), "alex@example.com");
    await submit(container);
    expect(container.querySelector('[role="status"]')?.textContent).toBe(detail);
  });

  it("changes the password with a link, then shows login", async () => {
    let sent: Record<string, string> = {};
    answers["/api/auth/reset-password"] = (body) => {
      sent = body;
      return jsonResponse({ detail: "Your password was changed. Log in with the new one." });
    };
    const container = await open("#reset?token=abc.def");
    expect(input(container, "New password").autocomplete).toBe("new-password");
    await type(input(container, "New password"), PASSWORD);
    await submit(container);
    expect(sent).toEqual({ token: "abc.def", password: PASSWORD });
    expect(window.location.hash).toBe("#login");
    expect(container.textContent).toContain("Your password was changed. Log in with the new one.");
  });

  it("offers a new link when the link no longer works", async () => {
    answers["/api/auth/reset-password"] = () =>
      jsonResponse({ detail: "This link no longer works. Ask for a new one." }, 400);
    const container = await open("#reset?token=old");
    await type(input(container, "New password"), PASSWORD);
    await submit(container);
    expect(container.querySelector('[role="alert"]')?.textContent).toContain("This link no longer works.");
    expect(container.querySelector('a[href="#reset"]')).toBeTruthy();
  });
});

describe("signing out", () => {
  it("returns to login with no message", async () => {
    email = "alex@example.com";
    const container = await open("#money");
    await click(button(container, "Log out"));
    expect(requests).toContain("/api/auth/logout");
    expect(window.location.hash).toBe("#login");
    expect(container.querySelector('[role="alert"], [role="status"]')).toBeNull();
    expect(container.textContent).not.toContain("alex@example.com");
    await go("#money");
    expect(window.location.hash).toBe("#login");
  });

  it("says so when logging out fails", async () => {
    email = "alex@example.com";
    answers["/api/auth/logout"] = () => jsonResponse({ detail: "Something went wrong." }, 500);
    const container = await open("#profile");
    await click(button(container, "Log out"));
    expect(container.querySelector('[role="alert"]')?.textContent).toContain("still signed in");
    expect(container.querySelector("nav")).toBeTruthy();
  });

  it("clears the page when the session ends", async () => {
    email = "alex@example.com";
    const container = await open("#profile");
    email = null;
    await click(button(container, "Save profile") ?? button(container, "Save"));
    if (container.querySelector("nav")) {
      await act(async () => container.querySelector("form")?.requestSubmit());
      await settle();
    }
    expect(container.textContent).toContain(SIGNED_OUT);
    expect(container.querySelector("nav")).toBeNull();
    expect(container.textContent).not.toContain("Name of");
    await logIn(container);
    expect(container.textContent).not.toContain(SIGNED_OUT);
  });

  it("does not sign out for a wrong journal password", async () => {
    email = "alex@example.com";
    answers["/api/journals/status"] = () => jsonResponse({ configured: true });
    answers["/api/journals/unlock"] = () => jsonResponse({ detail: "Incorrect journal password" }, 401);
    const container = await open("#journals");
    const area = container.querySelector("#journals") as HTMLElement;
    await type(area.querySelector('input[type="password"]') as HTMLInputElement, "wrong");
    await act(async () => area.querySelector("form")?.requestSubmit());
    await settle();
    expect(container.textContent).toContain("Incorrect journal password");
    expect(container.querySelector("nav")).toBeTruthy();
  });

  it("checks the session before showing a page the browser restored", async () => {
    email = "alex@example.com";
    const container = await open("#profile");
    email = null;
    let shown = "not checked";
    await act(async () => {
      const event = new Event("pageshow") as Event & { persisted?: boolean };
      Object.defineProperty(event, "persisted", { value: true });
      window.dispatchEvent(event);
      await Promise.resolve();
      shown = container.textContent ?? "";
    });
    await settle();
    expect(shown).not.toBe("not checked");
    expect(container.querySelector("nav")).toBeNull();
    expect(window.location.hash).toBe("#login");
  });

  it("rebuilds everything when another tab signed in as someone else", async () => {
    email = "alex@example.com";
    const container = await open("#profile");
    const value = () => (container.querySelector("#profile input") as HTMLInputElement).value;
    expect(value()).toBe("Name of alex@example.com");
    email = "blair@example.com";
    await act(async () => {
      document.dispatchEvent(new Event("visibilitychange"));
    });
    await settle();
    expect(value()).toBe("Name of blair@example.com");
    expect(container.textContent).not.toContain("alex@example.com");
  });

  it("shows nothing from the earlier person after a new login", async () => {
    email = "alex@example.com";
    const container = await open("#profile");
    await click(button(container, "Log out"));
    await logIn(container, "blair@example.com");
    expect((container.querySelector("#profile input") as HTMLInputElement).value).toBe("Name of blair@example.com");
    expect(container.innerHTML).not.toContain("alex@example.com");
  });
});
