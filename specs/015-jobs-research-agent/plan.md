# Implementation Plan: Jobs Research Agent

**Branch**: `015-jobs-research-agent` | **Date**: 2026-12-27 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Replace the fixed research pipeline inside Research and drafts with a tool-calling agent. The model chooses each next tool, its input, its reason, and when to finish. Python checks and runs every call, enforces every limit, and keeps only findings that pass the claim checks. Everything is saved as waiting for the user's approval.

Technical approach: the agent is a LangGraph `StateGraph`. An `agent` node calls OpenAI through `langchain-openai` with eight bound tools, exactly one call per reply. A `ToolNode` runs the tools, which wrap the existing `Runner.search`, `Runner.read`, `agent_web`, People, and resume code. Two conditional edges written in Python loop back to the agent or end. Plain Python nodes build the starting context before the loop. After the loop, they group findings into sections, run the existing drafts, and stop at an approval gate. If the agent fails, a fallback node runs the existing fixed research functions with the searches and time left. Runs are traced to Langfuse when its keys are set, with personal data masked before anything leaves the computer. The graph and the code that decides each step are in [contracts/graph.md](./contracts/graph.md).

## Technical Context

**Language/Version**: Backend Python 3.12 (3.12.13 in `.venv`); frontend TypeScript with React; Node.js 22.x

**Primary Dependencies**:
- Existing: FastAPI, React, Vite, SQLite, `python-docx`, and `pypdf`.
- New, approved by the project owner on 2026-12-27: `langgraph>=1.3,<2`, `langchain-core>=1.9,<2`, `langchain-openai>=1.8,<2`, and `langfuse>=5.3,<6`.
- Outside services: OpenAI, Brave Search, and optionally Langfuse Cloud. All keys live in `.env`.

**Storage**: Existing SQLite. Add four columns to `agent_runs`, four to `agent_run_steps`, and a new `agent_questions` table. See [data-model.md](./data-model.md).

**Testing**:
- pytest with a scripted LangChain chat model, the existing fake web, writer, clock, and starter, and a capturing trace handler. No network.
- Vitest for the questions, People you know, fallback notice, and the new log rows.

**Target Platform**: Local macOS 12.5 (arm64), localhost only, no Docker

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**:
- A research run ends within 10 minutes. A typical run takes 20 to 50 actions.
- Each model call times out at 60 seconds, or at the time left in the run if that is less.
- The panel keeps polling every 2 seconds.

**Constraints**:
- 15 searches, 20 page opens, 60 actions, and 10 minutes per run.
- One tool call per model reply. Links may come only from this run's searches.
- No personal data in searches or traces. People details are limited to name, company, and how known.
- Nothing is saved to the application, sent, or applied.
- No secrets in code or git. WCAG AA, and usable at 375px and 1440px.

**Scale/Scope**: One local user, with tens of research runs a month. Each run makes up to about 60 agent model calls plus the existing draft calls.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| I. Python 3.12 | Pass | All new packages support CPython 3.12. A dry-run install into `.venv` (3.12.13) resolved them |
| II. Automated tests | Pass | Every FR maps to pytest or Vitest checks with a scripted model and fakes. See [quickstart.md](./quickstart.md) |
| III. No secrets in code or git | Pass | `OPENAI_API_KEY`, `BRAVE_SEARCH_API_KEY`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, and `LANGFUSE_BASE_URL` come from the ignored `.env`. `.env.example` gets the names with empty values. Status returns only booleans |
| IV. macOS 12.5 without Docker | Pass | Every package has a macOS 11+ arm64 wheel or is pure Python. Langfuse Cloud needs no Docker. Tracing is optional, and self-hosting Langfuse is never required |
| V. Simplicity and few dependencies | Justified | About 44 new packages. See Complexity Tracking |
| VI. UI design | Pass | Reuses `Button`, `Field`, `StatusMessage`, and the `.agent-*` styles. See [contracts/ui.md](./contracts/ui.md) |
| Approved stack and no unapproved frameworks | Pass (approval recorded) | LangGraph is a new framework. The project owner asked for it in the `/speckit-plan` request on 2026-12-27, which this plan records as the required explicit approval, before any code. Langfuse is a tracing SDK approved in the same request |

