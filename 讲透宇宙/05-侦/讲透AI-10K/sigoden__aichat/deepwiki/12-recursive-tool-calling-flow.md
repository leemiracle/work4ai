<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 12 Recursive Tool Calling Flow · fetched 2026-11-19 -->

# Recursive Tool Calling Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/common.rs](src/client/common.rs)
- [src/repl/mod.rs](src/repl/mod.rs)

</details>



## Purpose and Scope

This document explains the recursive mechanism that enables multi-turn tool interactions in aichat. When an LLM response includes tool calls (function invocations), the system automatically evaluates them, merges the results back into the conversation context, and recursively calls the LLM again until no more tools are invoked. This enables agents to perform complex multi-step tasks that require iterative tool usage.

For information about tool/function declarations and execution, see [Function Calling and Tool Execution](#8.4). For details on the agent system that orchestrates tools, see [AI Agents](#8). For the input processing pipeline that prepares messages, see [Input Processing Pipeline](#6).

## High-Level Recursive Flow

The recursive tool calling flow is implemented in the `ask` function at [src/repl/mod.rs:719-759](). This function is marked with `#[async_recursion::async_recursion]` to enable asynchronous recursion, allowing the system to handle an arbitrary depth of tool invocations.

```mermaid
graph TB
    Start["User Input"] --> Ask["ask() function"]
    Ask --> UseEmbed{"use_embeddings<br/>enabled?"}
    UseEmbed -->|Yes| RAG["RAG Search"]
    UseEmbed -->|No| CreateClient["input.create_client()"]
    RAG --> CreateClient
    
    CreateClient --> StreamCheck{"input.stream()?"}
    StreamCheck -->|Yes| StreamAPI["call_chat_completions_streaming()"]
    StreamCheck -->|No| NonStreamAPI["call_chat_completions()"]
    
    StreamAPI --> Output["(output, tool_results)"]
    NonStreamAPI --> Output
    
    Output --> AfterChat["config.after_chat_completion()"]
    AfterChat --> ToolCheck{"tool_results.is_empty()?"}
    
    ToolCheck -->|Yes| Done["Session auto-naming<br/>Session compression<br/>Return Ok(())"]
    ToolCheck -->|No| Merge["input.merge_tool_results(output, tool_results)"]
    
    Merge --> Recurse["ask() - Recursive Call"]
    Recurse --> UseEmbed
    
    Done --> End["Complete"]
    
    style Ask fill:#f9f9f9
    style Recurse fill:#f9f9f9
    style ToolCheck fill:#fff4e6
```

**Sources:** [src/repl/mod.rs:719-759]()

## The `ask` Function Entry Point

The `ask` function serves as the main orchestrator for the recursive tool calling flow. It is invoked from multiple locations within the REPL command handler:

| Invocation Context | Location | Purpose |
|-------------------|----------|---------|
| Natural language input | [src/repl/mod.rs:708]() | User types text instead of a command |
| `.role` temporary switch | [src/repl/mod.rs:429]() | Apply role and send text |
| `.starter` command | [src/repl/mod.rs:495]() | Use agent conversation starter |
| `.file` command | [src/repl/mod.rs:603]() | Process files/URLs with query |
| `.continue` command | [src/repl/mod.rs:631]() | Continue previous response |
| `.regenerate` command | [src/repl/mod.rs:645]() | Regenerate last response |

**Function signature:**
```rust
async fn ask(
    config: &GlobalConfig,
    abort_signal: AbortSignal,
    mut input: Input,
    with_embeddings: bool,
) -> Result<()>
```

**Sources:** [src/repl/mod.rs:719-759]()

## Detailed Recursive Flow

### Initial Request Processing

```mermaid
sequenceDiagram
    participant U as "User/REPL"
    participant A as "ask()"
    participant I as "Input"
    participant RAG as "RAG System"
    participant C as "Client"
    
    U->>A: ask(config, abort_signal, input, with_embeddings=true)
    
    alt input.is_empty()
        A->>U: Return Ok(())
    end
    
    alt with_embeddings
        A->>I: use_embeddings(abort_signal)
        I->>RAG: Search for relevant documents
        RAG-->>I: Patched input with context
    end
    
    A->>A: Wait if session compression in progress
    
    A->>I: create_client()
    I-->>A: client
    
    A->>C: config.before_chat_completion(&input)
    Note over C: Record messages, update state
    
    alt input.stream()
        A->>C: call_chat_completions_streaming()
    else
        A->>C: call_chat_completions()
    end
    
    C-->>A: (output, tool_results)
```

**Sources:** [src/repl/mod.rs:726-742]()

### Tool Call Evaluation and Recursion

When the LLM response includes tool calls, the system evaluates them and recursively invokes the LLM with the results:

```mermaid
sequenceDiagram
    participant A as "ask()"
    participant Config as "GlobalConfig"
    participant CC as "call_chat_completions*"
    participant SH as "SseHandler"
    participant E as "eval_tool_calls()"
    participant LLM as "run_llm_function()"
    participant I as "Input"
    
    A->>CC: Request completion
    CC->>SH: chat_completions_streaming()
    SH-->>CC: ChatCompletionsOutput<br/>{text, tool_calls, ...}
    
    CC->>E: eval_tool_calls(config, tool_calls)
    
    loop For each ToolCall
        E->>LLM: Execute external command
        LLM-->>E: ToolResult
    end
    
    E-->>CC: Vec<ToolResult>
    CC-->>A: (output, tool_results)
    
    A->>Config: after_chat_completion(&input, &output, &tool_results)
    
    alt tool_results.is_empty()
        A->>Config: maybe_autoname_session()
        A->>Config: maybe_compress_session()
        A-->>A: Return Ok(())
    else tool_results not empty
        A->>I: merge_tool_results(output, tool_results)
        I-->>A: merged_input
        A->>A: ask(config, abort_signal, merged_input, with_embeddings=false)
        Note over A: Recursive call with embeddings disabled
    end
```

**Sources:** [src/repl/mod.rs:738-758](), [src/client/common.rs:406-475]()

## Key Components and Data Structures

### ChatCompletionsOutput

The `ChatCompletionsOutput` struct returned by the client contains both text and tool calls:

```rust
pub struct ChatCompletionsOutput {
    pub text: String,
    pub tool_calls: Vec<ToolCall>,
    pub id: Option<String>,
    pub input_tokens: Option<u64>,
    pub output_tokens: Option<u64>,
}
```

**Sources:** [src/client/common.rs:289-305]()

### Return Types

Both streaming and non-streaming chat completion functions return the same type:

| Function | Location | Return Type |
|----------|----------|-------------|
| `call_chat_completions` | [src/client/common.rs:406]() | `Result<(String, Vec<ToolResult>)>` |
| `call_chat_completions_streaming` | [src/client/common.rs:441]() | `Result<(String, Vec<ToolResult>)>` |

The tuple contains:
1. **String**: The text content of the LLM response
2. **Vec<ToolResult>**: Tool invocation results from `eval_tool_calls`

**Sources:** [src/client/common.rs:406-475]()

### Tool Call Evaluation Flow

```mermaid
graph LR
    Output["ChatCompletionsOutput<br/>{text, tool_calls}"] --> Extract["Extract tool_calls"]
    Extract --> Eval["eval_tool_calls()"]
    
    Eval --> Loop["For each ToolCall"]
    Loop --> Check{"Is valid<br/>function?"}
    Check -->|Yes| Execute["run_llm_function()"]
    Check -->|No| Error["ToolResult::error"]
    
    Execute --> Success["ToolResult::success"]
    Execute --> Failure["ToolResult::error"]
    
    Success --> Collect["Vec<ToolResult>"]
    Error --> Collect
    Failure --> Collect
    
    Collect --> Return["Return to ask()"]
    
    style Eval fill:#f9f9f9
    style Execute fill:#f9f9f9
```

**Sources:** [src/client/common.rs:435](), [src/client/common.rs:466]()

## Message Merging and Context Propagation

### The merge_tool_results Method

After tool execution, the `Input::merge_tool_results` method creates a new `Input` object that includes:

1. **Previous assistant message** with the original text and tool calls
2. **Tool result messages** for each executed function

This merged input becomes the context for the recursive call, allowing the LLM to see both:
- What tools it requested
- What results those tools produced

```mermaid
graph TB
    subgraph "Before Merge"
        OrigInput["Original Input<br/>User: 'What's the weather?'"]
        LLMOutput["LLM Output<br/>Text: 'Let me check'<br/>ToolCalls: [get_weather]"]
        ToolResults["Tool Results<br/>[{name: get_weather, result: '72°F'}]"]
    end
    
    subgraph "After Merge"
        NewInput["Merged Input"]
        Msgs["Messages:<br/>1. User: 'What's the weather?'<br/>2. Assistant: 'Let me check' + tool_calls<br/>3. Tool: get_weather result = '72°F'"]
    end
    
    OrigInput --> Merge["input.merge_tool_results(output, tool_results)"]
    LLMOutput --> Merge
    ToolResults --> Merge
    
    Merge --> NewInput
    NewInput --> Msgs
    
    Msgs --> RecursiveAsk["ask() - Recursive Call"]
    RecursiveAsk --> LLM2["LLM sees complete context<br/>Can now synthesize final answer"]
    
    style Merge fill:#f9f9f9
    style RecursiveAsk fill:#f9f9f9
```

**Sources:** [src/repl/mod.rs:750]()

### Embeddings Flag on Recursion

Notice that the recursive call to `ask` passes `with_embeddings=false`:

```rust
ask(
    config,
    abort_signal,
    input.merge_tool_results(output, tool_results),
    false,  // <-- Embeddings disabled on recursion
)
```

This prevents RAG search from running again during tool result processing, as the relevant context was already retrieved in the initial call.

**Sources:** [src/repl/mod.rs:747-753]()

## Termination Conditions

The recursive loop terminates when any of these conditions are met:

### 1. Empty Tool Results

```rust
if !tool_results.is_empty() {
    ask(config, abort_signal, input.merge_tool_results(output, tool_results), false).await
} else {
    Config::maybe_autoname_session(config.clone());
    Config::maybe_compress_session(config.clone());
    Ok(())
}
```

When `tool_results` is empty, the LLM has provided a final response without requesting additional tool calls. The system then performs session maintenance and returns successfully.

**Sources:** [src/repl/mod.rs:746-758]()

### 2. Abort Signal

At multiple points in the flow, the `abort_signal` is checked:

| Check Location | Purpose |
|----------------|---------|
| [src/repl/mod.rs:229]() | REPL loop checks for Ctrl+D |
| [src/repl/mod.rs:249]() | REPL loop handles Ctrl+C |
| [src/client/common.rs:101]() | Streaming checks abort during generation |
| [src/client/common.rs:454]() | After rendering, check if aborted |

When aborted, the system short-circuits and returns an error.

**Sources:** [src/repl/mod.rs:229-256](), [src/client/common.rs:87-105](), [src/client/common.rs:454-456]()

### 3. Error Conditions

The recursion terminates immediately if any error occurs during:
- Client creation
- API call
- Tool evaluation
- Session state management

Errors propagate up through the `Result<()>` return type.

**Sources:** [src/repl/mod.rs:719-759]()

## Session State Management

### Before and After Chat Completion

The `GlobalConfig` provides hooks that execute around the chat completion:

```rust
config.write().before_chat_completion(&input)?;
// ... API call ...
config.write().after_chat_completion(&input, &output, &tool_results)?;
```

These hooks manage:
- Message history recording
- Token counting
- Session state updates
- Last message tracking for `.continue` and `.regenerate`

**Sources:** [src/repl/mod.rs:737](), [src/repl/mod.rs:743-745]()

### Session Compression Check

Before each iteration, the system waits if session compression is in progress:

```rust
while config.read().is_compressing_session() {
    tokio::time::sleep(std::time::Duration::from_millis(100)).await;
}
```

This prevents concurrent modification of session messages during compression operations.

**Sources:** [src/repl/mod.rs:732-734]()

## Example Multi-Turn Tool Calling Scenario

```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "ask()"
    participant L as "LLM"
    participant T as "Tools"
    
    U->>A: "Calculate sqrt(16) + sqrt(25)"
    
    rect rgb(240, 240, 240)
        note right of A: Iteration 1
        A->>L: User query
        L-->>A: "I'll calculate these"<br/>ToolCalls: [calc(sqrt(16)), calc(sqrt(25))]
        A->>T: Execute calc(sqrt(16))
        T-->>A: ToolResult: "4"
        A->>T: Execute calc(sqrt(25))
        T-->>A: ToolResult: "5"
    end
    
    rect rgb(240, 240, 240)
        note right of A: Iteration 2 (Recursive)
        A->>A: merge_tool_results()
        A->>L: Previous context + tool results
        L-->>A: "4 + 5 = 9"<br/>ToolCalls: []
    end
    
    rect rgb(240, 240, 240)
        note right of A: Termination
        A->>U: "The answer is 9"
    end
```

In this scenario:
1. **First call**: LLM decides to use tools and returns tool calls
2. **Tool execution**: Both `calc` invocations are executed
3. **Recursive call**: Results are merged, `ask` is called again
4. **Second call**: LLM synthesizes final answer, no tools needed
5. **Termination**: Empty tool results trigger exit condition

**Sources:** [src/repl/mod.rs:719-759]()

## Streaming vs Non-Streaming Behavior

Both streaming and non-streaming paths support recursive tool calling:

| Mode | Function | Tool Call Extraction |
|------|----------|---------------------|
| Streaming | `call_chat_completions_streaming` | `handler.take()` returns accumulated tool_calls |
| Non-streaming | `call_chat_completions` | `ChatCompletionsOutput.tool_calls` directly available |

The recursive flow is identical for both modes, with the only difference being how the initial response is generated and rendered.

**Sources:** [src/repl/mod.rs:738-742](), [src/client/common.rs:406-475]()

## Integration with Other Systems

### With RAG System

RAG integration occurs only on the initial call:
- `with_embeddings=true` on first call enables RAG search
- `with_embeddings=false` on recursive calls skips RAG
- This prevents redundant document searches during tool result processing

**Sources:** [src/repl/mod.rs:729-731]()

### With Agent System

Agents define available functions through their configuration:
- Agent's `use_tools` setting enables/disables tool calling
- Agent's function declarations are passed to the LLM
- The recursive flow handles agent tool calls identically to standalone function calls

For more details, see [Function Calling and Tool Execution](#8.4).

**Sources:** [src/repl/mod.rs:719-759]()

### With Session System

Session management is integrated at termination:
- `Config::maybe_autoname_session()` runs after successful completion
- `Config::maybe_compress_session()` runs if token threshold exceeded
- These operations only execute when recursion terminates (no more tool calls)

For session details, see [Session Management](#3.4).

**Sources:** [src/repl/mod.rs:755-756]()

---

