<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 11 CLI & TUI · fetched 2026-11-28 -->

# CLI & TUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/browsermcp/browsermcp.go](internal/browsermcp/browsermcp.go)
- [internal/browsermcp/browsermcp_test.go](internal/browsermcp/browsermcp_test.go)
- [internal/cli/help_cli.go](internal/cli/help_cli.go)
- [internal/cli/main.go](internal/cli/main.go)
- [internal/cli/sessions_cli.go](internal/cli/sessions_cli.go)
- [internal/cli/sessions_search_cli.go](internal/cli/sessions_search_cli.go)
- [internal/cli/sessions_search_cli_test.go](internal/cli/sessions_search_cli_test.go)
- [internal/cli/tool_cli.go](internal/cli/tool_cli.go)
- [internal/cli/tool_cli_test.go](internal/cli/tool_cli_test.go)
- [internal/cli/tool_memory_cli_test.go](internal/cli/tool_memory_cli_test.go)
- [internal/gateway/draw_complexity_test.go](internal/gateway/draw_complexity_test.go)
- [internal/gateway/draw_copilot_test.go](internal/gateway/draw_copilot_test.go)
- [internal/gateway/image_mcp.go](internal/gateway/image_mcp.go)
- [internal/gateway/image_mcp_memory_test.go](internal/gateway/image_mcp_memory_test.go)
- [internal/gateway/image_mcp_models_test.go](internal/gateway/image_mcp_models_test.go)
- [internal/gateway/image_mcp_test.go](internal/gateway/image_mcp_test.go)
- [internal/gateway/own_mcp.go](internal/gateway/own_mcp.go)
- [internal/gateway/own_mcp_test.go](internal/gateway/own_mcp_test.go)
- [internal/gateway/sessions_mcp.go](internal/gateway/sessions_mcp.go)
- [internal/imagemcp/imagemcp.go](internal/imagemcp/imagemcp.go)
- [internal/imagemcp/imagemcp_test.go](internal/imagemcp/imagemcp_test.go)
- [internal/library/market.go](internal/library/market.go)
- [internal/library/market_test.go](internal/library/market_test.go)
- [internal/sessions/said_index.go](internal/sessions/said_index.go)
- [internal/sessions/said_text.go](internal/sessions/said_text.go)
- [main.go](main.go)

</details>



Magpie provides a comprehensive command-line interface (CLI) and an interactive terminal user interface (TUI) for managing AI coding agent configurations, API providers, local gateway operations, account authentication, and usage telemetry. The entry point for command execution is structured through the `internal/cli` package [internal/cli/main.go:1-32](), where arguments are parsed and routed to subcommand handlers like `gatewayKeysTo` [internal/cli/gateway_keys_cli.go:24-28], while the terminal interface is managed under `internal/tui` [internal/tui/tui.go:1-28]().

