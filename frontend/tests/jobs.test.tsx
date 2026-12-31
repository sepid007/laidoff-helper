import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import Jobs from "../src/components/Jobs";
import { jsonResponse, mockFetch } from "./helpers";

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  window.history.replaceState(null, "", "#profile");
});

type Call = { url: string; method: string; body: unknown };
type Handler = (
  url: string,
  method: string,
  body: unknown,
) => Response | Promise<Response> | Promise<Response | undefined> | undefined;

const today = new Date().toLocaleDateString("en-CA");

function addDays(start: string, days: number) {
  const date = new Date(`${start}T00:00:00`);
  date.setDate(date.getDate() + days);
  return date.toLocaleDateString("en-CA");
}

const application = {
  id: "a1",
  company: "Northwind",
  company_address: "1 Main St",
  position: "Analyst",
  type_of_work: "Data analysis",
  job_id: null,
  found_at: "LinkedIn",
  link: "https://example.com/job",
  description: "Build reports.\nShare findings.",
  person_contacted: null,
  notes: null,
  status: "Applied",
  applied_on: "2026-12-21",
  resume_id: "r2",
  resume_name: "resume-v2.pdf",
};

const savedApplication = {
  ...application,
  id: "a2",
  company: "Contoso",
  position: "Engineer",
  status: "Saved",
  applied_on: null,
  resume_id: null,
  resume_name: null,
};

const resumes = [
  { id: "r1", original_name: "resume-v1.pdf", size_bytes: 10, is_main: false, uploaded_at: "2026-12-01T10:00:00+00:00", used_by: 0 },
  { id: "r2", original_name: "resume-v2.pdf", size_bytes: 10, is_main: true, uploaded_at: "2026-12-10T10:00:00+00:00", used_by: 1 },
];

const detail = {
  ...application,
  history: [
    { id: "h2", status: "Interview", changed_on: "2026-12-23", is_start: false },
    { id: "h1", status: "Applied", changed_on: "2026-12-21", is_start: true },
  ],
  people: [
    { id: "p1", name: "Jordan Lee", email: "jordan@example.com", phone: null, company: "Northwind", next_follow_up: null },
    { id: "p2", name: "Sam Ortiz", email: null, phone: "555-0100", company: "northwind", next_follow_up: "2026-12-30" },
  ],
};

const weeks = [
  {
    week_start: "2026-12-20",
    week_end: "2026-12-26",
    rows: [
      {
        week_start: "2026-12-20",
        date: "2026-12-21",
        company: "Northwind",
        company_address: "1 Main St",
        person_contacted: null,
        type_of_work: "Data analysis",
        result: "Applied",
        missing: ["person_contacted"],
        source: "application",
        source_id: "a1",
      },
      {
        week_start: "2026-12-20",
        date: "2026-12-22",
        company: "Job fair",
        company_address: null,
        person_contacted: null,
        type_of_work: "Networking",
        result: "Met recruiters",
        missing: ["company_address", "person_contacted"],
        source: "activity",
        source_id: "act1",
      },
    ],
  },
  { week_start: "2026-12-13", week_end: "2026-12-19", rows: [] },
];

const certificationOff = { enabled: false, first_on: null, upcoming: [], myedd_url: "https://myedd.edd.ca.gov/" };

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
  return Array.from(container.querySelectorAll("button")).find((item) => item.textContent === label) as
    | HTMLButtonElement
    | undefined;
}

function field<T extends HTMLElement = HTMLInputElement>(container: HTMLElement, id: string) {
  return container.querySelector(`#${id}`) as T;
}

async function flush() {
  for (let index = 0; index < 4; index += 1) {
    await act(async () => {
      await Promise.resolve();
    });
  }
}

async function click(element: HTMLElement | undefined | null) {
  expect(element).toBeTruthy();
  await act(async () => {
    element!.click();
  });
  await flush();
}

async function submit(form: HTMLFormElement | null) {
  expect(form).toBeTruthy();
  await act(async () => {
    form!.dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
  });
  await flush();
}

function defaults(url: string): Response | undefined {
  if (url === "/api/jobs/applications") {
    return jsonResponse({ applications: [] });
  }
  if (url === "/api/jobs/resumes") {
    return jsonResponse({ resumes: [] });
  }
  if (url === "/api/jobs/edd") {
    return jsonResponse({ weeks: [] });
  }
  if (url === "/api/jobs/certification") {
    return jsonResponse(certificationOff);
  }
  return undefined;
}

