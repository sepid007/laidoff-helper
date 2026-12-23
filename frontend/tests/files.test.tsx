import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import { jsonResponse, mockFetch } from "./helpers";

afterEach(() => {
  vi.unstubAllGlobals();
});

async function renderApp() {
  const container = document.createElement("div");
  document.body.appendChild(container);
  const root = createRoot(container);
  await act(async () => {
    root.render(<App />);
  });
  return container;
}

describe("files", () => {
  it("asks for a profile before showing file upload", async () => {
    mockFetch(async () => jsonResponse({ detail: "Profile not found" }, 404));
    const container = await renderApp();
    expect(container.textContent).toContain("Save a profile with your name first.");
    expect(container.querySelector("#termination-file")).toBeNull();
  });

  it("uploads, lists, and deletes a file", async () => {
    let files: Array<{ id: string; original_name: string; size_bytes: number; uploaded_at: string }> =
      [];
    mockFetch(async (input, init) => {
      const url = String(input);
      if (url === "/api/profile") {
        return jsonResponse({ name: "Alex Rivera", updated_at: "now" });
      }
      if (url === "/api/files" && (!init || !init.method || init.method === "GET")) {
        return jsonResponse({ files });
      }
      if (url === "/api/files" && init?.method === "POST") {
        files = [
          {
            id: "file-1",
            original_name: "agreement.pdf",
            size_bytes: 12,
            uploaded_at: "now",
          },
        ];
        return jsonResponse(files[0], 201);
      }
      if (url === "/api/files/file-1" && init?.method === "DELETE") {
        files = [];
        return new Response(null, { status: 204 });
      }
      if (url === "/api/checklist") {
        return jsonResponse({ tasks: [] });
      }
      return jsonResponse({ detail: "not found" }, 404);
    });

    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });

    const input = container.querySelector("#termination-file") as HTMLInputElement;
    const file = new File(["%PDF"], "agreement.pdf", { type: "application/pdf" });
    await act(async () => {
      Object.defineProperty(input, "files", { value: [file] });
      input.dispatchEvent(new Event("change", { bubbles: true }));
    });
    const uploadButton = Array.from(container.querySelectorAll("button")).find(
      (button) => button.textContent === "Upload file",
    );
    await act(async () => {
      uploadButton?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });
    expect(container.textContent).toContain("agreement.pdf");
    expect(container.textContent).toContain("File uploaded.");

    const deleteButton = Array.from(container.querySelectorAll("button")).find(
      (button) => button.textContent === "Delete",
    );
    await act(async () => {
      deleteButton?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    });
    expect(container.textContent).not.toContain("agreement.pdf");
    expect(container.textContent).toContain("File deleted.");
  });
});
