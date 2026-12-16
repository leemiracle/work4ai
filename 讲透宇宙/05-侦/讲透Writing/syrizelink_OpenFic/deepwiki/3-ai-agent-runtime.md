<!-- source: DeepWiki mcp.deepwiki.com · repo syrizelink/OpenFic · page 3 AI Agent Runtime · fetched 2026-11-12 -->

# AI Agent Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/agent_runtime/context/processors/filter.py
- backend/app/agent_runtime/graph/react_agent.py
- backend/app/agent_runtime/runner/session_runner.py
- backend/app/agent_runtime/runner/subagent_runner.py
- backend/app/api/routers/agent_runtime.py
- backend/app/api/schemas/agent.py
- backend/tests/agent_runtime/context/processors/test_filter.py
- backend/tests/agent_runtime/test_react_agent.py
- backend/tests/agent_runtime/test_session_runner.py
- backend/tests/agent_runtime/tools/test_search_chapters.py
- backend/tests/api/test_agent.py
- frontend/src/features/assistant/components/agent/agent-sidebar.tsx
- frontend/src/features/assistant/hooks/use-agent-session.ts
- frontend/src/lib/agent.types.ts
- frontend/src/lib/api-client.ts

</details>



The AI Agent Runtime is the orchestration core of OpenFic, responsible for managing interactive sessions between users and specialized AI agents. Built on **LangGraph**, it implements a robust **ReAct (Reason + Act)** loop that allows agents to plan, use tools to modify project data (chapters, characters, world info), and delegate tasks to subagents.

## System Overview

The runtime operates through a multi-layered architecture that bridges high-level user intent with low-level tool execution and state persistence.

### Core Architecture Diagram
This diagram illustrates how the `SessionRunner` orchestrates the flow between the LangGraph state machine and the underlying system entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request"]
        Msg["Agent Message Stream"]
    end

    subgraph "Orchestration Layer (app.agent_runtime.runner)"
        SR["SessionRunner"]
        SAR["SubagentRunner"]
        ET["EventTranslator"]
    end

    subgraph "Graph Logic (app.agent_runtime.graph)"
        OG["Orchestrator Graph"]
        RA["ReAct Agent Loop"]
        LLM["LLM Invoke (invoke_model_with_retry)"]
    end

    subgraph "Code Entity Space"
        TR["ToolRegistry"]
        DB[("AsyncSqliteSaver (Checkpointer)")]
        Repo["Message Repository (repo.py)"]
    end

    User --> SR
    SR --> OG
    OG --> RA
    RA --> LLM
    RA --> TR
    TR --> Repo
    LLM -.-> ET
    ET --> Msg
    RA -- "checkpoint" --> DB
    SR -- "delegate" --> SAR