async function renderJobs(handler: Handler = () => undefined) {
  const calls: Call[] = [];
  mockFetch(async (input, init) => {
    const url = String(input);
    const method = init?.method ?? "GET";
    let body: unknown = init?.body;
    if (typeof body === "string") {
      body = JSON.parse(body);
    }
    calls.push({ url, method, body });
    const answer = (await handler(url, method, body)) ?? (method === "GET" ? defaults(url) : undefined);
    return answer ?? jsonResponse({ detail: "not found" }, 404);
  });
  const container = document.createElement("div");
  document.body.appendChild(container);
  const root = createRoot(container);
  await act(async () => {
    root.render(<Jobs active />);
  });
  await flush();
  return { container, calls };
}

describe("jobs navigation", () => {
  it("shows only Jobs, after People, with three tabs", async () => {
    mockFetch(async (input) => {
      const url = String(input);
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", updated_at: "now" });
      }
      return defaults(url) ?? jsonResponse({ detail: "not found" }, 404);
    });
    const container = document.createElement("div");
    document.body.appendChild(container);
    const root = createRoot(container);
    await act(async () => {
      root.render(<App />);
    });
    await flush();
    const labels = Array.from(container.querySelectorAll("nav a")).map((link) => link.textContent);
    expect(labels.slice(-2)).toEqual(["People", "Jobs"]);
    await click(container.querySelector('nav a[href="#jobs"]') as HTMLAnchorElement);
    const visible = ["#profile", "#files", "#checklist", "#journals", "#calendar", "#money", "#people", "#jobs"].filter(
      (id) => {
        const element = container.querySelector(id) as HTMLElement | null;
        return element !== null && element.closest("[hidden]") === null;
      },
    );
    expect(visible).toEqual(["#jobs"]);
    const tabs = Array.from(container.querySelectorAll('#jobs [role="tablist"] button')).map((item) => item.textContent);
    expect(tabs).toEqual(["Applications", "Resumes", "EDD record"]);
  });
});

