<!-- source: DeepWiki mcp.deepwiki.com · repo TheR1D/shell_gpt · page 3 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sgpt/app.py](sgpt/app.py)
- [sgpt/role.py](sgpt/role.py)

</details>



This document provides an overview of the main subsystems that make up Shell GPT (`sgpt`). It describes the high-level architecture and explains the purpose and functionality of each core component. For detailed information about specific implementations, see the child pages: [Command-Line Interface](#3.1), [Configuration System](#3.2), [Handler System](#3.3), [Role System](#3.4), and [Function Calling System](#3.5).

## System Architecture Overview

Shell GPT is built around several interconnected components that work together to process user requests, interact with language models, and format responses. The following diagram illustrates these core components and their relationships, bridging natural language space to code entity space:

```mermaid
graph TD
    User["User"] -->|"Commands"| CLI["sgpt/app.py: main()"]
    CLI -->|"Uses"| Config["sgpt/config.py: cfg"]
    CLI -->|"Instantiates"| HandlerSystem["sgpt/handlers/"]
    
    HandlerSystem -->|"Standard"| DefaultHandler["default_handler.py: DefaultHandler"]
    HandlerSystem -->|"Persistence"| ChatHandler["chat_handler.py: ChatHandler"]
    HandlerSystem -->|"Interactive"| ReplHandler["repl_handler.py: ReplHandler"]
    
    HandlerSystem -->|"Calls"| LLM["LLM API Boundary"]
    LLM -->|"OpenAI SDK"| OpenAI["openai.OpenAI"]
    LLM -->|"Multi-Provider"| LiteLLM["litellm.completion"]
    
    CLI -->|"Retrieves"| Roles["sgpt/role.py: SystemRole"]
    HandlerSystem -->|"Invokes"| Functions["sgpt/function.py: Function"]
    HandlerSystem -->|"Decorated by"| Cache["sgpt/cache.py: Cache"]
    
    Config -->|"Informs"| HandlerSystem
    Config -->|"Informs"| Roles
    Config -->|"Informs"| Functions
```

Sources: [sgpt/app.py:12-18](), [sgpt/config.py:92-92](), [sgpt/handlers/handler.py:5-31]()

## Request Processing Flow

The following diagram illustrates how user requests flow from natural language input into the code entities that manage the LLM interaction:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "app.py: main()"
    participant Role as "role.py: SystemRole"
    participant Handler as "handler.py: Handler.handle()"
    participant Printer as "printer.py: Printer"
    participant LLM as "LLM API"
    
    User->>CLI: sgpt "How to list files?" --shell
    CLI->>Role: DefaultRoles.check_get(shell=True)
    Role-->>CLI: SystemRole(name="Shell Command Generator")
    
    CLI->>Handler: handle(prompt, model, caching=True)
    Handler->>Handler: make_messages(prompt)
    
    Handler->>LLM: get_completion(messages, stream=True)
    loop Streaming
        LLM-->>Handler: chunk
        Handler->>Printer: __call__(chunk, live=True)
        Printer-->>User: ls -la
    end
```

Sources: [sgpt/app.py:158-263](), [sgpt/handlers/handler.py:168-189](), [sgpt/printer.py:21-27]()

## 1. Command-Line Interface

The CLI is the entry point, built using `typer`. It handles argument parsing, environment detection (like `stdin` redirection), and dispatches execution to the correct `Handler`.

- **Entry Point:** `sgpt/app.py:main()` [sgpt/app.py:27-158]()
- **Stdin Handling:** Detects non-TTY input and uses the `__sgpt__eof__` sentinel to separate initial context from interactive input [sgpt/app.py:159-175]().
- **Validation:** Enforces mutual exclusion between modes like `--shell`, `--describe-shell`, and `--code` [sgpt/app.py:189-192]().

For details, see [Command-Line Interface](#3.1).

Sources: [sgpt/app.py:27-192]()

## 2. Configuration System

The `Config` class manages application settings, merging defaults with a local `.sgptrc` file and environment variable overrides.

- **Singleton:** The `cfg` object in `sgpt/config.py` [sgpt/config.py:92-92]().
- **Precedence:** Environment variables take priority over file-based settings [sgpt/config.py:84-89]().
- **Auto-Update:** New keys in `DEFAULT_CONFIG` are automatically merged into the user's config file on startup [sgpt/config.py:50-56]().

For details, see [Configuration System](#3.2).

Sources: [sgpt/config.py:50-92]()

## 3. Handler System

Handlers encapsulate the logic for different interaction modes. They manage the lifecycle of a request, from message construction to printing the final result.

- **Base Class:** `Handler` in `sgpt/handlers/handler.py` provides the `get_completion` logic and tool-calling integration [sgpt/handlers/handler.py:35-166]().
- **Persistence:** `ChatHandler` uses `ChatSession` to write/read JSON history from `CHAT_CACHE_PATH` [sgpt/handlers/chat_handler.py:54-72]().
- **Backends:** Dynamically switches between `openai` and `litellm` based on the `USE_LITELLM` config [sgpt/handlers/handler.py:14-32]().

For details, see [Handler System](#3.3).

Sources: [sgpt/handlers/handler.py:14-166](), [sgpt/handlers/chat_handler.py:54-72]()

## 4. Role System

The Role System uses system prompts to "prime" the LLM for specific tasks. Roles are stored as JSON files containing a name and a template.

- **Storage:** Managed via `ROLE_STORAGE_PATH` [sgpt/role.py:48-48]().
- **Dynamic Templates:** Roles like `SHELL_ROLE` inject variables such as `{os}` and `{shell}` at runtime [sgpt/role.py:16-22](), [sgpt/role.py:65-73]().
- **Built-in Roles:** Includes `ShellGPT`, `Shell Command Generator`, `Shell Command Descriptor`, and `Code Generator` [sgpt/role.py:169-174]().

For details, see [Role System](#3.4).

Sources: [sgpt/role.py:16-73](), [sgpt/role.py:169-174]()

## 5. Function Calling System

This system allows the LLM to execute local Python code. It discovers modules in the `OPENAI_FUNCTIONS_PATH` and converts them into OpenAI-compatible schemas.

- **Discovery:** The `Function` class dynamically loads modules using `importlib` [sgpt/function.py:11-51]().
- **Interface:** Each function must implement `execute()` and `openai_schema()` [sgpt/function.py:42-49]().
- **Execution:** When the LLM returns a `tool_calls` request, the `Handler` executes the local code and feeds the result back to the model [sgpt/handlers/handler.py:59-95]().

For details, see [Function Calling System](#3.5).

Sources: [sgpt/function.py:11-51](), [sgpt/handlers/handler.py:59-95]()

## 6. Caching System

Performance is optimized via a file-based cache. The `Cache` decorator is applied to the `get_completion` method to skip API calls for identical prompts.

- **Implementation:** Uses a custom decorator in `sgpt/cache.py`.
- **Integration:** The `Handler` class instantiates the cache using `CACHE_PATH` and `CACHE_LENGTH` from the config [sgpt/handlers/handler.py:36-36]().
- **Control:** Users can bypass the cache using the `--no-cache` flag in the CLI [sgpt/app.py:88-91]().

Sources: [sgpt/handlers/handler.py:36-36](), [sgpt/app.py:88-91]()

---

