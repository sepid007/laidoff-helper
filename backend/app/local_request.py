from __future__ import annotations

from urllib.parse import urlparse

LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}
LOCAL_PORTS = {"8000", "5173"}
REJECT_MESSAGE = "This request did not come from LaidOff Helper's local address."


def _split_host(value: str) -> tuple[str, str]:
    host = (value or "").strip().lower()
    if host.startswith("["):
        end = host.find("]")
        name = host[1:end] if end != -1 else host
        port = host[end + 2 :] if end != -1 and host[end + 1 : end + 2] == ":" else ""
        return name, port
    if host.count(":") == 1:
        name, port = host.split(":", 1)
        return name, port
    return host, ""


def host_allowed(value: str | None) -> bool:
    if not value:
        return False
    name, port = _split_host(value)
    if name not in LOCAL_HOSTS:
        return False
    return port in LOCAL_PORTS or port == ""


def origin_allowed(value: str | None) -> bool:
    if value is None or value.strip() == "":
        return True
    parsed = urlparse(value.strip())
    if parsed.scheme != "http" or parsed.username or parsed.password:
        return False
    if parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
        return False
    host = parsed.hostname or ""
    port = str(parsed.port or "")
    if host.lower() not in LOCAL_HOSTS:
        return False
    return port in LOCAL_PORTS or port == ""


def request_allowed(host: str | None, origin: str | None) -> bool:
    return host_allowed(host) and origin_allowed(origin)
