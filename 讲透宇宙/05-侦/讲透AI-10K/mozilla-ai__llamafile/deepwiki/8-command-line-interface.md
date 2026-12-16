<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 8 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/bestline.c](llamafile/bestline.c)
- [llamafile/bestline.h](llamafile/bestline.h)
- [llamafile/chatbot_api.cpp](llamafile/chatbot_api.cpp)
- [llamafile/chatbot_hint.cpp](llamafile/chatbot_hint.cpp)
- [llamafile/chatbot_hist.cpp](llamafile/chatbot_hist.cpp)
- [llamafile/chatbot_main.cpp](llamafile/chatbot_main.cpp)
- [llamafile/chatbot_repl.cpp](llamafile/chatbot_repl.cpp)

</details>



This page documents llamafile's Command Line Interface (CLI), which provides an interactive text generation session. The CLI is built on the **chatbot REPL** system and uses the **bestline** library for advanced line editing, history management, and UTF-8 support.

## Overview

The CLI mode allows users to chat with Large Language Models directly from the terminal. Since version 0.10.0, the CLI is part of a unified execution system that supports different backends (local inference or API-based). The interface provides a persistent history, multi-line input support, and a rich set of slash commands (e.g., `/help`, `/undo`, `/upload`). [llamafile/chatbot_hint.cpp:37-51]()