describe("jobs applications", () => {
  it("shows loading, then the empty message", async () => {
    let release: (value: Response) => void = () => undefined;
    const { container } = await renderJobs((url) =>
      url === "/api/jobs/applications" ? new Promise<Response>((resolve) => (release = resolve)) : undefined,
    );
    expect(container.textContent).toContain("Loading applications...");
    await act(async () => {
      release(jsonResponse({ applications: [] }));
    });
    await flush();
    expect(container.textContent).not.toContain("Loading applications...");
    expect(container.textContent).toContain("No applications yet");
  });

  it("shows a load error", async () => {
    const { container } = await renderJobs((url) =>
      url === "/api/jobs/applications" ? jsonResponse({ detail: "Save a profile first" }, 403) : undefined,
    );
    expect(container.querySelector('[role="alert"]')?.textContent).toContain("Save a profile first");
  });

  it("adds an application with date applied shown only after leaving Saved", async () => {
    const { container, calls } = await renderJobs((url, method) => {
      if (url === "/api/jobs/resumes") {
        return jsonResponse({ resumes });
      }
      if (url === "/api/jobs/applications" && method === "POST") {
        return jsonResponse({ ...application, id: "new" }, 201);
      }
      return undefined;
    });
    await click(button(container, "Add application"));
    expect(field<HTMLSelectElement>(container, "job-status").value).toBe("Saved");
    expect(field(container, "job-applied-on")).toBeNull();
    const resumeOptions = Array.from(field<HTMLSelectElement>(container, "job-resume").options).map((item) => item.text);
    expect(resumeOptions).toEqual(["No resume", "resume-v1.pdf", "resume-v2.pdf (main)"]);

    await act(async () => {
      setValue(field(container, "job-company"), "Northwind");
      setValue(field(container, "job-position"), "Analyst");
      setValue(field<HTMLTextAreaElement>(container, "job-description"), "Build reports.\nShare findings.");
      setValue(field<HTMLSelectElement>(container, "job-status"), "Applied");
    });
    expect(field(container, "job-applied-on").value).toBe(today);
    await act(async () => {
      setValue(field<HTMLSelectElement>(container, "job-resume"), "r2");
    });
    await submit(container.querySelector("form.jobs-form"));
    const post = calls.find((call) => call.method === "POST" && call.url === "/api/jobs/applications");
    expect(post?.body).toMatchObject({
      company: "Northwind",
      position: "Analyst",
      description: "Build reports.\nShare findings.",
      status: "Applied",
      applied_on: today,
      resume_id: "r2",
    });
    expect(container.textContent).toContain("Application saved.");
  });

  it("rejects a future date applied", async () => {
    const { container, calls } = await renderJobs();
    await click(button(container, "Add application"));
    await act(async () => {
      setValue(field(container, "job-company"), "Northwind");
      setValue(field(container, "job-position"), "Analyst");
      setValue(field<HTMLSelectElement>(container, "job-status"), "Applied");
    });
    await act(async () => {
      setValue(field(container, "job-applied-on"), addDays(today, 2));
    });
    await submit(container.querySelector("form.jobs-form"));
    expect(container.textContent).toContain("Date applied cannot be in the future");
    expect(calls.some((call) => call.method === "POST")).toBe(false);
  });

  it("warns about a duplicate company and position and saves nothing", async () => {
    const { container, calls } = await renderJobs((url, method) => {
      if (url === "/api/jobs/applications" && method === "GET") {
        return jsonResponse({ applications: [application] });
      }
      return undefined;
    });
    await click(button(container, "Add application"));
    await act(async () => {
      setValue(field(container, "job-company"), "  northwind ");
      setValue(field(container, "job-position"), "ANALYST");
    });
    await submit(container.querySelector("form.jobs-form"));
    expect(container.querySelector('[role="alert"]')?.textContent).toContain(
      "An application for Analyst at Northwind already exists.",
    );
    expect(calls.some((call) => call.method === "POST")).toBe(false);
  });

  it("shows the server duplicate warning", async () => {
    const { container } = await renderJobs((url, method) => {
      if (url === "/api/jobs/applications" && method === "POST") {
        return jsonResponse({ detail: "An application for Analyst at Northwind already exists." }, 409);
      }
      return undefined;
    });
    await click(button(container, "Add application"));
    await act(async () => {
      setValue(field(container, "job-company"), "Northwind");
      setValue(field(container, "job-position"), "Analyst");
    });
    await submit(container.querySelector("form.jobs-form"));
    expect(container.querySelector('[role="alert"]')?.textContent).toContain(
      "An application for Analyst at Northwind already exists.",
    );
  });

  it("opens an application with history, full description, and a status change control", async () => {
    const { container, calls } = await renderJobs((url, method) => {
      if (url === "/api/jobs/applications" && method === "GET") {
        return jsonResponse({ applications: [application] });
      }
      if (url === "/api/jobs/applications/a1") {
        return jsonResponse(detail);
      }
      if (url === "/api/jobs/applications/a1/status") {
        return jsonResponse({ ...detail, status: "Offer" });
      }
      return undefined;
    });
    expect(container.textContent).toContain("resume-v2.pdf");
    await click(container.querySelector(".jobs-applications-table tbody tr") as HTMLTableRowElement);
    const panel = container.querySelector(".jobs-detail") as HTMLElement;
    expect(panel.classList.contains("side-panel-wide")).toBe(true);
    expect(panel.textContent).toContain("Analyst at Northwind");
    expect(panel.querySelector(".jobs-detail-status .status-label")?.textContent).toBe("Applied");
    expect(container.querySelector(".jobs-applications-table tbody tr")?.classList.contains("is-selected")).toBe(true);
    expect(container.querySelector(".jobs-applications-table .people-avatar")?.textContent).toBe("NO");
    expect(panel.querySelector(".jobs-description")?.textContent).toBe("Build reports.\nShare findings.");
    const panelText = panel.textContent ?? "";
    expect(panelText.indexOf("Analyst at Northwind")).toBeLessThan(panelText.indexOf("Applied"));
    expect(panelText.indexOf("Applied")).toBeLessThan(panelText.indexOf("Date applied"));
    expect(panelText.indexOf("Date applied")).toBeLessThan(panelText.indexOf("Job description"));
    const history = Array.from(panel.querySelectorAll(".jobs-history li")).map((item) => item.textContent);
    expect(history).toEqual(["2026-12-23 · Interview", "2026-12-21 · Applied"]);
    expect(panel.textContent).toContain("Applications on the EDD record cannot be deleted.");

    const statusOptions = Array.from(field<HTMLSelectElement>(container, "job-new-status").options).map((item) => item.value);
    expect(statusOptions).not.toContain("Applied");
    expect(field(container, "job-status-date").value).toBe(today);
    await act(async () => {
      setValue(field<HTMLSelectElement>(container, "job-new-status"), "Offer");
      setValue(field(container, "job-status-date"), addDays(today, 1));
    });
    await click(button(container, "Change status"));
    expect(container.textContent).toContain("The status date cannot be in the future");
    expect(calls.some((call) => call.url === "/api/jobs/applications/a1/status")).toBe(false);

    await act(async () => {
      setValue(field(container, "job-status-date"), today);
    });
    await click(button(container, "Change status"));
    const change = calls.find((call) => call.url === "/api/jobs/applications/a1/status");
    expect(change?.body).toEqual({ status: "Offer", changed_on: today });
    expect(container.textContent).toContain("Status changed.");
  });

  it("offers delete only for Saved applications, with confirmation", async () => {
    const confirm = vi.spyOn(window, "confirm").mockReturnValue(true);
    const { container, calls } = await renderJobs((url, method) => {
      if (url === "/api/jobs/applications" && method === "GET") {
        return jsonResponse({ applications: [application, savedApplication] });
      }
      if (url === "/api/jobs/applications/a2" && method === "DELETE") {
        return jsonResponse({ ok: true });
      }
      return undefined;
    });
    await click(container.querySelector('button[aria-label="Actions for Northwind Analyst"]') as HTMLButtonElement);
    expect(button(container, "Delete Northwind Analyst")).toBeUndefined();
    await click(container.querySelector('button[aria-label="Actions for Contoso Engineer"]') as HTMLButtonElement);
    await click(button(container, "Delete Contoso Engineer"));
    expect(confirm).toHaveBeenCalled();
    expect(calls.some((call) => call.method === "DELETE" && call.url === "/api/jobs/applications/a2")).toBe(true);
    expect(container.textContent).toContain("Application deleted.");
  });
});

