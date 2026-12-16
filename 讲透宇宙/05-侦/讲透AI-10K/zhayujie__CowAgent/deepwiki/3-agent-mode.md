<!-- source: DeepWiki mcp.deepwiki.com · repo zhayujie/CowAgent · page 3 Agent Mode · fetched 2026-11-19 -->

# Agent Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/chat/service.py](agent/chat/service.py)
- [agent/prompt/builder.py](agent/prompt/builder.py)
- [agent/prompt/workspace.py](agent/prompt/workspace.py)
- [agent/protocol/agent.py](agent/protocol/agent.py)
- [agent/protocol/agent_stream.py](agent/protocol/agent_stream.py)
- [bridge/agent_bridge.py](bridge/agent_bridge.py)
- [bridge/agent_initializer.py](bridge/agent_initializer.py)
- [channel/weixin/weixin_channel.py](channel/weixin/weixin_channel.py)
- [common/cloud_client.py](common/cloud_client.py)
- [common/log.py](common/log.py)
- [common/tmp_dir.py](common/tmp_dir.py)
- [desktop/src/renderer/src/pages/settings/CapabilityCard.tsx](desktop/src/renderer/src/pages/settings/CapabilityCard.tsx)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [skills/knowledge-wiki/SKILL.md](skills/knowledge-wiki/SKILL.md)
- [voice/dashscope/dashscope_voice.py](voice/dashscope/dashscope_voice.py)

</details>



Agent Mode is the core cognitive engine of CowAgent. Unlike standard Chat Mode, which performs simple request-response cycles, Agent Mode enables the system to act as an autonomous entity capable of task planning, tool invocation, and long-term memory management. It transforms the LLM from a passive talker into an active executor that can interact with the operating system, browse the web, and manage a structured knowledge base.

## Overview: Agent vs. Chat Mode

In **Chat Mode**, the bot primarily relies on the immediate conversation history and a static system prompt to generate replies. In **Agent Mode**, the system introduces a "Reasoning Loop" where the LLM can decide to use tools before finalizing a response.

| Feature | Chat Mode | Agent Mode |
| :--- | :--- | :--- |
| **Decision Making** | Single-step response | Multi-step Plan-Execute-Observe loop |
| **Capabilities** | Text generation, basic plugins | Filesystem, Shell, Browser, Memory, Skills |
| **Context** | Short-term session history | Hybrid Long-term Memory + Structured Knowledge |
| **Persistence** | Session-based | Workspace-based (`~/cow` directory) |

**Sources:** [agent/protocol/agent_stream.py:80-89](), [bridge/agent_initializer.py:41-50](), [docker/docker-compose.yml:44-48]()

---

## Core Components

The Agent system is integrated into the CowAgent bridge through several key classes that coordinate initialization, execution, and communication.

### 1. AgentBridge & AgentLLMModel
The `AgentBridge` acts as the glue between the legacy CowAgent infrastructure and the new Agent protocol [bridge/agent_bridge.py:1-13](). It uses `AgentLLMModel` to wrap various bot implementations (OpenAI, LinkAI, Claude, etc.) and provides them with tool-calling capabilities via `add_openai_compatible_support` [bridge/agent_bridge.py:21-33]().

### 2. AgentInitializer
Responsible for the lifecycle of an Agent session [bridge/agent_initializer.py:21-28](). It handles workspace setup, environment variable migration, tool loading, and the assembly of the final system prompt. It also restores conversation history from SQLite via `_restore_conversation_history`, filtering for text-only turns to save context [bridge/agent_initializer.py:129-142]().

### 3. AgentStreamExecutor
The execution engine that runs the multi-turn reasoning loop. It manages the flow of messages, handles tool call parsing via `_parse_tool_args` [agent/protocol/agent_stream.py:56-61](), and enforces safety limits like `max_turns` and cancellation checks [agent/protocol/agent_stream.py:139-147]().

### System Component Relationship
The following diagram illustrates how these entities interact to process a user request in Agent Mode.

**Agent Mode Entity Interaction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Message"]
        Channel["channel.chat_channel.ChatChannel"]
    end

    subgraph "Code Entity Space"
        Bridge["bridge.bridge.Bridge"]
        ABridge["bridge.agent_bridge.AgentBridge"]
        Init["bridge.agent_initializer.AgentInitializer"]
        Executor["agent.protocol.agent_stream.AgentStreamExecutor"]
        Bot["models.bot.Bot (via AgentLLMModel)"]
        Tools["agent.tools.base_tool.BaseTool"]
        ChatSvc["agent.chat.service.ChatService"]
    end

    User --> Channel
    Channel --> Bridge
    Bridge --> ABridge
    ABridge --> Init
    Init -- "initialize_agent()" --> Executor
    ChatSvc -- "run()" --> Executor
    Executor -- "run_stream()" --> Bot
    Bot -- "Tool Call" --> Executor
    Executor -- "execute()" --> Tools
    Tools -- "ToolResult" --> Executor
    Executor -- "Final Reply" --> Channel
