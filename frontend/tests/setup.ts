import { afterEach } from "vitest";

(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

window.scrollTo = () => undefined;

afterEach(() => {
  document.body.innerHTML = "";
});