describe("jobs people at the company", () => {
  async function openDetail(extra: Handler = () => undefined, people = detail.people) {
    const rendered = await renderJobs(async (url, method, body) => {
      const answer = await extra(url, method, body);
      if (answer) {
        return answer;
      }
      if (url === "/api/jobs/applications" && method === "GET") {
        return jsonResponse({ applications: [application] });
      }
      if (url === "/api/jobs/applications/a1") {
        return jsonResponse({ ...detail, people });
      }
      return undefined;
    });
    await click(rendered.container.querySelector(".jobs-applications-table tbody tr") as HTMLTableRowElement);
    return rendered;
  }

  it("says when no people from the company are saved", async () => {
    const { container } = await openDetail(() => undefined, []);
    expect(container.textContent).toContain("No people from Northwind are saved in People.");
  });

  it("lists people and shows an existing follow-up instead of adding another", async () => {
    const { container } = await openDetail();
    const people = container.querySelector(".jobs-people") as HTMLElement;
    expect(people.textContent).toContain("Jordan Lee");
    expect(people.textContent).toContain("Sam Ortiz");
    expect(people.textContent).toContain("Next follow-up: 2026-12-30");
    expect(button(container, "Add follow-up for Sam Ortiz")).toBeUndefined();
    expect(button(container, "Add follow-up for Jordan Lee")).toBeTruthy();
  });

  it("adds a follow-up counted from today", async () => {
    const { container, calls } = await openDetail((url, method) => {
      if (url === "/api/people/p1/follow-ups" && method === "POST") {
        return jsonResponse({
          id: "f1",
          person_id: "p1",
          contact_id: null,
          follow_up_on: addDays(today, 7),
          status: "open",
          event_id: "e1",
        });
      }
      return undefined;
    });
    await click(button(container, "Add follow-up for Jordan Lee"));
    await act(async () => {
      setValue(field(container, "job-follow-up-date-p1"), addDays(today, -1));
    });
    await click(button(container, "Save follow-up"));
    expect(container.textContent).toContain("The follow-up date must be today or later");
    await click(button(container, "1 week"));
    await click(button(container, "Save follow-up"));
    const post = calls.find((call) => call.url === "/api/people/p1/follow-ups");
    expect(post?.body).toEqual({ follow_up_choice: "1_week" });
    expect(container.textContent).toContain(`Follow-up added for Jordan Lee on ${addDays(today, 7)}.`);
  });

  it("shows the existing follow-up when the server already has one", async () => {
    const { container } = await openDetail((url, method) => {
      if (url === "/api/people/p1/follow-ups" && method === "POST") {
        return jsonResponse(
          {
            detail: "Jordan Lee already has an open follow-up on 2027-01-02.",
            follow_up: { id: "f0", person_id: "p1", contact_id: null, follow_up_on: "2027-01-02", status: "open" },
          },
          409,
        );
      }
      return undefined;
    });
    await click(button(container, "Add follow-up for Jordan Lee"));
    await click(button(container, "3 days"));
    await click(button(container, "Save follow-up"));
    expect(container.textContent).toContain("Jordan Lee already has an open follow-up on 2027-01-02.");
  });
});

