<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · extra page Subagents, Delegation and A2A · fetched 2026-11-13 -->

# Subagents, Delegation and A2A

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/long-horizon-harness/docs/configuration.md](core/python/long-horizon-harness/docs/configuration.md)
- [core/python/long-horizon-harness/docs/context-budget.md](core/python/long-horizon-harness/docs/context-budget.md)

</details>



## Purpose and Scope

This page details the subagent architecture, delegation execution engine, state isolation mechanics, transcript handoff, specialized subagents, and model registry within the Long-Horizon Harness (`core/python/long-horizon-harness/`). The subagent subsystem allows root agents to spawn, delegate to, and manage isolated child contexts for parallelizable or specialized work without leaking session state or violating tool-combination restrictions.

Sources: `core/python/long-horizon-harness/horizon/subagents/subagent.py:15-20` [core/python/long-horizon-harness/horizon/subagents/subagent.py:15-20]()

---

## 1. The `subagent` Dispatcher

The single `subagent` tool acts as a thin routing layer that dispatches requests to either blocking delegation (`horizon/subagents/delegate.py`) or fire-and-forget background spawning (`horizon/subagents/spawn.py`), based on parameters such as `background` and `action`.

```mermaid
graph TD
    RootModel["Root LLM Model"] --> CallSubagent["subagent(...)"]
    CallSubagent --> CheckAction{"action is not None?"}
    CheckAction -- "Yes" --> AgentAction["agent(action=action, ...)"]
    CheckAction -- "No" --> CheckBackground{"background=True?"}
    CheckBackground -- "Yes" --> SpawnTask["agent(action='spawn', ...)"]
    CheckBackground -- "No" --> DelegateTask["delegate(goal=goal, ...)"]
```
Sources: `core/python/long-horizon-harness/horizon/subagents/subagent.py:35-180` [core/python/long-horizon-harness/horizon/subagents/subagent.py:35-180]()

The function supports lifecycle management actions (`status`, `result`, `wait`, `cancel`, `list`) when an `action` argument is supplied, and enforces that a `goal` is provided for new tasks.

Sources: `core/python/long-horizon-harness/horizon/subagents/subagent.py:35-180` [core/python/long-horizon-harness/horizon/subagents/subagent.py:35-180]()

---

## 2. Delegation Engine and State Isolation

ADK's standard `AgentTool` forwards child `session.state` mutations back to the parent session. To achieve strict state isolation, the delegation engine builds a fresh `InMemorySessionService` and `InMemoryMemoryService` for every delegated invocation.

```mermaid
graph TD
    DelegateCall["delegate(...)"] --> BuildChild["_build_child(...)"]
    BuildChild --> RunnerInit["build_resumable_child_runner(child, session_service)"]
    RunnerInit --> DriveLoop["drive_child(runner, session_id, new_message)"]
    DriveLoop --> CheckStatus{"Execution Status"}
    CheckStatus -- "Completed" --> ReturnSummary["Return Completed Envelope"]
    CheckStatus -- "Pending HITL" --> ReturnPending["Return ChildPending (Approval Needed)"]
    CheckStatus -- "Timeout" --> ReturnTimeout["Return Timeout Envelope + INCOMPLETE Label"]
```
Sources: `core/python/long-horizon-harness/horizon/subagents/delegate.py:128-183` [core/python/long-horizon-harness/horizon/subagents/delegate.py:128-183](), `core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:66-172` [core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:66-172]()

### Key Classes and Functions

- `run_delegate`: Executes the child agent within an isolated session and handles timeouts and iteration limits [core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:66-172]().
- `ChildPending`: Data class capturing HITL (Human-in-the-Loop) pause metadata when a child requests tool confirmation (`adk_request_confirmation`) [core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:49-57]().
- `ChildDriveResult`: Uniform return structure containing `status`, `summary`, `telemetry`, and `pending` metadata [core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:58-64]().

Sources: `core/python/long-horizon-harness/horizon/subagents/delegate.py:128-183` [core/python/long-horizon-harness/horizon/subagents/delegate.py:128-183](), `core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:49-172` [core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:49-172]()

---

## 3. Lazy Child Builder and Tool Blacklisting

The lazy builder constructs a fresh child `Agent` instance per delegate call (`build_child_agent`), avoiding cache staleness bugs across skill updates or toolset changes.

### Blocked Tool Set (`_BLOCKED_TOOL_NAMES`)
Children are strictly prohibited from accessing specific root capabilities:
- `subagent`: Prevents uncontrolled recursion.
- `clarify`: Children have no direct user UI channel for interactive prompts.
- `memory`: Prevents writes or reads to the parent's curated memory bank.
- `load_skill`: Skill bodies are inlined directly into the child's prompt rather than exposing catalog mutation tools.

Sources: `core/python/long-horizon-harness/horizon/subagents/delegate_builder.py:15-63` [core/python/long-horizon-harness/horizon/subagents/delegate_builder.py:15-63]()

---

## 4. Opt-In Transcript Handoff

By default, a delegated child receives only its explicit briefing goal and context. When `include_transcript=True` is set, `parent_transcript` copies the text content of the parent's conversation turns while stripping `function_call` and `function_response` parts.

```mermaid
graph TD
    ParentEvents["Parent Session Events"] --> ExtractText["Filter text parts (drop function_call/response)"]
    ExtractText --> CheckCap{"Exceeds MAX_TRANSCRIPT_CHARS (4000)?"}
    CheckCap -- "Yes" --> DropOldest["Drop oldest turns first"]
    CheckCap -- "No" --> RenderBlock["Render ## Parent conversation so far"]
    DropOldest --> RenderBlock
    RenderBlock --> ChildContext["Prepend to Child Context"]
```
Sources: `core/python/long-horizon-harness/horizon/subagents/transcript.py:33-67` [core/python/long-horizon-harness/horizon/subagents/transcript.py:33-67]()

Sources: `core/python/long-horizon-harness/horizon/subagents/transcript.py:15-67` [core/python/long-horizon-harness/horizon/subagents/transcript.py:15-67]()

---

## 5. Specialized Subagents: Web Research

Gemini APIs reject requests combining `google_search` with non-search function tools (`"Multiple tools are supported only when they are all search tools."`). To bypass this restriction, the harness isolates `google_search` into a dedicated subagent (`web_research_agent`).

```mermaid
graph TD
    RootAgent["Root Agent (file_ops, bash, memory, ...)"] -->|"Calls via AgentTool"| WebResearch["web_research_agent (name='web_research')"]
    WebResearch -->|"Internal API Call"| SearchTool["google_search"]
```
Sources: `core/python/long-horizon-harness/horizon/subagents/web_research.py:15-61` [core/python/long-horizon-harness/horizon/subagents/web_research.py:15-61]()

Sources: `core/python/long-horizon-harness/horizon/subagents/web_research.py:15-61` [core/python/long-horizon-harness/horizon/subagents/web_research.py:15-61]()

---

## 6. Model Registry and Retry Resilience

The model registry (`MODEL_REGISTRY`) maps model identifiers to `ModelDescriptor` instances containing backend builders, input token limits, and capabilities.

- `ROBUST_RETRY_OPTIONS`: Configures `types.HttpRetryOptions` with 6 attempts, exponential backoff, and jitter to handle transient API quota spikes.
- `_PriorityGemini`: Extends `Gemini` to route requests through Vertex's priority service tier when `LHA_VERTEX_SERVICE_TIER=priority` is configured.

Sources: `core/python/long-horizon-harness/horizon/models/registry.py:15-173` [core/python/long-horizon-harness/horizon/models/registry.py:15-173]()

---

