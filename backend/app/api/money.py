from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.app import db
from backend.app.models import (
    BillIn,
    HardshipEdit,
    HardshipIn,
    IncomeIn,
    MoneySettingsIn,
    RunwayIn,
    SeveranceIn,
    SpendingIn,
    SuggestionConfirm,
    SuggestionRequest,
    UnemploymentIn,
)
from backend.app.money_ai import MoneyHelpUnavailable, added_facts, complete, hide_account_numbers
from backend.app.money_calc import (
    FREQUENCIES,
    apply_what_if,
    calculate_runway,
    local_today,
    monthly_cents,
    to_cents,
    to_dollars,
)
from backend.app.money_text import extract_text

router = APIRouter()

DISCLAIMER = "Estimate only, not financial advice."
PRIORITIES = {"must_pay", "can_wait"}
CATEGORIES = {
    "subscriptions",
    "memberships",
    "dining_out",
    "shopping",
    "transportation",
    "other",
}
REQUEST_KINDS = {"pause", "lower_payment", "waive_fee"}
SUGGESTION_TARGETS = {
    "savings",
    "severance_amount",
    "unemployment_weekly_amount",
    "other_income_amount",
    "bill_amount",
    "spending_amount",
}


def _gate() -> dict:
    try:
        return db.require_profile()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


def _date(value: str, label: str) -> str:
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"{label} must use YYYY-MM-DD") from exc


def _positive_cents(value: float, label: str) -> int:
    cents = to_cents(value)
    if cents <= 0:
        raise HTTPException(status_code=400, detail=f"{label} must be greater than 0")
    return cents


def _frequency(value: str) -> str:
    if value not in FREQUENCIES:
        raise HTTPException(status_code=400, detail="Frequency is not valid")
    return value


def _public_settings(settings: dict) -> dict:
    return {
        "savings": to_dollars(settings.get("savings_cents")),
        "week_count": settings.get("week_count"),
        "updated_at": settings.get("updated_at"),
    }


def _public_severance(row: dict) -> dict:
    return {"id": row["id"], "amount": to_dollars(row["amount_cents"]), "pay_date": row["pay_date"]}


def _public_unemployment(row: dict | None) -> dict | None:
    if row is None:
        return None
    return {
        "weekly_amount": to_dollars(row["weekly_amount_cents"]),
        "start_date": row["start_date"],
        "end_date": row["end_date"],
    }


def _public_income(row: dict) -> dict:
    return {"id": row["id"], "amount": to_dollars(row["amount_cents"]), "arrives_on": row["arrives_on"]}


def _public_bill(row: dict) -> dict:
    return {
        "id": row["id"],
        "amount": to_dollars(row["amount_cents"]),
        "due_date": row["due_date"],
        "frequency": row["frequency"],
        "lender": row["lender"],
        "priority": row["priority"],
    }


def _public_spending(row: dict) -> dict:
    return {
        "id": row["id"],
        "category": row["category"],
        "name": row["name"],
        "amount": to_dollars(row["amount_cents"]),
        "frequency": row["frequency"],
        "paid_on": row["paid_on"],
        "can_cut": bool(row["can_cut"]),
        "counts_in_runway": bool(row["counts_in_runway"]),
        "cut_confirmed": bool(row["cut_confirmed"]),
    }


def _public_document(row: dict) -> dict:
    return {
        "id": row["id"],
        "original_name": row["original_name"],
        "content_type": row.get("content_type"),
        "size_bytes": row["size_bytes"],
        "uploaded_at": row["uploaded_at"],
    }


def _public_draft(row: dict) -> dict:
    return {
        "id": row["id"],
        "bill_id": row["bill_id"],
        "reason": row["reason"],
        "request_kind": row["request_kind"],
        "duration": row["duration"],
        "body": row["body"],
        "updated_at": row["updated_at"],
    }


def _snapshot() -> dict:
    saved = db.money_snapshot()
    return {
        "settings": _public_settings(saved["settings"]),
        "severance": [_public_severance(row) for row in saved["severance"]],
        "unemployment": _public_unemployment(saved["unemployment"]),
        "income": [_public_income(row) for row in saved["income"]],
        "bills": [_public_bill(row) for row in saved["bills"]],
        "spendings": [_public_spending(row) for row in saved["spendings"]],
        "documents": [_public_document(row) for row in saved["documents"]],
        "hardship_drafts": [_public_draft(row) for row in saved["hardship_drafts"]],
    }