describe("jobs resumes", () => {
  async function openResumes(handler: Handler = () => undefined) {
    const rendered = await renderJobs(handler);
    await click(button(rendered.container, "Resumes"));
    return rendered;
  }

  it("shows the empty message", async () => {
    const { container } = await openResumes();
    expect(container.textContent).toContain("No resume versions yet.");
  });

  it("lists versions with the Main marker and makes another main", async () => {
    const { container, calls } = await openResumes((url, method) => {
      if (url === "/api/jobs/resumes" && method === "GET") {
        return jsonResponse({ resumes });
      }
      if (url === "/api/jobs/resumes/r1/main") {
        return jsonResponse({ ok: true });
      }
      return undefined;
    });
    const rows = Array.from(container.querySelectorAll(".jobs-resumes tbody tr"));
    expect(rows).toHaveLength(2);
    expect(rows[1].textContent).toContain("Main");
    expect(rows[0].querySelector('td[data-label="Main"]')?.textContent).toBe("");
    const download = container.querySelector('a[href="/api/jobs/resumes/r1"]');
    expect(download?.textContent).toBe("Download resume-v1.pdf");
    expect(download?.className).toContain("button");
    expect(download?.className).toContain("secondary");
    expect(button(container, "Make main resume-v2.pdf")).toBeUndefined();
    await click(button(container, "Make main resume-v1.pdf"));
    expect(calls.some((call) => call.method === "POST" && call.url === "/api/jobs/resumes/r1/main")).toBe(true);
    expect(container.textContent).toContain("Main resume updated.");
  });

  it("uploads a resume and shows upload errors", async () => {
    let fail = false;
    const { container, calls } = await openResumes((url, method) => {
      if (url === "/api/jobs/resumes" && method === "POST") {
        return fail
          ? jsonResponse({ detail: "That file could not be added because it is larger than 10 MB." }, 400)
          : jsonResponse(resumes[0], 201);
      }
      return undefined;
    });
    expect(container.textContent).toContain("PDF, Word (.docx), OpenDocument, RTF, or text, up to 10 MB.");
    const input = field(container, "resume-file");
    const file = new File(["hello"], "resume-v3.pdf", { type: "application/pdf" });
    Object.defineProperty(input, "files", { value: [file], configurable: true });
    await act(async () => {
      input.dispatchEvent(new Event("change", { bubbles: true }));
    });
    await click(button(container, "Upload resume"));
    const upload = calls.find((call) => call.method === "POST" && call.url === "/api/jobs/resumes");
    expect(upload?.body).toBeInstanceOf(FormData);
    expect(container.textContent).toContain("Resume uploaded.");

    fail = true;
    Object.defineProperty(input, "files", { value: [file], configurable: true });
    await act(async () => {
      input.dispatchEvent(new Event("change", { bubbles: true }));
    });
    await click(button(container, "Upload resume"));
    expect(container.querySelector('[role="alert"]')?.textContent).toContain("larger than 10 MB");
  });

  it("shows other copies before a resume is deleted", async () => {
    const { container, calls } = await openResumes((url, method) => {
      if (url === "/api/jobs/resumes" && method === "GET") {
        return jsonResponse({ resumes });
      }
      if (url === "/api/jobs/resumes/r2/delete-preview") {
        return jsonResponse({
          resume_id: "r2",
          original_name: "resume-v2.pdf",
          pasted_text: [{ application_id: "a1", company: "Northwind", position: "Analyst", run_id: "run1", kind: "research" }],
          drafts: [{ application_id: "a1", company: "Northwind", position: "Analyst", item_id: "item1", kind: "cover_letter" }],
          applied_copies: [{ application_id: "a1", company: "Northwind", position: "Analyst" }],
        });
      }
      if (url === "/api/jobs/resumes/r2?copies=keep" && method === "DELETE") {
        return jsonResponse({ ok: true });
      }
      return undefined;
    });
    await click(button(container, "Delete resume-v2.pdf"));
    expect(container.textContent).toContain("Pasted text: Northwind, Analyst");
    expect(container.textContent).toContain("Drafts: Northwind, Analyst");
    expect(container.textContent).toContain("Applied copies: Northwind, Analyst");
    expect(container.textContent).toContain("EDD fields stay either way.");
    await click(button(container, "Keep the Applied copies"));
    expect(calls.some((call) => call.method === "DELETE" && call.url === "/api/jobs/resumes/r2?copies=keep")).toBe(true);
  });
});

