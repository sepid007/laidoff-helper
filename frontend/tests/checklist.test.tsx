import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import styles from "../src/styles.css?raw";
import { jsonResponse, mockFetch } from "./helpers";

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
});

type Note = {
  id: number;
  body: string;
  created_at: string;
};

type Task = {
  id: string;
  title: string;
  status: "not_started" | "in_progress" | "done";
  origin: "default" | "custom";
  updated_at: string;
  notes: Note[];
};

const STAMP = "2026-12-22T18:00:00+00:00";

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

function defaultTasks(): Task[] {
  return [
    { id: "d1", title: "Create an EDD account", status: "not_started", origin: "default", updated_at: STAMP, notes: [] },
    { id: "d2", title: "Sign the paperwork", status: "in_progress", origin: "default", updated_at: STAMP, notes: [] },
    { id: "d3", title: "Start creating a new resume", status: "done", origin: "default", updated_at: STAMP, notes: [] },
    { id: "c1", title: "Call references", status: "not_started", origin: "custom", updated_at: STAMP, notes: [] },
  ];
}

function installChecklistApi(
  initial: Task[],
  options?: { failAdd?: boolean; failPatch?: boolean; failNote?: boolean },
) {
  let tasks = [...initial];
  let nextNote = 1;
  const calls = { adds: 0, patches: [] as Array<{ id: string; status: string }>, deletes: 0, notes: 0 };
  let releaseAdd: (() => void) | null = null;
  let holdAdd = false;

  mockFetch(async (input, init) => {
    const url = String(input);
    if (url === "/api/profile") {
      return jsonResponse({ name: "Alex Rivera", updated_at: "now" });
    }
    if (url === "/api/files") {
      return jsonResponse({ files: [] });
    }
    if (url === "/api/checklist") {
      return jsonResponse({ tasks });
    }
    if (url === "/api/checklist/tasks" && init?.method === "POST") {
      calls.adds += 1;
      if (holdAdd) {
        await new Promise<void>((resolve) => {
          releaseAdd = resolve;
        });
      }
      if (options?.failAdd) {
        return jsonResponse({ detail: "Could not add task" }, 500);
      }
      const body = JSON.parse(String(init.body));
      const title = String(body.title || "").trim();
      if (!title) {
        return jsonResponse({ detail: "Task name is required" }, 400);
      }
      const created: Task = {
        id: `new-${calls.adds}`,
        title,
        status: "not_started",
        origin: "custom",
        updated_at: STAMP,
        notes: [],
      };
      tasks = [created, ...tasks];
      return jsonResponse(created, 201);
    }
    if (url.endsWith("/notes") && init?.method === "POST") {
      calls.notes += 1;
      if (options?.failNote) {
        return jsonResponse({ detail: "Could not add note" }, 500);
      }
      const id = url.split("/")[4];
      const body = String(JSON.parse(String(init.body)).body || "").trim();
      if (!body) {
        return jsonResponse({ detail: "Note is required" }, 400);
      }
      tasks = tasks.map((task) =>
        task.id === id
          ? { ...task, notes: [...task.notes, { id: nextNote++, body, created_at: STAMP }] }
          : task,
      );
      return jsonResponse(tasks.find((task) => task.id === id), 201);
    }
    if (url.startsWith("/api/checklist/tasks/") && init?.method === "PATCH") {
      const id = url.split("/").pop() as string;
      const body = JSON.parse(String(init.body));
      calls.patches.push({ id, status: body.status });
      if (options?.failPatch) {
        return jsonResponse({ detail: "Could not update task" }, 500);
      }
      tasks = tasks.map((task) => (task.id === id ? { ...task, status: body.status } : task));
      return jsonResponse(tasks.find((task) => task.id === id));
    }
    if (url.startsWith("/api/checklist/tasks/") && init?.method === "DELETE") {
      calls.deletes += 1;
      const id = url.split("/").pop() as string;
      tasks = tasks.filter((task) => task.id !== id);
      return new Response(null, { status: 204 });
    }
    return jsonResponse({ detail: "not found" }, 404);
  });

  return {
    calls,
    holdNextAdd() {
      holdAdd = true;
    },
    finishAdd() {
      holdAdd = false;
      releaseAdd?.();
    },
  };
}

