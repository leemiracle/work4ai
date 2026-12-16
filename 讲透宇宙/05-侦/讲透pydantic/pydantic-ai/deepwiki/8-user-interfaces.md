<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 8 User Interfaces · fetched 2026-11-25 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clai/README.md](clai/README.md)
- [clai/update_readme.py](clai/update_readme.py)
- [docs/cli.md](docs/cli.md)
- [docs/ui/ag-ui.md](docs/ui/ag-ui.md)
- [docs/ui/overview.md](docs/ui/overview.md)
- [docs/ui/vercel-ai.md](docs/ui/vercel-ai.md)
- [docs/web.md](docs/web.md)
- [pydantic_ai_slim/README.md](pydantic_ai_slim/README.md)
- [pydantic_ai_slim/pydantic_ai/_cli/__init__.py](pydantic_ai_slim/pydantic_ai/_cli/__init__.py)
- [pydantic_ai_slim/pydantic_ai/_cli/web.py](pydantic_ai_slim/pydantic_ai/_cli/web.py)
- [pydantic_ai_slim/pydantic_ai/_display.py](pydantic_ai_slim/pydantic_ai/_display.py)
- [pydantic_ai_slim/pydantic_ai/ui/__init__.py](pydantic_ai_slim/pydantic_ai/ui/__init__.py)
- [pydantic_ai_slim/pydantic_ai/ui/_adapter.py](pydantic_ai_slim/pydantic_ai/ui/_adapter.py)
- [pydantic_ai_slim/pydantic_ai/ui/_event_stream.py](pydantic_ai_slim/pydantic_ai/ui/_event_stream.py)
- [pydantic_ai_slim/pydantic_ai/ui/_web/__init__.py](pydantic_ai_slim/pydantic_ai/ui/_web/__init__.py)
- [pydantic_ai_slim/pydantic_ai/ui/_web/api.py](pydantic_ai_slim/pydantic_ai/ui/_web/api.py)
- [pydantic_ai_slim/pydantic_ai/ui/_web/app.py](pydantic_ai_slim/pydantic_ai/ui/_web/app.py)
- [pydantic_ai_slim/pydantic_ai/ui/ag_ui/_adapter.py](pydantic_ai_slim/pydantic_ai/ui/ag_ui/_adapter.py)
- [pydantic_ai_slim/pydantic_ai/ui/ag_ui/_event_stream.py](pydantic_ai_slim/pydantic_ai/ui/ag_ui/_event_stream.py)
- [pydantic_ai_slim/pydantic_ai/ui/ag_ui/_utils.py](pydantic_ai_slim/pydantic_ai/ui/ag_ui/_utils.py)
- [pydantic_ai_slim/pydantic_ai/ui/vercel_ai/_adapter.py](pydantic_ai_slim/pydantic_ai/ui/vercel_ai/_adapter.py)
- [pydantic_ai_slim/pydantic_ai/ui/vercel_ai/_event_stream.py](pydantic_ai_slim/pydantic_ai/ui/vercel_ai/_event_stream.py)
- [pydantic_ai_slim/pydantic_ai/ui/vercel_ai/_utils.py](pydantic_ai_slim/pydantic_ai/ui/vercel_ai/_utils.py)
- [pydantic_ai_slim/pydantic_ai/ui/vercel_ai/request_types.py](pydantic_ai_slim/pydantic_ai/ui/vercel_ai/request_types.py)
- [pydantic_ai_slim/pydantic_ai/ui/vercel_ai/response_types.py](pydantic_ai_slim/pydantic_ai/ui/vercel_ai/response_types.py)
- [pydantic_evals/README.md](pydantic_evals/README.md)
- [pydantic_graph/README.md](pydantic_graph/README.md)
- [tests/test_ag_ui.py](tests/test_ag_ui.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_display.py](tests/test_display.py)
- [tests/test_ui.py](tests/test_ui.py)
- [tests/test_ui_web.py](tests/test_ui_web.py)
- [tests/test_vercel_ai.py](tests/test_vercel_ai.py)

</details>



Pydantic AI provides two primary user interface systems for interacting with agents: a command-line interface (`clai`) for terminal-based interaction and a web-based chat interface for browser-based interaction. Both interfaces support streaming responses, custom agents, model selection, and various configuration options.

