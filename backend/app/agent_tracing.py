from __future__ import annotations

import os
import re
from collections.abc import Callable
from contextvars import ContextVar
from typing import Any

from langchain_core.callbacks import BaseCallbackHandler

EMAIL_RE = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I)
PHONE_RE = re.compile(r"(?:\+?\d[\d\s().-]{6,}\d)")

_client = None
_handler_factory: Callable[[], Any] | None = None
# One set per run: each run has its own context, which LangGraph copies into its threads
_mask_values: ContextVar[dict[str, Any] | None] = ContextVar("dorood_trace_masks", default=None)


def set_handler_factory(factory: Callable[[], Any] | None) -> None:
    global _handler_factory
    _handler_factory = factory


def tracing_configured() -> bool:
    return bool(os.environ.get("LANGFUSE_PUBLIC_KEY", "").strip() and os.environ.get("LANGFUSE_SECRET_KEY", "").strip())


def set_mask_values(
    *,
    resume: str = "",
    profile: dict | None = None,
    people_names: list[str] | None = None,
) -> None:
    profile = profile or {}
    _mask_values.set(
        {
            "resume": resume or "",
            "name": (profile.get("name") or "").strip(),
            "email": (profile.get("email") or "").strip(),
            "phone": (profile.get("phone") or profile.get("contact_information") or "").strip(),
            "address_lines": [
                line.strip()
                for line in (profile.get("contact_information") or "").splitlines()
                if len(line.strip()) >= 6 and "@" not in line and not re.fullmatch(r"[\d\s().+-]+", line.strip())
            ],
            "people": [name for name in (people_names or []) if name],
        }
    )


def mask_person(name: str) -> None:
    """Also hide this name for the rest of the current run."""
    values = _mask_values.get()
    if values is None:
        set_mask_values(people_names=[name])
    elif name and name not in values["people"]:
        values["people"].append(name)


def _replace(text: str, needle: str, token: str) -> str:
    if not needle:
        return text
    return re.sub(re.escape(needle), token, text, flags=re.I)


def _mask_text(text: str) -> str:
    masked = text
    values = _mask_values.get() or {}
    resume = values.get("resume") or ""
    if resume and resume in masked:
        masked = masked.replace(resume, "[resume]")
    masked = _replace(masked, values.get("name") or "", "[my name]")
    masked = _replace(masked, values.get("email") or "", "[my email]")
    phone = values.get("phone") or ""
    if phone:
        masked = _replace(masked, phone, "[my phone]")
        digits = re.sub(r"\D", "", phone)
        if len(digits) >= 7:
            masked = re.sub(re.escape(digits), "[my phone]", masked)
    for line in values.get("address_lines") or []:
        masked = _replace(masked, line, "[my address]")
    for name in sorted(values.get("people") or [], key=len, reverse=True):
        masked = _replace(masked, name, "[person]")
    masked = EMAIL_RE.sub("[email]", masked)
    masked = PHONE_RE.sub("[phone]", masked)
    return masked


def mask_trace(*, data: Any, **_kwargs: Any) -> Any:
    if isinstance(data, str):
        return _mask_text(data)
    if isinstance(data, dict):
        return {key: mask_trace(data=value) for key, value in data.items()}
    if isinstance(data, list):
        return [mask_trace(data=item) for item in data]
    if isinstance(data, tuple):
        return tuple(mask_trace(data=item) for item in data)
    content = getattr(data, "content", None)
    if isinstance(content, str):
        try:
            return data.model_copy(update={"content": _mask_text(content)})
        except Exception:
            return _mask_text(content)
    if data is None or isinstance(data, (int, float, bool)):
        return data
    return _mask_text(str(data))


def _langfuse():
    global _client
    if _client is None and tracing_configured():
        from langfuse import Langfuse

        _client = Langfuse(
            public_key=os.environ["LANGFUSE_PUBLIC_KEY"].strip(),
            secret_key=os.environ["LANGFUSE_SECRET_KEY"].strip(),
            base_url=os.environ.get("LANGFUSE_BASE_URL", "").strip() or None,
            mask=mask_trace,
        )
    return _client


_CALLBACKS = (
    "on_agent_action",
    "on_agent_finish",
    "on_chain_end",
    "on_chain_error",
    "on_chain_start",
    "on_chat_model_start",
    "on_custom_event",
    "on_llm_end",
    "on_llm_error",
    "on_llm_new_token",
    "on_llm_start",
    "on_retriever_end",
    "on_retriever_error",
    "on_retriever_start",
    "on_retry",
    "on_stream_event",
    "on_text",
    "on_tool_end",
    "on_tool_error",
    "on_tool_start",
)


class _SafeHandler(BaseCallbackHandler):
    raise_error = False
    run_inline = True

    def __init__(self, inner: Any) -> None:
        self._inner = inner

    def _forward(self, hook: str, *args: Any, **kwargs: Any) -> Any:
        try:
            method = getattr(self._inner, hook, None)
            if method is None:
                return None
            masked_args = tuple(mask_trace(data=arg) for arg in args)
            masked_kwargs = {key: mask_trace(data=value) for key, value in kwargs.items()}
            return method(*masked_args, **masked_kwargs)
        except Exception:
            return None


def _callback(name: str):
    def method(self: _SafeHandler, *args: Any, **kwargs: Any) -> Any:
        return self._forward(name, *args, **kwargs)

    method.__name__ = name
    return method


for _name in _CALLBACKS:
    setattr(_SafeHandler, _name, _callback(_name))


def handler_for_run(run_id: str, application_id: str, *, resume_text: str = "") -> Any | None:
    try:
        if (resume_text or "").strip():
            return None
        if _handler_factory is not None:
            handler = _handler_factory()
            return _SafeHandler(handler) if handler is not None else None
        if not tracing_configured():
            return None
        _langfuse()
        from langfuse.langchain import CallbackHandler

        return _SafeHandler(CallbackHandler())
    except Exception:
        return None


def flush() -> None:
    try:
        client = _client
        if client is not None:
            client.flush()
    except Exception:
        return
