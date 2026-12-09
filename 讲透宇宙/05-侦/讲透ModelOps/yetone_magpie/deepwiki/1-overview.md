<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/reference.md](docs/reference.md)
- [docs/subsystems/agent-wiring.md](docs/subsystems/agent-wiring.md)
- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/agents.go](internal/agent/agents.go)
- [internal/agent/applied.go](internal/agent/applied.go)
- [internal/agent/claude.go](internal/agent/claude.go)
- [internal/agent/codex.go](internal/agent/codex.go)
- [internal/agent/wsl.go](internal/agent/wsl.go)
- [internal/agent/wsl_more_test.go](internal/agent/wsl_more_test.go)
- [internal/agentenv/agentenv.go](internal/agentenv/agentenv.go)
- [internal/cli/providers_cli.go](internal/cli/providers_cli.go)
- [internal/cli/settings_parity_test.go](internal/cli/settings_parity_test.go)
- [internal/gateway/codex_backend.go](internal/gateway/codex_backend.go)
- [internal/gateway/codex_backend_test.go](internal/gateway/codex_backend_test.go)
- [internal/gateway/fallback.go](internal/gateway/fallback.go)
- [internal/gateway/gateway.go](internal/gateway/gateway.go)
- [internal/gateway/routing.go](internal/gateway/routing.go)
- [internal/gateway/trace.go](internal/gateway/trace.go)
- [internal/gui/api.go](internal/gui/api.go)
- [internal/gui/assets/app.css](internal/gui/assets/app.css)
- [internal/gui/assets/app.js](internal/gui/assets/app.js)
- [internal/gui/assets/i18n.js](internal/gui/assets/i18n.js)
- [internal/gui/assets/index.html](internal/gui/assets/index.html)
- [internal/gui/assets/plugins/routing/client.js](internal/gui/assets/plugins/routing/client.js)
- [internal/gui/assets/plugins/routing/i18n.js](internal/gui/assets/plugins/routing/i18n.js)
- [internal/gui/assets/plugins/routing/routing.css](internal/gui/assets/plugins/routing/routing.css)
- [internal/gui/assets/plugins/usage/client.js](internal/gui/assets/plugins/usage/client.js)
- [internal/gui/assets/plugins/usage/i18n.js](internal/gui/assets/plugins/usage/i18n.js)
- [internal/gui/assets/plugins/usage/page.js](internal/gui/assets/plugins/usage/page.js)
- [internal/gui/core_budget_test.go](internal/gui/core_budget_test.go)
- [internal/gui/groups.go](internal/gui/groups.go)
- [internal/gui/providers.go](internal/gui/providers.go)
- [internal/gui/settings_keep_test.go](internal/gui/settings_keep_test.go)
- [internal/gui/tests/README.md](internal/gui/tests/README.md)
- [internal/gui/tests/old-webkit.test.cjs](internal/gui/tests/old-webkit.test.cjs)
- [internal/provider/group.go](internal/provider/group.go)
- [internal/provider/provider.go](internal/provider/provider.go)
- [internal/provider/routing.go](internal/provider/routing.go)
- [internal/settings/settings.go](internal/settings/settings.go)
- [internal/settingsapi/settingsapi.go](internal/settingsapi/settingsapi.go)
- [main.go](main.go)
- [site/i18n.js](site/i18n.js)
- [site/public/docs/ja/privacy.html](site/public/docs/ja/privacy.html)
- [site/public/docs/ja/start.html](site/public/docs/ja/start.html)
- [site/public/docs/privacy.html](site/public/docs/privacy.html)
- [site/public/docs/start.html](site/public/docs/start.html)
- [site/public/docs/zh/privacy.html](site/public/docs/zh/privacy.html)
- [site/public/docs/zh/start.html](site/public/docs/zh/start.html)
- [site/public/index.html](site/public/index.html)
- [site/stable.test.mjs](site/stable.test.mjs)
- [site/worker.js](site/worker.js)
- [site/worker.test.mjs](site/worker.test.mjs)
- [site/wrangler.jsonc](site/wrangler.jsonc)

</details>



## Purpose and Scope

`magpie` is a local gateway and configuration manager designed for AI coding agents. It provides a unified management plane—accessible via a desktop menu bar app, terminal user interface (TUI), or plain CLI—allowing developers to configure models across multiple AI coding agents such as Claude Code, Codex, Gemini CLI, OpenCode, Pi, Goose, Cursor, Copilot, and Crush [README.md:3-73](), [main.go:15](). 

Under the hood, `magpie` runs a local HTTP proxy gateway (`internal/gateway`) that speaks OpenAI chat completions, OpenAI Responses, and the Anthropic Messages API, seamlessly translating protocols and routing requests to underlying vendor APIs or user subscriptions [README.md:34-45](), [docs/subsystems/gateway-routing.md:3-8]().

