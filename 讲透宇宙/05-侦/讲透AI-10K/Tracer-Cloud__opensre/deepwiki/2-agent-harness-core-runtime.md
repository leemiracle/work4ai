<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · page 2 Agent Harness & Core Runtime · fetched 2026-11-19 -->

# Agent Harness & Core Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent_harness/__init__.py](core/agent_harness/__init__.py)
- [core/agent_harness/harness.py](core/agent_harness/harness.py)
- [core/agent_harness/ports.py](core/agent_harness/ports.py)
- [core/agent_harness/tools/tool_provider.py](core/agent_harness/tools/tool_provider.py)
- [core/agent_harness/turns/headless_adapters.py](core/agent_harness/turns/headless_adapters.py)
- [core/agent_harness/turns/headless_build.py](core/agent_harness/turns/headless_build.py)
- [infrastructure/observability/trace/submitted_messages.py](infrastructure/observability/trace/submitted_messages.py)
- [infrastructure/scheduling/scheduler/executor.py](infrastructure/scheduling/scheduler/executor.py)
- [infrastructure/scheduling/scheduler/run_history.py](infrastructure/scheduling/scheduler/run_history.py)
- [infrastructure/scheduling/scheduler/storage/run_record_store.py](infrastructure/scheduling/scheduler/storage/run_record_store.py)
- [integrations/github/pr_sweep_runner.py](integrations/github/pr_sweep_runner.py)
- [integrations/posthog/report_runner.py](integrations/posthog/report_runner.py)
- [integrations/sentry/morning_digest_runner.py](integrations/sentry/morning_digest_runner.py)
- [main.py](main.py)
- [surfaces/cli/ask/file_input.py](surfaces/cli/ask/file_input.py)
- [surfaces/cli/ask/service.py](surfaces/cli/ask/service.py)
- [surfaces/cli/commands/ask.py](surfaces/cli/commands/ask.py)
- [surfaces/cli/startup.py](surfaces/cli/startup.py)
- [tests/cli/test_ask_command.py](tests/cli/test_ask_command.py)
- [tests/cli/test_ask_service.py](tests/cli/test_ask_service.py)
- [tests/cli/test_startup.py](tests/cli/test_startup.py)
- [tests/core/agent_harness/test_harness_start.py](tests/core/agent_harness/test_harness_start.py)
- [tests/core/agent_harness/test_headless_build.py](tests/core/agent_harness/test_headless_build.py)
- [tests/scheduler/test_run_history.py](tests/scheduler/test_run_history.py)

</details>



## Overview & Scope

The `core/` package and agent harness form the central orchestration engine of OpenSRE. It handles tool-calling turns, assembles prompts, persists chat and investigation sessions, and communicates with LLM providers across different runtime surfaces (CLI, interactive shell, gateway, and background workers). 

The architecture bridges "Natural Language Space" (user intents, questions, and natural language prompts) to "Code Entity Space" (sessions, state protocols, registered tools, and LLM transport clients) through structured abstraction boundaries defined in `core/agent_harness/` [core/agent_harness/harness.py:1-23]().

```mermaid
---
title: "Agent Harness Request Flow and Code Entity Mapping"
---
graph TD
    subgraph "Natural Language Space"
        NL_PROMPT["User Prompt / Chat Message"]
    end

    subgraph "Code Entity Space: Harness Entrypoints"
        SESSION["AgentSession (core/agent_harness/harness.py)"]
        CONFIG["SessionConfig (core/agent_harness/harness.py)"]
        BUILD["DefaultHeadlessBuild (core/agent_harness/turns/headless_build.py)"]
    end

    subgraph "Code Entity Space: Core Ports & Runtime"
        PORTS["OutputSink / SessionState (core/agent_harness/ports.py)"]
        AGENT["HeadlessAgent (core/agent_harness/turns/headless_agent.py)"]
        TOOLS["DefaultToolProvider (core/agent_harness/tools/tool_provider.py)"]
    end

    NL_PROMPT --> SESSION
    CONFIG --> SESSION
    SESSION --> BUILD
    BUILD --> AGENT
    AGENT --> PORTS
    AGENT --> TOOLS
```
Sources: [core/agent_harness/harness.py:74-160](), [core/agent_harness/turns/headless_build.py:95-186](), [core/agent_harness/ports.py:35-178]()