**Key components of the CLI:**
- **[Bestline Library](#8.1)**: A lightweight, readline-compatible library providing ANSI terminal control, UTF-8 editing, and a kill ring. [llamafile/bestline.c:8-14]()
- **[Chatbot REPL and Execution Modes](#8.2)**: The high-level logic managing conversation history, role-playing (user/assistant/system), and backend dispatching. [llamafile/chatbot_repl.cpp:154-207]()
- **[Syntax Highlighting](#8.3)**: Integrated TUI highlighting for code blocks and markdown using `HighlightMarkdown` and `ColorBleeder`. [llamafile/chatbot_repl.cpp:173-175]()

Sources: [llamafile/chatbot_repl.cpp:19-35](), [llamafile/bestline.c:5-15](), [llamafile/chatbot_hint.cpp:37-51]()

## Architecture

The CLI bridges user input from the terminal to the underlying inference engine through a layered architecture. It supports execution modes defined by `ProgramMode`, which dictates whether the REPL communicates with a local model or a remote server. [llamafile/chatbot_api.cpp:37-40]()

### CLI System Structure

```mermaid
graph TD
    subgraph "User Interface"
        TERM["Terminal (ANSI/UTF-8)"]
        BL["bestline library<br/>(bestline.c)"]
    end

    subgraph "REPL Logic (chatbot_repl.cpp)"
        REPL["repl() Loop"]
        CMD["Command Handler<br/>(on_hint, etc.)"]
        HIST["Message History<br/>(g_messages)"]
        SAMP["common_sampler<br/>(g_sampler)"]
    end

    subgraph "Backends (chatbot_backend.h)"
        BE["ChatBackend Interface"]
        DB["DirectBackend<br/>(chatbot_direct.cpp)"]
        AB["ApiBackend<br/>(chatbot_api.cpp)"]
    end

    TERM <--> BL
    BL <--> REPL
    REPL --> CMD
    REPL <--> HIST
    REPL <--> SAMP
    REPL --> BE
    BE --> DB
    BE --> AB
```

**CLI to Code Entity Association**: The `repl()` function in [llamafile/chatbot_repl.cpp:154]() serves as the main loop, calling `bestlineWithHistory()` [llamafile/bestline.h:27]() to capture input. The `ChatBackend` [llamafile/chatbot_backend.h:20]() (abstract base class) facilitates polymorphic dispatch to either `DirectBackend` (local llama.cpp context) or `ApiBackend` [llamafile/chatbot_api.cpp:37]() (OpenAI-compatible HTTP client).

Sources: [llamafile/chatbot_repl.cpp:152-207](), [llamafile/bestline.h:23-40](), [llamafile/chatbot_api.cpp:37-54]()

## Interactive Features

### Line Editing and History
The CLI uses `bestline` to provide a modern terminal experience. It supports standard GNU readline shortcuts (e.g., `CTRL-A` for start of line, `CTRL-R` for reverse history search) and handles complex UTF-8 characters including emojis and non-Latin scripts. [llamafile/bestline.c:52-95]()

- **Persistent History**: Managed via `bestlineHistoryLoad()` and `bestlineHistorySave()`. [llamafile/bestline.h:29-30]()
- **LLM Optimization**: `bestlineLlamaMode(true)` [llamafile/bestline.h:38]() is enabled to tune the editor for long-form LLM prompts, specifically handling indentation and multi-line submissions. [llamafile/chatbot_repl.cpp:195]()
- **Tab Completion**: The `on_completion` and `on_hint` callbacks provide interactive command discovery for slash commands like `/forget` or `/undo`. [llamafile/chatbot_hint.cpp:27-72]()

Sources: [llamafile/bestline.c:52-95](), [llamafile/chatbot_repl.cpp:189-200](), [llamafile/chatbot_hint.cpp:27-72]()

### Execution State Management
The CLI tracks the conversation state using several global vectors to support advanced features like undo and context forgetting.

| Entity | Type | Role |
| :--- | :--- | :--- |
| `g_messages` | `std::vector<common_chat_msg>` | High-level chat history for templates. [llamafile/chatbot_hist.cpp:35]() |
| `g_history` | `std::vector<int>` | Token-level history for local inference. [llamafile/chatbot_hist.cpp:38]() |
| `g_undo` | `std::vector<int>` | Stack of token positions for the `/undo` command. [llamafile/chatbot_hist.cpp:37]() |
| `g_role` | `enum Role` | Current speaker (User, Assistant, System). [llamafile/chatbot_hist.cpp:34]() |

Sources: [llamafile/chatbot_hist.cpp:33-51](), [llamafile/chatbot_hist.cpp:181-193]()

## Execution Flow

When a user submits a line in the REPL, the following sequence occurs:

```mermaid
sequenceDiagram
    participant U as User
    participant R as repl()
    participant B as ChatBackend
    participant T as apply_chat_template_with_thinking
    participant O as Output

    U->>R: Input text (ENTER)
    R->>T: Format messages with reasoning support
    T-->>R: Formatted Prompt
    R->>B: complete(messages, callback)
    loop Token Generation
        B->>R: Token callback
        R->>O: Stream tokens to stdout with Markdown highlighting
        O-->>U: Display text
    end
    R->>U: Display role-colored ">>> " prompt
```

**Reasoning Support**: The CLI implements `apply_chat_template_with_thinking` to honor `--reasoning` flags for models like Qwen3.5 or DeepSeek, enabling or disabling `<thought>` blocks. [llamafile/chatbot_repl.cpp:67-90]() It also uses `maintain_faint_styling` to ensure reasoning content remains visually distinct (dimmed) even when internal markdown highlighting resets terminal attributes. [llamafile/chatbot_repl.cpp:47-62]()

Sources: [llamafile/chatbot_repl.cpp:47-90](), [llamafile/chatbot_repl.cpp:193-207]()

## Platform Support

The CLI is designed to be highly portable, leveraging **Cosmopolitan Libc** to run across multiple operating systems with a single binary.

- **Platform Support**: Runs on Linux, macOS, Windows (CMD.EXE or MinTTY), and BSDs. [llamafile/bestline.c:49-50]()
- **Signal Handling**: Correctly handles `SIGINT` (CTRL-C) via `on_sigint` to interrupt current generation and return to the prompt without exiting the application. [llamafile/chatbot_repl.cpp:92-94]()
- **Multimodal Support**: Supports the `/upload` command to inject image data into the conversation history, which `ApiBackend` converts into OpenAI-compatible `image_url` parts. [llamafile/chatbot_api.cpp:58-102]()

Sources: [llamafile/bestline.c:49-50](), [llamafile/chatbot_repl.cpp:92-94](), [llamafile/chatbot_api.cpp:58-102]()

## Sub-Pages

For deeper technical details on the CLI components, see the following child pages:

- **[Bestline Library](#8.1)**: Details on the ANSI terminal control, UTF-8 editing logic, and the kill ring implementation. Covers `bestline.c` and `bestline.h`.
- **[Chatbot REPL and Execution Modes](#8.2)**: Details on the `ProgramMode` logic, the `ChatBackend` abstraction (`DirectBackend` vs `ApiBackend`), history management, and reasoning filters. Covers `chatbot_repl.cpp`, `chatbot_main.cpp`, `chatbot_hist.cpp`, and `chatbot_api.cpp`.
- **[Syntax Highlighting](#8.3)**: Details on the TUI highlighting subsystem and language-specific highlighters. Covers `llamafile/highlight/`.

---