Post-design re-check: still Pass, with the Principle V justification below. The data model adds columns and one table without changing existing meaning. The API keeps every rule on the server. The graph contract keeps every limit and check in Python code that the model cannot reach.

## Project Structure

### Documentation (this feature)

```text
specs/015-jobs-research-agent/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── graph.md     # the graph, who decides each step, routing rules, tool schemas
│   ├── api.md
│   └── ui.md
└── tasks.md         # created later by /speckit-tasks
```

### Source Code (repository root)

```text
backend/
├── requirements.txt          # add langgraph, langchain-core, langchain-openai, langfuse
├── app/
│   ├── jobs_graph.py         # new: ResearchState, graph build, agent node, routing, sections, approval gate, set_chat_model seam
│   ├── jobs_tools.py         # new: AgentContext and the eight tools with their checks
│   ├── agent_tracing.py      # new: Langfuse client, mask_trace, handler factory seam
│   ├── jobs_agent.py         # research worker calls the graph; Runner gains agent-mode refusals, action count, step fields; fallback reuses _topic/_interview_reports/_recruiter; referrals include recorded people
│   ├── db.py                 # new columns, agent_questions, people_known kind, step fields
│   ├── models.py             # run, step, question models
│   └── api/jobs_agent.py     # questions in summary, PATCH question route, status.tracing
└── tests/
    ├── test_jobs_graph.py    # new: scripted-model graph tests
    ├── test_agent_tracing.py # new: mask and tracing on/off
    └── test_jobs_agent.py    # existing research tests now cover the fallback path

frontend/
├── src/
│   ├── api.ts                     # run, step, question types; answerAgentQuestion
│   ├── components/JobsAgent.tsx   # questions, People you know, fallback notice, new log rows, progress line
│   └── styles.css                 # only if a new pattern is needed
└── tests/
    └── jobs_agent.test.tsx

.env.example                       # add LANGFUSE_PUBLIC_KEY=, LANGFUSE_SECRET_KEY=, LANGFUSE_BASE_URL=
```

**Structure Decision**: Keep the existing web application layout. Put the graph in `jobs_graph.py` and the tools and their checks in `jobs_tools.py`, so each can be tested without the API. Keep `jobs_agent.py` as the run owner: starting runs, `Runner`, drafts, and the fallback functions. Prepare, Interview prep, suggestions, the tracker, EDD, exports, and date logic are not touched (FR-023).

## Implementation notes

- Build the graph per run with closures over `AgentContext`. Compile without a checkpointer. Invoke it inside the existing background thread, with `recursion_limit=150` and the Langfuse handler when tracing is on.
- Agent mode is used when the chat model is available: either the test seam is set or `OPENAI_API_KEY` is set. Otherwise the run goes straight to fallback, with "The agent is not set up for tool calling."
- Keep the Prepare and Interview prep code paths byte-for-byte unchanged.
- Log each tool call through one wrapper. It increments `actions`, records action, input, reason, outcome, and result, and resets or increments `refused_streak`.
- Unknown tool names and bad arguments come back from `ToolNode` as error tool messages. `route_after_tools` logs them as `refused` and counts them.
- The sections node builds one item per topic from kept findings. A topic with no kept findings becomes "not found", or "incomplete" with the reason when a stop came first. Approved items are never touched.
- Drafts run after sections, using the existing functions. The referral list is `_company_people` plus recorded `person_you_know` ids, with duplicates removed.
- Tracing never blocks or fails a run, and flushes in a `finally` block.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
| --- | --- | --- |
| Principle V: about 44 new packages (LangGraph, LangChain Core and OpenAI, Langfuse, and their dependencies, such as `openai`, `tiktoken`, `langsmith`, and `opentelemetry-sdk`) | The project owner chose LangGraph for the agent loop and Langfuse for tracing. Each brings its own dependencies, and `langchain-openai` is the supported way to give LangGraph an OpenAI model with tool calling | A hand-written loop over the OpenAI API with `urllib` would add no packages, but it is not what the owner asked for. Writing a custom chat model to skip `openai` and `tiktoken` would mean maintaining the tool-call message format in this project. All packages are pinned below their next major version and are pure Python or ship macOS arm64 wheels |
| New framework (LangGraph) outside the approved stack | Requested by the project owner | Approval is recorded above, as the constitution requires, before any code |
