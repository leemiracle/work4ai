<!-- source: DeepWiki mcp.deepwiki.com · repo truefoundry/trueforge · page 2 Core Agent Runtime (`trueforge-core`) · fetched 2026-11-13 -->

# Core Agent Runtime (`trueforge-core`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts](packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts)
- [packages/trueforge-core/src/agent-session/SessionHandle.ts](packages/trueforge-core/src/agent-session/SessionHandle.ts)
- [packages/trueforge-core/src/agent-session/TurnResourceResolver.ts](packages/trueforge-core/src/agent-session/TurnResourceResolver.ts)
- [packages/trueforge-core/src/core/index.ts](packages/trueforge-core/src/core/index.ts)
- [packages/trueforge-core/src/core/redisKeys.ts](packages/trueforge-core/src/core/redisKeys.ts)
- [packages/trueforge-core/src/core/runtime/AgentThread.ts](packages/trueforge-core/src/core/runtime/AgentThread.ts)
- [packages/trueforge-core/src/request-reply/executor.ts](packages/trueforge-core/src/request-reply/executor.ts)
- [packages/trueforge-core/src/request-reply/utils.ts](packages/trueforge-core/src/request-reply/utils.ts)
- [packages/trueforge-core/tests/agent-session/capabilityState.test.ts](packages/trueforge-core/tests/agent-session/capabilityState.test.ts)
- [packages/trueforge-core/tests/agent-session/resolveAgentSpec.test.ts](packages/trueforge-core/tests/agent-session/resolveAgentSpec.test.ts)
- [packages/trueforge-core/tests/agent-session/sessions.test.ts](packages/trueforge-core/tests/agent-session/sessions.test.ts)
- [packages/trueforge-core/tests/agent-session/turnStream.test.ts](packages/trueforge-core/tests/agent-session/turnStream.test.ts)
- [packages/trueforge-core/tests/core/redisKeys.test.ts](packages/trueforge-core/tests/core/redisKeys.test.ts)

</details>



The purpose of this page is to provide a high-level overview of `packages/trueforge-core`, the core execution library that implements the agent loop, session management, Model Context Protocol (MCP) integration, secure code execution sandboxes, and LLM provider abstractions. For detailed technical specifications, refer to the child pages linked below.

Sources: `[packages/trueforge-core/package.json:1-139]()`, `[packages/trueforge-core/src/core/runtime/AgentThread.ts:1-50]()`

## System Architecture Overview

The runtime operates as a state machine where `AgentThread` instances process turns by iterating through LLM calls and tool executions until a terminal state (completion, user input required, or error) is reached `[packages/trueforge-core/src/core/runtime/AgentThread.ts:102-113]()`.

### Natural Language to Code Entity Data Flow
This diagram illustrates how a user's natural language input is transformed into structured tool calls and code execution within the runtime, bridging natural language space to code entity space.

```mermaid
graph TD
  User["UserInput"] -->|"[UserInputMessage.ts]"| AT["AgentThread"]
  AT -->|"[AgentThread.ts]"| LLM["ILLM"]
  LLM -->|AssistantMessage| TC["executeToolCalls"]
  TC -->|"[executeToolCalls.ts]"| MCP["RemoteMCP"]
  MCP -->|"[RemoteMCP.ts]"| Sandbox["Sandbox"]
  Sandbox -->|ExecutionResult| AT

  subgraph "Code Entity Space"
    AT["AgentThread"]
    LLM["ILLM"]
    TC["executeToolCalls"]
    MCP["RemoteMCP"]
    Sandbox["Sandbox"]
  end
```
Sources: `[packages/trueforge-core/src/core/runtime/AgentThread.ts:443-467]`, `[packages/trueforge-core/src/core/runtime/UserInputMessage.ts:98-98]`

### Core Components

The runtime is organized into several subsystems that manage the lifecycle of an agent's thought process and its interaction with external tools and code execution environments.

| Component | Responsibility | Primary Code Entrypoint |
| :--- | :--- | :--- |
| **Agent Thread** | The core execution loop for a single conversation branch. | `AgentThread` `[packages/trueforge-core/src/core/runtime/AgentThread.ts:122-136]()` |
| **Orchestrator** | Manages multiple threads (e.g., main thread + sub-agents). | `AgentThreadOrchestrator` `[packages/trueforge-core/src/agent-session/SessionHandle.ts:12-12]()` |
| **Resource Resolver** | Factories for LLMs, MCP servers, and Sandboxes per turn. | `ITurnResourceResolver` `[packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts:20-69]()` |
| **Session Handle** | High-level API for creating and managing turns within a session. | `SessionHandle` `[packages/trueforge-core/src/agent-session/SessionHandle.ts:122-170]()` |

