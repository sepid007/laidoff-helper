"""Made-up content for the demo account, saved through the same functions the app uses.

Every person and company is invented. Email and web addresses use example.com, and phone
numbers use 555-0100 to 555-0199. Both are reserved, so they cannot reach anyone.
"""

from __future__ import annotations

from datetime import date, timedelta
from io import BytesIO

from fastapi import UploadFile
from starlette.datastructures import Headers

from backend.app import db, jobs_fit
from backend.app.agent_text import YOUR_CONTACT, YOUR_NAME
from backend.app.api import checklist, events, files, jobs, journals, money, people, profile
from backend.app.jobs_letter import letter_docx
from backend.app.journal_crypto import derive_key, encrypt, new_salt, verifier
from backend.app.models import (
    ActivityIn,
    ApplicationIn,
    BillIn,
    CertificationIn,
    ContactIn,
    EventIn,
    FollowUpCreateIn,
    IncomeIn,
    MoneySettingsIn,
    NoteCreate,
    PersonIn,
    ProfileIn,
    SeveranceIn,
    SpendingIn,
    TaskCreate,
    TaskPatch,
    UnemploymentIn,
)

NAME = "Maya Lindqvist"
EMAIL = "demo@example.com"
LAST_EMPLOYER = "Calder & Moss Retail"
GOALS = "Lead analytics for a product people use every day, and mentor junior analysts."

RESUME = f"""{NAME}
Oakland, CA
{EMAIL}
415-555-0142

SUMMARY
Senior data analyst with 8 years of experience turning messy data into clear decisions.

EXPERIENCE
Senior Data Analyst, {LAST_EMPLOYER}, 2021 to 2026
- Built the weekly sales dashboard used by 40 store managers
- Cut the monthly reporting process from 5 days to 1 day with SQL and Python
- Mentored 3 junior analysts

Data Analyst, Juniper Lane Books, 2018 to 2021
- Ran A/B tests on the online checkout and presented the results to leadership
- Wrote the team's guide to data definitions

SKILLS
SQL, Python, Tableau, dbt, A/B testing, stakeholder presentations

EDUCATION
BS Statistics, Lakeshore State College
"""

POSTING = """Senior Data Analyst, Fernwick Transit
Location: Oakland, CA
Hybrid, two days a week in the office.

Fernwick Transit helps cities plan better bus routes.

You will:
- Own rider and route reporting from question to answer
- Build dashboards that city planners use every day
- Mentor two junior analysts

You have:
- 5 or more years as an analyst
- Strong SQL and Python
- Experience with dbt and a dashboard tool
- Experience with map or location data is a plus

You must be authorized to work in the United States.
"""

FIRST_LETTER = f"""Dear Hiring Manager,

I am excited to apply for the Senior Data Analyst role at Fernwick Transit. Better bus routes change people's days, and I would like to help cities plan them.

I am a senior data analyst with 8 years of experience. At {LAST_EMPLOYER}, I built the weekly sales dashboard used by 40 store managers. I also cut the monthly reporting process from 5 days to 1 day with SQL and Python.

Mentoring matters to me. I mentored 3 junior analysts, and I would enjoy doing the same on your team.

Thank you for your time. I would welcome the chance to talk.

Sincerely,
{YOUR_NAME}
{YOUR_CONTACT}"""

LETTER = FIRST_LETTER.replace(
    "I am excited to apply for the Senior Data Analyst role at Fernwick Transit. Better bus routes change people's days, "
    "and I would like to help cities plan them.",
    "Better bus routes change people's days. I would like to help cities plan them as your Senior Data Analyst.",
)


async def fill(today: date, password: str) -> None:
    """Fill the current user's empty database."""

    def day(offset: int) -> str:
        return (today + timedelta(days=offset)).isoformat()

    db.init_db()
    _profile(day)
    await _files(day)
    _checklist()
    _journals(day, password)
    _calendar(day)
    _money(day)
    known = _people(day)
    await _jobs(day, known)


def _upload(name: str, content: bytes, content_type: str) -> UploadFile:
    return UploadFile(BytesIO(content), filename=name, headers=Headers({"content-type": content_type}))


def _word(name: str, text: str) -> UploadFile:
    kind = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    return _upload(name, letter_docx(text), kind)


def _profile(day) -> None:
    profile.upsert_profile(
        ProfileIn(
            name=NAME,
            last_employer=LAST_EMPLOYER,
            last_day_of_work=day(-24),
            contact_information="415-555-0142\nOakland, CA",
            email=EMAIL,
            notes="Laid off with the whole analytics team. Taking it one day at a time.",
            career_goals=GOALS,
            preferred_locations="Oakland, San Francisco",
            remote_preference="Hybrid or remote",
            work_authorization="Authorized to work in the United States",
        )
    )


