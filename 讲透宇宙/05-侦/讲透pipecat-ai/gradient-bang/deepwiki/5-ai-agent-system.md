<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gradient-bang · page 5 AI Agent System · fetched 2026-11-25 -->

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/gradientbang/pipecat_server/bot.py](src/gradientbang/pipecat_server/bot.py)
- [src/gradientbang/pipecat_server/subagents/task_agent.py](src/gradientbang/pipecat_server/subagents/task_agent.py)
- [src/gradientbang/pipecat_server/subagents/voice_agent.py](src/gradientbang/pipecat_server/subagents/voice_agent.py)
- [src/gradientbang/prompts/agents/voice_agent.md](src/gradientbang/prompts/agents/voice_agent.md)
- [src/gradientbang/prompts/base/how_to_load_info.md](src/gradientbang/prompts/base/how_to_load_info.md)
- [src/gradientbang/prompts/fragments/map_legend.md](src/gradientbang/prompts/fragments/map_legend.md)
- [src/gradientbang/tools/__init__.py](src/gradientbang/tools/__init__.py)
- [src/gradientbang/tools/schemas.py](src/gradientbang/tools/schemas.py)
- [src/gradientbang/utils/prompt_loader.py](src/gradientbang/utils/prompt_loader.py)
- [tests/integration/test_task_e2e.py](tests/integration/test_task_e2e.py)
- [tests/unit/test_summary_formatters.py](tests/unit/test_summary_formatters.py)
- [tests/unit/test_task_agent.py](tests/unit/test_task_agent.py)
- [tests/unit/test_voice_agent.py](tests/unit/test_voice_agent.py)
- [uv.lock](uv.lock)

</details>



This document provides a high-level overview of the AI agent architecture in Gradient Bang. The system facilitates real-time voice interaction between players and their ship's AI, alongside autonomous "Task Agents" capable of executing complex, multi-step operations across multiple ships.