def _bill_record(payload: BillIn, bill_id: str | None = None) -> dict:
    lender = payload.lender.strip()
    if not lender:
        raise HTTPException(status_code=400, detail="Lender is required")
    if payload.priority not in PRIORITIES:
        raise HTTPException(status_code=400, detail="Bill must be must-pay or can-wait")
    return {
        "id": bill_id or uuid4().hex,
        "amount_cents": _positive_cents(payload.amount, "Amount"),
        "due_date": _date(payload.due_date, "Due date"),
        "frequency": _frequency(payload.frequency),
        "lender": lender,
        "priority": payload.priority,
    }


def _spending_record(payload: SpendingIn, spending_id: str | None = None, cut_confirmed: bool = False) -> dict:
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Spending name is required")
    if payload.category not in CATEGORIES:
        raise HTTPException(status_code=400, detail="Spending category is not valid")
    return {
        "id": spending_id or uuid4().hex,
        "category": payload.category,
        "name": name,
        "amount_cents": _positive_cents(payload.amount, "Amount"),
        "frequency": _frequency(payload.frequency),
        "paid_on": _date(payload.paid_on, "Payment date"),
        "can_cut": 1 if payload.can_cut else 0,
        "counts_in_runway": 1 if payload.counts_in_runway else 0,
        "cut_confirmed": 1 if cut_confirmed else 0,
    }


def _runway_inputs(what_if: list[dict] | None = None) -> tuple[dict, list[dict]]:
    saved = db.money_snapshot()
    settings = saved["settings"]
    if settings.get("savings_cents") is None or settings.get("week_count") is None:
        raise HTTPException(status_code=400, detail="Save savings and how many weeks to calculate first")
    bills = saved["bills"]
    if what_if:
        changes = []
        for item in what_if:
            change = {
                "bill_id": item["bill_id"],
                "action": item["action"],
                "amount_cents": None if item.get("amount") is None else _positive_cents(item["amount"], "Amount"),
                "due_date": None if not item.get("due_date") else _date(item["due_date"], "Due date"),
                "frequency": None if not item.get("frequency") else _frequency(item["frequency"]),
                "lender": item.get("lender"),
                "priority": item.get("priority"),
            }
            if change["priority"] is not None and change["priority"] not in PRIORITIES:
                raise HTTPException(status_code=400, detail="Bill must be must-pay or can-wait")
            changes.append(change)
        try:
            bills = apply_what_if(bills, changes)
        except KeyError as exc:
            raise HTTPException(status_code=400, detail="That bill is not saved") from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    return saved, bills


def _calculate(what_if: list[dict] | None = None) -> dict:
    saved, bills = _runway_inputs(what_if)
    settings = saved["settings"]
    common = {
        "savings_cents": settings["savings_cents"],
        "week_count": settings["week_count"],
        "severance": saved["severance"],
        "unemployment": saved["unemployment"],
        "income": saved["income"],
        "bills": bills,
        "spendings": saved["spendings"],
        "today": local_today(),
    }
    return {
        "with_unemployment": calculate_runway(**common, include_unemployment=True),
        "without_unemployment": calculate_runway(**common, include_unemployment=False),
        "disclaimer": DISCLAIMER,
    }


@router.get("/money")
def read_money() -> dict:
    _gate()
    return _snapshot()


@router.put("/money")
def save_settings(payload: MoneySettingsIn) -> dict:
    _gate()
    if payload.savings is None or payload.week_count is None:
        raise HTTPException(status_code=400, detail="Save savings and how many weeks to calculate")
    savings_cents = to_cents(payload.savings)
    if savings_cents < 0:
        raise HTTPException(status_code=400, detail="Savings cannot be negative")
    if not isinstance(payload.week_count, int) or payload.week_count < 1:
        raise HTTPException(status_code=400, detail="Choose a whole number of weeks of at least 1")
    db.save_money_settings(savings_cents, payload.week_count)
    return _public_settings(db.get_money_settings())


@router.post("/money/severance", status_code=201)
def add_severance(payload: SeveranceIn) -> dict:
    _gate()
    record = {
        "id": uuid4().hex,
        "amount_cents": _positive_cents(payload.amount, "Amount"),
        "pay_date": _date(payload.pay_date, "Pay date"),
    }
    return _public_severance(db.insert_money_row("money_severance", record))


@router.put("/money/severance/{item_id}")
def update_severance(item_id: str, payload: SeveranceIn) -> dict:
    _gate()
    saved = db.update_money_row(
        "money_severance",
        item_id,
        {
            "amount_cents": _positive_cents(payload.amount, "Amount"),
            "pay_date": _date(payload.pay_date, "Pay date"),
        },
    )
    if saved is None:
        raise HTTPException(status_code=404, detail="Severance payment not found")
    return _public_severance(saved)


