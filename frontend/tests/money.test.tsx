import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import { jsonResponse, mockFetch } from "./helpers";

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
  window.history.replaceState(null, "", "#profile");
});

const emptyMoney = {
  settings: { savings: null, week_count: null, updated_at: null },
  severance: [],
  unemployment: null,
  income: [],
  bills: [],
  spendings: [],
  documents: [],
  hardship_drafts: [],
};

const runway = {
  with_unemployment: {
    includes_unemployment: true,
    week_count: 4,
    weeks_covered: 3,
    runs_out_on: "2027-01-10",
    short_weeks: [{ starts_on: "2027-01-11", ends_on: "2027-01-17" }],
    message: null,
  },
  without_unemployment: {
    includes_unemployment: false,
    week_count: 4,
    weeks_covered: 2,
    runs_out_on: "2027-01-03",
    short_weeks: [{ starts_on: "2027-01-04", ends_on: "2027-01-10" }],
    message: null,
  },
  disclaimer: "Estimate only, not financial advice.",
};

async function renderMoney(handler?: (url: string, init?: RequestInit) => Response | Promise<Response>) {
  let money = {
    ...emptyMoney,
    settings: { savings: 1000, week_count: 4, updated_at: "now" },
    bills: [
      {
        id: "bill-1",
        amount: 400,
        due_date: "2026-12-21",
        frequency: "weekly",
        lender: "City Rent",
        priority: "can_wait" as const,
      },
    ],
    spendings: [
      {
        id: "spend-1",
        category: "subscriptions",
        name: "Music",
        amount: 12,
        frequency: "weekly",
        paid_on: "2026-12-21",
        can_cut: true,
        counts_in_runway: true,
        cut_confirmed: false,
      },
    ],
    documents: [
      {
        id: "doc-1",
        original_name: "savings.txt",
        size_bytes: 20,
        uploaded_at: "now",
      },
    ],
  };
  mockFetch(async (input, init) => {
    const url = String(input);
    if (handler) {
      const custom = await handler(url, init);
      if (custom) {
        return custom;
      }
    }
    if (url === "/api/profile") {
      return jsonResponse({ name: "Alex Rivera", updated_at: "now" });
    }
    if (url === "/api/files") {
      return jsonResponse({
        files: [{ id: "file-1", original_name: "letter.txt", size_bytes: 12, uploaded_at: "now" }],
      });
    }
    if (url === "/api/money" && (!init || !init.method || init.method === "GET")) {
      return jsonResponse(money);
    }
    if (url === "/api/money" && init?.method === "PUT") {
      const body = JSON.parse(String(init.body));
      money = { ...money, settings: { savings: body.savings, week_count: body.week_count, updated_at: "now" } };
      return jsonResponse(money.settings);
    }
    if (url === "/api/money/savings") {
      return jsonResponse({
        items: [{ spending_id: "spend-1", name: "Music", monthly: 52, cut_confirmed: money.spendings[0].cut_confirmed }],
        confirmed_monthly: money.spendings[0].cut_confirmed ? 52 : 0,
        message: null,
      });
    }
    if (url === "/api/money/runway") {
      const body = JSON.parse(String(init?.body ?? "{}"));
      if (body.what_if?.length) {
        return jsonResponse({
          ...runway,
          without_unemployment: { ...runway.without_unemployment, weeks_covered: 4, runs_out_on: null, message: "Money does not run out in these weeks.", short_weeks: [] },
        });
      }
      return jsonResponse(runway);
    }
    if (url === "/api/money/spendings" && init?.method === "POST") {
      return jsonResponse({ id: "spend-2" }, 201);
    }
    if (url === "/api/money/spendings/spend-1/cut") {
      money = {
        ...money,
        spendings: [{ ...money.spendings[0], cut_confirmed: true }],
      };
      return jsonResponse(money.spendings[0]);
    }
    if (url === "/api/money/suggestions") {
      return jsonResponse({
        suggestions: [
          {
            target: "savings",
            amount: 1500,
            source_line: "Savings balance is $1,500.00",
            document_name: "savings.txt",
          },
        ],
        message: null,
      });
    }
    if (url === "/api/money/suggestions/confirm") {
      money = { ...money, settings: { ...money.settings, savings: 1500 } };
      return jsonResponse({ target: "savings", savings: 1500 });
    }
    if (url === "/api/money/explain") {
      return jsonResponse({ explanation: "Weeks covered: 2. Money runs out on 2027-01-03." });
    }
    if (url === "/api/money/hardship" && init?.method === "POST") {
      return jsonResponse({
        id: "draft-1",
        bill_id: "bill-1",
        reason: "layoff",
        request_kind: "pause",
        duration: "2 months",
        body: "Please pause City Rent for 2 months because of a layoff.",
        updated_at: "now",
      });
    }
    if (url === "/api/money/hardship/draft-1") {
      return jsonResponse({
        id: "draft-1",
        bill_id: "bill-1",
        reason: "layoff",
        request_kind: "pause",
        duration: "2 months",
        body: JSON.parse(String(init?.body)).body,
        updated_at: "now",
      });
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
    return jsonResponse({ detail: "not found" }, 404);
  });

  const container = document.createElement("div");
  document.body.appendChild(container);
  const root = createRoot(container);
  await act(async () => {
    root.render(<App />);
  });
  await act(async () => {
    await Promise.resolve();
  });
  await act(async () => {
    (container.querySelector('nav a[href="#money"]') as HTMLAnchorElement).click();
    await Promise.resolve();
  });
  await act(async () => {
    await Promise.resolve();
  });
  return container;
}

async function openMoneyTab(container: HTMLElement, label: string) {
  const tab = Array.from(container.querySelectorAll('[role="tab"]')).find((button) =>
    button.textContent?.startsWith(label),
  );
  await act(async () => {
    (tab as HTMLButtonElement | undefined)?.click();
  });
}

describe("money", () => {
  it("shows only Money and the saved runway", async () => {
    const container = await renderMoney();
    const visible = ["#profile", "#files", "#checklist", "#journals", "#calendar", "#money"].filter((id) => {
      const element = container.querySelector(id) as HTMLElement | null;
      return element !== null && element.closest("[hidden]") === null;
    });
    expect(visible).toEqual(["#money"]);
    expect(container.textContent).toContain("With unemployment");
    expect(container.textContent).toContain("Without unemployment");
    expect(container.textContent).toContain("Estimate only, not financial advice.");
    expect((container.querySelector("#money-savings") as HTMLInputElement).value).toBe("1000");
    await openMoneyTab(container, "Bills");
    const bills = container.querySelector(".money-block:not([hidden])") as HTMLElement;
    expect(bills.textContent).toContain("City Rent");
    expect(bills.textContent).toContain("can wait, left out of the runway");
  });

  it("shows a what-if runway and can clear it", async () => {
    const container = await renderMoney();
    await act(async () => {
      (container.querySelector("#what-if-bill") as HTMLSelectElement).value = "bill-1";
      (container.querySelector("#what-if-bill") as HTMLSelectElement).dispatchEvent(new Event("change", { bubbles: true }));
    });
    const whatIfButton = Array.from(container.querySelectorAll("button")).find((button) => button.textContent === "See what-if runway");
    await act(async () => {
      whatIfButton?.click();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("What-if result. Saved bills are unchanged.");
    const clearButton = Array.from(container.querySelectorAll("button")).find((button) => button.textContent === "Clear what-if");
    await act(async () => {
      clearButton?.click();
      await Promise.resolve();
    });
    expect(container.textContent).not.toContain("What-if result. Saved bills are unchanged.");
  });

  it("asks the spending questions and confirms a cut", async () => {
    const container = await renderMoney();
    await openMoneyTab(container, "Spending");
    for (const label of ["Subscriptions", "Memberships", "Dining out", "Shopping", "Transportation", "Other spending"]) {
      expect(container.textContent).toContain(label);
    }
    expect(container.textContent).toContain("Music: $52.00 a month");
    const confirm = Array.from(container.querySelectorAll("button")).find((button) => button.textContent === "Confirm cut");
    await act(async () => {
      confirm?.click();
      await Promise.resolve();
    });
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.textContent).toContain("cut confirmed");
  });

  it("reviews a suggestion and can reject or confirm it", async () => {
    const container = await renderMoney();
    await openMoneyTab(container, "Suggestions");
    const suggest = Array.from(container.querySelectorAll("button")).find((button) => button.textContent === "Suggest amounts");
    await act(async () => {
      (container.querySelector("#suggestion-source") as HTMLSelectElement).value = "money:doc-1";
      suggest?.click();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Source line: Savings balance is $1,500.00");
    const reject = Array.from(container.querySelectorAll("button")).find((button) => button.textContent === "Reject amount");
    await act(async () => {
      reject?.click();
    });
    expect(container.textContent).not.toContain("Source line: Savings balance is $1,500.00");

    await act(async () => {
      suggest?.click();
      await Promise.resolve();
    });
    const confirm = Array.from(container.querySelectorAll("button")).find((button) => button.textContent === "Confirm amount");
    await act(async () => {
      confirm?.click();
      await Promise.resolve();
    });
    await act(async () => {
      await Promise.resolve();
    });
    expect((container.querySelector("#money-savings") as HTMLInputElement).value).toBe("1500");
  });

  it("shows an explanation and a hardship draft with no send control", async () => {
    const container = await renderMoney();
    const explain = Array.from(container.querySelectorAll("button")).find((button) => button.textContent === "Explain these results");
    await act(async () => {
      explain?.click();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Weeks covered: 2. Money runs out on 2027-01-03.");

    await openMoneyTab(container, "Hardship");
    await act(async () => {
      (container.querySelector("#hardship-bill") as HTMLSelectElement).value = "bill-1";
      (container.querySelector("#hardship-reason") as HTMLInputElement).value = "layoff";
      (container.querySelector("#hardship-duration") as HTMLInputElement).value = "2 months";
    });
    const draft = Array.from(container.querySelectorAll("button")).find((button) => button.textContent === "Draft hardship request");
    await act(async () => {
      draft?.click();
      await Promise.resolve();
    });
    const body = container.querySelector("#hardship-body") as HTMLTextAreaElement;
    expect(body.value).toContain("pause City Rent");
    expect(container.textContent).not.toContain("Send letter");
    await act(async () => {
      body.value = "Edited draft";
      body.dispatchEvent(new Event("input", { bubbles: true }));
    });
  });
});