```
**Sources:** [backend/app/agent_runtime/runner/session_runner.py:117-140](), [backend/app/agent_runtime/graph/orchestrator/graph.py:25-25](), [backend/app/agent_runtime/graph/react_agent.py:1-6]()

## Session Lifecycle & Orchestration

Every interaction begins with a `SessionRunner`. It manages the lifecycle of a single AI task, including message persistence, event streaming via Socket.IO, and handling long-running execution.

*   **Initialization:** Sessions are created via the `/api/v1/agent/sessions` endpoint, which instantiates a `SessionRunner` [backend/app/api/routers/agent_runtime.py:269-290]().
*   **The Orchestrator:** The `build_orchestrator_graph` function defines the high-level routing between primary agents and the management of subagent lifecycles [backend/app/agent_runtime/graph/orchestrator/graph.py:25-25]().
*   **ReAct Loop:** Individual agents execute within a `create_react_agent` subgraph, following a cycle of `llm_call` → `dispatch_tools` → `tool_exec` → `tools_join` [backend/app/agent_runtime/graph/react_agent.py:1-6]().
*   **Event Streaming:** The `EventTranslator` converts internal graph events (node starts, tool calls, LLM chunks) into `AgentEvent` payloads for real-time frontend rendering [backend/app/agent_runtime/runner/event_translator.py:39-39]().

For details, see [Session Runner & Orchestrator Graph](#3.1).

**Sources:** [backend/app/agent_runtime/runner/session_runner.py:127-140](), [backend/app/api/routers/agent_runtime.py:48-50]()

## Subagents and Delegation

The runtime supports a hierarchical agent model where a primary agent (e.g., "Writer") can spawn subagents to handle concurrent or specialized sub-tasks.

*   **SubagentRunner:** Handles the execution of child runs, maintaining a separate LangGraph thread while remaining linked to the parent session [backend/app/agent_runtime/runner/subagent_runner.py:1-7]().
*   **Orchestration Tools:** Agents use tools like `dispatch_subagent` and `notify_subagent` to manage these child processes [backend/app/agent_runtime/runner/subagent_runner.py:77-79]().
*   **State Projection:** The parent session tracks the status of all active subagents (queued, running, waiting) via the `ActiveSubagentStateResponse` [backend/app/api/schemas/agent.py:191-205]().

**Sources:** [backend/app/agent_runtime/runner/subagent_runner.py:23-31](), [backend/app/api/routers/agent_runtime.py:192-206]()

## Tool Execution & Permissions

Agents interact with the OpenFic ecosystem through a structured `ToolRegistry`. Tools are categorized to define agent capabilities and security boundaries.

| Category | Purpose | Example Tools |
| :--- | :--- | :--- |
| **chapter_write** | Modify manuscript content | `write_chapter`, `edit_chapter` |
| **world_write** | Update setting/lore | `create_world_entry`, `edit_character` |
| **interaction** | Human-in-the-loop | `ask_user` |
| **orchestration** | Manage other agents | `dispatch_subagent`, `recycle_subagent` |

Each tool call is governed by a permission system (`allow`, `ask`, `deny`) that can trigger mandatory user approval interrupts [backend/app/api/routers/agent_runtime.py:100-144]().

For details, see [Agent Tools & Permissions](#3.2).

**Sources:** [backend/app/agent_runtime/tools/base.py:12-14](), [backend/app/api/routers/agent_runtime.py:100-144]()

## Context & State Management

The runtime manages massive amounts of project data by dynamically building LLM context and applying compaction when token limits are reached.

*   **Context Building:** The system injects relevant project rules, character bios, and world entries into the prompt based on the agent's current task [backend/app/agent_runtime/graph/react_agent.py:37-37]().
*   **Compaction:** When the context window overflows, the `select_compaction_window` and `compact_window` functions summarize older history to free up space [backend/app/agent_runtime/graph/react_agent.py:45-51]().
*   **Persistence:** The `AsyncSqliteSaver` checkpointer ensures that every step of the agent's reasoning is saved, allowing for recovery after crashes or manual interrupts [backend/app/agent_runtime/runner/checkpointer.py:27-27]().

For details, see [Context Management & Compaction](#3.3) and [Checkpointing, Revisions & Human-in-the-Loop](#3.4).

**Sources:** [backend/app/agent_runtime/graph/react_agent.py:45-51](), [backend/app/agent_runtime/runner/session_runner.py:14-19]()

## Built-in Agent Definitions

OpenFic provides a set of pre-configured agents defined via YAML, each with a specific persona and toolset.

```mermaid
graph LR
    subgraph "Agent Definitions (app.agent_runtime.agents.definitions)"
        B["build (Primary)"]
        W["writer (Subagent)"]
        R["reviewer (Subagent)"]
        P["plan (Specialized)"]
    end

    subgraph "Tool Categories"
        CW["chapter_write"]
        CR["chapter_read"]
        OR["orchestration"]
    end

    B -- "delegates to" --> W
    B -- "delegates to" --> R
    W --> CW
    W --> CR
    B --> OR
    P --> CR
```

For details, see [Agent Definitions & Built-in Agents](#3.5).

**Sources:** [backend/app/agent_runtime/agents/definitions.py:18-18](), [backend/app/api/routers/agent_runtime.py:18-24]()

---