For details on the core Agent system that these interfaces interact with, see [Core Agent System](#2). For information on built-in tools available through the interfaces, see [Tools and Function Calling](#3).

## Overview

The user interface layer consists of two main components:

1.  **Command Line Interface (`clai`)** - A terminal-based interface supporting both interactive chat sessions and one-shot prompts. It is pronounced "clay" and allows launching agents with customizable models, tools, and instructions [docs/cli.md:3-11]().

2.  **Web Chat Interface** - A browser-based interface with real-time streaming, multi-model support, tool approval prompts, and host validation. It can be launched via the CLI or programmatically from an `Agent` instance [docs/cli.md:144-150](), [docs/web.md:3-42]().

Both interfaces are built on top of the core `Agent` class and provide convenient programmatic access via `Agent.to_cli()` / `Agent.to_cli_sync()` and `Agent.to_web()` methods for embedding in other Python applications [docs/cli.md:92-110](), [tests/test_cli.py:121-136]().

Sources:  
[docs/cli.md:3-150]()  
[docs/web.md:3-42]()  
[tests/test_cli.py:121-136]()

## Architecture

The following diagrams illustrate how the user-facing natural language interaction maps to code-level entities and how UI components relate to internal agent APIs.

### UI Component Architecture

```mermaid
graph TB
    subgraph "UserInterfaceLayer"
        CLI["clai CLI<br/>pydantic_ai._cli"]
        WEB["Web Interface<br/>pydantic_ai.ui._web"]
    end
    
    subgraph "CLIComponents"
        CLI_ENTRY["cli()<br/>Entry Point"]
        RUN_CHAT["_run_chat_command()<br/>Interactive Mode"]
        WEB_CMD["run_web_command()<br/>Web Subcommand"]
    end
    
    subgraph "WebComponents"
        WEB_APP["create_web_app()<br/>Starlette App"]
        API_APP["create_api_app()<br/>API Sub-App"]
        ADAPTER["VercelAIAdapter<br/>Protocol Adapters"]
        STREAM["UIEventStream<br/>SSE Handler"]
    end
    
    subgraph "CoreAgentSystem"
        AGENT["Agent<br/>Core Orchestration"]
        TO_CLI["Agent.to_cli()"]
        TO_WEB["Agent.to_web()"]
    end
    
    CLI --> CLI_ENTRY
    CLI_ENTRY --> RUN_CHAT
    CLI_ENTRY --> WEB_CMD
    
    WEB_CMD --> WEB_APP
    WEB_APP --> API_APP
    API_APP --> ADAPTER
    ADAPTER --> STREAM
    
    RUN_CHAT --> AGENT
    TO_CLI --> RUN_CHAT
    TO_WEB --> WEB_APP
    
    ADAPTER --> AGENT
```

This diagram shows the entry points and how CLI commands and the web server wrap the core `Agent` orchestration, with event stream adapters enabling protocol-specific behavior and streaming for web clients.

Sources:  
[pydantic_ai_slim/pydantic_ai/_cli/__init__.py:41-72]()  
[pydantic_ai_slim/pydantic_ai/_cli/web.py:12-100]()  
[pydantic_ai_slim/pydantic_ai/ui/_web/app.py:165-177]()  
[pydantic_ai_slim/pydantic_ai/ui/_web/api.py:3-148]()  
[tests/test_cli.py:41-49]()

### Natural Language to Code Entities in CLI

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        USER_PROMPT["User Prompt<br/>e.g. 'What is 2+2?'"]
        AI_RESPONSE["AI Response<br/>e.g. '2+2 is 4'"]
    end

    subgraph "CodeEntitySpace"
        UPP["UserPromptPart"]
        HIST["message_history: list[ModelMessage]"]
        AGENT["Agent instance"]
        TP["TextPart in ModelResponse"]
    end

    USER_PROMPT -- "converted to" --> UPP
    UPP -- "appended to" --> HIST
    HIST -- "passed to" --> AGENT
    AGENT -- "generates" --> TP
    TP -- "rendered as" --> AI_RESPONSE
```

This diagram shows how user natural language input is parsed into `UserPromptPart` objects, combined into message histories, processed by the `Agent` instance, which returns structured response parts for rendering back to the user.

Sources:  
[tests/test_cli.py:121-136]()  
[docs/cli.md:118-140]()

### Protocol Transformation: Internal Events to Streaming Chunks

```mermaid
graph TD
    subgraph "InternalAgentEvents"
        PSE["PartStartEvent"]
        PDE["PartDeltaEvent"]
        PEE["PartEndEvent"]
    end

    subgraph "VercelAIProtocol"
        SC["StartChunk"]
        TDC["TextDeltaChunk"]
        FC["FinishChunk"]
    end

    subgraph "AGUIProtocol"
        RS["RunStartedEvent"]
        TMC["TextMessageContentEvent"]
        RF["RunFinishedEvent"]
    end

    PSE -- "mapped by VercelAIEventStream" --> SC
    PDE -- "mapped by VercelAIEventStream" --> TDC
    PEE -- "mapped by VercelAIEventStream" --> FC

    PSE -- "mapped by AGUIEventStream" --> RS
    PDE -- "mapped by AGUIEventStream" --> TMC
    PEE -- "mapped by AGUIEventStream" --> RF
```

Pydantic AI supports multiple streaming UI protocols. Internal agent-part events are adapted by `VercelAIEventStream` to Vercel AI SDK v6/v7 data stream chunks and by `AGUIEventStream` to the AG-UI protocol events for rich frontend UI tool integration.

Sources:  
[pydantic_ai_slim/pydantic_ai/ui/vercel_ai/_event_stream.py:130-150]()  
[pydantic_ai_slim/pydantic_ai/ui/ag_ui/_event_stream.py:124-163]()  
[tests/test_ag_ui.py:133-155]()  
[tests/test_vercel_ai.py:162-169]()

---

## Command Line Interface (clai)

The CLI is a terminal-based interface designed to provide a quick and efficient way to chat with AI models or integrate with your own custom agents. The executable is called `clai` (pronounced "clay") and supports both interactive sessions and one-shot prompt execution. It is installed either via PyPI or via the recommended `uvx` or `uv` tools for easy updates and dependency management [docs/cli.md:7-29]().

For details, see [Command Line Interface (clai)](#8.1).

Sources:  
[docs/cli.md:3-81]()  
[tests/test_cli.py:41-186]()  
[pydantic_ai_slim/pydantic_ai/_cli/__init__.py:41-90]()  

---

## Web Chat Interface

The Web Chat UI provides a rich browser-based interface to interact with Pydantic AI agents. It supports streaming responses, multi-model selection, and interactive tool approval prompts. The UI is implemented as a Starlette application and can be served standalone or embedded in ASGI-compatible servers [docs/web.md:3-130]().

For details, see [Web Chat Interface](#8.2).

Sources:  
[docs/web.md:3-154]()  
[pydantic_ai_slim/pydantic_ai/ui/_web/app.py:1-177]()  
[pydantic_ai_slim/pydantic_ai/ui/_web/api.py:1-148]()  

---

## AG-UI and Vercel AI SDK Integration

Pydantic AI supports two major streaming protocols and frontend integration standards for modern AI chat UIs: Vercel AI SDK Data Stream Protocol and the AG-UI Protocol. These adapters transform low-level internal agent run events into wire formats understood by frontend SDKs and browser clients [docs/ui/overview.md:13-19]().

For details, see [AG-UI and Vercel AI SDK Integration](#8.3).

Sources:  
[pydantic_ai_slim/pydantic_ai/ui/vercel_ai/_adapter.py:120-160]()  
[pydantic_ai_slim/pydantic_ai/ui/ag_ui/_adapter.py:220-250]()  
[pydantic_ai_slim/pydantic_ai/ui/__init__.py:12-16]()  
[docs/ui/overview.md:13-19]()

---

# Child Pages for Details

- [Command Line Interface (clai)](#8.1) — Explain clai commands (chat, web, list-models), model selection, custom agents, and configuration
- [Web Chat Interface](#8.2) — Document the web-based chat UI, its API layer, and streaming event handling
- [AG-UI and Vercel AI SDK Integration](#8.3) — Document the AG-UI protocol adapter, Vercel AI SDK streaming adapter, UIAdapter/UIEventStream base classes, and frontend framework integration

Sources:  
[docs/cli.md:3-207]()  
[docs/web.md:3-154]()

---

