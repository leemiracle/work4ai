<!-- source: DeepWiki mcp.deepwiki.com · repo TheR1D/shell_gpt · page 2 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgpt/app.py](sgpt/app.py)
- [sgpt/handlers/handler.py](sgpt/handlers/handler.py)

</details>



## Purpose and Scope

This page describes the top-level system architecture of `sgpt`: how the CLI, handlers, configuration, roles, caching, and LLM backends fit together, and how a prompt travels from terminal input through the system to a printed response. 

ShellGPT is organized as a pipeline: the command-line interface (`app.py`) parses arguments, resolves a `SystemRole`, selects a handler, and delegates LLM interaction to that handler. Handlers share a common base class that manages caching, streaming, and tool-call processing.

For technical details on specific subsystems, refer to the child pages:
- For completion logic, message construction, and LLM clients, see [Completion Pipeline and LLM Backends](#2.1).
- For on-disk caching, decorators, and key generation, see [Caching Layer](#2.2).
- For terminal rendering and printers, see [Output Rendering and Printers](#2.3).

---

## High-Level Architecture

The following map illustrates how the entry point, handlers, core modules, and LLM backends depend on each other.

### Module and Class Dependency Map

```mermaid
graph TD
    subgraph "Entrypoint"
        init["sgpt/__init__.py\nexports main, cli"]
        app["sgpt/app.py\nmain() + entry_point()"]
    end

    subgraph "Handlers (sgpt/handlers/)"
        handler["handler.py\nHandler (base)"]
        default_h["default_handler.py\nDefaultHandler"]
        chat_h["chat_handler.py\nChatHandler"]
        repl_h["repl_handler.py\nReplHandler"]
    end

    subgraph "Core Modules"
        config["sgpt/config.py\nConfig + cfg"]
        role["sgpt/role.py\nSystemRole + DefaultRoles"]
        cache["sgpt/cache.py\nCache (decorator)"]
        func["sgpt/function.py\nget_openai_schemas()\nget_function()"]
        printer["sgpt/printer.py\nMarkdownPrinter\nTextPrinter"]
    end

    subgraph "LLM Backend"
        openai["openai.OpenAI\nclient.chat.completions.create"]
        litellm["litellm.completion"]
    end

    init --> app
    app --> config
    app --> role
    app --> default_h
    app --> chat_h
    app --> repl_h
    app --> func

    handler --> config
    handler --> cache
    handler --> role
    handler --> printer
    handler --> func

    default_h --> handler
    chat_h --> handler
    repl_h --> chat_h

    handler --> |"USE_LITELLM=false"| openai
    handler --> |"USE_LITELLM=true"| litellm
```

Sources: [sgpt/app.py:1-24](), [sgpt/handlers/handler.py:1-33](), [sgpt/config.py:1-42]()

---

## Prompt Lifecycle

### Flag-to-Handler Routing

The `main()` function in `sgpt/app.py` selects the `SystemRole` and handler based on CLI flags. `DefaultRoles.check_get()` maps combinations of `--shell`, `--describe-shell`, and `--code` flags to built-in roles [sgpt/app.py:203-207]().

```mermaid
flowchart TD
    prompt["prompt (arg or stdin)"]

    prompt --> rolecheck{"--shell / --describe-shell / --code / --role?"}
    rolecheck --> |"--shell"| r_shell["DefaultRoles.SHELL"]
    rolecheck --> |"--describe-shell"| r_desc["DefaultRoles.DESCRIBE_SHELL"]
    rolecheck --> |"--code"| r_code["DefaultRoles.CODE"]
    rolecheck --> |"--role NAME"| r_custom["SystemRole.get(role)"]
    rolecheck --> |"none"| r_default["DefaultRoles.DEFAULT"]

    r_shell & r_desc & r_code & r_custom & r_default --> session{"--chat / --repl?"}

    session --> |"--repl ID"| repl_h["ReplHandler(repl, role_class, md).handle()"]
    session --> |"--chat ID"| chat_h["ChatHandler(chat, role_class, md).handle()"]
    session --> |"neither"| default_h["DefaultHandler(role_class, md).handle()"]
```

Sources: [sgpt/app.py:203-239]()

### Single-Request Lifecycle

This sequence traces a prompt from `main()` through to terminal output, highlighting interactions across the handler, cache, LLM completion, and printer.

```mermaid
sequenceDiagram
    actor User
    participant app as "sgpt/app.py\nmain()"
    participant handler as "Handler\n(base class)"
    participant cache as "Cache\n(decorator)"
    participant completion as "openai / litellm\ncompletion()"
    participant func as "sgpt/function.py\nget_function()"
    participant printer as "MarkdownPrinter\nor TextPrinter"

    User->>app: "sgpt --shell list files"
    app->>handler: "DefaultHandler.handle(prompt, model, ...)"
    handler->>handler: "make_messages(prompt)"
    handler->>cache: "get_completion() — check cache key"
    alt "cache hit"
        cache-->>handler: "yield cached tokens"
    else "cache miss"
        cache->>completion: "completion(model, messages, stream=True)"
        completion-->>cache: "stream chunks"
        cache-->>handler: "yield tokens + write cache"
    end
    alt "finish_reason == tool_calls"
        handler->>func: "get_function(name)(**args)"
        func-->>handler: "result string"
        handler->>completion: "follow-up with tool message"
        completion-->>handler: "final tokens"
    end
    handler->>printer: "printer(generator, stream)"
    printer-->>User: "rendered terminal output"
    app->>User: "[E]xecute [D]escribe [A]bort"
```

Sources: [sgpt/app.py:158-215](), [sgpt/handlers/handler.py:103-193]()

---

## Core Subsystems Overview

ShellGPT is divided into several main subsystems:

- **Command-Line Interface (`sgpt/app.py`)**: Uses Typer to parse arguments, validate flags, handle standard input (`stdin`), and route execution to handlers. For details, see the parent section [Command-Line Interface](#3.1).
- **Configuration System (`sgpt/config.py`)**: Manages settings via environment variables, `.sgptrc`, and default fallback tables. For details, see [Configuration System](#3.2).
- **Handler System (`sgpt/handlers/`)**: Encapsulates request workflows through `Handler`, `DefaultHandler`, `ChatHandler`, and `ReplHandler`. For details, see [Handler System](#3.3).
- **Completion Pipeline and LLM Backends**: Handles API abstraction across OpenAI and LiteLLM clients, streaming responses, and tool calls. For details, see [Completion Pipeline and LLM Backends](#2.1).
- **Caching Layer (`sgpt/cache.py`)**: Provides local MD5-keyed caching of LLM requests. For details, see [Caching Layer](#2.2).
- **Output Rendering and Printers (`sgpt/printer.py`)**: Manages rich markdown rendering versus plain text output. For details, see [Output Rendering and Printers](#2.3).

Sources: [sgpt/app.py:1-24](), [sgpt/handlers/handler.py:36-193](), [sgpt/config.py:1-89]()

---

