<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ai · page 7 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Makefile](src/Makefile)
- [src/README.md](src/README.md)
- [src/anthropic.c](src/anthropic.c)
- [src/apikeys.c](src/apikeys.c)
- [src/auto.c](src/auto.c)
- [src/llm.c](src/llm.c)
- [src/main.c](src/main.c)
- [src/markdown.c](src/markdown.c)
- [src/messages.c](src/messages.c)
- [src/openai.c](src/openai.c)
- [src/r2ai.1](src/r2ai.1)
- [src/r2ai.c](src/r2ai.c)
- [src/r2ai.h](src/r2ai.h)
- [src/r2ai_priv.h](src/r2ai_priv.h)
- [src/tools.c](src/tools.c)
- [src/wizard.c](src/wizard.c)

</details>



This document covers the standalone `r2ai` CLI executable that provides command-line access to r2ai functionality. This executable allows users to interact with r2ai directly from the shell without opening a radare2 session. For information about using r2ai from within the radare2 shell (the `r2ai` command), see [Command Interface](#3.2). For details about the query prompt system's internal implementation, see [Prompt Template System](#6.2).

## Overview

The `r2ai` CLI executable is a standalone program built from [src/main.c:1-262]() that provides several primary modes of operation:

1.  **Direct prompt mode**: Send a natural language query directly to an LLM [src/main.c:235-252]().
2.  **Interactive REPL mode**: Enter a chat loop with conversation history [src/main.c:40-97]().
3.  **Query mode**: Execute predefined prompt templates stored in `.r2ai.txt` or `.r2ai.md` files [src/main.c:225-230]().
4.  **Configuration and Wizard modes**: Edit configuration files or launch the setup wizard [src/main.c:155-174]().

The CLI works by creating a radare2 core instance (`RCore`) [src/main.c:109]() and initializing the r2ai plugin through the `RCorePluginSession` interface [src/main.c:110-113](), allowing it to access all r2ai functionality outside of a full radare2 session.

Sources: [src/main.c:1-262](), [src/README.md:29-53]()

## CLI Architecture

```mermaid
graph TB
    subgraph "CLI Entry Point"
        Main["main()<br/>src/main.c:99"]
        GetOpt["r_getopt_next()<br/>Parse -v,-h,-p,-m,-q,-E,-w"]
        ArgValidation["Argument Validation"]
    end
    
    subgraph "Core Initialization"
        CreateCore["r_core_new()<br/>src/main.c:109"]
        CreateCPS["RCorePluginSession<br/>cps.core = core"]
        InitPlugin["r2ai_init(&cps)<br/>src/main.c:113"]
    end
    
    subgraph "Execution Modes"
        QueryMode["Query Mode<br/>r2ai_cmd_q(cps, query)"]
        DirectMode["Direct Mode<br/>r2ai(cps, args)"]
        ReplMode["REPL Mode<br/>r2ai_repl(cps, ...)"]
        WizardMode["Wizard Mode<br/>r2ai_wizard(core)"]
    end
    
    subgraph "Query Processing"
        PromptDiscovery["Prompt File Discovery<br/>~/.config/r2ai/prompts/"]
        ParsePrompt["parse_prompt_file()<br/>src/query.c:22"]
        RunCommands["run_commands()<br/>Execute r2 commands"]
        CallLLM["r2ai(cps, args)<br/>src/r2ai.c:37"]
    end
    
    subgraph "Cleanup"
        FiniPlugin["r2ai_fini(&cps)"]
        FreeCore["r_core_free(core)"]
    end
    
    Main --> GetOpt
    GetOpt --> ArgValidation
    ArgValidation --> CreateCore
    CreateCore --> CreateCPS
    CreateCPS --> InitPlugin
    
    InitPlugin --> QueryMode
    InitPlugin --> DirectMode
    InitPlugin --> ReplMode
    InitPlugin --> WizardMode
    
    QueryMode --> PromptDiscovery
    PromptDiscovery --> ParsePrompt
    ParsePrompt --> RunCommands
    RunCommands --> CallLLM
    
    ReplMode --> CallLLM
    DirectMode --> CallLLM
    
    CallLLM --> FiniPlugin
    FiniPlugin --> FreeCore
```

**CLI Initialization and Execution Flow**

This diagram illustrates how the CLI executable bootstraps the r2ai plugin system. The `main()` function creates a temporary `RCore` instance and wraps it in an `RCorePluginSession` structure, which is the standard interface for r2ai plugin operations [src/main.c:109-113]().

Sources: [src/main.c:99-262](), [src/r2ai.c:37-69]()

## Command-Line Arguments

The r2ai CLI accepts the following arguments as defined in [src/main.c:8-23]():

| Argument | Description | Example |
| :--- | :--- | :--- |
| `-v` | Show version information | `r2ai -v` |
| `-h` | Show help message | `r2ai -h` |
| `-p <provider>` | Select LLM provider (openai, anthropic, etc.) | `r2ai -p anthropic` |
| `-m <model>` | Select LLM model | `r2ai -m gpt-4o` |
| `-q <query>` | Execute predefined prompt query (can be chained) | `r2ai -q explain` |
| `-e <k=v>` | Set configuration variable | `r2ai -e r2ai.api=ollama` |
| `-f <file>` | Load binary file for analysis | `r2ai -f /bin/ls` |
| `-w` | Launch interactive setup wizard | `r2ai -w` |
| `-K` | Edit the API keys file | `r2ai -K` |
| `-E` | Edit the r2ai rc configuration file | `r2ai -E` |

Sources: [src/main.c:8-23](), [src/main.c:116-185]()

## Execution Modes

### Direct Prompt Mode

When invoked with a positional argument and no chained queries, the CLI treats it as a single natural language prompt [src/main.c:235-252]():

```console
$ r2ai "explain the purpose of the entry point"
```

The implementation constructs an `R2AIArgs` structure and calls the core `r2ai()` function [src/main.c:238-245]().

Sources: [src/main.c:235-252](), [src/r2ai.c:37-69]()

### Interactive REPL Mode

If no prompt or query is provided, the CLI enters an interactive REPL [src/main.c:233](). This mode maintains a conversation history using an `RList` of strings [src/main.c:106]().

- **Internal Commands**: Users can run radare2 commands by prefixing with `:` or shell commands with `!` [src/main.c:49-58]().
- **Clippy Integration**: If `r2ai.clippy` is enabled, responses are displayed using `?E` [src/main.c:79-82]().

Sources: [src/main.c:40-97](), [src/main.c:233]()

### Query Mode (`-q`)

Query mode executes predefined prompt templates stored in the filesystem [src/main.c:225-230](). Chaining multiple `-q` flags allows for batch processing of analysis tasks.

For details, see [Query System (r2ai -q)](#7.2).

Sources: [src/main.c:125-127](), [src/main.c:225-230]()

## Sub-pages

### [CLI Usage and Options](#7.1)
Detailed explanation of main CLI arguments, the initialization of `RCorePluginSession`, and the logic behind switching between direct, REPL, and query modes.

### [Query System (r2ai -q)](#7.2)
Documentation of the `r2ai_cmd_q` function, prompt file discovery in `~/.config/r2ai/prompts/`, template parsing, variable substitution logic, and batch processing.

---