describe("jobs EDD record", () => {
  async function openEdd(handler: Handler = () => undefined) {
    const rendered = await renderJobs(async (url, method, body) => {
      const answer = await handler(url, method, body);
      if (answer) {
        return answer;
      }
      if (url === "/api/jobs/edd") {
        return jsonResponse({ weeks });
      }
      return undefined;
    });
    await click(button(rendered.container, "EDD record"));
    return rendered;
  }

  it("shows the empty message when there is no activity", async () => {
    const { container } = await openEdd((url) => (url === "/api/jobs/edd" ? jsonResponse({ weeks: [] }) : undefined));
    expect(container.textContent).toContain("There is no work-search activity yet.");
    expect(container.textContent).toContain("Saved jobs are not included in this record.");
  });

  it("shows weeks newest first with six columns and Missing flags", async () => {
    const { container } = await openEdd();
    const headings = Array.from(container.querySelectorAll(".jobs-week h3")).map((item) => item.textContent);
    expect(headings).toEqual(["Week of Dec 20, 2026 to Dec 26, 2026", "Week of Dec 13, 2026 to Dec 19, 2026"]);
    const columns = Array.from(container.querySelectorAll(".jobs-week thead th")).map((item) => item.textContent);
    expect(columns).toEqual(["Date", "Company", "Address", "Person contacted", "Type of work", "Result", "Actions"]);
    const missing = Array.from(container.querySelectorAll(".jobs-missing")).map((item) => item.textContent);
    expect(missing).toEqual(["Missing", "Missing", "Missing"]);
    expect(container.textContent).toContain("No work-search activity this week.");
    expect(container.textContent).toContain("Saved jobs are not included in this record.");
    expect(container.textContent).not.toMatch(/answer|should say|tell EDD/i);
  });

  it("opens the application behind an application row", async () => {
    const { container } = await openEdd((url) =>
      url === "/api/jobs/applications/a1" ? jsonResponse(detail) : undefined,
    );
    await click(button(container, "Open application Northwind"));
    expect(container.querySelector(".jobs-detail")?.textContent).toContain("Analyst at Northwind");
  });

  it("adds, edits, and deletes a hand-entered activity", async () => {
    vi.spyOn(window, "confirm").mockReturnValue(true);
    const { container, calls } = await openEdd((url, method) => {
      if (url === "/api/jobs/activities" && method === "POST") {
        return jsonResponse({ id: "act2", activity_on: today }, 201);
      }
      if (url === "/api/jobs/activities/act1" && method === "PUT") {
        return jsonResponse({ id: "act1", activity_on: "2026-12-22" });
      }
      if (url === "/api/jobs/activities/act1" && method === "DELETE") {
        return jsonResponse({ ok: true });
      }
      return undefined;
    });
    await click(button(container, "Add activity"));
    expect(field(container, "activity-date").value).toBe(today);
    await act(async () => {
      setValue(field(container, "activity-company"), "Library workshop");
      setValue(field(container, "activity-type"), "Workshop");
      setValue(field(container, "activity-result"), "Attended");
    });
    await submit(container.querySelector("form.jobs-activity-form"));
    expect(calls.find((call) => call.method === "POST")?.body).toMatchObject({
      activity_on: today,
      company: "Library workshop",
      type_of_work: "Workshop",
      result: "Attended",
    });
    expect(container.textContent).toContain("Activity saved.");

    await click(button(container, "Edit activity Job fair"));
    expect(field(container, "activity-company").value).toBe("Job fair");
    await act(async () => {
      setValue(field(container, "activity-address"), "Civic Center");
    });
    await submit(container.querySelector("form.jobs-activity-form"));
    expect(calls.find((call) => call.method === "PUT")?.body).toMatchObject({
      activity_on: "2026-12-22",
      company: "Job fair",
      company_address: "Civic Center",
    });

    await click(button(container, "Delete activity Job fair"));
    expect(calls.some((call) => call.method === "DELETE" && call.url === "/api/jobs/activities/act1")).toBe(true);
  });

  it("enables export only after a week is chosen and downloads it", async () => {
    const createObjectURL = vi.fn(() => "blob:export");
    const revokeObjectURL = vi.fn();
    vi.stubGlobal("URL", Object.assign(URL, { createObjectURL, revokeObjectURL }));
    const anchorClick = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => undefined);
    let failPdf = false;
    const { container, calls } = await openEdd((url) => {
      if (url.startsWith("/api/jobs/edd/export.csv")) {
        return new Response("\ufeffWeek,Date", { status: 200, headers: { "Content-Type": "text/csv" } });
      }
      if (url.startsWith("/api/jobs/edd/export.pdf") && failPdf) {
        return jsonResponse({ detail: "Choose at least one week to export" }, 400);
      }
      return undefined;
    });
    expect(button(container, "Export PDF")?.disabled).toBe(true);
    expect(button(container, "Export CSV")?.disabled).toBe(true);
    await click(container.querySelector('input[aria-label="Choose week of Dec 20, 2026 for export"]') as HTMLInputElement);
    expect(button(container, "Export CSV")?.disabled).toBe(false);
    await click(button(container, "Export CSV"));
    expect(calls.some((call) => call.url === "/api/jobs/edd/export.csv?weeks=2026-12-20")).toBe(true);
    expect(createObjectURL).toHaveBeenCalled();
    expect(anchorClick).toHaveBeenCalled();

    failPdf = true;
    await click(button(container, "Export PDF"));
    expect(container.querySelector('[role="alert"]')?.textContent).toContain("Choose at least one week to export");
  });

  it("turns the certification reminder on and off", async () => {
    const first = addDays(today, 2);
    const upcoming = [first, addDays(first, 14), addDays(first, 28)];
    const { container, calls } = await openEdd((url, method, body) => {
      if (url === "/api/jobs/certification" && method === "PUT") {
        const enabled = (body as { enabled: boolean }).enabled;
        return jsonResponse(
          enabled
            ? { enabled: true, first_on: first, upcoming, myedd_url: "https://myedd.edd.ca.gov/" }
            : certificationOff,
        );
      }
      return undefined;
    });
    const toggle = field(container, "certification-enabled");
    expect(toggle.checked).toBe(false);
    const link = Array.from(container.querySelectorAll("a")).find((item) => item.textContent === "Open myEDD");
    expect(link?.getAttribute("href")).toBe("https://myedd.edd.ca.gov/");
    expect(link?.getAttribute("target")).toBe("_blank");
    expect(link?.getAttribute("rel")).toContain("noopener");

    await click(toggle);
    expect(field(container, "certification-first-on")).toBeTruthy();
    await click(button(container, "Turn on reminder"));
    expect(container.textContent).toContain("Choose the first reminder date");
    expect(calls.some((call) => call.method === "PUT")).toBe(false);

    await act(async () => {
      setValue(field(container, "certification-first-on"), first);
    });
    await click(button(container, "Turn on reminder"));
    expect(calls.find((call) => call.method === "PUT")?.body).toEqual({ enabled: true, first_on: first });
    expect(container.textContent).toContain(upcoming[1]);
    expect(container.textContent).toContain("These reminders are on your Calendar.");

    await click(field(container, "certification-enabled"));
    expect(calls.filter((call) => call.method === "PUT").slice(-1)[0]?.body).toEqual({ enabled: false, first_on: null });
    expect(container.textContent).not.toContain("These reminders are on your Calendar.");
  });
});
