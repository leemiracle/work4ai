<!-- source: DeepWiki mcp.deepwiki.com · repo sigpanic/goink · page 3 AI Agent System · fetched 2026-11-12 -->

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/chat.go
- frontend/src/components/chat/ChatPanel.tsx
- frontend/src/components/chat/ContextRing.tsx
- frontend/src/components/chat/types.ts
- internal/agent/DESIGN.md
- internal/agent/agent.go
- internal/agent/events.go
- internal/agent/tokens.go

</details>



The AI Agent System in Goink is a ReAct-based orchestration engine designed for long-form creative writing. It manages the interaction between Large Language Models (LLMs), structured novel data, and a suite of specialized tools. The system supports multi-agent collaboration, streaming events to the frontend, and proactive context management to maintain performance within LLM token limits.

### System Overview Diagram

The following diagram illustrates the relationship between the natural language interaction layer and the core code entities that drive the agent loop.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Input (ChatPanel)"]
        AIResponse["Streaming Response (Thinking/Content)"]
        ToolFeedback["Tool Execution Feedback"]
    end

    subgraph "Code Entity Space (internal/agent)"
        AgentLoop["Agent.Run() [internal/agent/agent.go]"]
        Registry["mcp_tools.Registry [internal/mcp_tools/registry.go]"]
        SessionStore["session.Store [internal/session/store.go]"]
        LLMClient["llm.Client [internal/llm/client.go]"]
        
        subgraph "Agent Configuration"
            Identity["agentcfg.AgentIdentity"]
            Allowlist["agentcfg.Allowlist"]
        end
    end

    UserPrompt -->|"App.Chat()"| AgentLoop
    AgentLoop -->|"Streaming Request"| LLMClient
    LLMClient -->|"EventContent / EventThinking"| AIResponse
    AgentLoop -->|"Tool Call"| Registry
    Registry -->|"ToolResult"| ToolFeedback
    ToolFeedback -->|"Append to Messages"| AgentLoop
    AgentLoop -->|"Persist Turn"| SessionStore
    Identity -.-> AgentLoop
    Allowlist -.-> AgentLoop
```
**Sources:** [internal/agent/agent.go:28-39](), [app/chat.go:41-172](), [internal/agent/DESIGN.md:11-27]()

---

## Core Components

### 3.1 Agent Loop & Execution
The `Agent.Run` method is the heart of the system. It implements a ReAct (Reasoning and Acting) loop that continues until the LLM provides a final response or hits the `MaxTurns` limit (default 100). The loop handles:
*   **Streaming:** Real-time push of `EventThinking` and `EventContent` to the frontend via Wails events.
*   **Tool Lifecycle:** Transitioning through `PhaseSelected`, `PhaseExecuting`, and `PhaseCompleted`.
*   **Error Recovery:** Automatic retries for transient LLM errors and stuck-loop detection.
*   **Sub-Agents:** The ability for the Main Agent to delegate tasks to specialized agents (e.g., `ReviewAgent`) via the `run_subagent` tool.

For details, see [Agent Loop & Execution](#3.1).
**Sources:** [internal/agent/agent.go:152-213](), [internal/agent/events.go:5-17](), [internal/agent/DESIGN.md:180-205]()

### 3.2 Agent Configuration & System Prompts
Agents are defined by their identity and tool access. The system distinguishes between `MainAgent`, `ReviewAgent`, and `MemoryAgent`. 
*   **System Prompts:** Constructed from static identity templates and dynamic "System 2" context, which includes a snapshot of the novel's current state (e.g., character profiles, recent plot points).
*   **Tool Allowlists:** Each agent type is restricted to a subset of tools to prevent hallucination or unauthorized state modification.

For details, see [Agent Configuration & System Prompts](#3.2).
**Sources:** [internal/agent/agent.go:93-106](), [app/chat.go:101-108](), [internal/agent/DESIGN.md:81-87]()

### 3.3 MCP Tools Registry
Goink uses a Model Context Protocol (MCP) inspired registry to manage tools. Tools are grouped into categories such as `novel`, `character`, `timeline`, and `web`.
*   **Schema Generation:** The registry automatically generates OpenAI-compatible JSON schemas for tool definitions.
*   **Execution:** Tools have access to the database and file system, with sensitive operations requiring manual approval.

For details, see [MCP Tools Registry](#3.3).
**Sources:** [internal/agent/agent.go:169-170](), [internal/agent/DESIGN.md:91-110]()

### 3.4 Context Compression & Session Management
To handle the massive context of a novel, the agent tracks token usage per role (`system`, `user`, `assistant`, `tool`).
*   **Automatic Trigger:** When usage exceeds 80% of the model's context window, the agent triggers a compression cycle.
*   **Session Versioning:** Conversations are versioned. Compression creates a new version with a summarized history, keeping the message list lean for the LLM while preserving the full audit log in the database.

For details, see [Context Compression & Session Management](#3.4).
**Sources:** [internal/agent/agent.go:201-213](), [internal/agent/tokens.go:15-27](), [internal/agent/tokens.go:65-80]()

### 3.5 Approval Workflow
Sensitive tools (like those that modify chapter content) are routed through an `Approver` interface.
*   **Manual Mode:** The agent loop pauses, emits a `PhaseAwaitingApproval` event, and waits for a frontend signal.
*   **Auto Mode:** Bypasses the wait if the user has enabled automatic edits in settings.

For details, see [Approval Workflow](#3.5).
**Sources:** [internal/agent/agent.go:34](), [frontend/src/components/chat/ChatPanel.tsx:47-58](), [internal/agent/events.go:29]()

---

## Event Data Flow

The frontend `ChatPanel` listens for `AgentEvent` payloads emitted during the `Agent.Run` loop. These events are sequenced to ensure correct ordering in the UI.

### Event Mapping Diagram

```mermaid
sequenceDiagram
    participant Agent as Agent Loop (Go)
    participant Wails as Wails Event Bus
    participant UI as ChatPanel (React)

    Agent->>Wails: EventsEmit("agent:turn_id", EventThinking)
    Wails->>UI: on("agent:turn_id")
    UI->>UI: Update ThinkingBlock

    Agent->>Wails: EventsEmit("agent:turn_id", EventToolCall {Phase: "executing"})
    Wails->>UI: on("agent:turn_id")
    UI->>UI: Render ToolCallCard (Loading)

    Agent->>Wails: EventsEmit("agent:turn_id", EventToolCall {Phase: "completed"})
    Wails->>UI: on("agent:turn_id")
    UI->>UI: Update ToolCallCard (Success)

    Agent->>Wails: EventsEmit("agent:turn_id", EventUsage)
    Wails->>UI: on("agent:turn_id")
    UI->>UI: Update ContextRing (%)
```
**Sources:** [internal/agent/events.go:21-44](), [frontend/src/components/chat/ChatPanel.tsx:129-133](), [frontend/src/components/chat/types.ts:4-13]()

### Event Types Summary
| Event Type | Code Symbol | Description |
| :--- | :--- | :--- |
| **Thinking** | `EventThinking` | Raw reasoning text (e.g., DeepSeek R1). |
| **Content** | `EventContent` | Standard assistant response chunks. |
| **Tool Call** | `EventToolCall` | Updates on tool selection, execution, or failure. |
| **Usage** | `EventUsage` | Token counts and context window percentage. |
| **Compression** | `EventCompression` | Notification that context is being summarized. |
| **Retry** | `EventRetrying` | Notification of a transient failure and backoff status. |

**Sources:** [internal/agent/events.go:8-17](), [frontend/src/components/chat/types.ts:4-13]()

---

