import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import Calendar from "../src/components/Calendar";
import { jsonResponse, mockFetch } from "./helpers";

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

type StoredEvent = Record<string, unknown>;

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

async function renderCalendar() {
  const container = document.createElement("div");
  document.body.appendChild(container);
  const root = createRoot(container);
  await act(async () => {
    root.render(<Calendar active />);
  });
  await act(async () => {
    await Promise.resolve();
  });
  return container;
}

function button(container: HTMLElement, label: string) {
  return Array.from(container.querySelectorAll("button")).find((item) => item.textContent === label);
}

describe("calendar", () => {
  it("shows an empty calendar in month view first", async () => {
    mockFetch(async (input) => {
      const url = String(input);
      if (url === "/api/events") {
        return jsonResponse({ events: [] });
      }
      if (url === "/api/reminders/failed") {
        return jsonResponse({ reminders: [] });
      }
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", email: "alex@example.com" });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await renderCalendar();
    expect(container.querySelector("[data-view]")?.getAttribute("data-view")).toBe("month");
    expect(container.textContent).toContain("No events yet.");
  });

  it("switches among month, week, and list views", async () => {
    mockFetch(async (input) => {
      const url = String(input);
      if (url === "/api/events") {
        return jsonResponse({ events: [] });
      }
      if (url === "/api/reminders/failed") {
        return jsonResponse({ reminders: [] });
      }
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", email: "alex@example.com" });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await renderCalendar();
    await act(async () => {
      button(container, "Week")?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });
    expect(container.querySelector("[data-view]")?.getAttribute("data-view")).toBe("week");
    await act(async () => {
      button(container, "List")?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });
    expect(container.querySelector("[data-view]")?.getAttribute("data-view")).toBe("list");
    await act(async () => {
      button(container, "Month")?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });
    expect(container.querySelector("[data-view]")?.getAttribute("data-view")).toBe("month");
  });

  it("creates each event type and keeps call and interview details", async () => {
    const events: StoredEvent[] = [];
    mockFetch(async (input, init) => {
      const url = String(input);
      if (url === "/api/events" && (!init || init.method === undefined)) {
        return jsonResponse({ events });
      }
      if (url === "/api/events" && init?.method === "POST") {
        const body = JSON.parse(String(init.body)) as StoredEvent;
        const saved = { ...body, id: `event-${events.length + 1}`, reminders: [] };
        events.push(saved);
        return jsonResponse(saved);
      }
      if (url === "/api/reminders/failed") {
        return jsonResponse({ reminders: [] });
      }
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", email: "alex@example.com" });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await renderCalendar();

    async function create(type: string, title: string, extras: Record<string, string> = {}) {
      await act(async () => {
        button(container, "New event")?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
      });
      await act(async () => {
        setValue(container.querySelector("#event-type") as HTMLSelectElement, type);
        setValue(container.querySelector("#event-title") as HTMLInputElement, title);
        setValue(container.querySelector("#event-date") as HTMLInputElement, "2026-12-30");
        setValue(container.querySelector("#event-time") as HTMLInputElement, "10:00");
        setValue(container.querySelector("#event-time-zone") as HTMLInputElement, "America/Los_Angeles");
        setValue(container.querySelector("#event-notes") as HTMLTextAreaElement, "Private note");
        for (const [id, value] of Object.entries(extras)) {
          setValue(container.querySelector(`#${id}`) as HTMLInputElement, value);
        }
      });
      await act(async () => {
        container.querySelector("#event-form")?.dispatchEvent(
          new Event("submit", { bubbles: true, cancelable: true }),
        );
        await Promise.resolve();
      });
    }

    await create("reminder", "Call EDD");
    await create("call", "Recruiter call", {
      "event-contact-name": "Jordan Lee",
      "event-contact": "555-0100",
    });
    await create("interview", "Onsite interview", {
      "event-company": "Example Co",
      "event-role": "Engineer",
      "event-interviewer": "Sam Patel",
      "event-location": "Room 4",
    });
    await create("other", "Benefits appointment");

    expect(container.textContent).toContain("Call EDD");
    expect(container.textContent).toContain("Recruiter call");
    expect(container.textContent).toContain("Onsite interview");
    expect(container.textContent).toContain("Benefits appointment");
    expect(events[1].contact_name).toBe("Jordan Lee");
    expect(events[2].company).toBe("Example Co");
  });

  it("edits an event and keeps the updated details", async () => {
    let events: StoredEvent[] = [
      {
        id: "event-1",
        event_type: "reminder",
        title: "Call EDD",
        date: "2026-12-30",
        time: "10:00",
        time_zone: "America/Los_Angeles",
        notes: "Private note",
        reminders: [],
      },
    ];
    mockFetch(async (input, init) => {
      const url = String(input);
      if (url === "/api/events" && (!init || init.method === undefined)) {
        return jsonResponse({ events });
      }
      if (url === "/api/events/event-1" && init?.method === "PUT") {
        const body = JSON.parse(String(init.body)) as StoredEvent;
        events = [{ ...events[0], ...body }];
        return jsonResponse(events[0]);
      }
      if (url === "/api/reminders/failed") {
        return jsonResponse({ reminders: [] });
      }
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", email: "alex@example.com" });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await renderCalendar();
    await act(async () => {
      button(container, "Edit Call EDD")?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });
    await act(async () => {
      setValue(container.querySelector("#event-title") as HTMLInputElement, "Call EDD again");
    });
    await act(async () => {
      container.querySelector("#event-form")?.dispatchEvent(
        new Event("submit", { bubbles: true, cancelable: true }),
      );
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Call EDD again");
  });

  it("asks for confirmation before deleting an event", async () => {
    let events: StoredEvent[] = [
      {
        id: "event-1",
        event_type: "other",
        title: "Benefits appointment",
        date: "2026-12-30",
        time: "10:00",
        time_zone: "America/Los_Angeles",
        notes: "",
        reminders: [],
      },
    ];
    mockFetch(async (input, init) => {
      const url = String(input);
      if (url === "/api/events" && (!init || init.method === undefined)) {
        return jsonResponse({ events });
      }
      if (url === "/api/events/event-1" && init?.method === "DELETE") {
        events = [];
        return jsonResponse({ ok: true });
      }
      if (url === "/api/reminders/failed") {
        return jsonResponse({ reminders: [] });
      }
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", email: "alex@example.com" });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const confirm = vi.spyOn(window, "confirm");
    const container = await renderCalendar();
    await act(async () => {
      button(container, "Edit Benefits appointment")?.dispatchEvent(
        new MouseEvent("click", { bubbles: true }),
      );
    });

    confirm.mockReturnValueOnce(false);
    await act(async () => {
      button(container, "Delete event")?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Benefits appointment");

    confirm.mockReturnValueOnce(true);
    await act(async () => {
      button(container, "Delete event")?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
      await Promise.resolve();
    });
    expect(container.textContent).not.toContain("Benefits appointment");
  });

  it("defaults a new event to a reminder 1 hour before and keeps chosen reminders", async () => {
    const posted: { current: StoredEvent | null } = { current: null };
    mockFetch(async (input, init) => {
      const url = String(input);
      if (url === "/api/events" && init?.method === "POST") {
        posted.current = JSON.parse(String(init.body)) as StoredEvent;
        return jsonResponse({ ...posted.current, id: "event-1", reminders: [] });
      }
      if (url === "/api/events") {
        return jsonResponse({ events: [] });
      }
      if (url === "/api/reminders/failed") {
        return jsonResponse({ reminders: [] });
      }
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", email: "alex@example.com" });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await renderCalendar();
    await act(async () => {
      button(container, "New event")?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });
    const oneHour = Array.from(container.querySelectorAll("label")).find((label) =>
      label.textContent?.includes("1 hour before"),
    );
    expect((oneHour?.querySelector("input") as HTMLInputElement).checked).toBe(true);
    await act(async () => {
      const dayBefore = Array.from(container.querySelectorAll("label")).find((label) =>
        label.textContent?.includes("1 day before"),
      );
      (dayBefore?.querySelector("input") as HTMLInputElement).click();
      setValue(container.querySelector("#event-title") as HTMLInputElement, "Call EDD");
      setValue(container.querySelector("#event-date") as HTMLInputElement, "2026-12-30");
      setValue(container.querySelector("#event-time") as HTMLInputElement, "10:00");
    });
    await act(async () => {
      container.querySelector("#event-form")?.dispatchEvent(
        new Event("submit", { bubbles: true, cancelable: true }),
      );
      await Promise.resolve();
    });
    expect(posted.current?.reminders).toEqual(["1_hour", "1_day"]);
  });

  it("sends a test email and shows failed reminders", async () => {
    mockFetch(async (input, init) => {
      const url = String(input);
      if (url === "/api/events") {
        return jsonResponse({ events: [] });
      }
      if (url === "/api/reminders/failed") {
        return jsonResponse({
          reminders: [
            {
              id: "reminder-1",
              event_id: "event-1",
              title: "Call EDD",
              offset: "1_hour",
              send_at_utc: "2026-12-30T17:00:00+00:00",
              status: "failed",
            },
          ],
        });
      }
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", email: "alex@example.com" });
      }
      if (url === "/api/email/test" && init?.method === "POST") {
        return jsonResponse({ ok: true, to: "alex@example.com" });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await renderCalendar();
    expect(container.textContent).toContain("Call EDD could not be sent.");
    await act(async () => {
      button(container, "Send test email")?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Test email sent.");
  });

  it("asks the user to save a profile email before reminders can be sent", async () => {
    mockFetch(async (input) => {
      const url = String(input);
      if (url === "/api/events") {
        return jsonResponse({ events: [] });
      }
      if (url === "/api/reminders/failed") {
        return jsonResponse({ reminders: [] });
      }
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera" });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await renderCalendar();
    expect(container.textContent).toContain("Save an email address in Profile first.");
  });
});