For detailed technical specifications, refer to the child pages:
- [Voice Bot (VoiceTaskManager)](#5.1)
- [Task Agent](#5.2)
- [Multi-Ship Task Management](#5.3)
- [Tool Calling & Event Correlation](#5.4)
- [Pipecat Pipeline Configuration](#5.5)
- [NPC & Standalone Agent Runner](#5.6)

---

## Overview

Gradient Bang leverages the [Pipecat](https://github.com/pipecat-ai/pipecat) framework to build a low-latency, multimodal AI experience. The system is designed around an **Event-Driven Async Tool Pattern**, ensuring the AI never "hallucinates" game state by waiting for authoritative server events before confirming actions to the player [src/gradientbang/pipecat_server/subagents/task_agent.py:7-17]().

### Core Components

| Component | Class/Entity | Responsibility |
|-----------|--------------|----------------|
| **Voice Bot** | `VoiceAgent` | Manages the primary LLM pipeline for voice conversation, STT/TTS integration, and high-level task orchestration [src/gradientbang/pipecat_server/subagents/voice_agent.py:90-108](). |
| **Task Agent** | `TaskAgent` | Autonomous sub-agents that execute specific missions (e.g., "Explore 10 sectors") using a specialized toolset and state machine [src/gradientbang/pipecat_server/subagents/task_agent.py:1-6](). |
| **Event Relay** | `EventRelay` | A declarative routing engine that subscribes to game events and determines which should be summarized for the LLM or pushed to the UI [src/gradientbang/pipecat_server/subagents/voice_agent.py:107-108](). |
| **Agent Bus** | `AgentBus` | The internal communication backbone allowing the Voice Agent to "steer" or receive updates from multiple background Task Agents [src/gradientbang/subagents/bus.py:1-15](). |

**Sources:** [src/gradientbang/pipecat_server/subagents/voice_agent.py:90-108](), [src/gradientbang/pipecat_server/subagents/task_agent.py:1-6](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:42-54]()

---

## System Architecture

The following diagram illustrates how natural language voice input is transformed into game world actions and how the resulting game events are fed back into the AI's context.

### Natural Language to Code Entity Mapping
This diagram bridges the gap between user intent and the specific code entities responsible for execution.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserVoice["'Computer, take my corp ship to explore'"]
        BotVoice["'Affirmative, Commander. Prober-1 is moving.'"]
    end

    subgraph "Pipecat Pipeline (Code Entity Space)"
        STT["DeepgramSTTService"]
        TTS["CartesiaTTSService"]
        Main["VoiceAgent"]
        Bus["AgentBus"]
    end

    subgraph "Autonomous Execution"
        TA["TaskAgent (Corp Ship)"]
        Client["AsyncGameClient"]
    end

    subgraph "Game Server (Supabase)"
        RPC["Edge Functions (e.g. /move)"]
        DB[(PostgreSQL)]
    end

    UserVoice --> STT
    STT --> Main
    Main --> Bus
    Bus --> TA
    TA --> Client
    Client --> RPC
    RPC --> DB
    DB -.->|"event.emitted"| Client
    Client -.->|"BusTaskUpdateMessage"| Bus
    Bus -.-> Main
    Main --> TTS
    TTS --> BotVoice
```

**Sources:** [src/gradientbang/pipecat_server/bot.py:52-64](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:90-114](), [src/gradientbang/pipecat_server/subagents/task_agent.py:52-64]()

---

## Voice Interaction (VoiceAgent)

The `VoiceAgent` is the primary interface for the player. It uses a custom prompt [src/gradientbang/prompts/agents/voice_agent.md:1-20]() that defines its personality as a "Decommissioned Federation military AI" [src/gradientbang/pipecat_server/bot.py:109-114]().

- **Tool Dispatch:** It has access to high-level tools defined in `VOICE_TOOLS` [src/gradientbang/pipecat_server/subagents/voice_agent.py:55](), including `start_task` for delegating work [src/gradientbang/prompts/agents/voice_agent.md:88-97]().
- **Inference Gating:** To prevent the LLM from speaking over itself or reacting too quickly to rapid-fire events, it uses `PreLLMInferenceGate` and `PostLLMInferenceGate` [src/gradientbang/pipecat_server/bot.py:89-93]().
- **Context Management:** It supports automated context summarization to handle long-running sessions [src/gradientbang/pipecat_server/bot.py:65-68]().

For details, see [Voice Bot (VoiceTaskManager)](#5.1).

---

## Autonomous Task Execution (TaskAgent)

While the `VoiceAgent` handles the "front-end" conversation, the `TaskAgent` handles the "back-end" labor. It is a specialized `LLMAgent` that runs a tighter loop focused on goal completion [src/gradientbang/pipecat_server/subagents/task_agent.py:1-6]().

- **State Tracking:** Uses `_ResponseStateTracker` to monitor LLM response frames and control inference scheduling [src/gradientbang/pipecat_server/subagents/task_agent.py:140-160]().
- **Event Batching:** It uses `EVENT_BATCH_INFERENCE_DELAY` (1.0s) to coalesce multiple incoming events before triggering a new inference cycle [src/gradientbang/pipecat_server/subagents/task_agent.py:82]().
- **Hallucination Prevention:** It uses `ASYNC_TOOL_COMPLETIONS` to defer inference until a matching game event (e.g., `movement.complete`) arrives [src/gradientbang/pipecat_server/subagents/task_agent.py:96-120]().

For details, see [Task Agent](#5.2).

---

## Event Routing & Correlation

The system ensures that game events are routed to the correct agent and correlated with the tool calls that triggered them.

### Tool Call Correlation Diagram
This diagram shows how the system associates code-level tool calls with their resulting world events using `request_id`.

```mermaid
sequenceDiagram
    participant LLM as "VoiceAgent/TaskAgent"
    participant Tool as "tools/schemas.py"
    participant Client as "AsyncGameClient"
    participant Server as "Supabase Edge Functions"
    participant Relay as "EventRelay"

    LLM->>Tool: Call move(to_sector=42)
    Tool->>Client: rpc("move", payload)
    Note over Client: Generates request_id: "uuid-123"
    Client->>Server: POST /move {request_id: "uuid-123"}
    Server-->>Client: HTTP 200 {"status": "Executed"}
    Client-->>LLM: Returns immediate success
    Note over LLM: LLM waits for real event...
    
    Server->>Relay: Event: movement.complete {req_id: "uuid-123"}
    Relay->>Relay: Match req_id to pending tool
    Relay->>LLM: AppendFrame: "You arrived at sector 42"
    Note over LLM: LLM now narrates success
```

**Sources:** [src/gradientbang/pipecat_server/subagents/task_agent.py:96-120](), [src/gradientbang/pipecat_server/subagents/voice_agent.py:122-125](), [src/gradientbang/tools/schemas.py:11-21]()

For details on how tools and events are linked, see [Tool Calling & Event Correlation](#5.4).

---

## Multi-Ship Management

The system allows a single player to control their own ship and up to three corporation ships concurrently [src/gradientbang/prompts/agents/voice_agent.md:109-114]().

- **Personal Ship:** Restricted to 1 active task slot [src/gradientbang/pipecat_server/subagents/voice_agent.py:67]().
- **Corp Ships:** Up to 3 concurrent task slots available across the corporation fleet [src/gradientbang/pipecat_server/subagents/voice_agent.py:66]().
- **Task Delegation:** The `VoiceAgent` uses `start_task` to spawn child `TaskAgent` instances [src/gradientbang/pipecat_server/subagents/voice_agent.py:119-121](). It tracks these children and counts active tasks to enforce limits [src/gradientbang/pipecat_server/subagents/voice_agent.py:173-182]().

For details, see [Multi-Ship Task Management](#5.3).

---