async def _files(day) -> None:
    letter = f"""{LAST_EMPLOYER}

Separation letter for {NAME}

Your last day of work is {day(-24)}.
You will receive 8 weeks of severance pay, a total of $14,400.00, paid on {day(4)}.
Your health coverage continues until {day(36)}.
Please return the signed agreement by {day(6)}.

This is a made-up letter for a demo."""
    benefits = f"""Benefits after your last day

Health coverage ends on {day(36)}. You have 60 days to choose COBRA.
Your 401(k) stays in your account. You can leave it or roll it over.

This is a made-up document for a demo."""
    await files.upload_file(_word("Separation letter.docx", letter))
    await files.upload_file(_word("Benefits summary.docx", benefits))


def _checklist() -> None:
    tasks = {task["title"]: task["id"] for task in checklist.read_checklist()["tasks"]}
    checklist.patch_task(tasks["Create an EDD account"], TaskPatch(status="done"))
    checklist.create_note(tasks["Create an EDD account"], NoteCreate(body="Done online in about 20 minutes."))
    checklist.patch_task(tasks["Sign the paperwork"], TaskPatch(status="in_progress"))
    checklist.create_note(tasks["Sign the paperwork"], NoteCreate(body="Asked HR about the vacation payout first."))
    checklist.patch_task(tasks["Start creating a new resume"], TaskPatch(status="done"))
    for title, status in (
        ("Compare COBRA with Covered California", "in_progress"),
        ("Save copies of my performance reviews", "done"),
        ("Tell my references they may get a call", "not_started"),
    ):
        added = checklist.create_task(TaskCreate(title=title))
        if status != "not_started":
            checklist.patch_task(added["id"], TaskPatch(status=status))


def _journals(day, password: str) -> None:
    salt = new_salt()
    key = derive_key(password, salt)
    db.create_journal_lock(salt.hex(), verifier(key).hex())
    for offset, body in (
        (-23, "First morning without the alarm. It felt strange. I made coffee, went for a long walk, and wrote down three "
              "things I am proud of from the last five years."),
        (-12, "Talked to Priya today. She reminded me that this was about a budget, not about me. I finished the "
              "unemployment claim and it was easier than I feared."),
        (-3, "The Fernwick interview is on the calendar! I am nervous, but the good kind. Tonight I will practice "
             "two stories and then stop working."),
    ):
        ciphertext, nonce, tag = encrypt(key, day(offset), body)
        db.save_journal_row(
            {
                "entry_date": day(offset),
                "ciphertext": ciphertext,
                "nonce": nonce,
                "tag": tag,
                "word_count": journals._word_count(body),
                "updated_at": db.utc_now(),
            }
        )


def _calendar(day) -> None:
    zone = people.local_time_zone()
    for event in (
        EventIn(event_type="reminder", title="Return the signed agreement", date=day(5), time="10:00", time_zone=zone,
                notes="Ask about unused vacation days before signing."),
        EventIn(event_type="call", title="Call the benefits office", date=day(1), time="11:30", time_zone=zone,
                contact_name="Benefits office", contact_phone_or_link="415-555-0117"),
        EventIn(event_type="interview", title="Interview: Senior Data Analyst at Fernwick Transit", date=day(3),
                time="14:00", time_zone=zone, company="Fernwick Transit", role="Senior Data Analyst",
                interviewer="Jonah Reyes", location_or_link="https://meet.example.com/fernwick",
                reminders=["1_day", "1_hour"]),
        EventIn(event_type="other", title="Job seekers' coffee at the library", date=day(8), time="09:30", time_zone=zone),
    ):
        events.create_event(event)


def _money(day) -> None:
    money.save_settings(MoneySettingsIn(savings=9800, week_count=26))
    money.add_severance(SeveranceIn(amount=14400, pay_date=day(4)))
    money.save_unemployment(UnemploymentIn(weekly_amount=450, start_date=day(-7), end_date=day(175)))
    money.add_income(IncomeIn(amount=600, arrives_on=day(16)))
    for amount, offset, lender, priority in (
        (2350, 6, "Rent", "must_pay"),
        (185, 9, "Power and water", "must_pay"),
        (310, 12, "Car loan", "must_pay"),
        (95, 14, "Store credit card", "can_wait"),
    ):
        money.add_bill(BillIn(amount=amount, due_date=day(offset), frequency="monthly", lender=lender, priority=priority))
    for category, name, amount, can_cut in (
        ("subscriptions", "Music and video", 32, True),
        ("memberships", "Climbing gym", 89, True),
        ("dining_out", "Eating out", 160, True),
        ("transportation", "Gas and transit", 120, False),
    ):
        money.add_spending(
            SpendingIn(category=category, name=name, amount=amount, frequency="monthly", paid_on=day(7),
                       can_cut=can_cut, counts_in_runway=True)
        )


