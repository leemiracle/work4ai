<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/app.py](src/kimi_cli/app.py)
- [src/kimi_cli/soul/kimisoul.py](src/kimi_cli/soul/kimisoul.py)
- [src/kimi_cli/ui/shell/__init__.py](src/kimi_cli/ui/shell/__init__.py)

</details>



This page provides a high-level overview of `kimi-cli`'s internal architecture, component interactions, and design patterns. The codebase is organized into horizontal layers—User Interface, Orchestration, Agent, and Infrastructure—that communicate through well-defined protocols such as the `Wire` communication channel [src/kimi_cli/wire/__init__.py:18-65](). 

As a parent page, this document summarizes major subsystems and links to dedicated child pages for deep technical details.

Sources: [src/kimi_cli/app.py:120-146](), [src/kimi_cli/wire/__init__.py:18-65]()

---

## Layered Architecture and Component Interactions

The system separates presentation, orchestration, agent logic, and infrastructure into distinct layers. The UI layer interacts with agents exclusively through the `Soul` protocol [src/kimi_cli/soul/__init__.py:104-168](), while orchestration coordinates turn execution and IPC via `run_soul()` [src/kimi_cli/soul/__init__.py:179-213]() and the `Wire` protocol.

Title: "Component Dependency Graph"
```mermaid
graph TD
    cli_entry["kimi_cli.__main__:main"]
    
    cli_entry --> Shell["Shell<br/>(kimi_cli.ui.shell)"]
    cli_entry --> Print["Print<br/>(kimi_cli.ui.print)"]
    cli_entry --> ACP["ACP<br/>(kimi_cli.ui.acp)"]

    Shell --> KimiCLI_create["KimiCLI.create()"]
    Print --> KimiCLI_create["KimiCLI.create()"]
    ACP --> KimiCLI_create["KimiCLI.create()"]

    KimiCLI_create --> Runtime_init["Runtime"]
    KimiCLI_create --> load_agent["load_agent()"]
    KimiCLI_create --> Context["Context<br/>(context.jsonl)"]

    Runtime_init --> Config["Config<br/>(config.toml)"]
    Runtime_init --> OAuthManager["OAuthManager"]
    Runtime_init --> Session["Session"]

    load_agent --> Agent["Agent<br/>(dataclass)"]
    Agent --> KimiToolset["KimiToolset"]

    Shell --> run_soul["run_soul()"]
    Print --> run_soul["run_soul()"]
    ACP --> run_soul["run_soul()"]

    run_soul --> Wire_init["Wire(file_backend)"]
    run_soul --> KimiSoul_run["KimiSoul.run()"]

    KimiSoul_run --> _turn["_turn()"]
    _turn --> _agent_loop["_agent_loop()"]
    _agent_loop --> _step["_step()"]
    _step --> llm_generate["llm.chat_provider.generate()"]
    _step --> tool_execute["CallableTool2.__call__()"]

    Wire_init --> WireSoulSide["WireSoulSide"]
    Wire_init --> WireUISide["WireUISide"]
    Wire_init --> WireFile["WireFile<br/>(wire.jsonl)"]
```

Sources: [src/kimi_cli/app.py:120-146](), [src/kimi_cli/soul/__init__.py:104-168](), [src/kimi_cli/soul/kimisoul.py:159-172](), [src/kimi_cli/ui/shell/__init__.py:184-193]()

---

## Subsystem Mapping: Natural Language to Code Entities

To bridge conceptual modules with concrete implementation classes, the mapping between user-facing abstractions and code identifiers is structured as follows:

Title: "Natural Language to Code Entity Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UI["User Interface Mode"]
        AgentCore["Agent Execution Loop"]
        LLMProvider["LLM Integration"]
        SessionStore["Session & Context"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        ShellClass["kimi_cli.ui.shell.Shell"]
        KimiSoulClass["kimi_cli.soul.kimisoul.KimiSoul"]
        KosongProvider["kosong.ChatProvider"]
        SessionClass["kimi_cli.session.Session"]
    end
    UI --> ShellClass
    AgentCore --> KimiSoulClass
    LLMProvider --> KosongProvider
    SessionStore --> SessionClass
```

Sources: [src/kimi_cli/ui/shell/__init__.py:184-193](), [src/kimi_cli/soul/kimisoul.py:1-205](), [src/kimi_cli/app.py:120-146](), [src/kimi_cli/session/__init__.py]()

---

## Core Subsystems Overview

Below is a summary of the core subsystems that comprise `kimi-cli`. For deep technical dives, follow the links to each child page.

### 3.1. Application Lifecycle and Entry Points
System initialization is orchestrated by `KimiCLI.create()`, which configures session state, runtime dependencies, logging, and background worker tasks [src/kimi_cli/app.py:120-146](). Depending on the invocation target, execution branches into different frontends such as interactive shells, print scripts, ACP servers, or stdio-based wire protocols.

For details, see [Application Lifecycle and Entry Points](#3.1).
Sources: [src/kimi_cli/app.py:120-146]()

### 3.2. KimiSoul and Agent Execution Loop
The agent engine (`KimiSoul`) manages turns, steps, and tool execution pipelines through methods like `_turn`, `_agent_loop`, and `_step`. It handles error recovery, rate limiting, and control flow alterations such as the `BackToTheFuture` exception for time travel and background task coordination [src/kimi_cli/soul/kimisoul.py:1-205]().

For details, see [KimiSoul and Agent Execution Loop](#3.2).
Sources: [src/kimi_cli/soul/kimisoul.py:1-205]()

### 3.3. Runtime and Dependency Injection
The `Runtime` container encapsulates all shared services required by the agent and its tools—including configuration, OAuth managers, language model providers, active sessions, approval controllers, labor markets, environment details, and skills [src/kimi_cli/soul/agent.py:171-175](). Dynamic injections adjust states like Plan Mode or AFK dynamically during tool execution.

For details, see [Runtime and Dependency Injection](#3.3).
Sources: [src/kimi_cli/soul/agent.py:171-175]()

### 3.4. Wire Communication Protocol
The `Wire` subsystem provides an in-process single-producer multi-consumer channel separating soul execution from user interfaces [src/kimi_cli/wire/__init__.py:18-65](). It handles message batching, merging, and recording to `wire.jsonl` files [src/kimi_cli/wire/__init__.py:130-148](), enabling robust history replay [src/kimi_cli/ui/shell/replay.py:45-53]() and decoupled UI architectures.

For details, see [Wire Communication Protocol](#3.4).
Sources: [src/kimi_cli/wire/__init__.py:18-65](), [src/kimi_cli/wire/__init__.py:130-148](), [src/kimi_cli/ui/shell/replay.py:45-53]()

### 3.5. LLM Integration and Provider System
LLM interactions are abstracted via the `kosong` package and the `ChatProvider` protocol. `create_llm()` instantiates and configures providers supporting OpenAI, Anthropic, Google GenAI, and Kimi native endpoints with unified error classification and retry handling [src/kimi_cli/soul/kimisoul.py:114-173]().

For details, see [LLM Integration and Provider System](#3.5).
Sources: [src/kimi_cli/soul/kimisoul.py:114-173]()

### 3.6. Telemetry and Logging
The telemetry subsystem tracks API errors, latency, token usage, and crash reporting. Logging is structured around a lazy initialization wrapper [src/kimi_cli/__init__.py:6-29]() that integrates with Loguru and redirects process-level stderr safely during CLI operations [src/kimi_cli/app.py:53-75]().

For details, see [Telemetry and Logging](#3.6).
Sources: [src/kimi_cli/__init__.py:6-29](), [src/kimi_cli/app.py:53-75]()

---