function grid(container: HTMLElement) {
  return container.querySelector("table.checklist-grid") as HTMLTableElement;
}

function taskRows(container: HTMLElement) {
  return Array.from(grid(container).querySelectorAll("tbody tr.task-row")) as HTMLTableRowElement[];
}

function statusText(row: HTMLTableRowElement) {
  const select = row.querySelector("select") as HTMLSelectElement | null;
  if (select) {
    return select.selectedOptions[0]?.textContent ?? "";
  }
  return row.cells[1]?.textContent ?? "";
}

describe("checklist datagrid", () => {
  it("shows a loading state while checklist tasks are retrieved", async () => {
    let release: (() => void) | null = null;
    mockFetch(async (input) => {
      const url = String(input);
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", updated_at: "now" });
      }
      if (url === "/api/files") {
        return jsonResponse({ files: [] });
      }
      if (url === "/api/checklist") {
        await new Promise<void>((resolve) => {
          release = resolve;
        });
        return jsonResponse({ tasks: [] });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Loading checklist...");
    await act(async () => {
      release?.();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("No tasks yet.");
  });

  it("shows an empty notes state and reuses shared checklist controls", async () => {
    installChecklistApi(defaultTasks());
    const container = await renderApp();
    const row = taskRows(container)[0];
    expect(container.querySelector(".checklist-section .button")).toBeTruthy();
    expect(row.querySelector(".status-empty")?.textContent).toContain("No notes yet.");
  });

  it("shows that a checklist change is in progress", async () => {
    const api = installChecklistApi(defaultTasks());
    const container = await renderApp();
    const input = grid(container).querySelector("tr.entry-row input") as HTMLInputElement;
    api.holdNextAdd();
    await act(async () => {
      setInput(input, "Held task");
    });
    await act(async () => {
      pressEnter(input);
    });
    expect(container.textContent).toContain("Saving checklist...");
    await act(async () => {
      api.finishAdd();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Task added.");
  });

  it("shows an error when the checklist cannot be loaded and retries", async () => {
    let fail = true;
    mockFetch(async (input) => {
      const url = String(input);
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", updated_at: "now" });
      }
      if (url === "/api/files") {
        return jsonResponse({ files: [] });
      }
      if (url === "/api/checklist" && fail) {
        return jsonResponse({ detail: "Could not load checklist" }, 500);
      }
      if (url === "/api/checklist") {
        return jsonResponse({ tasks: defaultTasks() });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.querySelector(".checklist-section .status-error")?.textContent).toContain(
      "Could not load checklist",
    );
    fail = false;
    const retry = Array.from(container.querySelectorAll(".checklist-section button")).find(
      (button) => button.textContent === "Try again",
    );
    await act(async () => {
      retry?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
      await Promise.resolve();
    });
    expect(container.textContent).not.toContain("Could not load checklist");
    expect(taskRows(container).length).toBe(4);
  });

  it("keeps the checklist available on the page", async () => {
    installChecklistApi(defaultTasks());
    const container = await renderApp();
    expect(container.querySelector("#checklist")).toBeTruthy();
    expect(grid(container)).not.toBeNull();
    expect(taskRows(container).length).toBe(4);
  });

  it("hides the checklist until a profile is saved", async () => {
    mockFetch(async () => jsonResponse({ detail: "Profile not found" }, 404));
    const container = await renderApp();
    expect(container.querySelector("#checklist")).toBeNull();
  });

  it("shows tasks as datagrid rows with readable statuses", async () => {
    installChecklistApi(defaultTasks());
    const container = await renderApp();
    const table = grid(container);
    expect(table).not.toBeNull();

    const headings = Array.from(table.querySelectorAll("thead th")).map((cell) => cell.textContent);
    expect(headings).toEqual(["Task", "Status", "Last changed", "Notes", "Actions"]);

    const rows = taskRows(container);
    expect(rows.map((row) => row.cells[0].textContent)).toEqual([
      "Create an EDD account",
      "Sign the paperwork",
      "Start creating a new resume",
      "Call references",
    ]);
    expect(rows.map(statusText)).toEqual(["Not started", "In progress", "Done", "Not started"]);

    for (const row of rows) {
      expect(row.cells[0].querySelector("input, textarea")).toBeNull();
    }

    const removeButtons = (row: HTMLTableRowElement) =>
      Array.from(row.querySelectorAll("button")).filter((button) => button.textContent === "Remove");
    expect(removeButtons(rows[0])).toHaveLength(0);
    expect(removeButtons(rows[3])).toHaveLength(1);

    await act(async () => {
      removeButtons(rows[3])[0].dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });
    expect(taskRows(container).map((row) => row.cells[0].textContent)).toEqual([
      "Create an EDD account",
      "Sign the paperwork",
      "Start creating a new resume",
    ]);
  });

  it("shows a red Remove button on newly added rows", async () => {
    installChecklistApi(defaultTasks());
    const container = await renderApp();
    const input = grid(container).querySelector("tr.entry-row input") as HTMLInputElement;
    await act(async () => {
      setInput(input, "Fresh task");
    });
    await act(async () => {
      pressEnter(input);
    });

    const rows = taskRows(container);
    const fresh = rows[0];
    expect(fresh.cells[0].textContent).toBe("Fresh task");
    const remove = Array.from(fresh.querySelectorAll("button")).find(
      (button) => button.textContent === "Remove",
    ) as HTMLButtonElement;
    expect(remove).toBeTruthy();
    expect(remove.classList.contains("danger")).toBe(true);

    const defaultRow = rows.find((row) => row.cells[0].textContent === "Create an EDD account") as HTMLTableRowElement;
    expect(Array.from(defaultRow.querySelectorAll("button")).some((button) => button.textContent === "Remove")).toBe(
      false,
    );
  });

  it("protects a done task and shows the restriction above the datatable", async () => {
    const tasks = defaultTasks();
    tasks[3] = { ...tasks[3], status: "done" };
    const api = installChecklistApi(tasks);
    const container = await renderApp();
    const row = taskRows(container).find((item) => item.cells[0].textContent === "Call references") as HTMLTableRowElement;
    const select = row.querySelector("select") as HTMLSelectElement;

    await act(async () => {
      setSelect(select, "in_progress");
    });
    expect(api.calls.patches).toHaveLength(0);
    expect(statusText(row)).toBe("Done");

    const message = container.querySelector(".restriction") as HTMLElement;
    expect(message.textContent).toBe("A done task cannot be changed to in progress");
    expect(message.compareDocumentPosition(grid(container)) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();

    const remove = Array.from(row.querySelectorAll("button")).find(
      (button) => button.textContent === "Remove",
    ) as HTMLButtonElement;
    expect(remove.disabled).toBe(false);
    await act(async () => {
      remove.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });
    expect(api.calls.deletes).toBe(0);
    expect(taskRows(container).some((item) => item.cells[0].textContent === "Call references")).toBe(true);
    expect(container.querySelector(".restriction")?.textContent).toBe("A done task cannot be removed");

    await act(async () => {
      setSelect(row.querySelector("select") as HTMLSelectElement, "not_started");
    });
    expect(api.calls.patches.map((patch) => patch.status)).toEqual(["not_started"]);
  });

  it("shows the last-changed date for each task row", async () => {
    installChecklistApi(defaultTasks());
    const container = await renderApp();
    const headings = Array.from(grid(container).querySelectorAll("thead th")).map((cell) => cell.textContent);
    const index = headings.indexOf("Last changed");
    expect(index).toBeGreaterThan(0);
    const expected = new Date(STAMP).toLocaleDateString();
    for (const row of taskRows(container)) {
      expect(row.cells[index].textContent).toBe(expected);
    }
  });

  it("appends notes to a task row", async () => {
    const api = installChecklistApi(defaultTasks());
    const container = await renderApp();
    const row = () =>
      taskRows(container).find((item) => item.cells[0].textContent === "Create an EDD account") as HTMLTableRowElement;
    const input = () => row().querySelector(".note-input") as HTMLInputElement;
    const saved = () => Array.from(row().querySelectorAll(".note-list li")).map((item) => item.textContent);

    for (const taskRow of taskRows(container)) {
      const addNote = Array.from(taskRow.querySelectorAll("button")).find(
        (button) => button.textContent === "Add note",
      );
      expect(addNote).toBeUndefined();
      const noteInput = taskRow.querySelector(".note-input") as HTMLInputElement;
      expect(noteInput.placeholder).toBe("Add a note and press Enter");
    }

    await act(async () => {
      setInput(input(), "First note");
    });
    await act(async () => {
      pressEnter(input());
    });
    expect(saved()).toEqual(["First note"]);
    expect(input().value).toBe("");

    await act(async () => {
      setInput(input(), "Second note");
    });
    await act(async () => {
      pressEnter(input());
    });
    expect(saved()).toEqual(["First note", "Second note"]);

    await act(async () => {
      setInput(input(), "  ");
    });
    await act(async () => {
      pressEnter(input());
    });
    expect(container.textContent).toContain("Note is required");
    expect(api.calls.notes).toBe(2);
    expect(saved()).toEqual(["First note", "Second note"]);
  });

  it("shows a white note entry with a green border on each task row", async () => {
    installChecklistApi(defaultTasks());
    const container = await renderApp();
    for (const taskRow of taskRows(container)) {
      expect(taskRow.querySelector(".note-input")).toBeTruthy();
    }

    const entryRule = styles.match(/\.note-input\s*\{([^}]*)\}/);
    expect(entryRule?.[1]).toContain("background: #ffffff");
    expect(entryRule?.[1]).toContain("border: 1px solid #1f7a3a");
    expect(entryRule?.[1]).toContain("color: #1d2433");

    const placeholderRule = styles.match(/\.note-input::placeholder\s*\{([^}]*)\}/);
    expect(placeholderRule?.[1]).toContain("color: #1f7a3a");
  });

  it("keeps the typed note when appending fails", async () => {
    installChecklistApi(defaultTasks(), { failNote: true });
    const container = await renderApp();
    const input = taskRows(container)[0].querySelector(".note-input") as HTMLInputElement;
    await act(async () => {
      setInput(input, "Keep this note");
    });
    await act(async () => {
      pressEnter(input);
    });
    expect(input.value).toBe("Keep this note");
    expect(taskRows(container)[0].querySelectorAll(".note-list li")).toHaveLength(0);
    expect(container.querySelector(".error")?.textContent).toBeTruthy();
  });

  it("adds a task from the top entry row when Enter is pressed", async () => {
    const api = installChecklistApi(defaultTasks());
    const container = await renderApp();
    const table = grid(container);
    const entry = table.querySelector("tbody tr") as HTMLTableRowElement;
    expect(entry.classList.contains("entry-row")).toBe(true);
    expect(entry.cells[1].textContent).toBe("Not started");
    expect(entry.cells[1].querySelector("select")).toBeNull();

    const outsideAdd = Array.from(container.querySelectorAll("button")).find(
      (button) => button.textContent === "Add task",
    );
    expect(outsideAdd).toBeUndefined();

    const input = entry.querySelector("input") as HTMLInputElement;
    await act(async () => {
      setInput(input, "  Update LinkedIn  ");
    });
    await act(async () => {
      pressEnter(input);
    });

    const rows = taskRows(container);
    expect(rows[0].cells[0].textContent).toBe("Update LinkedIn");
    expect(statusText(rows[0])).toBe("Not started");
    expect(input.value).toBe("");
    expect(document.activeElement).toBe(input);
    expect(api.calls.adds).toBe(1);

    await act(async () => {
      setInput(input, "   ");
    });
    await act(async () => {
      pressEnter(input);
    });
    expect(container.textContent).toContain("Task name is required");
    expect(api.calls.adds).toBe(1);
    expect(taskRows(container)).toHaveLength(5);
  });

  it("ignores a second Enter while an add is in flight", async () => {
    const api = installChecklistApi(defaultTasks());
    const container = await renderApp();
    const input = grid(container).querySelector("tr.entry-row input") as HTMLInputElement;
    api.holdNextAdd();

    await act(async () => {
      setInput(input, "One task");
    });
    await act(async () => {
      pressEnter(input);
      pressEnter(input);
    });
    expect(api.calls.adds).toBe(1);

    await act(async () => {
      api.finishAdd();
    });
    expect(taskRows(container)[0].cells[0].textContent).toBe("One task");
    expect(api.calls.adds).toBe(1);
  });

  it("lets the user pick a status from each task row", async () => {
    const api = installChecklistApi(defaultTasks());
    const container = await renderApp();
    const row = taskRows(container)[0];
    const select = row.querySelector("select") as HTMLSelectElement;
    expect(select).not.toBeNull();
    expect(Array.from(select.options).map((option) => option.textContent)).toEqual([
      "Not started",
      "In progress",
      "Done",
    ]);

    await act(async () => {
      row.cells[0].dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });
    expect(api.calls.patches).toHaveLength(0);

    await act(async () => {
      setSelect(select, "in_progress");
    });
    expect(statusText(taskRows(container)[0])).toBe("In progress");

    await act(async () => {
      setSelect(taskRows(container)[0].querySelector("select") as HTMLSelectElement, "done");
    });
    expect(statusText(taskRows(container)[0])).toBe("Done");

    await act(async () => {
      setSelect(taskRows(container)[0].querySelector("select") as HTMLSelectElement, "not_started");
    });
    expect(statusText(taskRows(container)[0])).toBe("Not started");
    expect(api.calls.patches.map((patch) => patch.status)).toEqual([
      "in_progress",
      "done",
      "not_started",
    ]);
    expect(Array.from(container.querySelectorAll("button")).some((button) => button.textContent === "Undo")).toBe(
      false,
    );
  });

  it("restores the last saved status when an update fails", async () => {
    installChecklistApi(defaultTasks(), { failPatch: true });
    const container = await renderApp();
    const select = taskRows(container)[0].querySelector("select") as HTMLSelectElement;

    await act(async () => {
      setSelect(select, "done");
    });

    expect(statusText(taskRows(container)[0])).toBe("Not started");
    expect(container.querySelector(".error")?.textContent).toBeTruthy();
  });

  it("keeps the typed name when adding fails", async () => {
    installChecklistApi(defaultTasks(), { failAdd: true });
    const container = await renderApp();
    const input = grid(container).querySelector("tr.entry-row input") as HTMLInputElement;

    await act(async () => {
      setInput(input, "Retry me");
    });
    await act(async () => {
      pressEnter(input);
    });

    expect(input.value).toBe("Retry me");
    expect(taskRows(container)).toHaveLength(4);
    expect(container.querySelector(".error")?.textContent).toBeTruthy();
  });
});

function setInput(element: HTMLInputElement, value: string) {
  const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")?.set;
  setter?.call(element, value);
  element.dispatchEvent(new Event("input", { bubbles: true }));
}

function setSelect(element: HTMLSelectElement, value: string) {
  const setter = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, "value")?.set;
  setter?.call(element, value);
  element.dispatchEvent(new Event("change", { bubbles: true }));
}

function pressEnter(element: HTMLInputElement) {
  element.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true, cancelable: true }));
}
