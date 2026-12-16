<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwego/eino · page 6 Agent Development Kit (ADK) · fetched 2026-11-13 -->

# Agent Development Kit (ADK)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/chatmodel.go](adk/chatmodel.go)
- [adk/handler.go](adk/handler.go)
- [adk/handler_test.go](adk/handler_test.go)
- [adk/react.go](adk/react.go)

</details>



The Agent Development Kit (ADK) provides a framework for building autonomous, stateful, and multi-agent applications in Eino. It combines large language models with tool execution capabilities, structured reasoning loops, checkpoints, interrupts, and extensible middleware.

This parent page provides a high-level overview of the ADK architecture and links to specialized child pages for deep technical details.

---

## Agent Abstraction and Lifecycle

At the core of the ADK is the generic `adk.TypedAgent[M]` interface [adk/interface.go:43-45](), which supports both standard messages (`*schema.Message`) and multimodal agentic messages (`*schema.AgenticMessage`) [adk/chatmodel.go:42-43](). Agents expose lifecycle methods like `Name`, `Description`, and `Run`, while resumable agents additionally implement `Resume` [adk/interface.go:247-261]().

Execution is managed by `adk.Runner` or `TypedRunner`, which orchestrates sessions, state persistence, checkpoint stores, and event streams (`TypedAgentEvent`) [adk/runner.go:55-59]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq[""User Request & Session Values""]
        AgentExec[""Autonomous Agent Execution""]
        AgentRes[""Agent Interruption & Resumption""]
    end

    subgraph "CodeEntitySpace"
        Runner[""adk.Runner / adk.TypedRunner""]
        Agent[""adk.TypedAgent[M]""]
        ResumableAgent[""adk.TypedResumableAgent[M]""]
        Event[""adk.TypedAgentEvent[M]""]
    end

    UserReq --> Runner
    Runner --> Agent
    Agent --> AgentExec
    AgentExec --> Event
    ResumableAgent --> AgentRes
```
Sources: [adk/interface.go:43-45](), [adk/runner.go:55-59](), [adk/chatmodel.go:42-43]()

For runner options, session management, and workflow agent composition, see [Agent Runner and Options](#6.7).

---

## ChatModelAgent and ReAct Pattern

The `TypedChatModelAgent` is the primary workhorse agent executing the ReAct (Reasoning and Acting) loop [adk/chatmodel.go:42-43](). It integrates a model with `ToolsConfig`, handling tool dispatch, `ReturnDirectly` flags, `TransferToAgent`, and retry/failover wrappers [adk/chatmodel.go:136-156]().

For detailed configuration, internal ReAct graph mechanics, model wrappers, and streaming, see [ChatModelAgent and ReAct Pattern](#6.1).

Sources: [adk/chatmodel.go:42-165](), [adk/react.go:35-57]()

---

## Agent Middleware and Configuration

To extend agent behavior without rewriting core logic, ADK provides middleware abstractions. The `TypedChatModelAgentMiddleware` interface enables hooks such as `BeforeAgent`, `BeforeModelRewriteState`, `AfterModelRewriteState`, `WrapModel`, and `WrapToolCall` [adk/handler.go:139-160]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InstructionHook[""Instruction & Tool Customization""]
        StateRewrite[""Model Input & State Modification""]
        CallInterception[""Model & Tool Execution Interception""]
    end

    subgraph "CodeEntitySpace"
        Middleware[""adk.TypedChatModelAgentMiddleware[M]""]
        BeforeAgent[""BeforeAgent Hook""]
        BeforeModel[""BeforeModelRewriteState Hook""]
        WrapTool[""WrapToolCall Hook""]
        WrapModel[""WrapModel Hook""]
    end

    Middleware --> BeforeAgent
    Middleware --> BeforeModel
    Middleware --> WrapTool
    Middleware --> WrapModel
    InstructionHook --> BeforeAgent
    StateRewrite --> BeforeModel
    CallInterception --> WrapTool
```
Sources: [adk/handler.go:139-160]()