@router.delete("/money/severance/{item_id}", status_code=204)
def remove_severance(item_id: str) -> None:
    _gate()
    if not db.delete_money_row("money_severance", item_id):
        raise HTTPException(status_code=404, detail="Severance payment not found")


@router.put("/money/unemployment")
def save_unemployment(payload: UnemploymentIn) -> dict:
    _gate()
    start = _date(payload.start_date, "Start date")
    end = _date(payload.end_date, "End date")
    if end < start:
        raise HTTPException(status_code=400, detail="End date must be on or after the start date")
    saved = db.save_unemployment(
        {
            "weekly_amount_cents": _positive_cents(payload.weekly_amount, "Weekly amount"),
            "start_date": start,
            "end_date": end,
        }
    )
    return _public_unemployment(saved)


@router.delete("/money/unemployment", status_code=204)
def remove_unemployment() -> None:
    _gate()
    db.delete_unemployment()


@router.post("/money/income", status_code=201)
def add_income(payload: IncomeIn) -> dict:
    _gate()
    record = {
        "id": uuid4().hex,
        "amount_cents": _positive_cents(payload.amount, "Amount"),
        "arrives_on": _date(payload.arrives_on, "Arrival date"),
    }
    return _public_income(db.insert_money_row("money_income", record))


@router.put("/money/income/{item_id}")
def update_income(item_id: str, payload: IncomeIn) -> dict:
    _gate()
    saved = db.update_money_row(
        "money_income",
        item_id,
        {
            "amount_cents": _positive_cents(payload.amount, "Amount"),
            "arrives_on": _date(payload.arrives_on, "Arrival date"),
        },
    )
    if saved is None:
        raise HTTPException(status_code=404, detail="Other income not found")
    return _public_income(saved)


@router.delete("/money/income/{item_id}", status_code=204)
def remove_income(item_id: str) -> None:
    _gate()
    if not db.delete_money_row("money_income", item_id):
        raise HTTPException(status_code=404, detail="Other income not found")


@router.post("/money/bills", status_code=201)
def add_bill(payload: BillIn) -> dict:
    _gate()
    return _public_bill(db.insert_money_row("money_bills", _bill_record(payload)))


@router.put("/money/bills/{item_id}")
def update_bill(item_id: str, payload: BillIn) -> dict:
    _gate()
    record = _bill_record(payload, item_id)
    saved = db.update_money_row(
        "money_bills",
        item_id,
        {key: value for key, value in record.items() if key != "id"},
    )
    if saved is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    return _public_bill(saved)


@router.delete("/money/bills/{item_id}", status_code=204)
def remove_bill(item_id: str) -> None:
    _gate()
    if not db.delete_money_row("money_bills", item_id):
        raise HTTPException(status_code=404, detail="Bill not found")


@router.post("/money/spendings", status_code=201)
def add_spending(payload: SpendingIn) -> dict:
    _gate()
    return _public_spending(db.insert_money_row("money_spendings", _spending_record(payload)))


