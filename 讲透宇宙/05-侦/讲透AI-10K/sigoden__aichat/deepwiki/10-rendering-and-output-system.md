<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 10 Rendering and Output System · fetched 2026-11-19 -->

# Rendering and Output System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/common.rs](src/client/common.rs)
- [src/render/mod.rs](src/render/mod.rs)
- [src/render/stream.rs](src/render/stream.rs)

</details>



## Purpose and Scope

The Rendering and Output System is responsible for displaying AI-generated responses to the user in real-time. It implements a dual-path architecture that chooses between rich markdown rendering (with syntax highlighting and formatted output) for interactive terminals or simple raw text output for pipes and non-TTY contexts. This system handles streaming responses via an asynchronous producer-consumer pattern using unbounded channels.

For information about how clients generate streaming responses, see [LLM Client System](#7). For details on input processing that precedes rendering, see [Input Processing Pipeline](#6). For REPL-specific interaction handling, see [Interactive REPL Mode](#5.2).

## Architecture Overview

The rendering system sits at the end of the execution pipeline, consuming streaming events from AI provider clients and displaying them to stdout. It makes runtime decisions about rendering mode based on terminal detection and user configuration.

```mermaid
graph TB
    subgraph "Client Layer"
        ClientImpl["Client Implementation<br/>(OpenAI, Gemini, etc.)"]
        SseHandler["SseHandler<br/>Event Producer"]
        ChatStream["chat_completions_streaming"]
    end
    
    subgraph "Channel Communication"
        Channel["UnboundedChannel<br/>mpsc::unbounded_channel()"]
        Tx["Sender (tx)"]
        Rx["Receiver (rx)"]
        
        Channel --> Tx
        Channel --> Rx
    end
    
    subgraph "Rendering Dispatcher"
        RenderStream["render_stream()<br/>src/render/mod.rs:13"]
        TermDetect{"IS_STDOUT_TERMINAL<br/>&&<br/>config.highlight?"}
    end
    
    subgraph "Markdown Path"
        EnableRaw["enable_raw_mode()<br/>crossterm"]
        MarkdownRender["MarkdownRender<br/>src/render/markdown.rs"]
        MarkdownStream["markdown_stream()<br/>src/render/stream.rs:17"]
        TermControl["Terminal Control<br/>cursor, scroll, clear"]
        DisableRaw["disable_raw_mode()"]
        
        EnableRaw --> MarkdownStream
        MarkdownStream --> MarkdownRender
        MarkdownStream --> TermControl
        MarkdownStream --> DisableRaw
    end
    
    subgraph "Raw Path"
        RawStream["raw_stream()<br/>src/render/stream.rs:35"]
        StdoutFlush["print! + stdout.flush()"]
        
        RawStream --> StdoutFlush
    end
    
    subgraph "Event Types"
        SseEvent["SseEvent enum"]
        TextEvent["SseEvent::Text(String)"]
        DoneEvent["SseEvent::Done"]
        
        SseEvent --> TextEvent
        SseEvent --> DoneEvent
    end
    
    ClientImpl --> ChatStream
    ChatStream --> SseHandler
    SseHandler --> Tx
    Tx --> Channel
    Channel --> Rx
    Rx --> RenderStream
    
    RenderStream --> TermDetect
    TermDetect -->|"Yes"| MarkdownStream
    TermDetect -->|"No"| RawStream
    
    SseEvent -.->|"flows through"| Channel
    
    AbortSignal["AbortSignal"] -.->|"cancellation"| RenderStream
    AbortSignal -.->|"cancellation"| MarkdownStream
    AbortSignal -.->|"cancellation"| RawStream
```

**Sources:** [src/render/mod.rs:13-26](), [src/render/stream.rs:17-65](), [src/client/common.rs:441-475]()

## Streaming Response Pipeline

The system uses Tokio's unbounded MPSC channel for asynchronous communication between the event producer (`SseHandler`) and consumer (`render_stream`).

### Channel Setup and Event Flow

The `call_chat_completions_streaming` function orchestrates the streaming pipeline:

```mermaid
sequenceDiagram
    participant Client as Client Trait
    participant Handler as SseHandler
    participant Channel as UnboundedChannel
    participant Render as render_stream
    participant Terminal as stdout
    
    Client->>Channel: unbounded_channel()
    Channel-->>Client: (tx, rx)
    Client->>Handler: new(tx, abort_signal)
    
    par Concurrent Execution
        Client->>Handler: chat_completions_streaming()
        Handler->>Channel: tx.send(SseEvent::Text)
        Handler->>Channel: tx.send(SseEvent::Text)
        Handler->>Channel: tx.send(SseEvent::Done)
    and
        Client->>Render: render_stream(rx, config)
        loop Until Done
            Channel->>Render: rx.recv()
            Render->>Terminal: display text
        end
    end
    
    Note over Client: tokio::join! waits for both
    Client->>Handler: take() -> (text, tool_calls)
```

### SseEvent Enum

The channel transmits two event types:

| Event Type | Purpose | Handling |
|------------|---------|----------|
| `SseEvent::Text(String)` | Incremental text chunk from AI | Accumulate and render |
| `SseEvent::Done` | End of stream signal | Break rendering loop |

The producer (`SseHandler`) sends text events as they arrive from the API, then sends a single `Done` event to signal completion. The consumer (`render_stream`) receives these events and updates the display accordingly.

**Sources:** [src/client/common.rs:441-475](), [src/render/mod.rs:13-26]()

## Rendering Mode Detection

The `render_stream` function determines which rendering path to use based on two conditions:

```mermaid
graph LR
    Start["render_stream()"] --> Check{"*IS_STDOUT_TERMINAL<br/>&&<br/>config.read().highlight"}
    Check -->|"true"| Markdown["markdown_stream()<br/>Rich formatting"]
    Check -->|"false"| Raw["raw_stream()<br/>Plain text"]
    
    Markdown --> RenderOpts["config.read().render_options()"]
    RenderOpts --> MarkdownRender["MarkdownRender::init()"]
    
    subgraph "Conditions"
        IsTTY["IS_STDOUT_TERMINAL<br/>Static LazyLock<bool>"]
        Highlight["config.highlight<br/>User setting"]
    end
```

The `IS_STDOUT_TERMINAL` static variable detects whether stdout is connected to a terminal (vs. a pipe or file redirect). The `highlight` configuration option allows users to explicitly disable syntax highlighting.

**Use Cases:**

- **Markdown path**: Interactive terminal sessions where users want formatted output
- **Raw path**: Piped output (`aichat ... | less`), file redirection, or disabled highlighting

**Sources:** [src/render/mod.rs:18-24](), [src/utils/mod.rs (IS_STDOUT_TERMINAL)]()

## Markdown Rendering Implementation

The markdown rendering path provides rich terminal output with syntax highlighting, proper text wrapping, and cursor control.

### Terminal Raw Mode

Markdown rendering requires direct terminal control, achieved via `crossterm`'s raw mode:

```mermaid
graph TB
    Entry["markdown_stream() entry"] --> Enable["enable_raw_mode()"]
    Enable --> Inner["markdown_stream_inner()"]
    Inner --> Disable["disable_raw_mode()"]
    Disable --> Exit["Return result"]
    
    Inner -.->|"on error"| ErrPrint["println!()"]
    ErrPrint --> Disable
    
    subgraph "Raw Mode Effects"
        NoEcho["No automatic echo"]
        NoBuff["No line buffering"]
        DirectCtrl["Direct cursor control"]
    end
```

Raw mode disables line buffering and automatic echoing, allowing the program to control cursor positioning, scrolling, and clearing operations directly.

**Sources:** [src/render/stream.rs:17-33]()

### Buffer Management and Incremental Rendering

The core rendering loop maintains a text buffer and tracks screen rows:

```mermaid
graph TB
    Init["Initialize<br/>buffer = ''<br/>buffer_rows = 1"] --> Loop["Event loop"]
    
    Loop --> Gather["gather_events(rx)<br/>Collect up to 50ms"]
    Gather --> Process["Process events"]
    
    Process --> TextEvt{"Event type?"}
    TextEvt -->|"Text"| TabReplace["Replace tabs with spaces"]
    TabReplace --> CursorPos["Get cursor position<br/>cursor::position()"]
    CursorPos --> KittyFix["Fix Kitty terminal<br/>duplicate line bug"]
    KittyFix --> Scroll["Calculate scroll amount"]
    Scroll --> Clear["Clear from cursor down<br/>terminal::Clear()"]
    
    Clear --> Newline{"Contains newline?"}
    Newline -->|"Yes"| Split["Split buffer+text<br/>split_line_tail()"]
    Split --> RenderFull["render.render(head)"]
    RenderFull --> PrintBlock["print_block()"]
    PrintBlock --> UpdateBuf["buffer = tail"]
    
    Newline -->|"No"| Append["buffer += text"]
    
    UpdateBuf --> RenderLine["render.render_line(buffer)"]
    Append --> RenderLine
    RenderLine --> Output["Queue and flush output"]
    Output --> CalcRows["Calculate buffer_rows<br/>need_rows()"]
    CalcRows --> Loop
    
    TextEvt -->|"Done"| Break["Break loop"]
    Break --> Return["Return Ok()"]
```

**Key Functions:**

- **`gather_events`** [src/render/stream.rs:165-190](): Batches events received within 50ms to reduce terminal update frequency
- **`split_line_tail`** [src/render/stream.rs:206-212](): Separates complete lines from partial trailing text
- **`print_block`** [src/render/stream.rs:192-204](): Outputs multi-line text with proper cursor positioning
- **`need_rows`** [src/render/stream.rs:214-217](): Calculates how many terminal rows the text occupies

### Terminal Control Operations

The markdown renderer uses `crossterm` commands for precise terminal manipulation:

| Operation | Crossterm Command | Purpose |
|-----------|------------------|---------|
| Move cursor | `cursor::MoveTo(col, row)` | Position cursor before writing |
| Scroll up | `terminal::ScrollUp(n)` | Make room for new content |
| Clear screen | `terminal::Clear(ClearType::FromCursorDown)` | Remove old rendered content |
| Print text | `style::Print(text)` | Output text with formatting |
| Move left | `cursor::MoveLeft(columns)` | Return to line start |

These operations are queued via `queue!` macro and executed together with `writer.flush()` to minimize terminal updates.

**Sources:** [src/render/stream.rs:67-163]()

### Syntax Highlighting via MarkdownRender

The `MarkdownRender` struct (from `src/render/markdown.rs`) provides syntax highlighting:

```mermaid
graph LR
    Init["MarkdownRender::init(options)"] --> RenderLine["render_line(text)"]
    Init --> RenderFull["render(text)"]
    
    RenderLine --> Partial["Partial markdown<br/>for incomplete buffer"]
    RenderFull --> Complete["Complete markdown<br/>for finished lines"]
    
    subgraph "RenderOptions"
        Theme["theme: String"]
        Wrap["wrap: Option<String>"]
        WrapWidth["wrap_width: Option<u16>"]
    end
    
    Theme -.-> Init
    Wrap -.-> Init
    WrapWidth -.-> Init
```

The `render_options()` method in `GlobalConfig` constructs `RenderOptions` from user configuration, controlling theme selection and text wrapping behavior.

**Sources:** [src/render/markdown.rs](), [src/render/mod.rs:4]()

## Raw Rendering Implementation

Raw rendering provides a simpler, synchronous output path suitable for non-interactive contexts:

```mermaid
graph TB
    Entry["raw_stream(rx, abort)"] --> Spinner["spawn_spinner('Generating')"]
    Spinner --> Loop["Event loop"]
    
    Loop --> Abort{"abort_signal.aborted()?"}
    Abort -->|"Yes"| Break["Break loop"]
    
    Abort -->|"No"| Recv["rx.recv().await"]
    Recv --> StopSpinner{"First event?"}
    StopSpinner -->|"Yes"| Stop["spinner.stop()"]
    Stop --> Match["Match event"]
    StopSpinner -->|"No"| Match
    
    Match --> TextCase{"Event type?"}
    TextCase -->|"Text"| Print["print!(text)<br/>stdout().flush()"]
    TextCase -->|"Done"| Break
    
    Print --> Loop
    Break --> CleanSpinner["Stop spinner if still active"]
    CleanSpinner --> Return["Ok()"]
```

**Characteristics:**

- **No terminal control**: Just `print!` macro and `stdout().flush()`
- **Spinner management**: Shows "Generating" spinner until first text arrives
- **Abort handling**: Checks abort signal on each loop iteration
- **Synchronous**: Each text chunk is immediately flushed to stdout

**Sources:** [src/render/stream.rs:35-65]()

## Integration with Client System

The client system integrates rendering via two main functions:

### Non-Streaming: call_chat_completions

For non-streaming requests, text is rendered after completion:

```mermaid
graph LR
    Call["call_chat_completions()"] --> Spinner["abortable_run_with_spinner"]
    Spinner --> Client["client.chat_completions()"]
    Client --> Extract{"extract_code?"}
    Extract -->|"Yes"| ExtractBlock["extract_code_block()"]
    Extract -->|"No"| Print{"print?"}
    ExtractBlock --> Print
    Print -->|"Yes"| Markdown["config.print_markdown()"]
    Print -->|"No"| Return["Return (text, tool_results)"]
    Markdown --> Return
```

The `print_markdown` method (in `GlobalConfig`) uses `MarkdownRender` to display the complete response with syntax highlighting.

**Sources:** [src/client/common.rs:406-439]()

### Streaming: call_chat_completions_streaming

For streaming requests, rendering happens concurrently with response generation:

```mermaid
graph TB
    Entry["call_chat_completions_streaming"] --> Channel["unbounded_channel()"]
    Channel --> Handler["SseHandler::new(tx, abort)"]
    
    Handler --> Join["tokio::join!"]
    
    subgraph "Concurrent Tasks"
        SendTask["client.chat_completions_streaming<br/>(input, handler)"]
        RenderTask["render_stream<br/>(rx, config, abort)"]
    end
    
    Join --> SendTask
    Join --> RenderTask
    
    SendTask --> Check{"handler.abort().aborted()?"}
    RenderTask --> Check
    
    Check -->|"Yes"| Aborted["bail!('Aborted.')"]
    Check -->|"No"| CheckErr{"render_ret?"}
    CheckErr -->|"Err"| PropErr["Propagate error"]
    CheckErr -->|"Ok"| Take["handler.take()"]
    Take --> Eval["eval_tool_calls()"]
    Eval --> FinalCheck{"!text.is_empty() &&<br/>!text.ends_with('\\n')?"}
    FinalCheck -->|"Yes"| Newline["println!()"]
    FinalCheck -->|"No"| Return["Ok((text, tool_results))"]
    Newline --> Return
```

**Key Points:**

- `tokio::join!` runs both tasks concurrently, waiting for both to complete
- `handler.abort()` provides a shared abort signal that cancels both tasks
- `handler.take()` retrieves accumulated text and tool calls after streaming completes
- Ensures output ends with newline if needed

**Sources:** [src/client/common.rs:441-475]()

## Error Rendering

The `render_error` function provides consistent error formatting across the application:

```mermaid
graph LR
    Error["anyhow::Error"] --> Pretty["pretty_error(err)<br/>Format with context chain"]
    Pretty --> Style["error_text(text)<br/>Apply red styling"]
    Style --> Print["eprintln!(formatted)"]
```

This function:
1. Uses `pretty_error` to format the error with its full context chain
2. Applies red text styling via `error_text`
3. Outputs to stderr via `eprintln!`

**Sources:** [src/render/mod.rs:28-30](), [src/utils/mod.rs (pretty_error, error_text)]()

## Code Extraction Feature

After rendering, the system optionally extracts code blocks for shell execution mode:

```mermaid
graph TB
    Output["Rendered text output"] --> Check{"extract_code flag?"}
    Check -->|"No"| Return["Return full text"]
    Check -->|"Yes"| Strip["strip_think_tag(text)<br/>Remove thinking tags"]
    Strip --> Extract["extract_code_block(text)"]
    Extract --> First["Find first code block<br/>by language priority"]
    First --> Return2["Return extracted code"]
    
    subgraph "Priority Order"
        Detect["1. Detected language"]
        Shell["2. Shell script"]
        Any["3. Any code block"]
        Fallback["4. Full text"]
    end
```

The `extract_code_block` function searches for code blocks in priority order:
1. Code block matching the detected language (e.g., `bash` for shell mode)
2. Any shell script block (`bash`, `sh`, `zsh`)
3. First code block of any language
4. Falls back to full text if no code blocks found

This feature enables shell execution mode where code responses are directly executable.

**Sources:** [src/client/common.rs:428-430](), [src/utils/mod.rs (extract_code_block)]()

## Abort Signal Handling

All rendering paths support cancellation via `AbortSignal`:

```mermaid
graph TB
    Signal["AbortSignal"] --> Check1["markdown_stream<br/>checks in loop"]
    Signal --> Check2["raw_stream<br/>checks in loop"]
    Signal --> Check3["tokio::select!<br/>in streaming client"]
    
    subgraph "Abort Sources"
        CtrlC["Ctrl+C signal"]
        Timeout["Timeout"]
        UserCmd["User command"]
    end
    
    CtrlC --> Signal
    Timeout --> Signal
    UserCmd --> Signal
    
    Check1 --> Stop1["Break loop"]
    Check2 --> Stop2["Break loop"]
    Check3 --> Stop3["handler.done()"]
    
    Stop1 --> Clean["Cleanup resources"]
    Stop2 --> Clean
    Stop3 --> Clean
```

The abort signal is checked:
- In the main event loops via `abort_signal.aborted()`
- In `gather_events` via `poll_abort_signal`
- In `tokio::select!` blocks via `wait_abort_signal`

When aborted, all tasks clean up gracefully, disable raw mode if active, and propagate the abortion status.

**Sources:** [src/render/stream.rs:42-44](), [src/render/stream.rs:81-83](), [src/render/stream.rs:154-156](), [src/client/common.rs:87-105]()

## Performance Optimizations

### Event Batching

The `gather_events` function batches events received within a 50ms window:

```mermaid
graph LR
    Start["gather_events(rx)"] --> Select["tokio::select!"]
    
    subgraph "Race Conditions"
        Recv["rx.recv() loop<br/>Collect all available"]
        Timeout["sleep(50ms)"]
    end
    
    Select --> Recv
    Select --> Timeout
    
    Recv --> Batch["Combine text events"]
    Timeout --> Batch
    Batch --> Return["Vec<SseEvent>"]
```

This reduces terminal update frequency, preventing flicker and improving perceived performance.

**Sources:** [src/render/stream.rs:165-190]()

### Terminal Size Caching

The markdown renderer caches terminal column count:

```rust
let columns = terminal::size()?.0;
```

This value is retrieved once per rendering session rather than on every text chunk, reducing system calls.

**Sources:** [src/render/stream.rs:76]()

### Buffer Row Tracking

Instead of recalculating cursor position after every update, the system maintains `buffer_rows` to track how many terminal rows the current buffer occupies. This enables efficient scrolling calculations.

**Sources:** [src/render/stream.rs:74](), [src/render/stream.rs:214-217]()

---

