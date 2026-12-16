<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/e2e-desktop-core.yml](.github/workflows/e2e-desktop-core.yml)
- [.github/workflows/e2e-desktop.yml](.github/workflows/e2e-desktop.yml)
- [.github/workflows/js-tests.yml](.github/workflows/js-tests.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.es.md](CONTRIBUTING.es.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [agent/auxiliary_client.py](agent/auxiliary_client.py)
- [apps/desktop/README.md](apps/desktop/README.md)
- [apps/desktop/e2e/core/packaged-smoke.spec.ts](apps/desktop/e2e/core/packaged-smoke.spec.ts)
- [apps/desktop/e2e/visual-snapshot.ts](apps/desktop/e2e/visual-snapshot.ts)
- [apps/desktop/scripts/smoke-browser-host-screens.mjs](apps/desktop/scripts/smoke-browser-host-screens.mjs)
- [apps/desktop/scripts/smoke-browser-host-screens.test.mjs](apps/desktop/scripts/smoke-browser-host-screens.test.mjs)
- [apps/desktop/scripts/smoke-browser-host-tab.mjs](apps/desktop/scripts/smoke-browser-host-tab.mjs)
- [apps/desktop/scripts/smoke-browser-host-tab.test.mjs](apps/desktop/scripts/smoke-browser-host-tab.test.mjs)
- [apps/desktop/scripts/smoke-browser-host.mjs](apps/desktop/scripts/smoke-browser-host.mjs)
- [cli-config.yaml.example](cli-config.yaml.example)
- [cli.py](cli.py)
- [gateway/run.py](gateway/run.py)
- [gateway/slash_commands.py](gateway/slash_commands.py)
- [hermes_cli/cli_commands_mixin.py](hermes_cli/cli_commands_mixin.py)
- [hermes_cli/commands.py](hermes_cli/commands.py)
- [hermes_cli/commands_platforms.py](hermes_cli/commands_platforms.py)
- [hermes_cli/config.py](hermes_cli/config.py)
- [hermes_cli/config_defaults.py](hermes_cli/config_defaults.py)
- [hermes_cli/main.py](hermes_cli/main.py)
- [hermes_cli/setup.py](hermes_cli/setup.py)
- [hermes_cli/subcommands/memory.py](hermes_cli/subcommands/memory.py)
- [justfile](justfile)
- [run_agent.py](run_agent.py)
- [scripts/ci/local_step.sh](scripts/ci/local_step.sh)
- [tests/agent/test_auxiliary_client.py](tests/agent/test_auxiliary_client.py)
- [tests/hermes_cli/test_commands.py](tests/hermes_cli/test_commands.py)
- [tests/hermes_cli/test_commands_bundle_catalog_safety.py](tests/hermes_cli/test_commands_bundle_catalog_safety.py)
- [tests/scripts/install/test_install_ps1_skipsetup_alias.py](tests/scripts/install/test_install_ps1_skipsetup_alias.py)
- [ui-tui/src/__tests__/details.test.ts](ui-tui/src/__tests__/details.test.ts)
- [ui-tui/src/domain/details.ts](ui-tui/src/domain/details.ts)
- [website/docs/developer-guide/contributing.md](website/docs/developer-guide/contributing.md)
- [website/docs/getting-started/learning-path.md](website/docs/getting-started/learning-path.md)
- [website/docs/getting-started/platform-support.md](website/docs/getting-started/platform-support.md)
- [website/docs/getting-started/quickstart.md](website/docs/getting-started/quickstart.md)
- [website/docs/getting-started/termux.md](website/docs/getting-started/termux.md)
- [website/docs/index.mdx](website/docs/index.mdx)
- [website/docs/integrations/providers.md](website/docs/integrations/providers.md)
- [website/docs/reference/cli-commands.md](website/docs/reference/cli-commands.md)
- [website/docs/reference/environment-variables.md](website/docs/reference/environment-variables.md)
- [website/docs/reference/slash-commands.md](website/docs/reference/slash-commands.md)
- [website/docs/user-guide/cli.md](website/docs/user-guide/cli.md)
- [website/docs/user-guide/configuration.md](website/docs/user-guide/configuration.md)
- [website/docs/user-guide/desktop.md](website/docs/user-guide/desktop.md)
- [website/docs/user-guide/features/fallback-providers.md](website/docs/user-guide/features/fallback-providers.md)
- [website/docs/user-guide/messaging/index.md](website/docs/user-guide/messaging/index.md)
- [website/docs/user-guide/tui.md](website/docs/user-guide/tui.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/developer-guide/contributing.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/developer-guide/contributing.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/getting-started/installation.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/getting-started/installation.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/environment-variables.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/environment-variables.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/configuration.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/configuration.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/features/fallback-providers.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/features/fallback-providers.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/windows-native.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/windows-native.md)
- [website/scripts/check_generated_skill_docs.sh](website/scripts/check_generated_skill_docs.sh)

</details>



Hermes Agent is an advanced, self-improving AI agent framework developed by **Nous Research**. It provides a robust conversation loop with tool-calling capabilities, persistent memory, support for agent-created extensible skills, and multi-platform integrations. Hermes Agent operates seamlessly across multiple user interfaces, including a command-line interface (CLI), messaging platforms via a messaging gateway, editor integrations through the Agent Client Protocol (ACP), and a web dashboard UI.

The framework integrates with any OpenAI-compatible LLM provider and can execute commands in terminal environments, browsers, and other tool plugins across diverse execution backends ranging from local shells to Docker containers, SSH servers, and cloud sandboxes.

This page offers a high-level overview of Hermes Agent’s purpose, core architecture, and key runtime modes. For detailed technical descriptions, see the child pages:
- **[Architecture Overview](#1.1)** — Detailed breakdown of the three-tier architecture, major subsystems, and their interactions. For details, see [Architecture Overview](#1.1).
- **[Project Structure and Dependencies](#1.2)** — Directory layout, `uv` dependency management, lazy installation, and Nix support. For details, see [Project Structure and Dependencies](#1.2).

---

## System Architecture

### Three-Tier Architecture

Hermes Agent is designed as a modular three-tier architecture separating user-facing interaction layers, the core agent orchestration, and backend tool execution environments.

- **Tier 1: User Interfaces**
  These entry points facilitate interaction with the agent by end-users or integrated systems:
  - `cli.py` — Command-line interface offering an interactive REPL chat, slash commands, and session management, using `prompt_toolkit` for enhanced terminal UX [cli.py:1-2]().
  - `gateway/run.py` — Messaging gateway service managing multi-platform bot connections, including Telegram, Discord, Slack, and others [gateway/run.py:1-4]().
  - `hermes_cli/main.py` — The main CLI entrypoint, dispatching subcommands like chat, gateway, setup, and ACP server modes [hermes_cli/main.py:1-9]().
  - FastAPI backend (in `hermes_cli/web_server.py`) — Hosts the web dashboard UI for session management, configuration, cron jobs, and analytics.

- **Tier 2: Core Agent Logic**
  This layer orchestrates conversation flow, prompt assembly, tool dispatching, error handling, and session state management:
  - `run_agent.py` — Defines the main `AIAgent` class running the tool-calling conversation loop and overseeing session lifecycles [run_agent.py:1-7]().
  - `agent/conversation_loop.py` — Implements the iterative conversation and tool-call rounds [agent/conversation_loop.py:1-6]().
  - `model_tools.py` — Responsible for discovery, registration, and validation of tools callable by the agent.
  - `agent/context_compressor.py` — Manages context pruning and compression to fit conversations within LLM token limits.

- **Tier 3: Execution & Inference Backends**
  This tier provides the environments and systems for command execution, process management, and provider authentication:
  - Terminal and process management tools under `tools/` (e.g., `tools.terminal_tool_lifecycle`), with lifecycle and sandboxing support.
  - Configuration and secret loading managed by `hermes_cli/config.py` for user settings, API keys, and environment variables [hermes_cli/config.py:1-6]().
  - The `agent/auxiliary_client.py` module handles routing and management of auxiliary LLM clients for side tasks like vision, compression, and web extraction [agent/auxiliary_client.py:1-6]().

Sources: [cli.py:1-2](), [gateway/run.py:1-4](), [hermes_cli/main.py:1-9](), [run_agent.py:1-7](), [agent/conversation_loop.py:1-6](), [hermes_cli/config.py:1-6](), [agent/auxiliary_client.py:1-6]()

### Diagram: Hermes Agent Three-Tier Architecture

```mermaid
graph TB
    subgraph "Tier1:UserInterfaces"
        cli_py["cli.py:CLI"]
        gateway_run_py["gateway/run.py:Gateway"]
        hermes_cli_main_py["hermes_cli/main.py:MainCLI"]
        web_server_py["hermes_cli/web_server.py:WebUI"]
    end

    subgraph "Tier2:CoreAgentLogic"
        run_agent_py["run_agent.py:AIAgent"]
        agent_conversation_loop["agent/conversation_loop.py:ConversationLoop"]
        model_tools_py["model_tools.py:ToolRegistry"]
        agent_context_compressor["agent/context_compressor.py:ContextCompressor"]
    end

    subgraph "Tier3:ExecutionBackends"
        tools_terminal_tool_lifecycle["tools.terminal_tool_lifecycle:TerminalTools"]
        hermes_cli_config["hermes_cli/config.py:Configuration"]
        agent_auxiliary_client["agent/auxiliary_client.py:AuxiliaryClient"]
    end

    cli_py --> run_agent_py
    gateway_run_py --> run_agent_py
    hermes_cli_main_py --> run_agent_py
    web_server_py --> run_agent_py

    run_agent_py --> agent_conversation_loop
    agent_conversation_loop --> model_tools_py
    agent_conversation_loop --> agent_context_compressor
    agent_conversation_loop --> agent_auxiliary_client

    model_tools_py --> tools_terminal_tool_lifecycle
    run_agent_py --> hermes_cli_config
    agent_auxiliary_client --> hermes_cli_config
```

Sources: [cli.py:1-2](), [gateway/run.py:1-4](), [hermes_cli/main.py:1-9](), [run_agent.py:1-7](), [agent/conversation_loop.py:1-6](), [hermes_cli/config.py:1-6](), [agent/auxiliary_client.py:1-6]()

### Diagram: Bridging Natural Language Space to Code Entity Space #1

```mermaid
graph TB
    UserNLInput["UserNaturalLanguageInput"] -->|CLIcommand| cli_py["cli.py:CLI"]
    UserNLInput -->|Message| gateway_run_py["gateway/run.py:Gateway"]
    cli_py --> run_agent_py["run_agent.py:AIAgent"]
    gateway_run_py --> run_agent_py
    run_agent_py --> agent_conversation_loop["agent/conversation_loop.py:ConversationLoop"]
    agent_conversation_loop --> tools_terminal_tool_lifecycle["tools.terminal_tool_lifecycle:TerminalTools"]
    agent_conversation_loop --> model_tools_py["model_tools.py:ToolRegistry"]
    run_agent_py --> hermes_cli_config["hermes_cli/config.py:Configuration"]
    hermes_cli_config --> UserConfigFiles["UserConfigFiles"]
    cli_py --> hermes_cli_config
    agent_conversation_loop --> agent_auxiliary_client["agent/auxiliary_client.py:AuxiliaryClient"]
```

Sources: [cli.py:1-2](), [gateway/run.py:1-4](), [run_agent.py:1-7](), [agent/conversation_loop.py:1-6](), [hermes_cli/config.py:1-6](), [agent/auxiliary_client.py:1-6]()

### Diagram: Bridging Natural Language Space to Code Entity Space #2

```mermaid
graph LR
    UserRequest["UserNaturalLanguageRequest"] --> ConversationLoop["agent/conversation_loop.py:ConversationLoop"]
    ConversationLoop --> ToolRegistry["model_tools.py:ToolRegistry"]
    ToolRegistry --> ToolExecutor["tools.terminal_tool_lifecycle"]
    ConversationLoop --> Compression["agent/context_compressor.py:ContextCompressor"]
    ConversationLoop --> Memory["agent/memory_provider.py:MemoryProvider"]
    ToolExecutor --> Environment["ExecutionEnvironments"]
    Compression --> SessionDB["hermes_state.py:SessionDB"]
    Memory --> SessionDB
    ConversationLoop --> AuxiliaryClient["agent/auxiliary_client.py:AuxiliaryClient"]
```

Sources: [agent/conversation_loop.py:1-6](), [agent/context_compressor.py:1-3](), [agent/memory_provider.py:1-1]()

---

## Runtime Modes

Hermes Agent supports multiple operational modes adaptable to diverse user needs and environments:

| Runtime Mode | Primary Entry Point | Description |
| :----------- | :------------------ | :--------------------------------------------------------------------------------------------------- |
| **CLI** | `cli.py` | Interactive terminal interface providing REPL prompt, slash commands, session management, and prompt-toolkit UX [cli.py:1-2](). |
| **Gateway** | `gateway/run.py` | Messaging gateway service supporting multi-platform bot interactions with Telegram, Discord, Slack, and others [gateway/run.py:1-4](). |
| **Web UI** | `hermes web` (FastAPI backend) | Browser-based dashboard UI for session/config management and cron job administration. |
| **ACP Server** | `hermes acp` (via `hermes_cli/main.py`) | Agent Client Protocol server enabling deep editor integrations (e.g., VS Code, Zed). |

Sources: [cli.py:1-2](), [gateway/run.py:1-4](), [hermes_cli/main.py:1-9]()

---

## Core Components and Self-Improvement

- **`AIAgent` and the Conversation Loop**
  The `AIAgent` class (defined in `run_agent.py`) is the runtime heart managing the tool-calling conversation loop, session lifecycle, streaming LLM calls, prompt composition, retries, fallback provider detection, and turn finalization [run_agent.py:1-7](), [agent/conversation_loop.py:1-6]().

- **Extensible Skills and Agent Self-Improvement**
  Hermes supports user-created and dynamically managed skills stored in directories like `~/.hermes/skills/`. These agent-created skills expand capabilities, are managed centrally through tools and UI, and undergo background security and quality reviews. This modular skill system encourages continual self-improvement and extensibility of agents.

- **Configuration Hierarchy and Management**
  Configuration primarily resides in the user's `~/.hermes/config.yaml` file for general settings and `.env` files for secrets such as API keys or tokens. Settings resolve in this order of precedence: CLI arguments override `config.yaml`, which overrides `.env`, with built-in defaults as fallback [website/docs/user-guide/configuration.md:58-65](). The system supports live editing, validation, safe migration workflows, and dedicated secret handling to securely support provider authentication and environment-specific overrides. The `hermes config set` command automatically routes values to the correct file (`.env` for `UPPER_SNAKE` environment variables, `config.yaml` for dotted settings) [website/docs/user-guide/configuration.md:51-56](). The `DEFAULT_CONFIG` in `hermes_cli/config_defaults.py` provides the hardcoded safe defaults [hermes_cli/config_defaults.py:21-113]().

Sources: [run_agent.py:1-7](), [agent/conversation_loop.py:1-6](), [website/docs/user-guide/configuration.md:51-65](), [hermes_cli/config_defaults.py:21-113]()

---

## Child Pages

For more detailed and technical documentation, please see:
- **[Architecture Overview](#1.1)** — Explains the three-tier architecture, major subsystems, and how they interact.
- **[Project Structure and Dependencies](#1.2)** — Documents the directory structure, dependency management with `uv` and the `pm/` package manager, lazy dependency installation, and the installation ecosystem including Nix flake support.

---

