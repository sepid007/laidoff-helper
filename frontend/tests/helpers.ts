import { vi } from "vitest";

type Handler = (input: RequestInfo | URL, init?: RequestInit) => Promise<Response> | Response;

export function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

export function sessionAnswer(email: string | null, emailEnabled = false): Response {
  return jsonResponse(
    email
      ? { signed_in: true, email_enabled: emailEnabled, email, is_demo: false }
      : { signed_in: false, email_enabled: emailEnabled },
  );
}

/** Answers as a signed-in person. Tests of the login pages use mockFetchAsIs instead. */
export function mockFetch(handler: Handler) {
  mockFetchAsIs((input, init) =>
    String(input) === "/api/auth/session" ? sessionAnswer("alex@example.com") : handler(input, init),
  );
}

export function mockFetchAsIs(handler: Handler) {
  vi.stubGlobal("fetch", vi.fn(handler));
}
