from __future__ import annotations

import calendar
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

FREQUENCIES = {"weekly", "every_two_weeks", "twice_a_month", "monthly", "yearly"}
NO_RUN_OUT = "Money does not run out in these weeks."


def local_today() -> date:
    return date.today()


def monday_of(day: date) -> date:
    return day - timedelta(days=day.weekday())


def to_cents(value: object) -> int:
    amount = Decimal(str(value))
    return int((amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def to_dollars(cents: int | None) -> float | None:
    if cents is None:
        return None
    return float(Decimal(cents) / Decimal(100))


def monthly_cents(amount_cents: int, frequency: str) -> int:
    amount = Decimal(amount_cents)
    if frequency == "weekly":
        value = amount * 52 / 12
    elif frequency == "every_two_weeks":
        value = amount * 26 / 12
    elif frequency == "twice_a_month":
        value = amount * 2
    elif frequency == "monthly":
        value = amount
    elif frequency == "yearly":
        value = amount / 12
    else:
        raise ValueError("Frequency is not valid")
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _month_day(year: int, month: int, day: int) -> date:
    last = calendar.monthrange(year, month)[1]
    return date(year, month, min(day, last))


def _next_month(day: date) -> date:
    if day.month == 12:
        return date(day.year + 1, 1, 1)
    return date(day.year, day.month + 1, 1)


def occurrence_dates(anchor: date, frequency: str, start: date, end: date) -> list[date]:
    if frequency not in FREQUENCIES:
        raise ValueError("Frequency is not valid")
    found: list[date] = []
    if frequency in {"weekly", "every_two_weeks"}:
        step = 7 if frequency == "weekly" else 14
        current = anchor
        if current < start:
            steps = (start - current).days
            current = current + timedelta(days=((steps + step - 1) // step) * step)
        while current <= end:
            if current >= start and current >= anchor:
                found.append(current)
            current += timedelta(days=step)
        return found

    if frequency == "yearly":
        for year in range(anchor.year, end.year + 1):
            day = anchor.day
            if anchor.month == 2 and anchor.day == 29 and not calendar.isleap(year):
                day = 28
            current = date(year, anchor.month, day)
            if anchor <= current <= end and current >= start:
                found.append(current)
        return found

    cursor = date(anchor.year, anchor.month, 1)
    while cursor <= end:
        if frequency == "monthly":
            current = _month_day(cursor.year, cursor.month, anchor.day)
            if anchor <= current <= end and current >= start:
                found.append(current)
        else:
            first_day = min(anchor.day, calendar.monthrange(cursor.year, cursor.month)[1])
            second_day = min(first_day + 15, calendar.monthrange(cursor.year, cursor.month)[1])
            for day in sorted({first_day, second_day}):
                current = date(cursor.year, cursor.month, day)
                if anchor <= current <= end and current >= start:
                    found.append(current)
        cursor = _next_month(cursor)
    return found


def _parse(value: str) -> date:
    return date.fromisoformat(value)


def apply_what_if(bills: list[dict], changes: list[dict]) -> list[dict]:
    updated = [dict(bill) for bill in bills]
    by_id = {bill["id"]: bill for bill in updated}
    for change in changes:
        bill = by_id.get(change["bill_id"])
        if bill is None:
            raise KeyError(change["bill_id"])
        action = change["action"]
        if action in {"pause", "remove"}:
            updated = [item for item in updated if item["id"] != bill["id"]]
            by_id.pop(bill["id"], None)
            continue
        if action != "change":
            raise ValueError("What-if action is not valid")
        for field in ("amount_cents", "due_date", "frequency", "lender", "priority"):
            if change.get(field) is not None:
                bill[field] = change[field]
    return updated


def calculate_runway(
    *,
    savings_cents: int,
    week_count: int,
    severance: list[dict],
    unemployment: dict | None,
    income: list[dict],
    bills: list[dict],
    spendings: list[dict],
    include_unemployment: bool,
    today: date | None = None,
) -> dict:
    start = monday_of(today or local_today())
    end = start + timedelta(days=week_count * 7 - 1)
    balance = savings_cents
    short_weeks: list[dict] = []
    first_short: int | None = None

    must_pay = [bill for bill in bills if bill["priority"] == "must_pay"]
    counted = [
        item
        for item in spendings
        if item.get("counts_in_runway") and not item.get("cut_confirmed")
    ]

    for index in range(week_count):
        week_start = start + timedelta(days=index * 7)
        week_end = week_start + timedelta(days=6)
        income_cents = 0
        for payment in severance:
            pay_date = _parse(payment["pay_date"])
            if week_start <= pay_date <= week_end:
                income_cents += payment["amount_cents"]
        for item in income:
            arrives = _parse(item["arrives_on"])
            if week_start <= arrives <= week_end:
                income_cents += item["amount_cents"]
        if include_unemployment and unemployment:
            benefit_start = _parse(unemployment["start_date"])
            benefit_end = _parse(unemployment["end_date"])
            if week_start <= benefit_end and week_end >= benefit_start:
                income_cents += unemployment["weekly_amount_cents"]

        outflow = 0
        for bill in must_pay:
            for due in occurrence_dates(_parse(bill["due_date"]), bill["frequency"], start, end):
                if week_start <= due <= week_end:
                    outflow += bill["amount_cents"]
        for item in counted:
            for due in occurrence_dates(_parse(item["paid_on"]), item["frequency"], start, end):
                if week_start <= due <= week_end:
                    outflow += item["amount_cents"]

        balance = balance + income_cents - outflow
        if balance < 0:
            short_weeks.append(
                {"starts_on": week_start.isoformat(), "ends_on": week_end.isoformat()}
            )
            if first_short is None:
                first_short = index

    if first_short is None:
        weeks_covered = week_count
        runs_out_on = None
        message = NO_RUN_OUT
    elif first_short == 0:
        weeks_covered = 0
        runs_out_on = (start - timedelta(days=1)).isoformat()
        message = None
    else:
        weeks_covered = first_short
        last_covered_sunday = start + timedelta(days=first_short * 7 - 1)
        runs_out_on = last_covered_sunday.isoformat()
        message = None

    return {
        "includes_unemployment": include_unemployment,
        "week_count": week_count,
        "weeks_covered": weeks_covered,
        "runs_out_on": runs_out_on,
        "short_weeks": short_weeks,
        "message": message,
    }