This page serves as a high-level parent overview of the repository architecture and core subsystems. For detailed technical specifications, installation guides, and domain concepts, refer to the child pages:
- For installation, build targets, and release workflows, see [Getting Started & Build](#1.1).
- For core domain definitions and relationships, see [Concepts: Agents, Providers, Gateway, Profiles](#1.2).
- For contribution guidelines and code standards, see [Contributing & Code Standards](#1.3).

Sources: [README.md:3-73](), [main.go:15](), [docs/subsystems/gateway-routing.md:3-8]()

---

## Architecture Maps

The following diagrams bridge natural language subsystem descriptions to their corresponding code entities within the `magpie` codebase.

### Diagram 1: Gateway Routing Architecture
```mermaid
graph TD
    CLIEntryPoint["main.go"] --> CommandRouter["main.run"]
    CommandRouter --> GatewaySubsystem["gateway.New"]
    GatewaySubsystem --> ServerStruct["gateway.Server"]
    ServerStruct --> ProtocolTranslation["gateway.translate"]
    
    subgraph "Code Entity Space"
        CLIEntryPoint --> C1["main.go:34-56"]
        CommandRouter --> C2["main.go:57-120"]
        GatewaySubsystem --> C3["internal/gateway/gateway.go:1-50"]
        ServerStruct --> C4["internal/gateway/gateway.go:51-120"]
        ProtocolTranslation --> C5["internal/gateway/translate.go:1-40"]
    end
```
*Figure 1: Mapping CLI invocation and gateway proxy initialization to code entities.*

Sources: [main.go:15](), [internal/gateway/gateway.go:1-120]()

### Diagram 2: Agent Configuration and Provider Subsystems
```mermaid
graph TD
    AgentDetector["agent.All"] --> AgentList["agent.Clients"]
    AgentDetector --> ConfigEditor["edit.SetJSON"]
    ProviderManager["provider.Save"] --> OAuthFlow["provider.StartSignIn"]
    ProviderManager --> CatalogSync["catalog.Sync"]
    
    subgraph "Code Entity Space"
        AgentDetector --> A1["internal/agent/agents.go:60-77"]
        AgentList --> A2["internal/agent/agents.go:60-70"]
        ConfigEditor --> A3["internal/edit/edit.go:1-30"]
        ProviderManager --> A4["internal/provider/provider.go:1-50"]
        OAuthFlow --> A5["internal/provider/oauth.go:1-40"]
        CatalogSync --> A6["internal/catalog/catalog.go:1-30"]
    end
```
*Figure 2: Mapping agent discovery and provider management to code files and functions.*

Sources: [internal/agent/agents.go:60-77](), [internal/provider/provider.go:1-50]()

---

## Repository Layout

The codebase is organized into a modular structure where core business logic, agent adapters, protocol translation, and platform integrations are isolated under `internal/`.

| Directory / File | Code Entity / Role | Description |
| :--- | :--- | :--- |
| `main.go` | `main()` / `run()` | CLI entrypoint, argument parsing, command dispatch router [main.go:15](). |
| `Makefile` | Build targets | Build configurations for cross-compilation, asset generation, and GUI tags [Makefile:1-86](). |
| `internal/agent/` | `agent.Agent` | Agent detection, parsing, and configuration file mapping [internal/agent/agents.go:60-116](). |
| `internal/gateway/` | `gateway.Server` | Local HTTP proxy serving OpenAI/Anthropic/Gemini protocols [docs/subsystems/gateway-routing.md:3-20](). |
| `internal/provider/` | `provider.Provider` | Provider configuration presets, OAuth PKCE sign-in, and account state [internal/provider/provider.go:1-50](). |
| `internal/catalog/` | `catalog.Sync()` | `models.dev` model catalog synchronization and caching [internal/catalog/catalog.go:1-30](). |
| `internal/edit/` | Surgical editors | Comment-preserving JSON/TOML/YAML/env configuration file editors [internal/edit/edit.go:1-30](). |
| `internal/tui/` | `tui.Run()` | Terminal user interface for agent model selection [internal/tui/tui.go:1-40](). |
| `site/` | Landing page / Worker | Cloudflare worker distribution and HTML landing page assets [site/worker.js:1-50](). |

Sources: [main.go:15](), [internal/agent/agents.go:60-116](), [internal/provider/provider.go:1-50]()

---

## Subsystems & Links to Child Pages

`magpie` is divided into several cross-cutting subsystems. Each subsystem is detailed further in its respective child page:

### Getting Started & Build
Covers installation instructions, Makefile targets (`build`, `cli`, `app`, `icons`), cross-compilation release flows, platform icon generation (`build/icon/gen.go`), and `gui_on`/`gui_off` build tags.
- For details, see [Getting Started & Build](#1.1).

Sources: [Makefile:1-86](), [main.go:15]()

### Concepts: Agents, Providers, Gateway, Profiles
Explores the core domain entities (`agent.Agent`, `provider.Provider`, `profile.Profile`) and how they interact to provide unified model selection, token routing, and fallback chains.
- For details, see [Concepts: Agents, Providers, Gateway, Profiles](#1.2).

Sources: [README.md:30-75](), [internal/provider/provider.go:1-50]()

### Contributing & Code Standards
Covers repository conventions outlined in `AGENTS.md` and `CLAUDE.md`, code standards in `docs/code-standards.md`, lesson retention in `LESSONS.md`, test layout structures (Go tests and `internal/gui/tests` cjs suites), and `testenv`/`offline` helpers.
- For details, see [Contributing & Code Standards](#1.3).

Sources: [AGENTS.md:1-30](), [docs/code-standards.md:1-10]()

---

