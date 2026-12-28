# Contract: Research Graph

The research part of a Research and drafts run is one LangGraph `StateGraph`, built per run in `backend/app/jobs_graph.py`. The model chooses only inside the `agent` node. Every other box is Python.

## Graph

```mermaid
flowchart TD
    start([Research and drafts started]) --> context["context (Python)<br/>goal, approved sections,<br/>answered questions"]
    context --> agent["agent (model)<br/>picks one tool, its input,<br/>and a short reason"]
    agent --> afterAgent{"route_after_agent<br/>(Python)"}
    afterAgent -->|"one tool call"| tools["tools (ToolNode)<br/>Python checks, runs, and logs"]
    afterAgent -->|"failed twice<br/>or not set up"| fallback["fallback (Python)<br/>standard research steps<br/>for empty topics"]
    afterAgent -->|"60 actions, time up,<br/>or cancelled"| sections
    tools --> afterTools{"route_after_tools<br/>(Python)"}
    afterTools -->|"keep going"| agent
    afterTools -->|"finish called, a limit,<br/>or cancelled"| sections["sections (Python)<br/>group kept findings by topic,<br/>not found or incomplete"]
    afterTools -->|"3 refused in a row"| fallback
    fallback --> sections
    sections --> drafts["drafts (Python + writer)<br/>comparison, cover letter,<br/>referral requests, checked"]
    drafts --> gate["approval gate (Python)<br/>save everything as waiting"]
    gate --> done([Run ends. Nothing is applied])
    done -.->|"later, per section"| approve["You approve or discard<br/>(existing item route)"]
```

The loop is `agent` → `tools` → `agent`. `route_after_agent` and `route_after_tools` are the conditional edges that either loop or end.

## Who decides each step

| Decision | Decided by | Code |
| --- | --- | --- |
| Which tool to call next | Model | `agent` node: `ChatOpenAI.bind_tools(..., tool_choice="required", parallel_tool_calls=False)` in `jobs_graph.py` |
| The tool's input (search words, link, topic, statement, question) | Model | Same call; arguments are checked against each tool's schema by `ToolNode` |
| The reason for each step | Model | The `reason` argument on every tool; "No reason given" when blank |
| When to stop normally | Model | Calling `finish(reason)` |
| Whether the tool name and arguments are allowed | Python | `ToolNode` (unknown tool or bad arguments) and each tool's checks in `jobs_tools.py` |
| Whether a search may run (15 limit, cache, no personal data) | Python | `search_web` → `Runner.search` in `jobs_agent.py`; privacy check in `jobs_tools.py` |
| Whether a page may be opened (link allowlist, 20 pages, robots, sign-in) | Python | `open_page` → `Runner.read` → `agent_web.read_page` |
| What People details the model sees | Python | `search_my_people` in `jobs_tools.py` |
| Whether a finding is kept | Python | `record_finding` checks (research R6) in `jobs_tools.py`, using `agent_text` |
| Whether a question is saved | Python | `ask_user` checks (research R11) in `jobs_tools.py` |
| Loop or end, after the model | Python | `route_after_agent` in `jobs_graph.py` |
| Loop or end, after a tool | Python | `route_after_tools` in `jobs_graph.py` |
| Retry once after a model error | Python | `agent` node in `jobs_graph.py` |
| Switch to the standard steps | Python | `route_after_agent` / `route_after_tools` → `fallback` node → existing `_topic`, `_interview_reports`, `_recruiter` |
| How sections are built, "not found", "incomplete" | Python | `sections` node in `jobs_graph.py` |
| Draft wording | Writer model (no tools) | Existing `_comparison`, `_cover_letter`, `_referrals` in `jobs_agent.py` |
| Whether a draft is ready | Python + writer claim check | Existing `Context.check_draft` |
| What is saved, and as what state | Python | `approval gate` node: everything `waiting` |
| Approve or discard | You | Existing `PATCH /api/jobs/agent/items/{id}` |

## Routing rules

`route_after_agent(state)` returns, checking in this order:

1. `"sections"` when the run is cancelled, past 10 minutes, or at 60 actions.
2. `"fallback"` when `ctx.failure` is set: the model failed twice, the model is not set up, or a node errored.
3. `"tools"` when the last message has one tool call.

`route_after_tools(state)` returns, checking in this order:

1. `"sections"` when `ctx.stop` is set (cancel or time from inside a tool), `finish` was called, or the run is at 60 actions.
2. `"fallback"` when the last 3 tool results were refusals.
3. `"agent"` otherwise.

The graph's `recursion_limit` is 150, which is above the 60-action limit, so LangGraph's own limit is never the one that stops a run.

## Graph state

```text
ResearchState
  messages: list of chat messages (system, user, AI tool calls, tool results), merged with add_messages
```

Everything else is on `AgentContext`, a Python object shared by the nodes and tools of one run. It holds the `Runner` (searches, pages, time, cancel, log), the action count, the refused streak, the sources seen, the cached searches, the kept findings, the question count, the People ids returned, `finish_reason`, `stop`, and `failure`. It is not sent to the model.

## Tool schemas

Every tool takes `reason: str = ""`. A blank reason is logged as "No reason given". Every tool result is a short text in a `<data>` block. A refusal starts with `REFUSED:` and the reason.

| Tool | Arguments | Result |
| --- | --- | --- |
| `search_web` | `query: str (1–200 chars)`, `kind: "web" \| "news" = "web"` | Up to 10 entries: title, link, date or "no date", snippet. Or a refusal |
| `open_page` | `url: str` | Title, date or "no date", and up to 6,000 characters of text. Or "skipped" with the reason. Or a refusal |
| `search_my_people` | `query: str (1–100 chars)` | Up to 20 people: `id`, name, company, how known |
| `read_job_posting` | none | Company, position, address, type of work, link, description |
| `read_resume` | none | Resume text with contact details removed |
| `record_finding` | `topic: "what_it_does" \| "recent_news" \| "size" \| "layoffs" \| "interview_report" \| "recruiter" \| "person_you_know"`, `statement: str (1–500)`, `source: str` (link, or person id), `supporting_text: str (20–1,000)`, `role_match: "this_role" \| "other_role" \| null`, `name: str \| null`, `title: str \| null` | "Kept" or `REFUSED:` with the reason. `name` and `title` are required for `recruiter` |
| `ask_user` | `question: str (1–300)` | "Saved for the user. The answer will come in a later run." or a refusal |
| `finish` | none besides `reason` | "Finished" |