def _people(day) -> dict[str, dict]:
    known = {}
    for name, company, how_known, number, notes in (
        ("Priya Raman", "Fernwick Transit", "Worked together at Juniper Lane Books", "0151", "Offered to refer me."),
        ("Theo Marsh", "Pinebrook Health", "College friend", "0163", "Knows the data team there."),
        ("Lena Okafor", LAST_EMPLOYER, "My last manager", "0174", "Happy to be a reference."),
        ("Sam Whitlock", "Harborlight Bank", "Met at a meetup", "0188", None),
    ):
        first = name.split()[0].lower()
        known[first] = people.create_person(
            PersonIn(name=name, company=company, how_known=how_known, email=f"{first}@example.com",
                     phone=f"415-555-{number}", notes=notes)
        )
    people.create_contact(
        known["priya"]["id"],
        ContactIn(contacted_on=day(-12), how="Video call", result="Referred me", notes="She will send my resume to Jonah."),
    )
    people.create_contact(
        known["lena"]["id"], ContactIn(contacted_on=day(-9), how="Phone call", result="Replied", notes="Reference agreed.")
    )
    people.create_contact(
        known["theo"]["id"],
        ContactIn(contacted_on=day(-4), how="LinkedIn", result="No reply yet", follow_up=True, follow_up_on=day(2)),
    )
    people.create_follow_up(known["priya"]["id"], FollowUpCreateIn(follow_up_on=day(4)))
    return known


async def _jobs(day, known: dict[str, dict]) -> None:
    resume = await jobs.upload_resume(_word("Maya Lindqvist resume.docx", RESUME))
    jobs.update_certification(CertificationIn(enabled=True, first_on=day(6)))

    def add(company: str, position: str, applied: int | None, **fields) -> dict:
        slug = company.split()[0].lower()
        return jobs.create_application(
            ApplicationIn(
                company=company,
                position=position,
                link=f"https://{slug}.example.com/jobs",
                resume_id=resume["id"],
                status="Saved" if applied is None else "Applied",
                applied_on=None if applied is None else day(applied),
                type_of_work="Data analysis",
                found_at="Company website",
                **fields,
            )
        )

    fernwick = add(
        "Fernwick Transit", "Senior Data Analyst", -11, description=POSTING, person_contacted="Priya Raman",
        company_address="210 Example Street, Oakland, CA", notes="Priya referred me.",
    )
    _research(fernwick, resume, known["priya"], day)
    _set_status(fernwick, "Interview", day(-3))

    add("Pinebrook Health", "Analytics Manager", -6, company_address="88 Example Avenue, San Francisco, CA")
    harborlight = add("Harborlight Bank", "Product Analyst", -18, company_address="5 Example Plaza, Oakland, CA")
    _set_status(harborlight, "Rejected", day(-8))
    add("Willow & Finch", "Lead Data Analyst", None, notes="Closes at the end of the month.")
    jobs.create_activity(
        ActivityIn(activity_on=day(-5), company="Oakland job center", type_of_work="Resume workshop",
                   person_contacted="Front desk", result="Updated my resume")
    )


def _set_status(application: dict, status: str, changed_on: str) -> None:
    """Saved directly, because changing a status in the app can start an AI run."""
    db.add_status_change(application["id"], status, changed_on, is_start=False)
    db.save_application({**db.get_application(application["id"]), "status": status})