As a parent page, this document provides a high-level overview of the command surfaces and links to dedicated child pages for deep technical details:
- For argument parsing, gateway lifecycle integration, agent configuration, gateway keys, and daemon/service commands, see [Command Router & Agent Commands](#11.1).
- For provider registration, OAuth account management, routing groups, and `magpie://` deep links, see [Provider, Accounts & Import Commands](#11.2).
- For usage accounting, session transcripts, cost estimation, and binary updates, see [Usage & Update Commands](#11.3).
- For the interactive Bubble Tea terminal interface, view management, and navigation, see [Terminal UI](#11.4).

---

## 11.1 Command Router & Agent Commands

The command router evaluates `os.Args` within command runners, determining whether to launch the TUI, start the background gateway server (`magpie serve`), serve the web administration UI (`magpie web`), or modify specific agent configurations (e.g., setting models or parameter overrides) [internal/cli/main.go:45-65](). When invoked with an agent name and model (e.g., `magpie claude deepseek/deepseek-chat`), the router resolves the target agent and applies configuration updates atomically.

Additionally, management commands handle gateway keys via `gatewayKeysTo` (`magpie gateway-key list`, `add`, `rotate`, `limit`) [internal/cli/gateway_keys_cli.go:24-104] and wrap background services [internal/cli/daemon_cli.go:125-219]().

Title: Daemon Installation and Gateway Service Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_DAEMON["magpie daemon install --web"]
    end
    subgraph "CodeEntitySpace"
        CMD["daemonCmd()"] --> PARSE["parseDaemon()"]
        PARSE --> INST["daemon.Install()"]
        INST --> MGR["current() systemd / launchd"]
        MGR --> WR["Write service unit file"]
    end
    CLI_DAEMON --> CMD
```
Sources: `internal/cli/main.go:38-100`, `internal/cli/daemon_cli.go:125-219`, `internal/daemon/daemon.go:1-107`

Title: Gateway Key Management Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_KEY["magpie gateway-key add RemoteLaptop"]
    end
    subgraph "CodeEntitySpace"
        MAIN["run()"] --> GKEYS["gatewayKeysTo()"]
        GKEYS --> ACT["gatewayKeys_cli.go action=add"]
        ACT --> UPD["access.Update()"]
        UPD --> STORE["access.List() / save"]
    end
    CLI_KEY --> MAIN
```
Sources: `internal/cli/main.go:45-105`, `internal/cli/gateway_keys_cli.go:24-176`, `internal/access/access.go:131-185`

For details on argument handling, flags (`--addr`, `--lan`, `--gateway`), web UI authentication with session cookies [internal/gui/web.go:50-113](), and gateway integration during CLI launches, see [Command Router & Agent Commands](#11.1).

Sources: `internal/cli/main.go:1-105`, `internal/cli/gateway_keys_cli.go:24-176`, `internal/cli/web_cli.go:1-86`, `internal/gui/web.go:50-113`, `internal/daemon/daemon.go:1-107`

---

## 11.2 Provider, Accounts & Import Commands

Provider and account workflows allow users to register third-party API providers, manage multiple Claude Code and OpenAI Codex subscriptions, execute OAuth PKCE sign-in flows, and import deep-link configurations (`magpie://`) [internal/cli/main.go:84-105](). Authentication state and login management are coordinated through dedicated command handlers that interface with credential stores and persistence ledgers.

Title: Account Addition and Authentication Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["magpie accounts add <agent>"]
    end
    subgraph "CodeEntitySpace"
        CMD["accountsCmd()"] --> ADD["addAccount()"]
        ADD --> START["provider.StartSignIn()"]
        START --> WAIT["provider.WaitSignIn()"]
        WAIT --> STORE["logins.json storage"]
    end
    CLI --> CMD
```
Sources: `internal/cli/main.go:64-70`, `internal/cli/accounts_cli.go:29-158`

For deep technical details, provider presets, group routing CLI commands, and import handling, see [Provider, Accounts & Import Commands](#11.2).

Sources: `internal/cli/main.go:64-105`, `internal/cli/accounts_cli.go:29-158`

---

## 11.3 Usage & Update Commands

Usage accounting and self-update commands provide visibility into token consumption, estimated costs per agent and model across various timeframes (e.g., `today`, `7d`, `30d`, `all`), and manage binary updates [internal/cli/main.go:98-102](). These functions aggregate proxy call logs and check remote release channels to maintain up-to-date local deployments and audit session transcripts.

For details on token cost estimation, CSV export formatting, session rollup aggregations, and binary handoff procedures, see [Usage & Update Commands](#11.3).

Sources: `internal/cli/main.go:98-102`, `internal/cli/usage_cli.go:1-50`

---

## 11.4 Terminal UI

The interactive terminal UI is built on the Bubble Tea framework [internal/tui/tui.go:1-28]() and provides an alternate screen buffer application (`magpie tui`) [internal/cli/main.go:51]() mirroring the core capabilities of the desktop GUI. It organizes workflows into distinct pages such as agent management, provider keys, routing groups, usage summaries, session logs, and library sync state.

For implementation specifics on keybindings, picker modals, routing group configuration views, and test suites, see [Terminal UI](#11.4).

Sources: `internal/cli/main.go:51`, `internal/tui/tui.go:1-28`, `internal/tui/pages.go:1-40`

---

