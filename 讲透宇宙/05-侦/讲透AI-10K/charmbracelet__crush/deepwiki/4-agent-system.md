<!-- source: DeepWiki mcp.deepwiki.com · repo charmbracelet/crush · page 4 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/agent/.env.sample](internal/agent/.env.sample)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/agent_test.go](internal/agent/agent_test.go)
- [internal/agent/common_test.go](internal/agent/common_test.go)
- [internal/agent/coordinator.go](internal/agent/coordinator.go)
- [internal/message/content_test.go](internal/message/content_test.go)
- [internal/ui/model/layout_test.go](internal/ui/model/layout_test.go)
- [internal/ui/model/pills.go](internal/ui/model/pills.go)
- [internal/ui/model/pills_queue_test.go](internal/ui/model/pills_queue_test.go)

</details>



This page covers the agent layer of crush, acting as the bridge between user prompts and LLM providers. It details the separation of responsibilities between the `Coordinator` and `SessionAgent`, how tools extend agent capabilities, how channels and prompts work, sub-agent dispatch, and how sessions are coordinated. For deep technical details, see the child pages:
- [Agent Coordinator](#4.1) — Detail the `Coordinator` interface and implementation: `NewCoordinator`, `Run`/`RunAccepted`, prompt queueing, cancellation, busy-state tracking, `buildAgent`, loop detection, and the `AcceptedRun` dispatch pattern.
- [Provider Integration](#4.2) — Explain how `charm.land/fantasy` `Provider` and `LanguageModel` abstract over OpenAI, Anthropic, Google, Azure, Bedrock, OpenRouter, Vercel, and Hyper; provider init flow; `ProviderConfig` → `fantasy.Provider`; AWS SSO refresh.
- [Model Configuration](#4.3) — Document `SelectedModel` and `SelectedModelType` (large/small), model resolution helpers, `UpdatePreferredModel`, recent models, and per-model parameters (`MaxTokens`, `Temperature`, `ReasoningEffort`, `Think`).
- [Message System](#4.4) — Cover `message.Message` and content parts, how messages flow from user input through agent execution to storage, `message.Service` with debounced writes, and how attachments (files, images) are represented.
- [Streaming and Summarization](#4.5) — Explain how the `SessionAgent` streams partial responses back through events to the UI, and how `Summarize` condenses long histories; auto-summarize threshold logic and prompt templates.
- [Tool Architecture](#4.6) — Describe the `fantasy.AgentTool` interface, registration in `SessionAgentOptions`, tool call dispatch, result formatting, the safe commands list for permission bypass, and hook wrapping via `hookedTool`.
- [Channels and Agent Prompts](#4.7) — Document channel-originated turns (`internal/agent/channel.go`, channelreply, MCP channel events), tool filtering for channels, and the prompt template system (coder/plan/summary templates, `prompt.go`).
- [Sub-Agent Dispatch and Background Agents](#4.8) — Document the agent dispatch subsystem (`agent_dispatch.go`), dispatch status tracking, dispatch model selection, background agents, shared models, `agent_tool`/`agent_send` templates, subagent naming, and how sub-agent progress is surfaced in the chat UI.

---

## Overview

The agent system sits between the user interface and the LLM providers. It receives a prompt and optional file attachments from the TUI or non-interactive CLI, assembles conversation history, dispatches tool calls, streams partial responses back through events, and persists all messages to the database.

The layer is split into two primary roles:

| Role | Interface | Concrete type | File |
|---|---|---|---|
| Session orchestration | `Coordinator` | `coordinator` | [internal/agent/coordinator.go:111-178]() |
| Per-session execution | `SessionAgent` | `sessionAgent` | [internal/agent/agent.go:168-2356]() |

The `Coordinator` owns provider construction, tool assembly, and model resolution. The `SessionAgent` owns the actual LLM streaming loop, queuing, cancellation, and auto-summarization for a single active session [internal/agent/coordinator.go:151-178](), [internal/agent/agent.go:168-180]().

Sources: [internal/agent/coordinator.go:111-178](), [internal/agent/agent.go:168-180]()

---

## Component Relationships

Title: "Coordinator and SessionAgent Architecture"

```mermaid
graph TD
    App["app.App"] --> CoordinatorInterface["agent.Coordinator"]
    CoordinatorInterface --> CoordinatorStruct["agent.coordinator"]
    CoordinatorStruct --> SessionAgentInterface["agent.SessionAgent"]
    SessionAgentInterface --> SessionAgentStruct["agent.sessionAgent"]
    CoordinatorStruct --> BuildAgent["agent.coordinator.buildAgent"]
    BuildAgent --> NewSessionAgent["agent.NewSessionAgent"]
    SessionAgentStruct --> FantasyAgent["fantasy.NewAgent"]
    SessionAgentStruct --> MessageService["message.Service"]
    SessionAgentStruct --> SessionService["session.Service"]
    SessionAgentStruct --> MessageQueue["csync.Map"]
    SessionAgentStruct --> ActiveRequests["csync.Map"]
```

Sources: [internal/agent/coordinator.go:111-178](), [internal/agent/agent.go:168-180]()

---

## Coordinator Subsystem

The `Coordinator` is responsible for orchestrating agent sessions. It manages the lifecycle of `SessionAgent` instances, handles prompt queuing, cancellation, and ensures the correct models and tools are configured for each session [internal/agent/coordinator.go:111-149](). 

For a detailed breakdown of `NewCoordinator`, `Run`/`RunAccepted`, prompt queueing, cancellation, busy-state tracking, loop detection, and the `AcceptedRun` dispatch pattern, see [Agent Coordinator](#4.1).

Sources: [internal/agent/coordinator.go:111-149]()

---

## SessionAgent Subsystem

The `SessionAgent` executes a single agent session, managing conversation history, interacting with the LLM provider, dispatching tool calls, and streaming responses [internal/agent/agent.go:168-180]().

Title: "Execution Flow from Coordinator to Fantasy Agent"

```mermaid
sequenceDiagram
    participant Caller as "app.App / CLI"
    participant C as "agent.coordinator.Run"
    participant SA as "agent.sessionAgent.Run"
    participant FA as "fantasy.Agent.Stream"

    Caller->>C: "Run(ctx, sessionID, prompt, attachments...)"
    C->>C: "UpdateModels(ctx)"
    C->>SA: "currentAgent.Run(ctx, SessionAgentCall{...})"
    SA->>FA: "agent.Stream(ctx, AgentStreamCall{...})"
    FA-->>SA: "streaming callbacks (OnTextDelta, OnToolCall)"
    SA-->>C: "*fantasy.AgentResult, error"
    C-->>Caller: "result, err"
```

Sources: [internal/agent/coordinator.go:111-149](), [internal/agent/agent.go:168-180]()

---

## Provider and Model Integration

The agent system abstracts LLM interactions using the `charm.land/fantasy` library [go.mod:10](). 
- For details on provider initialization across OpenAI, Anthropic, Google, Azure, Bedrock, OpenRouter, Vercel, and Hyper, see [Provider Integration](#4.2).
- For model configuration (`SelectedModel`, `SelectedModelType`, `UpdatePreferredModel`, and per-model parameters like `MaxTokens`, `Temperature`, `ReasoningEffort`, and `Think`), see [Model Configuration](#4.3).

Sources: [internal/agent/coordinator.go:21-58]()

---

## Message System and Streaming

Messages flow from user input through agent execution to SQLite storage via `message.Service` [internal/agent/coordinator.go:147](). 
- For message structures, content parts, and debounced writes, see [Message System](#4.4).
- For UI streaming and auto-summarization threshold logic (`largeContextWindowThreshold`, `largeContextWindowBuffer`, `smallContextWindowRatio`), see [Streaming and Summarization](#4.5).

Sources: [internal/agent/agent.go:56-63](), [internal/agent/coordinator.go:144-178]()

---

## Tool Architecture, Channels, and Sub-Agents

Tools extend agent capabilities, allowing LLMs to interact with the file system, execute shell commands, query language servers, and spawn sub-agents via `AgentTool` [internal/agent/coordinator.go:111-149](). 

- For information on the `fantasy.AgentTool` interface, registration in `SessionAgentOptions`, tool call dispatch, result formatting, safe commands, and hook wrapping via `hookedTool`, see [Tool Architecture](#4.6).
- For channel-originated turns, tool filtering via `filterToolsForChannel`, and prompt templates (`coder`, `plan`, `summary`), see [Channels and Agent Prompts](#4.7).
- For sub-agent execution, dispatch status tracking, background agents, and UI progress surfacing, see [Sub-Agent Dispatch and Background Agents](#4.8).

Title: "Channel Tool Filtering Architecture"

```mermaid
graph TD
    Turn["SessionAgentCall(channel != '')"] --> Filter["agent.filterToolsForChannel"]
    Filter --> Check{"Is MCP Channel Tool?"}
    Check -->|Yes| Match{"Matches Active Channel?"}
    Match -->|Yes| Keep1["Keep Tool"]
    Match -->|No| Drop["Filter Out Tool"]
    Check -->|No| Keep2["Keep Non-MCP Tool"]
```

Sources: [internal/agent/agent.go:149-166]()

---

