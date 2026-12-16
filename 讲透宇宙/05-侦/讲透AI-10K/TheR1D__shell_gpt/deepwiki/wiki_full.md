# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgpt/__version__.py](sgpt/__version__.py)

</details>



This page covers what ShellGPT (`sgpt`) is, what problems it solves, supported platforms, shells, LLM backends, and its major features. ShellGPT is a command-line productivity tool powered by Large Language Models (LLMs) designed to reduce context-switching by answering queries, generating shell commands, writing code, and managing chat sessions directly from the terminal [README.md:1-2](). 

Current version: `1.5.1` [sgpt/__version__.py:1]()

**Supported platforms:** Linux, macOS, Windows [README.md:2]()  
**Supported shells:** Bash, Zsh, PowerShell, CMD, Fish, etc [README.md:2]()  
**Python requirement:** >=3.10 [pyproject.toml:11]()

Sources: [README.md:1-2](), [sgpt/__version__.py:1](), [pyproject.toml:11]()

---

## Installation and Getting Started

ShellGPT can be installed via `pip` or run inside container environments. On first run, `sgpt` prompts for an API key and configures the environment [README.md:6-10](). 

For detailed instructions on installation via `pip` or Docker, first-run API key prompts, basic usage examples, environment requirements, and the `sgpt` entry point script, see [Installation and Getting Started](#1.1).

Sources: [README.md:6-10](), [pyproject.toml:53-54]()

---

## Configuration Reference

User settings and runtime defaults are managed through configuration files and environment variables [README.md:10](). 

For a complete user-facing reference of all `.sgptrc` keys and environment variables (such as `DEFAULT_MODEL`, `API_BASE_URL`, `CACHE_PATH`, `CHAT_CACHE_LENGTH`, `USE_LITELLM`, and `MARKDOWN_LIVE_VERTICAL_OVERFLOW`) along with precedence rules, see [Configuration Reference](#1.2).

Sources: [README.md:10](), [pyproject.toml:36-38]()

---

## LLM Backend Support

| Backend | How to enable | Notes |
|---|---|---|
| OpenAI API (default) | Set `OPENAI_API_KEY` | Uses `gpt-4o` by default [README.md:10]() |
| Ollama / OpenAI-compatible | Set `API_BASE_URL` + `USE_LITELLM=true` | Requires `litellm` optional dependency [README.md:13-15]() |
| Azure OpenAI | Configure `API_BASE_URL` | See Azure integration documentation |

Install with LiteLLM support (required for Ollama and other local models):

```shell
pip install shell-gpt[litellm]
```

The `USE_LITELLM` configuration flag determines which client library is used at runtime. Requests are routed through the `Handler` base class which manages client initialization and execution.

Sources: [README.md:10-15](), [pyproject.toml:36-38]()

---

## Major Features

The table below maps each user-facing feature to the CLI flag(s) that activate it and the internal module that implements it.

| Feature | CLI Flag(s) | Key Module(s) |
|---|---|---|
| General Q&A / text generation | *(no flag, just a prompt)* | `DefaultHandler` |
| Shell command generation | `--shell` / `-s` | `DefaultHandler`, `role.py` (SHELL role) |
| Shell command description | `--describe-shell` / `-d` | `DefaultHandler`, `role.py` (DESCRIBE_SHELL role) |
| Code generation | `--code` / `-c` | `DefaultHandler`, `role.py` (CODE role) |
| Persistent chat sessions | `--chat <id>` | `ChatHandler`, `ChatSession` |
| Interactive REPL loop | `--repl <id>` | `ReplHandler` |
| LLM function calling | `--functions` | `sgpt/function.py` |
| Custom system roles | `--role`, `--create-role` | `sgpt/role.py` |
| Response caching | `--cache` (default) | `sgpt/cache.py` |
| Shell hotkey integration | `--install-integration` | `sgpt/utils.py`, `sgpt/integration.py` |

Sources: [README.md:55-432](), [pyproject.toml:53-54]()

---

## Feature Summaries

### Shell Command Generation
`--shell` activates the `SHELL` system role. `sgpt` is aware of your OS and `$SHELL`, ensuring generated commands are platform-specific [README.md:63-68](). After generation, the tool presents an interactive prompt using `typer.confirm` to allow execution [README.md:58-61](). `--no-interaction` suppresses this prompt for piping [README.md:100-103]().

### Code Generation
`--code` activates the `CODE` role and uses `TextPrinter` instead of `MarkdownPrinter` so output can be redirected cleanly to a file without markdown formatting artifacts [README.md:113-132]().

### Chat Sessions
`--chat <id>` persists conversation state across separate `sgpt` invocations. Sessions are stored as JSON files under `CHAT_CACHE_PATH` [README.md:166-170](). The special id `temp` creates a disposable session.

### REPL Mode
`--repl <id>` starts an interactive loop using `prompt_toolkit`. It supports multiline input via triple-quotes (`"""`) and preserves context throughout the session [README.md:261-265]().

### Function Calling
`sgpt` can expose Python functions to the LLM. Custom functions are placed in `~/.config/shell_gpt/functions/`. The model decides when to call these based on the `openai_schema` provided by the function module [README.md:396-405]().

Sources: [README.md:55-405]()

---

## High-Level Feature Flow

**Diagram: CLI flags to handler classes and output**

```mermaid
flowchart TD
    prompt["User Prompt (stdin or args)"]
    prompt --> modecheck{"Mode flag?"}

    modecheck -->|"--shell"| shell["SHELL role role.py"]
    modecheck -->|"--describe-shell"| desc["DESCRIBE_SHELL role role.py"]
    modecheck -->|"--code"| code["CODE role role.py"]
    modecheck -->|"none"| default["DEFAULT role role.py"]

    shell & desc & code & default --> sessioncheck{"Session flag?"}

    sessioncheck -->|"--chat id"| chat["ChatHandler chat_handler.py"]
    sessioncheck -->|"--repl id"| repl["ReplHandler repl_handler.py"]
    sessioncheck -->|"none"| dh["DefaultHandler default_handler.py"]

    chat & dh & repl --> hbase["Handler Base Class handler.py"]
    hbase --> llm["LLM API OpenAI or LiteLLM"]

    llm --> cache["Cache Decorator cache.py"]
    cache --> printer["MarkdownPrinter TextPrinter printer.py"]
    printer --> terminal["Terminal Output"]
```

Sources: [README.md:55-260](), [sgpt/handlers/handler.py:1-50]()

---

## Package Structure

**Diagram: `sgpt` package modules and classes**

```mermaid
graph TD
    cli["sgpt/__init__.py"]
    app["sgpt/app.py Typer CLI"]
    config["sgpt/config.py Config Class"]
    role["sgpt/role.py SystemRole"]
    cache["sgpt/cache.py Cache Decorator"]
    func["sgpt/function.py Function Loader"]
    printer["sgpt/printer.py Printers"]
    utils["sgpt/utils.py Run Command"]
    version["sgpt/__version__.py"]

    hbase["sgpt/handlers/handler.py Handler"]
    hdefault["sgpt/handlers/default_handler.py"]
    hchat["sgpt/handlers/chat_handler.py"]
    hrepl["sgpt/handlers/repl_handler.py"]

    cli --> app
    app --> config
    app --> role
    app --> hdefault
    app --> hchat
    app --> hrepl
    app --> utils
    app --> func

    hbase --> cache
    hbase --> printer
    
    hdefault --> hbase
    hchat --> hbase
    hrepl --> hchat
    
    role --> config
    utils --> version
```

Sources: [pyproject.toml:53-54](), [sgpt/__version__.py:1](), [README.md:1-2]()

---

## Runtime Configuration

`~/.config/shell_gpt/.sgptrc` controls runtime defaults. Key options include `OPENAI_API_KEY`, `DEFAULT_MODEL` (default: `gpt-4o`), and `USE_LITELLM` (default: `false`).

| Key | Default | Purpose |
|---|---|---|
| `API_BASE_URL` | `default` | LLM server base URL [README.md:364]() |
| `CHAT_CACHE_PATH` | `/tmp/shell_gpt/chat_cache` | Chat history storage [README.md:367]() |
| `CACHE_PATH` | `/tmp/shell_gpt/cache` | Response cache storage [README.md:368]() |
| `DEFAULT_COLOR` | `magenta` | Output color for shell/code [README.md:372]() |

Sources: [README.md:359-394]()

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [sgpt/__main__.py](sgpt/__main__.py)

</details>



## Overview and Scope

This page covers the end-to-end installation procedures, environment requirements, entry point configurations, first-run initialization (including API key prompting), and basic usage patterns for ShellGPT. It details how the package is structured for execution via `pip` or Docker, mapping command-line entry points to underlying Python code entities.

Sources: `README.md:1-151`, `pyproject.toml:1-60`, `sgpt/__main__.py:1-4`

---

## Environment Requirements and Dependencies

ShellGPT requires **Python >=3.10** as specified in the project metadata [pyproject.toml:11](). The package relies on several core libraries managed through Hatchling [pyproject.toml:1-3](), including `openai`, `typer`, `click`, `rich`, `distro`, and `prompt_toolkit` [pyproject.toml:26-34]().

Optional dependencies can be enabled for extended functionality, such as LiteLLM support for alternative local or cloud-hosted LLM backends (e.g., Ollama) [README.md:12-15, pyproject.toml:37-39]().

```mermaid
graph TD
    "Python >=3.10" --> "pyproject.toml"
    "pyproject.toml" --> "Core Dependencies"
    "Core Dependencies" -->|"openai, typer, click, rich, prompt_toolkit"| "Runtime Environment"
    "pyproject.toml" -->|"Optional litellm"| "Alternative LLM Backends"

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `pyproject.toml:1-53`, `README.md:1-16`

---

## Installation via Pip or Docker

The standard installation method uses `pip` to install the package from PyPI:

```shell
pip install shell-gpt
```
[README.md:7-9]()

Alternatively, ShellGPT can be executed inside containerized environments using Docker, mapping necessary volumes for configuration persistence.

Sources: `README.md:6-10`, `pyproject.toml:1-30`

---

## Entry Point Script and Execution Flow

When installed, the package exposes the `sgpt` executable script, which maps directly to the `cli` entry point defined in `pyproject.toml` [pyproject.toml:54-55]() and delegated through `sgpt/__main__.py` [sgpt/__main__.py:1-3]().

```mermaid
graph TD
    CLI["User Shell Command: sgpt"] --> Script["pyproject.toml [project.scripts] sgpt = sgpt:cli"]
    Script --> MainModule["sgpt/__main__.py entry_point()"]
    MainModule --> AppApp["app.py main()"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `pyproject.toml:54-55`, `sgpt/__main__.py:1-4`

---

## First-Run Experience and API Key Initialization

Upon the first execution of `sgpt`, if no configuration file or API key is detected, ShellGPT initiates a first-run prompt [README.md:10](). 

1. The user is prompted in the terminal for their OpenAI API key [README.md:10]().
2. The key is validated and persisted locally to `~/.config/shell_gpt/.sgptrc` [README.md:10]().
3. Subsequent runs read configuration values directly from this path.

```mermaid
graph TD
    Start["User invokes sgpt"] --> CheckCfg{"Config Exists?"}
    CheckCfg -->|No| PromptKey["Prompt User for API Key"]
    PromptKey --> SaveCfg["Write .sgptrc to ~/.config/shell_gpt/"]
    CheckCfg -->|Yes| LoadCfg["Load Configuration Settings"]
    SaveCfg --> RunExec["Proceed to Handler Execution"]
    LoadCfg --> RunExec

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `README.md:6-16`

---

## Basic Usage Examples

ShellGPT accepts inputs via command-line arguments, standard input (stdin) piping, or redirection operators [README.md:17-53]().

### Direct Arguments
```shell
sgpt "What is the fibonacci sequence"
```
[README.md:19-22]()

### Stdin Piping
```shell
git diff | sgpt "Generate git commit message, for my changes"
```
[README.md:25-28]()

### Shell Command Generation (`--shell` / `-s`)
Generates system-specific shell commands with an interactive execution prompt (`[E]xecute`, `[D]escribe`, `[A]bort`) [README.md:55-90]().
```shell
sgpt --shell "find all json files in current folder"
```
[README.md:57-61]()

### Code Generation (`--code` / `-c`)
Requests pure code output, stripping conversational formatting to allow direct piping or file redirection [README.md:113-145]().
```shell
sgpt --code "solve fizz buzz problem using python" > fizz_buzz.py
```
[README.md:115-132]()

Sources: `README.md:17-151`

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgpt/config.py](sgpt/config.py)

</details>



## Purpose and Scope

This page provides a technical reference for the ShellGPT configuration system, covering all keys defined in `DEFAULT_CONFIG`, user configuration files (`.sgptrc`), and environment variable overrides. It details the runtime precedence rules, initialization procedures, and automatic schema upgrading handled by the `Config` class in `sgpt/config.py`.

Sources: [sgpt/config.py:1-97]()

---

## Configuration Architecture and Precedence Rules

The configuration subsystem relies on the `Config` class, which inherits from Python's built-in `dict` type [sgpt/config.py:49-97](). The `cfg` singleton is instantiated at import time, loading settings from `~/.config/shell_gpt/.sgptrc` [sgpt/config.py:11, 97](). 

When any subsystem requests a configuration value via `Config.get(key)`, ShellGPT evaluates sources in a strict precedence order:
1. **Environment Variables**: Checked first via `os.getenv(key)` [sgpt/config.py:91]().
2. **Configuration File (`.sgptrc`)**: Checked second via internal dictionary storage [sgpt/config.py:91]().
3. **Missing Key Exception**: If the key is not defined in either location, `Config.get()` raises a `click.UsageError` [sgpt/config.py:92-93]().

```mermaid
graph TD
    A["Caller requests Config.get(key)"] --> B{"os.getenv(key) exists?"}
    B -->|Yes| C["Return Environment Variable"]
    B -->|No| D{"Key present in .sgptrc dict?"}
    D -->|Yes| E["Return Configuration File Value"]
    D -->|No| F["Raise click.UsageError"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [sgpt/config.py:49-97]()

---

## First-Run Initialization and Upgrade Flow

When `sgpt` is executed for the first time, or if `.sgptrc` does not exist, `Config.__init__` executes an interactive bootstrapping sequence:
1. Ensures the parent directory `~/.config/shell_gpt` is created using `Path.mkdir()` [sgpt/config.py:63]().
2. Checks if `OPENAI_API_KEY` is present in defaults or the system environment [sgpt/config.py:65]().
3. If missing, prompts the user securely via `getpass()` and injects `OPENAI_API_KEY` into the default configuration dictionary [sgpt/config.py:66-67]().
4. Serializes the configuration dictionary to disk via `_write()` [sgpt/config.py:69]().

On subsequent runs, `_read()` parses existing key-value pairs [sgpt/config.py:53-54, 82-88](). If software updates introduce new keys to `DEFAULT_CONFIG`, `Config` automatically appends missing keys to the active dictionary and rewrites `.sgptrc` via `_write()` [sgpt/config.py:55-61]().

```mermaid
graph TD
    S1["Application Startup"] --> S2["Config.__init__ invoked"]
    S2 --> S3{"config_path.exists()"}
    S3 -->|True| S4["Call _read() to parse .sgptrc"]
    S4 --> S5{"New keys in DEFAULT_CONFIG?"}
    S5 -->|Yes| S6["Inject missing keys and call _write()"]
    S5 -->|No| S7["Config ready"]
    S3 -->|False| S8["Create config directory parents"]
    S8 --> S9{"OPENAI_API_KEY in environment?"}
    S9 -->|No| S10["Prompt user via getpass()"]
    S10 --> S11["Assign API key to defaults"]
    S9 -->|Yes| S12["Initialize dictionary with defaults"]
    S11 --> S12
    S12 --> S13["Call _write() to create .sgptrc"]

    style S1 fill:#fff,stroke:#333,stroke-width:2px
    style S2 fill:#fff,stroke:#333,stroke-width:2px
    style S3 fill:#fff,stroke:#333,stroke-width:2px
    style S4 fill:#fff,stroke:#333,stroke-width:2px
    style S5 fill:#fff,stroke:#333,stroke-width:2px
    style S6 fill:#fff,stroke:#333,stroke-width:2px
    style S7 fill:#fff,stroke:#333,stroke-width:2px
    style S8 fill:#fff,stroke:#333,stroke-width:2px
    style S9 fill:#fff,stroke:#333,stroke-width:2px
    style S10 fill:#fff,stroke:#333,stroke-width:2px
    style S11 fill:#fff,stroke:#333,stroke-width:2px
    style S12 fill:#fff,stroke:#333,stroke-width:2px
    style S13 fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [sgpt/config.py:50-70]()

---

## Configuration Keys Reference

The following table details all configuration keys defined within `DEFAULT_CONFIG` [sgpt/config.py:18-46](), along with their default values and structural roles.

| Key | Default Value | Description |
| :--- | :--- | :--- |
| `CHAT_CACHE_PATH` | `os.getenv("CHAT_CACHE_PATH", str(CHAT_CACHE_PATH))` | Directory path where chat session JSON histories are stored. |
| `CACHE_PATH` | `os.getenv("CACHE_PATH", str(CACHE_PATH))` | Directory path where response cache files are stored. |
| `CHAT_CACHE_LENGTH` | `100` | Maximum number of retained chat sessions or cached completion files. |
| `CACHE_LENGTH` | `100` | Alias/duplicate configuration setting controlling cache retention limits. |
| `REQUEST_TIMEOUT` | `60` | HTTP request timeout in seconds for LLM API calls. |
| `DEFAULT_MODEL` | `gpt-5.4-mini` | Default model identifier passed to the completion client. |
| `DEFAULT_TEMPERATURE` | `0.0` | Sampling temperature for completion generation. |
| `DEFAULT_COLOR` | `magenta` | Default ANSI color theme applied by output printers. |
| `ROLE_STORAGE_PATH` | `ROLE_STORAGE_PATH` | Directory path where system role JSON definitions are stored. |
| `DEFAULT_EXECUTE_SHELL_CMD` | `false` | Default execution behavior flag for shell command generations. |
| `DISABLE_STREAMING` | `false` | Flag to disable streaming chunk responses from the LLM. |
| `CODE_THEME` | `dracula` | Syntax highlighting theme used for rendered code blocks. |
| `OPENAI_FUNCTIONS_PATH` | `FUNCTIONS_PATH` | Directory path where dynamic Python tool functions are loaded from. |
| `OPENAI_USE_FUNCTIONS` | `true` | Enables or disables function calling capabilities globally. |
| `SHOW_FUNCTIONS_OUTPUT` | `false` | Controls whether execution output of tool functions is printed. |
| `API_BASE_URL` | `default` | Custom API endpoint base URL (supports OpenAI-compatible gateways/Ollama). |
| `PRETTIFY_MARKDOWN` | `true` | Enables rich markdown formatting via `MarkdownPrinter`. |
| `USE_LITELLM` | `false` | Switches completion client handling to LiteLLM for multi-provider support. |
| `SHELL_INTERACTION` | `true` | Enables interactive prompts during shell command execution. |
| `MARKDOWN_LIVE_VERTICAL_OVERFLOW` | `visible` | Vertical overflow behavior strategy for Rich Live rendering views. |
| `MARKDOWN_LIVE_REFRESH_INTERVAL` | `0` | Refresh rate interval for live markdown rendering components. |
| `OS_NAME` | `auto` | Target operating system identifier injected into system role templates. |
| `SHELL_NAME` | `auto` | Target shell identifier injected into system role templates. |

Sources: [sgpt/config.py:18-46]()

---

# Page: Architecture Overview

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

# Page: Completion Pipeline and LLM Backends

# Completion Pipeline and LLM Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sgpt/config.py](sgpt/config.py)
- [sgpt/handlers/handler.py](sgpt/handlers/handler.py)

</details>



## Purpose and Scope
This page details the request execution pipeline implemented inside `Handler.get_completion` within the ShellGPT codebase (`[sgpt/handlers/handler.py:103-172]()`). It covers client abstraction (OpenAI SDK vs LiteLLM), configuration parameters (`API_BASE_URL`, `REQUEST_TIMEOUT`, `USE_LITELLM`), message passing, streaming chunk parsing, and the recursive tool-calling loop.

Sources: `[sgpt/handlers/handler.py:1-193]`, `[sgpt/config.py:1-97]()`

---

## LLM Backend Initialization and Client Selection
ShellGPT abstracts LLM integrations via a pluggable completion target. At module load time, `sgpt/handlers/handler.py` reads configuration flags from the global `cfg` singleton (`[sgpt/config.py:97]()`) to determine whether to use the official OpenAI client or LiteLLM.

```mermaid
graph TD
    A["Configuration cfg"] -->|USE_LITELLM=true| B["litellm.completion"]
    A -->|USE_LITELLM=false| C["OpenAI Client chat.completions.create"]
    B --> D["completion Callable"]
    C --> D
```
*Diagram 1: Natural Language Space to Code Entity Space - LLM Client Selection Architecture*

Sources: `[sgpt/handlers/handler.py:13-34]`, `[sgpt/config.py:24-37]()`

### Configuration Properties
The backend initialization relies on the following configurations:
* `USE_LITELLM`: When set to `"true"`, imports `litellm` and assigns `litellm.completion` to the module-level `completion` variable `[sgpt/handlers/handler.py:16-26]()`. Suppresses debug info via `litellm.suppress_debug_info = True` `[sgpt/handlers/handler.py:27]()`.
* `API_BASE_URL`: If set to anything other than `"default"`, configures a custom base URL for the API endpoint (`[sgpt/handlers/handler.py:15]`, `[sgpt/handlers/handler.py:20]()`).
* `REQUEST_TIMEOUT`: Defines the network timeout in seconds passed to the underlying client (`[sgpt/handlers/handler.py:18]()`).

Sources: `[sgpt/handlers/handler.py:13-34]`, `[sgpt/config.py:24-37]()`

---

## Message Construction and Pipeline Execution
The completion request lifecycle is triggered when `Handler.handle` constructs prompt message dictionaries and passes them into `get_completion` (`[sgpt/handlers/handler.py:183-193]()`).

```mermaid
graph TD
    E["Prompt Input"] -->|Handler.handle| F["Handler.make_messages"]
    F --> G["Handler.get_completion"]
    G -->|stream=True| H["completion Callable"]
    H --> I["Stream Generator Chunks"]
```
*Diagram 2: Natural Language Space to Code Entity Space - Message Flow to Completion*

### Function and Tool Control
Before executing the completion request, `get_completion` inspects the active role. If the role corresponds to specialized system modes (`DEFAULT_ROLES.SHELL`, `DEFAULT_ROLES.CODE`, or `DEFAULT_ROLES.DESCRIBE_SHELL`), functions/tools are disabled by setting `functions = None` (`[sgpt/handlers/handler.py:112-116]()`). 

If functions are enabled and present, `additional_kwargs` are populated with:
* `"tool_choice": "auto"`
* `"tools": functions`
* `"parallel_tool_calls": False`

Sources: `[sgpt/handlers/handler.py:103-122]`, `[sgpt/handlers/handler.py:183-193]()`

---

## Streaming Chunk Parsing and Delta Processing
Once the completion generator is invoked with `stream=True`, `get_completion` iterates over incoming chunks (`[sgpt/handlers/handler.py:123-133]()`).

| Client Type | Delta Attribute Access | Tool Call Property Access |
| :--- | :--- | :--- |
| **OpenAI SDK** | `chunk.choices[0].delta` | `tool_call.id`, `tool_call.function.name`, `tool_call.function.arguments` |
| **LiteLLM** | `chunk.choices.get("delta")` (dict) | `tool_call.get("id")`, `tool_call.get("function", {}).get(...)` |

Because LiteLLM returns dictionaries instead of Pydantic models for response deltas, conditional checks handle parsing differences cleanly (`[sgpt/handlers/handler.py:138-154]()`).

Sources: `[sgpt/handlers/handler.py:132-172]()`

---

## Tool-Call Detection and Recursion
When the model response indicates a finish reason of `"tool_calls"`, ShellGPT intercepts the output to execute local tool logic before resuming the completion stream.

```mermaid
graph TD
    J["Stream Chunk"] -->|finish_reason == tool_calls| K["Handler.handle_function_call"]
    K --> L["get_function name execution"]
    L --> M["Append assistant and tool messages"]
    M --> N["Recursive Handler.get_completion call"]
    N -->|caching=False| H["completion Callable"]
```
*Diagram 3: Tool-Call Detection and Recursion Flow*

### Execution Steps
1. **Tool Invocation**: `handle_function_call` logs the tool call, parses JSON arguments, and runs the corresponding local function loader (`[sgpt/handlers/handler.py:64-96]()`).
2. **Message Appending**: Appends both the assistant's tool-call message and the resulting tool output message to the conversation `messages` list (`[sgpt/handlers/handler.py:72-100]()`).
3. **Recursion**: Calls `get_completion` recursively with `caching=False` to send the tool output back to the LLM and stream the final response (`[sgpt/handlers/handler.py:159-166]()`).
4. **Keyboard Interruption**: If a `KeyboardInterrupt` occurs during iteration, the response stream is closed safely (`[sgpt/handlers/handler.py:170-171]()`).

Sources: `[sgpt/handlers/handler.py:64-172]()`

---

# Page: Caching Layer

# Caching Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint_test.yml](.github/workflows/lint_test.yml)
- [sgpt/cache.py](sgpt/cache.py)

</details>



This page documents `sgpt/cache.py`, which implements the response caching mechanism for ShellGPT. The caching layer prevents redundant API calls by storing LLM completions on disk and retrieving them when identical prompts are re-issued.

## Purpose and Scope

The caching system avoids duplicate network round-trips for identical requests. It provides:
- A `Cache` decorator (`sgpt/cache.py:7-62`) that wraps completion functions.
- MD5-based key generation derived from function arguments and keyword arguments (`sgpt/cache.py:31`).
- On-disk storage inside the directory defined by `CACHE_PATH` (`sgpt/cache.py:12-20`).
- Control via a `caching` keyword argument (`sgpt/cache.py:33`).
- Exclusion of responses containing `@FunctionCall` tags (`sgpt/cache.py:40`).
- Automatic pruning of old cache files based on `CACHE_LENGTH` (`sgpt/cache.py:42`).

---

## Architecture & Data Flow

When an LLM completion handler requests a response, the `Cache` decorator intercepts the call, computes an MD5 hash of the inputs, checks for existing cache files, streams or replays the response, and cleans up old cache entries if the total count exceeds the maximum length.

```mermaid
graph TD
    A["Handler Call"] --> B["Cache.__call__ wrapper"]
    B --> C["Generate MD5 hash from args/kwargs"]
    C --> D{"caching=True AND file.exists()?"}
    D -- Yes --> E["Yield cached text from file"]
    D -- No --> F["Execute underlying generator func"]
    F --> G["Accumulate result & yield chunks"]
    G --> H{"'@FunctionCall' in result?"}
    H -- No --> I["Write result to cache file"]
    H -- Yes --> J["Skip caching"]
    I --> K["_delete_oldest_files(self.length)"]
    J --> K
```
*Sources: `sgpt/cache.py:22-44`*

---

## Core Implementation: `Cache` Class

The `Cache` class is a decorator factory initialized with a maximum file length and a directory path (`sgpt/cache.py:7-21`).

### Initialization & Configuration

- `__init__(self, length: int, cache_path: Path)` (`sgpt/cache.py:12-20`): Sets `self.length` and `self.cache_path`, creating the directory if it does not exist using `self.cache_path.mkdir(parents=True, exist_ok=True)`.

### Key Generation and Lookup

- **MD5 Hash Key**: The wrapper skips `args[0]` (usually the `self` reference of the handler) and serializes the remaining `args[1:]` and `kwargs` to JSON via `json.dumps(...)`, then hashes it using `md5(...).hexdigest()` (`sgpt/cache.py:31`).
- **Cache Check**: If `kwargs.pop("caching")` evaluates to `True` and the corresponding file exists on disk, the decorator yields the file contents directly and returns without invoking the underlying function (`sgpt/cache.py:33-35`).

### Execution & Storage Rules

- **Streaming Consumption**: If the cache misses or caching is disabled for the individual call, the wrapper iterates over the underlying generator, accumulates the response, and yields each chunk (`sgpt/cache.py:36-39`).
- **Function Call Exclusion**: Responses containing the string `"@FunctionCall"` are explicitly excluded from being written to disk (`sgpt/cache.py:40-41`). This prevents caching transient tool executions or dynamic state.

### File Pruning

- **`_delete_oldest_files(self, max_files: int)`** (`sgpt/cache.py:47-61`): Lists all files in `self.cache_path`, sorts them by last modification time (`st_mtime`) in ascending order, and unlinks the oldest files if the count exceeds `max_files`.

```mermaid
graph LR
    subcode["sgpt/cache.py"]
    Cache["Cache.__init__"] --> Path["CACHE_PATH"]
    CacheDecorator["Cache.__call__"] --> MD5["md5(args/kwargs)"]
    MD5 --> CheckFile["Check file.exists()"]
    CheckFile --> Prune["_delete_oldest_files()"]
```
*Sources: `sgpt/cache.py:7-62`*

---

## Summary of Configuration Interaction

The caching behavior is directly controlled by options governed by the configuration system (`sgpt/config.py`):
- `CACHE_PATH`: Defines the directory where cache files are written.
- `CACHE_LENGTH` (or `CHAT_CACHE_LENGTH`): Determines the `length` parameter passed to `Cache.__init__`.
- `caching`: A runtime flag passed through keyword arguments to enable or disable cache lookup on a per-request basis.

Sources: `sgpt/cache.py:1-62`

---

# Page: Output Rendering and Printers

# Output Rendering and Printers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sgpt/handlers/handler.py](sgpt/handlers/handler.py)
- [sgpt/printer.py](sgpt/printer.py)

</details>



The output rendering subsystem is responsible for presenting streaming or static LLM completions in the terminal. Implemented in `sgpt/printer.py` and orchestrated via `sgpt/handlers/handler.py`, the system provides abstract base printer definitions alongside specialized renderers for Markdown and plain text formatting.

---

## 1. The `Printer` Base Class

`Printer` is an abstract base class that establishes the interface for rendering text streams (`live_print`) and complete text strings (`static_print`) [sgpt/printer.py:12-21](). It defines a shared `Console` instance from the `rich` library [sgpt/printer.py:13]() and implements a `__call__` method that handles execution branching between live streaming and static rendering [sgpt/printer.py:23-29]().

```mermaid
graph TD
    PrinterClass["Printer (sgpt/printer.py:12)"] -->|implements| MarkdownPrinter["MarkdownPrinter (sgpt/printer.py:32)"]
    PrinterClass -->|implements| RichConsole["Console (rich.console.Console)"]
    PrinterClass -->|implements| TextPrinter["TextPrinter (sgpt/printer.py:78)"]
```

When called with `live=False`, `Printer.__call__` displays a loading indicator (`[bold green]Loading...`) while accumulating the chunk generator into a full completion string before passing it to `static_print` [sgpt/printer.py:26-29]().

Sources: `[sgpt/printer.py:1-30]()`

---

## 2. Markdown Rendering: `MarkdownPrinter`

`MarkdownPrinter` manages real-time Markdown rendering using Rich's `Live` display context [sgpt/printer.py:32-50](). It accepts a code theme, refresh interval, and vertical overflow method upon initialization [sgpt/printer.py:33-42]().

```mermaid
graph TD
    MDPrinter["MarkdownPrinter.live_print (sgpt/printer.py:44)"] -->|iterates chunks| Accumulate["Append chunk to full_completion"]
    Accumulate -->|Check refresh_interval| TimeCheck{Elapsed >= interval?}
    TimeCheck -->|Yes| LiveUpdate["live.update(Markdown, refresh=True)"]
    TimeCheck -->|No| Accumulate
    LiveUpdate -->|Stream finished| FinalUpdate["Final live.update(Markdown, refresh=True)"]
```

During `live_print`, incoming chunks are accumulated into `full_completion` [sgpt/printer.py:52-53](). The renderer throttles UI updates according to `refresh_interval` (or updates immediately if set to `0`) using `rich.live.Live` and `rich.markdown.Markdown` [sgpt/printer.py:54-61](). When the stream completes, a final update forces a full refresh to guarantee rendering integrity [sgpt/printer.py:64-68](). Static printing bypasses the live context and directly prints the markdown content via `self.console.print` [sgpt/printer.py:72-75]().

Sources: `[sgpt/printer.py:32-76]()`

---

## 3. Text Rendering: `TextPrinter`

`TextPrinter` provides plain text and code rendering without Markdown parsing overhead [sgpt/printer.py:78-93](). It uses Typer's `secho` function to output chunks with configured coloring (`self.color`) [sgpt/printer.py:79-86]().

* **`live_print`**: Iterates through the chunk generator, appending to `full_text` and outputting each chunk immediately with `nl=False`, followed by a concluding newline [sgpt/printer.py:82-88]().
* **`static_print`**: Outputs the complete text string with the specified color using `secho` [sgpt/printer.py:91-93]().

Sources: `[sgpt/printer.py:78-93]()`

---

## 4. Printer Selection in `Handler`

The selection between `MarkdownPrinter` and `TextPrinter` is governed by the `Handler` base class properties [sgpt/handlers/handler.py:36-60](). The choice depends on whether the active system role permits Markdown formatting and whether the user explicitly enabled the `--md` flag [sgpt/handlers/handler.py:39-46]().

```mermaid
graph TD
    CLIArgs["User CLI Flag & Role Template"] -->|"--md and APPLY MARKDOWN"| HandlerInit["Handler.__init__ (sgpt/handlers/handler.py:39)"]
    HandlerInit -->|Evaluates self.markdown| HandlerPrinter["Handler.printer property (sgpt/handlers/handler.py:49)"]
    HandlerPrinter -->|Reads config| ConfigValues["MARKDOWN_LIVE_VERTICAL_OVERFLOW & CODE_THEME"]
    ConfigValues -->|self.markdown == True| MDPrinterInstance["MarkdownPrinter (sgpt/printer.py:32)"]
    ConfigValues -->|self.markdown == False| TxtPrinterInstance["TextPrinter (sgpt/printer.py:78)"]
```

The `Handler.printer` property queries configuration settings (`MARKDOWN_LIVE_VERTICAL_OVERFLOW`, `MARKDOWN_LIVE_REFRESH_INTERVAL`, `CODE_THEME`, and `DEFAULT_COLOR`) to instantiate the correct printer dynamically on every invocation [sgpt/handlers/handler.py:49-59]().

Sources: `[sgpt/handlers/handler.py:36-60]`, `[sgpt/printer.py:1-93]()`

---

# Page: Core Components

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

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sgpt/__init__.py](sgpt/__init__.py)
- [sgpt/app.py](sgpt/app.py)
- [sgpt/utils.py](sgpt/utils.py)

</details>



This page documents the `sgpt` CLI in detail: how the process is initialized, every flag and option accepted by `main()` in `sgpt/app.py`, input validation rules, stdin processing via the `__sgpt__eof__` sentinel, `--editor` mode, handler dispatch, and the post-completion shell interaction loop.

For details on the handler classes invoked after argument parsing, see [Handler System](#3.3). For the role selection logic triggered by `--shell`, `--code`, etc., see [Role System](#3.4). For the configuration values that supply option defaults, see [Configuration System](#3.2).

Sources: [sgpt/app.py:27-276](), [sgpt/__init__.py:1-2]()

---

## Entry Point and Process Flow

The `sgpt` executable entry point is defined in package initialization and resolves to `entry_point()` which wraps `main()` using Typer. It is also exported from the package as `cli` in `sgpt/__init__.py`.

The diagram below bridges natural language concepts from shell invocation down to specific Python code entities in `sgpt/app.py` and `sgpt/utils.py`.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        CLI["Terminal User Input"]
        Validation["Argument Validation"]
        PromptInput["Prompt Gathering"]
        Execution["Command Execution Loop"]
    end

    subgraph "Code Entity Space"
        Entry["entry_point() / typer.run(main)\nsgpt/app.py"]
        Main["main()\nsgpt/app.py:27"]
        StdinCheck["sys.stdin.isatty()\nsgpt/app.py:159"]
        Editor["get_edited_prompt()\nsgpt/utils.py:14"]
        Mutex["UsageError checks\nsgpt/app.py:189"]
        Handlers["ReplHandler / ChatHandler / DefaultHandler\nsgpt/handlers/"]
        InteractionLoop["run_command()\nsgpt/utils.py:36"]
    end

    CLI --> Entry --> Main
    Main --> StdinCheck
    Main --> Editor
    Main --> Mutex
    Mutex --> Handlers
    Handlers --> InteractionLoop
```

Sources: [sgpt/app.py:27-276](), [sgpt/utils.py:14-53](), [sgpt/__init__.py:1-2]()

---

## All Options and Arguments

The `main()` function is defined at `sgpt/app.py:27-158()`. Options are grouped into positional arguments, general options, assistance options, chat options, role options, and hidden options.

### Positional Argument

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `prompt` | `str` | `""` | The prompt text. Can also come from stdin or `--editor`. [sgpt/app.py:28-32]() |

### General Options

| Flag | Type | Default | Notes |
|------|------|---------|-------|
| `--model` | `TEXT` | `cfg.get("DEFAULT_MODEL")` | Large language model to use. [sgpt/app.py:33-36]() |
| `--temperature` | `FLOAT` | `cfg.get("DEFAULT_TEMPERATURE")` | Randomness of output (range `0.0–2.0`). [sgpt/app.py:37-42]() |
| `--top-p` | `FLOAT` | `1.0` | Limits highest probable tokens (`0.0–1.0`). [sgpt/app.py:43-48]() |
| `--md` / `--no-md` | `bool` | `cfg.get("PRETTIFY_MARKDOWN") == "true"` | Prettify markdown output. [sgpt/app.py:49-52]() |
| `--editor` | `bool` | `False` | Open `$EDITOR` to provide a prompt. [sgpt/app.py:84-87]() |
| `--cache` / `--no-cache` | `bool` | `True` | Cache completion results. [sgpt/app.py:88-91]() |
| `--version` | `bool` | `False` | Show version via `get_sgpt_version`. [sgpt/app.py:92-97]() |

### Assistance Options

| Flag | Short | Type | Default | Notes |
|------|-------|------|---------|-------|
| `--shell` | `-s` | `bool` | `False` | Generate and execute shell commands. [sgpt/app.py:53-59]() |
| `--interaction` / `--no-interaction` | — | `bool` | `cfg.get("SHELL_INTERACTION") == "true"` | Interactive mode for `--shell`. [sgpt/app.py:60-64]() |
| `--describe-shell` | `-d` | `bool` | `False` | Describe a shell command. [sgpt/app.py:65-71]() |
| `--code` | `-c` | `bool` | `False` | Generate only code. [sgpt/app.py:72-78]() |
| `--functions` / `--no-functions` | — | `bool` | `cfg.get("OPENAI_USE_FUNCTIONS") == "true"` | Allow function calls. [sgpt/app.py:79-83]() |

### Chat Options

| Flag | Short | Type | Default | Notes |
|------|-------|------|---------|-------|
| `--chat` | — | `TEXT` | `None` | Follow conversation with id (`"temp"` for quick session). [sgpt/app.py:98-102]() |
| `--repl` | — | `TEXT` | `None` | Start a REPL session. [sgpt/app.py:103-107]() |
| `--show-chat` | — | `TEXT` | `None` | Show all messages from provided chat id. [sgpt/app.py:108-112]() |
| `--list-chats` | `-lc` | `bool` | `False` | List all existing chat IDs via `ChatHandler.list_ids`. [sgpt/app.py:113-120]() |

### Role Options

| Flag | Short | Type | Default | Notes |
|------|-------|------|---------|-------|
| `--role` | — | `TEXT` | `None` | System role for GPT model. [sgpt/app.py:121-125]() |
| `--create-role` | — | `TEXT` | `None` | Create role via `SystemRole.create`. [sgpt/app.py:126-131]() |
| `--show-role` | — | `TEXT` | `None` | Show role via `SystemRole.show`. [sgpt/app.py:132-137]() |
| `--list-roles` | `-lr` | `bool` | `False` | List roles via `SystemRole.list`. [sgpt/app.py:138-145]() |

### Hidden Options

| Flag | Callback | Purpose |
|------|----------|---------|
| `--install-integration` | `install_shell_integration` | Installs shell integration for ZSH/Bash. [sgpt/app.py:146-151]() |
| `--install-functions` | `inst_funcs` | Installs default functions. [sgpt/app.py:152-157]() |

Sources: [sgpt/app.py:27-158](), [sgpt/utils.py:90-95]()

---

## Validation and Mutual-Exclusion Rules

Explicit validation checks are performed in `main()` at `sgpt/app.py:189-198()` before dispatching to handlers:

| Rule | Code Location | Exception | Error Message |
|------|---------------+-----------|---------------|
| Single Assistance Mode | [sgpt/app.py:189-192]() | `UsageError` | `"Only one of --shell, --describe-shell, and --code options can be used at a time."` |
| Mutually Exclusive Chat/REPL | [sgpt/app.py:194-195]() | `UsageError` | `"--chat and --repl options cannot be used together."` |
| Editor vs Stdin Isolation | [sgpt/app.py:197-198]() | `UsageError` | `"--editor option cannot be used with stdin input."` |

Sources: [sgpt/app.py:189-198]()

---

## Stdin Handling and the `__sgpt__eof__` Sentinel

When `sys.stdin.isatty()` is `False`, `main()` consumes input from `sys.stdin` until it encounters the sentinel string `__sgpt__eof__` or reaches EOF [sgpt/app.py:159-175()]. 

After reading, `sys.stdin` is re-assigned to `/dev/tty` (on POSIX) or `CON` (on Windows) to allow interactive sub-prompts or REPL loops to read user keyboard input [sgpt/app.py:177-184()].

```mermaid
flowchart TD
    subgraph "Stdin Processing Pipeline"
    Start["sys.stdin.isatty() == False\nsgpt/app.py:159"] --> ReadLoop["Iterate sys.stdin lines\nsgpt/app.py:171"]
    ReadLoop --> CheckSentinel{"'__sgpt__eof__' in line?"}
    CheckSentinel -- "yes" --> Break["Stop reading initial context\nsgpt/app.py:172"]
    CheckSentinel -- "no" --> Accumulate["Append to stdin buffer\nsgpt/app.py:174"]
    Break --> Merge["prompt = stdin + prompt\nsgpt/app.py:175"]
    Accumulate --> ReadLoop
    Merge --> ReassignTTY["sys.stdin = open('/dev/tty' or 'CON')\nsgpt/app.py:177"]
    ReassignTTY --> Proceed["Proceed to handler dispatch"]
    end
```

Sources: [sgpt/app.py:159-184]()

---

## The `--editor` Mode

When `--editor` is specified, `get_edited_prompt()` in `sgpt/utils.py:14-33()` is invoked:
1. Creates a temporary file using `NamedTemporaryFile` [sgpt/utils.py:21-23()].
2. Executes the editor command from `os.environ.get("EDITOR", "vim")` via `os.system` [sgpt/utils.py:24-26()].
3. Reads the file contents upon editor exit [sgpt/utils.py:27-29()].
4. Cleans up the temporary file and returns the string prompt [sgpt/utils.py:30-33()].

Sources: [sgpt/utils.py:14-33](), [sgpt/app.py:200-201]()

---

## Handler Dispatch and Shell Interaction Loop

After prompt resolution and validation, `main()` instantiates role configurations and dispatches to either `ReplHandler`, `ChatHandler`, or `DefaultHandler` [sgpt/app.py:203-239()]. If `--shell` and `--interaction` are active, a post-completion loop executes `run_command()` [sgpt/app.py:241-268(), sgpt/utils.py:36-53()].

Sources: [sgpt/app.py:203-268](), [sgpt/utils.py:36-53]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sgpt/config.py](sgpt/config.py)

</details>



This page covers the `Config` class, the `cfg` singleton, the `.sgptrc` file format, all recognized configuration keys, environment variable override precedence, and the first-run and upgrade behavior. For how configuration values are consumed by the CLI at startup, see [Command-Line Interface](#3.1). For how `ROLE_STORAGE_PATH` is used by the role system, see [Role System](#3.4).

---

## Overview

All runtime configuration for `sgpt` is managed by a single module: [sgpt/config.py](). The module defines:

- A set of module-level path constants (e.g. `SHELL_GPT_CONFIG_PATH`, `ROLE_STORAGE_PATH`) [sgpt/config.py:9-15]()
- A `DEFAULT_CONFIG` dictionary with defaults for every recognized key [sgpt/config.py:18-46]()
- A `Config` class (a `dict` subclass) that reads and writes the `.sgptrc` file [sgpt/config.py:49-94]()
- A module-level `cfg` singleton that is imported by every other module that needs configuration [sgpt/config.py:97]()

Sources: [sgpt/config.py:1-97]()

---

## File System Layout

**Config directory:** `~/.config/shell_gpt/` (derived from `$HOME` at import time) [sgpt/config.py:9-10]()

| Constant | Value | Description |
|---|---|---|
| `CONFIG_FOLDER` | `~/.config` | Base XDG config directory [sgpt/config.py:9]() |
| `SHELL_GPT_CONFIG_FOLDER` | `~/.config/shell_gpt/` | ShellGPT config root [sgpt/config.py:10]() |
| `SHELL_GPT_CONFIG_PATH` | `~/.config/shell_gpt/.sgptrc` | Main config file [sgpt/config.py:11]() |
| `ROLE_STORAGE_PATH` | `~/.config/shell_gpt/roles/` | JSON role definitions [sgpt/config.py:12]() |
| `FUNCTIONS_PATH` | `~/.config/shell_gpt/functions/` | User-defined LLM function modules [sgpt/config.py:13]() |
| `CHAT_CACHE_PATH` | `<tmpdir>/chat_cache/` | Per-session chat history (default) [sgpt/config.py:14]() |
| `CACHE_PATH` | `<tmpdir>/cache/` | LLM response cache (default) [sgpt/config.py:15]() |

The `CHAT_CACHE_PATH` and `CACHE_PATH` defaults use `tempfile.gettempdir()`. Both can be overridden to persistent locations via the config file or environment variables [sgpt/config.py:20-21]().

Sources: [sgpt/config.py:9-15](), [sgpt/config.py:20-21]()

---

## The `.sgptrc` File Format

The `.sgptrc` file is a plain key-value text file. Each non-blank, non-comment line is parsed as `KEY=VALUE` [sgpt/config.py:82-87](). Lines starting with `#` are ignored during reads but are not written back [sgpt/config.py:85]().

```
OPENAI_API_KEY=sk-...
DEFAULT_MODEL=gpt-5.4-mini
CHAT_CACHE_PATH=/tmp/shell_gpt/chat_cache
CACHE_LENGTH=100
```

The `_read()` method splits each line on the **first** `=` character only, so values that contain `=` (e.g. base64-encoded API keys) are handled correctly [sgpt/config.py:86]().

Sources: [sgpt/config.py:82-88]()

---

## DEFAULT_CONFIG Keys

`DEFAULT_CONFIG` is populated at import time [sgpt/config.py:18-46](). Each value is resolved by checking its corresponding environment variable first, then falling back to a hard-coded default.

| Key | Default value | Environment variable | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | *(prompted on first run)* | `OPENAI_API_KEY` | API key for OpenAI or compatible backend [sgpt/config.py:65-67]() |
| `API_BASE_URL` | `"default"` | `API_BASE_URL` | Backend base URL. `"default"` resolves URL based on model [sgpt/config.py:35]() |
| `DEFAULT_MODEL` | `"gpt-5.4-mini"` | `DEFAULT_MODEL` | LLM model name passed to the API [sgpt/config.py:25]() |
| `DEFAULT_TEMPERATURE` | `0.0` | `DEFAULT_TEMPERATURE` | Sampling temperature for model requests [sgpt/config.py:26]() |
| `DEFAULT_COLOR` | `"magenta"` | `DEFAULT_COLOR` | Terminal color for shell/code output [sgpt/config.py:27]() |
| `DEFAULT_EXECUTE_SHELL_CMD` | `"false"` | `DEFAULT_EXECUTE_SHELL_CMD` | Auto-execute shell commands without prompting [sgpt/config.py:29]() |
| `REQUEST_TIMEOUT` | `60` | `REQUEST_TIMEOUT` | HTTP request timeout in seconds [sgpt/config.py:24]() |
| `CHAT_CACHE_PATH` | `<tmpdir>/chat_cache` | `CHAT_CACHE_PATH` | Directory for chat session history files [sgpt/config.py:20]() |
| `CHAT_CACHE_LENGTH` | `100` | `CHAT_CACHE_LENGTH` | Max messages stored per chat session [sgpt/config.py:22]() |
| `CACHE_PATH` | `<tmpdir>/cache` | `CACHE_PATH` | Directory for LLM response cache files [sgpt/config.py:21]() |
| `CACHE_LENGTH` | `100` | `CHAT_CACHE_LENGTH` | Max number of cached LLM responses [sgpt/config.py:23]() |
| `ROLE_STORAGE_PATH` | `~/.config/shell_gpt/roles` | `ROLE_STORAGE_PATH` | Directory containing role JSON files [sgpt/config.py:28]() |
| `OPENAI_FUNCTIONS_PATH` | `~/.config/shell_gpt/functions` | `OPENAI_FUNCTIONS_PATH` | Directory for user LLM function modules [sgpt/config.py:32]() |
| `OPENAI_USE_FUNCTIONS` | `"true"` | `OPENAI_USE_FUNCTIONS` | Enable/disable LLM function calling [sgpt/config.py:33]() |
| `SHOW_FUNCTIONS_OUTPUT` | `"false"` | `SHOW_FUNCTIONS_OUTPUT` | Print function call output to terminal [sgpt/config.py:34]() |
| `DISABLE_STREAMING` | `"false"` | `DISABLE_STREAMING` | Disable streaming; wait for full response [sgpt/config.py:30]() |
| `CODE_THEME` | `"dracula"` | `CODE_THEME` | Pygments theme for markdown code blocks [sgpt/config.py:31]() |
| `PRETTIFY_MARKDOWN` | `"true"` | `PRETTIFY_MARKDOWN` | Enable markdown rendering via `MarkdownPrinter` [sgpt/config.py:36]() |
| `USE_LITELLM` | `"false"` | `USE_LITELLM` | Route requests through LiteLLM (for local models) [sgpt/config.py:37]() |
| `SHELL_INTERACTION` | `"true"` | `SHELL_INTERACTION ` | Enable `[E]xecute/[D]escribe/[A]bort` prompt in shell mode [sgpt/config.py:38]() |
| `MARKDOWN_LIVE_VERTICAL_OVERFLOW` | `"visible"` | `MARKDOWN_LIVE_VERTICAL_OVERFLOW` | Vertical overflow behavior for Rich Live rendering [sgpt/config.py:39-41]() |
| `MARKDOWN_LIVE_REFRESH_INTERVAL` | `"0"` | `MARKDOWN_LIVE_REFRESH_INTERVAL` | Refresh interval for Rich Live rendering [sgpt/config.py:42]() |
| `OS_NAME` | `"auto"` | `OS_NAME` | OS name injected into shell role; `"auto"` = detect at runtime [sgpt/config.py:43]() |
| `SHELL_NAME` | `"auto"` | `SHELL_NAME` | Shell name injected into shell role; `"auto"` = detect at runtime [sgpt/config.py:44]() |

> **Note:** There is a trailing space in the environment variable name for `SHELL_INTERACTION` (`"SHELL_INTERACTION "`) in the source [sgpt/config.py:38](). The environment variable `SHELL_INTERACTION` (without trailing space) is the intended override.

Sources: [sgpt/config.py:18-46]()

---

## The `Config` Class

`Config` is defined in [sgpt/config.py:49-94]() and subclasses `dict`. Its constructor accepts a `config_path: Path` and keyword arguments for defaults.

### Initialization Flow

The diagram below bridges natural language configuration management concepts to the specific methods and classes in [sgpt/config.py]().

Title: Config Class Initialization Flow

```mermaid
flowchart TD
    A["Config.__init__(config_path: Path, **defaults: Any) [sgpt/config.py:50]"]
    B{"self._exists [sgpt/config.py:53]"}
    C["_read() [sgpt/config.py:82]"]
    D{"any key in defaults not in self? [sgpt/config.py:57]"}
    E["self[key] = value [sgpt/config.py:59]"]
    F["_write() [sgpt/config.py:61]"]
    G{"defaults.get('OPENAI_API_KEY')\nor os.getenv('OPENAI_API_KEY')? [sgpt/config.py:65]"}
    H["getpass() prompt [sgpt/config.py:66]"]
    I["super().__init__(**defaults) [sgpt/config.py:68]"]
    J["_write() [sgpt/config.py:69]"]
    K["Config Instance Ready [sgpt/config.py:49]"]

    A --> B
    B -->|"yes"| C
    C --> D
    D -->|"yes"| E
    E --> F
    F --> K
    D -->|"no"| K
    B -->|"no (first run)"| G
    G -->|"no API key found"| H
    H --> I
    G -->|"key already set"| I
    I --> J
    J --> K
```

Sources: [sgpt/config.py:49-70]()

### Key Lookup: `Config.get()`

The `get()` method in [sgpt/config.py:89-94]() overrides `dict.get` to enforce environment variable priority:

```python
value = os.getenv(key) or super().get(key)
if not value:
    raise UsageError(f"Missing config key: {key}")
return value
```

This means **environment variables always take precedence** over values in `.sgptrc`, regardless of what is written to the file [sgpt/config.py:90-91](). The `.sgptrc` value acts as a persistent default that is only used when the environment variable is absent.

Sources: [sgpt/config.py:89-94]()

---

## Value Resolution Precedence

The full precedence chain for resolving any config value follows a clear hierarchy from runtime overrides to persisted defaults and hardcoded fallbacks.

Title: Config Value Resolution Precedence Flow

```mermaid
flowchart LR
    env["os.getenv(key) [sgpt/config.py:91]"]
    sgptrc["super().get(key) [.sgptrc] [sgpt/config.py:91]"]
    default["DEFAULT_CONFIG [sgpt/config.py:18]"]
    error["click.UsageError [sgpt/config.py:93]"]

    env -->|"present"| resolved["Resolved Value [sgpt/config.py:94]"]
    env -->|"absent"| sgptrc
    sgptrc -->|"key present"| resolved
    sgptrc -->|"key absent"| default
    default -->|"present"| resolved
    default -->|"absent"| error
```

Sources: [sgpt/config.py:18-46](), [sgpt/config.py:89-94]()

---

## First-Run Behavior

When `.sgptrc` does not exist:

1. `config_path.parent.mkdir(parents=True, exist_ok=True)` creates `~/.config/shell_gpt/` [sgpt/config.py:63]().
2. If `OPENAI_API_KEY` is not present in `defaults` and is not set as an environment variable, `getpass()` prompts the user interactively [sgpt/config.py:65-67]().
3. The full `defaults` dictionary (including the entered key) is written to `.sgptrc` via `_write()` [sgpt/config.py:68-69]().

Running `sgpt` for the first time with `OPENAI_API_KEY` set in the environment skips the interactive prompt entirely and writes all other defaults to the file without persisting the key [sgpt/config.py:65]().

Sources: [sgpt/config.py:62-70]()

---

## Upgrade Behavior: Automatic Key Merging

When `.sgptrc` already exists but a new version of `sgpt` adds new keys to `DEFAULT_CONFIG`, those keys are automatically added to the existing config file on the next run [sgpt/config.py:53-61]():

1. `_read()` loads the existing file into `self` [sgpt/config.py:54]().
2. The constructor iterates over `defaults`; any key not yet in `self` is inserted with its default value [sgpt/config.py:56-59]().
3. If any new keys were inserted, `_write()` persists the updated config back to disk [sgpt/config.py:60-61]().

Users who upgrade `sgpt` never need to manually edit `.sgptrc` to add new keys — the merge happens silently on first use after upgrade.

Sources: [sgpt/config.py:53-61]()

---

## The `cfg` Singleton

[sgpt/config.py:97]() instantiates the singleton at module import time:

```python
cfg = Config(SHELL_GPT_CONFIG_PATH, **DEFAULT_CONFIG)
```

Every module that needs a configuration value imports `cfg` directly. The following diagram maps system subsystems to the `cfg` singleton and codebase entities.

Title: Config Singleton Consumers Architecture

```mermaid
graph TD
    cfg["Config singleton\nsgpt/config.py:97"]

    app["sgpt/app.py\nmain() / entry_point()\nreads DEFAULT_MODEL, DEFAULT_COLOR"]
    handler["sgpt/handlers/handler.py\nHandler.get_completion()\nreads OPENAI_API_KEY, API_BASE_URL, USE_LITELLM, DISABLE_STREAMING"]
    role["sgpt/role.py\nSystemRole\nreads ROLE_STORAGE_PATH, OS_NAME, SHELL_NAME"]
    func["sgpt/function.py\nget_openai_schemas()\nreads OPENAI_FUNCTIONS_PATH, OPENAI_USE_FUNCTIONS"]
    cache["sgpt/cache.py\nCache decorator\nreads CACHE_PATH, CACHE_LENGTH"]

    cfg --> app
    cfg --> handler
    cfg --> role
    cfg --> func
    cfg --> cache
```

Sources: [sgpt/config.py:97]()

---

## Docker and Container Overrides

When running inside a container, the `.sgptrc` file may not exist or may be irrelevant. All config values can be supplied entirely through environment variables, which take precedence over the file [sgpt/config.py:90-91]().

| Environment variable | Typical Docker value |
|---|---|
| `OPENAI_API_KEY` | Passed via `--env` |
| `OS_NAME` | `$(uname -s)` |
| `SHELL_NAME` | `$(echo $SHELL)` |
| `DEFAULT_MODEL` | e.g. `ollama/mistral:7b-...` |
| `API_BASE_URL` | e.g. `http://10.10.10.10:11434` |
| `USE_LITELLM` | `true` |
| `SHELL_INTERACTION` | `false` |
| `PRETTIFY_MARKDOWN` | `false` |

Because `Config.get()` checks `os.getenv()` first [sgpt/config.py:91](), none of these require modifying or mounting a `.sgptrc` file.

Sources: [sgpt/config.py:89-94]()

---

# Page: Handler System

# Handler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sgpt/handlers/__init__.py](sgpt/handlers/__init__.py)
- [sgpt/handlers/chat_handler.py](sgpt/handlers/chat_handler.py)
- [sgpt/handlers/default_handler.py](sgpt/handlers/default_handler.py)
- [sgpt/handlers/handler.py](sgpt/handlers/handler.py)
- [sgpt/handlers/repl_handler.py](sgpt/handlers/repl_handler.py)

</details>



## Purpose and Scope

The Handler System processes user prompts through LLM APIs and produces terminal output. It provides a unified interface across three usage modes: one-shot completions, persistent chat sessions, and interactive REPL loops. The system also manages streaming, caching, tool call processing, and output formatting.

For overall architecture context, see page 2 (Architecture Overview). For the Role System that handlers rely on, see page 3.4. For the Function Calling System invoked by tool calls, see page 3.5.

Sources: [sgpt/handlers/handler.py:35-189]()

## Handler Architecture and Class Hierarchy

The four handler classes form a single inheritance chain defined across module files in `sgpt/handlers/`. Each layer adds specialized behavior on top of the base class.

```mermaid
classDiagram
    direction TB
    class Handler {
        +Cache cache
        +SystemRole role
        +bool markdown
        +Printer printer
        +make_messages(str prompt) List
        +handle_function_call(List messages, str tool_call_id, str name, str arguments) Generator
        +get_completion(str model, float temperature, float top_p, List messages, List functions) Generator
        +handle(str prompt, str model, float temperature, float top_p, bool caching, List functions) str
    }

    class DefaultHandler {
        +make_messages(str prompt) List
    }

    class ChatHandler {
        +ChatSession chat_session
        +str chat_id
        +initiated bool
        +is_same_role bool
        +initial_message(str chat_id) str
        +validate()
        +make_messages(str prompt) List
        +get_completion(**kwargs) Generator
        +handle(**kwargs) str
        +list_ids(str value)
        +show_messages(str chat_id, bool markdown)
    }

    class ReplHandler {
        +handle(str init_prompt, **kwargs)
        +_get_multiline_input() str
    }

    class ChatSession {
        +int length
        +Path storage_path
        +exists(str chat_id) bool
        +get_messages(str chat_id) List
        +list() List
        +invalidate(str chat_id)
        -_read(str chat_id) List
        -_write(List messages, str chat_id)
    }

    Handler <|-- DefaultHandler : "inherits"
    Handler <|-- ChatHandler : "inherits"
    ChatHandler <|-- ReplHandler : "inherits"
    ChatHandler *-- ChatSession : "class-level instance"
```

*Diagram 1: Handler Class Hierarchy bridging architectural roles to Python classes (`Handler`, `DefaultHandler`, `ChatHandler`, `ReplHandler`, `ChatSession`).*

Sources: [sgpt/handlers/handler.py:35-189](), [sgpt/handlers/default_handler.py:12-22](), [sgpt/handlers/chat_handler.py:98-177](), [sgpt/handlers/repl_handler.py:13-66]()

## Handler Selection

`app.py` instantiates one of the three handler classes depending on which command-line flags the user passes.

| CLI Flag / Invocation Mode | Handler Class | File Path & Definition |
|---|---|---|
| `--chat <id>` | `ChatHandler` | [sgpt/handlers/chat_handler.py:98]() |
| `--repl <id>` | `ReplHandler` | [sgpt/handlers/repl_handler.py:13]() |
| _Default (one-shot)_ | `DefaultHandler` | [sgpt/handlers/default_handler.py:12]() |

Sources: [sgpt/handlers/default_handler.py:12-22](), [sgpt/handlers/chat_handler.py:98-109](), [sgpt/handlers/repl_handler.py:13-16]()

## Base Handler (`Handler`)

`Handler` is defined in [sgpt/handlers/handler.py:35-189](). It serves as an abstract base class; subclasses must implement `make_messages`.

### LLM Client Initialization

At module import time, `sgpt/handlers/handler.py` inspects the `USE_LITELLM` configuration key and initializes the completion backend:

- If `USE_LITELLM == "true"`: `completion = litellm.completion` [sgpt/handlers/handler.py:23-26]().
- Otherwise: an `OpenAI` client is constructed and `completion = client.chat.completions.create` [sgpt/handlers/handler.py:29-32]().

```mermaid
flowchart TD
    cfgread["cfg.get('USE_LITELLM')"]
    cfgread -->|"== 'true'"| litellm["litellm.completion"]
    cfgread -->|"else"| openai["OpenAI client.chat.completions.create"]
    litellm & openai --> completion["Handler.completion callable"]
```

Sources: [sgpt/handlers/handler.py:11-34]()

### Instance Attributes

| Attribute | Type | Source / Initializer |
|---|---|---|
| `role` | `SystemRole` | Constructor argument [sgpt/handlers/handler.py:38-40]() |
| `markdown` | `bool` | `True` only if role contains `"APPLY MARKDOWN"` and argument `markdown=True` [sgpt/handlers/handler.py:46]() |
| `printer` | `MarkdownPrinter` or `TextPrinter` | Property returning printer instance based on `self.markdown` [sgpt/handlers/handler.py:50-59]() |
| `base_url` | `str \| None` | Evaluated from `cfg.get("API_BASE_URL")` [sgpt/handlers/handler.py:42-43]() |
| `timeout` | `int` | Evaluated from `cfg.get("REQUEST_TIMEOUT")` [sgpt/handlers/handler.py:44]() |

Sources: [sgpt/handlers/handler.py:38-59]()

### Caching via `Cache` Decorator

`Handler` maintains a class-level `Cache` instance [sgpt/handlers/handler.py:36](). Its `get_completion` method is decorated with `@cache` [sgpt/handlers/handler.py:102](). The `Cache` class (in [sgpt/cache.py:7-61]()) wraps completion requests to:
1. Compute an MD5 hash key from arguments [sgpt/cache.py:31]().
2. If `caching=True` and cache file exists, yield cached text [sgpt/cache.py:33-35]().
3. Otherwise, stream responses from the LLM and write output to disk [sgpt/cache.py:36-41]().
4. Responses involving `@FunctionCall` bypass caching [sgpt/cache.py:40-41]().

Sources: [sgpt/cache.py:7-61](), [sgpt/handlers/handler.py:36-36](), [sgpt/handlers/handler.py:102-102]()

### `handle_function_call`

When the LLM response returns a `finish_reason == "tool_calls"`, `get_completion` invokes `handle_function_call` [sgpt/handlers/handler.py:155-158](). This function:

1. Appends an `assistant` message containing the tool call payload to `messages` [sgpt/handlers/handler.py:72-84]().
2. Yields a formatted annotation `` > @FunctionCall `name(args)` `` [sgpt/handlers/handler.py:89-91]().
3. Executes the requested tool via `get_function(name)(**dict_args)` [sgpt/handlers/handler.py:93]().
4. Appends a `tool` role message containing the execution result [sgpt/handlers/handler.py:98-100]().

Following execution, `get_completion` recursively invokes itself to forward tool outputs back to the LLM [sgpt/handlers/handler.py:159-166]().

Sources: [sgpt/handlers/handler.py:64-167]()

## Request Lifecycle and Completion Pipeline

```mermaid
sequenceDiagram
    participant app as "CLI Entrypoint"
    participant h as "Handler.handle()"
    participant mm as "Handler.make_messages()"
    participant cache as "Cache.__call__()"
    participant llm as "completion()"
    participant printer as "Printer.__call__()"

    app->>h: "handle(prompt, model, temperature, top_p, caching, functions)"
    h->>mm: "make_messages(prompt.strip())"
    mm-->>h: "List[Dict[str, str]] messages"
    h->>cache: "get_completion(model, temp, top_p, messages, functions, caching)"
    alt "Cache hit & caching=True"
        cache-->>h: "yield cached response text"
    else "Cache miss / bypass"
        cache->>llm: "completion(model, messages, stream=True, ...)"
        llm-->>cache: "streaming chunks (delta)"
        cache-->>h: "yield tokens; persist to cache"
    end
    h->>printer: "printer(generator, streaming)"
    printer-->>app: "rendered terminal output"
```

*Diagram 2: Completion Pipeline and Request Lifecycle bridging execution flow to methods (`Handler.handle`, `Handler.make_messages`, `Cache.__call__`, `completion`).*

Sources: [sgpt/handlers/handler.py:103-189](), [sgpt/cache.py:30-43]()

## Handler Types

### `DefaultHandler`

`DefaultHandler` [sgpt/handlers/default_handler.py:12-22]() implements non-chat, one-shot completions. Its `make_messages` method constructs a list with a `system` role message (derived from the `SystemRole`) followed by a `user` role message.

Sources: [sgpt/handlers/default_handler.py:12-22]()

### `ChatHandler`

`ChatHandler` [sgpt/handlers/chat_handler.py:98-177]() manages stateful, multi-turn conversations backed by `ChatSession`.

#### Role Validation (`validate`)
The `validate` method [sgpt/handlers/chat_handler.py:150-164]() ensures conversation consistency:
1. If an existing chat session is re-opened without a specified role, it adopts the role stored in the session history [sgpt/handlers/chat_handler.py:155-157]().
2. If the user attempts to initiate or continue an existing session with a conflicting role, it raises a `UsageError` [sgpt/handlers/chat_handler.py:159-163]().

#### `ChatSession` Persistence
`ChatSession` [sgpt/handlers/chat_handler.py:19-96]() acts as a decorator wrapping `get_completion`:
- **Read**: Loads conversation history from `CHAT_CACHE_PATH / chat_id` [sgpt/handlers/chat_handler.py:65-70]().
- **Write**: Truncates history to maintain a maximum length of `CHAT_CACHE_LENGTH` while preserving the initial system role message [sgpt/handlers/chat_handler.py:72-78]().

Sources: [sgpt/handlers/chat_handler.py:19-177]()

### `ReplHandler`

`ReplHandler` [sgpt/handlers/repl_handler.py:13-66]() provides an interactive Read-Eval-Print Loop.

```mermaid
flowchart TD
    promptinput["typer.prompt('>>>')"] --> checkmulti{"prompt == '\"\"\"'?"}
    checkmulti -->|"yes"| multiline["_get_multiline_input()\ncollect lines until '\"\"\"'"]
    checkmulti -->|"no"| checkexit{"prompt == 'exit()'?"}
    checkexit -->|"yes"| exitsession["raise typer.Exit()"]
    checkexit -->|"no"| checkshell{"role == SHELL\nand prompt == 'e'?"}
    checkshell -->|"yes"| runshell["run_command(full_completion)"]
    checkshell -->|"no"| checkdesc{"role == SHELL\nand prompt == 'd'?"}
    checkdesc -->|"yes"| rundesc["DefaultHandler(DESCRIBE_SHELL).handle(full_completion)"]
    checkdesc -->|"no"| runchat["ChatHandler.handle(prompt=prompt)\nstores response in full_completion"]
```

#### Shell REPL Mode Features
When running in `SHELL` role REPL mode:
- Typing `e` executes the last generated command string via `run_command` [sgpt/handlers/repl_handler.py:56-59]().
- Typing `d` invokes `DefaultHandler` with the `DESCRIBE_SHELL` role to explain the last generated command [sgpt/handlers/repl_handler.py:61-64]().

Sources: [sgpt/handlers/repl_handler.py:13-66](), [sgpt/utils.py:36-53]()

## Configuration Keys Used by Handlers

| Config Key | Used By | Purpose |
|---|---|---|
| `USE_LITELLM` | `handler.py` | Selects between OpenAI client and LiteLLM [sgpt/handlers/handler.py:16]() |
| `API_BASE_URL` | `handler.py` | Configures custom API endpoint URL [sgpt/handlers/handler.py:15]() |
| `REQUEST_TIMEOUT` | `handler.py` | Sets HTTP request timeout in seconds [sgpt/handlers/handler.py:18]() |
| `CACHE_PATH` | `Handler` (`Cache`) | Directory path for response cache storage [sgpt/handlers/handler.py:37]() |
| `CHAT_CACHE_LENGTH` | `ChatSession` | Maximum number of messages preserved in chat history [sgpt/handlers/chat_handler.py:15]() |
| `CHAT_CACHE_PATH` | `ChatSession` | Directory path for chat session JSON files [sgpt/handlers/chat_handler.py:16]() |
| `SHOW_FUNCTIONS_OUTPUT` | `Handler` | Controls whether tool execution output is printed [sgpt/handlers/handler.py:94]() |

Sources: [sgpt/handlers/handler.py:15-37](), [sgpt/handlers/chat_handler.py:15-16](), [sgpt/cache.py:12-20]()

---

# Page: Role System

# Role System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sgpt/role.py](sgpt/role.py)
- [tests/test_roles.py](tests/test_roles.py)

</details>



## Overview

The Role System controls what system prompt is sent to the LLM for each request. It is implemented in `sgpt/role.py` and exposes two main classes: `SystemRole` and `DefaultRoles`.

- `SystemRole` ([sgpt/role.py:47-167]()) — manages creation, storage, retrieval, and deletion of role definitions as JSON files on disk.
- `DefaultRoles` ([sgpt/role.py:169-188]()) — an `Enum` that names the four built-in roles and provides the `check_get()` factory used by the CLI to select a role from flags.

Roles are passed to handlers as the first argument; handlers embed the resolved `SystemRole.role` string as the system message in every LLM request.

Sources: [sgpt/role.py:47-188]()

## SystemRole Class

**`SystemRole`** ([sgpt/role.py:47-167]()) is the central class. It handles both the logical representation of a role and the physical storage in the filesystem.

```mermaid
classDiagram
    class SystemRole {
        +Path storage
        +str name
        +str role
        +__init__(name, role, variables)
        +create_defaults()$
        +get(name)$
        +create(name)$
        +list(_value)$
        +show(name)$
        +get_role_name(initial_message)$
        +_os_name()$
        +_shell_name()$
        +_exists: bool
        +_file_path: Path
        +_save()
        +delete()
        +same_role(initial_message) bool
    }
```

| Method / Property | Description |
|---|---|
| `storage` | Class-level `Path` pointing to `cfg.get("ROLE_STORAGE_PATH")` ([sgpt/role.py:48]()) |
| `__init__(name, role, variables)` | Applies `variables` dict to `role` via `str.format(**variables)` ([sgpt/role.py:50-60]()) |
| `create_defaults()` | Creates the four built-in role files if they do not yet exist ([sgpt/role.py:63-74]()) |
| `get(name)` | Loads `{storage}/{name}.json` and returns a `SystemRole` instance ([sgpt/role.py:76-80]()) |
| `create(name)` | CLI callback: prompts for description, calls `_save()` ([sgpt/role.py:83-87]()) |
| `list(_value)` | CLI callback: prints all files in `storage` sorted by mtime ([sgpt/role.py:90-98]()) |
| `show(name)` | CLI callback: prints `role` text of the named role ([sgpt/role.py:101-103]()) |
| `get_role_name(initial_message)` | Parses `"You are <name>"` from the first line of a stored system message ([sgpt/role.py:106-112]()) |
| `same_role(initial_message)` | Returns `True` if `"You are {self.name}"` appears in the message ([sgpt/role.py:163-166]()) |
| `_os_name()` | Returns OS string; checks `cfg.get("OS_NAME")` before auto-detecting ([sgpt/role.py:115-125]()) |
| `_shell_name()` | Returns shell string; checks `cfg.get("SHELL_NAME")` before auto-detecting ([sgpt/role.py:128-135]()) |
| `_save()` | Wraps `role` in `ROLE_TEMPLATE`, serialises `self.__dict__` to JSON ([sgpt/role.py:145-153]()) |
| `delete()` | Prompts for confirmation and unlinks the JSON file ([sgpt/role.py:155-161]()) |

Sources: [sgpt/role.py:47-167]()

## Default Roles

`DefaultRoles` ([sgpt/role.py:169-188]()) is an `Enum` whose values are the display names of the four built-in roles.

Diagram: Mapping DefaultRoles Enum to SystemRole Code Entities
```mermaid
classDiagram
    class DefaultRoles {
        +DEFAULT = "ShellGPT"
        +SHELL = "Shell Command Generator"
        +DESCRIBE_SHELL = "Shell Command Descriptor"
        +CODE = "Code Generator"
        +check_get(shell, describe_shell, code)$
        +get_role() SystemRole
    }
    class SystemRole {
        +get(name)$ SystemRole
    }
    DefaultRoles --> SystemRole : "SystemRole.get(self.value)"
```

| Enum Member | Role Name (file stem) | Source Template | `APPLY MARKDOWN`? |
|---|---|---|---|
| `DEFAULT` | `ShellGPT` | `DEFAULT_ROLE` | Yes |
| `SHELL` | `Shell Command Generator` | `SHELL_ROLE` | No |
| `DESCRIBE_SHELL` | `Shell Command Descriptor` | `DESCRIBE_SHELL_ROLE` | Yes |
| `CODE` | `Code Generator` | `CODE_ROLE` | No |

`DefaultRoles.check_get(shell, describe_shell, code)` ([sgpt/role.py:176-183]()) is the factory called by the main application logic. It evaluates the three boolean flags in priority order and delegates to `SystemRole.get()`.

Sources: [sgpt/role.py:16-42](), [sgpt/role.py:169-188]()

## Role Templates and Variables

### Built-in Template Strings

The four built-in role prompts are module-level string constants in `sgpt/role.py`:

| Constant | Used for | Template Variables | Source Lines |
|---|---|---|---|
| `SHELL_ROLE` | Shell command generation | `{shell}`, `{os}` | [sgpt/role.py:16-22]() |
| `DESCRIBE_SHELL_ROLE` | Shell command description | *(none)* | [sgpt/role.py:24-27]() |
| `CODE_ROLE` | Code generation | *(none)* | [sgpt/role.py:30-35]() |
| `DEFAULT_ROLE` | General assistant | `{shell}`, `{os}` | [sgpt/role.py:37-41]() |

### `ROLE_TEMPLATE`

When a role is saved to disk, `_save()` wraps the raw description in `ROLE_TEMPLATE` ([sgpt/role.py:44]()):

```python
ROLE_TEMPLATE = "You are {name}\n{role}"
```

This ensures every stored role file begins with `"You are <role name>"`. The `get_role_name()` and `same_role()` methods rely on this prefix to identify which role a chat session was started with ([sgpt/role.py:106-112](), [sgpt/role.py:163-166]()).

### OS and Shell Variable Injection

`create_defaults()` collects two runtime variables and passes them to `SystemRole.__init__` for `SHELL_ROLE` and `DEFAULT_ROLE`:

**`_os_name()`** ([sgpt/role.py:115-125]())
1. If `cfg.get("OS_NAME")` is not `"auto"`, it uses the configured value ([sgpt/config.py:38]()).
2. Otherwise, it detects via `platform.system()` and `distro.name()`.

**`_shell_name()`** ([sgpt/role.py:128-135]())
1. If `cfg.get("SHELL_NAME")` is not `"auto"`, it uses the configured value ([sgpt/config.py:39]()).
2. On Windows, it distinguishes between `powershell.exe` and `cmd.exe`.
3. On Unix, it uses the `SHELL` environment variable.

Diagram: OS and Shell Variable Injection Pipeline
```mermaid
flowchart TD
    cfg_os["cfg.get('OS_NAME')"]
    cfg_shell["cfg.get('SHELL_NAME')"]
    osname["SystemRole._os_name()"]
    shellname["SystemRole._shell_name()"]
    variables["variables = {'shell': ..., 'os': ...}"]
    create_defaults["SystemRole.create_defaults()"]
    init["SystemRole.__init__(name, role, variables)"]
    roleformat["role.format(**variables)"]
    stored["Stored role text\n(ROLE_TEMPLATE applied)"]

    create_defaults --> osname
    create_defaults --> shellname
    cfg_os --> osname
    cfg_shell --> shellname
    osname --> variables
    shellname --> variables
    variables --> init
    init --> roleformat
    roleformat --> stored
```

Sources: [sgpt/role.py:16-44](), [sgpt/role.py:63-73](), [sgpt/role.py:115-135](), [sgpt/config.py:38-39]()

## Role Storage and Management

### Storage Location

Roles are stored as JSON files under `ROLE_STORAGE_PATH`, which defaults to `~/.config/shell_gpt/roles/` ([sgpt/config.py:12]()).

```python
storage: Path = Path(cfg.get("ROLE_STORAGE_PATH"))
```

Each file is named `{role_name}.json`. Its content is the JSON serialisation of `SystemRole.__dict__` ([sgpt/role.py:153]()).

### Lifecycle

Diagram: SystemRole Lifecycle and Code Flow
```mermaid
flowchart TD
    startup["Module import:\nSystemRole.create_defaults()"]
    check["_exists check for each\ndefault role JSON file"]
    save["SystemRole._save()\n-> writes {name}.json"]

    startup --> check
    check -->|"file absent"| save

    cli_create["CLI: --create-role NAME"]
    prompt["typer.prompt('Enter role description')"]
    create_call["SystemRole.create(name)"]
    cli_create --> create_call --> prompt --> save

    cli_list["CLI: --list-roles"]
    list_call["SystemRole.list()"]
    cli_list --> list_call

    cli_show["CLI: --show-role NAME"]
    show_call["SystemRole.show(name)"]
    get_call["SystemRole.get(name)\n-> reads {name}.json"]
    cli_show --> show_call --> get_call

    cli_role["CLI: --role NAME (prompt)"]
    get_call2["SystemRole.get(name)"]
    handler["Handler(role=SystemRole)"]
    cli_role --> get_call2 --> handler
```

Sources: [sgpt/role.py:48](), [sgpt/role.py:63-74](), [sgpt/role.py:76-103](), [sgpt/role.py:145-153]()

## Creating and Using Custom Roles

### CLI Commands

| Flag | Handler method | Effect |
|---|---|---|
| `--create-role NAME` | `SystemRole.create(name)` | Prompts for description; saves `NAME.json` ([sgpt/role.py:83-87]()) |
| `--list-roles` / `-lr` | `SystemRole.list()` | Prints all files in `ROLE_STORAGE_PATH` sorted by mtime ([sgpt/role.py:90-98]()) |
| `--show-role NAME` | `SystemRole.show(name)` | Prints the `role` field of `NAME.json` ([sgpt/role.py:101-103]()) |
| `--role NAME` | `SystemRole.get(name)` | Loads role and passes it to the handler ([sgpt/role.py:76-80]()) |

### Markdown Formatting Flag

If a role's description contains the literal string `APPLY MARKDOWN` (case-sensitive), the system assumes the output should be formatted as Markdown ([sgpt/role.py:28]()). The built-in `DEFAULT_ROLE` and `DESCRIBE_SHELL_ROLE` both contain this directive ([sgpt/role.py:27](), [sgpt/role.py:41]()).

Sources: [sgpt/role.py:27-42](), [sgpt/role.py:83-103]()

## Role Selection Logic

The application selects a role on every invocation. If `--role NAME` is provided, `SystemRole.get(NAME)` is called directly. Otherwise, `DefaultRoles.check_get(shell, describe_shell, code)` picks among the four built-in roles based on CLI flags.

```mermaid
flowchart TD
    flags["CLI flags:\n--shell / --describe-shell / --code / --role"]

    flags -->|"--role NAME"| customget["SystemRole.get(NAME)"]
    flags -->|"--shell"| shellget["SystemRole.get('Shell Command Generator')"]
    flags -->|"--describe-shell"| descget["SystemRole.get('Shell Command Descriptor')"]
    flags -->|"--code"| codeget["SystemRole.get('Code Generator')"]
    flags -->|"none of the above"| defaultget["SystemRole.get('ShellGPT')"]

    customget --> role["SystemRole instance\n(role field = system prompt)"]
    shellget --> role
    descget --> role
    codeget --> role
    defaultget --> role

    role --> handler["Handler.__init__(role=SystemRole)"]
    handler --> llmreq["LLM request: messages[0] = system message"]
```

`DefaultRoles.check_get()` evaluates `shell` first, then `describe_shell`, then `code`, and falls back to `DEFAULT` ([sgpt/role.py:176-183]()).

Sources: [sgpt/role.py:176-183](), [sgpt/role.py:169-188]()

## Integration with the Handler System

`SystemRole` integrates with `Handler` and `ChatHandler` at two key points:

1.  **System message construction**: `Handler.make_messages()` uses `self.role.role` as the content of the `{"role": "system", ...}` message sent to the LLM API.
2.  **Chat role validation**: `ChatHandler` uses `SystemRole.get_role_name()` and `SystemRole.same_role()` to verify that the role used in a resumed chat session matches the role requested for the current turn ([sgpt/role.py:106-112](), [sgpt/role.py:163-166]()).

Sources: [sgpt/role.py:106-112](), [sgpt/role.py:163-166]()

---

# Page: Function Calling System

# Function Calling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [sgpt/function.py](sgpt/function.py)
- [sgpt/llm_functions/__init__.py](sgpt/llm_functions/__init__.py)
- [sgpt/llm_functions/common/execute_shell.py](sgpt/llm_functions/common/execute_shell.py)
- [sgpt/llm_functions/init_functions.py](sgpt/llm_functions/init_functions.py)
- [sgpt/llm_functions/mac/apple_script.py](sgpt/llm_functions/mac/apple_script.py)

</details>



This page covers the function calling feature of `sgpt`: how Python function modules are discovered from disk, how their schemas are sent to the LLM, and how the `Handler` executes them when the LLM returns a `tool_call` response. For general handler lifecycle information, see [Handler System](#3.3). For configuration keys that govern this feature, see [Configuration System](#3.2).

---

## Overview and Data Flow

The function calling system allows the LLM to invoke Python callables on the local machine. When enabled, `sgpt` loads all `.py` files from a configured directory, extracts their OpenAI-compatible JSON schemas, and passes those schemas to the LLM alongside every request. The LLM can then signal that it wants to call one of these functions; the `Handler` executes it, feeds the result back to the LLM, and the LLM produces a final response incorporating that output.

The following sequence diagram bridges natural language concepts to the underlying code entities during a function-calling round-trip:

```mermaid
sequenceDiagram
    participant app as "sgpt/app.py"
    participant func as "sgpt/function.py"
    participant handler as "Handler.get_completion()"
    participant llm as "LLM API"
    participant execute as "Function.execute()"

    app->>func: "get_openai_schemas()"
    func-->>app: "List[Dict[str, Any]]"
    app->>handler: "handle(prompt, functions=[schemas])"
    handler->>llm: "chat.completions.create(tools=[schemas], stream=True)"
    llm-->>handler: "finish_reason == tool_calls"
    handler->>execute: "get_function(name)(**dict_args)"
    execute-->>handler: "result: str"
    handler->>llm: "follow-up with tool result in messages"
    llm-->>handler: "final text tokens"
```

Sources: [sgpt/function.py:1-67](), [sgpt/handlers/handler.py:59-166]()

---

## The `Function` Loader (`sgpt/function.py`)

### Module Discovery

At import time, `sgpt/function.py` scans the directory specified by the `OPENAI_FUNCTIONS_PATH` config key (default: `~/.config/shell_gpt/functions`) for all `*.py` files and instantiates one `Function` object per file.

[sgpt/function.py:54-56]()

```python
functions_folder = Path(cfg.get("OPENAI_FUNCTIONS_PATH"))
functions_folder.mkdir(parents=True, exist_ok=True)
functions = [Function(str(path)) for path in functions_folder.glob("*.py")]
```

The directory is created automatically if it does not exist. Files are loaded eagerly at startup using `importlib.util.spec_from_file_location`, which means they are fully executed as Python modules.

Sources: [sgpt/function.py:1-57]()

### The `Function` Class

Each discovered file is wrapped in a `Function` instance defined in [sgpt/function.py:11-29](). The class reads the module, extracts the `execute` classmethod, and calls `openai_schema()` immediately to cache the schema.

| Attribute | Source in module | Description |
|---|---|---|
| `_name` | `openai_schema["function"]["name"]` | Name used to match LLM tool calls |
| `_openai_schema` | `module.Function.openai_schema()` | JSON schema sent to the LLM |
| `_function` | `module.Function.execute` | Callable invoked when LLM triggers this function |

Sources: [sgpt/function.py:11-29]()

### Validation During Load

`Function._read()` enforces three invariants on every loaded module. If any check fails, a `TypeError` is raised at startup [sgpt/function.py:38-49]().

| Check | Error message |
|---|---|
| Class is a `pydantic.BaseModel` subclass | `"Function {module_name} must be a subclass of pydantic.BaseModel"` |
| Class has `execute` attribute | `"Function {module_name} must have an 'execute' classmethod"` |
| Class has `openai_schema` attribute | `"Function {module_name} must have an 'openai_schema' classmethod"` |

Sources: [sgpt/function.py:31-51]()

### Public API

Two module-level functions expose the loaded functions to the rest of the codebase [sgpt/function.py:59-67]():

- `get_function(name)` — iterates `functions`, matches by `function.name`, and returns the `execute` callable. Raises `ValueError` if not found [sgpt/function.py:59-63]().
- `get_openai_schemas()` — returns the list of all cached `openai_schema` dicts, ready to pass directly to the LLM API as `tools` [sgpt/function.py:66-67]().

Sources: [sgpt/function.py:59-67]()

---

## Required Module Interface

Every `.py` file placed in `OPENAI_FUNCTIONS_PATH` must define a class named `Function` that subclasses `pydantic.BaseModel` and provides `execute()` and `openai_schema()` classmethods.

```mermaid
classDiagram
    class BaseModel {
        <<pydantic>>
    }
    class Function {
        +FieldN: type
        +execute(cls, **kwargs) str
        +openai_schema(cls) Dict
    }
    BaseModel <|-- Function : "must subclass"
```

Sources: [sgpt/function.py:38-49](), [sgpt/llm_functions/common/execute_shell.py:7-42]()

### `openai_schema()` Classmethod

Must return a dict in the OpenAI tools schema format:

```json
{
    "type": "function",
    "function": {
        "name": "<function_name>",
        "description": "<description string>",
        "parameters": {
            "type": "object",
            "properties": { ... },
            "required": [ ... ]
        }
    }
}
```

The `"name"` value is used by the `Handler` to locate the function with `get_function()` when the LLM returns a `tool_call`.

Sources: [sgpt/llm_functions/common/execute_shell.py:28-42]()

### `execute()` Classmethod

- Accepts keyword arguments matching the parameter names declared in `openai_schema`.
- Must return a `str`. This string is sent back to the LLM as the tool result.
- Any exception handling should be done inside `execute()`; errors can be returned as strings so the LLM can reason about them.

Sources: [sgpt/llm_functions/common/execute_shell.py:18-25]()

---

## Bundled Example Functions

Two reference implementations are included in the repository under `sgpt/llm_functions/`. They are not in `OPENAI_FUNCTIONS_PATH` by default; they must be installed via `sgpt --install-functions` [sgpt/llm_functions/init_functions.py:14-35]().

### `execute_shell_command` (`sgpt/llm_functions/common/execute_shell.py`)

| Property | Value |
|---|---|
| Schema name | `execute_shell_command` |
| Parameter | `shell_command: str` |
| Execution | `subprocess.Popen(shell_command, shell=True, ...)` |
| Return value | `"Exit code: {N}, Output:\n{stdout}"` |
| Use case | Allows LLM to run arbitrary shell commands and read their output |

Sources: [sgpt/llm_functions/common/execute_shell.py:1-42]()

### `execute_apple_script` (`sgpt/llm_functions/mac/apple_script.py`)

| Property | Value |
|---|---|
| Schema name | `execute_apple_script` |
| Parameter | `apple_script: str` |
| Execution | `subprocess.Popen(["osascript", "-e", apple_script], ...)` |
| Return value | `"Output: {stdout}"` or `"Error: {exception}"` |
| Use case | macOS automation (email, calendar, notes, etc.) via AppleScript |
| Platform | macOS only (`osascript` required) |

Sources: [sgpt/llm_functions/mac/apple_script.py:1-47]()

---

## Handler Integration and Execution Flow

### Schema Delivery

In `sgpt/app.py`, `get_openai_schemas()` is called and its result is passed into the handler's `handle()` method as the `functions` argument. The `Handler` base class then uses it in `get_completion()` [sgpt/handlers/handler.py:175-188]().

Sources: [sgpt/handlers/handler.py:175-188]()

### `get_completion()` — Tool Call Processing

The `Handler.get_completion()` method streams the LLM response and watches for `finish_reason == "tool_calls"` in the chunk stream. When detected, it:

1. Accumulates the `tool_call_id`, `name`, and `arguments` from streaming chunks [sgpt/handlers/handler.py:137-149]().
2. Calls `self.handle_function_call()` [sgpt/handlers/handler.py:151-153]().
3. Recursively calls `self.get_completion()` with the updated `messages` list to get the LLM's final reply [sgpt/handlers/handler.py:154-162]().

Sources: [sgpt/handlers/handler.py:98-166]()

### `handle_function_call()` — Execution and Message Construction

This method performs the following steps [sgpt/handlers/handler.py:59-95]():

1. Appends an `assistant` message containing the `tool_calls` metadata to `messages`.
2. Yields a formatted line like `` > @FunctionCall `name(arg="val")` `` to the output stream.
3. Calls `get_function(name)(**dict_args)` to execute the function.
4. Optionally yields the function output wrapped in a fenced code block (controlled by `SHOW_FUNCTIONS_OUTPUT` config key).
5. Appends a `tool` role message with `{"role": "tool", "content": result, "tool_call_id": ...}` to `messages`.

Sources: [sgpt/handlers/handler.py:59-95]()

### Role-Based Disabling

Functions are automatically disabled (set to `None`) for `SHELL`, `CODE`, and `DESCRIBE_SHELL` roles inside `get_completion()`. Only the `DEFAULT` role (and custom roles) receive function schemas [sgpt/handlers/handler.py:107-111]().

```python
if is_shell_role or is_code_role or is_dsc_shell_role:
    functions = None
```

Sources: [sgpt/handlers/handler.py:107-111]()

---

## Component Relationship Diagram

This diagram maps system concepts to their specific code entities in the codebase:

```mermaid
graph TD
    app["sgpt/app.py\nget_openai_schemas()"] --> handler["Handler.get_completion()\nsgpt/handlers/handler.py"]
    handler --> hfc["Handler.handle_function_call()\nsgpt/handlers/handler.py:59"]

    subgraph function_module["sgpt/function.py"]
        Function["Function (class)\n__init__, _read, name, openai_schema, execute"]
        get_function["get_function(name)"]
        get_openai_schemas["get_openai_schemas()"]
        functions_list["functions: List[Function]\n(module-level, loaded at import)"]
    end

    hfc --> get_function
    app --> get_openai_schemas
    get_openai_schemas --> functions_list
    get_function --> functions_list
    functions_list --> Function

    subgraph llm_functions["sgpt/llm_functions/"]
        exec_shell["common/execute_shell.py\nFunction.execute_shell_command"]
        apple_script["mac/apple_script.py\nFunction.execute_apple_script"]
    end

    Function --> exec_shell
    Function --> apple_script

    subgraph user_functions["OPENAI_FUNCTIONS_PATH/*.py"]
        custom["User-defined Function classes"]
    end

    Function --> custom
```

Sources: [sgpt/function.py:1-67](), [sgpt/handlers/handler.py:1-190](), [sgpt/llm_functions/common/execute_shell.py:1-42](), [sgpt/llm_functions/mac/apple_script.py:1-47]()

---

## Configuration Keys

| Key | Default | Effect |
|---|---|---|
| `OPENAI_FUNCTIONS_PATH` | `~/.config/shell_gpt/functions` | Directory scanned for `*.py` function modules |
| `OPENAI_USE_FUNCTIONS` | `true` | Enables or disables passing functions to the LLM |
| `SHOW_FUNCTIONS_OUTPUT` | `false` | If `true`, prints function return value to stdout during execution |

Sources: [sgpt/function.py:54-56](), [sgpt/handlers/handler.py:89-90]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page is a parent page introducing the main user-facing features of Shell GPT (`sgpt`). It provides a high-level overview of each feature and links to its respective child page for deep technical details. For information about the overall architecture, see [Architecture Overview](#2).

Shell GPT offers several powerful features that leverage large language models to enhance productivity in the terminal. These features work seamlessly together while providing distinct capabilities.

## Feature Overview

The following diagram illustrates the key features of Shell GPT and how they relate to each other:

```mermaid
graph TD
    User(("User")) -->|"Interacts with"| CLI["app.main()"]
    CLI -->|"Routes to"| Features["Feature Handler System"]
    
    Features -->|"--shell option"| ShellCmd["Shell Command Generation"]
    Features -->|"--code option"| CodeGen["Code Generation"]
    Features -->|"--chat option"| ChatSess["Chat Sessions"]
    Features -->|"--repl option"| REPL["REPL Mode"]
    Features -->|"--functions option"| FuncCall["Function Calling"]
    Features -->|"--role option"| Roles["System Roles"]
    
    ShellCmd -->|"Executes via"| run_command["utils.run_command()"]
    CodeGen -->|"Prints via"| TextPrinter["TextPrinter"]
    ChatSess -->|"Stores in"| ChatSession["ChatSession (JSON)"]
    REPL -->|"Uses"| ReplHandler["ReplHandler"]
    FuncCall -->|"Loads via"| Function["Function Loader"]
    Roles -->|"Managed by"| SystemRole["SystemRole"]
    
    classDef feature fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class ShellCmd,CodeGen,ChatSess,REPL,FuncCall,Roles feature;
```

Sources: [README.md:2-5](), [sgpt/app.py:27-261]()

## Shell Command Generation

Shell GPT can generate shell commands based on natural language descriptions. This feature is accessed using the `--shell` or `-s` option [sgpt/app.py:53-59]().

### Key Aspects:

- **OS and Shell Awareness**: Shell GPT detects the user's operating system and shell type to generate appropriate commands.
- **Interactive Mode**: By default, it presents an interactive `[E]xecute, [D]escribe, [A]bort` prompt [sgpt/app.py:245-251]().
- **No-Interaction Mode**: Using `--no-interaction` allows the command to be printed directly to stdout for piping [README.md:100-103]().

For details, see [Shell Command Generation](#4.1).

Sources: [README.md:55-103](), [sgpt/app.py:53-64](), [sgpt/app.py:240-261]()

## Shell Integration

This feature allows you to use `sgpt` completions directly in your terminal buffer via hotkeys, currently supporting Bash and Zsh [README.md:106-111]().

### Key Aspects:

- **Hotkey Access**: Uses `Ctrl+L` by default to trigger a prompt based on the current command line buffer.
- **Integration Script**: The `install_shell_integration` function adds necessary shell scripts to `.bashrc` or `.zshrc` [sgpt/utils.py:95]().
- **Immediate Editing**: Suggested commands are placed directly into the shell's `READLINE_LINE` or `BUFFER` for review before execution.

For details, see [Shell Integration](#4.2).

Sources: [README.md:106-112](), [sgpt/app.py:146-151](), [sgpt/utils.py:95]()

## Code Generation

By using the `--code` or `-c` parameter, you can request pure code output without any conversational text [sgpt/app.py:72-78]().

### Key Aspects:

- **Clean Output**: Uses `TextPrinter` instead of `MarkdownPrinter` to ensure the output is ready for redirection to files [sgpt/app.py:236-238]().
- **Piping Support**: Accepts code via stdin to perform tasks like adding comments or refactoring [README.md:143-145]().

For details, see [Code Generation](#4.3).

Sources: [README.md:114-164](), [sgpt/app.py:72-78](), [sgpt/app.py:233-239]()

## Chat Sessions

Chat sessions allow users to maintain conversation context across multiple separate invocations of the `sgpt` command using the `--chat` option [sgpt/app.py:98-102]().

### Key Aspects:

- **Persistent History**: Conversations are stored as JSON files in the `CHAT_CACHE_PATH` [sgpt/handlers/chat_handler.py:15-20]().
- **Role Consistency**: Validates that the role (e.g., `--shell`) remains consistent throughout the session [sgpt/handlers/chat_handler.py:56-61]().
- **Management**: Users can list existing sessions with `--list-chats` or view history with `--show-chat` [sgpt/app.py:108-120]().

For details, see [Chat Sessions](#4.4).

Sources: [README.md:167-229](), [sgpt/app.py:98-120](), [sgpt/handlers/chat_handler.py:38-78]()

## REPL Mode

The REPL (Read-Eval-Print Loop) provides an interactive, continuous session within a single process, accessed via the `--repl` option [sgpt/app.py:103-107]().

### Key Aspects:

- **Interactive Loop**: Uses `prompt_toolkit` to provide a rich input experience including arrow-key history [sgpt/app.py:10-12]().
- **Multiline Input**: Supports triple-quote (`"""`) syntax for entering complex, multiline prompts [README.md:244-249]().
- **Shell REPL**: When combined with `--shell`, it allows a cycle of generating and executing commands interactively [README.md:255-265]().

For details, see [REPL Mode](#4.5).

Sources: [README.md:231-285](), [sgpt/app.py:103-107](), [sgpt/handlers/repl_handler.py:15-66]()

## Function Calling

Function calling allows the LLM to execute local Python tools. This is enabled by default via the `OPENAI_USE_FUNCTIONS` config [sgpt/app.py:79-83]().

### Function Execution Flow

```mermaid
sequenceDiagram
    participant CLI["app.main()"]
    participant Handler["DefaultHandler"]
    participant LLM["LLM API"]
    participant Function["sgpt.function.Function"]

    CLI->>Handler: handle(functions=schemas)
    Handler->>LLM: Prompt + Tool Definitions
    LLM-->>Handler: tool_calls (JSON)
    Handler->>Function: execute(name, arguments)
    Function-->>Handler: execution_result
    Handler->>LLM: Send result back
    LLM-->>Handler: Final text response
    Handler-->>CLI: return response
```

### Key Aspects:

- **Dynamic Discovery**: Functions are loaded from the `OPENAI_FUNCTIONS_PATH` [sgpt/function.py:46-52]().
- **Built-in Tools**: Includes default functions like `execute_shell` and `apple_script` [sgpt/llm_functions/init_functions.py:10-15]().

Sources: [README.md:287-345](), [sgpt/app.py:79-83](), [sgpt/function.py:11-30]()

## Roles System

The role system defines the persona and instructions for the LLM. It is managed by the `SystemRole` class [sgpt/role.py:13-18]().

### Key Aspects:

- **Built-in Roles**: Provides `SHELL`, `DESCRIBE_SHELL`, `CODE`, and `DEFAULT` [sgpt/role.py:80-112]().
- **Customization**: Users can create new roles using `--create-role` which are stored as JSON files [sgpt/role.py:39-56]().
- **Variable Injection**: Automatically injects runtime context like `shell` and `os` into the role templates [sgpt/role.py:100-110]().

Sources: [README.md:347-369](), [sgpt/app.py:121-145](), [sgpt/role.py:13-112]()

## Configuration and Caching

- **Config**: Managed by the `Cfg` class, reading from `~/.config/shell_gpt/.sgptrc` [sgpt/config.py:12-25]().
- **Caching**: The `@Cache` decorator on `Handler.get_completion` stores responses to minimize API costs [sgpt/cache.py:12-20]().

Sources: [sgpt/config.py:9-62](), [sgpt/cache.py:12-46]()

---

# Page: Shell Command Generation

# Shell Command Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sgpt/__init__.py](sgpt/__init__.py)
- [sgpt/app.py](sgpt/app.py)
- [sgpt/utils.py](sgpt/utils.py)
- [tests/test_shell.py](tests/test_shell.py)

</details>



This page documents the Shell Command Generation feature in Shell GPT, which allows users to generate and execute shell commands using natural language instructions. This feature is designed to help users who may forget specific command syntax or need assistance with complex commands across different operating systems.

For information about code generation, see page 4.3, and for chat-based interactions, see page 4.4. Shell integration (the Ctrl+L hotkey) is covered on page 4.2.

## Overview

The Shell Command Generation functionality enables users to describe a task in natural language and get an appropriate shell command that can be executed directly in the terminal. The system is OS-aware and will generate commands specific to the user's operating system and shell environment.

Shell Command Generation — End-to-End Flow

```mermaid
flowchart TD
    UserInput["Natural language prompt"]
    ShellFlag["--shell / -s flag"]
    RoleSelect["DefaultRoles.SHELL\n→ SystemRole (Shell Command Generator)"]
    Handler["DefaultHandler / ChatHandler / ReplHandler"]
    LLMRequest["LLM API call\n(chat.completions.create)"]
    CommandOutput["Generated shell command\n(printed via TextPrinter)"]
    UserChoice{"Interactive mode?\n(cfg.get('SHELL_INTERACTION'))"}
    EMA["[E]xecute / [M]odify / [D]escribe / [A]bort"]
    NoInteraction["Print command to stdout\n(--no-interaction)"]
    Execute["run_command(command)"]
    OSDetection["platform.system() / $SHELL detection"]
    CommandRun["Shell command executed"]

    UserInput --> ShellFlag
    ShellFlag --> RoleSelect
    RoleSelect --> Handler
    Handler --> LLMRequest
    LLMRequest --> CommandOutput
    CommandOutput --> UserChoice
    UserChoice -->|"yes"| EMA
    UserChoice -->|"no"| NoInteraction
    EMA -->|"e"| Execute
    EMA -->|"d"| DescribeHandler["DefaultHandler\n(DefaultRoles.DESCRIBE_SHELL)"]
    Execute --> OSDetection
    OSDetection --> CommandRun
```

Sources: [sgpt/app.py:53-64](), [tests/test_shell.py:11-38](), [sgpt/utils.py:36-53](), [sgpt/role.py:169-184]()

## How Shell Command Generation Works

When a user invokes `sgpt` with the `--shell` or `-s` flag followed by a natural language description, the following process occurs:

1. **Role Selection**: The CLI identifies the shell intent and fetches the `Shell Command Generator` role [sgpt/app.py:203-207]().
2. **OS/Shell Detection**: The `SystemRole` class dynamically detects the environment using `platform.system()` and environment variables like `$SHELL` to populate the prompt template [sgpt/role.py:115-135]().
3. **Command Generation**: The LLM generates a plain-text shell command, specifically instructed to avoid Markdown formatting [sgpt/role.py:16-22]().
4. **Interaction Loop**: If interaction is enabled, the user is prompted to Execute, Modify, Describe, or Abort [sgpt/app.py:246-271]().

Single-Request Shell Command Sequence (`DefaultHandler` path)

```mermaid
sequenceDiagram
    actor User
    participant app as "sgpt/app.py main()"
    participant role as "DefaultRoles.SHELL"
    participant dh as "DefaultHandler"
    participant llm as "LLM API"
    participant printer as "TextPrinter"
    participant utils as "sgpt/utils.py run_command()"

    User->>app: "sgpt -s 'find all json files'"
    app->>role: "DefaultRoles.check_get(shell=True)"
    role-->>app: "SystemRole (Shell Command Generator)"
    app->>dh: "handle(prompt, model, ...)"
    dh->>llm: "chat.completions.create(messages, stream=True)"
    llm-->>dh: "find . -type f -name '*.json'"
    dh->>printer: "live_print(tokens)"
    printer-->>User: "find . -type f -name '*.json'"
    app-->>User: "[E]xecute, [M]odify, [D]escribe, [A]bort:"
    User->>app: "e"
    app->>utils: "run_command('find . -type f -name *.json')"
    utils-->>User: "command output"
```

Sources: [sgpt/app.py:234-271](), [sgpt/utils.py:36-53](), [sgpt/role.py:169-184]()

## OS and Shell Awareness

Shell GPT ensures compatibility by detecting the platform at both the prompt generation and execution stages.

### Prompt Level Injection
The `SystemRole` class uses `_os_name()` and `_shell_name()` to fill the `{os}` and `{shell}` placeholders in the `SHELL_ROLE` template [sgpt/role.py:16-22](). 
- On Linux, it uses `distro.name()` for specific distribution details [sgpt/role.py:120]().
- On Windows, it detects if the user is running `powershell.exe` or `cmd.exe` by checking the `PSModulePath` environment variable [sgpt/role.py:133-134]().

### Execution Level Dispatch
The `run_command()` function in `sgpt/utils.py` handles the actual invocation of the generated string.

`run_command()` Dispatch Logic

```mermaid
flowchart TD
    rc["run_command(command)"]
    rc --> oscheck{"platform.system() == 'Windows'?"}
    oscheck -->|"yes"| pscheck{"len(PSModulePath.split(pathsep)) >= 3?"}
    pscheck -->|"yes"| ps["powershell.exe -Command \"command\""]
    pscheck -->|"no"| cmd["cmd.exe /c \"command\""]
    oscheck -->|"no"| unix["shell = os.environ.get('SHELL', '/bin/sh')\n{shell} -c shlex.quote(command)"]
    ps & cmd & unix --> ossystem["os.system(full_command)"]
```

Sources: [sgpt/utils.py:36-53](), [sgpt/role.py:115-135]()

## Usage Modes

### Basic Usage

The most straightforward way to use the shell command generation feature is:

```bash
sgpt --shell "find all json files in current folder"
```

This generates a command and presents the following interactive options [sgpt/app.py:246-271]():

| Key | Action | Implementation |
|---|---|---|
| `e` | **Execute** | Calls `run_command(command)` [sgpt/app.py:249]() |
| `m` | **Modify** | Prompts for a new input and restarts the generation loop [sgpt/app.py:252-254]() |
| `d` | **Describe** | Re-runs the LLM with `DefaultRoles.DESCRIBE_SHELL` role [sgpt/app.py:257-266]() |
| `a` | **Abort** | Exits the application [sgpt/app.py:269]() |

Sources: [sgpt/app.py:246-271](), [tests/test_shell.py:11-22]()

### Command Description (`--describe-shell`)

The `--describe-shell` (or `-d`) flag provides a terse, single-sentence description of a command [sgpt/role.py:24-27](). This is useful for auditing generated commands or learning shell syntax.

```bash
sgpt --describe-shell "ls -la"
```

Internally, this uses the `Shell Command Descriptor` role, which is configured to apply Markdown formatting for readability [sgpt/role.py:27]().

Sources: [sgpt/app.py:65-71](), [tests/test_shell.py:53-79]()

### Non-Interactive Mode

For pipeline compatibility, the `--no-interaction` flag (or setting `SHELL_INTERACTION=false` in `.sgptrc`) disables the E/M/D/A prompt [sgpt/app.py:60-64](). In this mode, `sgpt` only outputs the command string to `stdout`, making it suitable for aliases or scripts.

```bash
sgpt -s "my ip address" --no-interaction
```

Sources: [sgpt/app.py:60-64](), [tests/test_shell.py:175-187]()

## Context and Input Handling

### Stdin Integration
Shell GPT can consume `stdin` to provide context for command generation. If `stdin` is passed, it is prepended to the user's prompt [sgpt/app.py:161-175]().

```bash
cat logs.txt | sgpt -s "filter errors and count them"
```

### Stateful Shell Sessions
Shell command generation can be combined with `--chat` or `--repl` to maintain state.
- **Chat**: Persists history in JSON files under `CHAT_CACHE_PATH` [sgpt/role.py:48](), allowing for iterative refinement like "now sort the output" [tests/test_shell.py:96-129]().
- **REPL**: Provides an infinite loop where each response can be executed or described before the next prompt [sgpt/app.py:211-220](), [tests/test_shell.py:131-163]().

Sources: [sgpt/app.py:161-175](), [tests/test_shell.py:96-163]()

## Technical Implementation

There is no dedicated `ShellHandler` class. Instead, the logic is driven by the choice of `SystemRole` and the handling of the LLM response in `app.py`.

Component Mapping for `--shell` Mode

```mermaid
classDiagram
    class Handler {
        +role: SystemRole
        +handle(prompt, model, temperature, top_p, caching, functions)
    }

    class DefaultHandler {
        +make_messages(prompt)
    }

    class ChatHandler {
        +chat_id: str
        +handle(**kwargs)
    }

    class ReplHandler {
        +handle(init_prompt, **kwargs)
    }

    class DefaultRoles {
        <<enumeration>>
        +SHELL
        +DESCRIBE_SHELL
        +check_get(shell, describe_shell, code) SystemRole
    }

    class SystemRole {
        +role: str
        +name: str
        +create_defaults()
    }

    Handler <|-- DefaultHandler
    Handler <|-- ChatHandler
    ChatHandler <|-- ReplHandler
    DefaultRoles ..> SystemRole : "Returns"
    app ..> DefaultRoles : "Selects role"
    app ..> Handler : "Executes"
```

| Feature | Code Entity | Role |
|---|---|---|
| **Role Selection** | `DefaultRoles.check_get` | Selects `SHELL` or `DESCRIBE_SHELL` [sgpt/role.py:176-184]() |
| **Command Execution** | `run_command` | Dispatches to `os.system` with platform logic [sgpt/utils.py:36-53]() |
| **Prompt Logic** | `SHELL_ROLE` | Constrains LLM to plain text, no Markdown [sgpt/role.py:16-22]() |
| **Output Control** | `TextPrinter` | Forced for shell mode to ensure clean command output [tests/test_shell.py:24-36]() |

Sources: [sgpt/app.py:203-207](), [sgpt/role.py:16-43](), [sgpt/handlers/chat_handler.py:1-15](), [sgpt/handlers/repl_handler.py:1-20]()

---

# Page: Shell Integration

# Shell Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [sgpt/__init__.py](sgpt/__init__.py)
- [sgpt/integration.py](sgpt/integration.py)
- [sgpt/utils.py](sgpt/utils.py)

</details>



Shell integration is an optional feature that binds a hotkey (`Ctrl+L` by default) in Bash and Zsh so that the text already typed on the command line is sent to `sgpt --shell --no-interaction` and the resulting shell command replaces the input buffer in-place. The user can then edit the suggested command and press `Enter` to run it, without ever leaving the terminal prompt.

This page covers the scripts that implement the integration, the installer function (`install_shell_integration`), and how the two components interact at runtime. For the broader `--shell` mode and its interactive execute/describe/abort flow, see [Shell Command Generation](#4.1). For general CLI flags including `--no-interaction`, see [Command-Line Interface](#3.1).

---

## How It Works

When shell integration is active, the shell intercepts `Ctrl+L` before the terminal's default clear-screen action. It reads the current input line, pipes it to `sgpt` as a here-string, and writes the single-line shell command that comes back into the input buffer. The user then edits the command freely and executes it with `Enter`.

### Diagram: Shell Integration Runtime Flow

```mermaid
sequenceDiagram
    actor User as "user"
    participant Shell as "Shell(Bash/Zsh)"
    participant Fn as "_sgpt_bash()/_sgpt_zsh()"
    participant Sgpt as "sgpt--shell--no-interaction"

    User->>Shell: "types: list all json files"
    User->>Shell: "presses Ctrl+L"
    Shell->>Fn: "invokes bound widget"
    Fn->>Fn: "reads READLINE_LINE or BUFFER"
    Fn->>Sgpt: "sgpt --shell <<< buffer"
    Sgpt-->>Fn: "find . -name '*.json'"
    Fn->>Shell: "sets READLINE_LINE / BUFFER = result"
    Shell-->>User: "buffer shows: find . -name '*.json'"
    User->>Shell: "presses Enter to execute"
```

Sources: [sgpt/integration.py:1-27](), [sgpt/utils.py:66-87]()

---

## Integration Scripts

The two shell snippets live as module-level string constants (`bash_integration` and `zsh_integration`) in `sgpt/integration.py`. They are imported by `sgpt/utils.py` and appended verbatim to the user's RC file during installation.

### Bash Integration (`bash_integration`)

[sgpt/integration.py:1-11]()

```bash
# Shell-GPT integration BASH v0.2
_sgpt_bash() {
if [[ -n "$READLINE_LINE" ]]; then
    READLINE_LINE=$(sgpt --shell <<< "$READLINE_LINE" --no-interaction)
    READLINE_POINT=${#READLINE_LINE}
fi
}
bind -x '"\C-l": _sgpt_bash'
```

| Shell construct | Purpose |
|---|---|
| `READLINE_LINE` | Bash Readline variable holding the current input buffer |
| `READLINE_POINT` | Bash Readline cursor position; set to `${#READLINE_LINE}` to move to end |
| `bind -x '"\\C-l": _sgpt_bash'` | Registers `_sgpt_bash` as the handler for `Ctrl+L` |

The function only runs if the buffer is non-empty (`[[ -n "$READLINE_LINE" ]]`), so pressing `Ctrl+L` on an empty line has no effect.

Sources: [sgpt/integration.py:1-11]()

### Zsh Integration (`zsh_integration`)

[sgpt/integration.py:13-27]()

```zsh
# Shell-GPT integration ZSH v0.2
_sgpt_zsh() {
if [[ -n "$BUFFER" ]]; then
    _sgpt_prev_cmd=$BUFFER
    BUFFER+="⌛"
    zle -I && zle redisplay
    BUFFER=$(sgpt --shell <<< "$_sgpt_prev_cmd" --no-interaction)
    zle end-of-line
fi
}
zle -N _sgpt_zsh
bindkey ^l _sgpt_zsh
```

| Shell construct | Purpose |
|---|---|
| `BUFFER` | Zsh ZLE variable holding the current input buffer |
| `_sgpt_prev_cmd` | Temporary variable preserving the original buffer before the spinner is appended |
| `BUFFER+="⌛"` | Visual indicator appended to the buffer while the LLM call is in progress |
| `zle -I && zle redisplay` | Forces the ZLE widget to refresh the display (shows the spinner) |
| `zle end-of-line` | Moves the cursor to the end after the result is written back |
| `zle -N _sgpt_zsh` | Registers `_sgpt_zsh` as a named ZLE widget |
| `bindkey ^l _sgpt_zsh` | Binds `Ctrl+L` to the widget |

The Zsh variant adds a loading indicator (⌛) and uses ZLE's widget mechanism (`zle -N`) instead of `bind -x`.

Sources: [sgpt/integration.py:13-27]()

---

## Installer: `install_shell_integration`

The function `install_shell_integration` in `sgpt/utils.py` writes the correct script into the user's shell RC file.

[sgpt/utils.py:66-87]()

### Diagram: install_shell_integration Code Entity Flow

```mermaid
flowchart TD
    cliEntry["sgpt --install-integration"] --> optionCallback["option_callback() decorator\n[sgpt/utils.py:56-63]"]
    optionCallback --> installFn["install_shell_integration()\n[sgpt/utils.py:66-87]"]
    installFn --> readEnv["os.getenv('SHELL', '')"]
    
    readEnv -->|"'zsh' in shell"| zshBranch["Write zsh_integration\n[sgpt/integration.py:13-27]"]
    readEnv -->|"'bash' in shell"| bashBranch["Write bash_integration\n[sgpt/integration.py:1-11]"]
    readEnv -->|"neither"| errBranch["raise UsageError()\n[sgpt/utils.py:85]"]
    
    zshBranch --> finish["typer.Exit() via option_callback"]
    bashBranch --> finish
```

Sources: [sgpt/utils.py:56-87](), [sgpt/integration.py:1-27]()

### Key Behaviors

- **Shell detection**: reads the `$SHELL` environment variable via `os.getenv("SHELL", "")` and checks whether the string contains `"zsh"` or `"bash"` [sgpt/utils.py:75-80]().
- **Append-only**: opens the RC file in append mode (`"a"`). If the integration script is already present, it will be duplicated on repeated calls [sgpt/utils.py:78-83]().
- **Windows not supported**: the function contains a `TODO` comment noting Windows support is absent; it raises `UsageError` for any shell that is neither bash nor zsh [sgpt/utils.py:73-85]().
- **`option_callback` decorator**: `install_shell_integration` is wrapped by `option_callback` [sgpt/utils.py:56-63](), which calls `raise typer.Exit()` after the function completes, preventing the normal prompt-handling flow from running.

Sources: [sgpt/utils.py:56-87]()

---

## Installation Steps

1. Run the installer once:
   ```bash
   sgpt --install-integration
   ```
2. Restart your shell session (or `source ~/.bashrc` / `source ~/.zshrc`).
3. Type a natural-language description of a command and press `Ctrl+L`.
4. The buffer is replaced by a generated shell command that you can edit and run.

Sources: [sgpt/utils.py:66-87]()

---

## Data Flow Summary

### Diagram: Data Flow from Keypress to Buffer Replacement

```mermaid
flowchart LR
    buffer["READLINE_LINE or BUFFER"] --> herestring["here-string <<< input"]
    herestring --> sgptProcess["sgpt process\n--shell --no-interaction"]
    sgptProcess --> systemRole["SystemRole\nShell Command Generator"]
    systemRole --> llm["LLM API"]
    llm --> sgptProcess
    sgptProcess --> stdout["stdout\n(single command line)"]
    stdout --> newBuffer["READLINE_LINE / BUFFER\n(replaced with command)"]
```

Sources: [sgpt/integration.py:1-27](), [sgpt/utils.py:66-87]()

---

## Limitations

| Limitation | Detail |
|---|---|
| Shell support | Bash and Zsh only; no PowerShell or Fish support [sgpt/utils.py:85]() |
| Idempotency | Re-running `--install-integration` appends a duplicate block to the RC file [sgpt/utils.py:78-83]() |
| Windows | Not implemented; raises `UsageError` [sgpt/utils.py:73-85]() |
| Hotkey | Hard-coded to `Ctrl+L`; changing it requires manual edits to the RC file after installation [sgpt/integration.py:9-25]() |
| Non-interactive only | The integration always uses `--no-interaction`, so the [E]xecute/[D]escribe/[A]bort prompt never appears; the command is placed in the buffer for the user to confirm manually [sgpt/integration.py:5-20]() |

Sources: [sgpt/utils.py:66-87](), [sgpt/integration.py:1-27]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sgpt/role.py](sgpt/role.py)
- [tests/test_code.py](tests/test_code.py)

</details>



This page documents the `--code` mode in ShellGPT (`sgpt`), covering how it invokes the `Code Generator` role (`DefaultRoles.CODE`), utilizes `TextPrinter` instead of `MarkdownPrinter`, handles piped stdin streams, and composes with chat sessions (`--chat`) and REPL mode (`--repl`).

---

## The `--code` Flag and Mutual Exclusion

The `--code` flag (shorthand `-c`) is a primary assistance option that configures `sgpt` to generate raw code. When active, the system role is switched to `DefaultRoles.CODE` [sgpt/role.py:173](), which explicitly instructs the LLM to provide only code without descriptions or Markdown formatting [sgpt/role.py:30-35]().

### Mutual Exclusion
The `--code` option is mutually exclusive with other assistance modes such as `--shell` or `--describe-shell`. The application validates that only one mode is active at a time, raising a `UsageError` if conflicts occur [tests/test_code.py:127-141]().

| Flag combination | Result |
|---|---|
| `--code` only | Code Generator role, `TextPrinter` output |
| `--code --shell` | `UsageError` (exit code 2) [tests/test_code.py:127-132]() |
| `--code --describe-shell` | `UsageError` (exit code 2) [tests/test_code.py:136-141]() |
| `--code --md` | `--md` is ignored; `TextPrinter` is forced [tests/test_code.py:27-37]() |

Sources: [sgpt/role.py:173](), [tests/test_code.py:27-37](), [tests/test_code.py:127-141]()

---

## Role and Printer Selection

When `--code` is specified, `DefaultRoles.check_get` retrieves the `Code Generator` system role [sgpt/role.py:176-183](). The underlying `CODE_ROLE` string enforces strict formatting rules:
- Provide only code as output without any description [sgpt/role.py:30]().
- Provide only code in plain text format without Markdown formatting [sgpt/role.py:31]().
- Do not include symbols such as ``` or ```python [sgpt/role.py:32]().

### Bypassing MarkdownPrinter
Unlike standard conversational modes that use `MarkdownPrinter` for rich terminal rendering, `--code` forces `TextPrinter` [sgpt/printer.py:50](). This guarantees that output remains pristine, free of markdown syntax wrapping, and ready for redirection or piping.

### Diagram: Natural Language Space to Code Entity Space (Role & Printer)

Title: "Code Generation Resolution Pipeline"

```mermaid
flowchart TD
    CLI["CLI Argument: --code"] --> CheckGet["DefaultRoles.check_get(code=True)"]
    CheckGet --> CodeRoleEnum["DefaultRoles.CODE"]
    CodeRoleEnum --> SystemRoleGet["SystemRole.get('Code Generator')"]
    SystemRoleGet --> CodeRoleText["CODE_ROLE definition in sgpt/role.py"]
    CodeRoleText --> HandlerExec["Handler execution flow"]
    HandlerExec --> TextPrinterSelection["TextPrinter selection in sgpt/printer.py"]
    TextPrinterSelection --> RawOutput["Plain text code stream output"]
```

Sources: [sgpt/role.py:30-35](), [sgpt/role.py:173-183](), [tests/test_code.py:27-37]()

---

## Stdin and Pipe Composition

ShellGPT supports piping content into `--code` mode to transform, comment, or refactor existing source code. When stdin is detected, the input stream is captured and prepended to the user prompt [tests/test_code.py:40-52]().

### Stdin Processing Flow
1. The runner reads from `sys.stdin` until EOF or the `__sgpt__eof__` sentinel.
2. The prompt is structured by concatenating stdin and the user argument: `f"{stdin}\n\n{prompt}"` [tests/test_code.py:47]().
3. The combined payload is dispatched to `SystemRole` and the LLM completion backend [tests/test_code.py:48]().

```bash
cat legacy.py | sgpt --code "convert to python 3.10 match-case" > modern.py
```

Sources: [tests/test_code.py:40-52]()

---

## Iterative Refinement

### Chat Sessions (`--chat`)
Combining `--code` with `--chat <session_id>` enables multi-turn code generation and iterative refinement. The `ChatHandler` persists the conversation history while maintaining the `Code Generator` system role across invocations [tests/test_code.py:54-85]().

### REPL Mode (`--repl`)
Running `--repl` alongside `--code` initializes an interactive loop via `ReplHandler` [tests/test_code.py:95-125](). Each user query within the REPL session retains context and yields raw code outputs.

### Diagram: Natural Language Space to Code Entity Space (Chat & REPL Sessions)

Title: "Code Chat and REPL Architecture"

```mermaid
erDiagram
    ChatSession ||--o{ Message : contains
    Message {
        string role "system | user | assistant"
        string content "Source code or Prompt"
    }
    SystemRole ||--|| ChatSession : "enforces role constraints"
    DefaultRoles ||--o{ SystemRole : "supplies CODE role"
    
    DefaultRoles ||--o{ DefaultRoles_CODE : "DefaultRoles.CODE"
    DefaultRoles_CODE ||--|| SystemRole_CodeGenerator : "SystemRole.get('Code Generator')"
```

Sources: [sgpt/role.py:169-183](), [tests/test_code.py:54-125]()

---

## Output Redirection

Because `--code` mode utilizes `TextPrinter` and `CODE_ROLE` explicitly prohibits markdown fences [sgpt/role.py:30-35](), outputs are completely clean. This allows direct redirection into script files or executable modules:

```bash
sgpt --code "write a quick sort algorithm in python" > quicksort.py
python quicksort.py
```

The underlying text streaming mechanism writes directly to stdout without extraneous newline padding or styling overhead, preserving exact file syntax.

Sources: [sgpt/role.py:30-35](), [tests/test_code.py:13-22]()

---

# Page: Chat Sessions

# Chat Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sgpt/handlers/chat_handler.py](sgpt/handlers/chat_handler.py)

</details>



This page covers the `--chat` option: how multi-turn conversations are stored on disk, how message history is loaded and validated between invocations, the special `temp` session ID, and the `--show-chat` / `--list-chats` inspection commands.

For the interactive REPL loop that builds on top of this system, see [REPL Mode](#4.5). For the handler class hierarchy that `ChatHandler` belongs to, see [Handler System](#3.3).

---

## Purpose

The chat session system gives `sgpt` a memory across separate terminal invocations. Each named session stores the full conversation as a JSON file on disk. When the same session ID is passed again, the stored messages are prepended to the next request so the LLM has the full context.

Sources: [sgpt/handlers/chat_handler.py:19-25]()

---

## Storage Layout

Chat session files are plain JSON files stored in a directory controlled by `CHAT_CACHE_PATH` in `.sgptrc`.

| Config Key | Default Value | Description |
|---|---|---|
| `CHAT_CACHE_PATH` | `/tmp/shell_gpt/chat_cache` | Directory where session JSON files are written |
| `CHAT_CACHE_LENGTH` | `100` | Maximum number of messages retained per session |

Each session file is named after the `chat_id` string provided on the command line (e.g. `conversation_1`). The file contains a JSON array of message objects.

**Example session file** (at `CHAT_CACHE_PATH/conversation_1`):
```json
[
  {"role": "system",    "content": "You are ShellGPT..."},
  {"role": "user",      "content": "please remember my favorite number: 4"},
  {"role": "assistant", "content": "I will remember that your favorite number is 4."},
  {"role": "user",      "content": "what would be my favorite number + 4?"},
  {"role": "assistant", "content": "Your favorite number is 4, so 4 + 4 = 8."}
]
```

Sources: [sgpt/handlers/chat_handler.py:15-17](), [sgpt/config.py:14-23]()

---

## Key Classes

**Class hierarchy and relationships — code-entity view:**

```mermaid
classDiagram
    class ChatSession {
        +length: int
        +storage_path: Path
        +__call__(func) Callable
        +exists(chat_id) bool
        +list() List~Path~
        +get_messages(chat_id) List~str~
        +invalidate(chat_id) None
        -_read(chat_id) List~Dict~
        -_write(messages, chat_id) None
    }

    class ChatHandler {
        +chat_session: ChatSession
        +chat_id: str
        +initiated: bool
        +is_same_role: bool
        +validate() None
        +make_messages(prompt) List~Dict~
        +get_completion(**kwargs) Generator
        +handle(**kwargs) str
        +list_ids(value) None
        +show_messages(chat_id, markdown) None
        +initial_message(chat_id) str
    }

    class Handler {
        +role: SystemRole
        +markdown: bool
        +make_messages(prompt)*
        +get_completion(**kwargs)
        +handle(**kwargs)
    }

    Handler <|-- ChatHandler
    ChatHandler *-- ChatSession : "class-level instance"
```

Sources: [sgpt/handlers/chat_handler.py:19-177](), [sgpt/handlers/handler.py:11-20]()

---

## `ChatSession` — The Storage Layer

`ChatSession` is defined in [sgpt/handlers/chat_handler.py:19-96]() and acts as a **decorator** around `get_completion`. It is instantiated once at class level on `ChatHandler`:

[sgpt/handlers/chat_handler.py:99]()

```python
chat_session = ChatSession(CHAT_CACHE_LENGTH, CHAT_CACHE_PATH)
```

### Reading and Writing

| Method | Behavior |
|---|---|
| `_read(chat_id)` | Reads `CHAT_CACHE_PATH/<chat_id>`, returns the JSON list; returns `[]` if the file doesn't exist. [sgpt/handlers/chat_handler.py:65-70]() |
| `_write(messages, chat_id)` | Writes the truncated message list to `CHAT_CACHE_PATH/<chat_id>`. [sgpt/handlers/chat_handler.py:72-78]() |
| `exists(chat_id)` | Returns `True` if `_read` returns a non-empty list. [sgpt/handlers/chat_handler.py:88-89]() |
| `invalidate(chat_id)` | Deletes the session file with `unlink(missing_ok=True)`. [sgpt/handlers/chat_handler.py:80-82]() |
| `get_messages(chat_id)` | Returns list of `"role: content"` strings for display. [sgpt/handlers/chat_handler.py:84-86]() |
| `list()` | Globs `storage_path/*` sorted by modification time (ascending). [sgpt/handlers/chat_handler.py:91-95]() |

### Message Truncation

`_write` never simply overwrites the file with the full unbounded history. It retains the **first message** (the system role definition) and keeps only the most recent `CHAT_CACHE_LENGTH - 1` non-system messages:

[sgpt/handlers/chat_handler.py:74-78]()

```python
truncated_messages = (
    messages[:1] + messages[1 + max(0, len(messages) - self.length) :]
)
```

This prevents the context window from growing indefinitely while always preserving the role instruction.

### Decorator Behavior

When used as a decorator via `__call__`, `ChatSession` intercepts a call to `get_completion` and:

1. Pops `chat_id` from `kwargs`. [sgpt/handlers/chat_handler.py:46]()
2. Reads prior messages from disk with `_read(chat_id)`. [sgpt/handlers/chat_handler.py:52]()
3. Prepends them to `kwargs["messages"]`. [sgpt/handlers/chat_handler.py:53-55]()
4. Yields tokens from the wrapped function. [sgpt/handlers/chat_handler.py:57-59]()
5. Appends the assembled `assistant` reply to the message list. [sgpt/handlers/chat_handler.py:60]()
6. Writes the updated list back to disk with `_write`. [sgpt/handlers/chat_handler.py:61]()

Sources: [sgpt/handlers/chat_handler.py:37-96]()

---

## `ChatHandler` — The Session Coordinator

`ChatHandler` subclasses `Handler` and manages the lifecycle of a named session.

### Initialization and the `temp` Session ID

When `--chat temp` is used, `ChatHandler.__init__` immediately calls `chat_session.invalidate("temp")` to delete any leftover file before the new session starts. This gives a clean, one-off session that doesn't accumulate across invocations.

[sgpt/handlers/chat_handler.py:106-108]()

```python
if chat_id == "temp":
    self.chat_session.invalidate(chat_id)
```

### Role Consistency Validation

Every time a new prompt is sent to an existing session, `validate()` checks that the role being used matches the role the session was started with:

**Role validation flow:**

```mermaid
flowchart TD
    A["ChatHandler.validate()"] --> B{"self.initiated?\n(ChatSession.exists)"}
    B -- "No" --> Z["OK - first turn"]
    B -- "Yes" --> C["get_role_name from\ninitial system message"]
    C --> D{"self.role.name ==\nDefaultRoles.DEFAULT?"}
    D -- "Yes" --> E["Adopt session's original role\nvia SystemRole.get(chat_role_name)"]
    D -- "No" --> F{"self.is_same_role?\n(role.same_role check)"}
    F -- "Yes" --> G["OK - same role"]
    F -- "No" --> H["Raise UsageError:\ncannot change chat role"]
```

This prevents mixing `--shell` and `--code` conversations within a single session. If the user passes the generic default role, `ChatHandler` automatically inherits whatever role was used to start the session.

Sources: [sgpt/handlers/chat_handler.py:110-120](), [sgpt/handlers/chat_handler.py:150-163]()

---

## Request Flow for a Chat Turn

**Sequence diagram — multi-turn chat request:**

```mermaid
sequenceDiagram
    actor User
    participant app as "sgpt/app.py"
    participant ChatHandler as "ChatHandler"
    participant ChatSession as "ChatSession\n(decorator)"
    participant disk as "CHAT_CACHE_PATH/<chat_id>"
    participant LLM as "Handler.get_completion"

    User->>app: "sgpt --chat conv_1 'next prompt'"
    app->>ChatHandler: "handle(prompt, ...)"
    ChatHandler->>ChatHandler: "make_messages(prompt)"
    ChatHandler->>ChatSession: "get_completion(messages=..., chat_id='conv_1')"
    ChatSession->>disk: "_read('conv_1')"
    disk-->>ChatSession: "prior messages []"
    ChatSession->>ChatSession: "append new messages"
    ChatSession->>LLM: "super().get_completion(**kwargs)"
    LLM-->>ChatSession: "yield tokens"
    ChatSession->>ChatSession: "accumulate response_text"
    ChatSession->>disk: "_write(updated_messages, 'conv_1')"
    ChatSession-->>ChatHandler: "yield tokens"
    ChatHandler-->>User: "printed response"
```

Sources: [sgpt/handlers/chat_handler.py:37-63](), [sgpt/handlers/chat_handler.py:172-177](), [sgpt/app.py:222-230]()

---

## `make_messages` — What Gets Sent

`ChatHandler.make_messages` produces only the **new** messages for each turn. The `ChatSession` decorator is responsible for prepending history. On the first turn (session file does not exist), the system message is included. On subsequent turns it is omitted because it is already stored in the session file.

[sgpt/handlers/chat_handler.py:165-170]()

```python
def make_messages(self, prompt: str) -> List[Dict[str, str]]:
    messages = []
    if not self.initiated:
        messages.append({"role": "system", "content": self.role.role})
    messages.append({"role": "user", "content": prompt})
    return messages
```

| Turn | Messages produced by `make_messages` | After `ChatSession` prepends history |
|---|---|---|
| First | `[system, user]` | `[system, user]` |
| Second | `[user]` | `[system, user, assistant, user]` |
| Nth | `[user]` | `[system, …all prior turns…, user]` |

Sources: [sgpt/handlers/chat_handler.py:165-177]()

---

## Inspection Commands

### `--list-chats` / `-lc`

Calls `ChatHandler.list_ids`, which delegates to `ChatSession.list()`. Sessions are printed sorted by last modification time (oldest first).

```shell
sgpt --list-chats
# /tmp/chat_cache/conversation_1
# /tmp/chat_cache/conversation_2
```

Sources: [sgpt/app.py:113-120](), [sgpt/handlers/chat_handler.py:127-132]()

### `--show-chat <id>`

Calls `ChatHandler.show_messages(chat_id, markdown)`. Messages are read via `ChatSession.get_messages`, which formats each entry as `"role: content"`.

Rendering behavior depends on whether the session's system message contains the string `"APPLY MARKDOWN"` and whether `--md` is active:

| System message contains `"APPLY MARKDOWN"` | `--md` active | Rendering |
|---|---|---|
| Yes | Yes | `assistant` messages rendered via `rich.Markdown`; user messages colored. [sgpt/handlers/chat_handler.py:136-144]() |
| No (or `--no-md`) | Either | All messages printed with alternating colors (configured `DEFAULT_COLOR` / green). [sgpt/handlers/chat_handler.py:146-148]() |

Sources: [sgpt/app.py:108-112](), [sgpt/handlers/chat_handler.py:134-149]()

---

## Configuration Reference

| `.sgptrc` key | Environment variable | Type | Default | Effect |
|---|---|---|---|---|
| `CHAT_CACHE_PATH` | `CHAT_CACHE_PATH` | Path | `/tmp/chat_cache` | Where session files are written |
| `CHAT_CACHE_LENGTH` | `CHAT_CACHE_LENGTH` | int | `100` | Maximum messages kept per session |

These are read at module load time in `chat_handler.py` and used to initialize the class-level `ChatSession` instance.

Sources: [sgpt/handlers/chat_handler.py:15-16](), [sgpt/config.py:14-23]()

---

# Page: REPL Mode

# REPL Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sgpt/handlers/chat_handler.py](sgpt/handlers/chat_handler.py)
- [sgpt/handlers/default_handler.py](sgpt/handlers/default_handler.py)
- [sgpt/handlers/repl_handler.py](sgpt/handlers/repl_handler.py)

</details>



This page documents the `--repl` option in `sgpt`: how the interactive input loop is structured, how multiline input works, how the shell REPL variant behaves, and how stdin content is blended with the first interactive prompt. For information about single-turn chat sessions that persist across separate `sgpt` invocations, see [Chat Sessions](#4.4). For the underlying handler class hierarchy that REPL mode is built on, see [Handler System](#3.3).

---

## Overview

REPL mode (Read–Eval–Print Loop) starts a persistent, interactive conversation session in the terminal. Unlike `--chat`, which requires a new `sgpt` invocation for each turn, `--repl` keeps the process alive and prompts for successive user inputs in a loop. Each exchange is saved to the same `ChatSession` storage used by `--chat`, so sessions started with one option can be continued with the other.

**Invocation:**

```shell
sgpt --repl <session-id>
sgpt --repl temp              # temporary session, same semantics
sgpt --repl temp --shell      # shell REPL variant
sgpt --repl temp --code       # code generation loop
```

Sources: [sgpt/handlers/repl_handler.py:13-66]()

---

## Class Structure

`ReplHandler` inherits from `ChatHandler`, which inherits from `Handler`. All LLM communication, caching, streaming, and chat persistence are handled by the parent classes. `ReplHandler` adds the interactive loop and shell-REPL-specific branching for command execution and description.

**REPL Handler Inheritance and Entity Map**

```mermaid
classDiagram
    class Handler {
        <<sgpt/handlers/handler.py>>
        +SystemRole role
        +bool markdown
        +make_messages(prompt)*
        +get_completion(**kwargs)
        +handle(prompt, **kwargs)
    }

    class ChatHandler {
        <<sgpt/handlers/chat_handler.py>>
        +str chat_id
        +bool initiated
        +ChatSession chat_session
        +make_messages(prompt)
        +get_completion(**kwargs)
        +handle(prompt, **kwargs)
        +show_messages(chat_id, markdown)
    }

    class ReplHandler {
        <<sgpt/handlers/repl_handler.py>>
        +handle(init_prompt, **kwargs)
        +_get_multiline_input()
    }

    Handler <|-- ChatHandler
    ChatHandler <|-- ReplHandler
```

Sources: [sgpt/handlers/repl_handler.py:13-15](), [sgpt/handlers/chat_handler.py:98-102](), [sgpt/handlers/default_handler.py:12-16]()

---

## The Interactive Loop

The core of REPL mode is the `while True` loop inside `ReplHandler.handle()`. The loop:

1. Prints an informational banner. If the role is `DefaultRoles.SHELL`, it specifically mentions the `[e]` (execute) and `[d]` (describe) commands [sgpt/handlers/repl_handler.py:30-38]().
2. If `init_prompt` is set (from stdin or a CLI argument), displays it inside a visual rule and waits for the first interactive prompt before combining them [sgpt/handlers/repl_handler.py:40-44]().
3. Reads a line from the user with `typer.prompt(">>>", prompt_suffix=" ")` [sgpt/handlers/repl_handler.py:48]().
4. Dispatches based on the input value (exit, multiline, shell-execute, shell-describe, or normal).
5. Calls `super().handle()` (`ChatHandler.handle()`) to send the prompt and append the exchange to the persistent session [sgpt/handlers/repl_handler.py:66]().

**REPL Loop Dispatch Flowchart**

```mermaid
flowchart TD
    start["ReplHandler.handle(init_prompt, **kwargs)"]
    initiated_check{"self.initiated?"}
    show_hist["ChatHandler.show_messages()\n(display prior history)"]
    banner["typer.secho(info_message)"]
    init_check{"init_prompt\nset?"}
    show_input["Rich Rule: Input\ntyper.echo(init_prompt)"]
    prompt_loop["typer.prompt('>>>')\nreads user input"]

    triple_quote{"prompt == '\"\"\"'?"}
    multiline["_get_multiline_input()\ncollects until closing '\"\"\"'"]

    exit_check{"prompt == 'exit()'?"}
    do_exit["raise typer.Exit()"]

    merge_init{"init_prompt set?\n(first turn only)"}
    merge["prompt = init_prompt + '\\n\\n\\n' + prompt\ninit_prompt = ''"]

    shell_check{"role == DefaultRoles.SHELL?"}
    exec_check{"prompt == 'e'?"}
    desc_check{"prompt == 'd'?"}
    run_cmd["run_command(full_completion)"]
    describe["DefaultHandler(DESCRIBE_SHELL).handle(full_completion)"]
    chat["super().handle(prompt)\n(ChatHandler)\nfull_completion = result"]

    start --> initiated_check
    initiated_check -->|"yes"| show_hist
    initiated_check -->|"no"| banner
    show_hist --> banner
    banner --> init_check
    init_check -->|"yes"| show_input
    init_check -->|"no"| prompt_loop
    show_input --> prompt_loop

    prompt_loop --> triple_quote
    triple_quote -->|"yes"| multiline
    triple_quote -->|"no"| exit_check
    multiline --> exit_check
    exit_check -->|"yes"| do_exit
    exit_check -->|"no"| merge_init
    merge_init -->|"yes"| merge
    merge_init -->|"no"| shell_check
    merge --> shell_check

    shell_check -->|"yes"| exec_check
    shell_check -->|"no"| chat
    exec_check -->|"yes"| run_cmd
    exec_check -->|"no"| desc_check
    desc_check -->|"yes"| describe
    desc_check -->|"no"| chat
    run_cmd --> prompt_loop
    describe --> prompt_loop
    chat --> prompt_loop
```

Sources: [sgpt/handlers/repl_handler.py:24-66]()

---

## Multiline Input

Typing `"""` as a standalone line at the `>>>` prompt switches to multiline collection mode. The `_get_multiline_input()` method then prompts with `...` until another standalone `"""` line is entered [sgpt/handlers/repl_handler.py:18-22]().

The implementation uses `typer.prompt("...", prompt_suffix="")` in a loop, collecting lines until the terminator is seen:

```python
while (user_input := typer.prompt("...", prompt_suffix="")) != '"""':
    multiline_input += user_input + "\n"
```

Sources: [sgpt/handlers/repl_handler.py:18-22]()

---

## stdin and the `__sgpt__eof__` Sentinel

When stdin is piped into `sgpt --repl`, command-line integration reads from `sys.stdin` until it encounters the `__sgpt__eof__` sentinel. This allows users to provide an initial context via a pipe while still maintaining an interactive session afterwards.

On the first interactive turn, the prompt and the collected stdin (`init_prompt`) are merged:

```python
if init_prompt:
    prompt = f"{init_prompt}\n\n\n{prompt}"
    init_prompt = ""
```

To ensure the REPL can continue to receive user input after the pipe is exhausted, the application attempts to reopen `sys.stdin` to the TTY (`/dev/tty` on POSIX or `CON` on Windows).

**stdin + Interactive Prompt Entity Map**

```mermaid
sequenceDiagram
    participant STDIN as "sys.stdin (Pipe)"
    participant REPL as "ReplHandler.handle()"
    participant CHAT as "ChatHandler.handle()"

    STDIN->>REPL: "init_prompt content via __sgpt__eof__"
    Note over REPL: Reads interactive prompt via typer.prompt('>>>')
    REPL->>REPL: "Merges init_prompt + user prompt"
    REPL->>CHAT: "super().handle(prompt=merged)"
    CHAT-->>REPL: "LLM completion generator"
```

Sources: [sgpt/handlers/repl_handler.py:24-66](), [sgpt/handlers/chat_handler.py:173-177]()

---

## Shell REPL Mode

When `--repl` is used with the `SHELL` role, the loop provides two special single-character commands to interact with the LLM's generated output [sgpt/handlers/repl_handler.py:56-64]():

| Input | Action | Implementation |
|-------|--------|----------------|
| `e`   | Executes the last generated command | `run_command(full_completion)` [sgpt/handlers/repl_handler.py:58]() |
| `d`   | Describes the last generated command | `DefaultHandler(DefaultRoles.DESCRIBE_SHELL.get_role(), self.markdown).handle(prompt=full_completion, **kwargs)` [sgpt/handlers/repl_handler.py:61-64]() |

`full_completion` stores the string returned by the last call to `super().handle()`, ensuring that `e` and `d` always operate on the most recent LLM response [sgpt/handlers/repl_handler.py:66]().

Sources: [sgpt/handlers/repl_handler.py:56-66]()

---

## Session Persistence and Resuming

`ReplHandler` leverages `ChatHandler`'s `ChatSession` to persist messages to disk [sgpt/handlers/chat_handler.py:98-100](). 

1. **History Display**: Upon starting, if `self.initiated` is true, the handler calls `self.show_messages()` to print the existing conversation [sgpt/handlers/repl_handler.py:25-28]().
2. **Validation**: `ChatHandler.validate()` ensures that the role used to resume a session matches the role that initiated it [sgpt/handlers/chat_handler.py:150-164]().
3. **Temp Sessions**: If the session ID is `temp`, the session is invalidated (cleared) at the start of the `ChatHandler` initialization [sgpt/handlers/chat_handler.py:106-108]().

Sources: [sgpt/handlers/repl_handler.py:25-28](), [sgpt/handlers/chat_handler.py:98-110](), [sgpt/handlers/chat_handler.py:150-164]()

---

## Exiting REPL Mode

The REPL loop is terminated in two ways:
1. **Command**: Typing `exit()` at the prompt triggers a `typer.Exit()` exception [sgpt/handlers/repl_handler.py:51-52]().
2. **Signal**: Pressing `Ctrl+C` sends a `SIGINT`, which is handled by the Python interpreter (typically raising `KeyboardInterrupt`).

Sources: [sgpt/handlers/repl_handler.py:51-52]()

---

## Code Map

| Symbol | File | Role |
|--------|------|------|
| `ReplHandler` | [sgpt/handlers/repl_handler.py:13]() | Class managing the REPL loop and shell-specific commands. |
| `ChatHandler` | [sgpt/handlers/chat_handler.py:98]() | Base class for REPL; handles history persistence and LLM calls. |
| `ChatSession` | [sgpt/handlers/chat_handler.py:19]() | Decorator/Utility for reading/writing chat history JSON files. |
| `run_command` | [sgpt/utils.py:8]() | Utility used by Shell REPL to execute the generated command. |
| `DefaultRoles.SHELL` | [sgpt/role.py]() | Constant used to determine if shell-specific REPL logic should be active. |

Sources: [sgpt/handlers/repl_handler.py:1-66](), [sgpt/handlers/chat_handler.py:1-177]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/format.sh](scripts/format.sh)
- [scripts/lint.sh](scripts/lint.sh)

</details>



This page provides an overview of development processes, testing methodologies, continuous integration, deployment pipelines, and contribution guidelines for Shell GPT. It documents how the codebase is maintained, tested, built, and released to users.

For more specific information on individual topics, see the subsections on [Testing](#5.1), [CI/CD Pipelines](#5.2), [Docker Support](#5.3), and [Contributing Guide](#5.4).

## Development Environment Setup and Quality Assurance

Setting up a development environment for Shell GPT involves installing the package in editable mode with development and testing extras. The project uses `hatchling` as the build backend [pyproject.toml:1-3](). Code formatting, linting, and type checking are strictly enforced via project scripts and static analysis tools defined in `pyproject.toml` [pyproject.toml:40-52]().

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        DevWorkflow["DevelopmentWorkflow"]
        Formatting["CodeFormatting"]
        LintingAndTyping["StaticAnalysisAndLinting"]
    end

    subgraph "CodeEntitySpace"
        PyProject["pyproject.toml"]
        FormatScript["scripts/format.sh"]
        LintScript["scripts/lint.sh"]
        RuffTool["ruff"]
        BlackTool["black"]
        IsortTool["isort"]
        MypyTool["mypy"]
        CodespellTool["codespell"]
    end

    DevWorkflow --> PyProject
    Formatting --> FormatScript
    FormatScript --> RuffTool
    FormatScript --> BlackTool
    FormatScript --> IsortTool
    FormatScript --> CodespellTool

    LintingAndTyping --> LintScript
    LintScript --> MypyTool
    LintScript --> RuffTool
    LintScript --> BlackTool
    LintScript --> IsortTool
    LintScript --> CodespellTool
```
*Figure 1: Mapping development workflows to code quality scripts and tools.*

Shell GPT is developed with strict typing requirements and employs several code quality tools defined in `pyproject.toml`:
- **Black**: Code formatter [pyproject.toml:44]()
- **isort**: Import sorter [pyproject.toml:43]()
- **ruff**: Fast Python linter [pyproject.toml:50]()
- **mypy**: Static type checker [pyproject.toml:45]()
- **codespell**: Spell checker for source code [pyproject.toml:47]()

To set up your development environment:
1. Create and activate a virtual environment.
2. Install dependencies including development and test requirements:
   ```bash
   pip install -e ".[dev,test]"
   ```

Sources:
- [pyproject.toml:1-52]()
- [scripts/format.sh:1-7]()
- [scripts/lint.sh:1-10]()

## Testing Framework

Testing is a critical aspect of Shell GPT development. The project uses `pytest` alongside specialized utilities, mocks for the completion boundary and printers, and comprehensive integration test suites.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        TestExecution["TestExecutionSuite"]
        TestConfig["TestConfiguration"]
    end

    subgraph "CodeEntitySpace"
        PyTest["pytest"]
        TestDeps["pyproject.toml[test]"]
        CodespellAction[".github/workflows/codespell.yml"]
    end

    TestExecution --> PyTest
    TestConfig --> TestDeps
    CodespellAction --> PyTest
```
*Figure 2: Mapping test specifications and spellchecking workflows to configuration and execution entities.*

### Key Testing Components:
- **Mocking**: Tests frequently mock the completion boundary and printer layers to avoid actual LLM network calls.
- **Test Runners**: Standard dependencies include `pytest` and `requests-mock` [pyproject.toml:40-42]().
- **CI Integration**: Tests are executed across a matrix of Python versions (3.10 to 3.13) in GitHub Actions.

For details, see [Testing](#5.1).

Sources:
- [pyproject.toml:40-48]()
- [.github/workflows/codespell.yml:1-22]()

## CI/CD Pipelines and Packaging

Shell GPT employs GitHub Actions for continuous integration and deployment, managing linting, testing, multi-architecture Docker image publishing, and automated PyPI releases with Sigstore signing.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        CIWorkflow["ContinuousIntegration"]
        ReleaseWorkflow["ReleaseAutomation"]
        SpellCheck["SpellCheckingWorkflow"]
    end

    subgraph "CodeEntitySpace"
        LintScript["scripts/lint.sh"]
        PyProject["pyproject.toml"]
        VersionFile["sgpt/__version__.py"]
        CodespellYml[".github/workflows/codespell.yml"]
    end

    CIWorkflow --> LintScript
    ReleaseWorkflow --> PyProject
    ReleaseWorkflow --> VersionFile
    SpellCheck --> CodespellYml
```
*Figure 3: Mapping CI/CD pipelines to underlying configuration and validation scripts.*

### Workflow Summary
- **Lint and Test**: Runs linting via `scripts/lint.sh` and test suites across supported Python environments.
- **Release**: Triggered by version changes in `sgpt/__version__.py` [pyproject.toml:62-63](), automating wheel builds via `hatchling` [pyproject.toml:1-3](), PyPI publishing, and Sigstore signing.
- **Docker**: Builds multi-arch container images for the GitHub Container Registry (GHCR).
- **Codespell**: Validates spelling across source files via dedicated workflows [.github/workflows/codespell.yml:1-22]().

For details, see [CI/CD Pipelines](#5.2).

Sources:
- [pyproject.toml:1-3, 62-63]()
- [.github/workflows/codespell.yml:1-22]()
- [scripts/lint.sh:1-10]()

## Docker Support

Shell GPT provides containerized execution configurations via a dedicated `Dockerfile` and devcontainer setups. This isolates the runtime environment, manages python dependencies cleanly, and ensures consistent shell behavior across platforms.

The Docker setup includes:
- **Base Image**: Lightweight Python container images.
- **Volume Persistence**: A designated volume at `/tmp/shell_gpt` for caching and configuration storage.
- **Entrypoint**: Configured to execute the `sgpt` command line interface directly via package entrypoints [pyproject.toml:54-55]().

For details, see [Docker Support](#5.3).

Sources:
- [pyproject.toml:54-55]()

## Contributing Guide

Contributing to Shell GPT requires adhering to code style, formatting, and linting guidelines. Automated scripts simplify enforcement.

### Code Quality Enforcement
- **`scripts/format.sh`**: Automatically formats code and fixes issues using `ruff --fix`, `black`, `isort`, and `codespell --write-changes` [scripts/format.sh:1-7]().
- **`scripts/lint.sh`**: Validates compliance with `mypy`, `ruff`, `black --check`, `isort --check-only`, and `codespell` [scripts/lint.sh:1-10]().

### Versioning and Metadata
The project version is single-sourced in `sgpt/__version__.py` [pyproject.toml:62-63](), which `hatchling` reads dynamically during builds.

For details, see [Contributing Guide](#5.4).

Sources:
- [pyproject.toml:62-63]()
- [scripts/format.sh:1-7]()
- [scripts/lint.sh:1-10]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/test.sh](scripts/test.sh)
- [tests/__init__.py](tests/__init__.py)
- [tests/_integration.py](tests/_integration.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_default.py](tests/test_default.py)
- [tests/utils.py](tests/utils.py)

</details>



This document describes the testing framework and utilities used in the Shell GPT (`sgpt`) project. It covers the structure of unit and integration tests, mocking strategies for LLM boundaries and terminal output, and the management of temporary test artifacts like chat histories.

## Testing Overview

Shell GPT employs a comprehensive testing approach focusing on the command-line interface and the handlers that process LLM requests. The suite uses `pytest` alongside `typer.testing.CliRunner` to simulate terminal interactions and `unittest.mock` to isolate the application from external API calls.

### System Mapping: Natural Language to Code Entities

The following diagram bridges the gap between high-level testing concepts and the specific code entities used to implement them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["CLI Input & Flags"]
        LLM_Resp["LLM Response Mocking"]
        Verify["Output Verification"]
        State["Chat History State"]
    end

    subgraph "Code Entity Space"
        direction TB
        Input --> runner["runner.invoke() (tests/utils.py)"]
        Input --> cmd_args["cmd_args() (tests/utils.py)"]
        LLM_Resp --> mock_comp["mock_comp() (tests/utils.py)"]
        LLM_Resp --> comp_args["comp_args() (tests/utils.py)"]
        Verify --> live_print["live_print (sgpt/printer.py)"]
        State --> CHAT_CACHE_PATH["CHAT_CACHE_PATH (sgpt/config.py)"]
    end
```

Sources: [tests/utils.py:12-69](), [tests/test_default.py:1-15]()

## Test Utility Helpers

To ensure consistency across the test suite, several helpers in `tests/utils.py` standardize how the CLI is invoked and how the LLM boundary is mocked.

| Helper | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `runner` | A `typer.testing.CliRunner` instance. | Used to invoke the `app` command in an isolated environment [tests/utils.py:12-16](). |
| `mock_comp` | Simulates a streaming LLM response. | Generates a list of `ChatCompletionChunk` objects from a provided string [tests/utils.py:26-43](). |
| `cmd_args` | Formats CLI arguments for the runner. | Automatically appends `--no-cache` and `--no-functions` to prevent test side effects [tests/utils.py:45-56](). |
| `comp_args` | Generates expected LLM call parameters. | Constructs the dictionary of arguments (messages, model, temperature) expected by the handler [tests/utils.py:58-69](). |

Sources: [tests/utils.py:12-69]()

## Conftest Fixtures

The test suite uses `conftest.py` to establish global configuration and fixtures across all test modules.

- **`mock_os_name`**: Automatically patches `os.name` to `"test"` for all tests using an `autouse=True` fixture [tests/conftest.py:6-8]().

```mermaid
graph TD
    subgraph "Conftest Fixtures"
        conftest["tests/conftest.py"] --> autouse["@pytest.fixture(autouse=True)"]
        autouse --> monkeypatch["monkeypatch.setattr(os, 'name', 'test')"]
    end
```

Sources: [tests/conftest.py:1-8]()

## Mocking Strategies

Tests extensively use `@patch` to intercept calls at primary boundaries: the LLM API, the printer layer, and the operating system.

### LLM and Printer Mocking
By mocking `sgpt.handlers.handler.completion`, tests can verify that the correct system role and prompt were sent to the LLM without making actual network requests [tests/test_default.py:17-26](). Similarly, mocking printer classes or console outputs allows tests to verify rendering behavior [tests/test_default.py:41-56]().

```mermaid
sequenceDiagram
    participant Test as test_default
    participant Runner as CliRunner
    participant Handler as Handler.get_completion
    participant Completion as sgpt.handlers.handler.completion

    Test->>Completion: @patch("sgpt.handlers.handler.completion")
    Test->>Runner: invoke(app, cmd_args(**args))
    Runner->>Handler: Executes Typer command main()
    Handler->>Completion: Calls completion(comp_args)
    Completion-->>Handler: Returns mock_comp() chunks
    Test->>Completion: completion.assert_called_once_with(...)
    Test->>Test: assert result.exit_code == 0
```

Sources: [tests/test_default.py:17-27]()

## Chat History Management

Tests involving `--chat` or `--repl` must manage session files stored in `CHAT_CACHE_PATH`. To ensure test isolation:
1. Tests define a unique `chat_name` (e.g., `_test`) [tests/test_default.py:45]().
2. The corresponding file is unlinked (deleted) before the test runs using `chat_path.unlink(missing_ok=True)` [tests/test_default.py:47]().
3. After the test, the file is deleted again to clean up the environment [tests/test_default.py:125]().

This process validates that `ChatSession` correctly rehydrates message history and maintains role consistency across turns [tests/test_default.py:96-105]().

Sources: [tests/test_default.py:43-126]()

## Integration Tests

The `tests/_integration.py` file contains the `TestShellGpt` class, which inherits from `unittest.TestCase`. Unlike unit tests, these are designed to execute real commands and interact with actual LLM backends.

### Integration Test Structure
- **Setup**: `setUpClass` verifies that the environment is correctly configured (e.g., `DEFAULT_MODEL` is set to `gpt-5.4-mini` and streaming is enabled) [tests/_integration.py:33-42]().
- **Logic Verification**: The `test_code` method generates Python code via the LLM, writes it to a `NamedTemporaryFile`, and executes it using `subprocess.run` to verify the code's output matches expected logic (e.g., multiplication of arguments) [tests/_integration.py:80-116]().
- **State Persistence**: Tests like `test_chat_default` use `uuid4` to create unique chat IDs and verify that the LLM remembers information across separate CLI invocations [tests/_integration.py:117-136]().

Sources: [tests/_integration.py:1-136]()

## Shell and REPL Testing

Testing the interactive REPL and Shell modes requires simulating user input via the `input` parameter of `runner.invoke`.

- **Sentinels**: The `__sgpt__eof__` sentinel is used in inputs to signal the end of a multi-line or stdin block [tests/test_default.py:136]().
- **REPL Loops**: For `--repl` mode, inputs simulate a sequence of conversational prompts followed by `exit()` [tests/test_default.py:136]().
- **Stdin Combination**: REPL and chat modes validate correct integration when piped with standard input streams (`test_default_repl_stdin`) [tests/test_default.py:158-190]().

Sources: [tests/test_default.py:129-190]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/lint_test.yml](.github/workflows/lint_test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [sgpt/__version__.py](sgpt/__version__.py)
- [sgpt/cache.py](sgpt/cache.py)

</details>



This page documents the GitHub Actions workflows that automate linting, testing, publishing, and container image delivery for ShellGPT. It covers trigger conditions, job sequencing, tooling, and the artifacts each workflow produces.

For information about the tools these workflows invoke (`black`, `isort`, `ruff`, `mypy`, `codespell`) and how to run them locally, see [Contributing Guide](#5.4). For details on the Docker image itself (base image, volumes, environment variables), see [Docker Support](#5.3). For how the test suite is structured, see [Testing](#5.1).

---

## Workflow Overview

| Workflow file | Trigger | Primary output |
|---|---|---|
| `.github/workflows/lint_test.yml` | Push or PR to `main` | Test pass/fail signal across Python versions |
| `.github/workflows/codespell.yml` | Push or PR to `main` | Spelling error report |
| `.github/workflows/release.yml` | Push to `main` that modifies `sgpt/__version__.py` | PyPI package + signed GitHub Release |
| `.github/workflows/docker.yml` | Any git tag push | Multi-arch container image on GHCR |

Sources: [.github/workflows/lint_test.yml:1-10](), [.github/workflows/release.yml:1-8](), [.github/workflows/docker.yml:1-6](), [.github/workflows/codespell.yml:1-8]()

---

## Pipeline Dependency Diagram

**Diagram: Workflow trigger and sequencing relationships**

```mermaid
flowchart TD
    push_main["Push to main"]
    pr_main["Pull Request to main"]
    version_change["Push to main\n(sgpt/__version__.py modified)"]
    tag_push["Git tag pushed\n(created by release.yml)"]

    push_main --> lint_test[".github/workflows/lint_test.yml"]
    push_main --> codespell[".github/workflows/codespell.yml"]
    pr_main --> lint_test
    pr_main --> codespell

    version_change --> release[".github/workflows/release.yml"]

    release --> pypi["PyPI: shell-gpt"]
    release --> gh_release["GitHub Release\n(with Sigstore signatures)"]
    gh_release --> tag_push

    tag_push --> docker[".github/workflows/docker.yml"]
    docker --> ghcr["GHCR: ghcr.io/TheR1D/shell_gpt"]
```

Sources: [.github/workflows/lint_test.yml:1-10](), [.github/workflows/release.yml:1-8](), [.github/workflows/docker.yml:1-7](), [.github/workflows/codespell.yml:1-8]()

---

## `lint_test.yml` — Lint and Test

### Trigger

Runs on every push and every pull request targeting the `main` branch [.github/workflows/lint_test.yml:3-9](). There is no path filter, so any file change in the repository triggers it.

### Matrix

The job runs in parallel across three Python versions: `3.10`, `3.11`, and `3.12` [.github/workflows/lint_test.yml:15-16](). All three must pass for the workflow to succeed.

### Steps

| Step | Command | What it checks |
|---|---|---|
| Install dependencies | `pip install ."[dev,test]"` | Installs the package with all dev and test extras [.github/workflows/lint_test.yml:26]() |
| black | `black sgpt tests --check` | Code formatting [.github/workflows/lint_test.yml:28]() |
| isort | `isort sgpt tests scripts --check-only` | Import ordering [.github/workflows/lint_test.yml:30]() |
| ruff | `ruff sgpt tests scripts` | Fast lint rules [.github/workflows/lint_test.yml:32]() |
| mypy | `mypy sgpt --exclude llm_functions` | Static type checking (excludes `sgpt/llm_functions/`) [.github/workflows/lint_test.yml:34]() |
| tests | `pytest tests/ -p no:warnings -v -s` | Full test suite [.github/workflows/lint_test.yml:38]() |

The test step sets `OPENAI_API_KEY=test_api_key` in the environment [.github/workflows/lint_test.yml:37]() so that the `Config` initialization does not prompt for an API key during test execution.

**Diagram: lint_test.yml job structure**

```mermaid
flowchart LR
    trigger["Push or PR to main"]
    trigger --> matrix["Matrix: python-version\n3.10 / 3.11 / 3.12"]
    matrix --> checkout["actions/checkout@v3"]
    checkout --> setup["actions/setup-python@v3"]
    setup --> install["pip install .[dev,test]"]
    install --> black["black sgpt tests --check"]
    install --> isort["isort sgpt tests scripts --check-only"]
    install --> ruff["ruff sgpt tests scripts"]
    install --> mypy["mypy sgpt --exclude llm_functions"]
    install --> pytest["pytest tests/ -p no:warnings -v -s\n(OPENAI_API_KEY=test_api_key)"]
```

Sources: [.github/workflows/lint_test.yml:1-38]()

---

## `codespell.yml` — Spelling Check

### Trigger

Runs on every push and every pull request to `main`, identical to `lint_test.yml` [.github/workflows/codespell.yml:4-8]().

### Steps

The workflow checks out the repository and runs spelling checks against the full working tree [.github/workflows/codespell.yml:21-22](). It operates with read-only `contents` permissions [.github/workflows/codespell.yml:10-11]().

This workflow runs independently of `lint_test.yml` and does not block or depend on it.

Sources: [.github/workflows/codespell.yml:1-22]()

---

## `release.yml` — Publish to PyPI and Create GitHub Release

### Trigger

Runs only when a push to `main` includes a change to `sgpt/__version__.py` [.github/workflows/release.yml:6-8](). This file is the single source of truth for the package version number (`__version__ = "1.5.1"`) [sgpt/__version__.py:1]().

### Job Chain

The release workflow contains three dependent jobs that run sequentially:

```mermaid
flowchart LR
    build["build\n(Build distribution)"]
    publish["publish-to-pypi\n(needs: build)"]
    github_release["github-release\n(needs: publish-to-pypi)"]

    build --> publish --> github_release

    build -->|"artifact: python-package-distributions"| artifact_store["dist/*.whl\ndist/*.tar.gz"]
    artifact_store -->|"download-artifact"| publish
    artifact_store -->|"download-artifact"| github_release
```

Sources: [.github/workflows/release.yml:12-98]()

### Job: `build`

- Runs on `ubuntu-latest` with Python `3.11` [.github/workflows/release.yml:13-20]().
- Installs `hatchling` [.github/workflows/release.yml:22-26]().
- Runs `python3 -m hatchling build` to produce both a wheel (`.whl`) and a source tarball (`.tar.gz`) [.github/workflows/release.yml:28]().
- Uploads both files as the `python-package-distributions` artifact [.github/workflows/release.yml:30-33]().

### Job: `publish-to-pypi`

- Downloads the `python-package-distributions` artifact [.github/workflows/release.yml:48-51]().
- Uses `pypa/gh-action-pypi-publish@release/v1` with `id-token: write` permission for OIDC trusted publishing — no stored PyPI API token is required [.github/workflows/release.yml:44-53]().
- The target environment is named `PyPI` and corresponds to `https://pypi.org/p/shell-gpt` [.github/workflows/release.yml:40-42]().

### Job: `github-release`

- Downloads the artifact again [.github/workflows/release.yml:67-70]().
- Extracts the version number from the tarball filename using a `grep` pattern: `\d+.\d+.\d+` [.github/workflows/release.yml:72-74]().
- Signs all distribution files (`.tar.gz` and `.whl`) using `sigstore/gh-action-sigstore-python@v3.0.0` [.github/workflows/release.yml:75-80](). Sigstore uses the OIDC identity token (`id-token: write`) for keyless signing [.github/workflows/release.yml:63]().
- Creates a GitHub Release tagged with the version string using `gh release create` [.github/workflows/release.yml:81-88]().
- Uploads the distribution files and their Sigstore signatures/certificates to the release using `gh release upload` [.github/workflows/release.yml:89-97]().

**Note:** The `gh release create` command creates a git tag equal to the version string. This tag push is what triggers `docker.yml`.

| Permission | Job | Reason |
|---|---|---|
| `id-token: write` | `publish-to-pypi` | OIDC trusted publishing to PyPI [.github/workflows/release.yml:44]() |
| `id-token: write` | `github-release` | Sigstore keyless signing [.github/workflows/release.yml:63]() |
| `contents: write` | `github-release` | Creating GitHub releases [.github/workflows/release.yml:62]() |

Sources: [.github/workflows/release.yml:1-98](), [sgpt/__version__.py:1]()

---

## `docker.yml` — Docker Image CI

### Trigger

Runs on any tag push (`tags: ['*']`) [.github/workflows/docker.yml:4-6](). In practice, tags are created by the `github-release` job in `release.yml`, making Docker image publication an automatic downstream step of a release.

### Steps

| Step | Action used | Purpose |
|---|---|---|
| Checkout | `actions/checkout@v3` | Fetch `Dockerfile` and sources [.github/workflows/docker.yml:15-16]() |
| Docker meta | `docker/metadata-action@v4` | Derive image tags from the git tag [.github/workflows/docker.yml:18-23]() |
| Set up QEMU | `docker/setup-qemu-action@v2` | Enable cross-platform emulation [.github/workflows/docker.yml:25-26]() |
| Set up Buildx | `docker/setup-buildx-action@v2` | Enable multi-platform builds [.github/workflows/docker.yml:28-29]() |
| Login to GHCR | `docker/login-action@v1` | Authenticate with `ghcr.io` using `GITHUB_TOKEN` [.github/workflows/docker.yml:31-36]() |
| Build and push | `docker/build-push-action@v4` | Build and push to GHCR [.github/workflows/docker.yml:38-44]() |

### Image Configuration

- **Registry:** `ghcr.io/${{ github.repository }}` (resolves to `ghcr.io/TheR1D/shell_gpt`) [.github/workflows/docker.yml:22]()
- **Platforms:** `linux/amd64` and `linux/arm64` [.github/workflows/docker.yml:41]()
- **Tag:** Derived from the triggering git tag via `docker/metadata-action` with `type=ref,event=tag` [.github/workflows/docker.yml:23]()

**Diagram: docker.yml build and push flow**

```mermaid
flowchart TD
    tag["Git tag push\n(e.g. 1.5.1)"]
    tag --> checkout["actions/checkout@v3"]
    checkout --> meta["docker/metadata-action@v4\nimages: ghcr.io/TheR1D/shell_gpt\ntags: type=ref,event=tag"]
    checkout --> qemu["docker/setup-qemu-action@v2\n(arm64 emulation)"]
    checkout --> buildx["docker/setup-buildx-action@v2"]
    meta --> login["docker/login-action@v1\nregistry: ghcr.io\nusername: github.actor\npassword: GITHUB_TOKEN"]
    qemu --> build["docker/build-push-action@v4\nplatforms: linux/amd64, linux/arm64\npush: true"]
    buildx --> build
    login --> build
    meta -->|"tags + labels"| build
    build --> ghcr["ghcr.io/TheR1D/shell_gpt:<version>"]
```

Sources: [.github/workflows/docker.yml:1-44]()

---

## End-to-End Release Flow

**Diagram: Full release lifecycle from version bump to container image**

```mermaid
sequenceDiagram
    participant dev as "Developer"
    participant repo as "GitHub (main branch)"
    participant lint_test_wf as "lint_test.yml"
    participant release_wf as "release.yml"
    participant pypi as "PyPI (shell-gpt)"
    participant gh_rel as "GitHub Releases"
    participant docker_wf as "docker.yml"
    participant ghcr as "GHCR (ghcr.io/TheR1D/shell_gpt)"

    dev->>repo: "Commit: bump sgpt/__version__.py"
    repo->>lint_test_wf: "Push to main (any file)"
    lint_test_wf-->>repo: "black / isort / ruff / mypy / pytest (3.10-3.12)"
    repo->>release_wf: "Push to main (__version__.py changed)"
    release_wf->>release_wf: "build: hatchling build -> dist/"
    release_wf->>pypi: "publish-to-pypi: pypa/gh-action-pypi-publish"
    release_wf->>release_wf: "github-release: sigstore sign dist/"
    release_wf->>gh_rel: "gh release create <version>"
    gh_rel->>docker_wf: "Tag push triggers docker.yml"
    docker_wf->>ghcr: "Build and push linux/amd64 + linux/arm64"
```

Sources: [.github/workflows/lint_test.yml:1-38](), [.github/workflows/release.yml:1-98](), [.github/workflows/docker.yml:1-44](), [sgpt/__version__.py:1]()

---

# Page: Docker Support

# Docker Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [Dockerfile](Dockerfile)
- [sgpt/integration.py](sgpt/integration.py)

</details>



This page documents how ShellGPT is packaged as a Docker image: the `Dockerfile` structure, build steps, the `/tmp/shell_gpt` volume, the `sgpt` entrypoint, and the environment variables used to configure behavior inside a container. Additionally, it covers the devcontainer setup for local development.

---

## Overview

The repository ships a `Dockerfile` that packages `sgpt` into a self-contained image [Dockerfile:1-16](). The image is published to GitHub Container Registry (GHCR) as `ghcr.io/ther1d/shell_gpt` on every tagged release. Persistent data (caches, chat history) is isolated in a Docker volume mounted at `/tmp/shell_gpt` [Dockerfile:12-14]().

**Build flow diagram:**

```mermaid
flowchart TD
    src["Source tree\n(COPY . /app)"]
    base["python:3-slim\n(base image)"]
    gcc["apt-get install gcc\n(build dependency)"]
    pip["pip install /app\n(installs sgpt + deps)"]
    mkdir["mkdir -p /tmp/shell_gpt\n(volume mount point)"]
    vol["VOLUME /tmp/shell_gpt\n(persistent data)"]
    ep["ENTRYPOINT [sgpt]\n(CLI entry)"]

    base --> src
    src --> gcc
    gcc --> pip
    pip --> mkdir
    mkdir --> vol
    vol --> ep
```

Sources: [Dockerfile:1-16]()

---

## Dockerfile Breakdown

The full `Dockerfile` is at [Dockerfile:1-16](). Each instruction is described in the table below.

| Line(s) | Instruction | Purpose |
|---------|-------------|---------|
| 1 | `FROM python:3-slim` | Minimal Debian-based Python 3 image [Dockerfile:1]() |
| 3–6 | `ENV` (×4) | Set container-specific runtime defaults (see [Environment Variables](#environment-variables)) [Dockerfile:3-6]() |
| 8 | `WORKDIR /app` | Set working directory for subsequent instructions [Dockerfile:8]() |
| 9 | `COPY . /app` | Copy entire repository into image [Dockerfile:9]() |
| 11 | `RUN apt-get install gcc` | Provides C compiler required by some Python dependencies [Dockerfile:11]() |
| 12 | `RUN pip install --no-cache /app` | Install `sgpt` from the local source tree [Dockerfile:12]() |
| 12 | `mkdir -p /tmp/shell_gpt` | Pre-create the volume mount point [Dockerfile:12]() |
| 14 | `VOLUME /tmp/shell_gpt` | Declare the persistent data volume [Dockerfile:14]() |
| 16 | `ENTRYPOINT ["sgpt"]` | Set `sgpt` as the container's executable [Dockerfile:16]() |

Sources: [Dockerfile:1-16]()

---

## Environment Variables

The `Dockerfile` sets four environment variables with container-appropriate defaults. These map directly onto configuration keys that `Config` reads at startup.

**Environment variable to config mapping:**

```mermaid
flowchart LR
    subgraph "Dockerfile ENV defaults"
        SI["SHELL_INTERACTION=false"]
        PM["PRETTIFY_MARKDOWN=false"]
        ON["OS_NAME=auto"]
        SN["SHELL_NAME=auto"]
    end

    subgraph "sgpt/config.py Config keys"
        cfg_si["SHELL_INTERACTION"]
        cfg_pm["PRETTIFY_MARKDOWN"]
        cfg_on["OS_NAME"]
        cfg_sn["SHELL_NAME"]
    end

    SI --> cfg_si
    PM --> cfg_pm
    ON --> cfg_on
    SN --> cfg_sn
```

Sources: [Dockerfile:3-6]()

| Variable | Default in Dockerfile | Effect |
|----------|-----------------------|--------|
| `SHELL_INTERACTION` | `false` | Disables the interactive `[E]xecute / [D]escribe / [A]bort` prompt in `--shell` mode [Dockerfile:3](). This is appropriate in containers since there is no persistent shell environment to execute commands in. |
| `PRETTIFY_MARKDOWN` | `false` | Disables markdown rendering [Dockerfile:4](). Avoids ANSI escape codes in piped output. |
| `OS_NAME` | `auto` | When `auto`, `sgpt` resolves the OS name at runtime [Dockerfile:5](). Override with e.g. `$(uname -s)` to match the host. |
| `SHELL_NAME` | `auto` | When `auto`, `sgpt` resolves the shell name at runtime [Dockerfile:6](). Override with e.g. `$(echo $SHELL)` to match the host. |

These variables can be overridden at `docker run` time via `--env`. The `OPENAI_API_KEY` variable is **not** baked into the image and must always be supplied at runtime.

Sources: [Dockerfile:3-6]()

---

## Persistent Volume

The `Dockerfile` declares `/tmp/shell_gpt` as a Docker volume [Dockerfile:14](). Both cache paths used by `sgpt` resolve to subdirectories under this location by default when running in the container.

| Config Key | Default Path | Content |
|------------|-------------|---------|
| `CHAT_CACHE_PATH` | `/tmp/shell_gpt/chat_cache` | JSON chat history files (written by `ChatSession`) |
| `CACHE_PATH` | `/tmp/shell_gpt/cache` | LLM response cache files (written by `Cache`) |

Without mounting a named volume or host directory to `/tmp/shell_gpt`, all cache and chat data is discarded when the container exits. Mounting a named volume preserves state across invocations.

```mermaid
flowchart TD
    subgraph "Host"
        vol["Docker named volume\ngpt-cache"]
    end

    subgraph "Container /tmp/shell_gpt"
        cc["chat_cache/\n(ChatSession JSON files)"]
        rc["cache/\n(Cache response files)"]
    end

    vol -->|"--volume gpt-cache:/tmp/shell_gpt"| cc
    vol --> rc
```

Sources: [Dockerfile:12-14]()

---

## Running the Published Image

The image published to GHCR is `ghcr.io/ther1d/shell_gpt`. A typical invocation:

```shell
docker run --rm \
           --env OPENAI_API_KEY=api_key \
           --env OS_NAME=$(uname -s) \
           --env SHELL_NAME=$(echo $SHELL) \
           --volume gpt-cache:/tmp/shell_gpt \
       ghcr.io/ther1d/shell_gpt -s "update my system"
```

All arguments after the image name are forwarded directly to the `sgpt` CLI, since the `ENTRYPOINT` is `["sgpt"]` [Dockerfile:16]().

### Alias Pattern

To use the Docker image as a drop-in replacement for a native `sgpt` install, define a shell alias that sets the required environment variables:

```shell
alias sgpt="docker run --rm \
  --volume gpt-cache:/tmp/shell_gpt \
  --env OPENAI_API_KEY \
  --env OS_NAME=$(uname -s) \
  --env SHELL_NAME=$(echo $SHELL) \
  ghcr.io/ther1d/shell_gpt"
export OPENAI_API_KEY="your OPENAI API key"
```

With this alias, commands like `sgpt --chat rainbow "what are the colors of a rainbow"` work identically to the native CLI, with chat history persisted in the `gpt-cache` volume.

---

## Build Flow: Source to Image

The diagram below shows how the `Dockerfile` maps to the `sgpt` package structure inside the container.

```mermaid
flowchart TD
    subgraph "Image Filesystem"
        app_dir["/app\n(WORKDIR, source copy)"]
        sgpt_pkg["/app/sgpt/\n(sgpt package)"]
        llm_fn["/app/sgpt/llm_functions/"]
        bin_sgpt["sgpt binary\n(installed by pip to PATH)"]
        vol_dir["/tmp/shell_gpt/\n(VOLUME)"]
    end

    subgraph "ENTRYPOINT"
        ep["sgpt\n(CLI entry point)"]
    end

    app_dir --> sgpt_pkg
    sgpt_pkg --> llm_fn
    app_dir -->|"pip install /app"| bin_sgpt
    bin_sgpt --> ep
    ep -->|"CHAT_CACHE_PATH\nCACHE_PATH"| vol_dir
```

Sources: [Dockerfile:1-16]()

---

## Building a Custom Image

To build the image locally from the repository source:

```shell
docker build -t sgpt .
```

This uses the `Dockerfile` at the repository root. The `gcc` compiler is installed during the build step [Dockerfile:11]() to satisfy native extension requirements of certain Python dependencies. The resulting image contains the full `sgpt` package installed into the Python environment [Dockerfile:12](), with `/tmp/shell_gpt` pre-created and declared as a volume mount point [Dockerfile:14]().

Sources: [Dockerfile:1-16]()

---

## Devcontainer Setup

The repository also provides a development container configuration via `.devcontainer/devcontainer.json` [.devcontainer/devcontainer.json:1-57](). This setup enables a consistent, isolated development environment with VS Code.

### Devcontainer Configuration

| Configuration Property | Value / Detail | Purpose |
|------------------------|----------------|---------|
| `name` | `Python 3` [.devcontainer/devcontainer.json:2]() | Identifies the devcontainer configuration. |
| `image` | `mcr.microsoft.com/devcontainers/python:0-3.9-bullseye` [.devcontainer/devcontainer.json:3]() | Base container image containing Python 3.9 and common developer tools. |
| `remoteUser` | `vscode` [.devcontainer/devcontainer.json:55]() | Runs container commands under the non-root `vscode` user. |
| `postCreateCommand` | Configures `.gitignore`, sets global excludes, and runs `pip3 install -e .'[dev,test]'` [.devcontainer/devcontainer.json:56]() | Installs the package in editable mode along with all development and test dependencies upon container creation. |

The devcontainer automatically provisions recommended VS Code extensions (such as Ruff, Black, Pylance, and Mypy) [.devcontainer/devcontainer.json:42-51]() and sets up debugging launch configurations for modules like `sgpt` [.devcontainer/devcontainer.json:29-40]().

Sources: [.devcontainer/devcontainer.json:1-57]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [scripts/format.sh](scripts/format.sh)
- [scripts/lint.sh](scripts/lint.sh)
- [sgpt/llm_functions/__init__.py](sgpt/llm_functions/__init__.py)
- [sgpt/llm_functions/init_functions.py](sgpt/llm_functions/init_functions.py)

</details>



This page covers the development setup, code quality tooling, packaging conventions, version management, and governance files (licensing and funding) for the `shell_gpt` project. It is intended for contributors who want to modify the source, run tests locally, or understand how the project is structured for distribution.

For information about the automated CI/CD pipelines that enforce these checks on every pull request, see **5.2 CI/CD Pipelines**. For the test suite structure and utilities, see **5.1 Testing**.

---

## Development Environment Setup

The project uses optional dependency groups defined in `pyproject.toml` to separate runtime dependencies from development and testing tools.

**Install all development and test dependencies:**

```shell
pip install -e ".[dev,test]"
```

This installs the package in editable mode (`-e`) plus everything in the `[dev]` and `[test]` extras defined at [pyproject.toml:36-52]().

| Extra group | Packages installed | Sources |
|-------------|-------------------|---------|
| `dev` | `ruff`, `pre-commit` | [pyproject.toml:49-52]() |
| `test` | `pytest`, `requests-mock`, `isort`, `black`, `mypy`, `types-requests`, `codespell` | [pyproject.toml:40-48]() |
| `litellm` | `litellm` | [pyproject.toml:37-39]() |

> **Python version requirement:** Python 3.10 or later is required, as declared in [pyproject.toml:11]().

Sources: [pyproject.toml:11](), [pyproject.toml:36-52](), [CONTRIBUTING.md:19-24]()

---

## Code Quality Tools

The project enforces a fixed set of code quality tools. All of these are run in CI on every push and pull request to `main`.

| Tool | Version | Purpose | Targets | Sources |
|------|---------|---------|---------|---------|
| `black` | `23.1.0` | Code formatting | `sgpt/`, `tests/` | [pyproject.toml:44]() |
| `isort` | `>=5.12.0` | Import sorting | `sgpt/`, `tests/`, `scripts/` | [pyproject.toml:43]() |
| `ruff` | `0.0.256` | Fast linter (pycodestyle, pyflakes, flake8-bugbear, flake8-comprehensions) | `sgpt/`, `tests/`, `scripts/` | [pyproject.toml:50]() |
| `mypy` | `1.1.1` | Static type checking (strict mode) | `sgpt/` (excludes `llm_functions/`) | [pyproject.toml:45](), [pyproject.toml:81-83]() |
| `codespell` | `>=2.2.5` | Spell checking | Whole repo (skips `.git`, `venv`) | [pyproject.toml:47](), [pyproject.toml:100-101]() |

### Tool Configuration

Tool configuration lives directly in `pyproject.toml`:

- **`isort`** uses the `black` profile so import style is consistent with `black` formatting [pyproject.toml:77-79]().
- **`mypy`** runs in `strict = true` mode and excludes the `llm_functions/` directory [pyproject.toml:81-83]().
- **`ruff`** enables error (`E`), warning (`W`), pyflakes (`F`), comprehension (`C`), and bugbear (`B`) rule sets. Notable ignored rules: `E501` (line length, deferred to `black`), `C901` (complexity), `B008` (function calls in defaults), `E731` (lambda assignment) [pyproject.toml:85-98]().
- **`codespell`** skips `.git` and `venv` directories [pyproject.toml:100-101]().

Sources: [pyproject.toml:77-101](), [scripts/lint.sh:1-10](), [scripts/format.sh:1-7]()

---

## Automation Scripts

Two primary shell scripts in the `scripts/` directory automate formatting and linting workflows.

### `scripts/format.sh` — Auto-fix formatting

[scripts/format.sh:1-7]()

Runs the following tools in order, each with write/fix mode enabled:

1. `ruff sgpt tests scripts --fix` [scripts/format.sh:4]() — auto-fix lint violations where possible.
2. `black sgpt tests scripts` [scripts/format.sh:5]() — reformat all Python files.
3. `isort sgpt tests scripts` [scripts/format.sh:6]() — sort imports.
4. `codespell --write-changes` [scripts/format.sh:7]() — fix spelling errors in-place.

### `scripts/lint.sh` — Check-only mode

[scripts/lint.sh:1-10]()

Runs the same tools in read-only / check mode. Exits with a non-zero code if any violation is found:

1. `mypy sgpt` [scripts/lint.sh:6]() — type check (strict).
2. `ruff sgpt tests scripts` [scripts/lint.sh:7]() — lint check.
3. `black sgpt tests --check` [scripts/lint.sh:8]() — format check.
4. `isort sgpt tests scripts --check-only` [scripts/lint.sh:9]() — import order check.
5. `codespell` [scripts/lint.sh:10]() — spell check.

**Diagram: Script-to-Tool Mapping**

```mermaid
graph TD
    subgraph "Execution Scripts"
        format["scripts/format.sh"]
        lint["scripts/lint.sh"]
    end

    subgraph "Tools (Code Entity Space)"
        ruff_tool["ruff (Linter)"]
        black_tool["black (Formatter)"]
        isort_tool["isort (Import Sorter)"]
        mypy_tool["mypy (Type Checker)"]
        codespell_tool["codespell (Spell Checker)"]
    end

    format -->|"--fix"| ruff_tool
    format --> black_tool
    format --> isort_tool
    format -->|"--write-changes"| codespell_tool

    lint --> mypy_tool
    lint --> ruff_tool
    lint -->|"--check"| black_tool
    lint -->|"--check-only"| isort_tool
    lint --> codespell_tool
```

Sources: [scripts/format.sh:1-7](), [scripts/lint.sh:1-10]()

---

## Packaging and Versioning

The project is built and distributed using **hatchling** as the build backend [pyproject.toml:1-3]().

### Version Source of Truth

The version number is managed by hatchling's version plugin, which reads from `sgpt/__version__.py` [pyproject.toml:62-63]():

```toml
[tool.hatch.version]
path = "sgpt/__version__.py"
```

Updating this file is the standard method for version bumping.

### Build Targets

- **Wheel (`bdist_wheel`)**: Includes only the `sgpt` package directory [pyproject.toml:65-66]().
- **Source Distribution (`sdist`)**: Includes the `sgpt` package, `tests`, and essential project metadata (`README.md`, `LICENSE`, `pyproject.toml`) [pyproject.toml:68-75]().

### Entry Point

The `sgpt` command is registered as a console script entry point [pyproject.toml:54-55]():

```toml
[project.scripts]
sgpt = "sgpt:cli"
```

**Diagram: Packaging and Version Flow**

```mermaid
graph TD
    version_file["sgpt/__version__.py\n(__version__)"]
    pyproject["pyproject.toml\n[tool.hatch.version]\npath = 'sgpt/__version__.py'"]
    hatchling["hatchling build backend"]
    wheel["wheel dist\n(sgpt/ only)"]
    sdist["sdist\n(sgpt/, tests/, README, etc.)"]
    entrypoint["console_scripts entry point\nsgpt = 'sgpt:cli'"]

    version_file -->|"read by"| pyproject
    pyproject --> hatchling
    hatchling --> wheel
    hatchling --> sdist
    pyproject --> entrypoint
```

Sources: [pyproject.toml:1-3](), [pyproject.toml:54-55](), [pyproject.toml:62-75]()

---

## Licensing, Funding, and Governance Files

ShellGPT is open-source software governed by specific legal and funding configuration files:

- **License (`LICENSE`)**: Distributed under the MIT License, granting permissive usage, modification, and distribution rights [LICENSE:1-21]().
- **Funding (`.github/FUNDING.yml`)**: Configures GitHub Sponsors support parameters for the primary author (`ther1d`) [.github/FUNDING.yml:1]().
- **Contributing Guidelines (`CONTRIBUTING.md`)**: Outlines issue tracking workflows, venv creation, test requirements, and pull request review standards [CONTRIBUTING.md:1-38]().

Sources: [LICENSE:1-21](), [.github/FUNDING.yml:1](), [CONTRIBUTING.md:1-38]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgpt/config.py](sgpt/config.py)
- [sgpt/handlers/handler.py](sgpt/handlers/handler.py)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and architectural entities used within ShellGPT. It serves as a comprehensive reference for onboarding engineers to understand the implementation details, system boundaries, and data flow of the codebase.

## Core System Terms

### sgpt
The primary entry point and CLI command for ShellGPT. It is configured as an application script entry point in packaging metadata, pointing to the main command group and execution logic [pyproject.toml:53-54]().

### cfg
A singleton dictionary instance of the `Config` class (`Config`), initialized with default values from `DEFAULT_CONFIG` and overridden by local user configurations. It handles reading and writing persistent settings in the user configuration directory [sgpt/config.py:49-50, 97]().

### Handler
The base abstract class responsible for managing interactions with LLM backends (such as OpenAI or LiteLLM). It abstracts client communication, delegates streaming text and rich formatting to `Printer` instances, and controls function-calling recursion loops [sgpt/handlers/handler.py:36-60]().

### DefaultHandler
A concrete implementation of `Handler` utilized for one-off completions that do not require conversation history or stateful session persistence [sgpt/handlers/handler.py:36-60]().

### ChatHandler
An extension of `Handler` that manages stateful conversations across multiple CLI invocations. It wraps completion handling with decorators that serialize and rehydrate message exchanges from disk [sgpt/handlers/chat_handler.py:98-110]().

### ReplHandler
A specialized `ChatHandler` that runs an interactive, continuous Read-Eval-Print Loop (REPL). It supports multiline input via `prompt_toolkit` and specialized command handling for execution flows [sgpt/handlers/repl_handler.py:13-24]().

### ChatSession
A decorator class that intercepts `get_completion` calls to load, update, and persist conversation histories as JSON documents inside the `CHAT_CACHE_PATH` directory [sgpt/handlers/chat_handler.py:19-45]().

### Cache
A decorator class utilized by `Handler` to compute an MD5 hash of input arguments and parameters, caching responses on disk under `CACHE_PATH` to prevent redundant API requests [sgpt/cache.py:7-29]().

Sources: [pyproject.toml:53-54](), [sgpt/config.py:49-97](), [sgpt/handlers/handler.py:36-60](), [sgpt/handlers/chat_handler.py:19-110](), [sgpt/cache.py:7-29]()

## Configuration and Storage Paths

| Term | Description | Default Path / Value |
| :--- | :--- | :--- |
| `CHAT_CACHE_PATH` | Directory where active and historical chat session JSON files are persisted. | `/tmp/chat_cache` [sgpt/config.py:14-20]() |
| `ROLE_STORAGE_PATH` | Directory where custom and default system roles are stored as serialized JSON files. | `~/.config/shell_gpt/roles` [sgpt/config.py:12-28]() |
| `OPENAI_FUNCTIONS_PATH` | Directory inspected at runtime to dynamically discover Python function modules. | `~/.config/shell_gpt/functions` [sgpt/config.py:13-32]() |
| `USE_LITELLM` | Configuration flag toggling between the native OpenAI client and the LiteLLM proxy client. | `false` [sgpt/config.py:37]() |
| `APPLY MARKDOWN` | Sentinel token string embedded in system role definitions that triggers live rich Markdown rendering. | N/A [sgpt/handlers/handler.py:46]() |

Sources: [sgpt/config.py:12-37](), [sgpt/handlers/handler.py:46]()

## Role System

### SystemRole
A class that encapsulates system-level prompts, template variables (such as `{os}` and `{shell}`), and manages role persistence or retrieval from `ROLE_STORAGE_PATH` [sgpt/role.py:47-61]().

### DefaultRoles
An enumeration defining the four primary operational modes/identities of ShellGPT: `DEFAULT`, `SHELL`, `DESCRIBE_SHELL`, and `CODE` [sgpt/role.py:169-174]().

### ROLE_TEMPLATE
A string template structure (`You are {name}\n{role}`) used to construct the system prompt payload sent to the LLM backend [sgpt/role.py:44]().

Sources: [sgpt/role.py:44-174]()

## Function Calling System

### Function
A wrapper entity around dynamically loaded Python extension modules found in `OPENAI_FUNCTIONS_PATH`. Every loaded function must implement a standard interface containing `execute()` and `openai_schema()` [sgpt/function.py:11-29]().

### FunctionCall
A formatted sentinel output string (`> @FunctionCall`) emitted during stream processing when the LLM triggers a tool call, indicating that execution is handing off to a local function [sgpt/handlers/handler.py:91]().

### execute()
A mandatory class or module-level method implemented by function plugins containing the execution code logic triggered by tool calls [sgpt/function.py:42-45]().

### openai_schema()
A mandatory function method that returns a JSON schema dictionary describing the function signature and parameters conforming to OpenAI specifications [sgpt/function.py:46-49]().

Sources: [sgpt/function.py:11-49](), [sgpt/handlers/handler.py:91]()

## Interface and Utilities

### REPL
Read-Eval-Print Loop mode enabled via `--repl`. It provides an interactive prompt session utilizing `prompt_toolkit` to handle multiline inputs and stateful message buffers [pyproject.toml:32](), [sgpt/handlers/repl_handler.py:46-52]().

### MarkdownPrinter / TextPrinter
Output rendering classes inheriting from `Printer`. `MarkdownPrinter` leverages `rich.live` to stream formatted Markdown, while `TextPrinter` writes plain colored text output directly to the stream [sgpt/printer.py:30-66]().

### option_callback
A helper decorator used to construct Typer/Click command callbacks that execute configuration actions or diagnostics and immediately terminate execution [sgpt/utils.py:56-63]().

### __sgpt__eof__
A custom sentinel string token used when piping standard input streams to recognize the exact termination boundary of the input buffer [sgpt/app.py] (implied by stdin handling logic).

### temp (chat_id)
A special reserved identifier string (`temp`). When passed as a chat identifier, `ChatHandler` bypasses persistent file writing, treating the session as ephemeral [sgpt/handlers/chat_handler.py:106-108]().

Sources: [pyproject.toml:32](), [sgpt/handlers/repl_handler.py:46-52](), [sgpt/printer.py:30-66](), [sgpt/utils.py:56-63](), [sgpt/handlers/chat_handler.py:106-108]()

## Data Flow Diagrams

### From Natural Language to Code Entities
This architecture diagram maps user-space command options and prompts to the corresponding internal Python classes and module functions.

```mermaid
graph TD
    UserIntent["User Input Prompt"] --> App["sgpt/app.py: main()"]
    App --> RoleLookup["DefaultRoles.check_get()"]
    RoleLookup --> SysRole["SystemRole sgpt/role.py"]
    
    App --> HandlerSelection{"Handler Logic"}
    HandlerSelection -- "--chat" --> CH["ChatHandler sgpt/handlers/chat_handler.py"]
    HandlerSelection -- "--repl" --> RH["ReplHandler sgpt/handlers/repl_handler.py"]
    HandlerSelection -- "Default" --> DH["DefaultHandler sgpt/handlers/default_handler.py"]
    
    CH --> CS["ChatSession.__call__() Decorator"]
    CS --> GetComp["Handler.get_completion()"]
    GetComp --> LLM["openai.chat.completions.create"]
```
Sources: [sgpt/role.py:176-183](), [sgpt/handlers/chat_handler.py:98-110](), [sgpt/handlers/repl_handler.py:13-15](), [sgpt/handlers/handler.py:98-125]()

### Execution and Tool Call Flow
This diagram illustrates the event loop when the LLM requests a tool call, executing the corresponding dynamic function and recursive completion step.

```mermaid
graph TD
    subgraph "Stream Processing"
        Chunk["LLM Chunk Stream"] --> FinishReason{"finish_reason == tool_calls"}
        FinishReason -- "Yes" --> HFC["Handler.handle_function_call()"]
        FinishReason -- "No" --> Printer["Printer.__call__()"]
    end

    subgraph "Function Execution"
        HFC --> GetFunc["sgpt/function.py: get_function(name)"]
        GetFunc --> Exec["Function.execute(**args)"]
        Exec --> Result["Return Result String"]
        Result --> Recursion["Handler.get_completion(caching=False)"]
    end
```
Sources: [sgpt/handlers/handler.py:59-95](), [sgpt/handlers/handler.py:150-162](), [sgpt/function.py:59-63]()

## Technical Dependencies

*   **hatchling**: The modern build backend used for packaging, dependency management, and distribution layout [pyproject.toml:1-3]().
*   **sigstore**: Cryptographic signing utility integrated into CI/CD release workflows to sign distribution artifacts securely.
*   **distro**: Cross-platform library used to detect Linux distribution details for environment-aware system prompt injection [sgpt/role.py:11, 120]().
*   **prompt_toolkit**: Library powering advanced line-editing, history tracking, and multiline interaction loops in REPL mode [pyproject.toml:32]().

Sources: [pyproject.toml:1-3, 32](), [sgpt/role.py:11, 120]()