import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import People from "../src/components/People";
import { jsonResponse, mockFetch } from "./helpers";

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  window.history.replaceState(null, "", "#profile");
});

type Person = {
  id: string;
  name: string;
  email?: string | null;
  phone?: string | null;
  company?: string | null;
  how_known?: string | null;
  notes?: string | null;
  last_contacted?: string | null;
  how?: string | null;
  result?: string | null;
  next_follow_up?: string | null;
};

type Contact = {
  id: string;
  person_id: string;
  contacted_on: string;
  how: string;
  result: string;
  notes?: string | null;
  follow_up_requested: boolean;
};

function setValue(element: HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement, value: string) {
  const prototype =
    element instanceof HTMLSelectElement
      ? HTMLSelectElement.prototype
      : element instanceof HTMLTextAreaElement
        ? HTMLTextAreaElement.prototype
        : HTMLInputElement.prototype;
  const setter = Object.getOwnPropertyDescriptor(prototype, "value")?.set;
  setter?.call(element, value);
  element.dispatchEvent(new Event("input", { bubbles: true }));
  element.dispatchEvent(new Event("change", { bubbles: true }));
}

function button(container: HTMLElement, label: string) {
  return Array.from(container.querySelectorAll("button")).find((item) => item.textContent === label);
}

function actions(container: HTMLElement, name: string) {
  return container.querySelector(`button[aria-label="Actions for ${name}"]`) as HTMLButtonElement | null;
}

async function openActions(container: HTMLElement, name: string) {
  await act(async () => {
    actions(container, name)?.click();
  });
}

async function openAdd(container: HTMLElement) {
  await act(async () => {
    button(container, "Add person")?.click();
  });
}

async function renderPeople(handler?: (url: string, init?: RequestInit) => Response | Promise<Response>) {
  mockFetch(async (input, init) => {
    const url = String(input);
    if (handler) {
      return handler(url, init);
    }
    if (url.startsWith("/api/people") && (!init || !init.method || init.method === "GET")) {
      return jsonResponse({ people: [] });
    }
    return jsonResponse({ detail: "not found" }, 404);
  });
  const container = document.createElement("div");
  document.body.appendChild(container);
  const root = createRoot(container);
  await act(async () => {
    root.render(<People active />);
  });
  await act(async () => {
    await Promise.resolve();
  });
  return container;
}

