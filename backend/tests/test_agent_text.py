from backend.app import agent_text

PROFILE = {
    "name": "Alex Rivera",
    "email": "alex.rivera@example.com",
    "contact_information": "(415) 555-0134\n12 Oak Street, Apt 4",
}

RESUME = """Alex Rivera
alex.rivera@example.com | 415-555-0134 | linkedin.com/in/alexrivera
12 Oak Street, Apt 4
San Francisco, CA 94110

Data Analyst at Contoso, 2021 to 2025
Built 14 SQL dashboards used by 300 sales staff.
Cut report time by 40% with Python automation.
Skills: SQL, Python, Tableau
"""


def test_removes_contact_details_but_keeps_experience() -> None:
    cleaned = agent_text.remove_contact_details(RESUME, PROFILE)
    for private in ("Alex Rivera", "alex.rivera@example.com", "415-555-0134", "linkedin.com/in", "Oak Street", "94110"):
        assert private not in cleaned
    assert "[Your name]" in cleaned
    for kept in ("Data Analyst at Contoso, 2021 to 2025", "Built 14 SQL dashboards", "40%", "Skills: SQL"):
        assert kept in cleaned


def test_removes_exact_profile_values_and_other_phone_formats() -> None:
    text = "Call +1 (415) 555-0134 or 415.555.0134. Mail ALEX.RIVERA@EXAMPLE.COM."
    cleaned = agent_text.remove_contact_details(text, PROFILE)
    assert "555" not in cleaned
    assert "@" not in cleaned


def test_fill_placeholders_uses_profile_and_their_name() -> None:
    draft = "Hi [Their name],\n\nThanks,\n[Your name]\n[Your contact details]"
    filled = agent_text.fill_placeholders(draft, PROFILE, their_name="Sam Lee")
    assert filled.startswith("Hi Sam Lee,")
    assert "Alex Rivera" in filled
    assert "alex.rivera@example.com" in filled
    assert "(415) 555-0134" in filled
    assert "[" not in filled


def test_fill_placeholders_drops_empty_contact_line() -> None:
    filled = agent_text.fill_placeholders("[Your name]\n[Your contact details]", {"name": "Alex"})
    assert filled == "Alex"


def test_strip_emails_walks_nested_values() -> None:
    payload = {"leads": [{"name": "Pat Kim", "title": "Recruiter pat@northwind.com", "notes": ["mail x@y.io"]}]}
    cleaned = agent_text.strip_emails(payload)
    assert "@" not in str(cleaned)
    assert cleaned["leads"][0]["name"] == "Pat Kim"


def test_quote_in_resume_ignores_case_and_spacing() -> None:
    assert agent_text.quote_in_resume("built 14 sql   dashboards", RESUME)
    assert agent_text.quote_in_resume("Cut report time by 40% with Python automation.", RESUME)
    assert not agent_text.quote_in_resume("Led a team of 12 engineers", RESUME)
    assert not agent_text.quote_in_resume("", RESUME)


def test_added_numbers_flags_facts_not_in_allowed_text() -> None:
    allowed = RESUME + "\nJob: Senior Analyst at Northwind, 5 years of SQL."
    assert agent_text.added_numbers("I built 14 dashboards over 5 years.", allowed) == []
    assert agent_text.added_numbers("I cut report time by 40%.", allowed) == []
    assert "25" in agent_text.added_numbers("I managed 25 people.", allowed)
    assert "60%" in agent_text.added_numbers("I grew sales 60%.", allowed)
    assert "2019" in agent_text.added_numbers("Since 2019 I have worked in SQL.", allowed)
    assert "2026-01-05" in agent_text.added_numbers("Available 2026-01-05.", allowed)
    assert "$1,200" in agent_text.added_numbers("Saved $1,200 per month.", allowed)
    assert "me@x.com" in agent_text.added_numbers("Email me@x.com.", allowed)
