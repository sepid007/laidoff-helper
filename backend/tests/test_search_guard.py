from backend.app.search_guard import inspect_query

RESUME = """Alex Rivera
alex.rivera@example.com | 415-555-0134
12 Oak Street, Apt 4
San Francisco, CA 94110

Data Analyst at Contoso, 2021 to 2025
Built 14 SQL dashboards used by 300 sales staff.
University of California, Berkeley
Skills: SQL, Python, Tableau
"""

PROFILE = {
    "name": "Alex Rivera",
    "email": "alex.rivera@example.com",
    "contact_information": "(415) 555-0134\n12 Oak Street, Apt 4",
    "last_employer": "Contoso",
}

APPLICATION = {"company": "Northwind", "position": "Data Analyst"}


def test_private_resume_details_are_blocked_and_redacted() -> None:
    cases = [
        "Alex Rivera Northwind",
        "alex.rivera@example.com jobs",
        "415-555-0134 recruiter",
        "Contoso layoffs",
        "University of California analyst",
        "Built 14 SQL dashboards used",
    ]
    for query in cases:
        blocked, redacted = inspect_query(query, PROFILE, RESUME, APPLICATION)
        assert blocked, query
        assert "[removed]" in redacted
        assert "Alex Rivera" not in redacted
        assert "Contoso" not in redacted or "Contoso" not in query


def test_skills_titles_and_target_company_are_allowed() -> None:
    for query in [
        "SQL Python Tableau",
        "Data Analyst Northwind",
        "Northwind company overview",
        "Northwind Data Analyst interview experience",
    ]:
        blocked, redacted = inspect_query(query, PROFILE, RESUME, APPLICATION)
        assert not blocked, query
        assert redacted == query


def test_target_company_is_allowed_even_if_it_was_a_past_employer() -> None:
    blocked, redacted = inspect_query(
        "Contoso company overview",
        PROFILE,
        RESUME,
        {"company": "Contoso", "position": "Data Analyst"},
    )
    assert not blocked
    assert redacted == "Contoso company overview"
    blocked, redacted = inspect_query(
        "Contoso SQL",
        PROFILE,
        RESUME,
        {"company": "Northwind", "position": "Data Analyst"},
    )
    assert blocked
    assert "[removed]" in redacted
    assert "SQL" in redacted
