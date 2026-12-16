<!-- source: DeepWiki mcp.deepwiki.com · repo nikships/muse-cli · page 2 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/muse_cli/__init__.py](src/muse_cli/__init__.py)
- [src/muse_cli/__main__.py](src/muse_cli/__main__.py)
- [src/muse_cli/cli.py](src/muse_cli/cli.py)
- [src/muse_cli/desc0.bin](src/muse_cli/desc0.bin)

</details>



This page provides a high-level overview of the `muse-cli` command-line interface, detailing the entrypoint mechanics, configuration management, `argparse`-based parser construction, and command dispatch routing. 

As a parent page, this section introduces the primary execution path and links to dedicated child pages for specialized command suites and interactive sessions.

---

## CLI Entrypoint and Parser Construction

The command-line interface is orchestrated through `src/muse_cli/cli.py`, which acts as the primary entrypoint for executing commands, loading persistent user settings, and connecting to the personal AI gateway [src/muse_cli/cli.py:1-62](). 

Argument parsing is structured using Python's standard `argparse` library, building a hierarchy of subcommands that map directly to gateway actions, configuration utilities, and interactive shells. The execution flow begins at `main()`, which parses arguments, initializes configuration parameters via `load_config()`, and delegates execution to the appropriate handler.

```mermaid
graph TD
    title "CLI Dispatch Flow"
    UserInput["User Command"] --> MainEntry["src/muse_cli/cli.py:main()"]
    MainEntry --> LoadCfg["src/muse_cli/cli.py:load_config()"]
    LoadCfg --> ArgParse["argparse Parser Construction"]
    ArgParse --> Dispatch{"Command Dispatch"}
    Dispatch -->|status/auth| AuthHandler["Gateway / browsers.py"]
    Dispatch -->|send/threads/history| GatewayCmds["Gateway API Calls"]
    Dispatch -->|chat| ReplLauncher["src/muse_cli/chat.py:Chat"]
```
Sources: `src/muse_cli/cli.py:1-62`

---

## Command Groups and Subsystem Mapping

The CLI organizes capabilities into logical command groups. Detailed implementations and specific flag usage for each group are documented in their respective child pages:

- **Chat, Threads and Messaging Commands**: Covers active messaging, polling and settle semantics, thread listing, history retrieval, watch loops, and unread state management. For details, see [Chat, Threads and Messaging Commands](#2.1).
- **Agent Data Commands**: Covers data feeds, goals, ideas, tasks, voice configurations, email tools, peer networks, and data exports. For details, see [Agent Data Commands](#2.2).
- **File and Media Handling**: Covers `sandbox://` URI resolution, resource saving, file downloads, and deferred media capture. For details, see [File and Media Handling](#2.3).
- **Interactive Plain Chat REPL**: Covers the interactive terminal loop, `chat.py` state management, slash commands, readline history completion, and error recovery. For details, see [Interactive Plain Chat REPL](#2.4).

```mermaid
graph TD
    title "Command Groups to Code Architecture"
    CliEntry["src/muse_cli/cli.py"] --> Child21["2.1 Chat & Messaging (#2.1)"]
    CliEntry --> Child22["2.2 Agent Data (#2.2)"]
    CliEntry --> Child23["2.3 File & Media (#2.3)"]
    CliEntry --> Child24["2.4 Plain REPL (#2.4)"]
    Child24 --> ChatImpl["src/muse_cli/chat.py:Chat"]
    CliEntry --> GatewayBridge["src/muse_cli/gateway.py:Gateway"]
```
Sources: `src/muse_cli/cli.py:1-62`

---

## Configuration and Connection Management

Before any command is dispatched to the gateway, `cli.py` ensures that local configuration profiles and session cookies are present. 

- **Configuration Files**: Stored under `~/.config/muse-cli/`, including `config.json` for runtime preferences and `cookies.txt` for session authentication [src/muse_cli/cli.py:24-49]().
- **Gateway Initialization**: The `connect(cfg)` function validates the existence of session cookies and instantiates the `Gateway` client using loaded credentials and environment configurations like `MUSE_VM_ID` [src/muse_cli/cli.py:52-62]().

Sources: `src/muse_cli/cli.py:24-62`

---