describe("people", () => {
  it("shows only People when People is chosen", async () => {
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
      if (url.startsWith("/api/people")) {
        return jsonResponse({ people: [] });
      }
      if (url === "/api/money") {
        return jsonResponse({
          settings: { savings: null, week_count: null, updated_at: null },
          severance: [],
          unemployment: null,
          income: [],
          bills: [],
          spendings: [],
          documents: [],
          hardship_drafts: [],
        });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = document.createElement("div");
    document.body.appendChild(container);
    const root = createRoot(container);
    await act(async () => {
      root.render(<App />);
    });
    await act(async () => {
      (container.querySelector('nav a[href="#people"]') as HTMLAnchorElement).click();
      await Promise.resolve();
    });
    const visible = ["#profile", "#files", "#checklist", "#journals", "#calendar", "#money", "#people"].filter((id) => {
      const element = container.querySelector(id) as HTMLElement | null;
      return element !== null && element.closest("[hidden]") === null;
    });
    expect(visible).toEqual(["#people"]);
    expect(container.textContent).toContain("People");
  });

  it("adds and edits a person and warns on a duplicate", async () => {
    let people: Person[] = [];
    const container = await renderPeople(async (url, init) => {
      if (url.startsWith("/api/people?") || url === "/api/people") {
        if (init?.method === "POST") {
          const body = JSON.parse(String(init.body)) as Person;
          if (people.some((person) => person.email && person.email === body.email)) {
            return jsonResponse({ detail: "That email already exists." }, 409);
          }
          const saved = { ...body, id: `person-${people.length + 1}` };
          people = [...people, saved];
          return jsonResponse(saved);
        }
        return jsonResponse({ people });
      }
      if (url.startsWith("/api/people/") && init?.method === "PUT") {
        const body = JSON.parse(String(init.body)) as Person;
        people = people.map((person) => (person.id === url.split("/").pop() ? { ...person, ...body } : person));
        return jsonResponse(people[0]);
      }
      if (url.startsWith("/api/people/") && (!init?.method || init.method === "GET")) {
        const person = people.find((item) => item.id === url.split("/").pop());
        return jsonResponse({ ...person, contacts: [], follow_up: null });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });

    await openAdd(container);
    setValue(container.querySelector("#person-name") as HTMLInputElement, "Jordan Lee");
    setValue(container.querySelector("#person-email") as HTMLInputElement, "jordan@example.com");
    setValue(container.querySelector("#person-phone") as HTMLInputElement, "555-0100");
    await act(async () => {
      button(container, "Save person")?.click();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Jordan Lee");
    expect(container.querySelector('a[href="mailto:jordan@example.com"]')).toBeTruthy();
    expect(container.querySelector('a[href="tel:555-0100"]')).toBeTruthy();
    expect(actions(container, "Jordan Lee")?.textContent).toBe("⋯");

    await openActions(container, "Jordan Lee");
    await act(async () => {
      button(container, "Edit Jordan Lee")?.click();
    });
    setValue(container.querySelector("#person-company") as HTMLInputElement, "Northwind");
    await act(async () => {
      button(container, "Save person")?.click();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Northwind");

    await openAdd(container);
    setValue(container.querySelector("#person-name") as HTMLInputElement, "Sam Ortiz");
    setValue(container.querySelector("#person-email") as HTMLInputElement, "jordan@example.com");
    await act(async () => {
      button(container, "Save person")?.click();
      await Promise.resolve();
    });
    expect(container.textContent?.toLowerCase()).toContain("already exists");
    expect(container.textContent).not.toContain("Sam Ortiz");
  });

  it("asks before deleting a person and keeps them when canceled", async () => {
    let people: Person[] = [
      { id: "person-1", name: "Jordan Lee", email: "jordan@example.com", phone: "555-0100" },
    ];
    const container = await renderPeople(async (url, init) => {
      if (url.startsWith("/api/people") && (!init?.method || init.method === "GET") && !url.includes("/api/people/")) {
        return jsonResponse({ people });
      }
      if (url === "/api/people/person-1" && init?.method === "DELETE") {
        people = [];
        return jsonResponse({ ok: true });
      }
      if (url === "/api/people/person-1") {
        return jsonResponse({ ...people[0], contacts: [], follow_up: null });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const confirm = vi.spyOn(window, "confirm");
    confirm.mockReturnValueOnce(false);
    await openActions(container, "Jordan Lee");
    await act(async () => {
      button(container, "Delete Jordan Lee")?.click();
      await Promise.resolve();
    });
    expect(confirm).toHaveBeenCalled();
    expect(String(confirm.mock.calls[0][0])).toContain("history and follow-ups");
    expect(container.textContent).toContain("Jordan Lee");

    confirm.mockReturnValueOnce(true);
    await openActions(container, "Jordan Lee");
    await act(async () => {
      button(container, "Delete Jordan Lee")?.click();
      await Promise.resolve();
    });
    expect(container.textContent).not.toContain("Jordan Lee");
  });

  it("logs contacts newest first and can edit or delete one", async () => {
    const person: Person = { id: "person-1", name: "Jordan Lee" };
    let contacts: Contact[] = [];
    const container = await renderPeople(async (url, init) => {
      if ((url.startsWith("/api/people?") || url === "/api/people") && (!init?.method || init.method === "GET")) {
        return jsonResponse({ people: [person] });
      }
      if (url === "/api/people/person-1" && (!init?.method || init.method === "GET")) {
        return jsonResponse({ ...person, contacts, follow_up: null });
      }
      if (url === "/api/people/person-1/contacts" && init?.method === "POST") {
        const body = JSON.parse(String(init.body)) as Contact;
        const saved = { ...body, id: `contact-${contacts.length + 1}`, person_id: "person-1", follow_up_requested: Boolean(body.follow_up_requested) };
        contacts = [saved, ...contacts];
        return jsonResponse({ contact: saved, follow_up: null });
      }
      if (url === "/api/contacts/contact-1" && init?.method === "PUT") {
        const body = JSON.parse(String(init.body)) as Contact;
        contacts = contacts.map((item) => (item.id === "contact-1" ? { ...item, ...body } : item));
        return jsonResponse(contacts.find((item) => item.id === "contact-1"));
      }
      if (url === "/api/contacts/contact-2" && init?.method === "DELETE") {
        contacts = contacts.filter((item) => item.id !== "contact-2");
        return jsonResponse({ ok: true });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });

    await act(async () => {
      (container.querySelector(".people-row") as HTMLTableRowElement).click();
      await Promise.resolve();
    });
    expect(container.querySelector(".people-side-panel")).toBeTruthy();
    const dateInput = container.querySelector("#contact-date") as HTMLInputElement;
    expect(dateInput.value).toBe(new Date().toLocaleDateString("en-CA"));
    expect((container.querySelector("#contact-follow-up") as HTMLSelectElement).value).toBe("no");

    await act(async () => {
      button(container, "Save contact")?.click();
      await Promise.resolve();
    });
    expect(container.textContent?.toLowerCase()).toContain("how and result");

    setValue(container.querySelector("#contact-how") as HTMLSelectElement, "Email");
    setValue(container.querySelector("#contact-result") as HTMLSelectElement, "No reply yet");
    setValue(container.querySelector("#contact-notes") as HTMLTextAreaElement, "First note");
    await act(async () => {
      button(container, "Save contact")?.click();
      await Promise.resolve();
    });
    setValue(container.querySelector("#contact-how") as HTMLSelectElement, "Phone call");
    setValue(container.querySelector("#contact-result") as HTMLSelectElement, "Replied");
    setValue(container.querySelector("#contact-notes") as HTMLTextAreaElement, "Second note");
    await act(async () => {
      button(container, "Save contact")?.click();
      await Promise.resolve();
    });
    const history = container.querySelector(".people-history")?.textContent ?? "";
    expect(history.indexOf("Second note")).toBeLessThan(history.indexOf("First note"));

    await act(async () => {
      button(container, "Edit contact First note")?.click();
    });
    setValue(container.querySelector("#contact-notes") as HTMLTextAreaElement, "Edited note");
    await act(async () => {
      button(container, "Save contact")?.click();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Edited note");

    await act(async () => {
      button(container, "Delete contact Second note")?.click();
      await Promise.resolve();
    });
    expect(container.textContent).not.toContain("Second note");
  });

  it("shows list fields, search, sort, and tabs", async () => {
    const people: Person[] = [
      {
        id: "person-1",
        name: "Jordan Lee",
        company: "Northwind",
        last_contacted: "2026-12-20",
        how: "Email",
        result: "Replied",
        next_follow_up: "2020-01-02",
      },
      {
        id: "person-2",
        name: "Sam Ortiz",
        company: "Acme Labs",
        last_contacted: null,
        how: null,
        result: null,
        next_follow_up: null,
      },
    ];
    const container = await renderPeople(async (url) => {
      const parsed = new URL(url, "http://local.test");
      if (parsed.pathname === "/api/people") {
        const search = parsed.searchParams.get("search") ?? "";
        const tab = parsed.searchParams.get("tab") ?? "all";
        let rows = [...people];
        if (search) {
          rows = rows.filter(
            (person) =>
              person.name.toLowerCase().includes(search.toLowerCase()) ||
              (person.company ?? "").toLowerCase().includes(search.toLowerCase()),
          );
        }
        if (tab === "not_contacted") {
          rows = rows.filter((person) => !person.last_contacted);
        }
        if (tab === "today" || tab === "overdue") {
          rows = [];
        }
        rows.sort((left, right) => {
          if (!left.next_follow_up && !right.next_follow_up) {
            return left.name.localeCompare(right.name);
          }
          if (!left.next_follow_up) {
            return 1;
          }
          if (!right.next_follow_up) {
            return -1;
          }
          return left.next_follow_up.localeCompare(right.next_follow_up);
        });
        return jsonResponse({ people: rows });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    expect(container.textContent).toContain("Last contacted");
    expect(container.textContent).toContain("Next follow-up");
    expect(container.textContent).toContain("Jordan Lee");
    expect(container.textContent).toContain("Northwind");
    expect(container.querySelector(".people-avatar")?.textContent).toBe("JL");
    expect(container.querySelector('time[datetime="2026-12-20"]')?.getAttribute("title")).toBe("December 20, 2026");
    expect(container.querySelector('time[datetime="2020-01-02"]')?.className).toContain("is-overdue");
    expect(container.querySelector('time[datetime="2020-01-02"]')?.textContent).toBe("Jan 2");
    expect(container.querySelector('[role="tab"][aria-selected="true"]')?.textContent).toContain("2");
    expect(
      Array.from(container.querySelectorAll('[role="tab"]')).find((tab) => tab.textContent?.startsWith("Not contacted yet"))
        ?.textContent,
    ).toContain("1");
    const rows = Array.from(container.querySelectorAll(".people-row")).map((row) => row.textContent ?? "");
    expect(rows[0]).toContain("Jordan Lee");
    expect(rows[1]).toContain("Sam Ortiz");

    setValue(container.querySelector("#people-search") as HTMLInputElement, "acme");
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Sam Ortiz");
    expect(container.textContent).not.toContain("Jordan Lee");

    setValue(container.querySelector("#people-search") as HTMLInputElement, "");
    await act(async () => {
      Array.from(container.querySelectorAll("button")).find((item) => item.textContent?.startsWith("Not contacted yet"))?.click();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Sam Ortiz");
    expect(container.textContent).not.toContain("Jordan Lee");
  });

  it("can mark a follow-up done and move its date", async () => {
    let followUp = {
      id: "follow-1",
      person_id: "person-1",
      contact_id: "contact-1",
      follow_up_on: "2026-12-28",
      status: "open",
      event_id: "event-1",
    };
    const person: Person = { id: "person-1", name: "Jordan Lee", next_follow_up: followUp.follow_up_on };
    const container = await renderPeople(async (url, init) => {
      if ((url.startsWith("/api/people?") || url === "/api/people") && (!init?.method || init.method === "GET")) {
        return jsonResponse({
          people: [{ ...person, next_follow_up: followUp.status === "open" ? followUp.follow_up_on : null }],
        });
      }
      if (url === "/api/people/person-1") {
        return jsonResponse({
          ...person,
          contacts: [
            {
              id: "contact-1",
              person_id: "person-1",
              contacted_on: "2026-12-20",
              how: "Email",
              result: "No reply yet",
              notes: "Ping",
              follow_up_requested: true,
            },
          ],
          follow_up: followUp.status === "open" ? followUp : null,
        });
      }
      if (url === "/api/follow-ups/follow-1" && init?.method === "PUT") {
        const body = JSON.parse(String(init.body)) as { follow_up_on: string };
        followUp = { ...followUp, follow_up_on: body.follow_up_on };
        return jsonResponse(followUp);
      }
      if (url === "/api/follow-ups/follow-1/done" && init?.method === "POST") {
        followUp = { ...followUp, status: "done" };
        return jsonResponse({ ok: true });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    await act(async () => {
      (container.querySelector(".people-row") as HTMLTableRowElement).click();
      await Promise.resolve();
    });
    setValue(container.querySelector("#follow-up-date") as HTMLInputElement, "2026-12-30");
    await act(async () => {
      button(container, "Move follow-up")?.click();
      await Promise.resolve();
    });
    expect(container.querySelector('.people-detail time[datetime="2026-12-30"]')).toBeTruthy();
    await act(async () => {
      button(container, "Mark follow-up done")?.click();
      await Promise.resolve();
    });
    expect(button(container, "Mark follow-up done")).toBeUndefined();
  });

  it("shows empty, loading, and error states", async () => {
    let resolveLoad: ((value: Response) => void) | undefined;
    mockFetch(
      () =>
        new Promise<Response>((resolve) => {
          resolveLoad = resolve;
        }),
    );
    const container = document.createElement("div");
    document.body.appendChild(container);
    const root = createRoot(container);
    await act(async () => {
      root.render(<People active />);
    });
    expect(container.textContent).toContain("Loading People");
    await act(async () => {
      resolveLoad?.(jsonResponse({ people: [] }));
      await Promise.resolve();
    });
    expect(container.textContent?.toLowerCase()).toContain("no people yet");

    mockFetch(async () => jsonResponse({ detail: "Could not load people" }, 500));
    await act(async () => {
      root.render(<People active={false} />);
    });
    await act(async () => {
      root.render(<People active />);
    });
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Could not load people");
  });

  it("keeps the list visible while searching", async () => {
    let releaseSearch: ((value: Response) => void) | undefined;
    const container = await renderPeople(async (url) => {
      if (url.includes("search=jor")) {
        return new Promise<Response>((resolve) => {
          releaseSearch = resolve;
        });
      }
      if (url.startsWith("/api/people")) {
        return jsonResponse({ people: [{ id: "person-1", name: "Jordan Lee", company: "Northwind" }] });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    expect(container.textContent).toContain("Jordan Lee");
    setValue(container.querySelector("#people-search") as HTMLInputElement, "jor");
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.textContent).not.toContain("Loading People");
    expect(container.textContent).toContain("Jordan Lee");
    await act(async () => {
      releaseSearch?.(jsonResponse({ people: [{ id: "person-1", name: "Jordan Lee", company: "Northwind" }] }));
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Jordan Lee");
  });

  it("says no people match a search", async () => {
    const container = await renderPeople(async (url) => {
      if (url.includes("search=nobody") || url.includes("search=Nobody")) {
        return jsonResponse({ people: [] });
      }
      if (url.startsWith("/api/people")) {
        return jsonResponse({ people: [{ id: "person-1", name: "Jordan Lee" }] });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    setValue(container.querySelector("#people-search") as HTMLInputElement, "nobody");
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.textContent?.toLowerCase()).toContain("no people match");
  });
});