def _research(application: dict, resume: dict, priya: dict, day) -> None:
    """A finished research run, stored as an example. No AI or web search is used."""
    started, ended = f"{day(-10)}T17:00:00+00:00", f"{day(-10)}T17:04:00+00:00"
    run = db.create_agent_run(
        {
            "kind": "research",
            "application_id": application["id"],
            "resume_id": resume["id"],
            "resume_name": resume["original_name"],
            "started_at": started,
        }
    )
    for kind, detail, section in (
        ("agent_action", "Searched for what Fernwick Transit does", "what_it_does"),
        ("finding_kept", "Fernwick Transit plans bus routes with cities", "what_it_does"),
        ("agent_action", "Read a news page about the new route planner", "recent_news"),
        ("finding_kept", "The route planner launched in three cities", "recent_news"),
        ("draft_made", "Cover letter", "cover_letter"),
    ):
        db.add_agent_step(run["id"], started, kind, detail, section, outcome="ran")

    def save(kind: str, order: int, payload: dict, state: str = "approved", **fields) -> None:
        db.insert_agent_item(
            {
                "application_id": application["id"],
                "run_id": run["id"],
                "kind": kind,
                "state": state,
                "payload": payload,
                "sort_order": order,
                "created_at": ended,
                **fields,
            }
        )

    def fact(statement: str, page: str, title: str, published: int) -> dict:
        return {
            "statement": statement,
            "source_url": f"https://fernwick.example.com/{page}",
            "source_title": title,
            "date": day(published),
            "date_kind": "published",
            "supporting_text": statement,
        }

    save(
        "people_known",
        90,
        {
            "people": [
                {
                    "person_id": priya["id"],
                    "name": priya["name"],
                    "company": priya["company"],
                    "how_known": priya["how_known"],
                    "statement": "Priya works at Fernwick Transit and offered to refer you.",
                }
            ],
            "not_found": False,
            "made_by": "agent",
        },
    )
    for kind, order, score, reason, evidence in (
        ("fit_skills", 80, 92, "You have the SQL, Python, and dbt skills this job asks for.",
         "SQL, Python, Tableau, dbt, A/B testing, stakeholder presentations"),
        ("fit_experience", 81, 88, "Your 8 years are more than the 5 they ask for, and you have mentored analysts.",
         "Mentored 3 junior analysts"),
        ("fit_goals", 82, 90, "City planners use this product every day, and the role includes mentoring.",
         "Built the weekly sales dashboard used by 40 store managers"),
    ):
        save(kind, order, {"score": score, "reason": reason, "evidence": evidence})
    save(
        "comparison",
        100,
        {
            "matches": [
                {"requirement": "Strong SQL and Python",
                 "resume_quote": "Cut the monthly reporting process from 5 days to 1 day with SQL and Python"},
                {"requirement": "Mentor two junior analysts", "resume_quote": "Mentored 3 junior analysts"},
            ],
            "gaps": [{"requirement": "Experience with map or location data is a plus"}],
            "wording": [
                {"suggestion": "Say who used the dashboard first, because this job is about daily users.",
                 "resume_quote": "Built the weekly sales dashboard used by 40 store managers"}
            ],
        },
    )
    save(
        "cover_letter",
        110,
        {
            "review": {
                "status": "finished",
                "message": "The draft was reviewed and improved.",
                "first_draft": FIRST_LETTER,
                "changes": [
                    {
                        "before": "I am excited to apply for the Senior Data Analyst role at Fernwick Transit.",
                        "after": "I would like to help cities plan them as your Senior Data Analyst.",
                        "reason": "Starts with why the work matters instead of a common opening.",
                    }
                ],
                "rejected_edits": [],
                "copied_stretches": [],
                "new_fact_warnings": [],
            }
        },
        state="waiting",
        text=LETTER,
        resume_id=resume["id"],
        resume_name=resume["original_name"],
    )
    for topic, facts, state in (
        ("what_it_does", [fact("Fernwick Transit makes software that helps cities plan bus routes.", "about", "About us", -200)], "approved"),
        ("recent_news", [fact("Fernwick Transit launched its new route planner in three cities.", "news", "News", -40)], "approved"),
        ("size", [fact("Fernwick Transit has about 180 employees.", "careers", "Careers", -90)], "approved"),
        ("layoffs", [], "waiting"),
    ):
        save("research", 120, {"topic": topic, "facts": facts, "not_found": not facts, "made_by": "agent"}, state)
    save(
        "interview_reports",
        130,
        {
            "reports": [
                {
                    "summary": "Two conversations and a short SQL exercise. The team was friendly and explained each step.",
                    "role_match": "this_role",
                    "source_url": "https://reviews.example.com/fernwick",
                    "source_title": "Interview reviews",
                    "date": day(-60),
                    "date_kind": "published",
                }
            ],
            "not_found": False,
        },
        state="waiting",
    )
    save(
        "recruiter",
        140,
        {
            "leads": [
                {
                    "name": "Jonah Reyes",
                    "title": "Talent partner, Fernwick Transit",
                    "source_url": "https://fernwick.example.com/team",
                    "from_search_result": False,
                }
            ],
            "not_found": False,
        },
        state="waiting",
    )
    questions = [
        {"question": "How would you find out why riders left a bus route?", "based_on": "job",
         "hint": "Say which question you would answer first."},
        {"question": "Tell me about a report you made faster.", "based_on": "resume",
         "resume_quote": "Cut the monthly reporting process from 5 days to 1 day with SQL and Python"},
        {"question": "How do you help a junior analyst who is stuck?", "based_on": "job", "hint": "Use one real example."},
    ]
    save("practice_questions", 150, {"questions": questions}, text="\n".join(item["question"] for item in questions))

    db.save_fit_score({"application_id": application["id"], "run_id": run["id"], "career_goals_used": GOALS})
    db.save_fit_checks(application["id"], jobs_fit.check_posting(db.get_profile(), POSTING))
    db.update_agent_run(
        run["id"],
        state="finished",
        ended_at=ended,
        research_mode="agent",
        finish_reason="Every topic has an answer or was not found.",
        actions_used=12,
        searches_used=5,
    )
