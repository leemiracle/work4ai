<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/ml-intern · page 2 Agent Core · fetched 2026-11-19 -->

# Agent Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/context_manager/manager.py](agent/context_manager/manager.py)
- [agent/core/agent_loop.py](agent/core/agent_loop.py)
- [agent/core/doom_loop.py](agent/core/doom_loop.py)
- [agent/core/session.py](agent/core/session.py)
- [tests/unit/test_doom_loop.py](tests/unit/test_doom_loop.py)
- [tests/unit/test_doom_loop_polling.py](tests/unit/test_doom_loop_polling.py)

</details>



The **Agent Core** is the central orchestrator of the `ml-intern` system. It manages the lifecycle of a user request by coordinating between the LLM, the tool execution environment, and the conversation state. It is designed to handle long-running ML tasks (Research, Planning, Implementation) while maintaining context within strict token limits, enforcing budgets, and preventing infinite "doom-loops."

Sources: [agent/core/agent_loop.py:1-40](), [agent/core/session.py:97-120]()

## Subsystems Overview

The core engine is composed of four primary subsystems that work in tandem to drive agentic behavior. As a parent page, this section provides a high-level summary; refer to the child pages for deep technical dives.

### [Agent Loop and Submission Pipeline](#2.1)
The execution engine that manages the "Think-Act-Observe" cycle. It handles asynchronous processing of user submissions via `process_submission`, manages LLM streaming via `litellm.acompletion`, and coordinates parallel tool execution [agent/core/agent_loop.py:1-40](). It includes safety features like manual approval workflows and a cancellation mechanism via `asyncio.Event` to interrupt the agent.
*   **Detailed Documentation:** [Agent Loop and Submission Pipeline](#2.1)

### [Context Manager](#2.2)
The state management layer responsible for conversation memory. It handles system prompt assembly via Jinja2/YAML templates and message normalization. A critical feature is the **compaction pipeline** (`summarize_messages`), which automatically prunes or summarizes history when approaching model context limits [agent/context_manager/manager.py:120-190](). It also patches dangling tool calls to preserve LLM protocol integrity.
*   **Detailed Documentation:** [Context Manager](#2.2)

### [System Prompts](#2.3)
The behavioral blueprint of the agent. System prompts define the identity of the expert ML engineer and enforce a strict three-phase workflow: **Research** $\rightarrow$ **Plan** $\rightarrow$ **Implement**. It includes specialised instructions for error recovery (CUDA OOM, timeouts) and "Continuation Guards" (`_no_tool_incomplete_plan_prompt`) to ensure the agent completes its plans [agent/core/agent_loop.py:97-106]().
*   **Detailed Documentation:** [System Prompts](#2.3)

### [LLM Parameters and Model Switching](#2.4)
The logic for resolving model-specific parameters, such as reasoning effort probing for reasoning models [agent/context_manager/manager.py:148-152](). It handles dynamic model switching via slash commands, local model integrations (Ollama, vLLM, LM Studio), prompt caching parameters, and telemetry tracking [agent/context_manager/manager.py:153-180]().
*   **Detailed Documentation:** [LLM Parameters and Model Switching](#2.4)

Sources: [agent/core/agent_loop.py:1-40](), [agent/core/agent_loop.py:97-106](), [agent/context_manager/manager.py:120-190](), [agent/context_manager/manager.py:148-180]()

---

## Session State and Loop Logic

The core logic bridges high-level user intent and the low-level execution of code, state tracking, and safety validation.

### Natural Language to Code Entity Mapping

The following diagram illustrates how conceptual agent loop stages map to specific classes and files within the codebase.

**Diagram: Agent Loop Entity Mapping**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        UserIntent["User-Input-Request"]
        AgentAction["Agent-Reasoning-And-Tool-Use"]
        Observation["Tool-Output-Environment-Feedback"]
    end

    subgraph "Code-Entity-Space"
        Session["Session-class:agent/core/session.py:97"]
        Loop["run_agent:agent/core/agent_loop.py"]
        Router["ToolRouter:agent/core/tools.py"]
        CM["ContextManager:agent/context_manager/manager.py:194"]
        DoomLoop["check_for_doom_loop:agent/core/doom_loop.py:152"]
    end

    UserIntent -->|Queued-as-OpType.USER_INPUT| Session
    Session -->|Triggers| Loop
    Loop -->|Calls-LLM-via| CM
    Loop -->|Executes-via| Router
    Router -->|Returns| Observation
    Observation -->|Appended-to| CM
    CM -->|Feeds-next-turn| Loop
    Loop -->|Validates-History| DoomLoop
```
Sources: [agent/core/agent_loop.py:1-40](), [agent/core/session.py:80-88](), [agent/core/session.py:97-120](), [agent/context_manager/manager.py:194-205](), [agent/core/doom_loop.py:152-189]()

### State Transitions and Loop Control

The agent maintains a `Session` object tracking plans, approval states, and cancellation flags [agent/core/session.py:149-151](). The loop utilizes normalization and result-aware hashing in `check_for_doom_loop` to prevent false positives during legitimate long-running polling while catching actual infinite tool loops [agent/core/doom_loop.py:27-101]().

**Diagram: Execution Flow and Safety Gates**
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Processing: "process_submission()"
    state Processing {
        LLM_Thinking --> Tool_Selection
        Tool_Selection --> Approval_Gate: "check_session_budget()"
        Approval_Gate --> Tool_Execution: "Approved-Or-YOLO"
        Approval_Gate --> Idle: "Rejected"
        Tool_Execution --> LLM_Thinking: "Observation-Added"
    }
    Processing --> Doom_Loop_Detected: "check_for_doom_loop()"
    Doom_Loop_Detected --> Idle: "Injected-Repetition-Guard"
    Processing --> Compaction: "ContextWindowExceededError"
    Compaction --> Processing
```
Sources: [agent/core/agent_loop.py:18](), [agent/core/agent_loop.py:28](), [agent/core/agent_loop.py:47-56](), [agent/core/session.py:149-151](), [agent/core/doom_loop.py:152-189]()

### Key Core Logic Features

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Doom-Loop Detection** | `check_for_doom_loop` | Monitors recent tool signatures (including result hashes to allow valid progress polling) and injects corrective prompts [agent/core/doom_loop.py:59-101]() |
| **Budget Enforcement** | `check_session_budget` | Intercepts tool calls based on YOLO budget reservations and session spend limits [agent/core/agent_loop.py:47-56]() |
| **Continuation Guard** | `_no_tool_incomplete_plan_prompt` | Injects a system message if the LLM stops without finishing items in `current_plan` [agent/core/agent_loop.py:97-106]() |
| **Context Window Discovery** | `_get_max_tokens_safe` | Dynamically determines token limits for models via `litellm.get_model_info` [agent/core/session.py:50-78]() |
| **Trajectory Logging** | `logged_events` | Captures all events (tool calls, outputs, state changes) for persistence and analysis [agent/core/session.py:171-175]() |

Sources: [agent/core/doom_loop.py:59-101](), [agent/core/agent_loop.py:47-56](), [agent/core/agent_loop.py:97-106](), [agent/core/session.py:50-78](), [agent/core/session.py:171-175]()

---

