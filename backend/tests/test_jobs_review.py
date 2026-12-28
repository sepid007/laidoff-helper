from backend.app import jobs_review

RESUME = "Data Analyst at Contoso\nSkills: SQL, Python, Tableau\nBuilt 14 SQL dashboards."
POSTING = "Northwind is hiring a Data Analyst. You will analyze sales data with SQL and Looker."
RESEARCH = "Northwind opened a second office in Oakland."


def test_user_skill_missing_from_resume_is_unsupported_even_if_posting_mentions_it() -> None:
    facts = jobs_review.unsupported_facts(
        "I am a Looker expert.",
        "",
        RESUME,
        POSTING,
        "",
        "Northwind",
        "Data Analyst",
    )
    assert any("Looker" in fact for fact in facts)


def test_ordinary_sentence_words_are_not_named_as_new_facts() -> None:
    facts = jobs_review.unsupported_facts(
        "Would you refer me?",
        "Hi Sam Lee, I built dashboards.",
        RESUME,
        POSTING,
        "",
        "Northwind",
        "Data Analyst",
    )
    assert facts == []


def test_posting_company_and_role_are_supported() -> None:
    facts = jobs_review.unsupported_facts(
        "The Data Analyst role at Northwind asks for SQL.",
        "",
        RESUME,
        POSTING,
        "",
        "Northwind",
        "Data Analyst",
    )
    assert facts == []


def test_approved_research_can_support_a_company_fact() -> None:
    facts = jobs_review.unsupported_facts(
        "Northwind opened a second office in Oakland.",
        "",
        RESUME,
        POSTING,
        RESEARCH,
        "Northwind",
        "Data Analyst",
    )
    assert facts == []


def test_waiting_research_is_not_a_source() -> None:
    sources = jobs_review.review_sources(RESUME, POSTING, "")
    assert sources["approved_research"] == ""
    facts = jobs_review.unsupported_facts(
        "Northwind opened a second office in Oakland.",
        "",
        RESUME,
        POSTING,
        sources["approved_research"],
        "Northwind",
        "Data Analyst",
    )
    assert any("Oakland" in fact for fact in facts)


def test_added_number_not_in_sources_is_named() -> None:
    fact = jobs_review.reject_edit(
        {"find": "Built dashboards.", "replace": "Built dashboards for 25 engineers."},
        "Built dashboards.",
        RESUME,
        POSTING,
        "",
    )
    assert fact is not None
    assert "25" in fact


def test_copied_sentence_is_found_and_short_copy_is_not() -> None:
    posting = "You will prepare weekly sales reports for regional managers."
    draft = "I will prepare weekly sales reports for regional managers."
    assert jobs_review.copied_stretches(draft, posting)
    assert jobs_review.copied_stretches("I will prepare weekly sales.", posting) == []


def test_title_name_and_skill_list_are_ignored_only_when_that_is_their_only_posting_use() -> None:
    posting = "Data Analyst\nNorthwind\nSkills: prepare weekly sales reports, lead team reviews, document source systems"
    draft = "prepare weekly sales reports lead team reviews"
    assert jobs_review.copied_stretches(draft, posting, ["Data Analyst"], ["Northwind"]) == []
    mixed = posting + "\nYou will prepare weekly sales reports lead team reviews each Monday."
    assert jobs_review.copied_stretches(draft, mixed, ["Data Analyst"], ["Northwind"])


def test_case_and_punctuation_do_not_hide_a_copied_stretch() -> None:
    posting = "You will Prepare weekly sales reports, for regional managers."
    draft = "prepare weekly sales reports for regional managers"
    assert jobs_review.copied_stretches(draft, posting)
