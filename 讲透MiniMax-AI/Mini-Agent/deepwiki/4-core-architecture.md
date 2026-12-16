<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Mini-Agent · page 4 Core Architecture · fetched 2026-12-14 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/agent.py](mini_agent/agent.py)
- [mini_agent/schema/__init__.py](mini_agent/schema/__init__.py)
- [mini_agent/schema/schema.py](mini_agent/schema/schema.py)

</details>



## Purpose and Scope

This page provides a deep dive into Mini Agent's internal architecture and core design patterns. It explains how the `Agent` class ([mini_agent/agent.py:45]()) orchestrates the interaction between LLM clients, tools, and message history to execute autonomous tasks.

For specific implementation details, see:
- Agent execution loop mechanics: [Agent Execution Loop](#4.1)
- Message structure and conversation flow: [Message System](#4.2)
- Token management and summarization: [Context Management](#4.3)

For tool system architecture, see [Tool System](#5). For LLM provider integration, see [LLM Integration](#6).

## Architectural Overview

Mini Agent follows a **single-agent orchestration pattern** where one `Agent` instance coordinates all interactions between the user, LLM, and tools. The architecture is designed around:

1. **Stateful Execution**: The agent maintains conversation history and state across multiple turns.
2. **Synchronous Orchestration**: The agent synchronously coordinates async operations (LLM calls, tool execution) within an async loop.
3. **Tool-Based Extension**: All capabilities beyond text generation are exposed as tools.
4. **Message-Centric Design**: All interactions are represented as structured `Message` objects ([mini_agent/schema/schema.py:29]()).

**Core Component Diagram**

```mermaid
graph TB
    Agent["Agent<br/>(mini_agent/agent.py:Agent)"]
    LLMClient["LLMClient<br/>(mini_agent/llm/llm_client.py:LLMClient)"]
    Messages["messages: list[Message]<br/>(mini_agent/schema/schema.py:Message)"]
    Tools["tools: dict[str, Tool]<br/>(mini_agent/tools/base.py:Tool)"]
    Logger["AgentLogger<br/>(mini_agent/logger.py:AgentLogger)"]
    Config["Config<br/>(mini_agent/config.py:Config)"]
    
    Agent -->|"calls generate()"| LLMClient
    Agent -->|"maintains"| Messages
    Agent -->|"executes"| Tools
    Agent -->|"logs to"| Logger
    Config -->|"configures"| Agent
    Config -->|"configures"| LLMClient
    
    Messages -->|"passed to"| LLMClient
    Tools -->|"schemas passed to"| LLMClient
    LLMClient -->|"returns LLMResponse"| Agent
    Tools -->|"return ToolResult"| Agent
```

**Sources:** [mini_agent/agent.py:45-524](), [mini_agent/schema/schema.py:29-56](), [mini_agent/tools/base.py:11-30]()

## The Agent Class

The `Agent` class ([mini_agent/agent.py:45]()) serves as the central orchestrator. It is initialized with all dependencies and manages the complete lifecycle of task execution.

### Initialization Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `llm_client` | `LLMClient` | Interface to LLM provider | Required |
| `system_prompt` | `str` | Agent behavior definition | Required |
| `tools` | `list[Tool]` | Available tool instances | Required |
| `max_steps` | `int` | Maximum execution steps | `50` |
| `workspace_dir` | `str` | File system workspace root | `"./workspace"` |
| `token_limit` | `int` | Context limit before summarization | `80000` |

**Sources:** [mini_agent/agent.py:48-56]()

### Core Attributes

The agent maintains the following state:

```python
# From mini_agent/agent.py:57-84
self.llm: LLMClient                    # LLM client instance
self.tools: dict[str, Tool]            # Tool registry (name -> Tool)
self.max_steps: int                    # Step limit
self.token_limit: int                  # Context limit
self.workspace_dir: Path               # Workspace directory
self.system_prompt: str                # Enhanced system prompt
self.messages: list[Message]           # Message history
self.logger: AgentLogger               # Request/response logger
self.cancel_event: Optional[asyncio.Event]  # Cancellation signal
self.api_total_tokens: int             # Token usage tracking
```

The `tools` dictionary provides O(1) lookup by tool name during execution. The `messages` list maintains the complete conversation history, including system prompt, user messages, assistant responses, and tool results.

**Sources:** [mini_agent/agent.py:57-84]()

## Orchestration Flow

The agent implements a **synchronous orchestration of asynchronous operations** pattern. The main `run()` method is async and coordinates multiple async operations in a sequential flow.

**Agent Orchestration Pattern**

```mermaid
sequenceDiagram
    participant User
    participant Agent["Agent.run()"]
    participant Summarize["_summarize_messages()"]
    participant LLM["LLMClient.generate()"]
    participant Tool["Tool.execute()"]
    participant Logger["AgentLogger"]
    
    User->>Agent: "add_user_message()"
    User->>Agent: "run()"
    
    loop "step < max_steps"
        Agent->>Agent: "_check_cancelled()"
        Agent->>Summarize: "await _summarize_messages()"
        Summarize-->>Agent: "messages condensed"
        
        Agent->>Logger: "log_request()"
        Agent->>LLM: "await generate(messages, tools)"
        LLM-->>Agent: "LLMResponse"
        Agent->>Logger: "log_response()"
        
        Agent->>Agent: "append assistant message"
        
        alt "no tool_calls"
            Agent-->>User: "return response.content"
        else "has tool_calls"
            loop "for each tool_call"
                Agent->>Agent: "_check_cancelled()"
                Agent->>Tool: "await tool.execute(**args)"
                Tool-->>Agent: "ToolResult"
                Agent->>Logger: "log_tool_result()"
                Agent->>Agent: "append tool message"
            end
        end
    end
    
    Agent-->>User: "return error (max steps)"
```

**Sources:** [mini_agent/agent.py:321-519]()

### Key Orchestration Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `run(cancel_event)` | Main execution loop | `str` (final response or error) |
| `add_user_message(content)` | Add user message to history | `None` |
| `_check_cancelled()` | Check for cancellation signal | `bool` |
| `_summarize_messages()` | Condense history when limit exceeded | `None` (async) |
| `_create_summary(messages, round_num)` | Generate summary for message range | `str` (async) |
| `_estimate_tokens()` | Calculate token count with `tiktoken` | `int` |
| `_cleanup_incomplete_messages()` | Remove incomplete messages on cancel | `None` |

**Sources:** [mini_agent/agent.py:86-320]()

## Component Interaction Patterns

### 1. LLM Interaction Pattern

The agent interacts with the LLM through the `LLMClient` abstraction, which handles provider-specific formatting:

```mermaid
graph LR
    Agent["Agent"]
    Messages["messages: list[Message]"]
    Tools["tools: list[Tool]"]
    LLMClient["LLMClient"]
    Response["LLMResponse"]
    
    Agent -->|"1. prepare"| Messages
    Agent -->|"2. prepare"| Tools
    Agent -->|"3. generate(messages, tools)"| LLMClient
    LLMClient -->|"4. returns"| Response
    Agent -->|"5. process"| Response
    
    Response -->|"content"| Agent
    Response -->|"thinking"| Agent
    Response -->|"tool_calls"| Agent
    Response -->|"usage"| Agent
```

The `LLMClient.generate()` method accepts `Message` objects and `Tool` objects directly, performing internal conversion to provider-specific formats (e.g., Anthropic or OpenAI).

**Sources:** [mini_agent/agent.py:366-403](), [mini_agent/llm/llm_client.py:34]()

### 2. Tool Execution Pattern

Tools implement a uniform interface through the `Tool` base class ([mini_agent/tools/base.py:11]()):

```mermaid
graph TB
    Response["LLMResponse.tool_calls"]
    Agent["Agent"]
    ToolRegistry["self.tools: dict[str, Tool]"]
    ToolInstance["Tool instance"]
    Execute["Tool.execute(**args)"]
    ToolResult["ToolResult"]
    ToolMessage["Message(role='tool')"]
    
    Response -->|"iterate"| Agent
    Agent -->|"lookup by name"| ToolRegistry
    ToolRegistry -->|"get Tool"| ToolInstance
    ToolInstance -->|"await execute()"| Execute
    Execute -->|"returns"| ToolResult
    Agent -->|"create"| ToolMessage
    ToolMessage -->|"append to"| Agent
```

Each `ToolResult` ([mini_agent/tools/base.py:24]()) contains:
- `success: bool` - Whether execution succeeded
- `content: str` - Result content (if success)
- `error: str` - Error message (if not success)

**Sources:** [mini_agent/agent.py:430-501](), [mini_agent/tools/base.py:11-30]()

### 3. Message History Management

The agent maintains a chronological list of `Message` objects ([mini_agent/schema/schema.py:29]()) representing the entire conversation:

```mermaid
graph TB
    SystemMsg["Message(role='system')<br/>system_prompt"]
    UserMsg1["Message(role='user')<br/>user request"]
    AssistantMsg1["Message(role='assistant')<br/>content, tool_calls"]
    ToolMsg1["Message(role='tool')<br/>tool_call_id, content"]
    AssistantMsg2["Message(role='assistant')<br/>content"]
    
    SystemMsg --> UserMsg1
    UserMsg1 --> AssistantMsg1
    AssistantMsg1 --> ToolMsg1
    ToolMsg1 --> AssistantMsg2
    
    AssistantMsg2 -.->|"no tool_calls"| End["End of execution"]
```

Message roles:
- `system`: Agent behavior definition (first message only).
- `user`: User requests or summarized execution rounds.
- `assistant`: LLM responses (may include `tool_calls` and `thinking`).
- `tool`: Tool execution results (linked by `tool_call_id`).

**Sources:** [mini_agent/agent.py:76](), [mini_agent/schema/schema.py:29-38]()

## State Management and Lifecycle

### Initialization Flow

```mermaid
graph TB
    Init["Agent.__init__()"]
    Workspace["Create workspace_dir"]
    SystemPrompt["Enhance system_prompt<br/>with workspace info"]
    Messages["Initialize messages list<br/>with system message"]
    Logger["Initialize AgentLogger"]
    Tokens["Initialize token tracking"]
    
    Init --> Workspace
    Workspace --> SystemPrompt
    SystemPrompt --> Messages
    Messages --> Logger
    Logger --> Tokens
```

The agent automatically injects workspace location into the system prompt ([mini_agent/agent.py:68-71]()) so the LLM is aware of the absolute path of its working directory.

**Sources:** [mini_agent/agent.py:48-84]()

### Execution State Transitions

```mermaid
stateDiagram-v2
    [*] --> Initialized: "__init__()"
    Initialized --> Running: "run()"
    Running --> CheckingCancellation: "each step"
    CheckingCancellation --> Summarizing: "not cancelled"
    CheckingCancellation --> Cancelled: "cancel_event.is_set()"
    Summarizing --> CallingLLM: "await _summarize_messages()"
    CallingLLM --> ProcessingResponse: "await llm.generate()"
    ProcessingResponse --> Complete: "no tool_calls"
    ProcessingResponse --> ExecutingTools: "has tool_calls"
    ExecutingTools --> CheckingCancellation: "next step"
    Cancelled --> [*]: "cleanup & return"
    Complete --> [*]: "return content"
    Running --> MaxSteps: "step >= max_steps"
    MaxSteps --> [*]: "return error"
```

**Sources:** [mini_agent/agent.py:321-519]()

## Cancellation Mechanism

The agent supports graceful cancellation through an `asyncio.Event` ([mini_agent/agent.py:63]()) that can be set externally (e.g., by a CLI keyboard interrupt handler or UI action).

**Cancellation Architecture**

```mermaid
graph TB
    CancelEvent["cancel_event: asyncio.Event"]
    CheckPoints["Cancellation Check Points"]
    Cleanup["_cleanup_incomplete_messages()"]
    
    subgraph "Check Points"
        Check1["Start of step"]
        Check2["Before tool execution"]
        Check3["After each tool"]
    end
    
    CancelEvent -->|"is_set()"| Check1
    CancelEvent -->|"is_set()"| Check2
    CancelEvent -->|"is_set()"| Check3
    
    Check1 -->|"if cancelled"| Cleanup
    Check2 -->|"if cancelled"| Cleanup
    Check3 -->|"if cancelled"| Cleanup
    
    Cleanup -->|"remove incomplete messages"| Return["return 'Task cancelled by user.'"]
```

The `_cleanup_incomplete_messages()` method ([mini_agent/agent.py:100-121]()) ensures message consistency by removing the last incomplete `assistant` message and all subsequent `tool` messages from that step.

**Sources:** [mini_agent/agent.py:90-121](), [mini_agent/agent.py:344-349](), [mini_agent/agent.py:423-428](), [mini_agent/agent.py:503-508]()

## Context Management Architecture

The agent implements automatic context management to handle arbitrarily long tasks within the LLM's token limit.

**Token Tracking and Summarization Flow**

```mermaid
graph TB
    Estimate["_estimate_tokens()<br/>using tiktoken"]
    APITokens["api_total_tokens<br/>from LLM response"]
    Check{"estimated > limit<br/>OR api_total_tokens > limit"}
    Summarize["_summarize_messages()"]
    FindUsers["Find all user message indices"]
    CreateSummaries["For each execution round:<br/>call _create_summary()"]
    ReplaceMessages["Replace execution messages<br/>with summary messages"]
    SkipFlag["Set _skip_next_token_check"]
    
    Estimate --> Check
    APITokens --> Check
    Check -->|"Yes"| Summarize
    Check -->|"No"| Continue["Continue execution"]
    Summarize --> FindUsers
    FindUsers --> CreateSummaries
    CreateSummaries --> ReplaceMessages
    ReplaceMessages --> SkipFlag
```

The summarization strategy ([mini_agent/agent.py:180-319]()) condenses execution rounds into concise summaries using the LLM itself, ensuring that the "intent" (user messages) and "behavior" (system prompt) are preserved while detail is pruned.

**Sources:** [mini_agent/agent.py:123-319]()

## Logging and Observability

The agent uses `AgentLogger` ([mini_agent/logger.py]()) to create detailed execution logs for debugging and analysis.

```mermaid
graph LR
    Agent["Agent"]
    Logger["AgentLogger"]
    LogFile["logs/agent_YYYYMMDD_HHMMSS.jsonl"]
    
    Agent -->|"log_request(messages, tools)"| Logger
    Agent -->|"log_response(content, thinking, tool_calls)"| Logger
    Agent -->|"log_tool_result(name, args, result)"| Logger
    
    Logger -->|"writes JSONL"| LogFile
```

**Sources:** [mini_agent/agent.py:79](), [mini_agent/agent.py:337-338](), [mini_agent/agent.py:369](), [mini_agent/agent.py:389-395](), [mini_agent/agent.py:476-483]()

---

