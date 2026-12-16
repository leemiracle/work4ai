<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 3 CLI · fetched 2026-11-19 -->

# CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/auxiliary_client.py](agent/auxiliary_client.py)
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
- [run_agent.py](run_agent.py)
- [tests/agent/test_auxiliary_client.py](tests/agent/test_auxiliary_client.py)
- [tests/hermes_cli/test_commands.py](tests/hermes_cli/test_commands.py)
- [tests/hermes_cli/test_commands_bundle_catalog_safety.py](tests/hermes_cli/test_commands_bundle_catalog_safety.py)
- [ui-tui/src/__tests__/details.test.ts](ui-tui/src/__tests__/details.test.ts)
- [ui-tui/src/domain/details.ts](ui-tui/src/domain/details.ts)
- [website/docs/getting-started/quickstart.md](website/docs/getting-started/quickstart.md)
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
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/environment-variables.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/environment-variables.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/configuration.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/configuration.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/features/fallback-providers.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/features/fallback-providers.md)

</details>



This wiki page covers the command-line interface (CLI) for Hermes Agent, detailing its main entry point, operating modes, configuration hierarchy, and subcommand structure. As a parent page, it provides a high-level overview and links to dedicated child pages for deep dives into interactive usage, command references, the TUI, and the web dashboard.

Sources: [hermes_cli/main.py:1-9](), [cli.py:1-13]()

---

## Entry Point

The `hermes` executable is driven by `main()` in `hermes_cli/main.py` [hermes_cli/main.py:1-9](). It parses command-line arguments and dispatches to appropriate handlers for chat, gateway setup, configuration management, and other utilities [hermes_cli/main.py:1-9](). Early in execution, it initializes `hermes_bootstrap` for UTF-8 standard I/O on Windows and triggers `_early_recovery` to restore any interrupted `hermes update` state [hermes_cli/main.py:11-29]().

```mermaid
flowchart TD
    ENTRY["hermes\nhermes_cli/main.py:main()"]
    PROFILE["_config_default_interface_early()\nhermes_cli/main.py:113-144"]
    GUARD["_wants_tui_early()\nhermes_cli/main.py:147-154"]
    SETUP["cmd_setup()\nhermes_cli/setup.py"]

    ENTRY --> PROFILE
    PROFILE -->|"no subcommand or chat"| CHAT
    PROFILE -->|"gateway ..."| GW
    PROFILE -->|"setup"| SETUP
    PROFILE -->|"auth ..."| AUTH
    PROFILE -->|"config ..."| CONFIG
    PROFILE -->|"cron ..."| CRON
    PROFILE -->|"sessions ..."| SESSIONS
    PROFILE -->|"web"| WEB

    CHAT["cmd_chat()\ncli.py"]
    CHAT --> GUARD
    GUARD --> CLIMAIN["cli.main()\nHermesCLI\ncli.py"]

    GW["cmd_gateway()\ngateway/run.py"]
    AUTH["cmd_auth()\nhermes_cli/auth.py"]
    CONFIG["cmd_config()\nhermes_cli/config.py"]
    CRON["cmd_cron()\nhermes_cli/main.py"]
    SESSIONS["cmd_sessions()\nhermes_cli/main.py"]
    WEB["cmd_web()\nhermes_cli/web_server.py"]
```

Sources: [hermes_cli/main.py:1-44](), [hermes_cli/main.py:113-154](), [gateway/run.py:1-14](), [cli.py:1-13]()

---

## Operating Modes

Hermes supports multiple terminal and interactive operating modes depending on user requirements:

*   **Interactive CLI**: The default mode (`hermes` or `hermes chat`) instantiates `HermesCLI` in `cli.py`, providing a `prompt_toolkit`-based REPL with multiline editing, history, and rich formatting [cli.py:1-13]().
*   **Interactive TUI**: Activated via `hermes --tui`, this renders a React Ink frontend backed by an embedded JSON-RPC gateway server, checked early by `_wants_tui_early()` [hermes_cli/main.py:147-154]().
*   **Single-Query Mode**: Executed via `hermes chat -q "..."`, which processes a single prompt, streams output directly to `stdout`, and exits without starting an interactive shell [cli.py:196-209]().

