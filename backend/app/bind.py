from __future__ import annotations

import ipaddress
import os
import socket
import sys

LOOPBACK_MESSAGE = (
    "LaidOff Helper only starts on a loopback address "
    "(127.0.0.1, ::1, or localhost). Refusing to bind to {host}."
)


def bind_host_from_argv(argv: list[str] | None = None, environ: dict[str, str] | None = None) -> str:
    args = list(sys.argv if argv is None else argv)
    env = os.environ if environ is None else environ
    host = env.get("UVICORN_HOST") or "127.0.0.1"
    index = 0
    while index < len(args):
        arg = args[index]
        if arg == "--host" and index + 1 < len(args):
            host = args[index + 1]
            index += 2
            continue
        if arg.startswith("--host="):
            host = arg.split("=", 1)[1]
        index += 1
    return host.strip() or "127.0.0.1"


def is_loopback_bind(host: str) -> bool:
    cleaned = host.strip().strip("[]")
    if not cleaned:
        return False
    if cleaned.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(cleaned).is_loopback
    except ValueError:
        pass
    try:
        infos = socket.getaddrinfo(cleaned, None)
    except socket.gaierror:
        return False
    addresses = {info[4][0] for info in infos}
    if not addresses:
        return False
    for address in addresses:
        try:
            if not ipaddress.ip_address(address).is_loopback:
                return False
        except ValueError:
            return False
    return True


def require_loopback_bind(argv: list[str] | None = None, environ: dict[str, str] | None = None) -> str:
    host = bind_host_from_argv(argv, environ)
    if not is_loopback_bind(host):
        raise SystemExit(LOOPBACK_MESSAGE.format(host=host))
    return host
