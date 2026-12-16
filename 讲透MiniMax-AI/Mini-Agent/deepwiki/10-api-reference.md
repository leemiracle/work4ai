<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Mini-Agent · page 10 API Reference · fetched 2026-12-14 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mini_agent/agent.py](mini_agent/agent.py)
- [mini_agent/schema/__init__.py](mini_agent/schema/__init__.py)
- [mini_agent/schema/schema.py](mini_agent/schema/schema.py)

</details>



This section provides technical reference documentation for Mini Agent's core classes, interfaces, and functions. It covers the public API surfaces that developers interact with when using or extending Mini Agent.

This page provides an overview of the API structure and relationships between major components. For detailed documentation of specific classes:
- [Agent Class](#10.1) — Complete API reference for the Agent orchestrator, including `run()`, `add_user_message()`, and summarization logic.
- [LLM Client Classes](#10.2) — LLM provider interfaces and implementations for Anthropic and OpenAI.
- [Schema Classes](#10.3) — Data models for `Message`, `LLMResponse`, and `ToolCall` using Pydantic.
- [Tool Base Classes](#10.4) — Abstract `Tool` interface and `ToolResult` structures.
- [Utility Functions](#10.5) — Helper functions for terminal formatting and session logging.

For information about using these APIs in practice, see [User Guide](#3) and [Development Guide](#9).

---

## Core API Architecture

The Mini Agent API is organized around five primary layers that work together to enable agent execution:

**System-to-Code Entity Map**
```mermaid
graph TB
    subgraph "Public Interfaces [mini_agent/]"
        Agent["Agent<br/>(agent.py)"]
        LLMClient["LLMClient<br/>(llm/__init__.py)"]
    end
    
    subgraph "Schema Layer [mini_agent/schema/]"
        Message["Message"]
        LLMResponse["LLMResponse"]
        ToolCall["ToolCall"]
        TokenUsage["TokenUsage"]
    end
    
    subgraph "LLM Layer [mini_agent/llm/]"
        LLMClientBase["LLMClientBase<br/>(base.py)"]
        AnthropicClient["AnthropicClient"]
        OpenAIClient["OpenAIClient"]
    end
    
    subgraph "Tool Layer [mini_agent/tools/]"
        Tool["Tool<br/>(base.py)"]
        ToolResult["ToolResult"]
        FileTools["FileTools"]
        BashTool["BashTool"]
    end
    
    subgraph "Supporting Systems"
        AgentLogger["AgentLogger<br/>(logger.py)"]
        RetryLogic["@async_retry<br/>(llm/retry.py)"]
    end
    
    Agent --> Message
    Agent --> LLMClient
    Agent --> Tool
    Agent --> AgentLogger
    
    LLMClient --> LLMResponse
    LLMClient --> ToolCall
    
    AnthropicClient -.implements.-> LLMClientBase
    OpenAIClient -.implements.-> LLMClientBase
    
    Tool --> ToolResult
    
    LLMResponse --> ToolCall
    LLMResponse --> TokenUsage
    Message --> ToolCall
```

**Sources:** [mini_agent/agent.py:45-84](), [mini_agent/schema/schema.py:7-56](), [mini_agent/schema/__init__.py:1-19]()

---

## Agent API

The `Agent` class is the primary interface for creating and executing agent instances. It orchestrates the interaction between LLM clients, tools, and message history.

### Constructor Signature

```python
Agent(
    llm_client: LLMClient,
    system_prompt: str,
    tools: list[Tool],
    max_steps: int = 50,
    workspace_dir: str = "./workspace",
    token_limit: int = 80000
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `llm_client` | `LLMClient` | LLM provider client instance [mini_agent/agent.py:50]() |
| `system_prompt` | `str` | System prompt defining agent behavior [mini_agent/agent.py:51]() |
| `tools` | `list[Tool]` | Available tools for agent execution [mini_agent/agent.py:52]() |
| `max_steps` | `int` | Maximum execution steps before termination [mini_agent/agent.py:53]() |
| `workspace_dir` | `str` | Working directory for file operations [mini_agent/agent.py:54]() |
| `token_limit` | `int` | Token threshold for triggering summarization [mini_agent/agent.py:55]() |

### Key Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `add_user_message` | `(content: str) -> None` | Add user message to history [mini_agent/agent.py:86-88]() |
| `run` | `async (cancel_event: Optional[asyncio.Event]) -> str` | Execute agent loop until completion |
| `_estimate_tokens` | `() -> int` | Calculate token count using `tiktoken` [mini_agent/agent.py:123-158]() |
| `_cleanup_incomplete_messages` | `() -> None` | Remove partial messages after cancellation [mini_agent/agent.py:100-121]() |

**Sources:** [mini_agent/agent.py:45-158]()

---

## Schema API

Schema classes define the data structures for inter-component communication using Pydantic models for type safety.

**Natural Language to Code Entity Mapping**
```mermaid
classDiagram
    class Message {
        +str role
        +str|list content
        +str|None thinking
        +list[ToolCall]|None tool_calls
    }
    note for Message "Found in mini_agent/schema/schema.py:29"

    class LLMResponse {
        +str content
        +str|None thinking
        +list[ToolCall]|None tool_calls
        +TokenUsage|None usage
    }
    note for LLMResponse "Found in mini_agent/schema/schema.py:48"

    class ToolCall {
        +str id
        +FunctionCall function
    }
    note for ToolCall "Found in mini_agent/schema/schema.py:21"

    class TokenUsage {
        +int prompt_tokens
        +int completion_tokens
        +int total_tokens
    }
    note for TokenUsage "Found in mini_agent/schema/schema.py:40"
    
    LLMResponse --> ToolCall
    LLMResponse --> TokenUsage
    Message --> ToolCall
```

### Message Schema

The `Message` class represents a single message in the conversation history [mini_agent/schema/schema.py:29-38]().

| Field | Type | Description |
|-------|------|-------------|
| `role` | `str` | Message role: `"system"`, `"user"`, `"assistant"`, or `"tool"` |
| `content` | `str \| list[dict]` | Message content (text or structured blocks) |
| `thinking` | `str \| None` | Extended thinking content for reasoning models |
| `tool_calls` | `list[ToolCall] \| None` | Tool invocations (assistant messages only) |

**Sources:** [mini_agent/schema/schema.py:1-56](), [mini_agent/schema/__init__.py:1-19]()

---

## LLM Client API

The LLM client layer provides a unified interface for interacting with different LLM providers. All implementations follow the abstract `LLMClientBase` interface.

### LLMClient Interface

The client provides a `generate` method to interact with models:

```python
async def generate(
    messages: list[Message],
    tools: list[Tool] | None = None,
    **kwargs
) -> LLMResponse
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `messages` | `list[Message]` | Conversation history |
| `tools` | `list[Tool] \| None` | Available tools for function calling |

**Returns:** `LLMResponse` object containing model output, tool calls, and usage statistics [mini_agent/schema/schema.py:48-56]().

**Sources:** [mini_agent/agent.py:11](), [mini_agent/schema/schema.py:48-56]()

---

## Tool API

The Tool system provides an extensible interface for adding capabilities to the agent. All tools implement the abstract `Tool` base class.

### Tool Base Class

Every tool must implement these members:

| Member | Type | Description |
|--------|------|-------------|
| `name` | `str` | Unique tool identifier [mini_agent/tools/base.py]() |
| `execute` | `async (**kwargs) -> ToolResult` | Tool execution logic |
| `to_schema` | `() -> dict` | Convert to LLM-compatible JSON schema |

### ToolResult Schema

The `ToolResult` class represents the outcome of tool execution:

| Field | Type | Description |
|-------|------|-------------|
| `success` | `bool` | Whether execution succeeded |
| `content` | `str` | Result content (on success) |
| `error` | `str` | Error message (on failure) |

**Sources:** [mini_agent/agent.py:14](), [mini_agent/tools/base.py]()

---

## Agent Execution Lifecycle

The following diagram shows the complete execution lifecycle, mapping high-level steps to specific method calls:

```mermaid
graph TD
    Init["Agent.__init__()<br/>(agent.py:48)"] --> AddMsg["add_user_message()<br/>(agent.py:86)"]
    AddMsg --> Run["run()<br/>(agent.py:321)"]
    
    Run --> Loop{step < max_steps}
    
    Loop -->|Yes| CheckCancel["_check_cancelled()<br/>(agent.py:90)"]
    CheckCancel -->|Cancelled| Cleanup["_cleanup_incomplete_messages()<br/>(agent.py:100)"]
    CheckCancel -->|Continue| Summarize["_summarize_messages()<br/>(agent.py:180)"]
    
    Summarize --> CallLLM["llm.generate()"]
    
    CallLLM --> AppendMsg["messages.append()"]
    
    AppendMsg --> HasTools{response.tool_calls?}
    
    HasTools -->|Yes| ExecTools["tool.execute()"]
    ExecTools --> AppendToolMsg["messages.append()"]
    AppendToolMsg --> IncStep["step += 1"]
    IncStep --> Loop
    
    HasTools -->|No| ReturnContent["return response.content"]
```

### Key Execution Methods

| Method | Purpose |
|--------|---------|
| `run` | Main execution loop orchestrating steps [mini_agent/agent.py:321]() |
| `_check_cancelled` | Check for external cancellation signal [mini_agent/agent.py:90-98]() |
| `_estimate_tokens` | Calculate token usage with `tiktoken` [mini_agent/agent.py:123-158]() |
| `_summarize_messages` | Orchestrate summarization when tokens exceed `token_limit` [mini_agent/agent.py:180]() |

**Sources:** [mini_agent/agent.py:45-519]()

---

For detailed API documentation of specific classes, see the following subsections:
- [Agent Class](#10.1) — Complete method signatures and internal logic.
- [LLM Client Classes](#10.2) — Provider-specific implementations.
- [Schema Classes](#10.3) — Data model field definitions.
- [Tool Base Classes](#10.4) — Tool interface and implementation guide.
- [Utility Functions](#10.5) — Helper functions and terminal utilities.

---

