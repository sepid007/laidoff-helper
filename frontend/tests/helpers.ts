import { vi } from "vitest";

type Handler = (input: RequestInfo | URL, init?: RequestInit) => Promise<Response> | Response;

export function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

export function mockFetch(handler: Handler) {
  vi.stubGlobal("fetch", vi.fn(handler));
}
