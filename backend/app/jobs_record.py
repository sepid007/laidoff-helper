from __future__ import annotations

import csv
import io
from datetime import date, timedelta

from backend.app import db

REQUIRED_FIELDS = ("company", "company_address", "person_contacted", "type_of_work", "result")
FIELD_LABELS = {
    "company": "Company",
    "company_address": "Company address",
    "person_contacted": "Person contacted",
    "type_of_work": "Type of work",
    "result": "Result",
}
CSV_COLUMNS = [
    "Week",
    "Date",
    "Company",
    "Company address",
    "Person contacted",
    "Type of work",
    "Result",
    "Missing fields",
]


def week_start(value: date) -> date:
    return value - timedelta(days=(value.weekday() + 1) % 7)


def _row(start: date, on: str, fields: dict, source: str, source_id: str) -> dict:
    values = {field: (fields.get(field) or "").strip() or None for field in REQUIRED_FIELDS}
    return {
        "week_start": start.isoformat(),
        "date": on,
        **values,
        "missing": [field for field in REQUIRED_FIELDS if values[field] is None],
        "source": source,
        "source_id": source_id,
    }


def application_rows(application: dict, changes: list[dict]) -> list[dict]:
    if application["status"] == "Saved" or not application.get("applied_on"):
        return []
    active = [change for change in changes if change["status"] != "Saved"]
    if not active:
        return []
    applied_on = application["applied_on"]
    applied_week = week_start(date.fromisoformat(applied_on))
    applied_week_end = (applied_week + timedelta(days=6)).isoformat()

    on_or_before = [change for change in active if change["changed_on"] <= applied_week_end]
    first_status = on_or_before[-1] if on_or_before else active[0]
    rows = [_row(applied_week, applied_on, {**application, "result": first_status["status"]}, "application", application["id"])]

    later: dict[date, dict] = {}
    for change in active:
        start = week_start(date.fromisoformat(change["changed_on"]))
        if start > applied_week:
            later[start] = change
    for start, change in sorted(later.items()):
        rows.append(
            _row(start, change["changed_on"], {**application, "result": change["status"]}, "application", application["id"])
        )
    return rows


def activity_rows(activity: dict) -> list[dict]:
    start = week_start(date.fromisoformat(activity["activity_on"]))
    return [_row(start, activity["activity_on"], activity, "activity", activity["id"])]


def all_rows() -> list[dict]:
    rows: list[dict] = []
    for application in db.list_applications():
        rows.extend(application_rows(application, db.list_status_changes(application["id"], newest_first=False)))
    for activity in db.list_activities():
        rows.extend(activity_rows(activity))
    return rows


def _sorted(rows: list[dict]) -> list[dict]:
    return sorted(rows, key=lambda row: (row["date"], (row["company"] or "").casefold()))


def record_weeks(today: date) -> list[dict]:
    rows = all_rows()
    if not rows:
        return []
    by_week: dict[str, list[dict]] = {}
    for row in rows:
        by_week.setdefault(row["week_start"], []).append(row)
    current = week_start(today)
    earliest = min(date.fromisoformat(start) for start in by_week)
    latest = max(current, max(date.fromisoformat(start) for start in by_week))
    weeks = []
    start = latest
    while start >= earliest:
        key = start.isoformat()
        weeks.append(
            {
                "week_start": key,
                "week_end": (start + timedelta(days=6)).isoformat(),
                "rows": _sorted(by_week.get(key, [])),
            }
        )
        start -= timedelta(days=7)
    return weeks


def parse_weeks(values: list[str]) -> list[date]:
    if not values:
        raise ValueError("Choose at least one week to export")
    weeks: set[date] = set()
    for value in values:
        try:
            parsed = date.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValueError("Each week must be a Sunday in YYYY-MM-DD") from exc
        if parsed.weekday() != 6:
            raise ValueError("Each week must be a Sunday in YYYY-MM-DD")
        weeks.add(parsed)
    return sorted(weeks, reverse=True)


def chosen_weeks(starts: list[date]) -> list[dict]:
    rows = all_rows()
    return [
        {
            "week_start": start.isoformat(),
            "week_end": (start + timedelta(days=6)).isoformat(),
            "rows": _sorted([row for row in rows if row["week_start"] == start.isoformat()]),
        }
        for start in starts
    ]


def missing_labels(row: dict) -> str:
    return "; ".join(FIELD_LABELS[field] for field in row["missing"])


def week_label(week: dict) -> str:
    start = date.fromisoformat(week["week_start"])
    end = date.fromisoformat(week["week_end"])
    return f"{_pretty(start)} to {_pretty(end)}"


def _pretty(value: date) -> str:
    return f"{value.strftime('%b')} {value.day}, {value.year}"


def to_csv(weeks: list[dict]) -> bytes:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow(CSV_COLUMNS)
    for week in weeks:
        label = week_label(week)
        for row in week["rows"]:
            writer.writerow(
                [
                    label,
                    row["date"],
                    row["company"] or "",
                    row["company_address"] or "",
                    row["person_contacted"] or "",
                    row["type_of_work"] or "",
                    row["result"] or "",
                    missing_labels(row),
                ]
            )
    return ("\ufeff" + buffer.getvalue()).encode("utf-8")