Sources: `[packages/trueforge-core/src/core/runtime/AgentThread.ts:122-136]()`, `[packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts:20-69]()`, `[packages/trueforge-core/src/agent-session/SessionHandle.ts:122-170]()`

### Runtime Execution State Machine
The `AgentThread` transitions through specific states based on the content of the conversation context `[packages/trueforge-core/src/core/runtime/AgentThread.ts:102-113]()`.

```mermaid
stateDiagram-v2
    [*] --> llm_call_required
    llm_call_required --> tool_response_required : "Assistant_issues_Tool_Calls"
    llm_call_required --> user_input_required : "Assistant_asks_question"
    tool_response_required --> llm_call_required : "Tool_results_appended"
    user_input_required --> llm_call_required : "User_responds"
    llm_call_required --> [*] : "Finish_Reason_stop"

    note right of llm_call_required
      deriveAgentThreadState()
    end note
```
Sources: `[packages/trueforge-core/src/core/runtime/AgentThread.ts:102-136]()`

---

## Subsystems and Child Pages

### Agent Execution Loop & Turn Lifecycle (#2.1)
The execution loop is managed by the `AgentThread`. It handles the iteration limit (default 25), context assembly via `InstructionBuilder`, and the transition between LLM generation and tool execution `[packages/trueforge-core/src/core/runtime/AgentThread.ts:100-113]()`. It also manages pause/resume states for human-in-the-loop approvals.
*   **Key Entities:** `AgentThread`, `AgentThreadOrchestrator`, `StepOutcome`.
*   **Details:** For details, see [Agent Execution Loop & Turn Lifecycle](#2.1).
*   Sources: `[packages/trueforge-core/src/core/runtime/AgentThread.ts:100-136]()`

### Session & Turn Storage (#2.2)
Persistence is abstracted behind the `ISessionStore` interface. The runtime supports `InMemorySessionStore` for testing, as well as SQLite and Postgres for production `[packages/trueforge-core/src/agent-session/SessionHandle.ts:126-132]()`. It ensures that every event (LLM chunks, tool logs, state changes) is durably recorded.
*   **Key Entities:** `ISessionStore`, `SessionRecord`, `TurnRecord`.
*   **Details:** For details, see [Session & Turn Storage](#2.2).
*   Sources: `[packages/trueforge-core/src/agent-session/SessionHandle.ts:122-170]()`

### MCP (Model Context Protocol) Integration (#2.3)
TrueForge acts as an MCP Host. It can connect to `RemoteMCP` servers via transport protocols or run `LocalToolMCP` for internal capabilities `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:171-180]()`. The `ToolSet` class provides a filtered view of available tools based on agent configuration.
*   **Key Entities:** `RemoteMCP`, `ToolSet`, `convertMCPServersToTools`.
*   **Details:** For details, see [MCP (Model Context Protocol) Integration](#2.3).
*   Sources: `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:156-185]()`, `[packages/trueforge-core/src/core/runtime/AgentThread.ts:52-52]()`

### Sandbox Subsystem (#2.4)
The sandbox provides a secure environment for the agent to execute code. It follows a sandbox-as-tool pattern where the agent interacts with the `Sandbox` interface to run commands or manage files `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:114-131]()`.
*   **Key Entities:** `Sandbox`, `SandboxProvider`, `DaytonaProvider`.
*   **Details:** For details, see [Sandbox Subsystem](#2.4).
*   Sources: `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:22-27]()`, `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:114-131]()`

### Context Engineering & Capabilities (#2.5)
Capabilities are modular plugins that extend the agent's logic. Built-in capabilities include context compaction for managing token limits and dynamic sub-agents for spawning specialized workers.
*   **Key Entities:** `AgentCapability`, `PreLLMAgentContextProcessor`, `ContextCompaction`.
*   **Details:** For details, see [Context Engineering & Capabilities](#2.5).
*   Sources: `[packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts:10-14]()`

### LLM Provider Abstraction (#2.6)
The `ILLM` interface provides a provider-agnostic way to call models. While it uses OpenAI-compatible types internally, the runtime maps `AgentSpec` parameters to `ModelParams` during resolution `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:61-65]()`.
*   **Key Entities:** `ILLM`, `ModelParams`, `toOpenAIChatMessage`.
*   **Details:** For details, see [LLM Provider Abstraction](#2.6).
*   Sources: `[packages/trueforge-core/src/core/runtime/AgentDefinition.ts:6-15]()`, `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:61-65]()`

---

