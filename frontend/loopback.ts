export function assertLoopbackBind(host: string | boolean | undefined): void {
  if (host === undefined || host === false) {
    return;
  }
  if (host === true) {
    throw new Error(
      "LaidOff Helper only starts on a loopback address (127.0.0.1, ::1, or localhost). Refusing to bind to all addresses.",
    );
  }
  const cleaned = host.trim().replace(/^\[|\]$/g, "").toLowerCase();
  const loopback =
    cleaned === "localhost" ||
    cleaned === "::1" ||
    cleaned === "127.0.0.1" ||
    /^127(?:\.\d{1,3}){3}$/.test(cleaned);
  if (!loopback) {
    throw new Error(
      `LaidOff Helper only starts on a loopback address (127.0.0.1, ::1, or localhost). Refusing to bind to ${host}.`,
    );
  }
}
