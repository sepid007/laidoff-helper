import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import { jsonResponse, mockFetch } from "./helpers";

type FakeResult = { isFinal: boolean; 0: { transcript: string } };

class FakeRecognition {
  static instances: FakeRecognition[] = [];
  static availableStatus = "unavailable";
  continuous = false;
  interimResults = false;
  lang = "";
  processLocally = false;
  onresult: ((event: { resultIndex: number; results: FakeResult[] }) => void) | null = null;
  onerror: ((event: { error: string }) => void) | null = null;
  onend: (() => void) | null = null;
  starts = 0;

  constructor() {
    FakeRecognition.instances.push(this);
  }

  static available() {
    return Promise.resolve(FakeRecognition.availableStatus);
  }

  start() {
    this.starts += 1;
  }

  stop() {
    this.onend?.();
  }

  abort() {
    this.onend?.();
  }

  emit(transcript: string, isFinal: boolean) {
    this.onresult?.({ resultIndex: 0, results: [{ isFinal, 0: { transcript } }] });
  }

  fail(error: string) {
    this.onerror?.({ error });
  }
}

afterEach(() => {
  document.body.innerHTML = "";
  window.localStorage.clear();
  FakeRecognition.instances = [];
  FakeRecognition.availableStatus = "unavailable";
  delete (window as Window & { SpeechRecognition?: unknown }).SpeechRecognition;
  delete (window as Window & { webkitSpeechRecognition?: unknown }).webkitSpeechRecognition;
  vi.unstubAllGlobals();
  window.history.replaceState(null, "", "#profile");
});

function setInput(element: HTMLInputElement | HTMLTextAreaElement, value: string) {
  const proto = element instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
  const setter = Object.getOwnPropertyDescriptor(proto, "value")?.set;
  setter?.call(element, value);
  element.dispatchEvent(new Event("input", { bubbles: true }));
}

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

function button(container: HTMLElement, label: string) {
  return Array.from(container.querySelectorAll("button")).find((item) => item.textContent === label) as
    | HTMLButtonElement
    | undefined;
}

