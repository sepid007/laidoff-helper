import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import Button from "../src/components/shared/Button";
import Field from "../src/components/shared/Field";
import Panel from "../src/components/shared/Panel";
import StatusMessage from "../src/components/shared/StatusMessage";

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
});

async function render(node: JSX.Element) {
  const container = document.createElement("div");
  document.body.appendChild(container);
  const root = createRoot(container);
  await act(async () => {
    root.render(node);
  });
  return container;
}

describe("shared components", () => {
  it("renders a panel with a title", async () => {
    const container = await render(
      <Panel title="Profile">
        <p>Body</p>
      </Panel>,
    );
    expect(container.querySelector(".panel h2")?.textContent).toBe("Profile");
    expect(container.textContent).toContain("Body");
  });

  it("renders a button and a field", async () => {
    const container = await render(
      <Field id="name" label="Name">
        <input id="name" />
        <Button type="button">Save profile</Button>
      </Field>,
    );
    expect(container.querySelector(".field label")?.getAttribute("for")).toBe("name");
    expect(container.querySelector("button.button")?.textContent).toBe("Save profile");
  });

  it("renders loading, empty, and error states", async () => {
    const loading = await render(<StatusMessage kind="loading" message="Loading..." />);
    expect(loading.querySelector(".status-loading")?.textContent).toContain("Loading...");

    const empty = await render(<StatusMessage kind="empty" message="No files uploaded yet." />);
    expect(empty.querySelector(".status-empty")?.textContent).toContain("No files uploaded yet.");

    const error = await render(<StatusMessage kind="error" message="Could not load profile" />);
    expect(error.querySelector(".status-error")?.getAttribute("role")).toBe("alert");
    expect(error.textContent).toContain("Could not load profile");
  });
});
