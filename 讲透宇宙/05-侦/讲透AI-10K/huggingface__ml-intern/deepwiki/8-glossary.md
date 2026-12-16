<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/ml-intern · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/context_manager/manager.py](agent/context_manager/manager.py)
- [agent/core/agent_loop.py](agent/core/agent_loop.py)
- [agent/core/tools.py](agent/core/tools.py)
- [agent/prompts/system_prompt_v3.yaml](agent/prompts/system_prompt_v3.yaml)
- [agent/tools/__init__.py](agent/tools/__init__.py)
- [agent/tools/dataset_tools.py](agent/tools/dataset_tools.py)
- [agent/tools/jobs_tool.py](agent/tools/jobs_tool.py)
- [agent/tools/sandbox_client.py](agent/tools/sandbox_client.py)
- [agent/tools/sandbox_tool.py](agent/tools/sandbox_tool.py)
- [backend/session_manager.py](backend/session_manager.py)
- [scripts/sweep_orphan_sandboxes.py](scripts/sweep_orphan_sandboxes.py)
- [tests/unit/test_sandbox_auto_start.py](tests/unit/test_sandbox_auto_start.py)
- [tests/unit/test_sandbox_private_spaces.py](tests/unit/test_sandbox_private_spaces.py)

</details>



This page defines codebase-specific terms, architectural patterns, and domain concepts used within the `ml-intern` project. It serves as a technical reference for engineers to understand implementation details, data flow, and key classes across the agentic system.

## Core Concepts

### Agentic Loop
The primary execution cycle where the LLM acts as an autonomous reasoning engine. It processes user submissions, generates tool calls, observes results, and iterates until completion or a hard limit is reached.
*   **Implementation**: Coordinated by `submission_loop` and dispatched via `process_submission` in `agent/core/agent_loop.py`. The execution engine uses iterative `litellm.acompletion` calls [agent/core/agent_loop.py:16-16]() combined with tool dispatching.
*   **Limits**: Capped by iteration limits to prevent infinite execution loops.
*   **Continuation Guard**: A specialized prompt guard that prevents the agent from returning control prematurely when plan items remain unfinished [agent/core/agent_loop.py:73-106]().

Sources: [agent/core/agent_loop.py:1-16](), [agent/core/agent_loop.py:73-106]()

### ContextManager
A component responsible for maintaining conversation history, enforcing token budget ceilings, managing system prompts via Jinja2/YAML templates, and applying compaction when context limits approach.
*   **Implementation**: Defined by the `ContextManager` class [agent/context_manager/manager.py:126-156]().
*   **Compaction Pipeline**: When history exceeds model token thresholds, `summarize_messages` triggers a summarization pass [agent/context_manager/manager.py:120-144]().
*   **IPv4 Resolution**: Implements a subprocess-based curl mechanism (`_get_hf_username`) to bypass IPv6 timeout hangs ("Happy Eyeballs" problem) during Hugging Face whoami checks [agent/context_manager/manager.py:28-74]().

Sources: [agent/context_manager/manager.py:28-74](), [agent/context_manager/manager.py:120-156]()

### Doom Loop
A failure mode where the agent repeatedly invokes the same tool with identical arguments without making measurable progress.
*   **Detection**: Monitored via `check_for_doom_loop` [agent/core/agent_loop.py:28-28](), which analyzes the sequence of recent tool outputs and injects corrective guidance.

Sources: [agent/core/agent_loop.py:28-28]()

### Sandbox
A remote, ephemeral Linux environment hosted as a private Hugging Face Space, used for executing bash commands, reading/writing code, and running development tasks safely.
*   **Implementation**: Managed via the `Sandbox` client [agent/tools/sandbox_client.py:37-58]() and exposed as agent tools via `sandbox_tool.py` [agent/tools/sandbox_tool.py:1-10]().
*   **Auto-creation**: A `cpu-basic` sandbox is preloaded per session or auto-provisioned, avoiding manual creation overhead for standard tasks [agent/tools/sandbox_tool.py:8-10](), [tests/unit/test_sandbox_auto_start.py:47-51]().
*   **YOLO Renewal**: A background loop (`_sandbox_yolo_renewal_loop`) that periodically checks and reserves budget to keep non-default hardware sandboxes alive [agent/tools/sandbox_tool.py:143-207]().

Sources: [agent/tools/sandbox_client.py:37-58](), [agent/tools/sandbox_tool.py:1-10](), [agent/tools/sandbox_tool.py:143-207](), [tests/unit/test_sandbox_auto_start.py:47-51]()

---

## Tool System Terms

### HF Jobs (`hf_jobs`)
A tool for submitting long-running Python scripts or Docker workloads to Hugging Face cloud compute infrastructure.
*   **Execution Modes**: Supports inline scripts (wrapped via base64 encoding), URLs, or workspace file paths [agent/tools/jobs_tool.py:151-220]().
*   **Hardware Tiers**: Supports CPU tiers (`cpu-basic`, `cpu-upgrade`) and GPU tiers (`t4-small`, `a100-large`, etc.) [agent/tools/jobs_tool.py:37-54]().
*   **UV Integration**: Automatically builds execution commands using `uv run` for fast dependency resolution [agent/tools/jobs_tool.py:151-174]().

Sources: [agent/tools/jobs_tool.py:37-54](), [agent/tools/jobs_tool.py:151-220]()

### Research Sub-Agent
An independent LLM execution context spawned for literature-first workflows to query papers, crawl citation graphs, and extract training recipes.
*   **Implementation**: Triggered via the `research` tool spec in system prompts [agent/prompts/system_prompt_v3.yaml:27-41]().
*   **Tooling**: Utilizes `hf_papers`, `explore_hf_docs`, and GitHub retrieval tools to establish empirical baselines before writing code [agent/prompts/system_prompt_v3.yaml:38-41]().