function mockJournals(body = "") {
  mockFetch(async (input, init) => {
    const url = String(input);
    const method = init?.method ?? "GET";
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
      return jsonResponse({ configured: true });
    }
    if (url === "/api/journals/unlock" && method === "POST") {
      return jsonResponse({ token: "token-1" });
    }
    if (url === "/api/journals" && method === "GET") {
      const today = new Date();
      const entryDate = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}-${String(today.getDate()).padStart(2, "0")}`;
      return jsonResponse({
        journals: body ? [{ entry_date: entryDate, body, word_count: body.split(/\s+/).length, updated_at: "now" }] : [],
      });
    }
    if (url.startsWith("/api/journals/") && method === "PUT") {
      const payload = JSON.parse(String(init?.body));
      return jsonResponse({
        entry_date: url.split("/").pop(),
        body: payload.body,
        word_count: String(payload.body).trim().split(/\s+/).length,
        updated_at: "now",
      });
    }
    return jsonResponse({ detail: "not found" }, 404);
  });
}

async function openJournals(container: HTMLElement) {
  await act(async () => {
    (container.querySelector('nav a[href="#journals"]') as HTMLAnchorElement).click();
    await Promise.resolve();
  });
  await act(async () => {
    setInput(container.querySelector("#journal-password") as HTMLInputElement, "quiet-harbor");
  });
  await act(async () => {
    button(container, "Unlock journals")?.click();
    await Promise.resolve();
  });
  await act(async () => {
    await Promise.resolve();
  });
}

async function startDictation(container: HTMLElement) {
  await act(async () => {
    (container.querySelector(".dictation-mic") as HTMLButtonElement).click();
    await Promise.resolve();
  });
  if (button(container, "Continue")) {
    await act(async () => {
      button(container, "Continue")?.click();
      await Promise.resolve();
    });
  }
  if (button(container, "Continue")) {
    await act(async () => {
      button(container, "Continue")?.click();
      await Promise.resolve();
    });
  }
}

describe("dictation", () => {
  it("inserts spoken words at the cursor without replacing existing text", async () => {
    (window as Window & { SpeechRecognition?: unknown }).SpeechRecognition = FakeRecognition;
    FakeRecognition.availableStatus = "available";
    window.localStorage.setItem("laidoff-dictation-notice", "yes");
    window.history.replaceState(null, "", "#journals");
    mockJournals("Hello world");
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    await openJournals(container);

    const field = container.querySelector("#journal-body") as HTMLTextAreaElement;
    expect(container.querySelector(".dictation-mic")).toBeTruthy();
    field.focus();
    field.setSelectionRange(5, 5);

    await startDictation(container);
    const recognition = FakeRecognition.instances[0];
    expect(recognition.lang).toBe("en-US");
    expect(recognition.processLocally).toBe(true);
    expect(recognition.continuous).toBe(true);

    await act(async () => {
      recognition.emit("there", false);
    });
    expect(field.value).toBe("Hello there world");

    await act(async () => {
      recognition.emit("there friends", true);
    });
    expect(field.value).toBe("Hello there friends world");

    await act(async () => {
      (container.querySelector(".dictation-mic") as HTMLButtonElement).click();
    });
    expect(container.querySelector(".dictation-mic")?.classList.contains("is-listening")).toBe(false);

    await act(async () => {
      setInput(field, "Hello there friends world today");
    });
    await act(async () => {
      button(container, "Save journal")?.click();
      await Promise.resolve();
    });
    expect(container.textContent).toContain("Journal saved.");
  });

  it("keeps listening after a short pause", async () => {
    (window as Window & { SpeechRecognition?: unknown }).SpeechRecognition = FakeRecognition;
    FakeRecognition.availableStatus = "available";
    window.localStorage.setItem("laidoff-dictation-notice", "yes");
    window.history.replaceState(null, "", "#journals");
    mockJournals();
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    await openJournals(container);
    await startDictation(container);
    const recognition = FakeRecognition.instances[0];
    expect(recognition.starts).toBe(1);
    await act(async () => {
      recognition.onend?.();
    });
    expect(recognition.starts).toBe(2);
    expect(container.querySelector(".dictation-mic")?.textContent).toBe("Listening");
  });

  it("shows the listening state", async () => {
    (window as Window & { SpeechRecognition?: unknown }).SpeechRecognition = FakeRecognition;
    FakeRecognition.availableStatus = "available";
    window.localStorage.setItem("laidoff-dictation-notice", "yes");
    window.history.replaceState(null, "", "#journals");
    mockJournals();
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    await openJournals(container);
    expect(container.querySelector(".dictation-mic")?.textContent).toBe("Dictate");
    await startDictation(container);
    expect(container.querySelector(".dictation-mic")?.classList.contains("is-listening")).toBe(true);
    expect(container.textContent).toContain("Listening");
  });

  it("asks before first use and before the online service", async () => {
    (window as Window & { webkitSpeechRecognition?: unknown }).webkitSpeechRecognition = FakeRecognition;
    window.history.replaceState(null, "", "#journals");
    mockJournals();
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    await openJournals(container);

    await act(async () => {
      (container.querySelector(".dictation-mic") as HTMLButtonElement).click();
    });
    expect(container.textContent).toContain("The browser may send audio to an outside service.");
    expect(FakeRecognition.instances).toHaveLength(0);

    await act(async () => {
      button(container, "Continue")?.click();
      await Promise.resolve();
    });
    await act(async () => {
      await Promise.resolve();
    });
    expect(container.textContent).toContain("On-device recognition is not available.");
    expect(FakeRecognition.instances).toHaveLength(0);

    await act(async () => {
      button(container, "Continue")?.click();
    });
    expect(FakeRecognition.instances).toHaveLength(1);
    expect(FakeRecognition.instances[0].processLocally).toBe(false);
  });

  it("stops when the section changes and shows failure messages", async () => {
    (window as Window & { SpeechRecognition?: unknown }).SpeechRecognition = FakeRecognition;
    FakeRecognition.availableStatus = "available";
    window.localStorage.setItem("laidoff-dictation-notice", "yes");
    window.history.replaceState(null, "", "#journals");
    mockJournals("Keep me");
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    await openJournals(container);
    await startDictation(container);
    const recognition = FakeRecognition.instances[0];

    await act(async () => {
      recognition.fail("not-allowed");
    });
    expect(container.textContent).toContain("Microphone access was denied.");
    expect((container.querySelector("#journal-body") as HTMLTextAreaElement).value).toBe("Keep me");

    await startDictation(container);
    await act(async () => {
      FakeRecognition.instances[FakeRecognition.instances.length - 1].fail("network");
    });
    expect(container.textContent).toContain("The speech connection failed.");

    await startDictation(container);
    await act(async () => {
      FakeRecognition.instances[FakeRecognition.instances.length - 1].fail("no-speech");
    });
    expect(container.textContent).toContain("No speech was heard.");

    await act(async () => {
      (container.querySelector('nav a[href="#profile"]') as HTMLAnchorElement).click();
      await Promise.resolve();
    });
    await act(async () => {
      (container.querySelector('nav a[href="#journals"]') as HTMLAnchorElement).click();
      await Promise.resolve();
    });
    expect(container.querySelector(".dictation-mic")?.classList.contains("is-listening")).toBe(false);
  });

  it("hides the microphone button when speech recognition is unsupported", async () => {
    window.history.replaceState(null, "", "#journals");
    mockJournals();
    const container = await renderApp();
    await act(async () => {
      await Promise.resolve();
    });
    await openJournals(container);
    expect(container.querySelector("#journal-body")).toBeTruthy();
    expect(container.querySelector(".dictation-mic")).toBeNull();
  });
});