---

## Subsystems & Child Pages Overview

The core runtime is divided into five major subsystems, each detailed in its respective child page. 

```mermaid
---
title: "Core Runtime Subsystem Hierarchy and Child Page Mapping"
---
graph LR
    subgraph "Core Runtime (core/)"
        TO["Turn Orchestration (2.1)"]
        PA["Prompt Assembly (2.2)"]
        SG["Sessions & Goals (2.3)"]
        LLM["LLM Clients (2.4)"]
        ST["State & Messages (2.5)"]
    end

    TO --> TO_DETAIL["Turn Orchestration & ReAct Loop"]
    PA --> PA_DETAIL["Prompt Assembly & Runtime Facts & Skills System"]
    SG --> SG_DETAIL["Sessions, Goals & Task Plans"]
    LLM --> LLM_DETAIL["LLM Clients & Provider Abstraction"]
    ST --> ST_DETAIL["State, Messages & Token Accounting"]
```
Sources: [core/agent_harness/__init__.py:1-53](), [core/agent_harness/harness.py:1-23]()

---

### 2.1 Turn Orchestration & ReAct Loop

The turn orchestration layer manages the execution of individual conversation turns and ReAct (Reason + Act) iterations. It coordinates `run_turn`, `ActionTurnPlan`, orchestrator drivers, the core ReAct loop, headless adapters such as `DefaultHeadlessBuild`, tool execution contracts, duplicate-action guards, and the formatting of display text into a `TurnSnapshot` [core/agent_harness/harness.py:126-173]().

For detailed implementation details, see [2.1 Turn Orchestration & ReAct Loop](#).

Sources: [core/agent_harness/harness.py:126-173](), [core/agent_harness/turns/headless_build.py:56-186]()

---

### 2.2 Prompt Assembly & Runtime Facts

The prompt infrastructure handles prompt construction through `PromptEnvelope`, prompt kernel tiers, action prompt assembly, and the insertion of runtime facts blocks. It incorporates persona specifications from `opensre_system_prompt.md`, loop templates, goal contracts, and the skill authoring and discovery subsystem [core/agent_harness/__init__.py:15-31]().

For detailed implementation details, see [2.2 Prompt Assembly & Runtime Facts](#).

Sources: [core/agent_harness/__init__.py:15-31]()

---

### 2.3 Sessions, Goals & Task Plans

Session management covers the full session lifecycle via `SessionManager` and `SessionCore`, backed by a JSONL persistence store equipped with file locking. It also manages runtime memory, pending choices and offers, multi-turn continuation via `SessionGoal` (`run_until`, `evaluate`, `judge`), and the task plan subsystem (`update_plan`, plan evidence, and plan hooks) [core/agent_harness/harness.py:32-47]().

For detailed implementation details, see [2.3 Sessions, Goals & Task Plans](#).

Sources: [core/agent_harness/harness.py:32-47]()

---

### 2.4 LLM Clients & Provider Abstraction

Communication with Large Language Models is abstracted through `core/llm/`, supporting both direct SDK transports and LiteLLM wrappers. The provider registry supports Anthropic, OpenAI, Azure, Bedrock, Vertex, Ollama, and OpenAI-compatible endpoints via `AgentLLMClient`, managing context budgets, retry logic, invoke error classification, and Anthropic cache markers [core/agent_harness/ports.py:20-33]().

For detailed implementation details, see [2.4 LLM Clients & Provider Abstraction](#).

Sources: [core/agent_harness/ports.py:20-33]()

---

### 2.5 State, Messages & Token Accounting

State management in `core/state/` maintains agent transcripts, window compaction, provider-specific message mapping adapters, token accounting, turn result structures, and final work outcome and goal reviews [core/agent_harness/ports.py:65-97]().

For detailed implementation details, see [2.5 State, Messages & Token Accounting](#).

Sources: [core/agent_harness/ports.py:65-97]()

---

