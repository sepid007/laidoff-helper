import { describe, expect, it } from "vitest";
import { assertLoopbackBind } from "../loopback";

describe("loopback bind", () => {
  it("allows the local addresses", () => {
    expect(() => assertLoopbackBind("127.0.0.1")).not.toThrow();
    expect(() => assertLoopbackBind("localhost")).not.toThrow();
    expect(() => assertLoopbackBind("::1")).not.toThrow();
    expect(() => assertLoopbackBind(undefined)).not.toThrow();
  });

  it("refuses a public bind", () => {
    expect(() => assertLoopbackBind("0.0.0.0")).toThrow(/Refusing to bind/);
    expect(() => assertLoopbackBind(true)).toThrow(/all addresses/);
  });
});