For instruction handling, run-local values, and middleware extensions, see [Agent Middleware and Configuration](#6.2).

---

## Agent Interrupts and Resumption

ADK supports human-in-the-loop workflows through checkpoint-based interruption and resumption. Agents can suspend execution when encountering specific signals or tools, preserving their internal state (`ChatModelAgentInterruptInfo` and `ChatModelAgentResumeData`), and later resume via `Resume` [adk/chatmodel.go:42-43]().

For resume semantics, history/state modifiers, and nested graph interrupts, see [Agent Interrupts and Resumption](#6.3).

Sources: [adk/chatmodel.go:42-43](), [adk/react.go:35-57]()

---

## DeepAgent Multi-Agent Orchestration

The `DeepAgent` pattern enables complex multi-agent architectures where a lead agent orchestrates specialized sub-agents, delegates tasks through dedicated task tools (such as `write_todos`), and shares session state across agent boundaries [adk/chatmodel.go:42-43]().

For configuration, sub-agent delegation, and checkpoint compatibility, see [DeepAgent Multi-Agent Orchestration](#6.4).

Sources: [adk/chatmodel.go:42-43]()

---

## ReAct Agent (flow/agent)

In addition to `TypedChatModelAgent`, ADK provides explicit ReAct graph implementations under `flow/agent/react.Agent`. This provides explicit graph construction, state management, message rewriters, and custom `StreamToolCallChecker` logic [adk/react.go:35-57]().

For state management, message modifiers, and options, see [ReAct Agent (flow/agent)](#6.5).

Sources: [adk/react.go:35-57]()

---

## MultiAgent Host and Supervisor

Multi-agent coordination can be structured using the host-specialist pattern or the supervisor pattern (`supervisor.New`) [adk/chatmodel.go:42-43](). A central supervisor or host agent coordinates specialized sub-agents using deterministic transfer rules and unified tracing callbacks.

For specialist configuration, summarizers, and agent-as-tool patterns, see [MultiAgent Host and Supervisor](#6.6).

Sources: [adk/chatmodel.go:42-43]()

---

## ADK Middlewares

ADK includes a built-in ecosystem of specialized middlewares to handle common production challenges such as context window management, filesystem interactions, and tool discovery:

- **Summarization Middleware**: Dynamically triggers summarization based on token counts or message thresholds. For details, see [Summarization Middleware](#6.8.1).
- **Reduction and Skill Middlewares**: Offloads large tool results and loads YAML-defined agent skills. For details, see [Reduction and Skill Middlewares](#6.8.2).
- **AGENTS.md, Dynamic Tools, and Patch Tool Calls**: Loads repository context from `AGENTS.md`, discovers tools dynamically, and repairs dangling tool calls. For details, see [AGENTS.md, Dynamic Tools and Patch Tool Calls](#6.8.3).
- **Filesystem Middleware**: Equips agents with file operations (`ls`, `read_file`, `write_file`, `grep`, etc.) backed by extensible storage backends. For details, see [Filesystem Middleware](#6.12).

Sources: [adk/handler.go:139-160]()

---

## Plan-Execute Agent

The plan-execute pattern separates reasoning into an explicit planning phase and an execution phase. A Planner builds a structured `Plan`, and an Executor steps through the plan in a plan-execute-replan loop.

For plan interfaces, default plans, and comparison with ReAct, see [Plan-Execute Agent](#6.9).

Sources: [adk/chatmodel.go:42-43]()

---

## TurnLoop Event System

The `TurnLoop` provides a push-based event loop for interactive and long-running sessions. It manages request queues, preemption controllers (`preemptController`), stop controllers, and turn buffers [adk/chatmodel.go:42-43]().

For loop lifecycle management and typed resumable agents, see [TurnLoop Event System](#6.10).

Sources: [adk/chatmodel.go:42-43]()

---

## Agent Cancellation System

ADK features granular cancellation controls via `CancelMode` (`CancelImmediate`, `CancelAfterChatModel`, `CancelAfterToolCalls`), managed through `CancelHandle` and propagating cleanly through nested agent hierarchies.

For cancellation propagation and context handling, see [Agent Cancellation System](#6.11).

Sources: [adk/chatmodel.go:42-43]()

---

## Child Pages Index

- [ChatModelAgent and ReAct Pattern](#6.1)
- [Agent Middleware and Configuration](#6.2)
- [Agent Interrupts and Resumption](#6.3)
- [DeepAgent Multi-Agent Orchestration](#6.4)
- [ReAct Agent (flow/agent)](#6.5)
- [MultiAgent Host and Supervisor](#6.6)
- [Agent Runner and Options](#6.7)
- [ADK Middlewares](#6.8)
  - [Summarization Middleware](#6.8.1)
  - [Reduction and Skill Middlewares](#6.8.2)
  - [AGENTS.md, Dynamic Tools and Patch Tool Calls](#6.8.3)
- [Plan-Execute Agent](#6.9)
- [TurnLoop Event System](#6.10)
- [Agent Cancellation System](#6.11)
- [Filesystem Middleware](#6.12)

---