For detailed coverage of interactive controls, see [Interactive Chat](#3.1). For details on the terminal user interface, see [TUI (Terminal User Interface)](#3.3).

Sources: [cli.py:1-13](), [cli.py:196-209](), [hermes_cli/main.py:147-154]()

---

## Configuration Hierarchy

CLI invocations resolve settings through a strict configuration precedence order:

1.  **CLI arguments**: Per-invocation command flags such as `--model anthropic/claude-sonnet-4` [website/docs/user-guide/configuration.md:61]().
2.  **`~/.hermes/config.yaml`**: The primary non-secret settings file [website/docs/user-guide/configuration.md:62]().
3.  **`~/.hermes/.env`**: Secret variables, authentication keys, and tokens [website/docs/user-guide/configuration.md:63]().
4.  **Built-in defaults**: Hardcoded configuration defaults defined in `hermes_cli/config_defaults.py` [website/docs/user-guide/configuration.md:64]().

To secure execution environments, `hermes config set` explicitly restricts writing dangerous execution environment variables (such as `LD_PRELOAD`, `PYTHONPATH`, and `PATH`) to configuration files [hermes_cli/config.py:94-133]().

Sources: [website/docs/user-guide/configuration.md:59-64](), [hermes_cli/config.py:94-133](), [hermes_cli/config_defaults.py:1-25]()

---

## Subcommand Families

Hermes organizes its features into logical subcommand families:

*   **Model Management**: Subcommands to select, test, and inspect LLM provider profiles and models.
*   **Messaging Gateway**: Commands like `hermes gateway` to run multi-platform messaging adapters [gateway/run.py:1-4]().
*   **Configuration**: The `hermes config` suite (`get`, `set`, `edit`, `check`, `migrate`) [website/docs/user-guide/configuration.md:37-44]().
*   **Session & Cron Management**: Utilities to manage scheduled tasks and state database sessions.
*   **Diagnostics**: System health checking via `hermes doctor` and `hermes verify`.
*   **Web Dashboard**: The `hermes web` command launching a FastAPI server [hermes_cli/web_server.py]() and React dashboard.

For a full breakdown of all subcommands, see [Command Reference](#3.2). For web dashboard internals, see [Web UI Dashboard](#3.4).

Sources: [gateway/run.py:1-4](), [website/docs/user-guide/configuration.md:37-44](), [hermes_cli/main.py:1-9]()

---

## Bridging Natural Language to Code Entities

### CLI Command Flow

```mermaid
flowchart TD
    USER_COMMAND["User command: 'hermes chat', 'hermes setup', 'hermes gateway'"]
    MAIN_ENTRY["hermes_cli/main.py: main()"]
    CHAT_CMD["cmd_chat() -> cli.main()"]
    SETUP_CMD["cmd_setup()\nhermes_cli/setup.py"]
    GATEWAY_CMD["cmd_gateway()\ngateway/run.py"]
    CLI_CLASS["HermesCLI\ncli.py"]
    AIA_AGENT["AIAgent\nrun_agent.py"]

    USER_COMMAND --> MAIN_ENTRY
    MAIN_ENTRY -->|chat| CHAT_CMD
    CHAT_CMD --> CLI_CLASS
    CLI_CLASS --> AIA_AGENT
    MAIN_ENTRY -->|setup| SETUP_CMD
    MAIN_ENTRY -->|gateway| GATEWAY_CMD
```

Sources: [hermes_cli/main.py:1-44](), [cli.py:1-13](), [hermes_cli/setup.py:1-12](), [gateway/run.py:1-14](), [run_agent.py:1-162]()

### Interactive Chat Component Interaction

```mermaid
flowchart LR
    USER_INPUT["User input (text or /slash)"]
    PROMPT_TOOLKIT["prompt_toolkit REPL\ncli.py: HermesCLI"]
    AIA_AGENT["AIAgent\nrun_agent.py"]
    TOOL_INVOKER["Toolset dispatch\nmodel_tools.py"]
    RUNTIME_RESOLVER["Runtime provider resolver\nhermes_cli/runtime_provider.py"]
    CREDENTIAL_POOL["CredentialPool\nagent/credential_pool.py"]
    API_CLIENT["LLM client\nagent/auxiliary_client.py"]

    USER_INPUT --> PROMPT_TOOLKIT
    PROMPT_TOOLKIT --> AIA_AGENT
    AIA_AGENT --> TOOL_INVOKER
    AIA_AGENT --> RUNTIME_RESOLVER
    RUNTIME_RESOLVER --> CREDENTIAL_POOL
    RUNTIME_RESOLVER --> API_CLIENT
```

Sources: [cli.py:1-13](), [run_agent.py:1-162](), [agent/credential_pool.py](), [agent/auxiliary_client.py]()

---

## Child Pages

- [Interactive Chat](#3.1) — Cover the interactive REPL mode, slash commands, bang-shell mode, session management, and conversation controls.
- [Command Reference](#3.2) — Provide comprehensive reference for all `hermes` subcommands (`chat`, `model`, `gateway`, `setup`, `config`, `skills`, `sessions`, `verify`, `doctor`, etc.).
- [TUI (Terminal User Interface)](#3.3) — Document the React Ink-based TUI frontend, the `hermes-ink` renderer package, its JSON-RPC gateway server, components, and how it differs from the default `prompt_toolkit` CLI.
- [Web UI Dashboard](#3.4) — Document the `hermes web` command, the FastAPI backend, web routers, and the React dashboard for managing configuration, sessions, cron jobs, skills, analytics, and API keys.

Sources: [hermes_cli/main.py:1-44](), [cli.py:1-13]()

---

