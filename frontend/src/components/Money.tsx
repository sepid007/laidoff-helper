import { FormEvent, useEffect, useState } from "react";
import {
  MoneyBill,
  MoneySnapshot,
  RunwayResponse,
  TerminationFile,
  addBill,
  addIncome,
  addSeverance,
  addSpending,
  calculateRunway,
  confirmSpendingCut,
  confirmSuggestion,
  createHardship,
  explainRunway,
  getMoney,
  getSpendingSavings,
  listFiles,
  saveHardship,
  saveMoneySettings,
  saveUnemployment,
  suggestAmounts,
  uploadMoneyDocument,
} from "../api";
import Button from "./shared/Button";
import Field from "./shared/Field";
import PageHeader from "./shared/PageHeader";
import StatusLabel from "./shared/StatusLabel";
import StatusMessage from "./shared/StatusMessage";
import Table from "./shared/Table";
import Tabs from "./shared/Tabs";

const FREQUENCIES = [
  ["weekly", "Weekly"],
  ["every_two_weeks", "Every two weeks"],
  ["twice_a_month", "Twice a month"],
  ["monthly", "Monthly"],
  ["yearly", "Yearly"],
] as const;

const QUESTIONS = [
  ["subscriptions", "Subscriptions"],
  ["memberships", "Memberships"],
  ["dining_out", "Dining out"],
  ["shopping", "Shopping"],
  ["transportation", "Transportation"],
  ["other", "Other spending"],
] as const;

const TABS = [
  ["runway", "Runway"],
  ["income", "Income"],
  ["bills", "Bills"],
  ["spending", "Spending"],
  ["suggestions", "Suggestions"],
  ["hardship", "Hardship"],
] as const;

type Tab = (typeof TABS)[number][0];

function currentMonday(): string {
  const now = new Date();
  const day = now.getDay();
  const diff = day === 0 ? -6 : 1 - day;
  const monday = new Date(now.getFullYear(), now.getMonth(), now.getDate() + diff);
  const month = String(monday.getMonth() + 1).padStart(2, "0");
  const date = String(monday.getDate()).padStart(2, "0");
  return `${monday.getFullYear()}-${month}-${date}`;
}

function money(value: number | null | undefined): string {
  if (value === null || value === undefined) {
    return "";
  }
  return value.toFixed(2);
}

function frequencyLabel(value: string): string {
  return FREQUENCIES.find(([frequency]) => frequency === value)?.[1] ?? value.replace(/_/g, " ");
}

function todayValue() {
  return new Date().toLocaleDateString("en-CA");
}

function addDays(start: string, days: number) {
  const date = new Date(`${start}T00:00:00`);
  date.setDate(date.getDate() + days);
  return date.toLocaleDateString("en-CA");
}

function fullDate(value: string) {
  return new Date(`${value}T00:00:00`).toLocaleDateString("en-US", {
    month: "long",
    day: "numeric",
    year: "numeric",
  });
}