@router.put("/money/spendings/{item_id}")
def update_spending(item_id: str, payload: SpendingIn) -> dict:
    _gate()
    existing = db.get_money_row("money_spendings", item_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Spending not found")
    record = _spending_record(payload, item_id, bool(existing["cut_confirmed"]))
    saved = db.update_money_row(
        "money_spendings",
        item_id,
        {key: value for key, value in record.items() if key != "id"},
    )
    assert saved is not None
    return _public_spending(saved)


@router.delete("/money/spendings/{item_id}", status_code=204)
def remove_spending(item_id: str) -> None:
    _gate()
    if not db.delete_money_row("money_spendings", item_id):
        raise HTTPException(status_code=404, detail="Spending not found")


@router.post("/money/spendings/{item_id}/cut")
def confirm_cut(item_id: str) -> dict:
    _gate()
    existing = db.get_money_row("money_spendings", item_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Spending not found")
    if not existing["can_cut"]:
        raise HTTPException(status_code=400, detail="Mark the spending as can-cut first")
    saved = db.update_money_row("money_spendings", item_id, {"cut_confirmed": 1})
    assert saved is not None
    return _public_spending(saved)


@router.get("/money/savings")
def read_savings() -> dict:
    _gate()
    items = []
    confirmed_total = 0
    for row in db.list_money_rows("money_spendings"):
        if not row["can_cut"]:
            continue
        monthly = monthly_cents(row["amount_cents"], row["frequency"])
        items.append(
            {
                "spending_id": row["id"],
                "name": row["name"],
                "monthly": to_dollars(monthly),
                "cut_confirmed": bool(row["cut_confirmed"]),
            }
        )
        if row["cut_confirmed"]:
            confirmed_total += monthly
    if not items:
        return {"items": [], "confirmed_monthly": 0, "message": "There are no cuts to suggest."}
    return {
        "items": items,
        "confirmed_monthly": to_dollars(confirmed_total),
        "message": None,
    }


@router.post("/money/runway")
def run_runway(payload: RunwayIn = RunwayIn()) -> dict:
    _gate()
    return _calculate([item.model_dump() for item in payload.what_if])


@router.post("/money/documents", status_code=201)
async def upload_document(file: UploadFile = File(...)) -> dict:
    _gate()
    original_name = Path(file.filename or "").name
    extension = Path(original_name).suffix.lower()
    if not original_name or extension not in db.ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="That file could not be added. Use a PDF, image, or common document.")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="That file could not be added because it is empty or unreadable.")
    if len(content) > db.MAX_FILE_BYTES:
        raise HTTPException(status_code=400, detail="That file could not be added because it is larger than 10 MB.")
    file_id = uuid4().hex
    record = {
        "id": file_id,
        "original_name": original_name,
        "stored_name": f"money-{file_id}{extension}",
        "content_type": file.content_type,
        "size_bytes": len(content),
        "uploaded_at": db.utc_now(),
    }
    return _public_document(db.insert_money_document(record, content))


@router.get("/money/documents")
def list_documents() -> dict:
    _gate()
    return {"documents": [_public_document(row) for row in db.list_money_rows("money_documents")]}


def _document_text(source: str, document_id: str) -> tuple[str, str]:
    if source == "money":
        record = db.get_money_row("money_documents", document_id)
        if record is None:
            raise HTTPException(status_code=400, detail="That document is not saved")
        path = db.uploads_dir() / record["stored_name"]
        return record["original_name"], extract_text(path, record["original_name"])
    if source == "termination":
        record = db.get_file(document_id)
        if record is None:
            raise HTTPException(status_code=400, detail="That document is not saved")
        path = db.uploads_dir() / record["stored_name"]
        return record["original_name"], extract_text(path, record["original_name"])
    raise HTTPException(status_code=400, detail="Choose a Money upload or a termination file")


@router.post("/money/suggestions")
def suggest_amounts(payload: SuggestionRequest) -> dict:
    _gate()
    if not payload.document_id:
        raise HTTPException(status_code=400, detail="Choose a document")
    document_name, text = _document_text(payload.source, payload.document_id)
    if not text.strip():
        return {"suggestions": [], "message": "No amounts were found to suggest."}
    redacted = hide_account_numbers(text)
    try:
        reply = complete(
            "Suggest money amounts from the document. Return JSON only: "
            '{"suggestions":[{"target":"savings","amount":0,"source_line":""}]}. '
            "Use only these targets: savings, severance_amount, unemployment_weekly_amount, "
            "other_income_amount, bill_amount, spending_amount. "
            "Each source_line must be copied from the document text.",
            redacted[:20000],
        )
    except MoneyHelpUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    try:
        parsed = json.loads(reply)
    except json.JSONDecodeError:
        return {"suggestions": [], "message": "No amounts were found to suggest."}
    suggestions = []
    for item in parsed.get("suggestions", []):
        target = item.get("target")
        source_line = str(item.get("source_line") or "")
        try:
            amount = float(item.get("amount"))
        except (TypeError, ValueError):
            continue
        if target not in SUGGESTION_TARGETS or amount <= 0:
            continue
        if source_line not in text and source_line not in redacted:
            continue
        suggestions.append(
            {
                "target": target,
                "amount": amount,
                "source_line": source_line,
                "document_name": document_name,
            }
        )
    if not suggestions:
        return {"suggestions": [], "message": "No amounts were found to suggest."}
    return {"suggestions": suggestions, "message": None}