Sources: [agent/prompts/system_prompt_v3.yaml:27-41]()

### ToolRouter
The central dispatcher that registers built-in tools, OpenAPI specs, and MCP (Model Context Protocol) servers, parsing tool calls from LLM responses and routing them to execution handlers.
*   **Implementation**: Defined by the `ToolRouter` class [agent/core/tools.py:122-128]().
*   **Blocklisting**: Enforces security boundaries by filtering out disallowed tool names via `NOT_ALLOWED_TOOL_NAMES` [agent/core/tools.py:61-61](), [agent/core/tools.py:160-163]().

Sources: [agent/core/tools.py:61-61](), [agent/core/tools.py:122-128](), [agent/core/tools.py:160-163]()

---

## Technical Data Flow Diagrams

### System Entity Mapping: Natural Language to Code
This diagram maps abstract system concepts to their specific implementation classes and files across the codebase.

Title: "System Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        UserRequest[""User Prompt""]
        AgentLogic[""The Brain""]
        Memory[""Conversation History""]
        Tools[""Capabilities""]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        UserRequest --> Submission["Submission (backend/session_manager.py)"]
        AgentLogic --> AgentLoop["submission_loop (agent/core/agent_loop.py)"]
        Memory --> CtxMgr["ContextManager (agent/context_manager/manager.py)"]
        Tools --> TRouter["ToolRouter (agent/core/tools.py)"]
        
        AgentLoop -->|Uses| CtxMgr
        AgentLoop -->|Dispatches| TRouter
        TRouter -->|Executes| JobsTool["hf_jobs_handler (agent/tools/jobs_tool.py)"]
        TRouter -->|Executes| SandboxTool["sandbox_create_handler (agent/tools/sandbox_tool.py)"]
    end
```
Sources: [backend/session_manager.py:58-63](), [agent/core/agent_loop.py:1-16](), [agent/context_manager/manager.py:126-156](), [agent/core/tools.py:122-128](), [agent/tools/jobs_tool.py:1-5](), [agent/tools/sandbox_tool.py:1-10]()

### Web Backend Interaction Flow
This diagram illustrates how user actions travel through the FastAPI backend session manager into the agent loop and stream back via Server-Sent Events.

Title: "Web to Agent Data Flow"
```mermaid
sequenceDiagram
    participant FE as "Frontend (useAgentChat.ts)"
    participant BE as "FastAPI (backend/main.py)"
    participant SM as "SessionManager (backend/session_manager.py)"
    participant AL as "AgentLoop (agent/core/agent_loop.py)"

    FE->>BE: "POST /api/chat/{session_id}"
    BE->>SM: "get_session(session_id)"
    SM->>AL: "submission_queue.put(Submission)"
    AL->>AL: "submission_loop()"
    AL->>AL: "process_submission()"
    AL-->>BE: "EventBroadcaster (Event: assistant_chunk)"
    BE-->>FE: "SSE Stream (text/event-stream)"
```
Sources: [backend/session_manager.py:58-63](), [backend/session_manager.py:68-107](), [agent/core/agent_loop.py:1-16]()

---

## Glossary Table

| Term | Definition | Pointers |
| :--- | :--- | :--- |
| **YOLO Mode** | Configuration where the agent skips manual tool approvals if estimated costs remain within the budget cap. | [agent/core/agent_loop.py:47-56]() |
| **Submission** | Dataclass wrapping operations submitted to the agent's internal asynchronous processing queue. | [backend/session_manager.py:58-63]() |
| **SSE** | Server-Sent Events transport used to stream real-time tokens and tool execution logs to the web UI. | [backend/session_manager.py:68-107]() |
| **EventBroadcaster** | In-memory fan-out component that reads from agent event queues and broadcasts to multiple SSE subscribers. | [backend/session_manager.py:68-107]() |
| **Hardware Flavor** | Pre-defined Hugging Face compute tiers (e.g., `cpu-basic`, `t4-small`, `a100-large`) for jobs and sandboxes. | [agent/tools/jobs_tool.py:37-54](), [agent/tools/sandbox_tool.py:38-38]() |
| **Trackio** | Monitoring and experiment tracking utility seeded into execution environments to provide live telemetry dashboards. | [agent/tools/sandbox_tool.py:34-34]() |
| **Happy Eyeballs** | Networking mitigation implemented via `curl -4` to bypass IPv6 timeout hangs during Hugging Face `whoami` checks. | [agent/context_manager/manager.py:28-34]() |
| **Compaction** | Pipeline that compresses conversation history via summarization when token limits are approached. | [agent/context_manager/manager.py:77-100](), [agent/context_manager/manager.py:120-144]() |
| **Hub Kernel** | Prebuilt community attention kernels (e.g., `flash-attn2`) loaded from the Hub to avoid local C++ compilation. | [agent/prompts/system_prompt_v3.yaml:60-60]() |
| **Usage Threshold** | Cost tracking mechanism that monitors cumulative spend and issues warnings or pauses execution. | [agent/core/agent_loop.py:180-201]() |

Sources: [backend/session_manager.py:58-107](), [agent/core/agent_loop.py:47-56](), [agent/core/agent_loop.py:180-201](), [agent/tools/jobs_tool.py:37-54](), [agent/tools/sandbox_tool.py:34-38](), [agent/context_manager/manager.py:28-144](), [agent/prompts/system_prompt_v3.yaml:60-60]()