function shortDate(value: string) {
  const today = todayValue();
  if (value === today) {
    return "Today";
  }
  if (value === addDays(today, 1)) {
    return "Tomorrow";
  }
  return new Date(`${value}T00:00:00`).toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

function DateText({ value }: { value: string }) {
  return <span title={fullDate(value)}>{shortDate(value)}</span>;
}

type Props = {
  active: boolean;
};

export default function Money({ active }: Props) {
  const [snapshot, setSnapshot] = useState<MoneySnapshot | null>(null);
  const [files, setFiles] = useState<TerminationFile[]>([]);
  const [runway, setRunway] = useState<RunwayResponse | null>(null);
  const [savings, setSavings] = useState("");
  const [weekCount, setWeekCount] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [loading, setLoading] = useState(true);
  const [whatIfBill, setWhatIfBill] = useState("");
  const [whatIfAction, setWhatIfAction] = useState("pause");
  const [whatIfAmount, setWhatIfAmount] = useState("");
  const [whatIfActive, setWhatIfActive] = useState(false);
  const [savingsRows, setSavingsRows] = useState<{ spending_id: string; name: string; monthly: number; cut_confirmed: boolean }[]>([]);
  const [savingsMessage, setSavingsMessage] = useState("");
  const [suggestions, setSuggestions] = useState<{ target: string; amount: number; source_line: string; document_name: string }[]>([]);
  const [suggestionMessage, setSuggestionMessage] = useState("");
  const [explanation, setExplanation] = useState("");
  const [draftBody, setDraftBody] = useState("");
  const [draftId, setDraftId] = useState("");
  const [uiAmount, setUiAmount] = useState("");
  const [uiStart, setUiStart] = useState("");
  const [uiEnd, setUiEnd] = useState("");
  const [tab, setTab] = useState<Tab>("runway");
  const monday = currentMonday();

  async function refresh() {
    const [moneyData, terminationFiles, cutSavings] = await Promise.all([
      getMoney(),
      listFiles(),
      getSpendingSavings(),
    ]);
    setSnapshot(moneyData);
    setFiles(terminationFiles);
    setSavings(moneyData.settings.savings === null ? "" : String(moneyData.settings.savings));
    setWeekCount(moneyData.settings.week_count === null ? "" : String(moneyData.settings.week_count));
    setUiAmount(moneyData.unemployment ? String(moneyData.unemployment.weekly_amount) : "");
    setUiStart(moneyData.unemployment?.start_date ?? "");
    setUiEnd(moneyData.unemployment?.end_date ?? "");
    setSavingsRows(cutSavings.items);
    setSavingsMessage(cutSavings.message ?? "");
    if (moneyData.settings.savings !== null && moneyData.settings.week_count !== null) {
      setRunway(await calculateRunway());
    } else {
      setRunway(null);
    }
  }

  useEffect(() => {
    if (!active) {
      return;
    }
    setLoading(true);
    setError("");
    void refresh()
      .catch((err) => setError(err instanceof Error ? err.message : "Could not load Money"))
      .finally(() => setLoading(false));
  }, [active]);

  async function run(action: () => Promise<void>) {
    setError("");
    setNotice("");
    try {
      await action();
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save Money details");
    }
  }

  async function handleSettings(event: FormEvent) {
    event.preventDefault();
    const weeks = Number(weekCount);
    if (!Number.isInteger(weeks) || weeks < 1) {
      setError("Choose a whole number of weeks of at least 1");
      return;
    }
    await run(async () => {
      await saveMoneySettings(Number(savings), weeks);
    });
  }

  async function applyWhatIf(event: FormEvent) {
    event.preventDefault();
    setError("");
    try {
      const change: Record<string, unknown> = { bill_id: whatIfBill, action: whatIfAction };
      if (whatIfAction === "change") {
        change.amount = Number(whatIfAmount);
      }
      setRunway(await calculateRunway([change]));
      setWhatIfActive(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not calculate the what-if");
    }
  }

  async function clearWhatIf() {
    setWhatIfActive(false);
    setRunway(await calculateRunway());
  }

  if (!active) {
    return null;
  }

  const counts = {
    income: (snapshot?.severance.length ?? 0) + (snapshot?.income.length ?? 0) + (snapshot?.unemployment ? 1 : 0),
    bills: snapshot?.bills.length ?? 0,
    spending: snapshot?.spendings.length ?? 0,
  };

  return (
    <div className="money-section">
      <PageHeader
        title="Money"
        description="Estimate how long savings and income can cover must-pay bills."
      />
      {loading ? <StatusMessage kind="loading" message="Loading Money..." /> : null}
      {error ? <StatusMessage kind="error" className="error" message={error} /> : null}
      {notice ? <StatusMessage kind="notice" message={notice} /> : null}

      <Tabs tabs={TABS} value={tab} onChange={setTab} label="Money tabs" counts={counts} />

      <div className="money-block" hidden={tab !== "runway"}>
        <form className="money-form" onSubmit={(event) => void handleSettings(event)}>
          <Field id="money-savings" label="Current savings">
            <input id="money-savings" inputMode="decimal" value={savings} onChange={(event) => setSavings(event.target.value)} />
          </Field>
          <Field id="money-weeks" label="Weeks to calculate">
            <input id="money-weeks" inputMode="numeric" value={weekCount} onChange={(event) => setWeekCount(event.target.value)} />
          </Field>
          <Button type="submit">Save runway details</Button>
        </form>

        <h3>Runway</h3>
        {snapshot?.settings.week_count === null || snapshot?.settings.savings === null ? (
          <StatusMessage kind="empty" message="Save savings and how many weeks to calculate first." />
        ) : null}
        {runway ? (
          <div className="money-results">
            <p>{runway.disclaimer}</p>
            {whatIfActive ? <p>What-if result. Saved bills are unchanged.</p> : null}
            <div className="money-result-grid">
              {[runway.with_unemployment, runway.without_unemployment].map((result) => (
                <div key={result.includes_unemployment ? "with" : "without"} className="money-result">
                  <h3>{result.includes_unemployment ? "With unemployment" : "Without unemployment"}</h3>
                  <p>Weeks covered: {result.weeks_covered}</p>
                  <p>
                    {result.runs_out_on
                      ? `Money runs out on ${result.runs_out_on}.`
                      : result.message}
                  </p>
                  {result.short_weeks.length > 0 ? (
                    <ul>
                      {result.short_weeks.map((week) => (
                        <li key={week.starts_on}>
                          Short week: {week.starts_on} to {week.ends_on}
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p>No short weeks.</p>
                  )}
                </div>
              ))}
            </div>
            <Button
              type="button"
              onClick={() => {
                void explainRunway()
                  .then((body) => setExplanation(body.explanation))
                  .catch((err) => setError(err instanceof Error ? err.message : "Could not explain the runway"));
              }}
            >
              Explain these results
            </Button>
            {explanation ? <p>{explanation}</p> : null}
          </div>
        ) : null}

        <h3>What-if</h3>
        <form className="money-form" onSubmit={(event) => void applyWhatIf(event)}>
          <Field id="what-if-bill" label="Bill">
            <select id="what-if-bill" value={whatIfBill} onChange={(event) => setWhatIfBill(event.target.value)}>
              <option value="">Choose a bill</option>
              {snapshot?.bills.map((bill) => (
                <option key={bill.id} value={bill.id}>
                  {bill.lender}
                </option>
              ))}
            </select>
          </Field>
          <Field id="what-if-action" label="What-if">
            <select id="what-if-action" value={whatIfAction} onChange={(event) => setWhatIfAction(event.target.value)}>
              <option value="change">Change amount</option>
              <option value="pause">Pause</option>
              <option value="remove">Remove</option>
            </select>
          </Field>
          {whatIfAction === "change" ? (
            <Field id="what-if-amount" label="What-if amount">
              <input id="what-if-amount" value={whatIfAmount} onChange={(event) => setWhatIfAmount(event.target.value)} />
            </Field>
          ) : null}
          <div className="money-actions">
            <Button type="submit">See what-if runway</Button>
            <Button type="button" variant="secondary" onClick={() => void clearWhatIf()}>
              Clear what-if
            </Button>
          </div>
        </form>
      </div>

      <div className="money-block" hidden={tab !== "income"}>
        <form
          className="money-form"
          onSubmit={(event) => {
            event.preventDefault();
            const form = event.currentTarget;
            const amount = Number((form.elements.namedItem("severance-amount") as HTMLInputElement).value);
            const payDate = (form.elements.namedItem("severance-date") as HTMLInputElement).value;
            void run(async () => {
              await addSeverance(amount, payDate);
              form.reset();
            });
          }}
        >
          <h3>Severance</h3>
          <Field id="severance-amount" label="After-tax amount">
            <input id="severance-amount" name="severance-amount" inputMode="decimal" />
          </Field>
          <Field id="severance-date" label="Pay date">
            <input id="severance-date" name="severance-date" type="date" />
          </Field>
          <Button type="submit">Save severance</Button>
        </form>
        {snapshot?.severance.length ? (
          <Table className="money-table" wrapClassName="money-table-wrap">
            <thead>
              <tr>
                <th scope="col">Amount</th>
                <th scope="col">Pay date</th>
              </tr>
            </thead>
            <tbody>
              {snapshot.severance.map((item) => (
                <tr key={item.id}>
                  <td data-label="Amount">${money(item.amount)}</td>
                  <td data-label="Pay date">
                    <DateText value={item.pay_date} />
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        ) : null}

        <form
          className="money-form"
          onSubmit={(event) => {
            event.preventDefault();
            void run(async () => {
              await saveUnemployment(Number(uiAmount), uiStart, uiEnd);
            });
          }}
        >
          <h3>Unemployment</h3>
          <Field id="ui-amount" label="Weekly amount">
            <input id="ui-amount" name="ui-amount" inputMode="decimal" value={uiAmount} onChange={(event) => setUiAmount(event.target.value)} />
          </Field>
          <Field id="ui-start" label="Start date">
            <input id="ui-start" name="ui-start" type="date" value={uiStart} onChange={(event) => setUiStart(event.target.value)} />
          </Field>
          <Field id="ui-end" label="End date">
            <input id="ui-end" name="ui-end" type="date" value={uiEnd} onChange={(event) => setUiEnd(event.target.value)} />
          </Field>
          <Button type="submit">Save unemployment</Button>
        </form>

        <form
          className="money-form"
          onSubmit={(event) => {
            event.preventDefault();
            const form = event.currentTarget;
            void run(async () => {
              await addIncome(
                Number((form.elements.namedItem("income-amount") as HTMLInputElement).value),
                (form.elements.namedItem("income-date") as HTMLInputElement).value,
              );
              form.reset();
            });
          }}
        >
          <h3>Other income</h3>
          <Field id="income-amount" label="Amount">
            <input id="income-amount" name="income-amount" inputMode="decimal" />
          </Field>
          <Field id="income-date" label="Arrival date">
            <input id="income-date" name="income-date" type="date" />
          </Field>
          <Button type="submit">Save other income</Button>
        </form>
        {snapshot?.income.length ? (
          <Table className="money-table" wrapClassName="money-table-wrap">
            <thead>
              <tr>
                <th scope="col">Amount</th>
                <th scope="col">Arrival date</th>
              </tr>
            </thead>
            <tbody>
              {snapshot.income.map((item) => (
                <tr key={item.id}>
                  <td data-label="Amount">${money(item.amount)}</td>
                  <td data-label="Arrival date">
                    <DateText value={item.arrives_on} />
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        ) : null}
      </div>

      <div className="money-block" hidden={tab !== "bills"}>
        <form
          className="money-form"
          onSubmit={(event) => {
            event.preventDefault();
            const form = event.currentTarget;
            void run(async () => {
              await addBill({
                amount: Number((form.elements.namedItem("bill-amount") as HTMLInputElement).value),
                due_date: (form.elements.namedItem("bill-date") as HTMLInputElement).value,
                frequency: (form.elements.namedItem("bill-frequency") as HTMLSelectElement).value,
                lender: (form.elements.namedItem("bill-lender") as HTMLInputElement).value,
                priority: (form.elements.namedItem("bill-priority") as HTMLSelectElement).value as MoneyBill["priority"],
              });
              form.reset();
            });
          }}
        >
          <h3>Bills</h3>
          <Field id="bill-amount" label="Amount">
            <input id="bill-amount" name="bill-amount" inputMode="decimal" />
          </Field>
          <Field id="bill-date" label="Due date">
            <input id="bill-date" name="bill-date" type="date" />
          </Field>
          <Field id="bill-frequency" label="How often">
            <select id="bill-frequency" name="bill-frequency" defaultValue="monthly">
              {FREQUENCIES.map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </Field>
          <Field id="bill-lender" label="Lender">
            <input id="bill-lender" name="bill-lender" />
          </Field>
          <Field id="bill-priority" label="Must pay or can wait">
            <select id="bill-priority" name="bill-priority" defaultValue="must_pay">
              <option value="must_pay">Must pay</option>
              <option value="can_wait">Can wait</option>
            </select>
          </Field>
          <Button type="submit">Save bill</Button>
        </form>
        {snapshot?.bills.length ? (
          <Table className="money-table" wrapClassName="money-table-wrap">
            <thead>
              <tr>
                <th scope="col">Lender</th>
                <th scope="col">Amount</th>
                <th scope="col">Due date</th>
                <th scope="col">How often</th>
                <th scope="col">Priority</th>
              </tr>
            </thead>
            <tbody>
              {snapshot.bills.map((bill) => (
                <tr key={bill.id}>
                  <td data-label="Lender">{bill.lender}</td>
                  <td data-label="Amount">${money(bill.amount)}</td>
                  <td data-label="Due date">
                    <DateText value={bill.due_date} />
                  </td>
                  <td data-label="How often">{frequencyLabel(bill.frequency)}</td>
                  <td data-label="Priority">
                    <StatusLabel status={bill.priority === "can_wait" ? "Can wait" : "Must pay"} />
                    {bill.priority === "can_wait" ? <span className="money-note">Left out of the runway</span> : null}
                    <span className="visually-hidden">
                      {bill.priority === "can_wait" ? "can wait, left out of the runway" : "must pay"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        ) : (
          <p className="money-empty-copy">No bills saved yet.</p>
        )}
      </div>

      <div className="money-block" hidden={tab !== "spending"}>
        <h3>Spending</h3>
        <p>Where does the money go? Skip a question to leave it blank.</p>
        <div className="money-questions">
          {QUESTIONS.map(([category, label]) => (
            <form
              className="money-form"
              key={category}
              onSubmit={(event) => {
                event.preventDefault();
                const form = event.currentTarget;
                const name = (form.elements.namedItem(`${category}-name`) as HTMLInputElement).value.trim();
                if (!name) {
                  return;
                }
                void run(async () => {
                  await addSpending({
                    category,
                    name,
                    amount: Number((form.elements.namedItem(`${category}-amount`) as HTMLInputElement).value),
                    frequency: (form.elements.namedItem(`${category}-frequency`) as HTMLSelectElement).value,
                    paid_on: (form.elements.namedItem(`${category}-paid`) as HTMLInputElement).value,
                    can_cut: (form.elements.namedItem(`${category}-cut`) as HTMLInputElement).checked,
                    counts_in_runway: (form.elements.namedItem(`${category}-count`) as HTMLInputElement).checked,
                  });
                  form.reset();
                });
              }}
            >
              <h3>{label}</h3>
              <Field id={`${category}-name`} label="Name">
                <input id={`${category}-name`} name={`${category}-name`} />
              </Field>
              <Field id={`${category}-amount`} label="Amount">
                <input id={`${category}-amount`} name={`${category}-amount`} inputMode="decimal" />
              </Field>
              <Field id={`${category}-frequency`} label="How often">
                <select id={`${category}-frequency`} name={`${category}-frequency`} defaultValue="monthly">
                  {FREQUENCIES.map(([value, option]) => (
                    <option key={value} value={value}>
                      {option}
                    </option>
                  ))}
                </select>
              </Field>
              <Field id={`${category}-paid`} label="When it is paid">
                <input id={`${category}-paid`} name={`${category}-paid`} type="date" defaultValue={monday} />
              </Field>
              <label className="money-check">
                <input type="checkbox" name={`${category}-cut`} /> Can be cut
              </label>
              <label className="money-check">
                <input type="checkbox" name={`${category}-count`} /> Count in the runway
              </label>
              <Button type="submit">Save {label.toLowerCase()}</Button>
            </form>
          ))}
        </div>
        <h3>Saved spending</h3>
        {snapshot?.spendings.length ? (
          <Table className="money-table" wrapClassName="money-table-wrap">
            <thead>
              <tr>
                <th scope="col">Name</th>
                <th scope="col">Amount</th>
                <th scope="col">How often</th>
                <th scope="col">Runway</th>
                <th scope="col">Cut</th>
              </tr>
            </thead>
            <tbody>
              {snapshot.spendings.map((item) => (
                <tr key={item.id}>
                  <td data-label="Name">{item.name}</td>
                  <td data-label="Amount">${money(item.amount)}</td>
                  <td data-label="How often">{frequencyLabel(item.frequency)}</td>
                  <td data-label="Runway">
                    <StatusLabel status={item.counts_in_runway ? "Counted" : "Left out"} />
                    <span className="visually-hidden">
                      {item.counts_in_runway ? "counted in the runway" : "left out of the runway"}
                    </span>
                  </td>
                  <td data-label="Cut">
                    {item.cut_confirmed ? (
                      <StatusLabel status="Cut confirmed" />
                    ) : item.can_cut ? (
                      <StatusLabel status="Can be cut" />
                    ) : (
                      <span className="money-empty">—</span>
                    )}
                    {item.can_cut && !item.cut_confirmed ? <span className="visually-hidden">can be cut</span> : null}
                    {item.cut_confirmed ? <span className="visually-hidden">cut confirmed</span> : null}
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        ) : (
          <p className="money-empty-copy">No spending saved yet.</p>
        )}
        <h3>Cuts</h3>
        {savingsMessage ? <p>{savingsMessage}</p> : null}
        {savingsRows.length ? (
          <Table className="money-table" wrapClassName="money-table-wrap">
            <thead>
              <tr>
                <th scope="col">Spending</th>
                <th scope="col">Status</th>
                <th scope="col">Actions</th>
              </tr>
            </thead>
            <tbody>
              {savingsRows.map((row) => (
                <tr key={row.spending_id}>
                  <td data-label="Spending">
                    {row.name}: ${money(row.monthly)} a month
                  </td>
                  <td data-label="Status">
                    {row.cut_confirmed ? <StatusLabel status="Cut confirmed" /> : <span className="money-empty">—</span>}
                    {row.cut_confirmed ? <span className="visually-hidden">cut confirmed</span> : null}
                  </td>
                  <td data-label="Actions">
                    {!row.cut_confirmed ? (
                      <Button
                        type="button"
                        onClick={() => {
                          void run(async () => {
                            await confirmSpendingCut(row.spending_id);
                          });
                        }}
                      >
                        Confirm cut
                      </Button>
                    ) : (
                      <span className="money-empty">—</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        ) : null}
      </div>

      <div className="money-block" hidden={tab !== "suggestions"}>
        <h3>Amount suggestions</h3>
        <form
          className="money-form"
          onSubmit={(event) => {
            event.preventDefault();
            const form = event.currentTarget;
            const file = (form.elements.namedItem("money-file") as HTMLInputElement).files?.[0];
            if (!file) {
              setError("Choose a file to upload");
              return;
            }
            void run(async () => {
              await uploadMoneyDocument(file);
            });
          }}
        >
          <Field id="money-file" label="Upload a Money document">
            <input id="money-file" name="money-file" type="file" />
          </Field>
          <Button type="submit">Upload document</Button>
        </form>
        <div className="money-form">
          <Field id="suggestion-source" label="Document for suggestions">
            <select id="suggestion-source" defaultValue="">
              <option value="">Choose a document</option>
              {snapshot?.documents.map((document) => (
                <option key={document.id} value={`money:${document.id}`}>
                  Money upload: {document.original_name}
                </option>
              ))}
              {files.map((document) => (
                <option key={document.id} value={`termination:${document.id}`}>
                  Termination file: {document.original_name}
                </option>
              ))}
            </select>
          </Field>
          <Button
            type="button"
            onClick={() => {
              const value = (document.getElementById("suggestion-source") as HTMLSelectElement).value;
              const [source, documentId] = value.split(":");
              if (!documentId) {
                setError("Choose a document");
                return;
              }
              setError("");
              void suggestAmounts(source as "money" | "termination", documentId)
                .then((body) => {
                  setSuggestions(body.suggestions);
                  setSuggestionMessage(body.message ?? "");
                })
                .catch((err) => setError(err instanceof Error ? err.message : "Could not suggest amounts"));
            }}
          >
            Suggest amounts
          </Button>
        </div>
        {suggestionMessage ? <p>{suggestionMessage}</p> : null}
        <ul className="money-suggestions">
          {suggestions.map((suggestion, index) => (
            <li key={`${suggestion.source_line}-${index}`} id={`suggestion-${index}`}>
              <p>
                ${money(suggestion.amount)} from {suggestion.document_name}
              </p>
              <p>Source line: {suggestion.source_line}</p>
              {suggestion.target === "severance_amount" ? (
                <Field id={`pay-date-${index}`} label="Pay date">
                  <input id={`pay-date-${index}`} name="pay_date" type="date" />
                </Field>
              ) : null}
              {suggestion.target === "other_income_amount" ? (
                <Field id={`arrives-${index}`} label="Arrival date">
                  <input id={`arrives-${index}`} name="arrives_on" type="date" />
                </Field>
              ) : null}
              {suggestion.target === "unemployment_weekly_amount" ? (
                <>
                  <Field id={`ui-start-${index}`} label="Start date">
                    <input id={`ui-start-${index}`} name="start_date" type="date" />
                  </Field>
                  <Field id={`ui-end-${index}`} label="End date">
                    <input id={`ui-end-${index}`} name="end_date" type="date" />
                  </Field>
                </>
              ) : null}
              {suggestion.target === "bill_amount" ? (
                <>
                  <Field id={`due-${index}`} label="Due date">
                    <input id={`due-${index}`} name="due_date" type="date" />
                  </Field>
                  <Field id={`freq-${index}`} label="How often">
                    <select id={`freq-${index}`} name="frequency" defaultValue="monthly">
                      {FREQUENCIES.map(([value, label]) => (
                        <option key={value} value={value}>
                          {label}
                        </option>
                      ))}
                    </select>
                  </Field>
                  <Field id={`lender-${index}`} label="Lender">
                    <input id={`lender-${index}`} name="lender" />
                  </Field>
                  <Field id={`priority-${index}`} label="Must pay or can wait">
                    <select id={`priority-${index}`} name="priority" defaultValue="must_pay">
                      <option value="must_pay">Must pay</option>
                      <option value="can_wait">Can wait</option>
                    </select>
                  </Field>
                </>
              ) : null}
              {suggestion.target === "spending_amount" ? (
                <>
                  <Field id={`spend-name-${index}`} label="Spending name">
                    <input id={`spend-name-${index}`} name="name" />
                  </Field>
                  <Field id={`spend-cat-${index}`} label="Category">
                    <select id={`spend-cat-${index}`} name="category" defaultValue="other">
                      {QUESTIONS.map(([value, label]) => (
                        <option key={value} value={value}>
                          {label}
                        </option>
                      ))}
                    </select>
                  </Field>
                  <Field id={`spend-paid-${index}`} label="When it is paid">
                    <input id={`spend-paid-${index}`} name="paid_on" type="date" defaultValue={monday} />
                  </Field>
                  <input type="hidden" name="frequency" value="monthly" />
                </>
              ) : null}
              <div className="money-actions">
                <Button
                  type="button"
                  onClick={() => {
                    const card = (document.getElementById(`suggestion-${index}`) as HTMLElement | null);
                    const value = (name: string) =>
                      (card?.querySelector(`[name="${name}"]`) as HTMLInputElement | HTMLSelectElement | null)?.value ?? "";
                    void run(async () => {
                      await confirmSuggestion({
                        target: suggestion.target,
                        amount: suggestion.amount,
                        pay_date: value("pay_date") || undefined,
                        arrives_on: value("arrives_on") || undefined,
                        start_date: value("start_date") || undefined,
                        end_date: value("end_date") || undefined,
                        due_date: value("due_date") || undefined,
                        frequency: value("frequency") || undefined,
                        lender: value("lender") || undefined,
                        priority: value("priority") || undefined,
                        category: value("category") || undefined,
                        name: value("name") || undefined,
                        paid_on: value("paid_on") || undefined,
                        can_cut: false,
                        counts_in_runway: true,
                      });
                      setSuggestions((current) => current.filter((_, itemIndex) => itemIndex !== index));
                    });
                  }}
                >
                  Confirm amount
                </Button>
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => setSuggestions((current) => current.filter((_, itemIndex) => itemIndex !== index))}
                >
                  Reject amount
                </Button>
              </div>
            </li>
          ))}
        </ul>
      </div>

      <div className="money-block" hidden={tab !== "hardship"}>
        <h3>Hardship request</h3>
        <form
          className="money-form"
          onSubmit={(event) => {
            event.preventDefault();
            const form = event.currentTarget;
            setError("");
            void createHardship({
              bill_id: (form.elements.namedItem("hardship-bill") as HTMLSelectElement).value,
              reason: (form.elements.namedItem("hardship-reason") as HTMLInputElement).value,
              request_kind: (form.elements.namedItem("hardship-kind") as HTMLSelectElement).value,
              duration: (form.elements.namedItem("hardship-duration") as HTMLInputElement).value,
            })
              .then((draft) => {
                setDraftId(draft.id);
                setDraftBody(draft.body);
              })
              .catch((err) => setError(err instanceof Error ? err.message : "Could not draft the request"));
          }}
        >
          <Field id="hardship-bill" label="Bill">
            <select id="hardship-bill" name="hardship-bill" defaultValue="">
              <option value="">Choose a bill</option>
              {snapshot?.bills.map((bill) => (
                <option key={bill.id} value={bill.id}>
                  {bill.lender}
                </option>
              ))}
            </select>
          </Field>
          <Field id="hardship-reason" label="Reason">
            <input id="hardship-reason" name="hardship-reason" />
          </Field>
          <Field id="hardship-kind" label="Request">
            <select id="hardship-kind" name="hardship-kind" defaultValue="pause">
              <option value="pause">Pause payments</option>
              <option value="lower_payment">Lower the payment</option>
              <option value="waive_fee">Waive a fee</option>
            </select>
          </Field>
          <Field id="hardship-duration" label="How long">
            <input id="hardship-duration" name="hardship-duration" />
          </Field>
          <Button type="submit">Draft hardship request</Button>
        </form>
        {draftBody ? (
          <div className="money-form">
            <Field id="hardship-body" label="Draft">
              <textarea id="hardship-body" value={draftBody} onChange={(event) => setDraftBody(event.target.value)} rows={8} />
            </Field>
            <Button
              type="button"
              onClick={() => {
                void saveHardship(draftId, draftBody)
                  .then(() => setNotice("Draft saved. Send it yourself."))
                  .catch((err) => setError(err instanceof Error ? err.message : "Could not save the draft"));
              }}
            >
              Keep edited draft
            </Button>
          </div>
        ) : null}
      </div>
    </div>
  );
}