```
**Sources:** [bridge/agent_bridge.py:84-137](), [bridge/agent_initializer.py:41-127](), [agent/protocol/agent_stream.py:80-138](), [agent/chat/service.py:14-31]()

---

## Workspace Structure

The Agent operates within a dedicated directory (defaulting to `~/cow`), which serves as its "brain" and "filing cabinet" [bridge/agent_initializer.py:53-55](). This structure is initialized by `ensure_workspace` in `agent/prompt/workspace.py`.

```text
~/cow/
├── AGENT.md          # Core persona and self-awareness (defines the identity)
├── USER.md           # Information about the user (preferences, identity)
├── RULE.md           # Operational constraints and guidelines
├── MEMORY.md         # Frozen snapshot of long-term memory (truncated for context)
├── memory/           # Daily memory logs and SQLite conversation store
├── knowledge/        # Personal knowledge base (index.md + topic pages)
├── skills/           # Dynamically installed Python/DSL skills
└── websites/         # Artifacts generated by the Agent (HTML/JS)
```

**Sources:** [agent/prompt/workspace.py:34-107](), [agent/prompt/workspace.py:190-200](), [skills/knowledge-wiki/SKILL.md:11-25]()

---

## The Reasoning Loop (Plan-Execute-Observe)

The transition from user input to final output follows a structured internal loop managed by `AgentStreamExecutor.run_stream`.

**Reasoning Loop Workflow**
```mermaid
sequenceDiagram
    participant LLM as AgentLLMModel
    participant Exec as AgentStreamExecutor
    participant Tool as BaseTool
    participant Prompt as PromptBuilder

    Exec->>Prompt: build_agent_system_prompt()
    Exec->>LLM: Send System Prompt + History
    loop until Task Complete or Max Turns
        LLM-->>Exec: Thought + Tool Call (e.g., bash, read, write)
        Exec->>Tool: execute_tool()
        Tool-->>Exec: ToolResult (Observation)
        Exec->>LLM: Append Observation to Messages
    end
    LLM-->>Exec: Final Answer
    Exec->>Exec: _truncate_reasoning_for_storage()
```

**Sources:** [agent/protocol/agent_stream.py:80-89](), [agent/protocol/agent.py:106-137](), [agent/prompt/builder.py:78-117](), [agent/protocol/agent_stream.py:38-53]()

---

## Subsystem Details

Agent Mode is composed of several specialized subsystems. Follow the links below for technical deep dives:

### [Agent Execution Engine](#3.1)
Details the `AgentStreamExecutor.run_stream` logic, including the parsing of tool calls, handling of "Thinking" blocks, and the `_handle_cancelled` mechanism that synthesizes tool results to maintain LLM protocol integrity [agent/protocol/agent_stream.py:148-163]().

### [Prompt Builder and Workspace](#3.2)
Explains how `PromptBuilder.build_agent_system_prompt` assembles the system instructions in a specific order: Tools → Skills → Memory → Knowledge → Workspace → Identity → Runtime [agent/prompt/builder.py:93-117]().

### [Memory System](#3.3)
Covers the `MemoryManager` and its dual-pathway architecture, including daily memory logs and the `_restore_conversation_history` logic that avoids tool-call bloat in the context window [bridge/agent_initializer.py:129-142](), [agent/protocol/agent.py:51]().

### [Agent Tools](#3.4)
A reference for the built-in toolset including `bash`, `read`, `write`, `edit`, and `web_search` [agent/prompt/builder.py:185-206](). Explains the `BaseTool` interface and `ToolStage` (PRE_PROCESS vs POST_PROCESS) [agent/protocol/result.py:9-10]().

### [Skills System](#3.5)
Describes how the Agent can extend its own capabilities by installing or creating new "Skills" stored in the `skills/` directory, managed by `SkillManager` [agent/protocol/agent.py:61-75]().

### [Knowledge Base](#3.6)
Details the personal wiki system managed via the `knowledge-wiki` skill, allowing the agent to ingest, synthesize, and query structured Markdown files in the `knowledge/` directory [skills/knowledge-wiki/SKILL.md:1-7]().

### [Self-Evolution System](#3.7)
Covers the autonomous background improvement mechanism enabled by `SELF_EVOLUTION_ENABLED` [docker/docker-compose.yml:48](), which uses an `extra_system_suffix` to guide the agent in self-review [agent/protocol/agent.py:55-59]().

**Sources:** [agent/prompt/builder.py:78-154](), [agent/protocol/agent_stream.py:80-138](), [bridge/agent_initializer.py:41-127](), [agent/chat/service.py:65-113]()

---