@router.post("/money/suggestions/confirm")
def confirm_suggestion(payload: SuggestionConfirm) -> dict:
    _gate()
    if payload.target not in SUGGESTION_TARGETS:
        raise HTTPException(status_code=400, detail="Suggestion target is not valid")
    if payload.target == "savings":
        cents = to_cents(payload.amount)
        if cents < 0:
            raise HTTPException(status_code=400, detail="Savings cannot be negative")
        db.save_money_settings(cents, None)
        return {"target": "savings", "savings": to_dollars(cents)}
    if payload.target == "severance_amount":
        if not payload.pay_date:
            raise HTTPException(status_code=400, detail="Pay date is required")
        return add_severance(SeveranceIn(amount=payload.amount, pay_date=payload.pay_date))
    if payload.target == "unemployment_weekly_amount":
        if not payload.start_date or not payload.end_date:
            raise HTTPException(status_code=400, detail="Unemployment dates are required")
        return save_unemployment(
            UnemploymentIn(
                weekly_amount=payload.amount,
                start_date=payload.start_date,
                end_date=payload.end_date,
            )
        )
    if payload.target == "other_income_amount":
        if not payload.arrives_on:
            raise HTTPException(status_code=400, detail="Arrival date is required")
        return add_income(IncomeIn(amount=payload.amount, arrives_on=payload.arrives_on))
    if payload.target == "bill_amount":
        return add_bill(
            BillIn(
                amount=payload.amount,
                due_date=payload.due_date or "",
                frequency=payload.frequency or "",
                lender=payload.lender or "",
                priority=payload.priority or "",
            )
        )
    return add_spending(
        SpendingIn(
            category=payload.category or "",
            name=payload.name or "",
            amount=payload.amount,
            frequency=payload.frequency or "",
            paid_on=payload.paid_on or "",
            can_cut=payload.can_cut,
            counts_in_runway=payload.counts_in_runway,
        )
    )


def _result_facts(result: dict) -> str:
    parts = [
        str(result["with_unemployment"]["week_count"]),
        str(result["with_unemployment"]["weeks_covered"]),
        str(result["without_unemployment"]["weeks_covered"]),
        result["with_unemployment"].get("runs_out_on") or "",
        result["without_unemployment"].get("runs_out_on") or "",
        result["with_unemployment"].get("message") or "",
        result["without_unemployment"].get("message") or "",
    ]
    for key in ("with_unemployment", "without_unemployment"):
        for week in result[key]["short_weeks"]:
            parts.append(week["starts_on"])
            parts.append(week["ends_on"])
    return " ".join(parts)


@router.post("/money/explain")
def explain_runway() -> dict:
    _gate()
    result = _calculate()
    facts = " | ".join(hide_account_numbers(part) for part in _result_facts(result).split(" ") if part)
    try:
        reply = complete(
            "Explain the runway using only the calculated numbers and dates provided. "
            "Do not add any other amount, date, income, or bill.",
            facts,
        )
    except MoneyHelpUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    if added_facts(reply, facts):
        raise HTTPException(status_code=400, detail="The explanation added a number that was not in the calculated result")
    return {"explanation": reply}


@router.post("/money/hardship")
def create_hardship(payload: HardshipIn) -> dict:
    profile = _gate()
    bill = db.get_money_row("money_bills", payload.bill_id)
    if bill is None:
        raise HTTPException(status_code=400, detail="Choose a saved bill")
    reason = payload.reason.strip()
    duration = payload.duration.strip()
    if not reason or not duration or payload.request_kind not in REQUEST_KINDS:
        raise HTTPException(status_code=400, detail="Enter a reason, a request, and how long it lasts")
    facts = hide_account_numbers(
        " ".join(
            [
                profile["name"],
                bill["lender"],
                str(to_dollars(bill["amount_cents"])),
                bill["due_date"],
                bill["frequency"],
                reason,
                payload.request_kind,
                duration,
            ]
        )
    )
    try:
        body = complete(
            "Draft a hardship letter using only the facts provided. "
            "Do not add amounts, dates, account numbers, or other facts.",
            facts,
        )
    except MoneyHelpUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    if added_facts(body, facts):
        raise HTTPException(status_code=400, detail="The draft added a fact that was not provided")
    record = {
        "id": uuid4().hex,
        "bill_id": bill["id"],
        "reason": reason,
        "request_kind": payload.request_kind,
        "duration": duration,
        "body": body,
        "updated_at": db.utc_now(),
    }
    return _public_draft(db.insert_money_row("money_hardship_drafts", record))


@router.put("/money/hardship/{item_id}")
def edit_hardship(item_id: str, payload: HardshipEdit) -> dict:
    _gate()
    body = payload.body.strip()
    if not body:
        raise HTTPException(status_code=400, detail="Draft text is required")
    saved = db.update_money_row(
        "money_hardship_drafts",
        item_id,
        {"body": body, "updated_at": db.utc_now()},
    )
    if saved is None:
        raise HTTPException(status_code=404, detail="Draft not found")
    return _public_draft(saved)
