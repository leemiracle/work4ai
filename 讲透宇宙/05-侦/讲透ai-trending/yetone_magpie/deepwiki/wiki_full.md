# Page: Overview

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

# Page: Getting Started & Build

# Getting Started & Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES)
- [build/conpty/main.go](build/conpty/main.go)
- [build/darwin/AppIcon.icon/Assets/magpie.png](build/darwin/AppIcon.icon/Assets/magpie.png)
- [build/darwin/AppIcon.icon/icon.json](build/darwin/AppIcon.icon/icon.json)
- [build/darwin/Assets.car](build/darwin/Assets.car)
- [build/pkg-shards.sh](build/pkg-shards.sh)
- [build/race-shards.sh](build/race-shards.sh)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/conptypair/bundled_windows_test.go](internal/conptypair/bundled_windows_test.go)
- [internal/conptypair/embed_windows_amd64.go](internal/conptypair/embed_windows_amd64.go)
- [internal/conptypair/embed_windows_arm64.go](internal/conptypair/embed_windows_arm64.go)
- [internal/conptypair/pair.go](internal/conptypair/pair.go)
- [internal/conptypair/pair_test.go](internal/conptypair/pair_test.go)
- [internal/filememo/watch.go](internal/filememo/watch.go)
- [internal/filememo/watch_test.go](internal/filememo/watch_test.go)
- [internal/gateway/race_off_test.go](internal/gateway/race_off_test.go)
- [internal/gateway/race_on_test.go](internal/gateway/race_on_test.go)
- [internal/gateway/request_zstd_pool_test.go](internal/gateway/request_zstd_pool_test.go)
- [internal/gui/builtins.go](internal/gui/builtins.go)
- [internal/gui/builtins_test.go](internal/gui/builtins_test.go)
- [internal/gui/dev_off.go](internal/gui/dev_off.go)
- [internal/gui/dev_on.go](internal/gui/dev_on.go)
- [internal/gui/tests/builtins.test.cjs](internal/gui/tests/builtins.test.cjs)
- [internal/gui/tests/mcp-no-browser.test.cjs](internal/gui/tests/mcp-no-browser.test.cjs)
- [internal/gui/web_app_test.go](internal/gui/web_app_test.go)
- [internal/gui/web_compress_test.go](internal/gui/web_compress_test.go)
- [internal/library/mcp_browser.go](internal/library/mcp_browser.go)
- [internal/library/mcp_browser_test.go](internal/library/mcp_browser_test.go)
- [internal/middleware/points.go](internal/middleware/points.go)
- [internal/middleware/points_queue_test.go](internal/middleware/points_queue_test.go)
- [internal/otlp/otel.go](internal/otlp/otel.go)
- [internal/otlp/otel_proxy_test.go](internal/otlp/otel_proxy_test.go)
- [internal/otlp/otel_sessions.go](internal/otlp/otel_sessions.go)
- [internal/pluginrt/config.go](internal/pluginrt/config.go)
- [internal/pluginrt/config_test.go](internal/pluginrt/config_test.go)
- [internal/pluginrt/pluginrt.go](internal/pluginrt/pluginrt.go)
- [internal/redact/zhdict.txt](internal/redact/zhdict.txt)
- [internal/update/aside_test.go](internal/update/aside_test.go)
- [internal/update/install_blocked_windows_test.go](internal/update/install_blocked_windows_test.go)
- [internal/update/install_rollback_windows_test.go](internal/update/install_rollback_windows_test.go)
- [internal/update/install_windows_test.go](internal/update/install_windows_test.go)
- [internal/usage/log_change_darwin.go](internal/usage/log_change_darwin.go)
- [internal/usage/log_change_linux.go](internal/usage/log_change_linux.go)
- [internal/usage/log_change_other.go](internal/usage/log_change_other.go)
- [internal/usage/log_change_windows.go](internal/usage/log_change_windows.go)
- [internal/usage/log_change_windows_test.go](internal/usage/log_change_windows_test.go)
- [internal/usage/log_file.go](internal/usage/log_file.go)
- [internal/usage/log_file_test.go](internal/usage/log_file_test.go)
- [plugins/all/all.go](plugins/all/all.go)
- [plugins/groups/groups.go](plugins/groups/groups.go)
- [plugins/warmups/warmups.go](plugins/warmups/warmups.go)
- [site/public/docs/docker.html](site/public/docs/docker.html)
- [site/public/docs/ja/docker.html](site/public/docs/ja/docker.html)
- [site/public/docs/ja/remote.html](site/public/docs/ja/remote.html)
- [site/public/docs/remote.html](site/public/docs/remote.html)
- [site/public/docs/zh/docker.html](site/public/docs/zh/docker.html)
- [site/public/docs/zh/remote.html](site/public/docs/zh/remote.html)

</details>



## Purpose and Scope

This page details the build system, installation procedures, compilation flags, target assets, icon generation pipelines, Windows companion launcher mechanisms, build tags (`production`, `nogui`, `gtk3`, `dev`), and CI/CD automation pipelines (including test suites, race detection shards, and Docker image builds) for `magpie`. It bridges high-level build commands defined in the `Makefile` with underlying Go build tags, platform-specific resources (`build/darwin`, `build/windows`), and automation runners.

Sources: [`Makefile:1-138](), [`.github/workflows/test.yml:1-159](), [`internal/gui/dev_on.go:1-39](), [`Dockerfile]()

---

## Installation & Quick Build

`magpie` can be installed directly via Go toolchains or compiled locally using its `Makefile` targets [Makefile:35-67]().

To install the full production desktop-enabled binary into your `GOPATH`:
```bash
go install -tags "production" -trimpath -ldflags="-s -w" .
```[Makefile:65-67]()

To build a standalone terminal-only binary (`nogui` tag, no CGO dependency):
```bash
CGO_ENABLED=0 go build -tags nogui -trimpath -ldflags="-s -w" -o magpie .
```[Makefile:59-61]()

Sources: [`Makefile:35-67]()

---

## Makefile Targets & Build Tags

The project root contains a `Makefile` that orchestrates builds across multiple operating systems (`darwin`, `linux`, `windows`) and architectures (`amd64`, `arm64`) [Makefile:1-16](). 

### Build Tags and Conditional Compilation

The build process uses Go build tags to toggle between terminal-only, full desktop GUI, and development modes:
- `production`: Standard desktop build with platform webview bindings [Makefile:14-14]().
- `nogui`: Disables the Wails-based GUI (used for Termux, Android, and terminal-only releases), resulting in a lightweight CLI/TUI-only binary [Makefile:30-33]().
- `gtk3`: Appended on Linux distributions to target GTK 3 and WebKitGTK 4.1 for compatibility with older distributions [Makefile:26-28]().
- `packedassets`: Embeds frontend assets as a single packed archive (`internal/gui/assets.zip`) [Makefile:37-43]().
- `dev`: Enables live reloading of assets and development roles via `internal/gui/dev_on.go` [internal/gui/dev_on.go:1-3]().

### Core Makefile Targets

| Target | Command / Implementation | Description |
| :--- | :--- | :--- |
| `build` | `go build -tags "$(TAGS)" -trimpath -ldflags="$(LDFLAGS)" -o magpie .` | Builds the native desktop application [Makefile:56-58]() |
| `cli` | `CGO_ENABLED=0 go build -tags nogui -trimpath -ldflags="$(LDFLAGS)" -o magpie .` | Cross-compilable terminal-only binary [Makefile:59-61]() |
| `install` | `go install -tags "$(TAGS)" -trimpath -ldflags="$(LDFLAGS)" .` | Installs binary to `GOPATH/bin` [Makefile:65-67]() |
| `app` | Bundles binary, `.icns`, and `Assets.car` | Constructs the macOS `magpie.app` bundle (`LSUIElement`) [Makefile:81-91]() |
| `icons` | `go run build/icon/gen.go ...` | Regenerates application icons and tray assets [Makefile:92-117]() |
| `release-cli` | `go build -tags "nogui packedassets conptypair" ...` | Cross-compiles CLI binaries across target architectures [Makefile:123-129]() |

Title: Build Target Pipeline
```mermaid
graph TD
    UserInvocation["UserInvocation"] --> MakefileTarget{"MakefileTarget"}
    MakefileTarget -->|make build| GoBuildTagsProduction["go build -tags 'production gtk3' -o magpie . [Makefile:56-58]()"]
    MakefileTarget -->|make cli| GoBuildTagsNogui["go build -tags nogui -o magpie . [Makefile:59-61]()"]
    MakefileTarget -->|make app| PackageAppBundle["packageAppBundle [Makefile:81-91]()"]
    MakefileTarget -->|make release-cli| CompileReleaseCli["go build -tags 'nogui packedassets conptypair' [Makefile:123-129]()"]
    
    GoBuildTagsProduction --> MagpieBinary["magpieBinary"]
    GoBuildTagsNogui --> MagpieCliBinary["magpieCliBinary"]
    PackageAppBundle --> MagpieAppBundle["magpieAppBundle"]
    CompileReleaseCli --> DistCliBinaries["dist/magpie-cli-*"]
```
Sources: [`Makefile:1-138]()

---

## Build Assets, Icon Generation & Windows Companions

### Icon Generation Pipeline

The icon generation utility processes base vector assets via `build/icon/gen.go` to render multi-resolution PNG assets and platform-specific packaging bundles using `Makefile` targets [Makefile:92-117]().

Title: Icon Generation Pipeline
```mermaid
graph LR
    VectorAssets["VectorAssets"] -->|goRunGenGo [Makefile:93-102]()| RasterizeAssets["rasterizeAssets"]
    RasterizeAssets --> TrayIcon["internal/gui/tray.png [Makefile:93-93]()"]
    RasterizeAssets --> WinIcon["build/windows/icon-*.png [Makefile:97-99]()"]
    RasterizeAssets --> DarwinIconset["build/darwin/magpie.iconset [Makefile:103-107]()"]
    DarwinIconset -->|iconutil -c icns| MagpieIcnsBundle["build/darwin/magpie.icns [Makefile:108-108]()"]
    DarwinIconset -->|xcrun actool| AssetsCar["build/darwin/Assets.car [Makefile:112-116]()"]
```
Sources: [`Makefile:92-117]()

### Platform-Specific Resources and Launchers

- **macOS (`build/darwin/`)**: Contains `Info.plist`, `magpie.icns`, and compiled asset catalogs (`Assets.car`) used when packaging the menu bar application bundle (`magpie.app`) with `LSUIElement` enabled [Makefile:81-91]().
- **Windows (`build/windows/`)**: Driven by `winres.json`, which configures resource compilation (application icons, DPI awareness, per-monitor v2, and execution manifests) via `go-winres`. Additionally, companion runner logic ensures that terminal shells wait for execution completion without opening unwanted console windows [Makefile:131-137]().

Sources: [`Makefile:81-137](), [`internal/conptypair/pair.go:1-35]()

---

## CI Workflows & Test Pipelines

### Test Workflow (`test.yml`)

The GitHub Actions test workflow executes checks across Linux, macOS, and Windows matrix runners [`.github/workflows/test.yml:19-37]()`.

- **Go Vet & Test**: Runs `go vet` and `go test` with platform tags (`gtk3` on Linux) [`.github/workflows/test.yml:50-95]()].
- **Race Shards**: Executes race-detector tests across isolated gateway shards using `build/race-shards.sh` [`.github/workflows/test.yml:133-140]()].
- **Platform-Specific Native Tests**: Windows runners execute isolated native checks for MCP health, usage cache persistence, update installation rollback, session moves, and agent detection [`.github/workflows/test.yml:149-159]()].

Sources: [`.github/workflows/test.yml:1-159]()

---

# Page: Concepts: Agents, Providers, Gateway, Profiles

# Concepts: Agents, Providers, Gateway, Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/reference.md](docs/reference.md)
- [docs/subsystems/agent-wiring.md](docs/subsystems/agent-wiring.md)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/agents.go](internal/agent/agents.go)
- [internal/agent/applied.go](internal/agent/applied.go)
- [internal/agent/claude.go](internal/agent/claude.go)
- [internal/agent/codex.go](internal/agent/codex.go)
- [internal/agent/wsl.go](internal/agent/wsl.go)
- [internal/agent/wsl_more_test.go](internal/agent/wsl_more_test.go)
- [internal/agentenv/agentenv.go](internal/agentenv/agentenv.go)
- [internal/gui/tests/copilot-ghe.test.cjs](internal/gui/tests/copilot-ghe.test.cjs)
- [internal/provider/account.go](internal/provider/account.go)
- [internal/provider/codex_switch.go](internal/provider/codex_switch.go)
- [internal/provider/copilot_accounts.go](internal/provider/copilot_accounts.go)
- [internal/provider/copilot_entitlement_test.go](internal/provider/copilot_entitlement_test.go)
- [internal/provider/copilot_ghe.go](internal/provider/copilot_ghe.go)
- [internal/provider/copilot_signin.go](internal/provider/copilot_signin.go)
- [internal/provider/copilot_signin_test.go](internal/provider/copilot_signin_test.go)
- [internal/provider/copilot_usage_test.go](internal/provider/copilot_usage_test.go)
- [internal/provider/login_usage.go](internal/provider/login_usage.go)
- [internal/provider/logins.go](internal/provider/logins.go)
- [internal/provider/logins_on.go](internal/provider/logins_on.go)
- [internal/provider/quotas.go](internal/provider/quotas.go)
- [internal/provider/quotas_dedupe_test.go](internal/provider/quotas_dedupe_test.go)
- [internal/provider/side_logins.go](internal/provider/side_logins.go)
- [internal/provider/signin.go](internal/provider/signin.go)
- [internal/provider/subscription_usage.go](internal/provider/subscription_usage.go)
- [internal/provider/subscription_usage_test.go](internal/provider/subscription_usage_test.go)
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
This section details the core domain concepts of `magpie`: **Agents** (AI coding tools like Claude Code, Codex, and Gemini CLI) `[internal/agent/agent.go:127-150]`, **Providers** (upstream LLM vendors, local proxies, and subscription sign-ins) `[internal/provider/account.go:45-129]`, the **Gateway** (the local loopback HTTP proxy server translating protocols, handling fallbacks, and managing routing groups), and **Profiles** (named snapshots of agent configurations and routing states). It establishes how these core components interact and map to code entities before diving into subsystem implementations.

---

## 1. Domain Entity Relationships & Architecture

The core architecture connects external AI coding agents to upstream model providers through a local high-performance gateway server (`127.0.0.1:3425`). The domain model bridges natural language agent interfaces and underlying Go structs.

Title: "Domain Architecture and Code Entities"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace:Agents"
      Agent["AI Coding Agent\n[internal/agent/agent.go:127-150]()"]
    end

    subgraph "CodeEntitySpace:Gateway"
      Server["gateway Server\n[internal/agent/agents.go:31-38]()"]
      CallStruct["usage Known\n[internal/agent/agents.go:31-38]()"]
    end

    subgraph "CodeEntitySpace:Providers"
      Provider["Provider Model\n[internal/provider/account.go:45-129]()"]
      Group["Routing Group\n[internal/provider/subscription_usage.go:28-140]()"]
    end

    Agent -->|"HTTP /v1/*"| Server
    Server -->|"Tracks metrics"| CallStruct
    Server -->|"Resolves & Dispatches"| Provider
    Provider -->|"Bundled in"| Group
```
Sources: `[internal/agent/agent.go:127-150]()`, `[internal/agent/agents.go:31-38]()`, `[internal/provider/account.go:45-129]()`, `[internal/provider/subscription_usage.go:28-140]()`

---

## 2. Gateway (`internal/gateway`)

The gateway is a local HTTP proxy server designed to intercept, translate, and route AI agent requests. It listens by default on loopback address `127.0.0.1:3425` using a fixed bearer token (`magpie`) or per-agent tokens (`magpie-<agent>`) to satisfy strict agent client validations `[README.md:46-51]()`.

### Key Gateway Responsibilities and Multiplexing
*   **HTTP Surface & Routing**: Multiplexes endpoints including `/v1/chat/completions`, `/v1/responses`, `/v1/messages`, `/v1/models`, Gemini endpoints, Codex backends, and MCP bridges `[README.md:46-51]()`.
*   **Model Resolution**: Resolves asked models across Claude tier stand-ins, routing groups, auto stand-ins, and provider catalogs `[internal/agent/claude.go:26-39]()`.
*   **Candidates & Fallback Chains**: Evaluates keys or accounts per provider, fallback models, resting candidates, and weighted round-robin distribution policies `[internal/provider/account.go:131-170]()`.
*   **Affinity & Sinks**: Maintains conversation affinity with the key or account that last answered to preserve vendor prompt caches, routing rate-limited keys behind fallback sinks `[internal/provider/account.go:131-170]()`.

Sources: `[README.md:46-51]()`, `[internal/agent/claude.go:26-39]`, `[internal/provider/account.go:131-170]()`

---

## 3. Providers & Credentials (`internal/provider`)

A **Provider** defines a model vendor, protocol capabilities, API keys, headers, and fallback routes. Providers are stored in `providers.json` within magpie's configuration folder with atomic writes.

### Upstream Protocol Abstractions
Magpie abstracts upstream vendor variations into a strict set of wire protocols:
*   `provider.Chat`: OpenAI Chat Completions API.
*   `provider.Responses`: OpenAI Responses API.
*   `provider.Anthropic`: Anthropic Messages API.
*   `provider.Gemini`: Google Gemini API.

### Account, Sign-In, and Key Management
Providers bridge native agent sign-ins (such as GitHub Copilot, Codex, or Claude Pro/Max OAuth tokens) into the unified catalog `[internal/provider/account.go:45-129]()`. 

Title: "Provider and Protocol Resolution Space"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace:ConfigStore"
      Store["providers.json Configuration"]
    end

    subgraph "CodeEntitySpace:ProviderLogic"
      Available["Account Struct\n[internal/provider/account.go:45-129]()"]
      Live["Login Struct\n[internal/provider/logins.go:43-85]()"]
      Lists["QuotaWindow Struct\n[internal/provider/subscription_usage.go:28-140]()"]
    end

    Store -->|"Loaded by"| Available
    Available -->|"Manages"| Live
    Live -->|"Tracks limits in"| Lists
```
Sources: `[internal/provider/account.go:45-129]()`, `[internal/provider/logins.go:43-85]()`, `[internal/provider/subscription_usage.go:28-140]()`

---

## 4. Agents & Integration (`internal/agent`)

**Agents** represent CLI tools and desktop apps (e.g., Claude Code, Codex, OpenCode, Pi, Gemini CLI) `[internal/agent/agent.go:127-150]()`. Magpie detects these agents on the local filesystem and surgically rewrites their configuration files so they point to the local gateway URL (`http://127.0.0.1:3425`) instead of direct vendor endpoints `[docs/subsystems/agent-wiring.md:3-9]()`.

### Configuration Injection
Each agent adapter handles translation between its native config schema and magpie's model catalog:
*   **Codex**: Rewrites `config.toml` and manages app-server routes `[internal/agent/agents.go:104-161]()`.
*   **Claude Code**: Points `ANTHROPIC_BASE_URL` to the gateway and maps tier aliases (`opus`, `sonnet`, `haiku`) `[internal/agent/claude.go:26-39]()`.
*   **OpenCode & Others**: Manages model and small-model routing fields in JSON/JSONC/TOML configurations `[internal/agent/agent.go:127-150]()`.

Sources: `[docs/subsystems/agent-wiring.md:3-9]()`, `[internal/agent/agents.go:104-161]()`, `[internal/agent/claude.go:26-39]`, `[internal/agent/agent.go:127-150]()`

---

## 5. Profiles and System Data Flow

Profiles represent named snapshots of agent routing configurations (`magpie save <name>`, `magpie use <name>`) `[README.md:66-70]()`. When an agent submits a request to the gateway, the runtime evaluates target models, applies protocol translation, respects affinity and sink rules, and executes fallback chains if a primary vendor encounters rate limits or quota exhaustion `[docs/subsystems/agent-wiring.md:18-24]()`.

Title: "End-to-End Request Lifecycle and Data Flow"
```sequence
participant Agent as Agent CLI / GUI
participant Gateway as gateway Server [internal/agent/agents.go:31-38]
participant Router as Account Manager [internal/provider/account.go:45-129]
participant Upstream as Upstream Vendor API

Agent->>Gateway: HTTP Request (Bearer token="magpie")
Gateway->>Router: Resolve model slug & protocol
Router-->>Gateway: Target Provider & Credentials
Gateway->>Upstream: Forward / Translated API Payload
Upstream-->>Gateway: Stream / JSON Response
Gateway-->>Agent: Return response & record call metrics
```
Sources: `[README.md:46-51]()`, `[internal/agent/agents.go:31-38]`, `[internal/provider/account.go:45-129]()`

---

## Summary of Core Concepts

| Domain Concept | Code Package | Key Struct / Symbol | Primary Responsibility |
| :--- | :--- | :--- | :--- |
| **Gateway** | `internal/gateway` | `Server` `[internal/agent/agents.go:31-38]()` | Local HTTP loopback proxy, routing, and telemetry recording. |
| **Protocol** | `internal/provider` | `Protocol` `[internal/provider/account.go:131-148]()` | Standardizing wire schemas (`chat`, `responses`, `anthropic`, `gemini`). |
| **Provider** | `internal/provider` | `Account` `[internal/provider/account.go:45-129]()` | Vendor endpoint metadata, API keys, custom headers, and fallbacks. |
| **Agent** | `internal/agent` | `Agent` `[internal/agent/agent.go:127-150]()` | Detection and surgical configuration editing of AI coding tools. |

Sources: `[internal/agent/agents.go:31-38]`, `[internal/provider/account.go:45-148]`, `[internal/agent/agent.go:127-150]()`

---

# Page: Contributing & Code Standards

# Contributing & Code Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [LESSONS.md](LESSONS.md)
- [docs/code-standards.md](docs/code-standards.md)
- [docs/contributors.md](docs/contributors.md)
- [internal/agent/wsl_windows_test.go](internal/agent/wsl_windows_test.go)
- [internal/gateway/antigravity_cloak_test.go](internal/gateway/antigravity_cloak_test.go)
- [internal/gateway/antigravity_codex_test.go](internal/gateway/antigravity_codex_test.go)
- [internal/gateway/antigravity_rest_test.go](internal/gateway/antigravity_rest_test.go)
- [internal/gateway/gemini_empty_reply_test.go](internal/gateway/gemini_empty_reply_test.go)
- [internal/gui/tests/routing-ag-turned-away.test.cjs](internal/gui/tests/routing-ag-turned-away.test.cjs)
- [internal/provider/migrate_antigravity.go](internal/provider/migrate_antigravity.go)
- [internal/testenv/docsindex.go](internal/testenv/docsindex.go)
- [internal/testenv/docsindex_test.go](internal/testenv/docsindex_test.go)
- [internal/testenv/main_test.go](internal/testenv/main_test.go)
- [internal/testenv/testenv.go](internal/testenv/testenv.go)
- [internal/testenv/testenv_test.go](internal/testenv/testenv_test.go)
- [site/docs-index.mjs](site/docs-index.mjs)
- [site/llms-full.mjs](site/llms-full.mjs)
- [site/public/docs-search.js](site/public/docs-search.js)
- [site/public/docs.css](site/public/docs.css)
- [site/public/docs.js](site/public/docs.js)
- [site/public/docs/ja/subscriptions.html](site/public/docs/ja/subscriptions.html)
- [site/public/docs/subscriptions.html](site/public/docs/subscriptions.html)
- [site/public/docs/zh/subscriptions.html](site/public/docs/zh/subscriptions.html)
- [site/search-index.mjs](site/search-index.mjs)
- [site/search.browser.mjs](site/search.browser.mjs)
- [site/search.test.mjs](site/search.test.mjs)

</details>



## Purpose & Scope

This page outlines the engineering standards, contributor workflows, testing practices, and runtime isolation helpers used in the `yetone/magpie` codebase. Because magpie is maintained, reviewed, and extended via coding agents alongside human developers, explicit conventions govern subsystem design references, pull request reviews, code standards, historical failure lessons, test execution workflows, and environment sandboxing (`AGENTS.md:1-24` [AGENTS.md:1-24](), `docs/code-standards.md:1-16` [docs/code-standards.md:1-16]()).

Sources: `AGENTS.md:1-24`, `docs/code-standards.md:1-16`, `.github/workflows/test.yml:1-28`.

---

## Agent Conventions & Community Governance

Magpie relies on strict documentation and review guidelines for both human and agent contributors. Before modifying any documented subsystem, developers and agents must read its design reference under `docs/subsystems/README.md` and check `LESSONS.md` for known pitfalls (`AGENTS.md:1-24` [AGENTS.md:1-24]()).

### Community PR Governance
To prevent regressions and maintain security, community PRs are vetted through a rigorous screening process documented in `docs/contributors.md` [docs/contributors.md:1-25]():
* **Look for Harm First:** Any PR modifying `.github/` workflows, release scripts, Dockerfiles, adding unauthorized network egress/telemetry, or touching credential files outside its stated goal is blocked immediately (`docs/contributors.md:8-23` [docs/contributors.md:8-23]()).
* **Author Tracking:** Repeat submitters of low-value code or unauthorized re-additions of deprecated vendors are restricted or blocked (`docs/contributors.md:38-58` [docs/contributors.md:38-58]()).

### Built-In Subscriptions & Plugin Migration
Certain sensitive vendor subscriptions are deprecated in the core gateway and migrated to community plugins to comply with vendor terms (`AGENTS.md:25-31` [AGENTS.md:25-31]()). The authoritative mapping and movers are maintained in `internal/provider/migrate*.go` (`AGENTS.md:46-48` [AGENTS.md:46-48]()), such as `internal/provider/migrate_antigravity.go` [internal/provider/migrate_antigravity.go:1-70]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SubscriptionMigrationState"]
        B["CommunityPluginHost"]
    end
    subgraph "CodeEntitySpace"
        C["internal/provider/migrate_antigravity.go"]
        D["internal/plugin/host.js"]
        E["internal/provider/plugins.go"]
    end
    A --> C
    B --> D
    C --> E
```
*Figure 1: Association between migration domain concepts and plugin implementation files.*

Sources: `AGENTS.md:25-72`, `docs/contributors.md:8-58`, `internal/provider/migrate_antigravity.go:1-70`.

---

## Code Standards & Lessons Learned

Contributions must adhere to the rules defined in `docs/code-standards.md` (`docs/code-standards.md:1-16` [docs/code-standards.md:1-16]()). Key principles include:
1. **Isolated Changes:** A change must do only what its goal requires; refactors and features live in separate PRs (`docs/code-standards.md:10-12` [docs/code-standards.md:10-12]()).
2. **Whole-Path Consistency:** Tracing user input through callers, state mutations, and side effects (`docs/code-standards.md:13-14` [docs/code-standards.md:13-14]()).
3. **Sibling Sweeps:** Grepping for identical patterns across all agents, subcommands, and guards when fixing a bug (`docs/code-standards.md:15-16` [docs/code-standards.md:15-16]()).
4. **Mandatory Fail-Closed Read Checks:** A failed read, parse, or hash must be treated as `unknown` (never assumed empty or zero) (`docs/code-standards.md:17-17` [docs/code-standards.md:17-17]()).
5. **Preserving User Settings:** Magpie defaults must never override an explicit user-configured setting (`docs/code-standards.md:20-20` [docs/code-standards.md:20-20]()).
6. **Mandatory Test Coverage:** Every fix must include a failing test that passes when the fix is applied (`docs/code-standards.md:26-27` [docs/code-standards.md:26-27]()).

### Historical Lessons (`LESSONS.md`)
`LESSONS.md` catalogs recurring failure modes observed during daily code merges. Reviewers and agents must consult it to avoid repeating past mistakes:
* **Reproduce Exact Surface:** Reproduce the reporter's exact case, environment, and user surface (CLI, TUI, or GUI) before calling an issue fixed (`LESSONS.md:95-98` [LESSONS.md:95-98]()).
* **Literal Fixtures:** Build test fixtures from literal user bytes or failing samples, rather than synthesized mock data (`LESSONS.md:111-120` [LESSONS.md:111-120]()).

Sources: `docs/code-standards.md:1-31`, `LESSONS.md:1-122`.

---

## Test Layout & Execution Architecture

Magpie employs two distinct test frameworks: Go unit and integration tests for backend subsystems, and Node.js/Playwright CJS suites for the desktop GUI. CI pipelines run across matrix operating systems (`ubuntu-latest`, `macos-latest`, `windows-latest`) as defined in `.github/workflows/test.yml` (`.github/workflows/test.yml:1-28` [.github/workflows/test.yml:1-28]()).

### Go Testing and Process Isolation
Go tests across `internal/gateway`, `internal/provider`, and `internal/agent` isolate global state using package-level `TestMain` functions. For example, tests leverage `testenv.Run` and `testenv.Isolate` to sandbox file paths and prevent cross-test contamination (`internal/testenv/testenv.go:72-103` [internal/testenv/testenv.go:72-103]()). Under `-race`, gateway tests shard execution using `build/race-shards.sh` to prevent timeouts and handle heavy parallel stress. Platform-specific test filters ensure OS behaviors are explicitly exercised.

### GUI Playwright CJS Test Suites
Frontend components and views are tested using Node.js's native test runner combined with Playwright in `internal/gui/tests/*.test.cjs`. These suites mock backend HTTP APIs and exercise rendering, scrolling, and user interactions across Chromium and WebKit engines (`internal/gui/tests/routing-ag-turned-away.test.cjs:1-50` []()). Specialized test helpers implement precise scrolling and targeting mechanics to prevent auto-scroll interference during UI test automation.

Sources: `.github/workflows/test.yml:1-168`, `internal/testenv/testenv.go:1-191`, `internal/gui/tests/routing-ag-turned-away.test.cjs:1-50`.

---

## Testenv and Offline Helpers

To prevent tests from leaking state into a developer's real machine or hitting external network services, magpie provides robust environment isolation in `internal/testenv` (`internal/testenv/testenv.go:1-14` [internal/testenv/testenv.go:1-14]()):
* **`testenv.Isolate()`:** Redirects `HOME`, `USERPROFILE`, XDG config/cache/data directories, and Windows AppData folders into a new temporary sandbox directory (`internal/testenv/testenv.go:112-164` [internal/testenv/testenv.go:112-164]()).
* **Proxy Clearing:** `ClearProxy()` explicitly unsets environment proxy variables (`HTTPS_PROXY`, `HTTP_PROXY`, `ALL_PROXY`, `NO_PROXY`) so that `net/http` does not lock in host proxy configurations (`internal/testenv/testenv.go:47-62` [internal/testenv/testenv.go:47-62]()).
* **Agent Variable Stripping:** Unsets all coding agent environment variables (`agentenv.Vars`) so sandboxed tests never discover or alter live user agent installations (`internal/testenv/testenv.go:138-142` [internal/testenv/testenv.go:138-142]()).
* **Inert Stand-ins (`inertTools`):** Places failing stand-in binaries (such as system keychains, agent CLIs, and `wsl.exe`) on `PATH` ahead of real host binaries to intercept accidental external command execution (`internal/testenv/testenv.go:147-154` [internal/testenv/testenv.go:147-154](), `internal/testenv/testenv_test.go:75-96` [internal/testenv/testenv_test.go:75-96]()).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["EnvironmentIsolationSandbox"]
        B["AgentVariableClearing"]
    end
    subgraph "CodeEntitySpace"
        C["internal/testenv/testenv.go"]
        D["internal/testenv/testenv_test.go"]
    end
    A --> C
    B --> C
    C --> D
```
*Figure 2: Association between test isolation policies and the concrete `testenv` test suite implementation.*

Sources: `internal/testenv/testenv.go:1-192`, `internal/testenv/testenv_test.go:1-132`.

---

# Page: Gateway (Local Proxy)

# Gateway (Local Proxy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
- [internal/cli/providers_cli.go](internal/cli/providers_cli.go)
- [internal/cli/settings_parity_test.go](internal/cli/settings_parity_test.go)
- [internal/gateway/aistudio_thinking_test.go](internal/gateway/aistudio_thinking_test.go)
- [internal/gateway/anthropic.go](internal/gateway/anthropic.go)
- [internal/gateway/chat.go](internal/gateway/chat.go)
- [internal/gateway/codeassist.go](internal/gateway/codeassist.go)
- [internal/gateway/codeassist_names_test.go](internal/gateway/codeassist_names_test.go)
- [internal/gateway/codeassist_test.go](internal/gateway/codeassist_test.go)
- [internal/gateway/codex_backend.go](internal/gateway/codex_backend.go)
- [internal/gateway/codex_backend_test.go](internal/gateway/codex_backend_test.go)
- [internal/gateway/fallback.go](internal/gateway/fallback.go)
- [internal/gateway/gateway.go](internal/gateway/gateway.go)
- [internal/gateway/gateway_test.go](internal/gateway/gateway_test.go)
- [internal/gateway/gemini.go](internal/gateway/gemini.go)
- [internal/gateway/gemini_first_turn_test.go](internal/gateway/gemini_first_turn_test.go)
- [internal/gateway/gemini_model_last_test.go](internal/gateway/gemini_model_last_test.go)
- [internal/gateway/gemini_tools_test.go](internal/gateway/gemini_tools_test.go)
- [internal/gateway/gemini_view_image_test.go](internal/gateway/gemini_view_image_test.go)
- [internal/gateway/grok_relay_think_test.go](internal/gateway/grok_relay_think_test.go)
- [internal/gateway/group_test.go](internal/gateway/group_test.go)
- [internal/gateway/ir.go](internal/gateway/ir.go)
- [internal/gateway/minimax_think_test.go](internal/gateway/minimax_think_test.go)
- [internal/gateway/plain_schema_test.go](internal/gateway/plain_schema_test.go)
- [internal/gateway/prefill.go](internal/gateway/prefill.go)
- [internal/gateway/prefill_test.go](internal/gateway/prefill_test.go)
- [internal/gateway/responses.go](internal/gateway/responses.go)
- [internal/gateway/responses_allowed_tools_test.go](internal/gateway/responses_allowed_tools_test.go)
- [internal/gateway/routing.go](internal/gateway/routing.go)
- [internal/gateway/testdata/vertex_openai_thoughts.sse](internal/gateway/testdata/vertex_openai_thoughts.sse)
- [internal/gateway/think_code_test.go](internal/gateway/think_code_test.go)
- [internal/gateway/trace.go](internal/gateway/trace.go)
- [internal/gateway/translate_stream_test.go](internal/gateway/translate_stream_test.go)
- [internal/gateway/wire_effort_test.go](internal/gateway/wire_effort_test.go)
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
- [internal/provider/account_test.go](internal/provider/account_test.go)
- [internal/provider/group.go](internal/provider/group.go)
- [internal/provider/provider.go](internal/provider/provider.go)
- [internal/provider/routing.go](internal/provider/routing.go)
- [internal/settings/settings.go](internal/settings/settings.go)
- [internal/settingsapi/settingsapi.go](internal/settingsapi/settingsapi.go)

</details>



## Purpose and Scope

The Gateway is the core local proxy engine of Magpie, implemented as a lightweight HTTP server listening on loopback (default `127.0.0.1:3425`) [internal/gateway/gateway.go:41-49]. It intercepts requests from AI coding agents (such as Claude Code, Codex, Gemini CLI, Zed, VS Code, etc.), translates provider protocols on-the-fly, manages automatic fallback and resilience across multiple LLM backends, tracks call telemetry, and bridges proprietary subscription endpoints and vendor-native backends [docs/subsystems/gateway-routing.md:1-8].

This is a parent page providing a high-level architectural overview of the gateway. Detailed technical documentation for each subsystem is available in the child pages:
- [Request Routing & Lifecycle](#2.1) — Server struct, endpoints, model resolution, passthrough vs translate, Call telemetry, token counting, limits, redaction.
- [Protocol Translation](#2.2) — chat.go, responses.go, anthropic.go, gemini.go, ir.go, sse.go, sniff.go, chattidy, textcalls — schema translation and streaming.
- [Fallback & Resilience](#2.3) — Candidate selection, quota/rate-limit handling, affinity, rest/backoff, fallback chains and tests.
- [Claude Subscription Bridge](#2.4) — Serving Claude Pro/Max subscriptions via the gateway, Claude Code subprocess, MCP bridge, warmup, workdirs, claude_cloak.
- [Codex Backend & ChatGPT Bridge](#2.5) — /backend-api/codex handler, codexcat models.json, codex request signing/normalization, compaction, sealed subagent tasks, luna reserve.
- [Vendor-Native Backends](#2.6) — cursor.go, devin.go, kiro.go, qoder.go, zed.go, commandcode.go, codeassist/antigravity, bedrock, desktop.go — vendor-specific wire shims.
- [Media, Search & Extras](#2.7) — Image generation/edits (draw.go, imagemcp), video, embeddings, web search API, title links, image input handling.
- [LAN Sharing & Gateway Keys](#2.8) — lan.go, access control, caller/gateway keys with per-key quotas and model restrictions, web_cli sharing, daemon/service mode.

---

### Diagram: Gateway Architecture to Code Entities (Natural Language to Code Space)

```mermaid
graph TD
    Client["ClientAgentRequest"] -->|HTTP /v1/...| Handler["gateway.Server.Handler() internal/gateway/gateway.go"]
    Handler -->|Chat Completions| ChatRoute["gateway.Server.handle() internal/gateway/gateway.go"]
    Handler -->|Anthropic Messages| AnthropicRoute["gateway.Server.handle() internal/gateway/gateway.go"]
    Handler -->|Gemini GenerateContent| GeminiRoute["gateway.Server.gemini() internal/gateway/gateway.go"]
    Handler -->|Token Count| CountRoute["gateway.Server.countTokens() internal/gateway/gateway.go"]
    Handler -->|MCP Bridge| McpRoute["gateway.subscription.mcpCall() internal/gateway/gateway.go"]
    
    ChatRoute --> Telemetry["gateway.Server.record() internal/gateway/gateway.go"]
    AnthropicRoute --> Telemetry
    GeminiRoute --> Telemetry
```
Sources: [internal/gateway/gateway.go:1-182]()

---

## High-Level Architecture

The gateway is encapsulated by the `Server` struct [internal/gateway/gateway.go:79-88], which maintains an HTTP client configured with network proxy support, a sliding window of recent telemetry calls, and state caches for fallback and response-only model handling.

### Diagram: Gateway Subsystem Overview

```mermaid
graph TD
    ClientAgent["ClientAgent"] -->|HTTP Loopback| ServerMux["gateway.Server Mux"]
    ServerMux -->|"/v1/chat/completions"| Routing["Request Routing & Lifecycle"]
    ServerMux -->|"/v1/messages"| Translation["Protocol Translation"]
    ServerMux -->|"/v1beta/models"| Resilience["Fallback & Resilience"]
    Routing --> ClaudeBridge["Claude Subscription Bridge"]
```
Sources: [internal/gateway/gateway.go:27-100](), [docs/subsystems/gateway-routing.md:1-15]()

---

## 2.1 Request Routing & Lifecycle

The gateway exposes standard AI provider routes (`/v1/chat/completions`, `/v1/messages`, `/v1beta/models`) via an `http.ServeMux` [docs/subsystems/gateway-routing.md:3-6]. Incoming requests are parsed, mapped to internal Intermediate Representations (IR), routed to the appropriate provider based on model catalog resolution, and recorded into a circular ring buffer of `Route` objects for inspection by the desktop GUI and CLI [docs/subsystems/gateway-routing.md:14-26].

For detailed information on the `Server` struct, endpoint bindings, passthrough vs translation logic, call telemetry, token counting, and limits, see [Request Routing & Lifecycle](#2.1).

Sources: [internal/gateway/gateway.go:1-180](), [docs/subsystems/gateway-routing.md:14-26]()

---

## 2.2 Protocol Translation

Because different agents speak different native protocols (OpenAI Chat Completions, Anthropic Messages API, Gemini generateContent), the gateway converts incoming requests into a unified internal representation (`ir.go`) and translates them outward to whichever protocol the destination provider expects. This handles streaming via Server-Sent Events (`sse.go`), format sniffing (`sniff.go`), and schema conversion (`chat.go`, `responses.go`, `anthropic.go`, `gemini.go`, `chattidy`, `textcalls`) [docs/subsystems/gateway-routing.md:6-8].

For detailed information on schema translation, intermediate representations, and streaming protocol adapters, see [Protocol Translation](#2.2).

Sources: [docs/subsystems/gateway-routing.md:6-8]()

---

## 2.3 Fallback & Resilience

When a provider returns a rate limit, quota exhaustion, or server error, the gateway automatically intercepts the failure, evaluates candidate provider chains (`candidate`), and retries the request transparently using fallback credentials or alternate providers [internal/gateway/fallback.go:3-14]. It manages candidate selection, quota handling, affinity rules, rest/backoff intervals (`fallbackCooldown`), and fallback testing [docs/subsystems/gateway-routing.md:7-8].

For detailed information on candidate selection, rate-limit triggers, affinity, and fallback chains, see [Fallback & Resilience](#2.3).

Sources: [internal/gateway/fallback.go:3-36](), [docs/subsystems/gateway-routing.md:7-8]()

---

## 2.4 Claude Subscription Bridge

The gateway includes specialized bridging logic to serve Claude Pro/Max subscription sessions, manage the Claude Code subprocess, facilitate MCP bridge integration, handle warmup routines, working directories, and request cloaking (`claude_cloak`) directly through the local proxy layer [internal/gateway/gateway.go:86-101].

For detailed information on proxying subscription sessions, MCP bridging, and request cloaking, see [Claude Subscription Bridge](#2.4).

Sources: [internal/gateway/gateway.go:80-110]()

---

## 2.5 Codex Backend & ChatGPT Bridge

The gateway supports a specialized `/backend-api/codex` handler (`CodexPath`) along with `codexcat` model mapping, codex request signing and normalization, compaction tasks (`codexCompactPrompt`), sealed subagent task management, and luna reserve handling for ChatGPT backend integration [internal/gateway/codex_backend.go:28-60].

For detailed information on the Codex backend handler and ChatGPT integration, see [Codex Backend & ChatGPT Bridge](#2.5).

Sources: [internal/gateway/codex_backend.go:28-60]()

---

## 2.6 Vendor-Native Backends

Magpie hosts vendor-specific wire shims (`cursor.go`, `devin.go`, `kiro.go`, `qoder.go`, `zed.go`, `commandcode.go`, `codeassist/antigravity`, `bedrock`, `desktop.go`) to normalize disparate vendor proprietary APIs into standard gateway routing channels [docs/subsystems/gateway-routing.md:19].

### Diagram: Vendor-Native Wire Shims to Code Entities (Natural Language to Code Space)

```mermaid
graph TD
    CursorReq["CursorAgentRequest"] --> CursorShim["gateway.cursorShim internal/gateway/cursor.go"]
    DevinReq["DevinAgentRequest"] --> DevinShim["gateway.devinShim internal/gateway/devin.go"]
    KiroReq["KiroAgentRequest"] --> KiroShim["gateway.kiroShim internal/gateway/kiro.go"]
    ZedReq["ZedEditorRequest"] --> ZedShim["gateway.zedShim internal/gateway/zed.go"]
    
    CursorShim --> CoreGateway["gateway.Server.serve() internal/gateway/gateway.go"]
    DevinShim --> CoreGateway
    KiroShim --> CoreGateway
    ZedShim --> CoreGateway
```
Sources: [docs/subsystems/gateway-routing.md:1-31]()

For detailed information on vendor wire shims and adapters, see [Vendor-Native Backends](#2.6).

Sources: [docs/subsystems/gateway-routing.md:1-31]()

---

## 2.7 Media, Search & Extras

Beyond standard chat completions, the gateway processes image generation and edits (`draw.go`, `imagemcp`), video processing, embeddings generation, web search APIs (`AlphaSearchPath`), title links, and multi-modal image input handling [internal/gateway/codex_backend.go:80-84].

For detailed information on media handling, embeddings, and web search integration, see [Media, Search & Extras](#2.7).

Sources: [internal/gateway/codex_backend.go:80-84]()

---

## 2.8 LAN Sharing & Gateway Keys

The gateway supports local area network sharing (`lan.go`), access control, and named caller/gateway keys (`callerKey`) with per-key quotas, model restrictions, and `web_cli` sharing capabilities [docs/subsystems/gateway-routing.md:18].

For detailed information on LAN sharing, access control, and gateway keys with quotas, see [LAN Sharing & Gateway Keys](#2.8).

Sources: [docs/subsystems/gateway-routing.md:1-31]()

---

# Page: Request Routing & Lifecycle

# Request Routing & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-request-hooks.md](docs/subsystems/gateway-request-hooks.md)
- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
- [internal/cli/patience_cli_test.go](internal/cli/patience_cli_test.go)
- [internal/cli/providers_cli.go](internal/cli/providers_cli.go)
- [internal/cli/providers_max_images_cli_test.go](internal/cli/providers_max_images_cli_test.go)
- [internal/cli/settings_parity_test.go](internal/cli/settings_parity_test.go)
- [internal/gateway/cap_near.go](internal/gateway/cap_near.go)
- [internal/gateway/cap_near_test.go](internal/gateway/cap_near_test.go)
- [internal/gateway/cap_parallel_test.go](internal/gateway/cap_parallel_test.go)
- [internal/gateway/claude_made_first_test.go](internal/gateway/claude_made_first_test.go)
- [internal/gateway/codex_backend.go](internal/gateway/codex_backend.go)
- [internal/gateway/codex_backend_test.go](internal/gateway/codex_backend_test.go)
- [internal/gateway/concurrency.go](internal/gateway/concurrency.go)
- [internal/gateway/conversation_opening_test.go](internal/gateway/conversation_opening_test.go)
- [internal/gateway/conversations.go](internal/gateway/conversations.go)
- [internal/gateway/conversations_test.go](internal/gateway/conversations_test.go)
- [internal/gateway/effort_update.go](internal/gateway/effort_update.go)
- [internal/gateway/effort_update_test.go](internal/gateway/effort_update_test.go)
- [internal/gateway/empty_end_test.go](internal/gateway/empty_end_test.go)
- [internal/gateway/fallback.go](internal/gateway/fallback.go)
- [internal/gateway/fastjson.go](internal/gateway/fastjson.go)
- [internal/gateway/fastjson_memo_test.go](internal/gateway/fastjson_memo_test.go)
- [internal/gateway/fastjson_split_bench_test.go](internal/gateway/fastjson_split_bench_test.go)
- [internal/gateway/fastjson_test.go](internal/gateway/fastjson_test.go)
- [internal/gateway/foreign_carry_test.go](internal/gateway/foreign_carry_test.go)
- [internal/gateway/foreign_seal_test.go](internal/gateway/foreign_seal_test.go)
- [internal/gateway/frequency_limit_test.go](internal/gateway/frequency_limit_test.go)
- [internal/gateway/gateway.go](internal/gateway/gateway.go)
- [internal/gateway/held_headers_test.go](internal/gateway/held_headers_test.go)
- [internal/gateway/image_cap.go](internal/gateway/image_cap.go)
- [internal/gateway/image_cap_test.go](internal/gateway/image_cap_test.go)
- [internal/gateway/image_cap_user_test.go](internal/gateway/image_cap_user_test.go)
- [internal/gateway/marshal_body_test.go](internal/gateway/marshal_body_test.go)
- [internal/gateway/opencode_session.go](internal/gateway/opencode_session.go)
- [internal/gateway/passthrough_severed_test.go](internal/gateway/passthrough_severed_test.go)
- [internal/gateway/patience.go](internal/gateway/patience.go)
- [internal/gateway/patience_test.go](internal/gateway/patience_test.go)
- [internal/gateway/pi_concurrent_codex_test.go](internal/gateway/pi_concurrent_codex_test.go)
- [internal/gateway/prompt.go](internal/gateway/prompt.go)
- [internal/gateway/prompt_text.go](internal/gateway/prompt_text.go)
- [internal/gateway/prompt_text_test.go](internal/gateway/prompt_text_test.go)
- [internal/gateway/queue_keepalive_test.go](internal/gateway/queue_keepalive_test.go)
- [internal/gateway/queued_test.go](internal/gateway/queued_test.go)
- [internal/gateway/reasoning_carry.go](internal/gateway/reasoning_carry.go)
- [internal/gateway/reasoning_carry_test.go](internal/gateway/reasoning_carry_test.go)
- [internal/gateway/responses_enum.go](internal/gateway/responses_enum.go)
- [internal/gateway/responses_enum_test.go](internal/gateway/responses_enum_test.go)
- [internal/gateway/retry_test.go](internal/gateway/retry_test.go)
- [internal/gateway/routing.go](internal/gateway/routing.go)
- [internal/gateway/single_busy_test.go](internal/gateway/single_busy_test.go)
- [internal/gateway/testdata/grok_reasoning_then_call.sse](internal/gateway/testdata/grok_reasoning_then_call.sse)
- [internal/gateway/trace.go](internal/gateway/trace.go)
- [internal/gateway/unmasked_route_test.go](internal/gateway/unmasked_route_test.go)
- [internal/gateway/user_said_test.go](internal/gateway/user_said_test.go)
- [internal/gui/api.go](internal/gui/api.go)
- [internal/gui/assets/app.css](internal/gui/assets/app.css)
- [internal/gui/assets/app.js](internal/gui/assets/app.js)
- [internal/gui/assets/i18n.js](internal/gui/assets/i18n.js)
- [internal/gui/assets/index.html](internal/gui/assets/index.html)
- [internal/gui/assets/maximages.js](internal/gui/assets/maximages.js)
- [internal/gui/assets/plugins/routing/client.js](internal/gui/assets/plugins/routing/client.js)
- [internal/gui/assets/plugins/routing/i18n.js](internal/gui/assets/plugins/routing/i18n.js)
- [internal/gui/assets/plugins/routing/routing.css](internal/gui/assets/plugins/routing/routing.css)
- [internal/gui/assets/plugins/usage/client.js](internal/gui/assets/plugins/usage/client.js)
- [internal/gui/assets/plugins/usage/i18n.js](internal/gui/assets/plugins/usage/i18n.js)
- [internal/gui/assets/plugins/usage/page.js](internal/gui/assets/plugins/usage/page.js)
- [internal/gui/core_budget_test.go](internal/gui/core_budget_test.go)
- [internal/gui/groups.go](internal/gui/groups.go)
- [internal/gui/max_images_keep_test.go](internal/gui/max_images_keep_test.go)
- [internal/gui/provider_patience_test.go](internal/gui/provider_patience_test.go)
- [internal/gui/providers.go](internal/gui/providers.go)
- [internal/gui/settings_keep_test.go](internal/gui/settings_keep_test.go)
- [internal/gui/tests/README.md](internal/gui/tests/README.md)
- [internal/gui/tests/old-webkit.test.cjs](internal/gui/tests/old-webkit.test.cjs)
- [internal/gui/tests/routing-queued.test.cjs](internal/gui/tests/routing-queued.test.cjs)
- [internal/provider/claude_header_test.go](internal/provider/claude_header_test.go)
- [internal/provider/claude_usage_switched_test.go](internal/provider/claude_usage_switched_test.go)
- [internal/provider/concurrency.go](internal/provider/concurrency.go)
- [internal/provider/group.go](internal/provider/group.go)
- [internal/provider/provider.go](internal/provider/provider.go)
- [internal/provider/routing.go](internal/provider/routing.go)
- [internal/settings/settings.go](internal/settings/settings.go)
- [internal/settingsapi/settingsapi.go](internal/settingsapi/settingsapi.go)

</details>



This page details the local HTTP gateway architecture implemented in `internal/gateway`, covering the `Server` struct, multiplexed routing endpoints, model resolution, passthrough versus protocol translation mechanics, candidate planning, affinity, failure resilience, call telemetry, token counting, limits, concurrency/patience, and redaction hooks.

---

## 1. Gateway Server Architecture & Endpoints

The core gateway is managed by the `Server` struct, which wraps an HTTP client configured with network proxy support (`internal/netproxy`), an active subscription bridge, and a thread-safe circular buffer for recent request logs (`[internal/gateway/gateway.go:32-45]()`). 

The gateway listens by default on loopback address `127.0.0.1:3425` (`DefaultAddr`), configurable via the `MAGPIE_ADDR` environment variable (`[internal/gateway/gateway.go:48-50]()`). It accepts a bearer token (`magpie`) or an agent-specific token (`magpie-<agent>` via `TokenFor`) to satisfy AI coding agents requiring API tokens on loopback connections (`[internal/gateway/gateway.go:52-59]()`).

Incoming requests are classified by `agentOf(r)` which extracts the calling agent via request headers (`User-Agent` or token prefix) (`[internal/gateway/gateway.go:63-87]()`). The HTTP multiplexer routes requests across standard AI protocol endpoints, including OpenAI, Anthropic, Gemini, and Codex native surfaces (`[docs/subsystems/gateway-routing.md:3-5]`, `[internal/gateway/codex_backend.go:36-43]()`).

### Diagram: Natural Language Space to Code Entity Space: Multiplexing

```mermaid
graph TD
    Client["AI Coding Agent Client"] -->|HTTP POST| Handler["Server.Handler() [internal/gateway/gateway.go:150]"]
    Handler -->|"/v1/chat/completions"| ChatRoute["Server.handle(provider.Chat) [internal/gateway/gateway.go:156]"]
    Handler -->|"/v1/responses"| RespRoute["Server.handle(provider.Responses) [internal/gateway/gateway.go:158]"]
    Handler -->|"/v1/messages"| AnthRoute["Server.handle(provider.Anthropic) [internal/gateway/gateway.go:160]"]
    Handler -->|"/backend-api/codex"| CodexRoute["Server.codexBackend() [internal/gateway/codex_backend.go:69]"]
    Handler -->|"/v1/models"| ModelsRoute["Server.models() [internal/gateway/gateway.go:182]"]
```
Sources: `[internal/gateway/gateway.go:32-170]`, `[internal/gateway/codex_backend.go:36-69]`, `[docs/subsystems/gateway-routing.md:1-19]()`

---

## 2. Request Lifecycle & Model Resolution

When a request arrives, `handle(proto)` loads configuration wires via `withWires` / `wiresKey` (`[internal/gateway/gateway.go:171-175]()`), reads the request body, and resolves model stand-ins (`StandIn`) (`[internal/gateway/gateway.go:127-129]()`).

Model resolution maps agent-requested identifiers to concrete provider models or routing groups (`provider.OwnRoute`) (`[internal/gateway/gateway.go:144-156]()`). Conversation affinity ensures requests stick to the key or account that last answered them, governed by modes (`auto`, `session`, `turn`, `off`, `strict`) (`[internal/provider/group.go:25-61]`, `[internal/gateway/affinity.go:87-103]()`).

Sources: `[internal/gateway/gateway.go:127-175]`, `[internal/gateway/affinity.go:87-103]`, `[internal/provider/group.go:25-61]`, `[docs/subsystems/gateway-routing.md:1-38]()`

---

## 3. Passthrough vs. Translation & Backends

The gateway executes either direct passthrough or dynamic schema translation depending on protocol alignment:

1. **Passthrough**: Forwarded directly when the client protocol matches the upstream provider's native protocol. Authentication headers are injected using provider metadata.
2. **Translation**: Handled via protocol adapters (`chat.go`, `responses.go`, `anthropic.go`, `gemini.go`). Payloads are translated between Chat Completions, Responses, and Anthropic Messages APIs while maintaining cache breakpoints and web-search query parameters (`[docs/subsystems/gateway-routing.md:25]()`).
3. **Codex Backend**: Special handling at `CodexPath` (`/backend-api/codex`) manages ChatGPT sign-ins, native token streaming, and subagent session compaction (`[internal/gateway/codex_backend.go:36-79]()`).

Sources: `[docs/subsystems/gateway-routing.md:25-38]`, `[internal/gateway/codex_backend.go:36-79]()`

---

## 4. Resilience, Candidates & Fallbacks

When an upstream candidate fails before sending response bytes, the gateway traverses a fallback chain:

### Diagram: Natural Language Space to Code Entity Space: Candidate Planning & Fallback

```mermaid
graph TD
    IncomingReq["Agent Request"] --> PerKeyFn["perKey(p, model, from) [internal/gateway/fallback.go:38]"]
    PerKeyFn --> CandidateStruct["candidate struct [internal/gateway/fallback.go:51]"]
    CandidateStruct --> AttemptCall["attempt(candidate) [internal/gateway/fallback.go:38]"]
    AttemptCall -->|Success| RecordSuccess["servedCandidate(c, tokens) [internal/gateway/routing.go:84]"]
    AttemptCall -->|Failure 403/429| CheckAlike["forbiddenAlike(seen, c) [internal/gateway/routing.go:175]"]
    CheckAlike -->|Matched Alike| UnforbidAction["unforbid(f) [internal/gateway/routing.go:131]"]
    CheckAlike -->|Independent Failure| ApplyCooldown["fallbackCooldown (1m) [internal/gateway/fallback.go:43]"]
    ApplyCooldown --> AttemptCall
```
Sources: `[internal/gateway/fallback.go:43-103]`, `[internal/gateway/routing.go:41-175]()`

- **Candidates & Keys**: `candidate` structs represent individual keys or accounts ordered by preference (`[internal/gateway/fallback.go:51-103]()`).
- **Cool-downs & Rests**: Failed providers or exhausted keys enter a cool-down period (`fallbackCooldown` of 1 minute or dynamic durations parsed from headers) (`[internal/gateway/fallback.go:43]`, `[internal/gateway/routing.go:1-13]()`).
- **Sinks**: When `Sink` is enabled on a group or provider, keys experiencing rate-limit errors while retaining quota are moved behind un-limited candidates (`[internal/provider/routing.go:99-106]()`).
- **Key Allowances**: Sub2api keys and plan-backed credentials track usage windows via spend/cap holds (`capHold`, `spendHold`) to dynamically adjust routing weights (`[internal/gateway/fallback.go:105-147]()`).

Sources: `[internal/gateway/fallback.go:43-147]`, `[internal/gateway/routing.go:1-175]`, `[internal/provider/routing.go:99-106]()`

---

## 5. Call Telemetry, Token Counting, Limits & Concurrency/Patience

The gateway protects user privacy, enforces concurrency controls, counts tokens, and records call execution metrics:

- **Redaction**: Package `internal/redact` scans payloads to replace sensitive API keys and PII with deterministic placeholders, ensuring prompt caching stability across turns (`[internal/redact/redact.go:1-50]()`).
- **Concurrency & Patience**: Upstream request concurrency is bounded per provider (`[internal/gateway/concurrency.go:1-40]()`), while patience queues queue excessive requests up to a configurable timeout before returning HTTP 429 (`[internal/gateway/patience.go:1-50]()`).
- **Token Counting**: Incoming and outgoing text streams are tokenized and metered to update usage ledgers (`[internal/usage/ledger.go:1-60]()`).
- **Call Telemetry**: The `Server` maintains a thread-safe ring buffer (`traceKeep = 60`) recording `Route` execution traces (`[internal/gateway/trace.go:31-45]()`). Each `Route` tracks execution duration, token counts (`Usage`), time-to-first-token, and resolved upstream metadata (`[internal/gateway/trace.go:48-125]()`).

Sources: `[internal/gateway/trace.go:31-125]`, `[internal/gateway/concurrency.go:1-40]`, `[internal/gateway/patience.go:1-50]`, `[internal/redact/redact.go:1-50]`, `[internal/usage/ledger.go:1-60]()`

---

# Page: Protocol Translation

# Protocol Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gateway/aistudio_thinking_test.go](internal/gateway/aistudio_thinking_test.go)
- [internal/gateway/anthropic.go](internal/gateway/anthropic.go)
- [internal/gateway/chat.go](internal/gateway/chat.go)
- [internal/gateway/chat_tool_reasoning_test.go](internal/gateway/chat_tool_reasoning_test.go)
- [internal/gateway/chattidy.go](internal/gateway/chattidy.go)
- [internal/gateway/chattidy_finish_test.go](internal/gateway/chattidy_finish_test.go)
- [internal/gateway/chattidy_test.go](internal/gateway/chattidy_test.go)
- [internal/gateway/codeassist.go](internal/gateway/codeassist.go)
- [internal/gateway/codeassist_names_test.go](internal/gateway/codeassist_names_test.go)
- [internal/gateway/codeassist_test.go](internal/gateway/codeassist_test.go)
- [internal/gateway/deepseek_anthropic_thinking_test.go](internal/gateway/deepseek_anthropic_thinking_test.go)
- [internal/gateway/deepseek_step_lead_test.go](internal/gateway/deepseek_step_lead_test.go)
- [internal/gateway/desktop_probe_test.go](internal/gateway/desktop_probe_test.go)
- [internal/gateway/gateway_test.go](internal/gateway/gateway_test.go)
- [internal/gateway/gemini.go](internal/gateway/gemini.go)
- [internal/gateway/gemini_compat_cut_test.go](internal/gateway/gemini_compat_cut_test.go)
- [internal/gateway/gemini_first_turn_test.go](internal/gateway/gemini_first_turn_test.go)
- [internal/gateway/gemini_model_last_test.go](internal/gateway/gemini_model_last_test.go)
- [internal/gateway/gemini_tools_test.go](internal/gateway/gemini_tools_test.go)
- [internal/gateway/gemini_view_image_test.go](internal/gateway/gemini_view_image_test.go)
- [internal/gateway/grok_relay_think_test.go](internal/gateway/grok_relay_think_test.go)
- [internal/gateway/group_test.go](internal/gateway/group_test.go)
- [internal/gateway/ir.go](internal/gateway/ir.go)
- [internal/gateway/minimax_think_test.go](internal/gateway/minimax_think_test.go)
- [internal/gateway/mistral_cache_key_test.go](internal/gateway/mistral_cache_key_test.go)
- [internal/gateway/mistral_extra_fields_test.go](internal/gateway/mistral_extra_fields_test.go)
- [internal/gateway/ollama.go](internal/gateway/ollama.go)
- [internal/gateway/ollama_chat.go](internal/gateway/ollama_chat.go)
- [internal/gateway/ollama_chat_test.go](internal/gateway/ollama_chat_test.go)
- [internal/gateway/ollama_test.go](internal/gateway/ollama_test.go)
- [internal/gateway/plain_schema_test.go](internal/gateway/plain_schema_test.go)
- [internal/gateway/prefill.go](internal/gateway/prefill.go)
- [internal/gateway/prefill_test.go](internal/gateway/prefill_test.go)
- [internal/gateway/reasoning_passthrough_test.go](internal/gateway/reasoning_passthrough_test.go)
- [internal/gateway/responses.go](internal/gateway/responses.go)
- [internal/gateway/responses_allowed_tools_test.go](internal/gateway/responses_allowed_tools_test.go)
- [internal/gateway/testdata/vertex_openai_thoughts.sse](internal/gateway/testdata/vertex_openai_thoughts.sse)
- [internal/gateway/think_code_test.go](internal/gateway/think_code_test.go)
- [internal/gateway/thinking_needed.go](internal/gateway/thinking_needed.go)
- [internal/gateway/translate_stream_test.go](internal/gateway/translate_stream_test.go)
- [internal/gateway/usage_cache_agent_test.go](internal/gateway/usage_cache_agent_test.go)
- [internal/gateway/usage_cache_test.go](internal/gateway/usage_cache_test.go)
- [internal/gateway/wire_effort_test.go](internal/gateway/wire_effort_test.go)
- [internal/gui/tests/ledger-cache-tokens.test.cjs](internal/gui/tests/ledger-cache-tokens.test.cjs)
- [internal/gui/titlebar_start_test.go](internal/gui/titlebar_start_test.go)
- [internal/provider/account_test.go](internal/provider/account_test.go)
- [internal/usage/cache_fields_test.go](internal/usage/cache_fields_test.go)

</details>



## Purpose and Scope

The protocol translation subsystem of `magpie` acts as a universal adapter between diverse AI coding agent wire protocols and upstream LLM providers (`[internal/gateway/ir.go:1-6]()`). Because different clients (such as Codex, Claude CLI, Gemini CLI, and OpenAI-compatible tools) speak different APIs, the gateway parses incoming requests into a unified Intermediate Representation (IR), routes them according to user configuration, and reconstructs them into the native schema expected by the target provider. This page details the schema definitions, parsers, outgoing payload builders, streaming infrastructure, text call recovery, chat tidying, shape adaptation, and token usage sniffers located in `internal/gateway/`.

Sources: `[internal/gateway/ir.go:1-6]()`

---

## 1. Intermediate Representation (IR) Architecture

The core abstraction for protocol translation is the Intermediate Representation defined in `[internal/gateway/ir.go:17-188]()`. Regardless of whether an incoming request arrives via OpenAI Chat Completions (`/v1/chat/completions`), OpenAI Responses (`/v1/responses`), Anthropic Messages (`/v1/messages`), or Google Gemini (`/v1beta/models/...`), it is normalized into a standard `Request` struct.

Title: IR Normalization Data Flow
```mermaid
graph TD
    ClientRequest["ClientRequest"] --> ParseFunc["parseChat / parseResponses / parseAnthropic / parseGemini"]
    ParseFunc --> IRStruct["gateway.Request"]
    IRStruct --> BuilderFunc["buildChat / buildResponses / buildAnthropic"]
    BuilderFunc --> UpstreamReq["UpstreamProviderRequest"]

    subgraph CodeEntitySpace
        ParseFunc
        IRStruct
        BuilderFunc
    end
```

Sources: `[internal/gateway/ir.go:1-188]()`

### Key IR Structures
- **`Kind` & `Part`**: `[internal/gateway/ir.go:21-70]()` define message content blocks (`Text`, `Image`, `File`, `ToolCall`, `ToolResult`, `Thinking`, `Search`). It also preserves upstream-sealed reasoning (`Sealed`, `SealedBy`) like Anthropic's `redacted_thinking` (`[internal/gateway/ir.go:59-90]()`).
- **`Message`**: `[internal/gateway/ir.go:135-139]()` represents a single turn with a role (`user` or `assistant`) and a slice of `Part` items. `joinSplitCalls` (`[internal/gateway/ir.go:148-158]()`) merges consecutive assistant messages when parallel tool calls are split across turns.
- **`Request`**: `[internal/gateway/ir.go:183-188]()` encapsulates model selection, system instructions, message list, tools, choice constraints, temperature, top-p, streaming flags, and thinking/effort parameters.

Sources: `[internal/gateway/ir.go:21-188]()`

---

## 2. Incoming Schema Parsers

Incoming HTTP requests are intercepted by the gateway routes and directed to protocol-specific parser functions that unpack wire payloads into `gateway.Request` instances.

### OpenAI Chat Completions (`chat.go`)
`parseChat` (`[internal/gateway/chat.go:112-112]()`) calls `readChat` (`[internal/gateway/chat.go:119-174]()`) to process standard OpenAI chat bodies, extracting `messages`, `tools`, `tool_choice`, `temperature`, and reasoning parameters (`reasoning_effort` or `reasoning_content`).

### OpenAI Responses API (`responses.go`)
`parseResponses` handles the newer Responses schema, mapping instructions, complex items, message turns, reasoning summaries, and function calls into unified `Part` items (`[internal/gateway/responses.go:1-55]()`).

### Anthropic Messages (`anthropic.go`)
`parseAnthropic` (`[internal/gateway/anthropic.go:139-141]()`) uses `readAnthropic` (`[internal/gateway/anthropic.go:150-152]()`) to decode Anthropic request structures, including block-based content arrays (`text`, `image`, `tool_use`, `tool_result`, `thinking`, `redacted_thinking`) and output configuration structures (`[internal/gateway/anthropic.go:24-51](), [internal/gateway/anthropic.go:95-137]()`).

### Google Gemini API (`gemini.go`)
`parseGemini` translates Google's `contents`, `systemInstruction`, `generationConfig` (including `thinkingConfig` and `responseSchema`), and `tools` structures into the shared IR (`[internal/gateway/gemini.go:23-95]()`).

Title: Multi-Protocol Parsing Bridge
```mermaid
graph TD
    OpenAIChat["OpenAI Chat API"] -->|Parse| ParseChat["gateway.parseChat"]
    OpenAIResp["OpenAI Responses API"] -->|Parse| ParseResponses["gateway.parseResponses"]
    AnthropicMsg["Anthropic Messages API"] -->|Parse| ParseAnthropic["gateway.parseAnthropic"]
    GeminiAPI["Gemini GenerateContent"] -->|Parse| ParseGemini["gateway.parseGemini"]
    
    ParseChat --> IRRequest["gateway.Request"]
    ParseResponses --> IRRequest
    ParseAnthropic --> IRRequest
    ParseGemini --> IRRequest

    subgraph CodeEntitySpace
        ParseChat
        ParseResponses
        ParseAnthropic
        ParseGemini
        IRRequest
    end
```

Sources: `[internal/gateway/chat.go:112-174](), [internal/gateway/responses.go:1-55](), [internal/gateway/anthropic.go:24-141](), [internal/gateway/gemini.go:23-95]()`

---

## 3. Outgoing Payload Builders & Translation Data Flow

Once an IR `Request` is generated, the gateway selects an appropriate upstream provider and translates the IR back into the target API's wire format using dedicated builder functions (`buildChat`, `buildResponses`, `buildAnthropic`, `buildGemini`, `buildCodeAssist`).

Title: Natural Language Space to Code Entity Space Translation Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        CodingAgent["AI Coding Agent Client"]
    end

    subgraph CodeEntitySpace
        CodingAgent -->|HTTP POST| GatewayServer["gateway.Server"]
        GatewayServer --> Router["Endpoint Router"]
        Router --> ParseIR["gateway.parseChat"]
        ParseIR --> RequestIR["gateway.Request"]
        RequestIR --> UpstreamSelect["Upstream Selection & Fallback"]
        UpstreamSelect --> BuildPayload["gateway.buildAnthropic"]
        BuildPayload --> Dispatcher["HTTP Dispatcher"]
    end

    Dispatcher --> UpstreamLLM["Anthropic / OpenAI / Gemini Upstream"]
```

Sources: `[internal/gateway/chat.go:112-174](), [internal/gateway/responses.go:1-55](), [internal/gateway/anthropic.go:95-137](), [internal/gateway/gemini.go:135-147]()`

---

## 4. Streaming, Server-Sent Events, Chat Tidying, Text Calls, Shape Adaptation, and Token Sniffing

Real-time response streaming requires bidirectional translation of Server-Sent Events (SSE), stream sanitization, text-embedded tool call recovery, provider shape adjustments, and token usage accumulation.

Title: Natural Language Space to Code Entity Space Streaming Pipeline
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        SSEStreamUpstream["Upstream SSE Stream Data"]
    end

    subgraph CodeEntitySpace
        SSEStreamUpstream --> SSEParser["gateway.readSSE"]
        SSEParser --> ChatTidyProcessor["gateway.chatTidy"]
        ChatTidyProcessor --> UsageSniffer["gateway.usageSniffer"]
        UsageSniffer --> ClientResponse["gateway.Server Response Writer"]
    end

    ClientResponse --> AIClientAgent["AI Client Agent"]
```

Sources: `[internal/gateway/chattidy.go:97-136](), [internal/gateway/gateway_test.go:125-135]()`

### Server-Sent Events (`sse.go`) and Chat Tidying (`chattidy.go`)
- **`readSSE`**: Parses incoming SSE streams line by line, handling events and multi-line data payloads (`[internal/gateway/gateway_test.go:125-135]()`).
- **`chatTidy`**: (`[internal/gateway/chattidy.go:97-136]()`) mends Chat Completions streams relayed as-is. It strips empty `reasoning_content` fields, normalizes empty `finish_reason` strings to `null`, drops redundant empty tool name fragments, and removes spurious empty `tool_calls: []` arrays that can cause clients like Qoder or the AI SDK to misinterpret block structures (`[internal/gateway/chattidy.go:11-50]()`).

### Text Call Recovery and Prefill (`prefill.go`)
Models deep into long conversations occasionally write tool calls directly into their text output using XML-like tags rather than structured tool call fields. Prefill mechanisms (`[internal/gateway/prefill.go]`) initialize assistant responses to steer generation formats.

### Shape Adaptation
Upstream providers often reject novel feature extensions (such as adaptive thinking display modes, turn-level output configuration, safeguards, or deferred tools). Refusal detection automatically strips unsupported parameters on subsequent retries.

### Token Usage Sniffing (`sniff.go`)
When requests are passed through untouched or streamed directly, **`usageSniffer`** inspects chunked event data or raw JSON bodies to extract token consumption metrics (`input_tokens`, `output_tokens`, cache read/write, and reasoning tokens) without disrupting the data flow.

Sources: `[internal/gateway/chattidy.go:97-136](), [internal/gateway/gateway_test.go:125-135]()`

---

# Page: Fallback & Resilience

# Fallback & Resilience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
- [internal/agent/dsh_rounds_test.go](internal/agent/dsh_rounds_test.go)
- [internal/cli/providers_cli.go](internal/cli/providers_cli.go)
- [internal/cli/settings_parity_test.go](internal/cli/settings_parity_test.go)
- [internal/gateway/affinity.go](internal/gateway/affinity.go)
- [internal/gateway/codex_backend.go](internal/gateway/codex_backend.go)
- [internal/gateway/codex_backend_test.go](internal/gateway/codex_backend_test.go)
- [internal/gateway/fallback.go](internal/gateway/fallback.go)
- [internal/gateway/gateway.go](internal/gateway/gateway.go)
- [internal/gateway/groups_off_test.go](internal/gateway/groups_off_test.go)
- [internal/gateway/request_builds_once_test.go](internal/gateway/request_builds_once_test.go)
- [internal/gateway/routing.go](internal/gateway/routing.go)
- [internal/gateway/signin_hooks.go](internal/gateway/signin_hooks.go)
- [internal/gateway/signin_hooks_test.go](internal/gateway/signin_hooks_test.go)
- [internal/gateway/trace.go](internal/gateway/trace.go)
- [internal/gateway/vision_signin_test.go](internal/gateway/vision_signin_test.go)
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
- [internal/gui/signin_alert.go](internal/gui/signin_alert.go)
- [internal/gui/signin_alert_notify_test.go](internal/gui/signin_alert_notify_test.go)
- [internal/gui/tests/README.md](internal/gui/tests/README.md)
- [internal/gui/tests/old-webkit.test.cjs](internal/gui/tests/old-webkit.test.cjs)
- [internal/plugin/auth_parsed_once_test.go](internal/plugin/auth_parsed_once_test.go)
- [internal/plugin/gateway_signin_test.go](internal/plugin/gateway_signin_test.go)
- [internal/provider/group.go](internal/provider/group.go)
- [internal/provider/group_serve.go](internal/provider/group_serve.go)
- [internal/provider/group_serve_test.go](internal/provider/group_serve_test.go)
- [internal/provider/hold.go](internal/provider/hold.go)
- [internal/provider/hold_test.go](internal/provider/hold_test.go)
- [internal/provider/provider.go](internal/provider/provider.go)
- [internal/provider/routing.go](internal/provider/routing.go)
- [internal/provider/signin_alert.go](internal/provider/signin_alert.go)
- [internal/provider/signin_alert_test.go](internal/provider/signin_alert_test.go)
- [internal/provider/stale_sweep_test.go](internal/provider/stale_sweep_test.go)
- [internal/settings/accounts.go](internal/settings/accounts.go)
- [internal/settings/accounts_parsed_once_test.go](internal/settings/accounts_parsed_once_test.go)
- [internal/settings/settings.go](internal/settings/settings.go)
- [internal/settingsapi/settingsapi.go](internal/settingsapi/settingsapi.go)
- [plugins/groups/groups_test.go](plugins/groups/groups_test.go)

</details>



## Purpose and Scope

This page documents the fallback, candidate selection, rate-limit/quota handling, conversation affinity, rest/backoff management, and atomic error suppression subsystem implemented in `internal/gateway/fallback.go` [internal/gateway/fallback.go:1-178](), `internal/gateway/routing.go` [internal/gateway/routing.go:1-152](), `internal/gateway/affinity.go` [internal/gateway/affinity.go:1-100](), and `internal/gateway/patience.go` [internal/gateway/patience.go:1-179](). The gateway provides automatic failover when primary AI coding plan providers encounter rate limits, out-of-quota errors, or service outages. It coordinates multi-key rotation, subscription account takeovers, protocol-aware key selection, cooldown tracking, and atomic error suppression to ensure agents receive clean, uninterrupted responses.

Sources: [internal/gateway/fallback.go:1-178](), [internal/gateway/routing.go:1-152](), [internal/gateway/affinity.go:1-100](), [internal/gateway/patience.go:1-179]()

---

## Candidate Selection & Key Fitting

When a request targets a specific provider and model, the gateway expands the target into an ordered slice of execution candidates using `perKey()` [internal/gateway/fallback.go:146-150]() and `perKeyOf()` [internal/gateway/fallback.go:157-161](). A provider with multiple active API keys or logged-in accounts expands into multiple candidates, ordered by rank [internal/gateway/fallback.go:38-51]() and protocol suitability [internal/gateway/fallback.go:145-146]().

Diagram showing candidate selection entity mapping:
```mermaid
graph TD
    subgraph "NaturalLanguageSpace_to_CodeEntitySpace"
      IncomingAgentRequest["IncomingAgentRequest"] --> ServerServe["gateway.(*Server).serve"]
      ServerServe --> PerKey["gateway.perKey"]
      PerKey --> ProviderAlsoOn["provider.Provider.AlsoOn"]
      PerKey --> PerKeyOf["gateway.perKeyOf"]
      PerKeyOf --> CandidateStruct["gateway.candidate"]
      CandidateStruct --> ProviderKeys["provider.Provider.Keys"]
    end
```
*Sources: [internal/gateway/fallback.go:38-161]*

The function `perKeyBarred()` filters accounts or keys set by the user not to serve a specific model (`provider.AccountModels`) [internal/gateway/fallback.go:165-172](). Keys made for a specific protocol are prioritized so that protocol translation is minimized.

Sources: [internal/gateway/fallback.go:138-178]()

---

## Fallback Chains, Rest & Backoff Management

The gateway builds a complete candidate list by combining the primary provider's keys/accounts with its configured fallback chain. Providers or specific keys that fail are placed into a cooldown state managed by `restingUntil` [internal/gateway/routing.go:84-88]() and `fallbackCooldown` [internal/gateway/fallback.go:36]().

Diagram showing execution and cooldown state machine:
```mermaid
graph TD
    subgraph "ExecutionAndCooldownStateMachine"
      ServerCandidates["gateway.(*Server).candidates"] --> GatewayResting["gateway.resting"]
      GatewayResting -- "InCooldown" --> SkipBack["SkipToBackOfLine"]
      GatewayResting -- "Ready" --> GatewayAttempt["gateway.attempt"]
      GatewayAttempt -- "QuotaOrRateLimitError" --> GatewayFailure["gateway.failure"]
      GatewayFailure --> RestingUntilStore["gateway.restingUntil.Store"]
      RestingUntilStore --> WaitCooldown["WaitCooldownPeriod"]
    end
```
*Sources: [internal/gateway/fallback.go:36](), [internal/gateway/routing.go:84-123]*

Depending on why a candidate failed, different rest durations are applied:
- `creditRest` (30 minutes) when out of credit [internal/gateway/routing.go:92]().
- `quotaRest` (15 minutes) when out of quota with no reset time specified [internal/gateway/routing.go:93]().
- Rate limits use vendor-specified retry intervals or default backoff schedules, up to `longestRateRest` (30 minutes) [internal/gateway/routing.go:103]().
- Successful answers invoke `servedCandidate()` to clear the rest state [internal/gateway/routing.go:69-79]().

Sources: [internal/gateway/fallback.go:36](), [internal/gateway/routing.go:55-123]()

---

## Quota, Rate-Limit & Error Classification

The gateway inspects upstream error codes and payloads to classify failures accurately using regular expressions defined in `internal/gateway/routing.go`:
- `creditWords`: Detects insufficient balance or billing issues (`insufficient balance`, `billing`, `arrears`, `余额`, `欠费`) [internal/gateway/routing.go:127]().
- `brokeWords`: Detects pay-as-you-go or coding plan depletion (`1113 余额不足或无可用资源包`) [internal/gateway/routing.go:133]().
- `usedUpWords`: Detects exhausted plan usage limits (`quota`, `usage limit`, `limit reached`, `额度`, `套餐`) [internal/gateway/routing.go:135]().
- `rateWords` & `plannedWords`: Distinguishes short-term RPM/TPM rate limits from long-term plan quotas [internal/gateway/routing.go:141-146]().

Sources: [internal/gateway/routing.go:125-152]()

---

## Conversation Affinity & Stickiness

To maximize the reuse of vendor prompt caches (saving tokens and cost), conversation tracking links responses to specific keys or accounts [internal/gateway/affinity.go:1-50](). 

Diagram showing affinity resolution flow:
```mermaid
graph TD
    subgraph "AffinityResolutionFlow"
      SessionID["IncomingRequestSessionID"] --> SticksLookup["gateway.sticks.m lookup"]
      SticksLookup -- "FoundAndValidCache" --> PinAnswerer["PinLastAnswererFirst"]
      SticksLookup -- "NotFoundOrExpired" --> StandardRouting["StandardRoutingOrder"]
    end
```
*Sources: [internal/gateway/affinity.go:1-50]*

Affinity modes (`session`, `turn`, `off`, or `strict`) determine how long conversation stickiness persists. State is persisted to `affinity.json` adjacent to `providers.json`.

Sources: [internal/gateway/affinity.go:1-80]()

---

## Atomic Response Streaming

To prevent agents from receiving half-sent responses when an upstream fails mid-stream, the gateway buffers response headers and initial chunks in memory until upstream success is confirmed. If a candidate fails before any content is emitted to the client, the error is suppressed, the candidate is marked as resting, and failover proceeds to the next candidate in the chain.

Sources: [internal/gateway/patience.go:1-179]()

---

## Test Suite & Verification

The resilience and fallback subsystem is verified by comprehensive unit and integration test suites:
- Model-specific failover and rest isolation tests under shared OpenRouter pool limits [internal/gateway/group_test.go:1-190]().
- Routing metadata stripping verification on direct replies [internal/gateway/group_test.go:1-190]().
- Routing and fallback test assertions across `internal/gateway/routing_test.go` and `internal/gateway/group_test.go`.

Sources: [internal/gateway/group_test.go:1-190](), [internal/gateway/routing_test.go:1-185]()

---

# Page: Claude Subscription Bridge

# Claude Subscription Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/claude-subscription-bridge.md](docs/subsystems/claude-subscription-bridge.md)
- [internal/bridgesid/bridgesid.go](internal/bridgesid/bridgesid.go)
- [internal/bridgesid/bridgesid_test.go](internal/bridgesid/bridgesid_test.go)
- [internal/claudetui/child_unix.go](internal/claudetui/child_unix.go)
- [internal/claudetui/child_windows.go](internal/claudetui/child_windows.go)
- [internal/claudetui/command.go](internal/claudetui/command.go)
- [internal/claudetui/transcript.go](internal/claudetui/transcript.go)
- [internal/claudetui/tui.go](internal/claudetui/tui.go)
- [internal/claudetui/tui_test.go](internal/claudetui/tui_test.go)
- [internal/claudetui/whole.go](internal/claudetui/whole.go)
- [internal/claudetui/whole_test.go](internal/claudetui/whole_test.go)
- [internal/cli/providers_signed_out_cli_test.go](internal/cli/providers_signed_out_cli_test.go)
- [internal/gateway/claude_bridge_sid_test.go](internal/gateway/claude_bridge_sid_test.go)
- [internal/gateway/claude_cache.go](internal/gateway/claude_cache.go)
- [internal/gateway/claude_client_cache_test.go](internal/gateway/claude_client_cache_test.go)
- [internal/gateway/claude_ended_run_test.go](internal/gateway/claude_ended_run_test.go)
- [internal/gateway/claude_folder_moved_test.go](internal/gateway/claude_folder_moved_test.go)
- [internal/gateway/claude_lean_prompt_test.go](internal/gateway/claude_lean_prompt_test.go)
- [internal/gateway/claude_mode_last_test.go](internal/gateway/claude_mode_last_test.go)
- [internal/gateway/claude_oneoff_log_test.go](internal/gateway/claude_oneoff_log_test.go)
- [internal/gateway/claude_persist_test.go](internal/gateway/claude_persist_test.go)
- [internal/gateway/claude_prompt_cache_test.go](internal/gateway/claude_prompt_cache_test.go)
- [internal/gateway/claude_replay.go](internal/gateway/claude_replay.go)
- [internal/gateway/claude_resume_test.go](internal/gateway/claude_resume_test.go)
- [internal/gateway/claude_setup_token_test.go](internal/gateway/claude_setup_token_test.go)
- [internal/gateway/claude_subscription.go](internal/gateway/claude_subscription.go)
- [internal/gateway/claude_subscription_foreign_test.go](internal/gateway/claude_subscription_foreign_test.go)
- [internal/gateway/claude_subscription_test.go](internal/gateway/claude_subscription_test.go)
- [internal/gateway/claude_trust_test.go](internal/gateway/claude_trust_test.go)
- [internal/gateway/claude_tui_append_test.go](internal/gateway/claude_tui_append_test.go)
- [internal/gateway/claude_tui_branch_test.go](internal/gateway/claude_tui_branch_test.go)
- [internal/gateway/claude_tui_extra_body_test.go](internal/gateway/claude_tui_extra_body_test.go)
- [internal/gateway/claude_tui_no_print_test.go](internal/gateway/claude_tui_no_print_test.go)
- [internal/gateway/claude_tui_replay_test.go](internal/gateway/claude_tui_replay_test.go)
- [internal/gateway/claude_tui_test.go](internal/gateway/claude_tui_test.go)
- [internal/gateway/claude_tui_usage_test.go](internal/gateway/claude_tui_usage_test.go)
- [internal/gateway/claude_warmup.go](internal/gateway/claude_warmup.go)
- [internal/gateway/claude_warmup_test.go](internal/gateway/claude_warmup_test.go)
- [internal/gateway/claude_workdir_owner_other.go](internal/gateway/claude_workdir_owner_other.go)
- [internal/gateway/claude_workdir_owner_windows.go](internal/gateway/claude_workdir_owner_windows.go)
- [internal/gateway/claude_workdir_test.go](internal/gateway/claude_workdir_test.go)
- [internal/gateway/codex_developer_cache_test.go](internal/gateway/codex_developer_cache_test.go)
- [internal/gateway/remote_magpie.go](internal/gateway/remote_magpie.go)
- [internal/gateway/remote_magpie_cache_ttl_test.go](internal/gateway/remote_magpie_cache_ttl_test.go)
- [internal/gateway/remote_magpie_session_test.go](internal/gateway/remote_magpie_session_test.go)
- [internal/gateway/workbuddy_session_test.go](internal/gateway/workbuddy_session_test.go)
- [internal/gui/assets/claudemode.js](internal/gui/assets/claudemode.js)
- [internal/gui/tests/claude-mode.test.cjs](internal/gui/tests/claude-mode.test.cjs)
- [internal/gui/tests/claude-setup-token.test.cjs](internal/gui/tests/claude-setup-token.test.cjs)
- [internal/gui/tests/claude-tui-setting.test.cjs](internal/gui/tests/claude-tui-setting.test.cjs)
- [internal/provider/claude_auth.go](internal/provider/claude_auth.go)
- [internal/provider/claude_auth_kept_test.go](internal/provider/claude_auth_kept_test.go)
- [internal/provider/claude_dir_older_test.go](internal/provider/claude_dir_older_test.go)
- [internal/provider/claude_dirs.go](internal/provider/claude_dirs.go)
- [internal/provider/claude_logout_test.go](internal/provider/claude_logout_test.go)
- [internal/provider/claude_proxy_env.go](internal/provider/claude_proxy_env.go)
- [internal/provider/claude_setup_token.go](internal/provider/claude_setup_token.go)
- [internal/provider/claude_setup_token_test.go](internal/provider/claude_setup_token_test.go)
- [internal/provider/claude_token_env.go](internal/provider/claude_token_env.go)
- [internal/provider/claude_token_env_test.go](internal/provider/claude_token_env_test.go)
- [internal/provider/claude_trust_test.go](internal/provider/claude_trust_test.go)
- [internal/provider/keepalive.go](internal/provider/keepalive.go)
- [internal/sessions/bridge_sessions_test.go](internal/sessions/bridge_sessions_test.go)
- [internal/tui/signed_out_test.go](internal/tui/signed_out_test.go)

</details>



## Purpose and Scope

The Claude Subscription Bridge enables Magpie to route coding agent requests through a user's legitimate Claude Pro/Max subscription via the local gateway (`internal/gateway/claude_subscription.go`) [docs/subsystems/claude-subscription-bridge.md:3-8](). Rather than replaying OAuth tokens over raw HTTP—which Anthropic's subscription eligibility classifiers frequently reject or route to extra-usage billing—Magpie manages the genuine `claude` binary as a controlled subprocess. This component coordinates process life-cycle management, multi-turn conversation caching, multi-account config isolation (`internal/provider/claude_dirs.go`) [docs/subsystems/claude-subscription-bridge.md:5-7](), and an integrated Model Context Protocol (MCP) bridge.

Sources: `[internal/gateway/claude_subscription.go:3-7]`, `[docs/subsystems/claude-subscription-bridge.md:3-8]()`

---

## 1. Subprocess Architecture & Lifecycle (`subscriptionBridge`)

The central orchestrator of the subscription subsystem is `subscriptionBridge`, defined in `internal/gateway/claude_subscription.go` [internal/gateway/claude_subscription.go:79-112](). It maintains active conversational runs, pending tool calls, and idle queues in thread-safe data structures:

* `runs`: Maps callback tokens to active `subscriptionRun` instances [internal/gateway/claude_subscription.go:81]().
* `calls`: Maps tool-use IDs to their corresponding runs [internal/gateway/claude_subscription.go:82]().
* `idle`: Tracks conversation turn keys (`turnKey`) to keep processes warm within cache TTL limits [internal/gateway/claude_subscription.go:83]().
* `shelf`: Stores saved sessions past eviction limits for later recovery via `--resume` [docs/subsystems/claude-subscription-bridge.md:83-88]().

### Binary Discovery & Permissions
Magpie discovers the native `claude` binary via `claudecode.Find`, checking the machine's `PATH` via `proc.FindTool`, fallback downloads under `<cache>/claude-code/<version>/` (`internal/claudecode`), or WSL environments on Windows [docs/subsystems/claude-subscription-bridge.md:12-16](). Runs are spawned with `--dangerously-skip-permissions` (`claudeCLIArgs`) [docs/subsystems/claude-subscription-bridge.md:53-57](). If Magpie runs as root (`euid 0` or a WSL distro where root is default), the subprocess requires `IS_SANDBOX=1` (`claudeCLI.asRoot`) to bypass CLI root security blocks [docs/subsystems/claude-subscription-bridge.md:57-63]().

### Environment Sanitization & Proxy Wiring
Before spawning, environment variables are sanitized using `cleanClaudeEnv()` [internal/gateway/claude_subscription_test.go:64-84](). Every Claude Code subprocess is routed through `claudeCLI.proxied` using `netproxy.EnvForBunWith`, ensuring SOCKS5 proxies are translated into loopback HTTP bridge endpoints (`netproxy.Bridge`) compatible with Bun-based runtimes [docs/subsystems/claude-subscription-bridge.md:82-90]().

### Subprocess Bridge Lifecycle (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    UserRequest["Incoming HTTP Request"] --> Server["gateway.Server.serveClaudeSubscription"]
    Server --> FindBin["internal/claudecode.Find"]
    FindBin --> Sanitizer["gateway.cleanClaudeEnv"]
    Sanitizer --> CLIArgs["gateway.claudeCLIArgs"]
    CLIArgs --> SpawnCmd["exec.Cmd"]
    SpawnCmd --> RunStruct["gateway.subscriptionRun"]
    RunStruct --> StdinPipe["subscriptionRun.stdinWriter"]
    RunStruct --> StdoutPipe["subscriptionRun.outputs"]
    StdoutPipe --> EventStream["internal/gateway.EventStream"]
```
Sources: `[internal/gateway/claude_subscription.go:79-112]`, `[docs/subsystems/claude-subscription-bridge.md:12-63]`, `[internal/gateway/claude_subscription_test.go:64-84]()`

---

## 2. MCP Bridge & Tool Integration

External harnesses (such as Pi or OpenCode) supply custom tools that the native `claude` binary must execute. Magpie resolves this by operating as an internal Model Context Protocol (MCP) server (`magpie claude-mcp-helper`, `internal/claudebridge`) [docs/subsystems/claude-subscription-bridge.md:38-40]().

### Tool Call Routing & Security
1. **Token Allocation**: Each run receives a secure random token [docs/subsystems/claude-subscription-bridge.md:43-44]().
2. **Callback Configuration**: The callback URL (`POST /_magpie/claude-mcp/<token>`) is written to a secure temp file (permissions `0600`) [docs/subsystems/claude-subscription-bridge.md:43-46]().
3. **Gateway Protection**: `lanGuard` validates incoming MCP requests against active run tokens (`ownCallback`) in constant time, rejecting unauthenticated requests [docs/subsystems/claude-subscription-bridge.md:46-54]().
4. **Turn Unblocking**: When Claude issues a tool call, `subscriptionRun` blocks on an internal channel. Magpie returns the `tool_use` block to the HTTP client, and the subsequent HTTP request containing `tool_result` unblocks the turn [internal/gateway/claude_subscription.go:9-13]().
5. **Final Tools**: Turns concluding with specialized tools like `StructuredOutput` (`finalTools`) wait for `finalGrace` (30 seconds) before releasing resources [docs/subsystems/claude-subscription-bridge.go:154-157]().

### MCP Bridge Interaction Sequence (Natural Language Space to Code Entity Space)

```mermaid
sequenceDiagram
    participant Client as "gateway.Server"
    participant Run as "gateway.subscriptionRun"
    participant CLI as "exec.Cmd"
    participant Helper as "internal/claudebridge"

    Client->>Run: "serveClaudeSubscription"
    Run->>CLI: "WritePromptToStdin"
    CLI->>Helper: "ExecuteMCPTool"
    Helper->>Run: "HTTP_POST_Callback"
    Run->>Client: "ReturnToolUseBlock"
    Client->>Run: "SubmitToolResult"
    Run->>Helper: "UnblockPendingChannel"
    Helper->>CLI: "ReturnMCPToolResult"
    CLI->>Run: "StreamCompletionEvents"
    Run->>Client: "DeliverSSEEventStream"
```
Sources: `[internal/gateway/claude_subscription.go:9-13]`, `[docs/subsystems/claude-subscription-bridge.md:38-55]()`

---

## 3. Conversation Persistence, Resume & Eviction

To preserve prompt caching across requests, Magpie avoids spawning a fresh Claude Code process for every turn when an existing process is available.

### Turn Resolution Strategy
When `serveClaudeSubscription` handles a new turn, it evaluates options in order (`subscriptionBridge.start`):
1. **Idle Resume (`b.idle`)**: If an idle run exists for the conversation, it is written the new messages on its `stdin`.
2. **Shelf (`b.shelf`)**: If the run was evicted past `idleMost` into the shelf, Magpie launches a new Claude Code process with `--resume <session_id>` [docs/subsystems/claude-subscription-bridge.md:58-88]().
3. **Fresh Run with History**: If no active process or saved session is found, a new run is initialized with the conversation history.

### Eviction and Cache TTL
Runs kept idle wait up to `claudeCacheTTL` (1 hour) (`idleLongest`), matching Anthropic's prompt cache lifespan [internal/gateway/claude_subscription.go:150-154](). Eviction maintains a maximum of `idleMost` (6) idle processes and parked tool-waiting processes, purging the oldest connections first [internal/gateway/claude_subscription.go:150-154]().

Sources: `[internal/gateway/claude_subscription.go:150-154]`, `[docs/subsystems/claude-subscription-bridge.md:58-121]()`

---

## 4. Warm-up, Workdirs & Account Isolation

Magpie isolates multi-account credentials and maintains window states using dedicated directory structures and proactive warm-up tasks (`internal/gateway/claude_warmup.go`).

### Workdirs & Account Isolation
Account configurations are isolated using distinct configuration directories (`CLAUDE_CONFIG_DIR`) [docs/subsystems/claude-subscription-bridge.md:5-7](). 

### Warm-up and Quota Polling
* **`warmClaude`**: Executes a lightweight `"hi"` prompt using `haiku` via `askClaude()` to initialize window state without retaining history [internal/gateway/claude_warmup.go:39-46]().
* **`claudeUsage`**: Invokes `claude -p /usage` with `--no-session-persistence` to query the subscription plan's real-time quota status directly from Anthropic's CLI interface [internal/gateway/claude_warmup.go:185-210]().

Sources: `[internal/gateway/claude_warmup.go:39-210]`, `[docs/subsystems/claude-subscription-bridge.md:3-36]()`

---

# Page: Codex Backend & ChatGPT Bridge

# Codex Backend & ChatGPT Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/access/tier_test.go](internal/access/tier_test.go)
- [internal/agent/codex_app.go](internal/agent/codex_app.go)
- [internal/agent/codex_app_crash.go](internal/agent/codex_app_crash.go)
- [internal/agent/codex_app_crash_test.go](internal/agent/codex_app_crash_test.go)
- [internal/agent/codex_app_test.go](internal/agent/codex_app_test.go)
- [internal/agent/codex_ccswitch_official_test.go](internal/agent/codex_ccswitch_official_test.go)
- [internal/agent/codex_lend_threads_test.go](internal/agent/codex_lend_threads_test.go)
- [internal/agent/codex_portable.go](internal/agent/codex_portable.go)
- [internal/agent/codex_portable_left_test.go](internal/agent/codex_portable_left_test.go)
- [internal/agent/codex_side_test.go](internal/agent/codex_side_test.go)
- [internal/agent/codex_threads_back_test.go](internal/agent/codex_threads_back_test.go)
- [internal/agent/codex_threads_lent_over_test.go](internal/agent/codex_threads_lent_over_test.go)
- [internal/agent/codex_threads_over_test.go](internal/agent/codex_threads_over_test.go)
- [internal/agent/isagent_test.go](internal/agent/isagent_test.go)
- [internal/agent/standin_test.go](internal/agent/standin_test.go)
- [internal/agent/t3code.go](internal/agent/t3code.go)
- [internal/agent/t3code_codex_threads_test.go](internal/agent/t3code_codex_threads_test.go)
- [internal/agent/t3code_test.go](internal/agent/t3code_test.go)
- [internal/cli/quota_cli.go](internal/cli/quota_cli.go)
- [internal/gateway/account_cap_test.go](internal/gateway/account_cap_test.go)
- [internal/gateway/claude_code_headers_test.go](internal/gateway/claude_code_headers_test.go)
- [internal/gateway/codex_accounts_test.go](internal/gateway/codex_accounts_test.go)
- [internal/gateway/codex_autoreset.go](internal/gateway/codex_autoreset.go)
- [internal/gateway/codex_client_headers_test.go](internal/gateway/codex_client_headers_test.go)
- [internal/gateway/codex_fast_word_test.go](internal/gateway/codex_fast_word_test.go)
- [internal/gateway/codex_follow.go](internal/gateway/codex_follow.go)
- [internal/gateway/codex_follow_test.go](internal/gateway/codex_follow_test.go)
- [internal/gateway/codex_memory.go](internal/gateway/codex_memory.go)
- [internal/gateway/codex_memory_test.go](internal/gateway/codex_memory_test.go)
- [internal/gateway/codex_side_test.go](internal/gateway/codex_side_test.go)
- [internal/gateway/codex_tier.go](internal/gateway/codex_tier.go)
- [internal/gateway/codex_titles.go](internal/gateway/codex_titles.go)
- [internal/gateway/codex_titles_test.go](internal/gateway/codex_titles_test.go)
- [internal/gateway/key_tier_test.go](internal/gateway/key_tier_test.go)
- [internal/gateway/orphan_tool_output_test.go](internal/gateway/orphan_tool_output_test.go)
- [internal/gateway/search_history_test.go](internal/gateway/search_history_test.go)
- [internal/gateway/session_parent.go](internal/gateway/session_parent.go)
- [internal/gateway/session_parent_test.go](internal/gateway/session_parent_test.go)
- [internal/gateway/standalone_review_test.go](internal/gateway/standalone_review_test.go)
- [internal/gateway/standin_test.go](internal/gateway/standin_test.go)
- [internal/gateway/stream_uncounted_test.go](internal/gateway/stream_uncounted_test.go)
- [internal/gui/assets/codexprojects.js](internal/gui/assets/codexprojects.js)
- [internal/gui/assets/icons/t3code.svg](internal/gui/assets/icons/t3code.svg)
- [internal/gui/codex_daemon_test.go](internal/gui/codex_daemon_test.go)
- [internal/gui/codex_titles_test.go](internal/gui/codex_titles_test.go)
- [internal/gui/t3code_state_test.go](internal/gui/t3code_state_test.go)
- [internal/gui/tests/codex-app-projects-short.test.cjs](internal/gui/tests/codex-app-projects-short.test.cjs)
- [internal/gui/tests/codex-app-snag.test.cjs](internal/gui/tests/codex-app-snag.test.cjs)
- [internal/gui/tests/codex-auto-reset.test.cjs](internal/gui/tests/codex-auto-reset.test.cjs)
- [internal/gui/tests/codex-resets-used.test.cjs](internal/gui/tests/codex-resets-used.test.cjs)
- [internal/provider/account_caps.go](internal/provider/account_caps.go)
- [internal/provider/account_caps_test.go](internal/provider/account_caps_test.go)
- [internal/provider/codex_app_crash.go](internal/provider/codex_app_crash.go)
- [internal/provider/codex_app_crash_test.go](internal/provider/codex_app_crash_test.go)
- [internal/provider/codex_app_server.go](internal/provider/codex_app_server.go)
- [internal/provider/codex_app_server_test.go](internal/provider/codex_app_server_test.go)
- [internal/provider/codex_app_switch_restart_test.go](internal/provider/codex_app_switch_restart_test.go)
- [internal/provider/codex_autoreset.go](internal/provider/codex_autoreset.go)
- [internal/provider/codex_autoreset_test.go](internal/provider/codex_autoreset_test.go)
- [internal/provider/codex_credits_test.go](internal/provider/codex_credits_test.go)
- [internal/provider/codex_daemon.go](internal/provider/codex_daemon.go)
- [internal/provider/codex_daemon_test.go](internal/provider/codex_daemon_test.go)
- [internal/provider/codex_expiring.go](internal/provider/codex_expiring.go)
- [internal/provider/codex_expiring_test.go](internal/provider/codex_expiring_test.go)
- [internal/provider/codex_models_test.go](internal/provider/codex_models_test.go)
- [internal/provider/codex_projects.go](internal/provider/codex_projects.go)
- [internal/provider/codex_projects_test.go](internal/provider/codex_projects_test.go)
- [internal/provider/codex_request.go](internal/provider/codex_request.go)
- [internal/provider/codex_request_test.go](internal/provider/codex_request_test.go)
- [internal/provider/codex_resets.go](internal/provider/codex_resets.go)
- [internal/provider/codex_resets_test.go](internal/provider/codex_resets_test.go)
- [internal/provider/codex_resets_used.go](internal/provider/codex_resets_used.go)
- [internal/provider/codex_resets_used_test.go](internal/provider/codex_resets_used_test.go)
- [internal/provider/logins_unchanged_test.go](internal/provider/logins_unchanged_test.go)
- [internal/sessions/codex_packed_move_test.go](internal/sessions/codex_packed_move_test.go)
- [internal/sessions/codex_portable.go](internal/sessions/codex_portable.go)
- [internal/sessions/codex_portable_test.go](internal/sessions/codex_portable_test.go)
- [internal/sessions/codex_provider.go](internal/sessions/codex_provider.go)
- [internal/sessions/codex_provider_test.go](internal/sessions/codex_provider_test.go)
- [internal/sessions/codex_threads_move_test.go](internal/sessions/codex_threads_move_test.go)

</details>



## Purpose and Scope

This page details the implementation of the OpenAI Codex and ChatGPT backend bridge within the Magpie gateway (`internal/gateway/codex_backend.go`, `internal/codexcat/codexcat.go`, `internal/gateway/codex_titles.go`, `internal/gateway/codex_memory.go`, `internal/provider/codex_app_server.go`, `internal/provider/codex_daemon.go`, and `internal/provider/codex_resets.go`). The Codex bridge allows local Codex CLI and desktop applications to communicate seamlessly with Magpie by exposing an endpoint mimicking the ChatGPT backend (`/backend-api/codex`). It handles protocol passthrough for native Codex models, translates catalog entries via `codexcat`, signs and normalizes requests for upstream ChatGPT accounts, manages background app server and daemon lifecycles, resolves side turns (titles, descriptions, summaries, commits), routes memory and follow-up tasks, and tracks usage rate-limit reset credits.

Sources: [`internal/gateway/codex_backend.go:31-77](), [`internal/provider/codex_app_server.go:1-76](), [`internal/provider/codex_daemon.go:1-37](), [`internal/provider/codex_resets.go:1-47]()

---

## 1. The `/backend-api/codex` Gateway Route

The gateway exposes `CodexPath` (`/backend-api/codex`) via `Server.codexBackend` to intercept calls from Codex clients [`internal/gateway/codex_backend.go:33-37]`, [`internal/gateway/codex_backend.go:64-64]()]. Codex uses its own authentication and sends requests formatted for the ChatGPT backend.

### Request Dispatch Flow

```mermaid
graph TD
    ClientReq["CodexClientRequest"] -->|HTTP POST| CodGateway["Server.codexBackend"]
    CodGateway --> CheckWS{{"Upgrade == websocket"}}
    CheckWS -->|Yes| UpErr["http.StatusUpgradeRequired"]
    CheckWS -->|No| TrackClient["provider.SawCodexClient"]
    TrackClient --> ParseRest{{"Path & Method Router"}}
    ParseRest -->|GET /models| ModRoute["Server.codexModels"]
    ParseRest -->|POST /responses| RespRoute["requestModel"]
    ParseRest -->|POST /responses/compact| CompRoute["Server.codexCompact"]
    RespRoute --> HasSlash{{"Contains '/'?"}}
    HasSlash -->|Yes| LocalModel["Serve Magpie Model /serveAgent"]
    HasSlash -->|No| ChatGPTUpstream["codexAccounts / codexUpstream"]
```
Sources: [`internal/gateway/codex_backend.go:60-111]()

### Key Handler Behaviors

- **WebSocket Probing**: Codex attempts WebSocket upgrades for streaming; Magpie rejects these with HTTP 426 to force plain HTTP streaming [`internal/gateway/codex_backend.go:65-69]()].
- **Client Version Tracking**: `provider.SawCodexClient` records client versions from headers or `User-Agent` to prevent upstream backend rejections due to outdated client signatures [`internal/gateway/codex_backend.go:70-72]()].
- **Namespace Routing**: Requests containing `/` (Magpie-managed models or routing groups) are handled locally. Unrecognized native models fail locally via `codexNativeOff` rather than leaking unhandled to OpenAI [`internal/gateway/codex_backend.go:88-170]()].

Sources: [`internal/gateway/codex_backend.go:60-170]()

---

## 2. Codex Catalog & `codexcat` Rendering

Package `codexcat` renders model lists in the exact format Codex expects for its `models.json` cache and API replies [`internal/codexcat/codexcat.go:1-40]()].

### Model Catalog Structure

`codexcat` constructs a JSON structure mapping standard Magpie catalog models into Codex-compatible model definitions [`internal/codexcat/codexcat.go:40-50]()]:

| Codex Model Field | JSON Tag | Description |
|---|---|---|
| `Slug` | `slug` | Unique identifier (e.g., `codex/gpt-5.5` or group/vendor IDs) [`internal/codexcat/codexcat.go:63-63`] |
| `Instructions` | `base_instructions` | System instructions, defaulting to `codexcat.Prompt` for third-party models [`internal/codexcat/codexcat.go:22-28]`, [`internal/codexcat/codexcat.go:66-66`] |
| `SearchTool` | `supports_search_tool` | Enables search across MCP tool schemas instead of dumping large payloads into every request [`internal/codexcat/codexcat.go:88-98`] |
| `Parallel` | `supports_parallel_tool_calls` | Required for Codex versions >= 0.147 [`internal/codexcat/codexcat.go:99-102`] |
| `MultiAgent` | `multi_agent_version` | Set to `"v1"` for OpenAI models or `"v2"` for models supporting Ultra tasks [`internal/codexcat/codexcat.go:103-108`] |

Sources: [`internal/codexcat/codexcat.go:40-112]()

---

## 3. Request Signing & Normalization

Package `provider` implements request signing and body sanitization to match the expected Codex CLI wire format [`internal/provider/codex_request.go:23-65]()].

### `codexSign` Implementation

`codexSign` injects authentication headers, beta flags, and dynamic environment fingerprints into upstream requests [`internal/provider/codex_request.go:29-65]()]:
- **Authorization**: Bearer token retrieved via the active account provider function [`internal/provider/codex_request.go:37-37]()].
- **Account Identification**: `chatgpt-account-id` header [`internal/provider/codex_request.go:38-40]()].
- **API Flags**: `OpenAI-Beta: responses=experimental` and `originator: codex_cli_rs` [`internal/provider/codex_request.go:41-42]()].
- **Client Emulation**: Computes correct OS and terminal specs via `codexUserAgent()` to satisfy backend version gates [`internal/provider/codex_request.go:45-47]()].

### Body Normalization (`codexBody`)

`codexBody` adjusts incoming request JSON payloads:
- Ensures prompt cache keys (`prompt_cache_key`) are consistently assigned per thread [`internal/provider/codex_request.go:52-62]()].
- Strips unsupported parameters (e.g., explicit temperature restrictions or unsupported store flags) [`internal/provider/codex_request.go:63-75]()].
- Converts orphan function call outputs into descriptive notes to prevent upstream API validation errors [`internal/provider/codex_request.go:76-90]()].

Sources: [`internal/provider/codex_request.go:29-65]()

---

## 4. Titles, Memory, and Follow Logic

Codex issues hidden auxiliary requests for thread titles, descriptions, one-line activity summaries, commit messages, and memory distillation [`internal/gateway/codex_titles.go:18-38]`, [`internal/gateway/codex_memory.go:13-17]()].

### Side Turn Resolution (`codexTitlesTo`, `codexDescriptionsTo`, `codexSummariesTo`, `codexCommitsTo`)
- **Model Selection**: Auxiliary requests default to models chosen by Codex (e.g., `gpt-5.6-luna`), which would otherwise consume valuable upstream ChatGPT quotas. Magpie intercepts these requests and routes them to the conversation's active model (`codexSideTo`) or configured fallback targets [`internal/gateway/codex_titles.go:45-64]()].
- **JSON Schema Adaptation**: Because auxiliary endpoints demand strict JSON structures (`{"title": ...}`, `{"description": ...}`, `{"summary": ...}`), non-OpenAI models that answer in plain text are wrapped via JSON serializers (e.g., `commitJSON`) [`internal/gateway/codex_titles.go:126-152]()].

### Memory & Review Calls (`codexMemoryStandIn`)
- **Memory Consolidation**: Codex performs memory extraction and consolidation using internal bare model names (e.g., `gpt-6-luna`, `gpt-6.1-terra`). When Magpie is active as the provider, these bare names fail resolution unless redirected [`internal/gateway/codex_memory.go:52-68]()].
- **Fallback Routing**: `codexMemoryStandIn` checks active conversation turns or ledger history (`usage.Record`) to associate memory maintenance and auto-review calls (`isReviewCall`) with the correct user-picked model (`movedCodexTurn` or `movedCodexFollow`) [`internal/gateway/codex_memory.go:78-145]()].

Sources: [`internal/gateway/codex_titles.go:18-124]`, [`internal/gateway/codex_memory.go:13-146]()

---

## 5. App Server & Daemon Supervision

Codex runs background app-servers (`codex app-server --managed-daemon` or desktop app helper daemons) that cache sign-in tokens and endpoint configurations at startup [`internal/provider/codex_app_server.go:22-42]`, [`internal/provider/codex_daemon.go:3-15]()].

### Lifecycle Management & Restart Trigger

```mermaid
graph TD
    AccountChange["Note Codex Switch / Token Refresh"] --> CheckDaemon{{"findCodexDaemon / findCodexApp"}}
    CheckDaemon --> IsManaged{{"isManagedDaemon"}}
    IsManaged -->|True| CheckRunning["Verify PIDs & Process Env"]
    CheckRunning --> RestartNeeded{{"Config or Account Mismatch"}}
    RestartNeeded -->|Yes| EndProc["proc.End app-server PID"]
    EndProc --> WaitNew["Wait for New App-Server Child"]
    WaitNew -->|Timeout / Stuck| ReopenApp["CodexAppReopen"]
```
Sources: [`internal/provider/codex_app_server.go:22-52]`, [`internal/provider/codex_daemon.go:70-139]()

- **Config & Account Synchronization**: When Magpie changes the active ChatGPT account or switches Codex between native mode and the gateway (`CodexAppRoute`), the running daemon retains stale tokens or base URLs. Magpie safely terminates the outdated app-server process using `proc.End` so that Codex automatically spawns a fresh instance [`internal/provider/codex_app_server.go:26-52]()].
- **Daemon Identification**: `isManagedDaemon` inspects process command-line arguments to distinguish Magpie-managed daemons (`--managed-daemon`) from independent editor or desktop host app-servers [`internal/provider/codex_daemon.go:66-82]()].
- **PID File Resolution**: `daemonPIDs` inspects `app-server-daemon/app-server.pid` and `daemon.pid` records within the Codex home directory to track active background daemons [`internal/provider/codex_daemon.go:87-113]()].

Sources: [`internal/provider/codex_app_server.go:22-133]`, [`internal/provider/codex_daemon.go:3-190]()

---

## 6. Resets and Credits

ChatGPT accounts allocate rate-limit reset credits that can immediately restore depleted usage windows [`internal/provider/codex_resets.go:3-8]()].

### `ResetCredits` Structure & Polling
- **Credit Tracking**: Magpie polls `/wham/rate-limit-reset-credits` to discover available reset tokens (`codexResetCreditsWire`), exposing expiration timestamps and window types (`FiveHour`, `Weekly`) [`internal/provider/codex_resets.go:27-47]`, [`internal/provider/codex_resets.go:111-143]()].
- **Card Sorting**: `sortResetCards` orders available credits by soonest expiration, placing non-expiring credits last [`internal/provider/codex_resets.go:59-73]()].
- **Card UI & CLI**: Reset counts and expiration schedules populate account summary cards and quota CLI reports, allowing users to manually spend a reset card (`UseCodexResetCard`) when window exhaustion halts coding agents [`internal/provider/codex_resets.go:3-7]`, [`internal/provider/codex_resets.go:49-57]()].

Sources: [`internal/provider/codex_resets.go:1-205]()

---

## 7. Compaction & Sealed Subagent Tasks

### Context Compaction

Magpie handles context checkpoints and compactions using custom tags embedded in encrypted content blocks [`internal/gateway/codex_backend.go:44-46]()]. When a client requests `/responses/compact`, Magpie relays or processes summaries using Codex's checkpoint prompt templates [`internal/gateway/codex_backend.go:48-60]()].

### Sealed Subagent Tasks & Subagent Routing

When an OpenAI lead model spawns a subagent, the ChatGPT backend seals the spawn message (`nativeSealedAgentPayload`). Only a matching ChatGPT account can open and read this encrypted payload [`internal/gateway/codex_backend.go:48-48]`, [`internal/gateway/codex_backend.go:147-150]()].

```mermaid
graph TD
    SubagentCall["CodexSubagentRequest"] -->|POST /responses| CodBack["Server.codexBackend"]
    CodBack --> CheckKind{{"requestCallKind"}}
    CheckKind -->|Resume / Subagent Task| SubPick["codexSubagentPick"]
    SubPick --> CheckSealed{{"Is Encrypted Payload?"}}
    CheckSealed -->|Yes| LeadMatch["Route to leadAccount / sealedReaders"]
    CheckSealed -->|No| FollowModel["codexFollowTo"]
    LeadMatch --> UpstreamChatGPT["ChatGPT Upstream Account"]
```
Sources: [`internal/gateway/codex_backend.go:111-170]()

- **`sealedReader`**: Validates whether a candidate provider is backed by a Codex/ChatGPT account capable of decrypting the subagent context [`internal/gateway/codex_backend.go:147-150]()].
- **`codexSubagentPick`**: Assigns subagents to models explicitly set for subagents or preserves the lead model's context [`internal/gateway/codex_backend.go:149-157]()].

Sources: [`internal/gateway/codex_backend.go:111-170]()

---

# Page: Vendor-Native Backends

# Vendor-Native Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/claude_bare_models_test.go](internal/agent/claude_bare_models_test.go)
- [internal/agent/claude_budget.go](internal/agent/claude_budget.go)
- [internal/agent/claude_budget_test.go](internal/agent/claude_budget_test.go)
- [internal/agent/claude_context_test.go](internal/agent/claude_context_test.go)
- [internal/agent/claude_desktop_window_test.go](internal/agent/claude_desktop_window_test.go)
- [internal/gateway/antigravity_unlisted_test.go](internal/gateway/antigravity_unlisted_test.go)
- [internal/gateway/claude_dashed_test.go](internal/gateway/claude_dashed_test.go)
- [internal/gateway/desktop.go](internal/gateway/desktop.go)
- [internal/gateway/desktop_effort_test.go](internal/gateway/desktop_effort_test.go)
- [internal/gateway/desktop_longest_test.go](internal/gateway/desktop_longest_test.go)
- [internal/gateway/desktop_models_test.go](internal/gateway/desktop_models_test.go)
- [internal/gateway/desktop_subagent.go](internal/gateway/desktop_subagent.go)
- [internal/gateway/desktop_subagent_test.go](internal/gateway/desktop_subagent_test.go)
- [internal/gateway/desktop_test.go](internal/gateway/desktop_test.go)
- [internal/gateway/desktop_turn_test.go](internal/gateway/desktop_turn_test.go)
- [internal/gateway/main_test.go](internal/gateway/main_test.go)
- [internal/gateway/redact_test.go](internal/gateway/redact_test.go)
- [internal/gateway/subagent_turn_test.go](internal/gateway/subagent_turn_test.go)
- [internal/gui/providers_desktop_test.go](internal/gui/providers_desktop_test.go)
- [internal/gui/tests/model-desktop-number.test.cjs](internal/gui/tests/model-desktop-number.test.cjs)
- [internal/gui/tests/routing-moved-why.test.cjs](internal/gui/tests/routing-moved-why.test.cjs)
- [internal/gui/tests/tray-text-only.test.cjs](internal/gui/tests/tray-text-only.test.cjs)
- [internal/gui/tests/usage-no-reading.test.cjs](internal/gui/tests/usage-no-reading.test.cjs)
- [internal/gui/trayusage_textonly_test.go](internal/gui/trayusage_textonly_test.go)
- [internal/provider/allowance_pooled_test.go](internal/provider/allowance_pooled_test.go)
- [internal/provider/antigravity_models.go](internal/provider/antigravity_models.go)
- [internal/provider/antigravity_models_test.go](internal/provider/antigravity_models_test.go)
- [internal/provider/antigravity_pool.go](internal/provider/antigravity_pool.go)
- [internal/provider/antigravity_quota_list_test.go](internal/provider/antigravity_quota_list_test.go)
- [internal/provider/antigravity_tier_test.go](internal/provider/antigravity_tier_test.go)
- [internal/provider/claudedash.go](internal/provider/claudedash.go)
- [internal/provider/claudedash_test.go](internal/provider/claudedash_test.go)
- [internal/provider/cli_identity.go](internal/provider/cli_identity.go)
- [internal/provider/cli_identity_test.go](internal/provider/cli_identity_test.go)
- [internal/provider/cursor.go](internal/provider/cursor.go)
- [internal/provider/cursor_models.go](internal/provider/cursor_models.go)
- [internal/provider/cursor_price_test.go](internal/provider/cursor_price_test.go)
- [internal/provider/cursor_status_test.go](internal/provider/cursor_status_test.go)
- [internal/provider/cursor_test.go](internal/provider/cursor_test.go)
- [internal/provider/devin.go](internal/provider/devin.go)
- [internal/provider/devin_models_test.go](internal/provider/devin_models_test.go)
- [internal/provider/devin_test.go](internal/provider/devin_test.go)
- [internal/provider/effort_price_test.go](internal/provider/effort_price_test.go)
- [internal/provider/fetch_new_test.go](internal/provider/fetch_new_test.go)
- [internal/provider/fetching_new_test.go](internal/provider/fetching_new_test.go)
- [internal/provider/google.go](internal/provider/google.go)
- [internal/provider/google_test.go](internal/provider/google_test.go)
- [internal/provider/grok.go](internal/provider/grok.go)
- [internal/provider/grok_accounts.go](internal/provider/grok_accounts.go)
- [internal/provider/grok_accounts_test.go](internal/provider/grok_accounts_test.go)
- [internal/provider/grok_price_test.go](internal/provider/grok_price_test.go)
- [internal/provider/grok_test.go](internal/provider/grok_test.go)
- [internal/provider/grok_usage.go](internal/provider/grok_usage.go)
- [internal/provider/left_alone_test.go](internal/provider/left_alone_test.go)
- [internal/provider/migrate_antigravity_test.go](internal/provider/migrate_antigravity_test.go)
- [internal/provider/models_test.go](internal/provider/models_test.go)
- [internal/provider/plugin_usage_absent_test.go](internal/provider/plugin_usage_absent_test.go)
- [internal/provider/plugin_usage_text_test.go](internal/provider/plugin_usage_text_test.go)
- [internal/provider/testdata/antigravity-models-2026-10-20.json](internal/provider/testdata/antigravity-models-2026-10-20.json)
- [internal/provider/testdata/codex_automation_update_schema.json](internal/provider/testdata/codex_automation_update_schema.json)
- [internal/sessions/price_test.go](internal/sessions/price_test.go)
- [internal/tui/models_test.go](internal/tui/models_test.go)
- [internal/usage/cursor_window_cost_test.go](internal/usage/cursor_window_cost_test.go)

</details>



## Purpose and Scope
This page details the vendor-specific wire shims located within `internal/gateway/` and `internal/provider/` that translate standardized local gateway requests (OpenAI, Anthropic, and Gemini protocols) into proprietary upstream protocols. These include Connect RPC streams over HTTP/2, AWS Event Streams, custom JSON envelopes (`cosy`, Google Code Assist), and platform-specific wire constraints (Claude Desktop model compatibility, Bedrock request wrapping, and specialized agent plans).

---

## 1. Vendor Wire Protocols & Architecture Map

The gateway abstracts disparate vendor architectures behind unified HTTP endpoints. When an agent dispatches a request, the gateway routes it through specialized transport shims depending on the target vendor's wire protocol requirements.

Title: "Vendor Shim Architecture Mapping"
```mermaid
graph TD
    ClientReq["IncomingGatewayRequest"] --> Router["Server.handleGatewayRequest"]
    
    Router -->|CursorAPI| CursorShim["Server.serveCursor"]
    Router -->|DevinRPC| DevinShim["Server.serveDevin"]
    Router -->|KiroStream| KiroShim["Server.serveKiro"]
    Router -->|QoderCosy| QoderShim["Server.serveQoder"]
    Router -->|ZedCloud| ZedShim["Server.serveZed"]
    Router -->|CodeAssist| CodeAssistShim["Server.serveCodeAssist"]
    Router -->|Bedrock| BedrockShim["Server.serveBedrock"]
    Router -->|CommandCode| CmdShim["Server.serveCommandCode"]
    Router -->|ClaudeDesktop| DesktopShim["gateway.DesktopID"]

    CursorShim --> ConnectStream["HTTP/2 Connect Stream"]
    DevinShim --> ConnectProto["application/connect+proto"]
    KiroShim --> AWSEventStream["application/vnd.amazon.eventstream"]
    QoderShim --> CosyEnv["Cosy Envelope / SSE"]
    ZedShim --> ZedCloud["cloud.zed.dev completions"]
    CodeAssistShim --> CodeAssistPA["cloudcode-pa.googleapis.com"]
    BedrockShim --> BedrockRuntime["AWS Bedrock Runtime"]
    CmdShim --> AlphaGen["POST /alpha/generate"]
```
Sources: [internal/gateway/desktop.go:21-57](), [internal/provider/google.go:47-106](), [internal/provider/devin.go:40-70]()

Additionally, system concepts map directly to underlying functions and struct definitions across the provider package:

Title: "Natural Language to Code Entity Space: Vendor Sign-ins and Shims"
```mermaid
graph TD
    NL_Desktop["Claude Desktop Wire Filter"] --> Code_Desktop["gateway.desktopAccepts"]
    NL_Gemini["Gemini CLI OAuth Reader"] --> Code_Gemini["provider.geminiOwnLogin"]
    NL_Grok["Grok Body Tool Sanitizer"] --> Code_Grok["provider.grokBody"]
    NL_Devin["Devin Status Prober"] --> Code_Devin["provider.askDevinStatus"]

    Code_Desktop --> File_Desktop["internal/gateway/desktop.go"]
    Code_Gemini --> File_Google["internal/provider/google.go"]
    Code_Grok --> File_Grok["internal/provider/grok.go"]
    Code_Devin --> File_Devin["internal/provider/devin.go"]
```
Sources: [internal/gateway/desktop.go:42-56](), [internal/provider/google.go:149-170](), [internal/provider/grok.go:183-183](), [internal/provider/devin.go:98-130]()

---

## 2. Cursor & Devin: Connect Stream Shims

Both Cursor and Devin utilize HTTP/2 Connect streams over protobuf-like wire encodings.

### Cursor Shim (`cursor.go`)
* **Endpoint Resolution**: Uses `ServerConfigService/GetServerConfig` via regional agent URLs based on client sign-in tokens [internal/provider/cursor.go:37-51]().
* **Conversation State**: Cursor expects conversations as blobs referenced by SHA-256 hashes. The gateway passes conversation steps whole, including MCP dynamic tool execution.
* **Variant & Effort Mapping**: Maps models and thinking efforts via helper routines [internal/provider/cursor.go:154-186]().

### Devin Shim (`devin.go`)
* **Protocol**: Communicates using `GetChatMessage` via `application/connect+proto`.
* **Manual Protobuf Encoding**: Implements custom binary framing helpers in Go to construct upstream payloads without external protobuf SDK code generation [internal/provider/devin.go:40-96]().
* **Error Handling**: Translates upstream Connect error codes into standardized HTTP status codes.

Title: "Connect Protocol Request Flow"
```mermaid
graph TD
    Inbound["parse(from, body)"] --> BuildPayload["buildDevin(req, uid, key)"]
    BuildPayload --> FrameConnect["connectFrame(payload)"]
    FrameConnect --> DoReq["Server.client.Do(hr)"]
    DoReq --> ReadFirst["readConnectFrame(br)"]
    ReadFirst --> CheckErr{"first.end"}
    CheckErr -->|Yes| FailDevin["devinFailure(status, body)"]
    CheckErr -->|No| StreamEvents["decodeDevin(ctx, first, br, events, model)"]
    StreamEvents --> RelayClient["relay(w, r, from, Devin, req, events)"]
```
Sources: [internal/provider/devin.go:40-191](), [internal/provider/cursor.go:37-142]()

---

## 3. Kiro & AWS Event Streams

The Kiro backend shim integrates with Amazon Q and Kiro regional runtime endpoints.

* **Authentication**: Fetches and caches dynamic tokens, handling expiration by retrying upon receiving an `HTTP 403 Forbidden`.
* **Wire Format**: Dispatches requests to regional endpoints via `Server.sendKiro()` with `Accept: application/vnd.amazon.eventstream`.
* **Reasoning and Thinking**: Evaluates whether reasoning tokens are enabled and sets budgeting constraints accordingly.

Sources: [internal/gateway/main_test.go:105-110]()

---

## 4. Qoder & Zed: Cosy Envelopes and Multi-Vendor Wire Mapping

### Qoder Shim (`qoder.go`)
* **Cosy Envelope**: Requests are wrapped in the COSY envelope and signed with machine IDs, UIDs, and job tokens.
* **Tool Call Normalization**: Qoder embeds tool calls as custom XML tags (`<tool_call>`, `<function=>`, `<parameter=>`). The gateway parses these XML structures and translates them back into standard tool-call SSE events.

### Zed Shim (`zed.go`)
* **Multi-Wire Proxy**: Zed's cloud (`cloud.zed.dev/completions`) accepts requests written in the native API of the model's underlying provider (Anthropic Messages, OpenAI Responses, xAI Chat Completions, Gemini GenerateContent).
* **Request Adaptation**: `zedRequest()` inspects the underlying vendor protocol, strips or adjusts unsupported fields, and ensures required parameters like `is_error` are populated on tool results.

Sources: [internal/gateway/desktop_test.go:124-139]()

---

## 5. Google Code Assist & Antigravity Envelopes

The Google Code Assist and Antigravity shims (`google.go`) manage envelope wrapping for Gemini-class endpoints [internal/provider/google.go:3-15]().

* **Antigravity Cloaking**: Specific system prompts trigger 429 resource exhaustion responses on Antigravity regardless of remaining quota. Inspection routines check system messages against blocked strings, inserting zero-width spaces (`\u200b`) after the first letter of matching lines to bypass vendor filters while remaining readable by the underlying model [internal/provider/google.go:84-118]().
* **Envelope Translation**: Formats unified request structures into Google Cloud Code Assist envelopes (`{model, project, request}`) and handles thought signatures [internal/provider/google.go:47-82]().

Sources: [internal/provider/google.go:1-170](), [internal/provider/google_test.go:45-89]()

---

## 6. AWS Bedrock & Claude Desktop Wire Compatibility

### Claude Desktop Shim (`desktop.go`)
* **Vendor Validation (`desktopAccepts`)**: Claude Desktop checks model identifiers against strict regex rules (`desktopDenied`, `desktopTier`, `desktopWords`) to ensure only Anthropic-compatible models are exposed [internal/gateway/desktop.go:36-57]().
* **Aliasing Non-Anthropic Models (`claudeLooking`, `aliasFor`)**: Non-Claude models (DeepSeek, Kimi, GPT, etc.) are rewritten using hashed aliases so Claude Desktop accepts them while preserving upstream execution mapping [internal/gateway/desktop.go:118-152]().
* **Thinking Effort Mappings**: Recognizes reasoning-level markers (`mythos-magpie-<n>`) to expose native thinking-effort pickers in Claude Desktop [internal/gateway/desktop.go:118-121]().

Title: "Claude Desktop Model Filtering & Aliasing Flow"
```mermaid
graph TD
    GetModels["GET /v1/models"] --> FilterCheck["desktopAccepts(id)"]
    FilterCheck -->|Matches Anthropic Tier| PassThrough["Expose Model ID directly"]
    FilterCheck -->|Matches Denied Vendor| RewriteAlias["aliasFor(id) -> desktopAlias + hash"]
    RewriteAlias --> RegisterAlias["aliased(asked) -> original mapping"]
    RegisterAlias --> ServeDesktop["Serve model payload to Claude Desktop"]
```
Sources: [internal/gateway/desktop.go:36-152](), [internal/gateway/desktop_test.go:59-120]()

---

## 7. Command Code Plan Shim & Cline Integration

### Command Code Shim (`commandcode.go`)
* **Endpoint**: `POST /alpha/generate` handles execution of memory parameters, environment state, and working directories without standard Provider APIs.
* **Streaming Line Decoder**: Processes newline-delimited JSON response lines representing text deltas, reasoning blocks, and tool calls.

### Cline Provider Integration (`provider/cline.go`)
* **Headers & Recommendations**: Appends Cline desktop client headers (`X-CLIENT-TYPE: cline-desktop`, `X-CLIENT-VERSION`) to access recommendations and free model feeds.
* **Free vs Paid Routing**: Resolves recommended free models separately from standard quota rules.

Sources: [internal/gateway/desktop_probe_test.go:36-84]()

---

# Page: Media, Search & Extras

# Media, Search & Extras

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/backup/search_api_test.go](internal/backup/search_api_test.go)
- [internal/catalog/live_ark_test.go](internal/catalog/live_ark_test.go)
- [internal/catalog/public.go](internal/catalog/public.go)
- [internal/catalog/serves_test.go](internal/catalog/serves_test.go)
- [internal/cli/search_cli.go](internal/cli/search_cli.go)
- [internal/cli/search_cli_test.go](internal/cli/search_cli_test.go)
- [internal/gateway/audio_input_test.go](internal/gateway/audio_input_test.go)
- [internal/gateway/budget_plugin_test.go](internal/gateway/budget_plugin_test.go)
- [internal/gateway/claude_cut_stream_test.go](internal/gateway/claude_cut_stream_test.go)
- [internal/gateway/codex_images.go](internal/gateway/codex_images.go)
- [internal/gateway/codex_images_test.go](internal/gateway/codex_images_test.go)
- [internal/gateway/codex_images_timing_test.go](internal/gateway/codex_images_timing_test.go)
- [internal/gateway/codex_turnstate.go](internal/gateway/codex_turnstate.go)
- [internal/gateway/continuation.go](internal/gateway/continuation.go)
- [internal/gateway/continuation_test.go](internal/gateway/continuation_test.go)
- [internal/gateway/decisions.go](internal/gateway/decisions.go)
- [internal/gateway/decisions_systemone.go](internal/gateway/decisions_systemone.go)
- [internal/gateway/decisions_systemone_test.go](internal/gateway/decisions_systemone_test.go)
- [internal/gateway/decisions_test.go](internal/gateway/decisions_test.go)
- [internal/gateway/draw.go](internal/gateway/draw.go)
- [internal/gateway/draw_test.go](internal/gateway/draw_test.go)
- [internal/gateway/embeddings.go](internal/gateway/embeddings.go)
- [internal/gateway/embeddings_test.go](internal/gateway/embeddings_test.go)
- [internal/gateway/held_own_test.go](internal/gateway/held_own_test.go)
- [internal/gateway/held_report.go](internal/gateway/held_report.go)
- [internal/gateway/held_report_test.go](internal/gateway/held_report_test.go)
- [internal/gateway/kind_group_test.go](internal/gateway/kind_group_test.go)
- [internal/gateway/media_group.go](internal/gateway/media_group.go)
- [internal/gateway/reply_lang.go](internal/gateway/reply_lang.go)
- [internal/gateway/reply_lang_test.go](internal/gateway/reply_lang_test.go)
- [internal/gateway/responses_ws.go](internal/gateway/responses_ws.go)
- [internal/gateway/responses_ws_mem_test.go](internal/gateway/responses_ws_mem_test.go)
- [internal/gateway/responses_ws_test.go](internal/gateway/responses_ws_test.go)
- [internal/gateway/search.go](internal/gateway/search.go)
- [internal/gateway/search_api.go](internal/gateway/search_api.go)
- [internal/gateway/search_api_log_test.go](internal/gateway/search_api_log_test.go)
- [internal/gateway/search_api_test.go](internal/gateway/search_api_test.go)
- [internal/gateway/search_archive.go](internal/gateway/search_archive.go)
- [internal/gateway/search_choice_test.go](internal/gateway/search_choice_test.go)
- [internal/gateway/search_codex.go](internal/gateway/search_codex.go)
- [internal/gateway/search_codex_test.go](internal/gateway/search_codex_test.go)
- [internal/gateway/search_glm.go](internal/gateway/search_glm.go)
- [internal/gateway/search_kimi.go](internal/gateway/search_kimi.go)
- [internal/gateway/search_mcp.go](internal/gateway/search_mcp.go)
- [internal/gateway/search_native.go](internal/gateway/search_native.go)
- [internal/gateway/search_native_test.go](internal/gateway/search_native_test.go)
- [internal/gateway/search_plugin_test.go](internal/gateway/search_plugin_test.go)
- [internal/gateway/search_scope_test.go](internal/gateway/search_scope_test.go)
- [internal/gateway/search_signin.go](internal/gateway/search_signin.go)
- [internal/gateway/search_test.go](internal/gateway/search_test.go)
- [internal/gateway/search_workbuddy.go](internal/gateway/search_workbuddy.go)
- [internal/gateway/search_workbuddy_test.go](internal/gateway/search_workbuddy_test.go)
- [internal/gateway/searchopts.go](internal/gateway/searchopts.go)
- [internal/gateway/socket_turn_body_test.go](internal/gateway/socket_turn_body_test.go)
- [internal/gateway/testdata/codex-image-search.json](internal/gateway/testdata/codex-image-search.json)
- [internal/gateway/testdata/volcengine_web_search.json](internal/gateway/testdata/volcengine_web_search.json)
- [internal/gateway/testdata/wsa_searchpro.json](internal/gateway/testdata/wsa_searchpro.json)
- [internal/gateway/testdata/wsa_searchpro_apikey.json](internal/gateway/testdata/wsa_searchpro_apikey.json)
- [internal/gateway/title_link.go](internal/gateway/title_link.go)
- [internal/gateway/title_link_test.go](internal/gateway/title_link_test.go)
- [internal/gateway/tool_loop.go](internal/gateway/tool_loop.go)
- [internal/gateway/tool_loop_test.go](internal/gateway/tool_loop_test.go)
- [internal/gateway/unrouted.go](internal/gateway/unrouted.go)
- [internal/gateway/unrouted_body_test.go](internal/gateway/unrouted_body_test.go)
- [internal/gateway/unrouted_test.go](internal/gateway/unrouted_test.go)
- [internal/gateway/unrouted_upload_bounds_test.go](internal/gateway/unrouted_upload_bounds_test.go)
- [internal/gateway/unrouted_upload_test.go](internal/gateway/unrouted_upload_test.go)
- [internal/gateway/usage_cache_partial_test.go](internal/gateway/usage_cache_partial_test.go)
- [internal/gateway/usage_cache_rounds_test.go](internal/gateway/usage_cache_rounds_test.go)
- [internal/gateway/usage_cache_zero_split_test.go](internal/gateway/usage_cache_zero_split_test.go)
- [internal/gateway/video.go](internal/gateway/video.go)
- [internal/gateway/video_custom_test.go](internal/gateway/video_custom_test.go)
- [internal/gateway/video_sora_test.go](internal/gateway/video_sora_test.go)
- [internal/gateway/video_test.go](internal/gateway/video_test.go)
- [internal/gateway/vision.go](internal/gateway/vision.go)
- [internal/gateway/vision_cache.go](internal/gateway/vision_cache.go)
- [internal/gateway/vision_cache_test.go](internal/gateway/vision_cache_test.go)
- [internal/gateway/vision_cache_unix_test.go](internal/gateway/vision_cache_unix_test.go)
- [internal/gateway/vision_dedupe_test.go](internal/gateway/vision_dedupe_test.go)
- [internal/gateway/vision_fallback_test.go](internal/gateway/vision_fallback_test.go)
- [internal/gateway/vision_test.go](internal/gateway/vision_test.go)
- [internal/gateway/voyage_test.go](internal/gateway/voyage_test.go)
- [internal/gui/assets/plugins/search/settings.js](internal/gui/assets/plugins/search/settings.js)
- [internal/gui/search_key_test.go](internal/gui/search_key_test.go)
- [internal/gui/tests/account-refresh.test.cjs](internal/gui/tests/account-refresh.test.cjs)
- [internal/gui/tests/editor-advanced-align.test.cjs](internal/gui/tests/editor-advanced-align.test.cjs)
- [internal/gui/tests/routing-bodies.test.cjs](internal/gui/tests/routing-bodies.test.cjs)
- [internal/gui/tests/routing-day-tallies.test.cjs](internal/gui/tests/routing-day-tallies.test.cjs)
- [internal/gui/tests/routing-request-metrics.test.cjs](internal/gui/tests/routing-request-metrics.test.cjs)
- [internal/gui/tests/routing-sessions.test.cjs](internal/gui/tests/routing-sessions.test.cjs)
- [internal/gui/tests/search-api.test.cjs](internal/gui/tests/search-api.test.cjs)
- [internal/gui/tests/search-order.test.cjs](internal/gui/tests/search-order.test.cjs)
- [internal/gui/tests/searcher-pick.test.cjs](internal/gui/tests/searcher-pick.test.cjs)
- [internal/gui/tests/vision-instead.test.cjs](internal/gui/tests/vision-instead.test.cjs)
- [internal/provider/decide_openrouter_variant_test.go](internal/provider/decide_openrouter_variant_test.go)
- [internal/provider/multiproto_paged_test.go](internal/provider/multiproto_paged_test.go)
- [internal/provider/openrouter_drawers_test.go](internal/provider/openrouter_drawers_test.go)
- [internal/provider/public_drawers_test.go](internal/provider/public_drawers_test.go)
- [internal/provider/search_api.go](internal/provider/search_api.go)
- [internal/provider/testdata/openrouter_models_image_2026-11-14.json](internal/provider/testdata/openrouter_models_image_2026-11-14.json)
- [internal/usage/search_calls_test.go](internal/usage/search_calls_test.go)

</details>



## Purpose and Scope
This page documents the auxiliary capabilities of the Magpie gateway, focusing on image generation and editing (`internal/gateway/draw.go`, `internal/imagemcp/imagemcp.go`) [internal/gateway/draw.go:29-30], image vision recognition (`internal/gateway/vision.go`) [internal/gateway/vision.go:23-28], video generation (`internal/gateway/video.go`) [internal/gateway/video.go:31-36], web search interception and routing (`internal/gateway/search.go`, `internal/gateway/search_api.go`) [internal/gateway/search.go:25-33, internal/gateway/search_api.go:29-32], vector embeddings / reranking retrieval APIs (`internal/gateway/embeddings.go`) [internal/gateway/embeddings.go:23-28], and continuation/unrouted request handling (`internal/gateway/continuation.go`, `internal/gateway/unrouted.go`) [internal/gateway/continuation.go:3-17, internal/gateway/unrouted.go:25-50]. These subsystems extend the local proxy beyond standard text-based chat completions to handle multimodal inputs, cross-vendor search tool translation, asynchronous video tasks, specialized retrieval pipelines, and stream resumption.

Sources: [internal/gateway/draw.go:29-30](), [internal/gateway/search.go:25-33](), [internal/gateway/search_api.go:29-32](), [internal/gateway/video.go:31-36](), [internal/gateway/vision.go:23-28](), [internal/gateway/embeddings.go:23-28](), [internal/gateway/continuation.go:3-17](), [internal/gateway/unrouted.go:25-50]()

---

## 1. Image Generation, Editing & MCP Subsystem
Magpie exposes standard OpenAI-compatible image endpoints (`/v1/images/generations` and `/v1/images/edits`) [internal/gateway/draw.go:29-30] and normalizes requests across multiple backend vendors (OpenAI, Anthropic, Gemini, Grok, and custom providers). Furthermore, the `imagemcp` package implements a stdio MCP server (`magpie mcp image`) allowing agents to invoke image and video generation tools directly [internal/imagemcp/imagemcp.go:1-8].

### Resolution and Selection Logic
When a client submits an image generation request without an explicit model parameter, Magpie resolves a default drawer via `drawer()` and `AutoDrawer()` [internal/gateway/draw.go:87-99]:
- **Settings Override**: If `settings.Load().ImageGen` is explicitly set to a valid provider/model, that model is chosen [internal/gateway/draw.go:88-96].
- **AutoDrawer**: If unset, Magpie scans active providers, filtering for available drawer models and selecting an appropriate candidate [internal/gateway/draw.go:97-98].

Model resolution is handled by `resolveDrawing(id string)`, which checks if the model identifier contains a provider scope (`<provider>/<model>`) or queries all active providers for matching capabilities [internal/gateway/draw.go:161-195]:

```go
func resolveDrawing(id string) (provider.Provider, string, bool) {
	if provider.IsGroupRef(id) {
		if _, ms, ok := drawingMembers(id); ok {
			for _, m := range ms {
				if drawsModel(m.Provider, m.Model) {
					return m.Provider, m.Model, true
				}
			}
		}
		return provider.Resolve(id)
	}
	if strings.Contains(id, "/") {
		return provider.Resolve(id)
	}
	for _, p := range provider.All() {
		if !p.On() || p.DecideOnly() {
			continue
		}
		for _, m := range Drawers(p) {
			if m.ID == id {
				return p, m.ID, true
			}
		}
	}
    // ...
}
```[internal/gateway/draw.go:161-195]

### Vendor-Specific Drawers
- **Codex Drawers**: ChatGPT accounts leverage dedicated models like `gpt-image-2` via the Codex backend [internal/gateway/draw.go:198-200].
- **Grok Drawers**: Grok subscriptions use `grok-imagine-image` through the Grok Build image generation tool [internal/gateway/draw.go:195].
- **Chat Modalities**: Models that do not feature dedicated image endpoints are invoked via standard chat completions with `modalities` parameters [internal/gateway/draw.go:32-37].

Sources: [internal/gateway/draw.go:29-200](), [internal/imagemcp/imagemcp.go:1-8]()

---

## 2. Image Recognition & Vision Subsystem
When a model that cannot see images receives visual inputs, Magpie automatically describes each image using a designated vision model (configured via Settings or `AutoVision()`) and substitutes the description into the prompt text across turns and tool results [internal/gateway/vision.go:23-28].

### Key Vision Functions & Flow
- `seer()`: Resolves the active vision model or falls back to `AutoVision()` [internal/gateway/vision.go:122-134].
- `blindTo(pid, model string, in *bool)`: Determines whether a model lacks native vision capabilities based on overrides or served model lists [internal/gateway/vision.go:105-115].
- `visionSystem`: A comprehensive system prompt instructing the vision model to transcribe code, terminal outputs, error messages, UI elements, and diagrams without guessing or conversational filler [internal/gateway/vision.go:60-66].

Sources: [internal/gateway/vision.go:23-134]()

---

## 3. Video Generation Subsystem
Magpie exposes asynchronous video generation capabilities via OpenAI-compatible endpoints (`POST /v1/videos`, `GET /v1/videos/{id}`, and `GET /v1/videos/{id}/content`) [internal/gateway/video.go:31-36]. 

### Videomakers & Execution
- **Grok Video Models**: Subscriptions utilize `grok-imagine-video` and `grok-imagine-video-1.5` via the Grok Build API [internal/gateway/video.go:50-54].
- **Custom Videomakers**: Providers whose fetched model list marks a model with `"kind": "video"` are queried via their OpenAI-shaped videos API under their base URL [internal/gateway/video.go:116-126].
- **State Management**: Because video rendering takes seconds to minutes, initial requests return a job ID structured as `video_<provider>.<vendor_id>.<start_timestamp>`, allowing subsequent status polls without gateway-side persistence [internal/gateway/video.go:31-36].

Sources: [internal/gateway/video.go:31-126]()

---

## 4. Web Search API & Agent Integration
Magpie intercepts web search capabilities offered by agents (Claude Code's `WebSearch`, Codex `web_search`, and Gemini `googleSearch`) and routes them either to native search-capable backends or fallback search APIs (`search.go`, `search_api.go`, `provider/search_api.go`) [internal/gateway/search.go:25-33, internal/gateway/search_api.go:29-32, internal/provider/search_api.go:3-6].

### Search Execution Flow
1. **Self-Searching Providers**: Providers and plugins execute searches natively if supported by their API protocol (`searchesItself()`) [internal/gateway/search.go:107-131].
2. **Magpie-Injected Search**: For models lacking native search, Magpie injects a `web_search` tool definition. When the model triggers this tool, Magpie routes the search query to a designated search provider (`searcher()`), parses the results via Tavily, Brave, Exa, Firecrawl, You.com, DeepSeek, Volcengine, or Tencent Yuanbao (`provider/search_api.go`), and feeds them back into the conversation context across multiple rounds (bounded by `searchRounds`) [internal/gateway/search.go:25-37, internal/gateway/search_api.go:143-173, internal/provider/search_api.go:91-106].

Diagram: Web Search Flow
```mermaid
graph TD
    ClientReq[""ClientReq /v1/messages""] --> Parse[""gateway.searcher()""]
    Parse --> NativeCheck{""gateway.searchesItself()""}
    NativeCheck -- Yes --> ForwardNative[""Forward to provider.Provider API""]
    NativeCheck -- No --> InjectTool[""Inject web_search Tool Definition""]
    InjectTool --> ModelCall[""Server.serveChat()""]
    ModelCall --> ToolUse{""Model requested tool?""}
    ToolUse -- Yes --> RunSearch[""gateway.Server.apiSearch() / search_api.go""]
    RunSearch --> FeedBack[""Append Hit Results to Messages""]
    FeedBack --> ModelCall
    ToolUse -- No --> ReturnFinal[""Return Response to Client""]
```
Sources: [internal/gateway/search.go:25-131](), [internal/gateway/search_api.go:143-173](), [internal/provider/search_api.go:91-106]()

---

## 5. Embeddings & Rerank Subsystem
Retrieval operations (OpenAI-style vector embeddings and cross-vendor reranking) are handled via `Server.retrieve()` in `internal/gateway/embeddings.go` [internal/gateway/embeddings.go:23-28].

### Implementation Details
- **Passthrough Architecture**: Because embeddings and rerank requests do not follow chat schemas, they bypass protocol translation. Payloads are transmitted directly to the provider's OpenAI-compatible base URL combined with the requested subpath [internal/gateway/embeddings.go:23-28].
- **Timeouts & Limits**: Requests are bound by `retrieveTimeout` (3 minutes) to accommodate large batch sizes [internal/gateway/embeddings.go:19-21].
- **Token Accounting & Fallbacks**: Input tokens are tracked and logged to the central usage ledger (`usage.Saw`), supporting automatic fallback routing groups if a primary provider fails [internal/gateway/embeddings.go:102-187].

Sources: [internal/gateway/embeddings.go:19-187]()

---

## 6. Continuation & Unrouted Request Handling
Magpie implements robust error recovery and hold management for agent requests (`continuation.go`, `unrouted.go`) [internal/gateway/continuation.go:3-17, internal/gateway/unrouted.go:25-50]:
- **Stream Continuation**: If an upstream connection drops mid-stream, translated streams where upstream supports prefill are re-asked with the partial response sent back so clients receive a seamless completion [internal/gateway/continuation.go:3-17].
- **Unrouted Request Watchdog**: Unrouted requests held before dispatching are monitored against thresholds (`unroutedShow`, `unroutedUnknown`, `unroutedMost`) to prevent indefinite client hangs and surface diagnostic errors [internal/gateway/unrouted.go:33-61].

Sources: [internal/gateway/continuation.go:3-17](), [internal/gateway/unrouted.go:33-61]()

---

## 7. Subsystem Architecture & Code Entity Mapping

The following diagrams bridge natural language feature requests to concrete code entities within the Magpie codebase, mapping image generation, video creation, search tool orchestration, and embedding handlers to their respective function implementations.

Diagram 1: Natural Language to Code Entity Mapping (Gateway APIs)
```mermaid
graph TD
    NaturalLanguage[""NaturalLanguageFeatureRequest""] --> FeatureRouter{""APIEndpointRoute""}
    
    FeatureRouter -->|""/v1/images/*""| ImageGateway[""gateway.resolveDrawing() / gateway.AutoDrawer()""]
    FeatureRouter -->|""/v1/videos/*""| VideoGateway[""gateway.Videomakers() / gateway.customVideomakers()""]
    FeatureRouter -->|""/v1/messages or chat""| SearchGateway[""gateway.searcher() / gateway.searchesItself()""]
    FeatureRouter -->|""/v1/embeddings or rerank""| EmbedGateway[""gateway.Server.retrieve()""]

    ImageGateway --> DrawCode[""internal/gateway/draw.go""]
    VideoGateway --> VideoCode[""internal/gateway/video.go""]
    SearchGateway --> SearchCode[""internal/gateway/search.go""]
    EmbedGateway --> EmbedCode[""internal/gateway/embeddings.go""]

    DrawCode --> VendorDraw[""ProviderImageAPI / ChatModalities""]
    VideoCode --> VendorVideo[""Grok/Ark/CustomVideosAPI""]
    SearchCode --> VendorSearch[""searchHosts / ExternalSearchTool""]
    EmbedCode --> VendorRetrieve[""Provider /v1/embeddingsEndpoint""]
```
Sources: [internal/gateway/draw.go:1-200](), [internal/gateway/video.go:1-126](), [internal/gateway/search.go:1-131](), [internal/gateway/embeddings.go:1-187]()

Diagram 2: Natural Language to Code Entity Mapping (Search & MCP Tools)
```mermaid
graph TD
    UserSearchIntent[""NaturalLanguageWebSearch / ImageMCPRequest""] --> MCPRouter{""ToolExecutionChannel""}
    
    MCPRouter -->|Stdio MCP Server| ImageMCP[""imagemcp.server.start() / internal/imagemcp/imagemcp.go""]
    MCPRouter -->|Gateway Fallback API| ApiSearch[""gateway.Server.apiSearch() / internal/gateway/search_api.go""]
    MCPRouter -->|Vendor Search Config| ProviderSearch[""provider.SearchVendors / internal/provider/search_api.go""]

    ImageMCP --> GatewayDraw[""gateway.Drawers() / gateway.Videomakers()""]
    ApiSearch --> SearchExec[""gateway.askSearchAPIsTogether()""]
    ProviderSearch --> VendorSDK[""Tavily, Brave, Exa, Firecrawl, You, SearXNG""]
```
Sources: [internal/imagemcp/imagemcp.go:1-177](), [internal/gateway/search_api.go:143-205](), [internal/provider/search_api.go:91-106]()

---

# Page: LAN Sharing & Gateway Keys

# LAN Sharing & Gateway Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/access/access.go](internal/access/access.go)
- [internal/access/issue.go](internal/access/issue.go)
- [internal/access/limit.go](internal/access/limit.go)
- [internal/access/limit_test.go](internal/access/limit_test.go)
- [internal/budget/budget.go](internal/budget/budget.go)
- [internal/catalog/magpie_via.go](internal/catalog/magpie_via.go)
- [internal/catalog/magpie_via_test.go](internal/catalog/magpie_via_test.go)
- [internal/cli/gateway_keys_cli.go](internal/cli/gateway_keys_cli.go)
- [internal/cli/gateway_keys_cli_test.go](internal/cli/gateway_keys_cli_test.go)
- [internal/gateway/cors.go](internal/gateway/cors.go)
- [internal/gateway/cors_test.go](internal/gateway/cors_test.go)
- [internal/gateway/key_limit.go](internal/gateway/key_limit.go)
- [internal/gateway/key_limit_test.go](internal/gateway/key_limit_test.go)
- [internal/gateway/key_slots.go](internal/gateway/key_slots.go)
- [internal/gateway/key_slots_test.go](internal/gateway/key_slots_test.go)
- [internal/gateway/lan.go](internal/gateway/lan.go)
- [internal/gateway/lan_test.go](internal/gateway/lan_test.go)
- [internal/gateway/oneport.go](internal/gateway/oneport.go)
- [internal/gateway/quotas_chain_test.go](internal/gateway/quotas_chain_test.go)
- [internal/gateway/quotas_remote_holds_test.go](internal/gateway/quotas_remote_holds_test.go)
- [internal/gateway/quotas_scope.go](internal/gateway/quotas_scope.go)
- [internal/gateway/quotas_scope_test.go](internal/gateway/quotas_scope_test.go)
- [internal/gateway/readonly.go](internal/gateway/readonly.go)
- [internal/gateway/readonly_test.go](internal/gateway/readonly_test.go)
- [internal/gateway/realtime.go](internal/gateway/realtime.go)
- [internal/gateway/realtime_test.go](internal/gateway/realtime_test.go)
- [internal/gateway/remote_free_plan_test.go](internal/gateway/remote_free_plan_test.go)
- [internal/gateway/remote_magpie_via_test.go](internal/gateway/remote_magpie_via_test.go)
- [internal/gateway/remote_route_quota_test.go](internal/gateway/remote_route_quota_test.go)
- [internal/gui/app.go](internal/gui/app.go)
- [internal/gui/assets/plugins/gateway/keys.js](internal/gui/assets/plugins/gateway/keys.js)
- [internal/gui/assets/wincap.js](internal/gui/assets/wincap.js)
- [internal/gui/lightweight.go](internal/gui/lightweight.go)
- [internal/gui/mainwindow.go](internal/gui/mainwindow.go)
- [internal/gui/mainwindow_test.go](internal/gui/mainwindow_test.go)
- [internal/gui/tests/brand.test.cjs](internal/gui/tests/brand.test.cjs)
- [internal/gui/tests/cors-origins.test.cjs](internal/gui/tests/cors-origins.test.cjs)
- [internal/gui/tests/fixtures/caller-keys.cjs](internal/gui/tests/fixtures/caller-keys.cjs)
- [internal/gui/tests/gateway-key-cycle.test.cjs](internal/gui/tests/gateway-key-cycle.test.cjs)
- [internal/gui/tests/header-centre.test.cjs](internal/gui/tests/header-centre.test.cjs)
- [internal/gui/tests/usage-remote-cards.test.cjs](internal/gui/tests/usage-remote-cards.test.cjs)
- [internal/gui/web.go](internal/gui/web.go)
- [internal/gui/web_test.go](internal/gui/web_test.go)
- [internal/provider/remote_allowance.go](internal/provider/remote_allowance.go)
- [internal/provider/remote_allowance_test.go](internal/provider/remote_allowance_test.go)
- [internal/provider/remote_key_limits.go](internal/provider/remote_key_limits.go)
- [internal/provider/remote_quotas.go](internal/provider/remote_quotas.go)
- [internal/provider/remote_quotas_scope.go](internal/provider/remote_quotas_scope.go)
- [internal/provider/remote_quotas_test.go](internal/provider/remote_quotas_test.go)
- [internal/settings/origins.go](internal/settings/origins.go)
- [internal/settings/origins_test.go](internal/settings/origins_test.go)

</details>



This wiki page covers the technical architecture of Magpie's local network (LAN) sharing capabilities, access control mechanisms, caller/gateway keys with per-key quotas and model/account restrictions, remote web console hosting (`magpie web`), and daemon/service mode execution.

---

## 1. LAN Network Architecture & Access Guard (`lan.go`)

The gateway can transition from a strictly loopback-bound local proxy (`127.0.0.1`) to an interface-wide server accessible across the local network [internal/gateway/lan.go:28-33]().

### Interface Binding and Listen Address
When LAN sharing is enabled in settings (`settings.Load().LAN`), `listenAddr()` binds the gateway to all interfaces (`0.0.0.0`) on the configured port [internal/gateway/lan.go:33-38](). Otherwise, it binds to the loopback address or the host pinned by `MAGPIE_ADDR` [internal/gateway/lan.go:33-38](). 

The port is extracted via `Port()`, falling back to `settings.DefaultPort` if parsing fails [internal/gateway/lan.go:57-64]().

### Public URLs and Container Environments
When deployed inside Docker or Podman containers, local interface enumeration may return internal bridge addresses (e.g., `172.17.x.x`) unreachable by other LAN machines [internal/gateway/lan.go:130-132]() [internal/gateway/lan_test.go:150-155](). To resolve this, users can configure `MAGPIE_PUBLIC_URL` [internal/gateway/lan.go:78-100](). 

* `publicURL()` validates that the environment variable contains a well-formed HTTP/HTTPS URL without query parameters, fragments, or user credentials [internal/gateway/lan.go:78-100]().
* `ContainerAddrs()` detects container runtimes by inspecting root marker files (`.dockerenv`, `run/.containerenv`) or cgroups (`proc/1/cgroup`), indicating when `MAGPIE_PUBLIC_URL` is required [internal/gateway/lan.go:130-153]().
* `LANURLs()` returns either the explicit public URL or loops over all active, non-loopback IPv4 network interfaces to assemble valid client access URIs [internal/gateway/lan.go:155-175]().

### The `lanGuard` Middleware
All incoming HTTP requests pass through the `lanGuard` HTTP middleware [internal/gateway/lan_test.go:20-26](). It evaluates whether the client is local or remote, whether LAN sharing is active, and whether an explicit `MAGPIE_ADDR` override is set [internal/gateway/lan.go:111-118]().

Title: LAN Access Evaluation Flow (`lanGuard`)
```mermaid
graph TD
    IncomingHttpRequest["IncomingHTTPRequest"] --> lanGuard["internal/gateway/lan.go:lanGuard()"]
    lanGuard --> isRemote{"remoteKeyed() == true?"}
    isRemote -->|No| allowLoopback["Allow Loopback Request"]
    isRemote -->|Yes| lanActive{"settings.Load().LAN || OnNetwork()"}
    lanActive -->|No| closed{"MAGPIE_ADDR on network?"}
    closed -->|Yes| requireKey["Require Enabled Gateway Key"]
    closed -->|No| http403["HTTP 403: Not Shared"]
    lanActive -->|Yes| requireKey
    requireKey --> validateToken{"Valid & Enabled Key Presented?"}
    validateToken -->|Yes| allowRequest["Allow Remote Request"]
    validateToken -->|No| http401["HTTP 401: Unauthorized"]
```
Sources: [internal/gateway/lan.go:1-201](), [internal/gateway/lan_test.go:1-101]()

---

## 2. Gateway Keys, Quotas & Access Control (`access.go`, `key_models.go`, `gateway_keys_cli.go`)

Gateway keys (caller keys) provide identity-based authorization for clients connecting over the LAN or locally [internal/gateway/lan.go:23-26](). Each key can be restricted to specific models, routing groups, or underlying provider accounts [internal/access/access.go:131-185]().

### Key Structure and Storage
The `Key` struct defined in `internal/access/access.go` holds comprehensive policy and quota configuration:
* `ID` and `Name`: Unique identifier and human-readable label [internal/access/access.go:132-133]().
* `Off`: Disables the key without deleting it [internal/access/access.go:134]().
* `Secret` and `Masked`: The raw token value and its display-safe masked counterpart [internal/access/access.go:136-137]().
* `Limit` and `More`: Primary and secondary budget limits (tokens, cost caps, cache reads) across custom time windows [internal/access/access.go:139-143]().
* `Models` and `Accounts`: Strict whitelist of allowed `<provider>/<model>`, `group/<name>`, or `<provider>/<account>` identifiers [internal/access/access.go:145-151]().
* `MCP`: Whitelist for Model Context Protocol servers and tools [internal/access/access.go:153-155]().
* `ReadOnly`, `Browser`, `Expires`, `Issues`, `MaxConcurrency`: Special authorization flags governing administrative access, extension bindings, expiration timers, sub-key issuance, and request concurrency throttling [internal/access/access.go:166-185]().

### Key Restrictions and Model Filtering
When a request is evaluated, `keyHolds(r)` retrieves the calling identity from the request context [internal/gateway/lan.go:25]() [internal/gateway/key_models.go:34-43](). If the key is restricted, `keyAllowed()` filters the model catalog, and `allowedCandidates()` prunes fallback plans to exclude unauthorized models or accounts [internal/gateway/key_models.go:160-200]().

* **Model Level**: `modelAllowed()` checks if the identity permits `<provider>/<model>` [internal/gateway/key_models.go:55-58]().
* **Group Level**: `groupAllowed()` checks if the key explicitly names the group (`group/<id>`) or if all members of the routing group are allowed by the key [internal/gateway/key_models.go:71-75]().
* **Account Level**: `accountServes()` verifies that an allowed account or provider key backs the requested model [internal/gateway/key_models.go:132-158]().

Title: Key Authorization & Catalog Filtering Code Flow (`keyAllowed`)
```mermaid
graph TD
    Catalog["internal/catalog:API Catalog / Plan Candidates"] --> keyAllowed["internal/gateway/key_models.go:keyAllowed()"]
    keyAllowed --> keyHolds["internal/gateway/key_models.go:keyHolds()"]
    keyHolds --> restricted{"Identity Restricted?"}
    restricted -->|No| fullCatalog["Expose Full Catalog"]
    restricted -->|Yes| entryAllowed["internal/gateway/key_models.go:entryAllowed()"]
    entryAllowed --> isGroup{"Is Routing Group?"}
    isGroup -->|Yes| groupAllowed["internal/gateway/key_models.go:groupAllowed()"]
    isGroup -->|No| modelAllowed["internal/gateway/key_models.go:modelAllowed()"]
    groupAllowed --> accountServes["internal/gateway/key_models.go:accountServes()"]
    modelAllowed --> accountServes
    accountServes --> filteredModels["Filtered Models & Candidates"]
```
Sources: [internal/access/access.go:131-185](), [internal/gateway/key_models.go:1-200](), [internal/gui/caller_keys.go:1-101]()

### CLI Management (`gateway_keys_cli.go`)
The command-line interface exposes comprehensive key management operations through `gatewayKeysTo()` [internal/cli/gateway_keys_cli.go:24-176]():
* `magpie gateway-key list`: Outputs a tabulated view of all keys, their state, expiration, limits, model allowances, and access types [internal/cli/gateway_keys_cli.go:111-158]().
* `magpie gateway-key add <name> [--key <value>] [--read-only]`: Provisions a new key with an optional user-supplied secret or read-only restriction [internal/cli/gateway_keys_cli.go:74-101]().
* `magpie gateway-key limit <id> ...`: Configures token/cost budgets and sliding windows [internal/cli/gateway_keys_cli.go:178-190]().

Sources: [internal/cli/gateway_keys_cli.go:1-190]()

---

## 3. Browser CLI & Remote Web Interface (`web.go`, `web_cli.go`)

For headless servers, WSL environments, or SSH remote hosts where native desktop windows cannot be rendered, Magpie provides a web-based UI command via `magpie web` [internal/gui/web.go:27-30]() [internal/cli/web_cli.go:16-19]().

### Starting and Guarding the Web Interface
`StartWeb()` listens on the designated address, generating a secure bootstrap link containing a runtime authentication key (`/?k=...`) [internal/gui/web.go:68-122](). 
* `webKey()` retrieves or generates a cryptographically secure random 16-byte hex token, or reads a fixed operator key from `MAGPIE_WEB_KEY` for persistent service deployments [internal/gui/web.go:159-173]() [internal/gui/web_test.go:43-64]().
* HTTP request handlers enforce token checks, exchanging the URL query token (`k`) for an `HttpOnly`, `SameSite=Lax` session cookie, thereby protecting settings and API keys from cross-site request forgery (CSRF) [internal/gui/web.go:68-110]() [internal/gui/web_test.go:10-41]().

### CLI Execution Flags
`webCmd` parses CLI arguments [internal/cli/web_cli.go:20-38]():
* `--addr host:port`: Configures custom bind addresses (default `127.0.0.1:3430`) [internal/cli/web_cli.go:14]().
* `--lan`: Binds to all interfaces (`0.0.0.0`).
* `--no-open`: Suppresses automatic browser launch [internal/cli/web_cli.go:31]().
* `--gateway`: Forces gateway administrative mode (`gui.WebGateway`) [internal/cli/web_cli.go:33-34]().

Sources: [internal/gui/web.go:1-192](), [internal/cli/web_cli.go:1-69]()

---

## 4. Daemon & Service Mode (`daemon.go`, `daemon_cli.go`)

Magpie can run as a background system service via `magpie serve` using system service managers (`systemd` user units on Linux, `launchd` plist files on macOS) [internal/daemon/daemon.go:1-7]().

### Service Installation and Lifecycle
* `daemon.Install(Options)` verifies that no conflicting autostart is active, resolves the executable path via `self()`, widens the PATH environment to include typical tool directories (e.g., nvm/node), and writes secure unit files [internal/daemon/daemon.go:85-107]().
* `parseDaemon()` handles commands like `magpie daemon install`, `start`, `stop`, `restart`, `status`, and `web` [internal/cli/daemon_cli.go:33-97]().
* Service configuration options (`daemon.Options`) support binding web interfaces and preserving `MAGPIE_WEB_KEY` across restarts so browser sessions remain authenticated [internal/daemon/daemon.go:75-83]() [internal/cli/daemon_cli.go:103-121]().

Sources: [internal/daemon/daemon.go:1-206](), [internal/cli/daemon_cli.go:1-219]()

---

## 5. Frontend Key Management UI (`keys.js`)

The web frontend interface for gateway keys is implemented in `internal/gui/assets/plugins/gateway/keys.js` [internal/gui/assets/plugins/gateway/keys.js:1-120]().

* **State Management**: Maintains global variables `gatewayKeys`, `gatewayKeyDraft`, and `gatewayKeysBusy` to manage asynchronous state updates [internal/gui/assets/plugins/gateway/keys.js:2-10]().
* **Actions**: 
  * `loadGatewayKeys()` fetches the latest key list from `/api/caller-keys` [internal/gui/assets/plugins/gateway/keys.js:57-75]().
  * `gatewayKeyAction()` dispatches mutations to the backend API while handling race conditions and busy locks [internal/gui/assets/plugins/gateway/keys.js:108-129]().
  * `gatewayRename()` and `gatewayKeyForm()` provide inline editing controls for key labeling and creation [internal/gui/assets/plugins/gateway/keys.js:131-164]().

Sources: [internal/gui/assets/plugins/gateway/keys.js:1-164]()

---

# Page: Providers & Credentials

# Providers & Credentials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gui/tests/copilot-ghe.test.cjs](internal/gui/tests/copilot-ghe.test.cjs)
- [internal/provider/account.go](internal/provider/account.go)
- [internal/provider/codex_switch.go](internal/provider/codex_switch.go)
- [internal/provider/copilot_accounts.go](internal/provider/copilot_accounts.go)
- [internal/provider/copilot_entitlement_test.go](internal/provider/copilot_entitlement_test.go)
- [internal/provider/copilot_ghe.go](internal/provider/copilot_ghe.go)
- [internal/provider/copilot_signin.go](internal/provider/copilot_signin.go)
- [internal/provider/copilot_signin_test.go](internal/provider/copilot_signin_test.go)
- [internal/provider/copilot_usage_test.go](internal/provider/copilot_usage_test.go)
- [internal/provider/login_usage.go](internal/provider/login_usage.go)
- [internal/provider/logins.go](internal/provider/logins.go)
- [internal/provider/logins_on.go](internal/provider/logins_on.go)
- [internal/provider/quotas.go](internal/provider/quotas.go)
- [internal/provider/quotas_dedupe_test.go](internal/provider/quotas_dedupe_test.go)
- [internal/provider/side_logins.go](internal/provider/side_logins.go)
- [internal/provider/signin.go](internal/provider/signin.go)
- [internal/provider/subscription_usage.go](internal/provider/subscription_usage.go)
- [internal/provider/subscription_usage_test.go](internal/provider/subscription_usage_test.go)

</details>



The purpose of this section is to provide an overview of how `magpie` manages upstream AI model vendors, API keys, native agent credentials, presets, model exposure, and quotas [docs/subsystems/providers-accounts.md:1-10](). The system bridges coding agents to various providers through a unified configuration plane stored locally in `providers.json` [docs/subsystems/providers-accounts.md:24-25]() and session stores like `logins.json` [internal/provider/logins.go:3-10]().

As a PARENT page, this document outlines the high-level architecture. For complete technical details, consult the child pages linked below:
- [Provider Model & Storage](#3.1) — Provider struct, `providers.json`, normalization, protocols, presets, icons, import URLs and app import.
- [Accounts, Sign-In & Logins](#3.2) — OAuth PKCE sign-in, native credential reading, multi-account `logins.json`, switching, exclusions.
- [API Key Management](#3.3) — Multi-key lists, rotation, enable/disable, per-protocol keys, key allowances and sub2api windows.
- [Model Catalog](#3.4) — `models.dev` catalog sync, live fetch, model resolution, pricing, exposed/available filtering.
- [Quotas, Balances & Subscription Usage](#3.5) — Subscription quota windows, plan quotas, balance polling, quota CLI, tray quota display.
- [Vendor Integrations](#3.6) — Per-vendor provider adapters: grok, cursor, zcode, workbuddy, qoder, kiro, devin, factory, commandcode, google/antigravity, copilot; daily check-ins and migrations to plugins.
- [Model Preferences & Probing](#3.7) — `modelprefs.go` and `model_cli`, context/output overrides, efforts, provider probing/decide (protocol detection) and `test.go` connectivity checks.

---

## 3.1 Provider Model & Storage

The core configuration unit is the `provider.Provider` struct (`[internal/provider/provider.go:43-147]()`), which defines vendor identity, authentication keys, base URLs for protocols (`chat`, `responses`, `anthropic`, `gemini`), headers, and exposed models [docs/subsystems/providers-accounts.md:20](). Storage operations serialize these configurations into `providers.json` within magpie's configuration folder with strict file permissions (`0600`) [docs/subsystems/providers-accounts.md:24-25](). Presets define out-of-the-box vendor templates.

For details, see [Provider Model & Storage](#3.1).

Title: "Provider Storage and Normalization Data Flow"
```mermaid
graph TD
    User["UserCLIOrGUI"] -->|CallsSave| SaveFunc["provider.Save(p Provider)"]
    SaveFunc -->|Normalizes| Norm["provider.normalize(p)"]
    Norm -->|WritesJSON| FileStore["provider.store() -> providers.json"]
    FileStore -->|RestrictsPerms| Perms["os.Chmod(0600)"]
```
Sources: `internal/provider/provider.go:33-122`, `internal/provider/presets.go:19-62`, `docs/subsystems/providers-accounts.md:20-25`

---

## 3.2 Accounts, Sign-In & Logins

Magpie discovers and integrates native credentials from existing AI coding agents and subscriptions [docs/subsystems/providers-accounts.md:3-8](). Signed-in sessions are managed as `Account` structures attached to providers (`[internal/provider/account.go:43-116]()`), keeping user tokens synchronized with native files while supporting multi-account switching and exclusion rules through `logins.json` (`[internal/provider/logins.go:40-63]()`).

For details, see [Accounts, Sign-In & Logins](#3.2).

Title: "Agent Account Discovery to Provider Bridge"
```mermaid
graph TD
    Native["NativeAgentCredentialStores"] -->|ReadAuthFiles| AccountLoader["provider.Accounts()"]
    AccountLoader -->|DerivesAccount| ProviderMerge["provider.All()"]
    ProviderMerge -->|InjectsAccountMetadata| TargetProvider["provider.Provider{Account: a}"]
    TargetProvider -->|ResolvesCalls| Gateway["gateway.Server"]
```
Sources: `internal/provider/account.go:43-116`, `internal/provider/logins.go:40-63`, `docs/subsystems/providers-accounts.md:3-8`

---

## 3.3 API Key Management

Providers support multi-key lists, key rotation, and granular protocol-specific routing via key lists (`[docs/subsystems/providers-accounts.md:20-21]()`). Users can manage keys via the CLI or the GUI, maintaining per-key allowances, alternate authentication headers (`[docs/subsystems/providers-accounts.md:21]()`), and sub2api usage windows.

For details, see [API Key Management](#3.3).

Title: "API Key Update and Protocol Routing Flow"
```mermaid
graph TD
    CLI["magpie provider key id key"] -->|InvokesHandler| CmdHandler["providerCmd()"]
    CmdHandler -->|LooksUp| FindFunc["provider.Find(id)"]
    FindFunc -->|UpdatesField| UpdateKey["p.Key = newKey"]
    UpdateKey -->|PersistsChange| SaveFunc["provider.Save(p)"]
    SaveFunc -->|AppliesToUpstream| Wire["gateway Protocol Handler"]
```
Sources: `docs/subsystems/providers-accounts.md:20-25`, `internal/provider/authheader.go:1-50`

---

## 3.4 Model Catalog

Magpie maintains a unified model catalog synchronized with `models.dev` as well as live fetching from upstream vendor endpoints [docs/subsystems/providers-accounts.md:20](). The catalog maps raw vendor identifiers to canonical entries that agents consume, handling model resolution, pricing structures, and exposed/available filtering during proxy requests.

For details, see [Model Catalog](#3.4).

Title: "Model Catalog Resolution Architecture"
```mermaid
graph TD
    Request["AgentRequest(provider/model)"] -->|CallsResolve| ResolveFunc["provider.Resolve(ref)"]
    ResolveFunc -->|MatchesID| Catalog["provider.Catalog()"]
    Catalog -->|QueriesUpstream| LiveFetch["FetchAvailableModels()"]
    ResolveFunc -->|ReturnsUpstreamTarget| Gateway["gateway.RouteRequest()"]
```
Sources: `internal/provider/account.go:118-177`, `docs/subsystems/providers-accounts.md:20-25`

---

## 3.5 Quotas, Balances & Subscription Usage

Providers and accounts track real-time usage metrics through rolling quota windows (`[internal/provider/subscription_usage.go:28-100]()`), plan quotas, and remaining token limits (`[internal/provider/subscription_usage.go:104-144]()`). Balance polling and quota CLI commands allow monitoring subscription limits across vendors, surfacing usage data directly in the tray icon and desktop GUI.

For details, see [Quotas, Balances & Subscription Usage](#3.5).

Title: "Quota Polling and Ledger Integration"
```mermaid
graph TD
    Poll["provider.LoginUsage()"] -->|RequestsBalance| BalanceURL["SubscriptionQuota.Windows"]
    BalanceURL -->|ParsesMetrics| Ledger["internal/usage Ledger"]
    Ledger -->|UpdatesUIStatus| Tray["Tray Quota Display"]
```
Sources: `internal/provider/subscription_usage.go:28-144`, `internal/provider/login_usage.go:66-73`

---

## 3.6 Vendor Integrations

Specialized adapters handle quirks across diverse vendor implementations, including Grok, Cursor, Zcode, Workbuddy, Qoder, Kiro, Devin, Factory, CommandCode, Google/Antigravity, and GitHub Copilot (`[internal/provider/logins_on.go:28-64]()`). These adapters manage vendor-specific wire shims, request formatting, and authentication idiosyncrasies.

For details, see [Vendor Integrations](#3.6).

Title: "Vendor Adapter Routing Flow"
```mermaid
graph TD
    ClientReq["GatewayRequest"] -->|ProtocolMatch| AdapterSelector["provider.AlsoOn()"]
    AdapterSelector -->|AppliesVendorShim| VendorAPI["Vendor Specific API Endpoint"]
```
Sources: `internal/provider/logins_on.go:28-196`, `docs/subsystems/providers-accounts.md:1-25`

---

## 3.7 Model Preferences & Probing

Model preferences and command-line interfaces manage context length overrides, output limits, and reasoning efforts. Connectivity checks (`[internal/provider/test.go]()`) and automated provider probing (`decide`) dynamically detect wire protocols and verify endpoint health before routing requests.

For details, see [Model Preferences & Probing](#3.7).

Title: "Probing and Preference Application Flow"
```mermaid
graph TD
    Probe["provider.Probe()"] -->|SendsTestRequest| Connectivity["provider.TestConnection()"]
    Connectivity -->|DetectsProtocol| ProtocolDetect["gateway Protocol Detection"]
    ProtocolDetect -->|AppliesOverrides| Prefs["modelprefs.go Settings"]
```
Sources: `docs/subsystems/providers-accounts.md:20-25`

---

# Page: Provider Model & Storage

# Provider Model & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gui/fetch_ticks_keys_test.go](internal/gui/fetch_ticks_keys_test.go)
- [internal/gui/importapps.go](internal/gui/importapps.go)
- [internal/gui/importapps_test.go](internal/gui/importapps_test.go)
- [internal/gui/tests/account-models-available.test.cjs](internal/gui/tests/account-models-available.test.cjs)
- [internal/gui/tests/account-models.test.cjs](internal/gui/tests/account-models.test.cjs)
- [internal/gui/tests/import-collision.test.cjs](internal/gui/tests/import-collision.test.cjs)
- [internal/gui/tests/import-opencode.test.cjs](internal/gui/tests/import-opencode.test.cjs)
- [internal/gui/tests/key-weight-fit.test.cjs](internal/gui/tests/key-weight-fit.test.cjs)
- [internal/gui/tests/provider-discovery.test.cjs](internal/gui/tests/provider-discovery.test.cjs)
- [internal/plugin/plugin_off_listed_test.go](internal/plugin/plugin_off_listed_test.go)
- [internal/provider/import_codex.go](internal/provider/import_codex.go)
- [internal/provider/import_opencode.go](internal/provider/import_opencode.go)
- [internal/provider/import_opencode_test.go](internal/provider/import_opencode_test.go)
- [internal/provider/importapps.go](internal/provider/importapps.go)
- [internal/provider/importapps_reserved_test.go](internal/provider/importapps_reserved_test.go)
- [internal/provider/importapps_test.go](internal/provider/importapps_test.go)
- [internal/provider/importclaude_test.go](internal/provider/importclaude_test.go)
- [internal/provider/importurl.go](internal/provider/importurl.go)
- [internal/provider/importurl_test.go](internal/provider/importurl_test.go)
- [internal/provider/key_models_prefill.go](internal/provider/key_models_prefill.go)
- [internal/provider/key_models_prefill_test.go](internal/provider/key_models_prefill_test.go)
- [internal/provider/key_models_refresh.go](internal/provider/key_models_refresh.go)
- [internal/provider/key_models_refresh_test.go](internal/provider/key_models_refresh_test.go)
- [internal/provider/off_asked_nothing_test.go](internal/provider/off_asked_nothing_test.go)
- [internal/provider/presets.go](internal/provider/presets.go)
- [site/public/docs/import.html](site/public/docs/import.html)
- [site/public/docs/intent.html](site/public/docs/intent.html)
- [site/public/docs/ja/import.html](site/public/docs/ja/import.html)
- [site/public/docs/ja/intent.html](site/public/docs/ja/intent.html)
- [site/public/docs/zh/import.html](site/public/docs/zh/import.html)
- [site/public/docs/zh/intent.html](site/public/docs/zh/intent.html)
- [site/public/import.html](site/public/import.html)

</details>



### Purpose and Scope
This page documents the upstream provider model, credential storage schema, protocol abstractions, preset definitions, icon management, `magpie://` import URL parsing, and third-party app import capabilities implemented in the `internal/provider` package.

---

### The `Provider` Core Struct & Storage
Upstream vendors, AI model gateways, local servers, and authenticated agent accounts are represented uniformly by the `Provider` struct defined in `internal/provider/provider.go` [internal/provider/provider.go:33-85](). 

The configuration file resides at `~/.config/magpie/providers.json` (respecting `$XDG_CONFIG_HOME`), created with strict POSIX file permissions (`0600`) [internal/provider/provider.go:5-6,91-98,117](). Environment variables are bypassed in favor of explicit JSON management and CLI commands [internal/provider/provider.go:5-6]().

```go
type Provider struct {
	ID     string `json:"id"`
	Name   string `json:"name"`
	Icon   string `json:"icon,omitempty"`
	Preset string `json:"preset,omitempty"`
	Key    string `json:"key"`

	KeyName     string       `json:"keyName,omitempty"`
	Keys        []KeyAccount `json:"keys,omitempty"`
	KeyProtocol Protocol     `json:"keyProtocol,omitempty"`

	Chat      string `json:"chat,omitempty"`
	Responses string `json:"responses,omitempty"`
	Anthropic string `json:"anthropic,omitempty"`

	Fallback []string          `json:"fallback,omitempty"`
	Headers  map[string]string `json:"headers,omitempty"`
	Models   []string          `json:"models,omitempty"`

	Catalog string `json:"catalog,omitempty"`
	Website string `json:"website,omitempty"`
	KeysURL string `json:"keysUrl,omitempty"`

	Hidden  bool     `json:"hidden,omitempty"`
	Account *Account `json:"-"`
}
```

The persistence layer relies on helper functions `load()` and `store(f file)` to read and atomically write provider configurations [internal/provider/provider.go:100-122](). The function `All()` merges stored providers with dynamically discovered user accounts while normalizing records [internal/provider/provider.go:127-147]().

Title: "Provider Storage & Normalization Pipeline"
```mermaid
graph TD
    sub["provider.Path()"] -->|"os.ReadFile()"| loadFn["provider.load()"]
    loadFn -->|"json.Unmarshal()"| fileStruct["provider.file"]
    fileStruct -->|"normalize()"| allFn["provider.All()"]
    allFn -->|"Merge Accounts"| outList["[]Provider"]
    outList -->|"json.MarshalIndent()"| storeFn["provider.store()"]
    storeFn -->|"os.WriteFile (0600)"| sub
```
Sources: [internal/provider/provider.go:33-147]()

---

### Protocols & Normalization
Magpie defines wire protocols using the `Protocol` string type [internal/provider/provider.go:19-27]():

| Protocol Constant | Underlying API Wire Format | Notes |
| :--- | :--- | :--- |
| `Chat` | OpenAI Chat Completions (`/v1/chat/completions`) [internal/provider/test.go:39-40]() | Standard upstream compatibility |
| `Responses` | OpenAI Responses (`/v1/responses`) [internal/provider/test.go:41-43]() | Alternative OpenAI schema endpoint |
| `Anthropic` | Anthropic Messages (`/v1/messages`) [internal/provider/test.go:44-46]() | Native Anthropic schema |
| `Gemini` | Google Gemini | Served exclusively to clients; never spoken upstream [internal/provider/provider.go:26]() |

Preferred order for translation fallback chains is defined in `Protocols` [internal/provider/provider.go:29-30](). IDs are automatically slugified via `Slug(name)` which transforms names like `"My Relay"` into `"my-relay"` [internal/provider/provider.go:182-187]().

Sources: [internal/provider/provider.go:19-30](), [internal/provider/provider.go:182-187](), [internal/provider/test.go:37-47]()

---

### Presets and Regional Endpoints
Magpie ships with built-in vendor definitions ("presets") allowing users to configure providers instantly by providing only an API key [internal/provider/presets.go:3-30]().

Presets are categorized by `Kind`:
*   `KindVendor`: Official API makers (e.g., Anthropic, OpenAI, Google) [internal/provider/presets.go:14]()
*   `KindRelay`: Aggregators and API resellers (e.g., OpenRouter, Together AI) [internal/provider/presets.go:15]()
*   `KindLocal`: Local runtime daemons (e.g., Ollama, LM Studio) [internal/provider/presets.go:16]()
*   `KindRemote`: Remote magpie instances [internal/provider/presets.go:20]()

```go
type PresetDef struct {
	ID        string   `json:"id"`
	Name      string   `json:"name"`
	Icon      string   `json:"icon"`
	Kind      Kind     `json:"kind"`
	Chat      string   `json:"chat,omitempty"`
	Responses string   `json:"responses,omitempty"`
	Anthropic string   `json:"anthropic,omitempty"`
	Decide    string   `json:"decide,omitempty"`
	Catalog   string   `json:"catalog,omitempty"`
	Website   string   `json:"website,omitempty"`
	KeysURL   string   `json:"keysUrl,omitempty"`
	NoKey     bool     `json:"noKey,omitempty"`
	Sponsored bool     `json:"sponsored,omitempty"`
	Note      string   `json:"note,omitempty"`
	Regions   []Region `json:"regions,omitempty"`
}

type Region struct {
	ID        string `json:"id"`
	Name      string `json:"name"`
	Chat      string `json:"chat,omitempty"`
	Responses string `json:"responses,omitempty"`
	Anthropic string `json:"anthropic,omitempty"`
	Decide    string `json:"decide,omitempty"`
}
```
Sources: [internal/provider/presets.go:3-122]()

---

### Icon & Asset Management
Custom provider icons are stored on disk inside an `icons/` subdirectory adjacent to `providers.json` [internal/provider/icon.go:16-27](). 

*   Built-in icons use plain names (e.g., `"deepseek-color"`) [internal/provider/icon.go:18]()
*   Custom icons use the `file:` prefix (e.g., `file:0123456789abcdef.png`) [internal/provider/icon.go:18,59]()
*   `StoreIcon(data []byte)` enforces a `1 MB` ceiling (`MaxIcon`), detects image format, computes a SHA-256 hash for deduplication, and persists files with `0644` permissions [internal/provider/icon.go:21-60,78-96]()
*   `pruneIcons(f file)` sweeps unreferenced icon files older than one hour during storage operations [internal/provider/icon.go:98-116]()

Title: "Icon Storage and Deduplication Flow"
```mermaid
graph TD
    inData["StoreIcon(data)"] --> checkSize{"len(data) <= MaxIcon"}
    checkSize -->|No| errSize["Error: > 1MB"]
    checkSize -->|Yes| detect["iconExt(data)"]
    detect --> hash["SHA-256 Hash (8 bytes)"]
    hash --> saveFile["os.WriteFile (icons/)"]
    saveFile --> returnRef["file:<hash>.<ext>"]
```
Sources: [internal/provider/icon.go:16-116]()

---

### Import URLs (`magpie://`)
External apps and landing pages can provision providers instantly via custom protocol handlers using `magpie://import?` URLs [internal/provider/importurl.go:10-12](). `ParseImport(link string)` validates schemes and invokes `importFromQuery()` to construct provider configurations [internal/provider/importurl.go:54-74]().

Title: "Import URL Parsing and Resolution"
```mermaid
graph TD
    urlIn["magpie://import?preset=deepseek&key=sk-..."] --> parse["ParseImport()"]
    parse --> checkScheme["url.Parse() & Scheme Check"]
    checkScheme --> checkAction["u.Host == 'import'"]
    checkAction --> queryMap["importFromQuery()"]
    queryMap --> presetBranch{"get('preset') != ''"}
    presetBranch -->|Yes| loadPreset["FromPreset() + Region override"]
    presetBranch -->|No| parseCustom["Custom Name, Base URLs, Catalog"]
    loadPreset --> validateID["Slug() & ID Verification"]
    parseCustom --> validateID
    validateID --> assignKey["Validate Key Length & Chars"]
    assignKey --> outProvider["Provider struct"]
```
Sources: [internal/provider/importurl.go:10-183]()

---

### App Import & Third-Party Migration
Magpie can discover and import providers configured in external apps (such as CC Switch, Alma, and Claude Code settings) via the `ImportSources()` and `DiscoverSources()` functions [internal/provider/importapps.go:31-98](). 

The import process scans known configuration paths defined in `appReaders` (supporting `alma`, `agy`, `cc-switch`, `claude-code`, `codex`, and `opencode`) [internal/provider/importapps.go:79-91](), turning each record into an `AppImport` struct [internal/provider/importapps.go:43-61](). The function `settle()` compares discovered items against existing local configuration to flag them as `"new"`, `"same"` (already configured with identical endpoints and keys), or `"taken"` (ID collision) [internal/provider/importapps.go:41-55,100-124](). Users select items to import via `ImportFromApps(picks)`, which supports adding new entries, replacing existing ones, or appending secondary keys to existing providers via `KeyOf` mappings [internal/provider/importapps.go:68-73,131-181]().

Title: "Third-Party App Import & Settle Pipeline"
```mermaid
graph TD
    appReaders["appReaders table"] -->|"ImportSources()"| scanDB["os.Stat() & App Readers"]
    scanDB -->|"readAlma() / readCCSwitch()"| rawItems["[]AppImport"]
    rawItems -->|"settle()"| matchHave["Compare with have []Provider"]
    matchHave --> statusTag["Status: new, same, taken"]
    statusTag --> userPick["ImportFromApps(picks)"]
    userPick --> modeCheck{"Mode: key, replace, add"}
    modeCheck -->|Key| addKey["AddKey()"]
    modeCheck -->|Replace/Add| saveProv["Save()"]
```
Sources: [internal/provider/importapps.go:10-181]()

---

# Page: Accounts, Sign-In & Logins

# Accounts, Sign-In & Logins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/accounts_cli.go](internal/cli/accounts_cli.go)
- [internal/gui/tests/copilot-ghe.test.cjs](internal/gui/tests/copilot-ghe.test.cjs)
- [internal/gui/tests/login-import.test.cjs](internal/gui/tests/login-import.test.cjs)
- [internal/provider/account.go](internal/provider/account.go)
- [internal/provider/codex_switch.go](internal/provider/codex_switch.go)
- [internal/provider/copilot_accounts.go](internal/provider/copilot_accounts.go)
- [internal/provider/copilot_entitlement_test.go](internal/provider/copilot_entitlement_test.go)
- [internal/provider/copilot_ghe.go](internal/provider/copilot_ghe.go)
- [internal/provider/copilot_signin.go](internal/provider/copilot_signin.go)
- [internal/provider/copilot_signin_test.go](internal/provider/copilot_signin_test.go)
- [internal/provider/copilot_usage_test.go](internal/provider/copilot_usage_test.go)
- [internal/provider/login_import.go](internal/provider/login_import.go)
- [internal/provider/login_import_codexbar_test.go](internal/provider/login_import_codexbar_test.go)
- [internal/provider/login_import_cswap_test.go](internal/provider/login_import_cswap_test.go)
- [internal/provider/login_import_test.go](internal/provider/login_import_test.go)
- [internal/provider/login_usage.go](internal/provider/login_usage.go)
- [internal/provider/logins.go](internal/provider/logins.go)
- [internal/provider/logins_on.go](internal/provider/logins_on.go)
- [internal/provider/quotas.go](internal/provider/quotas.go)
- [internal/provider/quotas_dedupe_test.go](internal/provider/quotas_dedupe_test.go)
- [internal/provider/side_logins.go](internal/provider/side_logins.go)
- [internal/provider/signin.go](internal/provider/signin.go)
- [internal/provider/subscription_usage.go](internal/provider/subscription_usage.go)
- [internal/provider/subscription_usage_test.go](internal/provider/subscription_usage_test.go)
- [internal/provider/testdata/cswap_0.29.0_export.json](internal/provider/testdata/cswap_0.29.0_export.json)

</details>



## Purpose and Scope
This page details the implementation of account management, native credential discovery, interactive OAuth PKCE sign-in flows, multi-account persistence via `logins.json`, side-by-side account execution (`AlsoOn`), automated account switching, and third-party login import within the `internal/provider` subsystem. Magpie leverages credentials maintained by underlying CLI agents (such as Claude Code and Codex CLI) or acquires new ones via localized OAuth loops, offering them as unified providers through the local gateway.

Sources: `[internal/provider/account.go:3-10]`, `[internal/provider/signin.go:3-9]`, `[internal/provider/logins.go:3-10]`, `[internal/provider/logins_on.go:3-9]`, `[internal/provider/login_usage.go:3-5]`, `[internal/provider/subscription_usage.go:28-42]`, `[internal/provider/login_import.go:3-29]`

---

## 1. Native Credential Discovery & Account Model (`Account`)

Magpie does not duplicate agent authentication tokens permanently. Instead, it reads credentials directly from disk or the OS keychain where agents (Claude Code, Codex CLI, Copilot) store them `[internal/provider/account.go:5-9]`. 

The core domain entity is the `Account` struct defined in `[internal/provider/account.go:46-129]()`, which encapsulates user identity, subscription plans, and dynamic token-retrieval closures:

```go
type Account struct {
	Agent string `json:"agent"`          // the agent's id: codex, copilot
	User  string `json:"user"`           // who is signed in: an email, a GitHub login
	Plan  string `json:"plan,omitempty"` // the subscription, when the agent says

	Stream bool `json:"-"`
	Home   string `json:"-"`

	token func(ctx context.Context) (string, error)
	sign  func(ctx context.Context, req *http.Request, body []byte) error
	body  func(body []byte) []byte 
	models func() []catalog.Model
	fetch  func(ctx context.Context) ([]catalog.Model, error)
}
```
*Defined in `[internal/provider/account.go:46-86]()`.*

When a request executes against an account-backed provider, `Provider.Sign()` evaluates whether an `Account.sign` implementation exists; if so, it delegates signing logic to the account handler, otherwise falling back to standard authorization headers `[internal/provider/account.go:174-181]()`. Similarly, `Provider.Prepare()` applies backend-specific request payload adjustments (`Account.body`).

Title: Provider Signing and Account Resolution Flow bridging Code Entity Space
```mermaid
graph TD
    ClientRequest["ClientRequest"] --> ProviderSign["provider.Provider.Sign"]
    ProviderSign --> HasAccount{"Has p.Account?"}
    HasAccount -- Yes --> AccountSign["p.Account.sign()"]
    HasAccount -- No --> StandardHeaders["AuthHeaders()"]
    AccountSign --> SignedRequest["SignedHTTPRequest"]
    StandardHeaders --> SignedRequest

    subgraph CodeEntitySpace ["Code Entity Space"]
        AccountStruct["provider.Account"]
        LiveLoginFunc["provider.liveLogin"]
        ResolveFunc["provider.Resolve"]
    end

    AccountStruct -.-> AccountSign
    LiveLoginFunc -.-> HasAccount
```
*Diagram 1: Provider Signing and Account Resolution Flow bridging Code Entity Space*

Sources: `[internal/provider/account.go:43-129]`, `[internal/provider/account.go:174-181]`

---

## 2. OAuth PKCE Interactive Sign-In Flow

When an agent lacks an active session or a user explicitly triggers a sign-in via Magpie or CLI commands (`magpie accounts add`), the system executes a PKCE (Proof Key for Code Exchange) OAuth flow. The process is managed by `StartSignIn()` and tracked through `signInFlow` instances in `[internal/provider/signin.go:101-142]()`.

### Flow Mechanics
1. **Challenge Generation**: A cryptographically secure random verifier and its SHA-256 base64-encoded URL-safe code challenge are generated `[internal/provider/signin.go:101-105, 124]`.
2. **Local Loopback**: Magpie spins up a transient HTTP server on `127.0.0.1:0` (or fixed port `1455` for Codex CLI compatibility via `codexCallbackAddr`) to capture the OAuth redirect callback `[internal/provider/signin.go:38-44, 107]`.
3. **Authorization URL**: Constructs vendor-specific authorization endpoints (`codexAuthorizeURL`) with `code_challenge_method=S256` `[internal/provider/signin.go:38-42]`.
4. **State Tracking**: `signInFlow` maintains active states, enforcing concurrency and proxy selections (`netproxy.With`) `[internal/provider/signin.go:101-156]`.

```mermaid
sequenceDiagram
    participant User as "User/UI"
    participant Magpie as "provider.StartSignIn"
    participant Loopback as "http.Server (Local Loopback)"
    participant Vendor as "Vendor OAuth /authorize"

    User->>Magpie: StartSignIn(agent, opts)
    Magpie->>Magpie: Generate Verifier & S256 Challenge
    Magpie->>Loopback: Listen on TCP 127.0.0.1:port
    Magpie-->>User: Return SignInState (URL)
    User->>Vendor: Open URL in Browser & Authenticate
    Vendor->>Loopback: GET /callback?code=...&state=...
    Loopback->>Magpie: s.callback() parses auth code
    Magpie->>Vendor: Exchange code for tokens
    Vendor-->>Magpie: Access & Refresh Tokens
    Magpie->>Magpie: Persist via rememberLogins()
```
*Diagram 2: OAuth PKCE Authorization Sequence*

Sources: `[internal/provider/signin.go:37-164]`

---

## 3. Multi-Account Management & `logins.json` Persistence

To prevent repeated logins when switching accounts, Magpie caches discovered subscription profiles in a secure local file named `logins.json` protected by file locks (`loginsPath() + ".renew.lock"`) `[internal/provider/logins.go:5, 128-137]`, `[internal/provider/logins_on.go:22-26]`.

### Structure & Atomicity
* **`Login` struct**: Exposes non-sensitive account metadata (`Agent`, `User`, `Plan`, `Seen`, `Active`, `On`, `Lapsed`, `Returns`, `Token`, `Uses`) to the UI/API `[internal/provider/logins.go:43-85]`.
* **`savedLogin` struct**: Stores raw vendor-specific credential blobs (`json.RawMessage`), profile information, and stable identifiers (`ID`) `[internal/provider/logins.go:87-148]`.
* **Stable IDs (`loginID`)**: Assigns a stable hash based on agent and account user key so references remain valid across renames `[internal/provider/logins.go:88-93]`.
* **Exclusions and Hiding**: Removed agent accounts can be hidden or managed via `sideLogins` and `editSideLogin` without destroying underlying agent configuration files `[internal/provider/side_logins.go:34-171]`.

Title: Atomic Persistence Pipeline for logins.json bridging Code Entity Space
```mermaid
graph TD
    LiveLogin["provider.liveLogin()"] --> ReadAuth["Read agent auth.json / Keychain"]
    ReadAuth --> CheckValid{Valid Auth?}
    CheckValid -- Yes --> UpsertLogin["provider.upsertLogin()"]
    UpsertLogin --> WriteLogins["provider.writeLogins()"]
    WriteLogins --> TempFile["os.CreateTemp()"]
    TempFile --> ChmodFile["Chmod(0o600)"]
    ChmodFile --> RenameFile["os.Rename() -> logins.json"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        ReadLoginsFn["provider.readLogins"]
        WriteLoginsFn["provider.writeLogins"]
        SideLoginsFn["provider.sideLogins"]
        SavedLoginStruct["provider.savedLogin"]
    end

    ReadLoginsFn -.-> WriteLogins
    SideLoginsFn -.-> UpsertLogin
    SavedLoginStruct -.-> UpsertLogin
```
*Diagram 3: Atomic Persistence Pipeline for `logins.json` bridging Code Entity Space*

Sources: `[internal/provider/logins.go:39-148]`, `[internal/provider/side_logins.go:34-182]`, `[internal/provider/logins_on.go:22-26]`

---

## 4. Side-by-Side Accounts & Quota Fallback (`AlsoOn`)

Beyond switching the primary active account inside an agent's native directory, Magpie allows multiple accounts to remain active simultaneously using the `AlsoOn()` provider extension `[internal/provider/logins_on.go:3-9, 126-180]`.

### Implementation Details
* **Secondary Providers**: `AlsoOn()` iterates through remembered logins for Claude and Codex. If an account is marked as `On` (`l.On == true`) and is not currently active (`!l.Active`), it clones the primary `Provider` instance, assigns the target user identity, and overrides token retrieval closures `[internal/provider/logins_on.go:126-180]`.
* **Token Synchronization**: `savedTokenMu` coordinates token refreshes for secondary accounts across concurrent gateway requests and terminal processes to prevent token rotation race conditions `[internal/provider/logins_on.go:22-26]`.
* **Quota Tracking**: `LoginUsage()` and `loginUsageOf()` poll and cache quotas across all active and saved accounts for a given agent type, ensuring that load balancing and fallback decisions are made using real-time allowance data `[internal/provider/login_usage.go:18-127]`, `[internal/provider/subscription_usage.go:28-140]`.
* **Automatic Account Switching**: For agents like Codex where requests may not pass through Magpie directly, background routines evaluate usage thresholds (`codexNearShare`, `SpentShare`) and update active credentials automatically to prevent session blockage `[internal/provider/codex_switch.go:3-154]`.

Sources: `[internal/provider/logins_on.go:21-190]`, `[internal/provider/login_usage.go:18-182]`, `[internal/provider/subscription_usage.go:28-140]`, `[internal/provider/codex_switch.go:3-165]`

---

## 5. Login Import & CLI Account Management

Magpie supports importing accounts exported from other tools (such as CLIProxyAPI, Codex CLI `auth.json`, Claude Code `.credentials.json`, Sub2API, codexbar, and claude-swap) as well as bare refresh tokens or Claude setup tokens (`sk-ant-oat...`) `[internal/provider/login_import.go:3-82]`.

### Import Pipeline
* **`parseLoginImport`**: Inspects file contents (JSON objects/arrays or line-delimited strings), delegating to helpers like `sub2apiEntry`, `cswapEntry`, or `bareImport` to extract refresh tokens, id tokens, and metadata safely without logging secrets `[internal/provider/login_import.go:31-167]`.
* **Token Rotation**: ChatGPT/Codex accounts imported from files are immediately validated and exchanged to rotate refresh tokens securely, establishing Magpie as the sole token holder `[internal/provider/login_import.go:23-28]`.

### CLI Surface (`magpie accounts`)
Account operations are exposed via `accountsCmd` in `[internal/cli/accounts_cli.go:23-189]()`:
* `magpie accounts [agent] [--json]`: Lists discovered and saved subscriptions and their usage metrics.
* `magpie accounts add <agent>`: Triggers interactive OAuth PKCE flows or device code sign-ins.
* `magpie accounts import <agent> <file>... [--yes]`: Imports accounts from external tool exports.
* `magpie accounts switch|forget <agent> <email>`: Switches active sessions or forgets saved profiles.
* `magpie accounts alias <agent> <email> [<name>|--clear]`: Assigns local user-defined aliases to accounts.

Sources: `[internal/provider/login_import.go:3-167]`, `[internal/cli/accounts_cli.go:23-189]`

---

# Page: API Key Management

# API Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/agy_effort_test.go](internal/agent/agy_effort_test.go)
- [internal/cli/providers_balance_method_cli_test.go](internal/cli/providers_balance_method_cli_test.go)
- [internal/gateway/agy_agent_effort_test.go](internal/gateway/agy_agent_effort_test.go)
- [internal/gateway/classifier_group_hold_test.go](internal/gateway/classifier_group_hold_test.go)
- [internal/gateway/classify.go](internal/gateway/classify.go)
- [internal/gateway/classify_concurrency_test.go](internal/gateway/classify_concurrency_test.go)
- [internal/gateway/classify_failure_test.go](internal/gateway/classify_failure_test.go)
- [internal/gateway/classify_prior_test.go](internal/gateway/classify_prior_test.go)
- [internal/gateway/classify_test.go](internal/gateway/classify_test.go)
- [internal/gateway/decide.go](internal/gateway/decide.go)
- [internal/gateway/decide_group.go](internal/gateway/decide_group.go)
- [internal/gateway/decide_group_test.go](internal/gateway/decide_group_test.go)
- [internal/gateway/decide_test.go](internal/gateway/decide_test.go)
- [internal/gateway/draw_workbuddy.go](internal/gateway/draw_workbuddy.go)
- [internal/gateway/gemini_level_body.go](internal/gateway/gemini_level_body.go)
- [internal/gateway/gemini_level_body_test.go](internal/gateway/gemini_level_body_test.go)
- [internal/gateway/key_models.go](internal/gateway/key_models.go)
- [internal/gateway/key_models_test.go](internal/gateway/key_models_test.go)
- [internal/gateway/nested_classify_wait_test.go](internal/gateway/nested_classify_wait_test.go)
- [internal/gateway/notapi.go](internal/gateway/notapi.go)
- [internal/gateway/plugin_thinking_stream_test.go](internal/gateway/plugin_thinking_stream_test.go)
- [internal/gateway/rules.go](internal/gateway/rules.go)
- [internal/gateway/rules_test.go](internal/gateway/rules_test.go)
- [internal/gateway/zcode_blocked_test.go](internal/gateway/zcode_blocked_test.go)
- [internal/gui/caller_key_models_test.go](internal/gui/caller_key_models_test.go)
- [internal/gui/caller_keys.go](internal/gui/caller_keys.go)
- [internal/gui/groups_classifier_test.go](internal/gui/groups_classifier_test.go)
- [internal/gui/tests/agy-effort.test.cjs](internal/gui/tests/agy-effort.test.cjs)
- [internal/gui/tests/balance-fix.test.cjs](internal/gui/tests/balance-fix.test.cjs)
- [internal/gui/tests/balance-method.test.cjs](internal/gui/tests/balance-method.test.cjs)
- [internal/gui/tests/balance-url-first.test.cjs](internal/gui/tests/balance-url-first.test.cjs)
- [internal/gui/tests/group-classifier-failed.test.cjs](internal/gui/tests/group-classifier-failed.test.cjs)
- [internal/gui/tests/nokey-editor.test.cjs](internal/gui/tests/nokey-editor.test.cjs)
- [internal/provider/balance.go](internal/provider/balance.go)
- [internal/provider/balance_test.go](internal/provider/balance_test.go)
- [internal/provider/commandcode_key_credits_test.go](internal/provider/commandcode_key_credits_test.go)
- [internal/provider/commandcode_plan.go](internal/provider/commandcode_plan.go)
- [internal/provider/commandcode_plan_test.go](internal/provider/commandcode_plan_test.go)
- [internal/provider/decide.go](internal/provider/decide.go)
- [internal/provider/decide_test.go](internal/provider/decide_test.go)
- [internal/provider/grouprule.go](internal/provider/grouprule.go)
- [internal/provider/key_allowance.go](internal/provider/key_allowance.go)
- [internal/provider/key_quota_last_test.go](internal/provider/key_quota_last_test.go)
- [internal/provider/planquota.go](internal/provider/planquota.go)
- [internal/provider/planquota_test.go](internal/provider/planquota_test.go)
- [internal/provider/test.go](internal/provider/test.go)
- [internal/tui/routing.go](internal/tui/routing.go)

</details>



## Purpose & Scope
The API Key Management subsystem allows providers in magpie to maintain multiple API keys (e.g., personal and team keys, paid and free plans). Multiple keys can be active simultaneously: when the primary key runs out of quota or encounters rate limits, the gateway automatically rotates to the next available active key in the fallback chain. Keys can also be bound to specific communication protocols (`chat`, `responses`, `anthropic`). Additionally, key allowances, sub2api windows, concurrency limits (`LaneLimit`), and rate limits (`RPMLimit`) monitor budgets and manage request throughput for specific keys.

Sources: `[internal/provider/provider.go:61-84]()`, `[internal/provider/keys.go:1-45]()`

---

## Core Data Structures
Magpie represents secondary keys and metadata using primary structs defined in `[internal/provider/keys.go]()`:

* `KeyAccount`: Represents a saved key beyond the primary one, containing its optional display `Name`, the credential string (`Key`), an `Off` flag indicating disabled status, and an optional `Protocol` constraint.
* `KeyInfo`: Describes a key for client consumption without exposing the raw secret. It includes a SHA-256 fingerprint (`ID`), `Name`, `Masked` string, `Active` status (primary position), `On` status (in use), and `Protocol`.

Fingerprints are computed via `keyID()` / `KeyID()`, hashing the raw key string and encoding the first 5 bytes in hexadecimal.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      ProviderConfig["ProviderConfig"] --> PrimaryKeyValue["PrimaryKeyValue"]
      ProviderConfig --> SavedKeyList["SavedKeyList"]
    end
    subgraph "CodeEntitySpace"
      PrimaryKeyValue --> ProviderKey["Provider.Key"]
      SavedKeyList --> KeyAccount["KeyAccount"]
      KeyAccount --> KeyInfo["KeyInfo"]
      ProviderKey --> KeyIDFunc["KeyID"]
      KeyAccount --> KeyIDInternal["keyID"]
    end
```
Sources: `[internal/provider/keys.go:19-45]()`, `[internal/provider/keys_test.go:61-96]()`

---

## Key Ordering, Lists, and Fallback State
Providers maintain an ordered list of keys where the first key handles immediate requests. The remaining enabled keys act as an automatic fallback tier.

* `KeyList()`: Returns all keys for a provider, listing the primary key first followed by `p.Keys` `[internal/provider/keys.go:48-57]()`.
* `KeysOn()`: Filters the primary key and all items in `p.Keys` where `Off` is false, producing the ordered slice of credentials utilized during gateway fallback `[internal/provider/keys.go:59-72]()`.
* `AddKey()`: Appends a new key to the provider's collection, or designates it as the primary key if none exists `[internal/provider/keys.go:76-102]()`.

```mermaid
graph TD
    subgraph "RequestLifecycleAndFallback"
      GatewayRequest["GatewayRequest"] --> KeysOn["Provider.KeysOn"]
      KeysOn --> ActiveKey1["ActiveKey1"]
      ActiveKey1 -- "RateLimitOrQuotaExhausted" --> ActiveKey2["ActiveKey2"]
      ActiveKey2 -- "FallbackExhausted" --> ErrorOrNextProvider["ErrorOrNextProvider"]
    end
```
Sources: `[internal/provider/keys.go:48-72]()`, `[internal/provider/keys.go:76-102]()`

---

## Key Rotation and Enable/Disable Logic
Key manipulation functions enable users to reorder priority, rotate keys, or toggle individual keys on and off without deleting them.

* `UseKey()`: Promotes a targeted key reference (`keyRef`) to become the primary key (`p.Key`), pushing the former primary key down into the secondary slice while preserving its active/on state `[internal/provider/keys.go:179-196]()`.
* `SetKeyOn()`: Toggles a key's `Off` status. If the primary key is turned off, `promote()` shifts the next available enabled key into the primary position `[internal/provider/keys.go:200-236]()`. Safety checks prevent disabling or removing the final active key `[internal/provider/keys_test.go:44-49]()`.
* `RenameKey()`: Updates the descriptive name associated with a key account.

Sources: `[internal/provider/keys.go:179-236]()`, `[internal/provider/keys_test.go:25-58]()`

---

## Per-Protocol Key Binding
Relays occasionally issue distinct keys for different upstream protocols (e.g., an Anthropic-specific key versus an OpenAI-compatible chat key). 

* `SetKeyProtocol()`: Assigns a strict `Protocol` constraint (`Chat`, `Responses`, `Anthropic`) to a specific key identifier `[internal/provider/keys.go:122-140]()`.
* `WithKey()`: Narrows a `Provider` configuration down to the endpoints matching a specific `KeyAccount`'s protocol restriction `[internal/provider/keys.go:144-161]()`. If a key is restricted to `Anthropic`, non-Anthropic endpoints are blanked out on the returned instance.

Sources: `[internal/provider/keys.go:113-161]()`, `[internal/provider/keys_test.go:61-96]()`

---

## Key Allowances, Sub2api Windows & Throttling
Sub2api panels and plan keys provide usage window metrics (e.g., 5-hour, day, or 7-day limits) queried via endpoints like `/v1/usage` or plan-specific endpoints. Magpie tracks these per-key limits using `KeyAllowance` (`[internal/provider/key_allowance.go]()`), which operates independently of subscription accounts. Furthermore, concurrency limits (`LaneLimit`) and requests-per-minute limits (`RPMLimit`) govern request scheduling per key.

* `readsKeyWindows()`: Determines if a provider's key exposes individual usage windows via sub2api limits or plan quota sources `[internal/provider/key_allowance.go:48-61]()`.
* `KeyAllowance()`: Fetches cached windows or triggers an asynchronous background update (`readKeyAllowance`) if the cache age exceeds `keyAllowanceAge` (1 minute) `[internal/provider/key_allowance.go:79-111]()`.
* `sub2APIKeyLimits()`: Validates whether a key's balance URL targets a sub2api usage route (`/v1/usage`), parsing rate limits and remaining balances in USD `[internal/provider/balance.go:93-100]()`.
* `LaneLimit()`: Resolves how many concurrent requests can be out simultaneously on a given key or account, utilizing `AccountConcurrency` overrides or provider-level defaults `[internal/provider/concurrency.go:54-75]()`.
* `RPMLimit()`: Enforces a per-minute rate limit for requests sent by individual keys or accounts `[internal/provider/concurrency.go:191-199]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      KeyAllowanceCheck["KeyAllowanceCheck"] --> Sub2apiUsageQuery["Sub2apiUsageQuery"]
    end
    subgraph "CodeEntitySpace"
      Sub2apiUsageQuery --> readsKeyWindows["readsKeyWindows"]
      readsKeyWindows --> KeyAllowance["KeyAllowance"]
      KeyAllowance --> readKeyAllowance["readKeyAllowance"]
      readKeyAllowance --> keyWindows["keyWindows"]
    end
```
Sources: `[internal/provider/key_allowance.go:15-111]()`, `[internal/provider/balance.go:93-125]()`, `[internal/provider/concurrency.go:54-199]()`, `[internal/gateway/concurrency.go:29-58]()`

---

# Page: Model Catalog

# Model Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/claude_caps_test.go](internal/agent/claude_caps_test.go)
- [internal/agent/route.go](internal/agent/route.go)
- [internal/catalog/catalog.go](internal/catalog/catalog.go)
- [internal/catalog/catalog_test.go](internal/catalog/catalog_test.go)
- [internal/catalog/live.go](internal/catalog/live.go)
- [internal/catalog/live_test.go](internal/catalog/live_test.go)
- [internal/codexcat/codex_instructions.json](internal/codexcat/codex_instructions.json)
- [internal/codexcat/codex_prompt.md](internal/codexcat/codex_prompt.md)
- [internal/codexcat/codexcat.go](internal/codexcat/codexcat.go)
- [internal/codexcat/codexcat_test.go](internal/codexcat/codexcat_test.go)
- [internal/codexcat/fit_test.go](internal/codexcat/fit_test.go)
- [internal/codexcat/testdata/codex-rust-v0.166.0/models.json](internal/codexcat/testdata/codex-rust-v0.166.0/models.json)
- [internal/codexcat/testdata/codex-rust-v0.166.0/prompt.md](internal/codexcat/testdata/codex-rust-v0.166.0/prompt.md)
- [internal/gateway/codex_app_list_test.go](internal/gateway/codex_app_list_test.go)
- [internal/gateway/codex_catalog.go](internal/gateway/codex_catalog.go)
- [internal/gateway/codex_catalog_test.go](internal/gateway/codex_catalog_test.go)
- [internal/gateway/effort_test.go](internal/gateway/effort_test.go)
- [internal/gateway/newapi_no_channel_test.go](internal/gateway/newapi_no_channel_test.go)
- [internal/provider/codex_models.go](internal/provider/codex_models.go)
- [internal/provider/family_efforts_test.go](internal/provider/family_efforts_test.go)
- [internal/provider/models.go](internal/provider/models.go)
- [internal/usage/codex_used.go](internal/usage/codex_used.go)
- [internal/usage/codex_used_test.go](internal/usage/codex_used_test.go)

</details>



The Model Catalog subsystem manages model discovery, metadata synchronization from the upstream `models.dev` catalog [internal/catalog/catalog.go:1](), live queries against vendor endpoints [internal/catalog/live.go:27](), provider-level model exposure policies [internal/provider/models.go:35](), Codex-specific model cache ingestion [internal/provider/codex_models.go:37](), unified name resolution, pricing, and capability filtering.

---

## 1. The `models.dev` Upstream Catalog & Data Model

Magpie uses `models.dev` as its primary baseline metadata source for model capabilities, release dates, reasoning configurations, and pricing structures [internal/catalog/catalog.go:1]().

### Data Structures & Loading
The core schema centers around the `Model`, `Price`, and associated metadata fields defined in `internal/catalog/catalog.go` [internal/catalog/catalog.go:29](). 

*   `Model` represents an individual entry the picker can offer, capturing attributes such as `ID`, `Name`, `Provider`, `Released`, `Efforts`, `Temperature`, `Price`, `Keys`, `APIs`, `Images`, `ImageInput`, `InputModalities`, `OutputModalities`, `Context`, `MaxContext`, `Output`, `Compact`, `Fast`, `Seals`, `Tiers`, `AgentsV2`, `Draws`, and `Films` [internal/catalog/catalog.go:31-143]().
*   `Price` specifies USD costs per million tokens for input, output, cache read, cache write, and context-based billing tiers [internal/catalog/catalog.go:38]().

Diagram: Upstream Catalog Data Flow (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    "UpstreamModelsDevJSON" -->|"json.Unmarshal()"| catalogModel["internal/catalog.Model"]
    catalogModel -->|"Extract Price"| catalogPrice["internal/catalog.Price"]
    catalogPrice -->|"Parse Tiers"| catalogTier["internal/catalog.Tier"]

    subgraph "Code Entity Space"
    catalogModel
    catalogPrice
    catalogTier
    end
```
Sources: [internal/catalog/catalog.go:29-143]()

---

## 2. Live Vendor Catalog Sync & Codex Backend

Because `models.dev` can lag behind freshly released models, Magpie queries a vendor's native `/models` endpoint directly or pulls model lists from the ChatGPT backend via Codex [internal/catalog/live.go:27](), [internal/provider/codex_models.go:37]().

### Fetching & Caching Lifecycle
*   `LivePath(provider string)` resolves the file storage path for a given provider's live cache under `~/.cache/magpie/models/<provider>.json` [internal/catalog/live.go:33-35]().
*   `readLive(provider string)` loads and caches JSON payload files via `filememo.Read()`, parsing chat-compatible endpoints and mending capabilities via `mendKinds()` [internal/catalog/live.go:68-89]().
*   `LiveByID(provider, model string)` and `LiveByIDShared(provider, model string)` perform efficient lookups against cached live lists without copying the entire underlying slice [internal/catalog/live.go:164-182]().
*   `codexModels(ctx, sign)` queries `CodexBase + "/models"` using the resolved client version (`codexVersion()`) and parses the resulting payload [internal/provider/codex_models.go:37-45]().
*   `CodexLiveList(ctx)` fetches the raw JSON model list from the ChatGPT backend for local Codex daemon integration [internal/provider/codex_models.go:91-129]().

Diagram: Live Model Resolution and Fetching (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    "VendorAndChatGPTModelsEndpoint" -->|"catalog.FetchAt()"| catalogFetch["internal/catalog.readLive"]
    "ChatGPTCodexBackend" -->|"provider.codexModels()"| providerCodex["internal/provider.codexModels"]
    catalogFetch -->|"mendKinds()"| catalogMend["internal/catalog.mendKinds"]
    providerCodex -->|"parseCodexModels()"| providerParse["internal/provider.CodexLiveList"]

    subgraph "Code Entity Space"
    catalogFetch
    providerCodex
    catalogMend
    providerParse
    end
```
Sources: [internal/catalog/live.go:27-182](), [internal/provider/codex_models.go:37-129]()

---

## 3. Codex Catalog Rendering (`codexcat`)

The `codexcat` package transforms catalog entries into the precise `models.json` format expected by Codex clients [internal/codexcat/codexcat.go:1-5]().

*   `Catalog(ms []catalog.Model)` renders models using the current machine's session effort (`NewSessionEffort()`) and injects required base instructions [internal/codexcat/codexcat.go:29-32]().
*   `officialFor(own, id)` matches models against official Codex slugs using `longestPrefix()` to inherit exact prompt templates and `model_messages` [internal/codexcat/codexcat.go:66-107]().
*   `ModelDefault(levels, chosen)` computes the default reasoning level for new sessions [internal/codexcat/codexcat.go:148-155]().
*   `TakesEffort(ms, id)` determines the model's expected reasoning effort from cache entries or falls back to defaults [internal/codexcat/codexcat.go:163-173]().
*   Tool search injection enables `supports_search_tool` for models to prevent excessive token overhead from large MCP tool definitions [internal/codexcat/codexcat.go:77-111]().

Sources: [internal/codexcat/codexcat.go:1-177]()

---

## 4. Provider Model Exposure and Availability Filtering

The `Provider` struct in `internal/provider/models.go` ties together upstream catalog entries, live fetches, and user-defined picker exposures [internal/provider/models.go:1]().

### Key Methods on `Provider`
*   `Available()` returns all models known to the vendor, integrating account-specific filtering or live overrides [internal/provider/models.go:35-51]().
*   `available()` merges signed-in account models, models.dev baseline catalogs, and live cache records decorated via `catalog.Decorate()` [internal/provider/models.go:53-140]().
*   `Fetched()` and `Listed()` report timestamps for when the vendor's list was last retrieved or supplied via plugin definitions [internal/provider/models.go:174-193]().
*   `live()` retrieves the cached live list via filememo handlers `heldOf("fetched:"+p.ID, ...)` [internal/provider/models.go:195-210]().

Sources: [internal/provider/models.go:35-210]()

---

## 5. Unified Namespace and Agent Routing Options

Agents interact with Magpie through a unified namespace where every model is designated as `provider/model` to prevent naming collisions [internal/agent/route.go:16-20]().

### Catalog Entries and Resolution
*   `viaMagpie(agent, prefix)` constructs the picker option list, grouping routing groups and provider models for agent configuration rendering [internal/agent/route.go:32-34]().
*   `viaMagpieShared(agent, prefix)` caches the constructed option list using `builtOptions.shared()` to prevent excessive allocations during repetitive background polling [internal/agent/route.go:36-42]().
*   `withVia(own, agent, prefix)` joins agent-native model options with Magpie's catalog options through `joinedVia()` [internal/agent/route.go:49-55]().
*   `buildVia(agent, prefix)` constructs options fresh from `provider.CatalogFor(agent)` [internal/agent/route.go:107-165]().

Sources: [internal/agent/route.go:16-165]()

---

## 6. Pricing, Reasoning Efforts, and Capabilities

Model pricing data from `models.dev` integrates directly with request routing and usage logging [internal/catalog/catalog.go:38]().

*   `Price` structures define input, output, cache read, cache write rates, and threshold tiers [internal/catalog/catalog.go:38]().
*   Reasoning effort levels (`Efforts`, `EffortsBorrowed`) and capabilities (`Temperature`, `Images`, `Seals`, `Tiers`) are resolved dynamically or verified against vendor test fixtures [internal/catalog/catalog.go:30-143]().

Sources: [internal/catalog/catalog.go:30-143]()

---

# Page: Quotas, Balances & Subscription Usage

# Quotas, Balances & Subscription Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/wsl_hang_test.go](internal/agent/wsl_hang_test.go)
- [internal/cli/profile_rename_cli_test.go](internal/cli/profile_rename_cli_test.go)
- [internal/cli/providers_balance_method_cli_test.go](internal/cli/providers_balance_method_cli_test.go)
- [internal/gateway/window_rest_test.go](internal/gateway/window_rest_test.go)
- [internal/gui/assets/omarchy.css](internal/gui/assets/omarchy.css)
- [internal/gui/assets/profilerename.js](internal/gui/assets/profilerename.js)
- [internal/gui/gatewaymode.go](internal/gui/gatewaymode.go)
- [internal/gui/profile_rename_test.go](internal/gui/profile_rename_test.go)
- [internal/gui/tests/account-rows-fit.test.cjs](internal/gui/tests/account-rows-fit.test.cjs)
- [internal/gui/tests/balance-fix.test.cjs](internal/gui/tests/balance-fix.test.cjs)
- [internal/gui/tests/balance-method.test.cjs](internal/gui/tests/balance-method.test.cjs)
- [internal/gui/tests/balance-url-first.test.cjs](internal/gui/tests/balance-url-first.test.cjs)
- [internal/gui/tests/claude-usage-asked.test.cjs](internal/gui/tests/claude-usage-asked.test.cjs)
- [internal/gui/tests/gateway-mode.test.cjs](internal/gui/tests/gateway-mode.test.cjs)
- [internal/gui/tests/nokey-editor.test.cjs](internal/gui/tests/nokey-editor.test.cjs)
- [internal/gui/tests/profile-rename.test.cjs](internal/gui/tests/profile-rename.test.cjs)
- [internal/gui/tests/quota-caption-contrast.test.cjs](internal/gui/tests/quota-caption-contrast.test.cjs)
- [internal/gui/tests/quota-curve.test.cjs](internal/gui/tests/quota-curve.test.cjs)
- [internal/gui/tests/quota-holds.test.cjs](internal/gui/tests/quota-holds.test.cjs)
- [internal/gui/tests/routing-twin-logo.test.cjs](internal/gui/tests/routing-twin-logo.test.cjs)
- [internal/gui/tests/sidebar.test.cjs](internal/gui/tests/sidebar.test.cjs)
- [internal/gui/tests/warm-at-times.test.cjs](internal/gui/tests/warm-at-times.test.cjs)
- [internal/gui/tests/window-visibility.test.cjs](internal/gui/tests/window-visibility.test.cjs)
- [internal/gui/window_visibility_darwin_test.go](internal/gui/window_visibility_darwin_test.go)
- [internal/gui/windowvisibility.go](internal/gui/windowvisibility.go)
- [internal/gui/windowvisibility_test.go](internal/gui/windowvisibility_test.go)
- [internal/provider/balance.go](internal/provider/balance.go)
- [internal/provider/balance_test.go](internal/provider/balance_test.go)
- [internal/provider/chatgpt_same_plan.go](internal/provider/chatgpt_same_plan.go)
- [internal/provider/chatgpt_same_plan_test.go](internal/provider/chatgpt_same_plan_test.go)
- [internal/provider/claude_limits.go](internal/provider/claude_limits.go)
- [internal/provider/claude_limits_test.go](internal/provider/claude_limits_test.go)
- [internal/provider/claude_scoped_test.go](internal/provider/claude_scoped_test.go)
- [internal/provider/claude_seats_test.go](internal/provider/claude_seats_test.go)
- [internal/provider/claude_unstarted_test.go](internal/provider/claude_unstarted_test.go)
- [internal/provider/claude_usage_cli.go](internal/provider/claude_usage_cli.go)
- [internal/provider/claude_usage_fallback_test.go](internal/provider/claude_usage_fallback_test.go)
- [internal/provider/claude_usage_saved_test.go](internal/provider/claude_usage_saved_test.go)
- [internal/provider/claude_usage_test.go](internal/provider/claude_usage_test.go)
- [internal/provider/claude_usage_weekly_test.go](internal/provider/claude_usage_weekly_test.go)
- [internal/provider/claude_warmup.go](internal/provider/claude_warmup.go)
- [internal/provider/claude_warmup_test.go](internal/provider/claude_warmup_test.go)
- [internal/provider/codex_warmup.go](internal/provider/codex_warmup.go)
- [internal/provider/codex_warmup_test.go](internal/provider/codex_warmup_test.go)
- [internal/provider/commandcode_key_credits_test.go](internal/provider/commandcode_key_credits_test.go)
- [internal/provider/commandcode_plan.go](internal/provider/commandcode_plan.go)
- [internal/provider/commandcode_plan_test.go](internal/provider/commandcode_plan_test.go)
- [internal/provider/copilot_cli.go](internal/provider/copilot_cli.go)
- [internal/provider/copilot_cli_test.go](internal/provider/copilot_cli_test.go)
- [internal/provider/copilot_wsl_hang_test.go](internal/provider/copilot_wsl_hang_test.go)
- [internal/provider/fold.go](internal/provider/fold.go)
- [internal/provider/key_allowance.go](internal/provider/key_allowance.go)
- [internal/provider/key_quota_last_test.go](internal/provider/key_quota_last_test.go)
- [internal/provider/login_usage_via_test.go](internal/provider/login_usage_via_test.go)
- [internal/provider/planquota.go](internal/provider/planquota.go)
- [internal/provider/planquota_test.go](internal/provider/planquota_test.go)
- [internal/provider/quota_history.go](internal/provider/quota_history.go)
- [internal/provider/quota_history_aside_test.go](internal/provider/quota_history_aside_test.go)
- [internal/provider/quota_history_json.go](internal/provider/quota_history_json.go)
- [internal/provider/quota_history_json_test.go](internal/provider/quota_history_json_test.go)
- [internal/provider/quota_history_own_test.go](internal/provider/quota_history_own_test.go)
- [internal/provider/quota_history_test.go](internal/provider/quota_history_test.go)
- [internal/provider/quota_last.go](internal/provider/quota_last.go)
- [internal/provider/warmup_daily.go](internal/provider/warmup_daily.go)
- [internal/provider/warmup_daily_test.go](internal/provider/warmup_daily_test.go)
- [internal/provider/warmup_own_test.go](internal/provider/warmup_own_test.go)
- [internal/provider/window_holds.go](internal/provider/window_holds.go)
- [internal/sessions/wsl.go](internal/sessions/wsl.go)
- [internal/sessions/wsl_test.go](internal/sessions/wsl_test.go)
- [internal/usage/same_plan_holds_test.go](internal/usage/same_plan_holds_test.go)
- [internal/usage/window_holds.go](internal/usage/window_holds.go)
- [internal/usage/window_holds_history.go](internal/usage/window_holds_history.go)
- [internal/usage/window_holds_test.go](internal/usage/window_holds_test.go)

</details>



## Purpose and Scope
This page details the implementation of subscription quota windows, API plan allowances, balance polling, window holds, historical quota tracking, the quota CLI, and tray quota displays within the Magpie gateway architecture. Magpie maintains a unified view of vendor limits, token pools, rolling allowance periods, and financial balances across both subscription accounts and API-keyed providers.

Sources: `internal/provider/subscription_usage.go:1-137`, `internal/provider/quotas.go:1-111`

---

## 1. Subscription Quota Windows & Data Structures
Vendor-reported subscription usage relies on rolling percentage windows, reset timestamps, and model families. The core domain structures are defined in `internal/provider/subscription_usage.go` and `internal/provider/quotas.go`.

* `QuotaWindow`: Represents a single rolling allowance reported by a subscription provider, tracking used percentages, reset durations, model families, and shared pools [internal/provider/subscription_usage.go:27-75]().
* `SubscriptionQuota`: Encapsulates provider-reported allowance usage, current plans, user identification, balance strings, and historical trends [internal/provider/subscription_usage.go:79-137]().
* `Quota` and `QuotaSpan`: Public-facing API structures exposed via `--json` and the gateway REST endpoint (`GET /v1/magpie/quotas`), which normalize windows into absolute reset times and remaining percentages [internal/provider/quotas.go:54-105]().
* `Quotas(ctx)` and `Allotted(ctx)`: Concurrent fetching functions that aggregate balances, plan quotas, and subscription usage into unified cards [internal/provider/quotas.go:13-24]().

```mermaid
graph TD
    QuotasFn["Quotas(ctx) internal/provider/quotas.go:13"] --> SubscriptionUsageFn["SubscriptionUsage(ctx)"]
    QuotasFn --> PlanQuotasFn["PlanQuotas(ctx)"]
    QuotasFn --> KeyBalancesFn["KeyBalances(ctx)"]
    SubscriptionUsageFn --> SubQuota["SubscriptionQuota internal/provider/subscription_usage.go:79"]
    PlanQuotasFn --> QWindow["QuotaWindow internal/provider/subscription_usage.go:27"]
    KeyBalancesFn --> BalSrc["balanceSource internal/provider/balance.go:28"]
    SubQuota --> QuotaReportFn["QuotaReport(ctx, now) internal/provider/quotas.go:108"]
    QWindow --> QuotaReportFn
    BalSrc --> QuotaReportFn
    QuotaReportFn --> GatewayEndpoint["Gateway GET /v1/magpie/quotas"]
```
Sources: `internal/provider/subscription_usage.go:27-137`, `internal/provider/quotas.go:13-111`, `internal/provider/balance.go:28-34`

---

## 2. Plan Quotas & API Key Allowances
API-keyed plans (such as Zhipu's GLM Coding Plan, Kimi Code, OpenCode Go, Command Code plans, and MiniMax Token Plans) report usage windows directly through specific endpoint queries rather than OAuth subscription sessions [internal/provider/planquota.go:1-10]().

The `planQuotaSource` struct maps provider base URLs to parsing functions (`readZhipuPlan`, `readCommandCodePlan`, `readOpenCodeGo`) which extract rolling window percentages and `resetsAt` timestamps [internal/provider/planquota.go:27-69]().

```mermaid
graph TD
    subgraph PlanQuotaPipeline
        PlanQuotasFn["PlanQuotas(ctx) internal/provider/planquota.go"] --> PlanSrc["planQuotaSourceOf(p) internal/provider/planquota.go:37"]
        PlanSrc -->|Zhipu / Z.ai| ReadZhipu["readZhipuPlan(b) internal/provider/planquota.go:86"]
        PlanSrc -->|OpenCode Go| ReadOpenCode["readOpenCodeGo(b) internal/provider/planquota.go:155"]
        PlanSrc -->|Command Code| ReadCmd["readCommandCodePlan(b) internal/provider/planquota.go:147"]
        ReadZhipu --> QuotaWins["QuotaWindow internal/provider/subscription_usage.go:27"]
        ReadOpenCode --> QuotaWins
        ReadCmd --> QuotaWins
    end
```
Sources: `internal/provider/planquota.go:27-69`, `internal/provider/planquota.go:86-144`, `internal/provider/planquota.go:147-183`

---

## 3. Balance Polling & Key Balances
Providers operating on prepaid financial balances or usage pools are polled via `balanceSourceOf` [internal/provider/balance.go:46-87](). Known native hosts include DeepSeek, Moonshot/Kimi, OpenRouter, SiliconFlow, StepFun, Command Code, and AiHubMix.

* `balanceSource`: Defines the polling URL, response parser (`read`), and optional account-level authentication tokens (`token`) [internal/provider/balance.go:28-42]().
* `KeyBalances`: Iterates through active API keys across relay providers, querying token-specific or account-level remaining balances concurrently [internal/provider/balance.go:1-25]().

```mermaid
graph TD
    KB["KeyBalances(ctx) internal/provider/balance.go"] --> BS["balanceSourceOf(p) internal/provider/balance.go:46"]
    BS -->|DeepSeek| RDS["readDeepSeek internal/provider/balance_test.go:25"]
    BS -->|OpenRouter| ROR["readOpenRouter internal/provider/balance_test.go:30"]
    BS -->|Custom Path| RBP["readBalancePath(b, path) internal/provider/balance.go:94"]
    RDS --> RES["SubscriptionQuota.Balance internal/provider/subscription_usage.go:79"]
    ROR --> RES
    RBP --> RES
```
Sources: `internal/provider/balance.go:28-87`, `internal/provider/balance_test.go:25-30`, `internal/provider/quotas.go:13-31`

---

## 4. Window Holds & Log Reckoning
Magpie calculates subscription window "holds" (`WithWindowHolds`) by comparing the vendor's reported window utilization against local gateway logs since the window started [internal/usage/window_holds.go:22-39]().

* `holdsBounds`: Determines whether a window is eligible for log reckoning, validating that it is active, non-unlimited, and has crossed the minimum usage floor (`HoldsFloor`) [internal/usage/window_holds.go:69-93]().
* `dryRun`: Tracks periods where windows reached 0% capacity and calls were serviced via fallback credits or overages (`dryRuns`) [internal/usage/window_holds.go:95-172]().

Sources: `internal/usage/window_holds.go:22-172`, `internal/provider/subscription_usage.go:27-75`

---

## 5. Caching, Last Readings & Fallbacks
To prevent transient vendor errors (such as HTTP 429 rate limits or timeouts) from clearing usage displays or breaking routing, Magpie caches the last known allowance readings and records historical data points [internal/provider/quota_last.go:1-18]().

* `lastQuotas`: Persists provider quota snapshots to disk (`quotas.json`) so restarts retain valid allowance states and routing weights [internal/provider/quota_last.go:20-41]().
* `keepLast`: Validates incoming quota reports against passing errors (timeouts, rate limits), preserving last-known window data when endpoints fail temporarily [internal/provider/quota_last.go:59-120]().

Sources: `internal/provider/quota_last.go:20-120`

---

## 6. CLI & Tray Display
The desktop GUI and system tray menus surface real-time usage metrics. `usageState` aggregates token totals, request distributions, account breakdowns, and caller key allocations into structured JSON payloads for the frontend application (`internal/gui/usage.go`). Playwright test suites validate quota curve rendering, language localizations, and cycle selections [internal/gui/tests/quota-curve.test.cjs:1-110]().

Background polling routines trigger subscription updates to refresh status indicators, menu bar badges, and quota flap windows concurrently without blocking event loops [internal/gui/trayusage_tray.go:18-111]().

* `watchTrayUsage`: Keeps the tray's cards up to date and updates tooltip and label metadata on a regular interval (`trayUsageEvery`) [internal/gui/trayusage_tray.go:18-111]().
* `trayCellClick`: Intercepts system tray cell interactions to show detailed quota flap windows or route into the main Wails UI [internal/gui/trayusage_tray.go:115-128]().

Sources: `internal/gui/tests/quota-curve.test.cjs:1-110`, `internal/gui/trayusage_tray.go:18-129`, `internal/gui/trayusage.go:28-34`

---

# Page: Vendor Integrations

# Vendor Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/plugin-tools.md](docs/subsystems/plugin-tools.md)
- [internal/cli/plugin_points_cli_test.go](internal/cli/plugin_points_cli_test.go)
- [internal/cli/plugins_cli.go](internal/cli/plugins_cli.go)
- [internal/gateway/aistudio_model_rest_test.go](internal/gateway/aistudio_model_rest_test.go)
- [internal/gateway/cline_free_limit_test.go](internal/gateway/cline_free_limit_test.go)
- [internal/gateway/model_named_rest_test.go](internal/gateway/model_named_rest_test.go)
- [internal/gateway/zcode_trial.go](internal/gateway/zcode_trial.go)
- [internal/gateway/zcode_trial_test.go](internal/gateway/zcode_trial_test.go)
- [internal/gui/tests/reset-each-title.test.cjs](internal/gui/tests/reset-each-title.test.cjs)
- [internal/gui/tests/usage-checkin.test.cjs](internal/gui/tests/usage-checkin.test.cjs)
- [internal/provider/checkin.go](internal/provider/checkin.go)
- [internal/provider/checkin_unreadable_test.go](internal/provider/checkin_unreadable_test.go)
- [internal/provider/client_shapes_test.go](internal/provider/client_shapes_test.go)
- [internal/provider/factory.go](internal/provider/factory.go)
- [internal/provider/factory_models_test.go](internal/provider/factory_models_test.go)
- [internal/provider/factory_usage.go](internal/provider/factory_usage.go)
- [internal/provider/keep_login_as_test.go](internal/provider/keep_login_as_test.go)
- [internal/provider/logins_held_test.go](internal/provider/logins_held_test.go)
- [internal/provider/logins_shared_test.go](internal/provider/logins_shared_test.go)
- [internal/provider/migrate.go](internal/provider/migrate.go)
- [internal/provider/migrate_factory.go](internal/provider/migrate_factory.go)
- [internal/provider/migrate_handover_test.go](internal/provider/migrate_handover_test.go)
- [internal/provider/migrate_kiro.go](internal/provider/migrate_kiro.go)
- [internal/provider/migrate_lapse_test.go](internal/provider/migrate_lapse_test.go)
- [internal/provider/migrate_mimo.go](internal/provider/migrate_mimo.go)
- [internal/provider/migrate_movers_c_test.go](internal/provider/migrate_movers_c_test.go)
- [internal/provider/migrate_qoder.go](internal/provider/migrate_qoder.go)
- [internal/provider/migrate_side.go](internal/provider/migrate_side.go)
- [internal/provider/migrate_side_test.go](internal/provider/migrate_side_test.go)
- [internal/provider/migrate_test.go](internal/provider/migrate_test.go)
- [internal/provider/migrate_ux_test.go](internal/provider/migrate_ux_test.go)
- [internal/provider/migrate_workbuddy.go](internal/provider/migrate_workbuddy.go)
- [internal/provider/migrate_zcode.go](internal/provider/migrate_zcode.go)
- [internal/provider/migrate_zed.go](internal/provider/migrate_zed.go)
- [internal/provider/minimax_checkin.go](internal/provider/minimax_checkin.go)
- [internal/provider/minimax_checkin_test.go](internal/provider/minimax_checkin_test.go)
- [internal/provider/plugin_accounts.go](internal/provider/plugin_accounts.go)
- [internal/provider/plugin_checkin.go](internal/provider/plugin_checkin.go)
- [internal/provider/plugin_checkin_test.go](internal/provider/plugin_checkin_test.go)
- [internal/provider/plugin_usage.go](internal/provider/plugin_usage.go)
- [internal/provider/plugin_usage_model_window_test.go](internal/provider/plugin_usage_model_window_test.go)
- [internal/provider/plugin_usage_test.go](internal/provider/plugin_usage_test.go)
- [internal/provider/pluginsignin.go](internal/provider/pluginsignin.go)
- [internal/provider/qoder_checkin.go](internal/provider/qoder_checkin.go)
- [internal/provider/qoder_checkin_test.go](internal/provider/qoder_checkin_test.go)
- [internal/provider/qoder_tool_index_min_test.go](internal/provider/qoder_tool_index_min_test.go)
- [internal/provider/stamp_once_test.go](internal/provider/stamp_once_test.go)
- [internal/provider/test_as.go](internal/provider/test_as.go)
- [internal/provider/testdata/factory_droid_0.240.0_models.txt](internal/provider/testdata/factory_droid_0.240.0_models.txt)
- [internal/provider/testdata/factory_droid_0.241.1_gemini.txt](internal/provider/testdata/factory_droid_0.241.1_gemini.txt)
- [internal/provider/trae_checkin.go](internal/provider/trae_checkin.go)
- [internal/provider/trae_checkin_test.go](internal/provider/trae_checkin_test.go)
- [internal/provider/workbuddy.go](internal/provider/workbuddy.go)
- [internal/provider/workbuddy_checkin.go](internal/provider/workbuddy_checkin.go)
- [internal/provider/workbuddy_checkin_test.go](internal/provider/workbuddy_checkin_test.go)
- [internal/provider/zcode.go](internal/provider/zcode.go)
- [internal/provider/zcode_team.go](internal/provider/zcode_team.go)
- [internal/provider/zcode_team_test.go](internal/provider/zcode_team_test.go)
- [internal/provider/zcode_test.go](internal/provider/zcode_test.go)
- [internal/tui/checkin_test.go](internal/tui/checkin_test.go)

</details>



Per-vendor provider adapters implement native wire shims, credential discovery, and authentication flows for specialized AI coding agent subscriptions and CLI tools, including Grok, Cursor, ZCode, WorkBuddy, Qoder, Kiro, Devin, Factory, Command Code, Google/Antigravity, and Copilot. This page details their implementation, data flows, plugin migration pipelines, and check-in subsystems.

---

## 1. CLI-Backed Vendor Adapters

Several vendor integrations interface directly with local companion CLI binaries installed by proprietary coding agents. These adapters parse local process identities, manage authentication files, and inject vendor-specific request headers or overrides.

### Grok Integration
The Grok adapter targets xAI's Grok Build CLI backend (`cli-chat-proxy.grok.com`), parsing credentials stored in local JSON stores [internal/provider/grok.go:12-16](). 
- **Executable Discovery:** `GrokExecutable` resolves the binary path via `grokCandidates` checking `GROK_BIN_DIR`, `~/.grok/bin`, and the system `PATH` [internal/provider/grok.go:44-103]().
- **Credential Reader:** `readGrokCredential` reads `auth.json` from `GrokHome()` [internal/provider/grok.go:139-157]().
- **Request Shaping:** `grokBody` filters tool types and shapes request payloads for the xAI backend [internal/provider/grok.go:159-184]().

### Cursor Integration
The Cursor adapter interfaces with `cursor-agent` [internal/provider/cursor.go:12-16]().
- **Binary Resolution:** `CursorExecutable` scans for `cursor-agent` or `agent` executables [internal/provider/cursor.go:41-54]().
- **Status Probing:** `askCursorStatus` invokes `cursor-agent about --format json`, parsed via `parseCursorAbout` to extract the user email and subscription tier [internal/provider/cursor.go:84-120]().
- **Model Discovery:** `cursorModels` queries `cursor-agent models` and appends picker models via `cursorPickerModels` [internal/provider/cursor.go:133-143]().

### Devin Integration
The Devin adapter communicates with the Devin CLI and manages plugin migration state [internal/provider/migrate_side.go:18-21]().
- **Credential Store:** `DevinAuthAt` locates credentials under user state directories [internal/provider/migrate_side.go:25-25]().
- **Mover Mapping:** `movers["devin"]` configures the migration bridge to `@magpie-community/opencode-devin-auth` with version gating (`min: "0.1.45"`) [internal/provider/migrate_side.go:18-21]().

### Kiro Integration
The Kiro adapter integrates with Kiro's local storage and CLI authentication routines [internal/provider/migrate_kiro.go:12-24](). It manages session cookies and token refreshing for Kiro-specific model endpoints across multi-region AWS configurations [internal/provider/migrate_kiro.go:24-36]().

```mermaid
graph TD
    sub5["Code Entity Space"]
    GrokExec["provider.GrokExecutable"] --> GrokCand["provider.grokCandidates"]
    CursorExec["provider.CursorExecutable"] --> CursorStatus["provider.askCursorStatus"]
    DevinMover["provider.movers[devin]"] --> DevinAuth["provider.DevinAuthAt"]
    
    GrokCand --> GrokAuthFile["provider.readGrokCredential"]
    CursorStatus --> CursorParse["provider.parseCursorAbout"]
    DevinAuth --> DevinMoverOut["provider.mover.out"]

    Sources["Sources: internal/provider/grok.go:44-184, internal/provider/cursor.go:41-145, internal/provider/migrate_side.go:18-46"]
```
Sources: [internal/provider/grok.go:44-184](), [internal/provider/cursor.go:41-145](), [internal/provider/migrate_side.go:18-46]()

---

## 2. Subscription & Encrypted Store Providers

Complex desktop application integrations utilize encrypted local credential stores or proprietary polling-based OAuth flows.

### ZCode Integration
ZCode interfaces with Z.ai's GLM Coding Plan and free Start Plan [internal/provider/zcode.go:3-12]().
- **Credential Storage:** `zcodeCredentialsPath` reads `~/.zcode/v2/credentials.json` where ciphertexts are decrypted using AES-256-GCM under `zcodeSecret()` [internal/provider/zcode.go:76-102]() and `zcodeDecrypt()` [internal/provider/zcode.go:104-131]().
- **Plugin Migration:** The ZCode mover registers under `movers["zcode"]` to map credentials to `@magpie-community/opencode-zcode-auth` [internal/provider/migrate_zcode.go:20-22]().

### WorkBuddy & Check-In Pipeline
WorkBuddy integrates with Tencent's CodeBuddy plans [internal/provider/workbuddy.go:13-25]().
- **Site Definitions:** `wbCN` and `wbAI` define endpoints for domestic (`https://copilot.tencent.com`) and international builds (`https://www.workbuddy.ai`) [internal/provider/workbuddy.go:48-71]().
- **Account Structures:** `wbCreds` and `wbAccount` maintain session tokens, UID, and expiration timestamps [internal/provider/workbuddy.go:92-116]().
- **Local Store Reading:** `wbOwn` parses `<shared data>/auth/workbuddy-desktop.info` when credential protection is disabled [internal/provider/workbuddy.go:171-176]().

### Qoder Integration
Qoder and Qoder CN integrate via `internal/provider/migrate_qoder.go`, handling job token pairs, machine IDs, and daily credit allocations [internal/provider/migrate_qoder.go:11-18]().
- **Mover Registration:** `qoderMover` registers both `qoder` and `qoder-cn` providers under `@magpie-community/opencode-qoder-auth` [internal/provider/migrate_qoder.go:18-26]().

### Factory Integration
The Factory adapter interfaces with the Droid CLI and WorkOS authentication [internal/provider/migrate_factory.go:10-13]().
- **Token Management:** `movers["factory"]` extracts WorkOS access and refresh tokens, organization IDs, and regional parameters [internal/provider/migrate_factory.go:15-55]().
- **Credential Round-Tripping:** `back` deserializes plugin payloads back into native internal structures [internal/provider/migrate_factory.go:58-86]().

```mermaid
graph TD
    sub6["Code Entity Space"]
    ZCodeStore["provider.zcodeOwn"] --> ZCodeDecrypt["provider.zcodeDecrypt"]
    WBStore["provider.wbOwn"] --> WBPath["provider.wbAuthPath"]
    QoderStore["provider.qoderMover"] --> QoderPkg["provider.mover"]
    FactoryStore["provider.factoryLogins"] --> FactoryMover["provider.movers[factory]"]

    Sources2["Sources: internal/provider/zcode.go:76-131, internal/provider/workbuddy.go:123-176, internal/provider/migrate_qoder.go:18-26, internal/provider/migrate_factory.go:15-55"]
```
Sources: [internal/provider/zcode.go:76-131](), [internal/provider/workbuddy.go:123-176](), [internal/provider/migrate_qoder.go:18-26](), [internal/provider/migrate_factory.go:15-55]()

---

## 3. Native Cloud, Specialized Subscriptions & Copilot

### Command Code & Zed Integration
- **Zed Mover:** `movers["zed"]` handles account migration to `@magpie-community/opencode-zed-auth`, persisting access tokens and thread states via `zedRefresh` [internal/provider/migrate_zed.go:10-31]() and [internal/provider/migrate_zed.go:75-81]().

### Google Code Assist & Antigravity
Google integrations handle Gemini CLI and Antigravity OAuth tokens [internal/provider/google.go:3-9]().
- **App Configurations:** `geminiApp` and `antigravityApp` configure client IDs, OAuth scopes, and redirect endpoints [internal/provider/google.go:73-92]().
- **Native Account Handling:** `geminiOwnLogin` reads Gemini CLI's local credential store (`oauth_creds.json`) without mutating files [internal/provider/google.go:146-170]().

### Copilot Integration
GitHub Copilot subscriptions are managed via companion sign-in handlers, managing OAuth device flow handshakes, token persistence, and IDE extension token exchanges.

| Provider Identifier | Native Protocol | Authentication Source | Core Binary / Store |
| :--- | :--- | :--- | :--- |
| `grok` | OpenAI Responses | CLI `auth.json` | `grok` binary |
| `cursor` | Cursor API | `cursor-agent` state | `cursor-agent` binary |
| `zcode` | Anthropic-compatible | Encrypted `credentials.json` | `~/.zcode/v2/` |
| `workbuddy` | OpenAI-compatible | `workbuddy-desktop.info` | Tencent Desktop Store |
| `devin` | Devin API | `credentials.toml` | `devin` CLI |
| `factory` | Multi-vendor wire | WorkOS Device Flow | Droid CLI / Logins |
| `zed` | Zed API | Plugin Oauth / State | Zed Editor Store |
| `qoder` | Qoder Gateway | Device Token Pair | Qoder Desktop / CLI |
| `copilot` | GitHub API | OAuth Device Flow | IDE Credentials Store |
| `gemini` / `antigravity` | `codeassist` | OAuth PKCE / Token Store | `~/.gemini/` |

Sources: [internal/provider/google.go:73-170](), [internal/provider/migrate_zed.go:10-31]()

---

## 4. Daily Check-In Automation & Plugin Migrations

Magpie supports automated check-ins for providers and implements a structured migration framework (`movers` registry) to transition built-in subscription handlers into isolated community plugins (e.g., `@magpie-community/opencode-workbuddy-auth`, `@magpie-community/opencode-devin-auth`) [internal/provider/migrate.go:3-18]().

### Migration Architecture (`migrate_*.go`)
The migration framework defines `mover` structs mapped in `movers` [internal/provider/migrate_side.go:18-51](). Each mover specifies:
- `pkg`: The target npm package name for the plugin [internal/provider/migrate_side.go:19]().
- `min`: Minimum required plugin version [internal/provider/migrate_side.go:20]().
- `out`: Exports existing core accounts into plugin-compatible JSON structures [internal/provider/migrate_side.go:22-50]().
- `back`: Imports plugin sign-ins back into magpie's native storage format if rolled back or maintained [internal/provider/migrate_factory.go:58-86]().

Migration states are tracked in `Migration` structs stored persistently [internal/provider/migrate.go:93-112]() across states including `MoveMoving`, `MovePlugin`, `MovedBack`, `MoveFailed`, and `MoveRemoved` [internal/provider/migrate.go:55-64]().

### Daily Check-In Subsystems
WorkBuddy and other providers support automated daily check-ins (签到) managed by subsystems such as `internal/provider/workbuddy_checkin.go` [internal/provider/workbuddy_checkin.go:11-16]().
- **Check-in Outcomes:** `WorkBuddyCheckin` records outcomes like `CheckinClaimed`, `CheckinDone`, `CheckinIneligible`, `CheckinInactive`, `CheckinFailed`, `CheckinCaptcha`, and `CheckinOwnApp` [internal/provider/workbuddy_checkin.go:70-84]().
- **Timing and Persistence:** Check-in cadence is governed by `wbCheckinEvery` (30m) and `wbCheckinRetry` (30m) [internal/provider/workbuddy_checkin.go:54-60](), writing results to disk to prevent redundant requests per Beijing day (`beijing` zone UTC+8) [internal/provider/workbuddy_checkin.go:92-99]().

```mermaid
graph TD
    sub7["Migration & Check-in Control Plane"]
    Retiring["provider.retiring"] --> MoversRegistry["provider.movers"]
    MoversRegistry --> MigrationStruct["provider.Migration"]
    MigrationStruct --> PluginHost["plugin.Host"]
    WBCheckinLoop["provider.WorkBuddyCheckin"] --> WBOutcome["provider.CheckinClaimed"]
    PluginUsage["provider.pluginLoginQuota"] --> QuotaWin["provider.namedModelWindows"]

    SourcesMigrate["Sources: internal/provider/migrate.go:55-112, internal/provider/workbuddy_checkin.go:70-139, internal/provider/plugin_usage.go:73-129"]
```
Sources: [internal/provider/migrate.go:55-112](), [internal/provider/workbuddy_checkin.go:70-139](), [internal/provider/plugin_usage.go:73-129]()

---

# Page: Model Preferences & Probing

# Model Preferences & Probing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/agy_effort_test.go](internal/agent/agy_effort_test.go)
- [internal/gateway/agy_agent_effort_test.go](internal/gateway/agy_agent_effort_test.go)
- [internal/gateway/classifier_group_hold_test.go](internal/gateway/classifier_group_hold_test.go)
- [internal/gateway/classify.go](internal/gateway/classify.go)
- [internal/gateway/classify_concurrency_test.go](internal/gateway/classify_concurrency_test.go)
- [internal/gateway/classify_failure_test.go](internal/gateway/classify_failure_test.go)
- [internal/gateway/classify_prior_test.go](internal/gateway/classify_prior_test.go)
- [internal/gateway/classify_test.go](internal/gateway/classify_test.go)
- [internal/gateway/decide.go](internal/gateway/decide.go)
- [internal/gateway/decide_group.go](internal/gateway/decide_group.go)
- [internal/gateway/decide_group_test.go](internal/gateway/decide_group_test.go)
- [internal/gateway/decide_test.go](internal/gateway/decide_test.go)
- [internal/gateway/draw_workbuddy.go](internal/gateway/draw_workbuddy.go)
- [internal/gateway/gemini_level_body.go](internal/gateway/gemini_level_body.go)
- [internal/gateway/gemini_level_body_test.go](internal/gateway/gemini_level_body_test.go)
- [internal/gateway/key_models.go](internal/gateway/key_models.go)
- [internal/gateway/key_models_test.go](internal/gateway/key_models_test.go)
- [internal/gateway/nested_classify_wait_test.go](internal/gateway/nested_classify_wait_test.go)
- [internal/gateway/notapi.go](internal/gateway/notapi.go)
- [internal/gateway/plugin_thinking_stream_test.go](internal/gateway/plugin_thinking_stream_test.go)
- [internal/gateway/rules.go](internal/gateway/rules.go)
- [internal/gateway/rules_test.go](internal/gateway/rules_test.go)
- [internal/gateway/zcode_blocked_test.go](internal/gateway/zcode_blocked_test.go)
- [internal/gui/caller_key_models_test.go](internal/gui/caller_key_models_test.go)
- [internal/gui/caller_keys.go](internal/gui/caller_keys.go)
- [internal/gui/groups_classifier_test.go](internal/gui/groups_classifier_test.go)
- [internal/gui/tests/agy-effort.test.cjs](internal/gui/tests/agy-effort.test.cjs)
- [internal/gui/tests/group-classifier-failed.test.cjs](internal/gui/tests/group-classifier-failed.test.cjs)
- [internal/provider/decide.go](internal/provider/decide.go)
- [internal/provider/decide_test.go](internal/provider/decide_test.go)
- [internal/provider/grouprule.go](internal/provider/grouprule.go)
- [internal/provider/modelprefs.go](internal/provider/modelprefs.go)
- [internal/provider/modelprefs_test.go](internal/provider/modelprefs_test.go)
- [internal/provider/test.go](internal/provider/test.go)
- [internal/tui/routing.go](internal/tui/routing.go)

</details>



## Purpose & Scope

This page documents the internal architecture and implementation of model preferences, configuration overrides, context and output limits, reasoning efforts, pricing tariffs, and provider probing/protocol detection mechanisms within the Magpie codebase. It covers how users customize model display names, reasoning effort levels, and wire mappings, as well as how Magpie executes minimal payload probing (`Test()`) and connectivity checks against upstream providers (`internal/provider/test.go`).

---

## 1. Model Preferences & Settings Model

Magpie allows users to override model properties globally or per-provider without mutating upstream vendor catalogs or breaking downstream agent configurations. These preferences are persisted via `internal/settings` and handled by `internal/provider/modelprefs.go`.

### Key Preference Categories
* **Display Names (`ModelNames`)**: Mapped via `<provider id>/<model id>`. Preserves vendor attribution unless the custom name already includes the vendor or provider name [internal/provider/modelprefs.go:1-42]().
* **Reasoning Efforts (`ModelEfforts`)**: Restricts a model's available reasoning levels (e.g., `low`, `medium`, `high`) to a subset exposed to agents [internal/provider/modelprefs.go:26-33]().
* **Pricing & Tiers (`ModelPrices`)**: USD costs per million tokens (input, output) and custom tariffs stored in settings [internal/provider/modelprefs.go:109-157]().
* **Context & Output Overrides (`ModelContext` / `ModelOutputs`)**: Adjusts token limits presented to agents [internal/provider/modelprefs.go:1-176]().

```go
// Example reference parsing helper in internal/provider/modelprefs.go
func splitRef(ref string) (*Provider, string, error) {
	r := strings.TrimPrefix(strings.TrimSpace(ref), "magpie/")
	if IsGroupRef(r) {
		return nil, "", errors.New("that is a routing group, not a provider's model")
	}
	pid, model, ok := strings.Cut(r, "/")
	if !ok || pid == "" || model == "" {
		return nil, "", fmt.Errorf("name a model as provider/model, not %q", ref)
	}
	p, err := Find(pid)
	if err != nil {
		return nil, "", err
	}
	return p, model, nil
}
```
Sources: `internal/provider/modelprefs.go:1-176`, `internal/settings/settings.go:1-136`

---

## 2. Model CLI & Management Interface

The terminal and GUI surfaces interact with model preferences through dedicated command routines and API endpoints, ensuring configuration changes trigger downstream agent notifications (`catalog.Touched()`).

### Subcommands & Operations Table

| Operation / Command | Description | Code Entity / Function |
| :--- | :--- | :--- |
| `SetModelName(ref, name)` | Sets or resets a model display name | `internal/provider/modelprefs.go:66-77` |
| `SetModelPrice(id, p)` | Sets USD token pricing and cache rates | `internal/provider/modelprefs.go:120-157` |
| `setModelName(ref, name)` | Internal persistence mutator for display names | `internal/provider/modelprefs.go:78-107` |
| `Test(ctx)` | Executes provider connectivity and probe suite | `internal/provider/test.go:54-121` |

### Diagram: Natural Language Space to Code Entity Space — Preference Mutation Flow
```mermaid
graph TD
    UserAction["UserPreferenceUpdate"] --> ApiHandler["gui.Handler()"]
    ApiHandler --> PrefsMod["modelprefs.go:SetModelName()"]
    PrefsMod --> SplitRefFn["modelprefs.go:splitRef()"]
    SplitRefFn --> FindProvider["provider.Find()"]
    PrefsMod --> SaveSettings["settings.Save()"]
    SaveSettings --> TouchCatalog["catalog.Touched()"]
```
Sources: `internal/provider/modelprefs.go:66-107`, `internal/settings/settings.go:1-36`

---

## 3. Provider Probing, Protocol Detection & Connectivity Checks (`internal/provider/test.go`)

Magpie validates provider connectivity and protocol compliance by sending minimal, stream-enabled payload probes to each active upstream endpoint. This logic resides in `internal/provider/test.go`.

### Probe Execution Flow (`Provider.Test`)
1. **Context Initialization**: Prepares upstream routing via `p.Via(ctx)` and checks if the provider is a decision-only endpoint (`p.DecideOnly()`) [internal/provider/test.go:54-58]().
2. **Protocol Iteration**: Iterates through all protocols supported by the provider (`p.Speaks()`) [internal/provider/test.go:88-108]() and retrieves the corresponding API key (`p.testWith(proto)`) [internal/provider/test.go:95-99]().
3. **Payload Generation**: Constructs the smallest possible test payload via `tiny()` [internal/provider/test.go:125-144]() and applies vendor-specific workarounds (e.g., `clineProbe()` for Cline clients) [internal/provider/test.go:166-188]().
4. **Execution & Timing**: Dispatches the request via `probe()` with a timeout window (`testWait`) [internal/provider/test.go:75]().

```go
// Core test entry point in internal/provider/test.go
func (p Provider) Test(ctx context.Context) []Result {
	ctx = withUnreached(p.ownRequests(p.Via(ctx), probelog.KindTest))
	if p.DecideOnly() {
		return p.testDecide(ctx)
	}
	_, listErr := p.Fetch(ctx)
	if client := testClient(ctx); client != "" {
		proto := clientProto(client, p.Speaks())
		q, model, ok := p.testWith(proto)
		if why := p.TestsAs(client); why != "" {
			return []Result{{Protocol: proto, Model: model, Error: why}}
		}
		if !ok {
			return []Result{{Protocol: proto, Model: model, Error: "no key is on for this endpoint"}}
		}
		if model == "" && q.zenPublic() {
			return []Result{{Protocol: proto, Error: zenPublicNone}}
		}
		url, body := tiny(q, proto, UpstreamName(p, model))
		ctx, b := q.tested(p.loggedAs(ctx, q), url, asClient(client, proto, body))
		return []Result{probe(ctx, q, proto, url, b, model, testWait)}
	}
    // Additional conditional checks for Claude and Translated code assistants...
    return out
}
```
Sources: `internal/provider/test.go:54-121`, `internal/provider/provider.go:1-147`

### Specialized Probes (`tinyBody` & `clineProbe`)
* **Chat Protocol**: Constructs OpenAI Chat Completions payload with minimal token requirements [internal/provider/test.go:125-144]().
* **Retrieval & Embeddings**: Handles `embeddings` and `rerank` models separately via `tinyRetrieval()` [internal/provider/test.go:146-164]().
* **Cline Workarounds**: Automatically forces `stream:true` and increases token limits to prevent empty response content errors on reasoning models [internal/provider/test.go:166-188]().
Sources: `internal/provider/test.go:125-188`

### Diagram: Natural Language Space to Code Entity Space — Upstream Probing & Protocol Detection
```mermaid
graph TD
    TestEntry["Provider.Test(ctx)"] --> CheckDecide{"DecideOnly()?"}
    CheckDecide -->|Yes| TestDecide["p.testDecide(ctx)"]
    CheckDecide -->|No| CheckClient{"testClient(ctx)"}
    
    CheckClient -->|Has Client| ClientProto["clientProto()"]
    ClientProto --> TinyBuild["tiny(q, proto, model)"]
    TinyBuild --> DispatchProbe["probe(ctx, q, proto, url, b, model, testWait)"]
    
    CheckClient -->|No Client| CheckClaude{"p.isClaudeAccount()?"}
    CheckClaude -->|Yes| TestClaude["p.testClaude()"]
    CheckClaude -->|No| LoopProto["For Each Protocol in p.Speaks()"]
    
    LoopProto --> GetKey["p.testWith(proto)"]
    GetKey --> BuildTiny["tiny(q, proto, model)"]
    BuildTiny --> CheckCline{"q.IsCline()?"}
    CheckCline -->|Yes| ClineFix["clineProbe(body)"]
    CheckCline -->|No| DispatchProbe
    ClineFix --> DispatchProbe
    
    DispatchProbe --> ResultStruct["Result{Protocol, OK, Status, Millis, Error}"]
```
Sources: `internal/provider/test.go:54-121`, `internal/provider/provider.go:1-147`

---

# Page: Routing Groups & Intent Routing

# Routing Groups & Intent Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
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

</details>



This page provides a high-level overview of magpie's routing groups, multi-provider load balancing, intent-based classification rules, and live telemetry trace visualization. Magpie unifies multiple provider endpoints and keys into logical routing groups (`[internal/provider/group.go:1-22]()`), evaluates conversational intent via small decider models (`[internal/gateway/rules.go:1-20]()`), and records routing decisions for real-time inspection in the desktop GUI (`[internal/gui/assets/plugins/routing/client.js:1-17]()`).

For deep technical details, see the child pages:
- [Group Model & Routing Modes](#4.1) — provider/group.go, routing.go — smart/order/rotate/usage/pace weighing, affinity, sink, fast mode, auto groups, groups CLI and GUI API.
- [Rules & Intent Deciders](#4.2) — gateway/rules.go, classify.go, decide.go, group rules parsing, intent routing with a small decider model, TUI routing view.
- [Routing Trace & Telemetry UI](#4.3) — gateway/trace.go ring buffer, history.go, Weighed records, routing.js SVG stage, routing GUI tests.

---

## 1. Group Model & Routing Groups

Routing groups allow agents to target a single logical identifier (`group/<id>`) that abstracts over multiple providers, models, or accounts (`[internal/provider/group.go:1-22]()`). Groups can be explicitly defined by the user or automatically created by magpie whenever two or more providers serve a model under the same name (`[internal/provider/group.go:9-11]()`). 

Each group manages its member ordering, matching patterns, fallback behaviors, and routing algorithms (`[internal/provider/group.go:101-108]()`). Members can also include nested groups up to a depth limit (`[internal/provider/group.go:17-21]()`).

```mermaid
graph TD
    AgentRequest["AgentRequest"] --> gatewayServe["gateway.serve"]
    gatewayServe --> GroupFor["provider.GroupFor"]
    GroupFor --> planGroup["gateway.planGroup"]
    planGroup --> candidate["fallback.go:candidate"]
```
*Diagram 1: Bridging natural language routing group definitions to underlying code functions like `provider.GroupFor` and `gateway.planGroup`.*

Sources: `[internal/provider/group.go:1-22]()`, `[internal/gateway/fallback.go:39-75]()`, `[internal/provider/group.go:17-21]()`

For details, see [Group Model & Routing Modes](#4.1).

---

## 2. Routing Modes, Weighing & Sink

Magpie distributes requests across a provider's or group's keys and accounts using several selectable strategies: smart selection, strict ordering, round-robin rotation, least-used balancing (`usage`), pace-based balancing (`pace`), or weighted distribution (`[internal/provider/routing.go:21-30]()`, `[internal/gateway/routing.go:3-12]()`).

Additionally, features like **Sink** push rate-limited keys with remaining quota to the back of the candidate queue (`[internal/provider/routing.go:61-71]()`), while **Affinity** ensures conversational continuity by sticking subsequent turns to the account or key that previously answered, preserving upstream prompt caches (`[internal/provider/group.go:49-66]()`).

```mermaid
graph TD
    CandidatePool["CandidatePool"] --> perKey["routing.go:perKey"]
    perKey --> AllowanceFor["routing.go:Allowance.For"]
    AllowanceFor --> attempt["gateway.attempt"]
    attempt --> RouteTrace["trace.go:Route"]
```
*Diagram 2: Flow of candidate weighing and attempt execution through routing code modules.*

Sources: `[internal/provider/routing.go:21-30]()`, `[internal/gateway/routing.go:3-12]()`, `[internal/provider/routing.go:61-71]()`

For details, see [Group Model & Routing Modes](#4.1).

---

## 3. Rules & Intent Deciders

Groups can evaluate incoming prompts dynamically using structured rules (`[internal/gateway/rules.go:3-7]()`). Rules match on prompt attributes such as length, presence of images, requested reasoning effort, or specific agents (`[internal/gateway/rules.go:26-81]()`). 

When a group has an automated intent classifier configured (`[internal/gateway/rules.go:57-59]()`), magpie queries a lightweight model at the start of a turn to determine conversational intent and route the request to the appropriate member model (`[internal/gateway/rules.go:83-101]()`).

Sources: `[internal/gateway/rules.go:3-7]()`, `[internal/gateway/rules.go:26-81]()`, `[internal/gateway/rules.go:83-101]()`

For details, see [Rules & Intent Deciders](#4.2).

---

## 4. Routing Trace & Telemetry UI

Every gateway request records a comprehensive telemetry trace (`[internal/gateway/trace.go:3-9]()`) containing candidate weighing metrics, allowance windows, token counts, error states, and final selection results (`[internal/gateway/trace.go:34-131]()`). 

The desktop frontend consumes these records via the live routing stage (`[internal/gui/assets/plugins/routing/client.js:1-17]()`), rendering an interactive SVG pipeline view that displays requests moving from agents through magpie to the chosen provider accounts (`[internal/gui/assets/plugins/routing/client.js:43-85]()`, `[internal/gui/assets/plugins/routing/routing.css:1-12]()`).

Sources: `[internal/gateway/trace.go:3-9]()`, `[internal/gateway/trace.go:34-131]()`, `[internal/gui/assets/plugins/routing/client.js:1-17]()`, `[internal/gui/assets/plugins/routing/routing.css:1-12]()`

For details, see [Routing Trace & Telemetry UI](#4.3).

---

# Page: Group Model & Routing Modes

# Group Model & Routing Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
- [internal/cli/providers_cli.go](internal/cli/providers_cli.go)
- [internal/cli/settings_parity_test.go](internal/cli/settings_parity_test.go)
- [internal/gateway/affinity.go](internal/gateway/affinity.go)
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
- [internal/gui/group_share_test.go](internal/gui/group_share_test.go)
- [internal/gui/groups.go](internal/gui/groups.go)
- [internal/gui/providers.go](internal/gui/providers.go)
- [internal/gui/settings_keep_test.go](internal/gui/settings_keep_test.go)
- [internal/gui/tests/README.md](internal/gui/tests/README.md)
- [internal/gui/tests/group-share.test.cjs](internal/gui/tests/group-share.test.cjs)
- [internal/gui/tests/old-webkit.test.cjs](internal/gui/tests/old-webkit.test.cjs)
- [internal/probelog/probelog.go](internal/probelog/probelog.go)
- [internal/provider/group.go](internal/provider/group.go)
- [internal/provider/group_share.go](internal/provider/group_share.go)
- [internal/provider/group_share_test.go](internal/provider/group_share_test.go)
- [internal/provider/groupfast.go](internal/provider/groupfast.go)
- [internal/provider/provider.go](internal/provider/provider.go)
- [internal/provider/rename.go](internal/provider/rename.go)
- [internal/provider/rename_test.go](internal/provider/rename_test.go)
- [internal/provider/routing.go](internal/provider/routing.go)
- [internal/settings/settings.go](internal/settings/settings.go)
- [internal/settingsapi/settingsapi.go](internal/settingsapi/settingsapi.go)
- [internal/usage/cache_bounds_test.go](internal/usage/cache_bounds_test.go)
- [internal/usage/log_disk.go](internal/usage/log_disk.go)
- [internal/usage/log_disk_test.go](internal/usage/log_disk_test.go)
- [internal/usage/log_hash_cost_test.go](internal/usage/log_hash_cost_test.go)
- [internal/usage/log_index.go](internal/usage/log_index.go)
- [internal/usage/probes.go](internal/usage/probes.go)
- [internal/usage/probes_test.go](internal/usage/probes_test.go)
- [internal/usage/rename_usage_test.go](internal/usage/rename_usage_test.go)
- [internal/usage/request_disk.go](internal/usage/request_disk.go)
- [internal/usage/request_disk_entry_test.go](internal/usage/request_disk_entry_test.go)
- [internal/usage/request_disk_map_other.go](internal/usage/request_disk_map_other.go)
- [internal/usage/request_disk_map_unix.go](internal/usage/request_disk_map_unix.go)
- [internal/usage/request_disk_map_unix_test.go](internal/usage/request_disk_map_unix_test.go)
- [internal/usage/request_disk_source_test.go](internal/usage/request_disk_source_test.go)
- [internal/usage/request_disk_test.go](internal/usage/request_disk_test.go)
- [internal/usage/request_spill.go](internal/usage/request_spill.go)
- [internal/usage/summary_cache.go](internal/usage/summary_cache.go)

</details>



This page covers the technical implementation of routing groups, selection algorithms, weighing modes, request failover, and conversation affinity in Magpie. The primary components discussed reside in `internal/provider/group.go`, `internal/provider/routing.go`, `internal/gateway/routing.go`, `internal/gateway/fallback.go`, and `internal/gateway/trace.go` [docs/subsystems/gateway-routing.md:1-20](), [docs/subsystems/providers-accounts.md:1-15]().

---

### 1. Group Model & Data Structures

Routing groups aggregate multiple models—either from a single provider or across heterogeneous providers—into a unified target that agents reference via `group/<id>` [internal/provider/group.go:4-7](). 

The core data structures governing groups and members are defined in `internal/provider/group.go`:

*   `Group`: Represents a routing group containing unique identifiers (`ID`), human-readable names (`Name`), members (`Members`), routing policies (`Routing`), affinity rules (`Affinity`), and active/paused state arrays (`Off`) [internal/provider/group.go:168-175]().
*   `Members`: Defined as `provider/model[:effort]` strings or nested group references (`group/<id>`) [internal/provider/group.go:18-21]().
*   `Match`: Supports glob patterns or regular expressions to dynamically match catalog models [internal/provider/group.go:172-175]().
*   `Manual`: A specialized routing mode where every request goes strictly to a designated member (`Group.Pick`) without failover [internal/provider/group.go:84-96]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        ClientAgent["Agent Request: group/opus-anywhere"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        GatewayHub["gateway.Server.serve()"] --> GroupLookup["provider.GroupIDOf() / Group.routes()"]
        GroupLookup --> MemberResolver["Group.Within() / Group.Live()"]
        MemberResolver --> CandidatePool["gateway.perKey() Candidates"]
    end

    ClientAgent --> GatewayHub

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Title: Request Resolution to Group and Candidate Pool
Sources: [internal/provider/group.go:4-140](), [internal/gateway/fallback.go:146-149]()

Sources: [internal/provider/group.go:4-175](), [docs/subsystems/gateway-routing.md:25-43]()

---

### 2. Routing Modes & Weighing Strategies

Magpie implements several routing modes to distribute load across keys, accounts, or models within a group or provider (`internal/provider/routing.go` and `internal/gateway/routing.go`).

*   **Smart (`smart` / default)**: Selects accounts or keys with subscription quotas to spare, prioritizing the one whose allowance renews soonest [internal/provider/routing.go:23-25](), [internal/gateway/routing.go:3-12]().
*   **Order (`order`)**: Exhausts the first candidate completely before failing over to the subsequent member [internal/provider/routing.go:24]().
*   **Rotate (`rotate`)**: Distributes successive conversation turns round-robin across available member accounts or keys [internal/provider/routing.go:25]().
*   **Usage (`usage` / `LeastUsed`)**: Weighs candidates based on token volume served over an exponential half-life (`usageHalfLife = 1 * time.Hour`), selecting the least-used entity first [internal/provider/routing.go:26](), [internal/gateway/routing.go:33-49]().
*   **Pace (`pace`)**: Balances consumption proportionally against the remaining window duration before reset [internal/provider/routing.go:27]().
*   **Weighted (`weight`)**: Distributes requests smoothly according to individual key weights [internal/provider/routing.go:28-30]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        IntentChoice["User Selects Routing Strategy"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        IncomingReq["gateway.candidate execution"] --> CheckMode{"Group.Routing / Provider.Routing"}
        CheckMode -->|smart| SmartSort["Allowance & Renewal Sort"]
        CheckMode -->|order| OrderSeq["Strict Index Order"]
        CheckMode -->|rotate| RotateRound["Round-Robin Index Map"]
        CheckMode -->|usage| UsageHalfLife["Exponential Decay tokenUse.now()"]
        CheckMode -->|pace| PaceDuration["Hourly Usage Rate Calculation"]
    end

    IntentChoice --> CheckMode

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Title: Routing Strategy Execution Flow
Sources: [internal/provider/routing.go:23-30](), [internal/gateway/routing.go:33-49]()

Sources: [internal/provider/routing.go:23-30](), [internal/gateway/routing.go:3-49]()

---

### 3. Fallbacks, Resilience, and Candidate Pools

When a request encounters an upstream failure, rate limit, or exhausted quota, Magpie manages failover via candidate lists (`internal/gateway/fallback.go`).

*   `candidate`: Encapsulates a provider instance (`p`), specific model identifier (`model`), rest tracking key (`rest`), effort level (`effort`), fast-mode flag (`fast`), and ranking (`rank`) [internal/gateway/fallback.go:39-75]().
*   `perKey`: Expands a provider with multiple API keys or accounts into discrete candidate nodes. Keys restricted to specific protocols are filtered or deferred.
*   **Sink Mode (`Sink`)**: When enabled (`Group.Sink`), rate-limited accounts that still retain quota are demoted behind all healthy members, preventing premature exhaustion [internal/provider/group.go:62-71]().
*   **Cooldowns & Backoff**: Failed candidates enter a resting state (`restingUntil`) keyed by `restKey()` [internal/gateway/fallback.go:92-114](), with durations tailored to the failure type:
    *   Credit exhaustion (`creditRest`): 30 minutes [internal/gateway/routing.go:165-166]()
    *   Quota exhaustion (`quotaRest`): 15 minutes [internal/gateway/routing.go:167]()
    *   Rate limit (`rateRest`): Exponential escalation up to `longestRateRest` [internal/gateway/routing.go:175-177]()

```mermaid
graph TD
    subgraph Execution_Space ["Execution Space"]
        TryCandidate["gateway.candidate execution"] --> UpstreamResp{HTTP Status / Error Regex}
    end

    subgraph Resilience_Space ["Resilience Space"]
        UpstreamResp -->|200 OK| Success["servedCandidate() clears rest"]
        UpstreamResp -->|402 Insufficient Funds| RestCredit["restingUntil[restKey] += creditRest (30m)"]
        UpstreamResp -->|429 Quota Exceeded| RestQuota["restingUntil[restKey] += quotaRest (15m)"]
        RestCredit --> NextCandidate["Fall back to next candidate in Route.Order"]
        RestQuota --> NextCandidate
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Title: Candidate Failure Handling and Backoff Execution
Sources: [internal/gateway/fallback.go:39-114](), [internal/gateway/routing.go:155-177]()

Sources: [internal/gateway/fallback.go:39-114](), [internal/gateway/routing.go:155-177]()

---

### 4. Affinity & Conversation Stickiness

To preserve vendor-side prompt caching and context locality, conversation threads maintain affinity with the key or account that initially responded (`internal/provider/group.go`).

*   `AffinitySession`: Keeps the entire conversation tied to the original account/key [internal/provider/group.go:49-60]().
*   `AffinityTurn`: Restricts affinity to the current request-response turn only [internal/provider/group.go:49-60]().
*   `AffinityOff`: Evaluates routing fresh for every request [internal/provider/group.go:49-60]().
*   `AffinityStrict`: Keeps the conversation strictly pinned to the original responder regardless of usage caps or error states [internal/provider/group.go:56-65]().

Sources: [internal/provider/group.go:49-65]()

---

### 5. CLI, GUI & Live Trace API

Routing groups and parameters can be modified via terminal commands or the Wails-based graphical interface.

#### CLI Operations (`groups_cli.go`)
*   `magpie groups`: Lists all user-defined routing groups and auto-discovered models.
*   `magpie group add <name> models=... routing=...`: Creates or replaces a routing group.
*   `magpie group set <id> k=v...`: Updates routing parameters, patterns (`models+=`, `models-=`), effort levels, or classifiers.
*   `magpie group auto [on|off]`: Toggles auto-group discovery.

#### GUI API & Telemetry (`internal/gui/assets/plugins/routing/client.js`)
The frontend Routing view consumes JSON payloads containing state arrays for groups, individual models, pools, and decider models [internal/gui/assets/plugins/routing/client.js:18-38](). Live telemetry records (`internal/gateway/trace.go`) trace every request through weighing, affinity assignment, and candidate execution steps [internal/gateway/trace.go:33-96]().

```mermaid
graph TD
    CLICommand["CLI: magpie group set"] --> ProviderSave["provider.SaveGroup()"]
    GUIAPI["GUI: /api/groups endpoint"] --> GroupsState["internal/gui.groupsJSON"]
    GroupsState --> ProvidersJson["Persisted to providers.json"]
    ProviderSave --> ProvidersJson
    ProvidersJson --> GatewayRouter["gateway routing.go / fallback.go reload"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Title: Control Surface Data Flow to Persistent Storage and Gateway
Sources: [internal/provider/group.go:20-35](), [internal/gateway/routing.go:14-30]()

Sources: [internal/gui/assets/plugins/routing/client.js:18-38](), [internal/gateway/trace.go:33-96](), [internal/provider/group.go:20-35]()

---

# Page: Rules & Intent Deciders

# Rules & Intent Deciders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/agy_effort_test.go](internal/agent/agy_effort_test.go)
- [internal/gateway/agy_agent_effort_test.go](internal/gateway/agy_agent_effort_test.go)
- [internal/gateway/classifier_group_hold_test.go](internal/gateway/classifier_group_hold_test.go)
- [internal/gateway/classify.go](internal/gateway/classify.go)
- [internal/gateway/classify_concurrency_test.go](internal/gateway/classify_concurrency_test.go)
- [internal/gateway/classify_failure_test.go](internal/gateway/classify_failure_test.go)
- [internal/gateway/classify_prior_test.go](internal/gateway/classify_prior_test.go)
- [internal/gateway/classify_test.go](internal/gateway/classify_test.go)
- [internal/gateway/decide.go](internal/gateway/decide.go)
- [internal/gateway/decide_group.go](internal/gateway/decide_group.go)
- [internal/gateway/decide_group_test.go](internal/gateway/decide_group_test.go)
- [internal/gateway/decide_test.go](internal/gateway/decide_test.go)
- [internal/gateway/draw_workbuddy.go](internal/gateway/draw_workbuddy.go)
- [internal/gateway/gemini_level_body.go](internal/gateway/gemini_level_body.go)
- [internal/gateway/gemini_level_body_test.go](internal/gateway/gemini_level_body_test.go)
- [internal/gateway/key_models.go](internal/gateway/key_models.go)
- [internal/gateway/key_models_test.go](internal/gateway/key_models_test.go)
- [internal/gateway/nested_classify_wait_test.go](internal/gateway/nested_classify_wait_test.go)
- [internal/gateway/notapi.go](internal/gateway/notapi.go)
- [internal/gateway/plugin_thinking_stream_test.go](internal/gateway/plugin_thinking_stream_test.go)
- [internal/gateway/rules.go](internal/gateway/rules.go)
- [internal/gateway/rules_test.go](internal/gateway/rules_test.go)
- [internal/gateway/zcode_blocked_test.go](internal/gateway/zcode_blocked_test.go)
- [internal/gui/caller_key_models_test.go](internal/gui/caller_key_models_test.go)
- [internal/gui/caller_keys.go](internal/gui/caller_keys.go)
- [internal/gui/groups_classifier_test.go](internal/gui/groups_classifier_test.go)
- [internal/gui/tests/agy-effort.test.cjs](internal/gui/tests/agy-effort.test.cjs)
- [internal/gui/tests/group-classifier-failed.test.cjs](internal/gui/tests/group-classifier-failed.test.cjs)
- [internal/provider/decide.go](internal/provider/decide.go)
- [internal/provider/decide_test.go](internal/provider/decide_test.go)
- [internal/provider/grouprule.go](internal/provider/grouprule.go)
- [internal/provider/presets.go](internal/provider/presets.go)
- [internal/provider/test.go](internal/provider/test.go)
- [internal/tui/routing.go](internal/tui/routing.go)
- [site/public/docs/import.html](site/public/docs/import.html)
- [site/public/docs/intent.html](site/public/docs/intent.html)
- [site/public/docs/ja/import.html](site/public/docs/ja/import.html)
- [site/public/docs/ja/intent.html](site/public/docs/ja/intent.html)
- [site/public/docs/zh/import.html](site/public/docs/zh/import.html)
- [site/public/docs/zh/intent.html](site/public/docs/zh/intent.html)
- [site/public/import.html](site/public/import.html)

</details>



### Purpose and Scope
This page documents rule-based intent routing, condition parsing, turn-pinned model affinity, and small-model decision architectures in Magpie. It covers group rules parsing (`internal/provider/grouprule.go` [internal/provider/grouprule.go:1-160]()), request-time evaluation (`internal/gateway/rules.go` [internal/gateway/rules.go:1-144]()), intent classification (`internal/gateway/classify.go` [internal/gateway/classify.go:1-169]()), decision provider integration (`internal/gateway/decide.go` [internal/gateway/decide.go:1-176](), `internal/provider/decide.go` [internal/provider/decide.go:1-182]()), and the terminal UI management interface (`internal/tui/routing.go` [internal/tui/routing.go:1-232]()).

---

## 1. Group Rules Parsing & Condition Match Engine

Routing groups in Magpie evaluate deterministic rules to prioritize members based on request attributes. A rule (`provider.Rule`) specifies conditions such as minimum token length, image inclusion, required reasoning effort level, originating agent, execution time windows, or intent classifications.

The configuration parsers map space- or equals-delimited expressions (`use=<model>`, `tokens=200k`, `images`, `effort=high`, `agents=claude,codex`, `intent="..."`, `time=09:00-18:00`, `days=mon-fri`, `compact`, `classifier=<model>`, `at=<n>`) into typed rule structs.

Title: Rule Parsing and Natural Language Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["TypedRuleStringAndCLIArgs"]
    end
    subgraph "CodeEntitySpace"
        ParseRule["ParseRule"]
        ParseTokens["ParseTokens"]
        ParseTimeWindow["ParseTimeWindow"]
        ParseDays["ParseDays"]
        GroupMember["GroupMember"]
        RuleStruct["provider.Rule"]
        SaveGroup["provider.SaveGroup"]
    end
    NL --> ParseRule
    ParseRule --> ParseTokens
    ParseRule --> ParseTimeWindow
    ParseRule --> ParseDays
    ParseRule --> GroupMember
    ParseTokens --> RuleStruct
    ParseTimeWindow --> RuleStruct
    ParseDays --> RuleStruct
    GroupMember --> RuleStruct
    RuleStruct --> SaveGroup
```
*Diagram 1: Parsing unstructured rule expressions into structured provider structs bridging Natural Language and Code Entity spaces.*

Sources: `internal/provider/grouprule.go:1-160()`

---

## 2. Gateway Rule Lifecycle & Turn Pinning

When a request reaches a governed routing group, rule evaluation logic executes sequentially at the start of a user turn. Once a rule matches, its decision is pinned for the duration of the turn, ensuring that agent tool execution loops and multi-step reasoning cycles do not shift between underlying models unexpectedly.

Title: Rule Resolution and Turn Pinning Workflow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserTurn["UserTurnInitialization"]
    end
    subgraph "CodeEntitySpace"
        RuleFor["gateway.ruleFor"]
        TurnIn["turnIn"]
        CheckConditions["CheckConditions"]
        Classify["gateway.classify"]
        MatchFound["MatchFound"]
        Lock["turnRules.Lock"]
        PinModel["PinModelToTurn"]
        Hit["gateway.RuleHit"]
    end
    UserTurn --> RuleFor
    RuleFor --> TurnIn
    TurnIn --> CheckConditions
    CheckConditions -->|"TokensOrImagesOrTime"| MatchFound
    CheckConditions -->|"IntentRequired"| Classify
    Classify --> MatchFound
    MatchFound --> Lock
    Lock --> PinModel
    PinModel --> Hit
```
*Diagram 2: Rule resolution and session turn pinning workflow crossing Natural Language Space and Code Entity Space.*

`RuleHit` (`internal/gateway/rules.go` [internal/gateway/rules.go:29-90]()) records telemetry about rule evaluation, including whether the selection was held, whether conversation growth triggered a re-evaluation, and confidence metrics returned by the classifier.

Sources: `internal/gateway/rules.go:1-144()`

---

## 3. Intent Classification & Decision Models

When a rule includes an `intent` condition, Magpie invokes a classifier model via `classify()` (`internal/gateway/classify.go` [internal/gateway/classify.go:160-169]()). The classifier evaluates the latest user turn against a set of candidate intents and returns a `verdict` (`internal/gateway/classify.go` [internal/gateway/classify.go:73-89]()).

For advanced decision providers (such as TypeSafe System One / Jev, or Vercel/Cloudflare hosted counterparts), `jevBody()` (`internal/gateway/decide.go` [internal/gateway/decide.go:131-173]()) constructs specialized payloads containing multi-criteria choice matrices and effort levels (`jevLevels`) (`internal/gateway/decide.go` [internal/gateway/decide.go:67-72]()). Confidence metrics are calibrated via `sureOf()` (`internal/gateway/decide.go` [internal/gateway/decide.go:48-59]()).

Sources: `internal/gateway/classify.go:1-169()`, `internal/gateway/decide.go:1-176()`, `internal/provider/decide.go:1-182()`

---

## 4. Terminal UI Routing View

The terminal management interface (`internal/tui/routing.go` [internal/tui/routing.go:1-232]()) renders routing group configurations, ordered member lists, and rule bindings. Users can interactively modify routing strategies (`provider.Ordered`, `provider.Rotate`, `provider.LeastUsed`, `provider.Pace`, `provider.Weighted`, `provider.Manual`) and attach rule definitions.

Changes are persisted atomically via `saveGroup()` (`internal/tui/routing.go` [internal/tui/routing.go:123-139]()), which serializes updates back to the group storage layer.

Sources: `internal/tui/routing.go:1-232()`

---

# Page: Routing Trace & Telemetry UI

# Routing Trace & Telemetry UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
- [internal/cli/providers_cli.go](internal/cli/providers_cli.go)
- [internal/cli/settings_parity_test.go](internal/cli/settings_parity_test.go)
- [internal/gateway/bedrock_served_test.go](internal/gateway/bedrock_served_test.go)
- [internal/gateway/codex_backend.go](internal/gateway/codex_backend.go)
- [internal/gateway/codex_backend_test.go](internal/gateway/codex_backend_test.go)
- [internal/gateway/dsh_conv_test.go](internal/gateway/dsh_conv_test.go)
- [internal/gateway/dsh_last_convs_test.go](internal/gateway/dsh_last_convs_test.go)
- [internal/gateway/fallback.go](internal/gateway/fallback.go)
- [internal/gateway/gateway.go](internal/gateway/gateway.go)
- [internal/gateway/history.go](internal/gateway/history.go)
- [internal/gateway/history_gemini_test.go](internal/gateway/history_gemini_test.go)
- [internal/gateway/history_tallies_test.go](internal/gateway/history_tallies_test.go)
- [internal/gateway/history_test.go](internal/gateway/history_test.go)
- [internal/gateway/response_id_test.go](internal/gateway/response_id_test.go)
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
- [internal/gui/context.go](internal/gui/context.go)
- [internal/gui/context_dsh_response_test.go](internal/gui/context_dsh_response_test.go)
- [internal/gui/context_kept_test.go](internal/gui/context_kept_test.go)
- [internal/gui/core_budget_test.go](internal/gui/core_budget_test.go)
- [internal/gui/dsh_fork_routes_test.go](internal/gui/dsh_fork_routes_test.go)
- [internal/gui/dsh_fork_seed_test.go](internal/gui/dsh_fork_seed_test.go)
- [internal/gui/dsh_turn_convs_test.go](internal/gui/dsh_turn_convs_test.go)
- [internal/gui/groups.go](internal/gui/groups.go)
- [internal/gui/providers.go](internal/gui/providers.go)
- [internal/gui/settings_keep_test.go](internal/gui/settings_keep_test.go)
- [internal/gui/tests/README.md](internal/gui/tests/README.md)
- [internal/gui/tests/linux-no-backdrop-blur.test.cjs](internal/gui/tests/linux-no-backdrop-blur.test.cjs)
- [internal/gui/tests/old-webkit.test.cjs](internal/gui/tests/old-webkit.test.cjs)
- [internal/gui/tests/routing-codex-seats.test.cjs](internal/gui/tests/routing-codex-seats.test.cjs)
- [internal/gui/tests/usage-hours.test.cjs](internal/gui/tests/usage-hours.test.cjs)
- [internal/gui/trace.go](internal/gui/trace.go)
- [internal/gui/trace_dsh_response_test.go](internal/gui/trace_dsh_response_test.go)
- [internal/gui/trace_publicref_test.go](internal/gui/trace_publicref_test.go)
- [internal/provider/group.go](internal/provider/group.go)
- [internal/provider/provider.go](internal/provider/provider.go)
- [internal/provider/routing.go](internal/provider/routing.go)
- [internal/sessions/dsh.go](internal/sessions/dsh.go)
- [internal/sessions/dsh_response_id_test.go](internal/sessions/dsh_response_id_test.go)
- [internal/sessions/dsh_turn_convs_test.go](internal/sessions/dsh_turn_convs_test.go)
- [internal/settings/settings.go](internal/settings/settings.go)
- [internal/settingsapi/settingsapi.go](internal/settingsapi/settingsapi.go)
- [internal/usage/served.go](internal/usage/served.go)
- [internal/usage/served_cline_test.go](internal/usage/served_cline_test.go)
- [internal/usage/served_gemini_test.go](internal/usage/served_gemini_test.go)
- [internal/usage/served_grok_test.go](internal/usage/served_grok_test.go)

</details>



## Purpose & Scope
This page details the implementation of the routing trace subsystem and its associated telemetry UI in Magpie. It covers the ring buffer logging mechanism in `internal/gateway/trace.go`, candidate weighing and fallback evaluation in `internal/gateway/fallback.go` and `internal/provider/routing.go`, the Wails frontend rendering engine in `internal/gui/assets/plugins/routing/client.js` and `routing.css`, and the node-based GUI test harness (`internal/gui/tests/*.test.cjs`).

---

## 1. Gateway Trace Ring Buffer & Data Structures

Magpie records every incoming request's path through routing, preserving the exact weights, quotas, and fallback attempts evaluated by the gateway. This telemetry is stored in-memory using a fixed-capacity ring buffer (`traceKeep = 60`) [internal/gateway/trace.go:30-31]() so that the frontend can inspect real-time decisions without persistent database overhead.

The core data structure representing a request's telemetry path is `Route` [internal/gateway/trace.go:48-130](). It tracks metadata, routing groups, rules hit, candidate orders (`Order`, `Left`), execution attempts (`Tries`), timing, and token metrics.

### Bridge: Natural Language Space to Code Entity Space — Trace & Telemetry Flow
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        Req["IncomingAgentRequest"]
        Weighing["CandidateAccountEvaluation"]
        TracePlayback["LiveTelemetryUIReply"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ServerRoute["gateway.Route [internal/gateway/trace.go:48]"]
        RingBuffer["traceKeep=60 [internal/gateway/trace.go:30]"]
        CandidateStruct["gateway.candidate [internal/gateway/fallback.go:51]"]
        FrontendJS["client.js [internal/gui/assets/plugins/routing/client.js:18]"]
    end

    Req --> ServerRoute
    Weighing --> CandidateStruct
    ServerRoute --> RingBuffer
    RingBuffer --> TracePlayback
    TracePlayback --> FrontendJS
```
Sources: [internal/gateway/trace.go:30-130](), [internal/gateway/fallback.go:51-103](), [internal/gui/assets/plugins/routing/client.js:18-36]()

---

## 2. Weighed Records & Candidate Evaluation

Before a request is dispatched, the gateway evaluates available credentials through `candidate` structs [internal/gateway/fallback.go:51-103](). Candidates encapsulate a provider reference, model identifier, protocol context, cooldown status (`rest`), reasoning effort limits, and usage caps (`capHold`) [internal/gateway/fallback.go:52-103]().

Routing modes (such as `smart`, `order`, `rotate`, `usage`, `pace`, and `weight`) determine how candidates are ordered [internal/provider/routing.go:25-61](). Keys made for specific protocols are separated to prevent protocol mismatch translation overhead [internal/gateway/fallback.go:14-15]().

```go
type candidate struct {
	p     provider.Provider
	model string
	rest  string 
	effort string
	fast bool
	rank int
	capped *capHold
}
```
*(Source: [internal/gateway/fallback.go:51-73]())*

### Fallback Cooldowns and Error Classification
When a candidate fails due to credit exhaustion, rate limits (`429`), or quota restrictions, it is placed on a cooldown timer (e.g., `fallbackCooldown = time.Minute`) [internal/gateway/fallback.go:43-43](). The gateway evaluates error conditions to classify failures accurately before falling back to the next candidate [internal/gateway/routing.go:113-138]().

Sources: [internal/gateway/fallback.go:43-124](), [internal/gateway/routing.go:113-174](), [internal/provider/routing.go:25-61]()

---

## 3. Routing UI & SVG Stage Rendering

The frontend routing panel (`#rt`) renders a live graphical stage mapping requests from agents through the gateway hub to backend accounts [internal/gui/assets/plugins/routing/client.js:23-28](). 

### DOM and SVG Architecture
The stage relies on two primary SVG layers overlaid on DOM containers:
1. `rt-wires`: Background SVG path elements (`<path class="rt-wires">`) tracking connection lines between agents, the hub, and accounts [internal/gui/assets/plugins/routing/client.js:79-81](), [internal/gui/assets/plugins/routing/routing.css:15-20]().
2. `rt-sky`: Foreground SVG element (`<svg class="rt-sky">`) handling animated flight packets (`.pkt`, `.pkt.back`) that visually represent requests leaving agents and responses returning [internal/gui/assets/plugins/routing/client.js:96-98](), [internal/gui/assets/plugins/routing/routing.css:37-43]().

### Bridge: Natural Language Space to Code Entity Space — UI Layout & Animation
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        StageView["RoutingStagePanel"]
        WireConnections["ConnectionLinesBetweenHubAndAccounts"]
        AnimatedPackets["RequestAndResponsePackets"]
        ScrollAnchor["ScrollPositionPreservation"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ElementRT["#rt [internal/gui/assets/plugins/routing/client.js:53]"]
        WiresSVG[".rt-wires [internal/gui/assets/plugins/routing/client.js:79]"]
        SkySVG[".rt-sky [internal/gui/assets/plugins/routing/client.js:96]"]
        SteadyFn["steady() [internal/gui/assets/plugins/routing/client.js:67]"]
        CSSKeyframes["rtflow/rtflap [internal/gui/assets/plugins/routing/routing.css:29]"]
    end

    StageView --> ElementRT
    WireConnections --> WiresSVG
    AnimatedPackets --> SkySVG
    ScrollAnchor --> SteadyFn
    AnimatedPackets --> CSSKeyframes
```
Sources: [internal/gui/assets/plugins/routing/client.js:53-99](), [internal/gui/assets/plugins/routing/routing.css:15-58]()

### Steady Scroll Management
Because WebKit lacks native scroll anchoring in certain embedded Wails environments, DOM updates to the request history list use the `steady(fn)` wrapper [internal/gui/assets/plugins/routing/client.js:67-70](). This function records the scroll offset of `#view-routing`, executes DOM mutations, and restores the scroll top to prevent unexpected page jumps during live telemetry updates [internal/gui/assets/plugins/routing/client.js:67-70]().

Sources: [internal/gui/assets/plugins/routing/client.js:67-70](), [internal/gui/assets/plugins/routing/routing.css:1-79]()

---

## 4. Routing GUI Test Harness

Magpie includes a node-based integration test suite located in `internal/gui/tests/` to validate GUI behaviors under various routing conditions. These tests use `.test.cjs` modules to verify frontend components and state models.

| Test Module | Primary Coverage |
| :--- | :--- |
| `routing-live-patch.test.cjs` | Live DOM patching and append logic for new incoming telemetry routes. |
| `routing-ctx-fold.test.cjs` | Context window card collapsing and expansion behavior in routing traces. |
| `routing-columns.test.cjs` | Account column sizing and layout constraints across narrow/wide screens. |
| `routing-sessions.test.cjs` | Session-based grouping and identifier matching in telemetry logs. |
| `routing-accounts-narrow.test.cjs` | Responsive rendering of multi-account provider lists on restricted widths. |
| `routing-wallet-lapse.test.cjs` | Quota/wallet balance depletion and lapse warning displays. |

Sources: [internal/gui/tests/README.md]()

---

# Page: Agent Integration

# Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/reference.md](docs/reference.md)
- [docs/subsystems/agent-wiring.md](docs/subsystems/agent-wiring.md)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/agents.go](internal/agent/agents.go)
- [internal/agent/applied.go](internal/agent/applied.go)
- [internal/agent/claude.go](internal/agent/claude.go)
- [internal/agent/codex.go](internal/agent/codex.go)
- [internal/agent/wsl.go](internal/agent/wsl.go)
- [internal/agent/wsl_more_test.go](internal/agent/wsl_more_test.go)
- [internal/agentenv/agentenv.go](internal/agentenv/agentenv.go)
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



This page outlines how magpie discovers, inspects, and reconfigures AI coding agents across the host machine, routes them through the local gateway, and manages multi-agent snapshots via profiles. Magpie connects a coding agent to its gateway by editing the agent's own configuration file, setting the endpoint, the key `magpie-<agent>`, and the model in the agent's native format [docs/subsystems/agent-wiring.md:3-6]().

For detailed technical specifications, refer to the child pages:
- [Agent Definitions & Detection](#5.1)
- [Surgical Config Editing](#5.2)
- [Profiles](#5.3)
- [Per-Agent Adapters](#5.4)
- [WSL & Cross-Platform Agent Discovery](#5.5)

---

## 5.1. Agent Definitions & Detection

Magpie models every supported coding agent as an `Agent` struct defined in `[internal/agent/agent.go:122-149]`. Each agent specification defines configuration paths, detection binaries, tunable fields (such as model and reasoning effort), and lifecycle hooks like `Sync`, `Unwire`, and `Join` [docs/subsystems/agent-wiring.md:15](). The central registry in `[internal/agent/agents.go:130-148]` enumerates all known client agents via `All()` and tracks active user agents via `Clients()` [docs/subsystems/agent-wiring.md:17]().

To protect user configurations from external overwrites, magpie maintains an `applied.json` audit ledger (`[internal/agent/applied.go:34-40]`) that tracks the last values explicitly written by magpie. The `Drift()` engine (`[internal/agent/applied.go:166-196]`) compares current on-disk settings with this ledger to detect unwired, replaced, or unreachable states [docs/subsystems/agent-wiring.md:19]().

For details, see [Agent Definitions & Detection](#5.1).

Title: "Agent Registry and Drift Detection Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentRegistry["AgentRegistryService"]
        DriftChecker["DriftAndAuditEngine"]
        AgentConfig["AgentConfigFile"]
    end

    subgraph "Code Entity Space"
        AgentAll["agent.All() in internal/agent/agents.go:130"]
        AgentDrift["agent.Agent.Drift() in internal/agent/applied.go:166"]
        AppliedLoad["agent.appliedLoad() in internal/agent/applied.go:45"]
        FieldGet["agent.Field.Get() in internal/agent/agent.go:104"]
    end

    AgentRegistry --> AgentAll
    DriftChecker --> AgentDrift
    AgentDrift --> AppliedLoad
    AgentConfig --> FieldGet
```

Sources:
- `docs/subsystems/agent-wiring.md:11-23`
- `internal/agent/agent.go:104-149`
- `internal/agent/agents.go:130-148`
- `internal/agent/applied.go:34-196`

---

## 5.2. Surgical Config Editing

To update agent settings without destroying user comments, indentation, or custom configuration blocks, magpie relies on specialized editing primitives located in `internal/edit`. Because agents use diverse configuration formats—including JSON (`.json`, `.jsonc`), TOML (`config.toml`), YAML, and environment files (`.env`)—magpie provides format-aware manipulation functions such as `edit.GetJSON`, `edit.SetJSON`, `edit.GetTOMLTop`, and atomic writing routines [docs/reference.md:43-45]().

When routing an agent through the gateway or resetting it to factory defaults, magpie stashes original configurations in `stash.json` (`[docs/subsystems/agent-wiring.md:20-21]`) and performs atomic writes to ensure configuration files are never left in a corrupted or partially written state.

For details, see [Surgical Config Editing](#5.2).

Title: "Surgical Editing Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ConfigEditor["ConfigEditorService"]
        JSONHandler["JSONFileEditor"]
        TOMLHandler["TOMLFileEditor"]
    end

    subgraph "Code Entity Space"
        GetJSONFunc["edit.GetJSON in internal/agent/claude.go:145"]
        SetJSONFunc["edit.SetJSON in internal/agent/claude.go:145"]
        SetTOMLFunc["edit.GetTOMLTop in internal/agent/agents.go:113"]
    end

    ConfigEditor --> JSONHandler
    ConfigEditor --> TOMLHandler
    JSONHandler --> GetJSONFunc
    JSONHandler --> SetJSONFunc
    TOMLHandler --> SetTOMLFunc
```

Sources:
- `docs/subsystems/agent-wiring.md:20-23`
- `docs/reference.md:43-45`
- `internal/agent/agents.go:113-113`
- `internal/agent/claude.go:145-145`

---

## 5.3. Profiles

Magpie supports named snapshots of agent configurations via dedicated profile management logic. A profile maps compound identifiers to specific configuration values across detected agents. 

Users can capture their active multi-agent setup, persist named profiles into ledger files, and restore or switch configurations across all detected agents in a single unified operation [docs/reference.md:81-84]().

For details, see [Profiles](#5.3).

Title: "Profile Snapshot and Application Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ProfileManager["ProfileManager"]
        Snapshotter["CurrentStateSnapshot"]
        Applier["ProfileApplicationEngine"]
    end

    subgraph "Code Entity Space"
        AgentValues["agent.Agent.Values() in internal/agent/agent.go"]
        AgentApply["agent.Agent.Apply() in internal/agent/applied.go:100"]
    end

    ProfileManager --> Snapshotter
    ProfileManager --> Applier
    Snapshotter --> AgentValues
    Applier --> AgentApply
```

Sources:
- `docs/reference.md:81-84`
- `internal/agent/agent.go:122-149`
- `internal/agent/applied.go:100-130`

---

## 5.4. Per-Agent Adapters

Magpie bundles adapters for a wide catalog of supported agents—including Claude Code, Codex, Gemini CLI, DSH, OMP/FX/Hermes, Goose, Zed, VS Code / GitHub Copilot, Cline, Qoder, Kimi, Droid, ZCode, Hanako, Alma, AGY, Cursor Local, WorkBuddy, and AtomCode [docs/reference.md:88-101](). Each adapter defined in `[internal/agent/agents.go]()` maps configuration options to gateway base URLs, auth tokens, and model identifiers.

For details, see [Per-Agent Adapters](#5.4).

Title: "Per-Agent Adapter Routing"
```mermaid
graph TD
    subgraph "Natural Language Space"
        AdapterDispatcher["AdapterDispatcher"]
        ClaudeAdapter["ClaudeAdapter"]
        CodexAdapter["CodexAdapter"]
    end

    subgraph "Code Entity Space"
        ClaudeFunc["agent.claude() in internal/agent/agents.go:100"]
        CodexFunc["agent.codex() in internal/agent/agents.go:100"]
    end

    AdapterDispatcher --> ClaudeAdapter
    AdapterDispatcher --> CodexAdapter
    ClaudeAdapter --> ClaudeFunc
    CodexAdapter --> CodexFunc
```

Sources:
- `docs/reference.md:88-101`
- `internal/agent/agents.go:1-2079`
- `internal/agent/claude.go:26-40`

---

## 5.5. WSL & Cross-Platform Agent Discovery

For Windows environments utilizing Windows Subsystem for Linux (WSL), magpie provides cross-platform agent discovery (`[internal/agent/wsl.go:34-46]`) via process path lookups, WSL distribution rescanning, and automated path translation between Linux and Windows filesystems (`wslrun`).

For details, see [WSL & Cross-Platform Agent Discovery](#5.5).

Title: "WSL Discovery Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        WSLDiscovery["WSLDiscoveryService"]
        PathTranslator["WindowsPathTranslator"]
    end

    subgraph "Code Entity Space"
        WslHomes["sessions.WSLHomes in internal/agent/agents.go:40"]
        WslRunning["sessions.WSLRunning in internal/agent/agents.go:41"]
    end

    WSLDiscovery --> WslHomes
    PathTranslator --> WslRunning
```

Sources:
- `internal/agent/agents.go:39-42`
- `internal/agent/wsl.go:34-46`

---

# Page: Agent Definitions & Detection

# Agent Definitions & Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/reference.md](docs/reference.md)
- [docs/subsystems/agent-wiring.md](docs/subsystems/agent-wiring.md)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/agents.go](internal/agent/agents.go)
- [internal/agent/applied.go](internal/agent/applied.go)
- [internal/agent/applied_test.go](internal/agent/applied_test.go)
- [internal/agent/bili_chain_test.go](internal/agent/bili_chain_test.go)
- [internal/agent/claude.go](internal/agent/claude.go)
- [internal/agent/claude_about_test.go](internal/agent/claude_about_test.go)
- [internal/agent/claude_fable_test.go](internal/agent/claude_fable_test.go)
- [internal/agent/claude_follow_drift_test.go](internal/agent/claude_follow_drift_test.go)
- [internal/agent/codex.go](internal/agent/codex.go)
- [internal/agent/codex_proxy.go](internal/agent/codex_proxy.go)
- [internal/agent/codex_proxy_test.go](internal/agent/codex_proxy_test.go)
- [internal/agent/codex_reached_test.go](internal/agent/codex_reached_test.go)
- [internal/agent/codex_wsl_auto.go](internal/agent/codex_wsl_auto.go)
- [internal/agent/codex_wsl_auto_test.go](internal/agent/codex_wsl_auto_test.go)
- [internal/agent/connect_stale_test.go](internal/agent/connect_stale_test.go)
- [internal/agent/connectinfo.go](internal/agent/connectinfo.go)
- [internal/agent/keptaway.go](internal/agent/keptaway.go)
- [internal/agent/keptaway_lock_test.go](internal/agent/keptaway_lock_test.go)
- [internal/agent/lan_kept_test.go](internal/agent/lan_kept_test.go)
- [internal/agent/listonly_test.go](internal/agent/listonly_test.go)
- [internal/agent/modelprefs_test.go](internal/agent/modelprefs_test.go)
- [internal/agent/proxy_kept_test.go](internal/agent/proxy_kept_test.go)
- [internal/agent/reach.go](internal/agent/reach.go)
- [internal/agent/running_darwin.go](internal/agent/running_darwin.go)
- [internal/agent/running_darwin_test.go](internal/agent/running_darwin_test.go)
- [internal/agent/running_other.go](internal/agent/running_other.go)
- [internal/agent/runninglately.go](internal/agent/runninglately.go)
- [internal/agent/runninglately_test.go](internal/agent/runninglately_test.go)
- [internal/agent/suffix_mode_test.go](internal/agent/suffix_mode_test.go)
- [internal/agent/sync.go](internal/agent/sync.go)
- [internal/agent/sync_keep_test.go](internal/agent/sync_keep_test.go)
- [internal/agent/wsl.go](internal/agent/wsl.go)
- [internal/agent/wsl_more_test.go](internal/agent/wsl_more_test.go)
- [internal/agentenv/agentenv.go](internal/agentenv/agentenv.go)
- [internal/cli/save_sync_behind_test.go](internal/cli/save_sync_behind_test.go)
- [internal/edit/filter_test.go](internal/edit/filter_test.go)
- [internal/gateway/muse.go](internal/gateway/muse.go)
- [internal/gui/tests/agent-stale-copies.test.cjs](internal/gui/tests/agent-stale-copies.test.cjs)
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



## Overview & Scope

The `internal/agent` package serves as the primary subsystem responsible for discovering, inspecting, configuring, and routing local AI coding agents `[internal/agent/agent.go:1-3]`, `[docs/subsystems/agent-wiring.md:3-9]`. It manages where each agent's configuration resides, which fields matter (such as model identifiers, reasoning effort levels, and base URLs), and what values to present in pickers `[docs/subsystems/agent-wiring.md:6-9]`. Furthermore, it tracks state persistence via the `applied.json` ledger, detects external configuration changes (`Drift`), performs reachability validation (`Reach`), and injects routing group models into agent pickers.

Sources: `[internal/agent/agent.go:1-3]()`, `[docs/subsystems/agent-wiring.md:3-9]()`

---

## Core Data Structures: `Agent`, `Field`, and `Option`

The architecture models every supported coding agent as an `Agent` instance containing metadata, binary and directory detection fields (`Bin`, `Dir`, `Path`), and a slice of tunable `Field` parameters. Users interact with these fields through dynamic `Option` lists `[docs/subsystems/agent-wiring.md:15-16]`.

```go
// Option is one value the picker offers for a field.
type Option struct {
	Value   string   `json:"value"`
	Label   string   `json:"label,omitempty"`
	Note    string   `json:"note"`
	Icon    string   `json:"icon,omitempty"`
	Icons   []string `json:"icons,omitempty"`
	Group   string   `json:"group,omitempty"`
	Ref     string   `json:"ref,omitempty"`
	Free    bool     `json:"free,omitempty"`
	Rate    float64  `json:"rate,omitempty"`
	Context int      `json:"context,omitempty"`
}

// Field is one tunable setting of an agent.
type Field struct {
	Key     string
	Label   string
	Get     func() string
	Set     func(string) error
	Options func(cur map[string]string) []Option
	Quiet   bool
	Live    bool
	Follows string
	Own     bool
}

// Agent is one supported coding agent.
type Agent struct {
	ID          string
	Name        string
	Icon        string
	Aliases     []string
	Bin         string
	Dir         string
	Path        string
	Plugin      string
	Fields      []Field
	Native      *NativeConnection
	Notice      func() string
	UA          []string
	ListsModels bool
}
```
*Sources: `[internal/agent/agent.go:24-147]()`*

### Diagram: Agent & Field Mapping Entity Architecture

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        AgentStruct["AgentStruct[internal/agent/agent.go:128-147]"]
        FieldStruct["FieldStruct[internal/agent/agent.go:101-125]"]
        OptionStruct["OptionStruct[internal/agent/agent.go:25-96]"]
        
        AgentStruct -->|"contains slice"| FieldStruct
        FieldStruct -->|"evaluates"| OptionStruct
        
        ClaudeAdapter["claude()[internal/agent/claude.go:1-167]"] -->|"returns *Agent"| AgentStruct
        CodexAdapter["codex()[internal/agent/codex.go:93-93]"] -->|"returns *Agent"| AgentStruct
    end
```
*Sources: `[internal/agent/agent.go:24-147]`, `[internal/agent/claude.go:1-167]`, `[internal/agent/codex.go:93-93]()`*

Sources: `[internal/agent/agent.go:24-147]`, `[docs/subsystems/agent-wiring.md:15-16]()`

---

## Agent Detection & Process Discovery

Magpie inspects the host system to discover installed agents by checking file existence, configuration directories, and binary executables in the system `PATH` `[docs/subsystems/agent-wiring.md:15]`. 

The `All()` function enumerates all built-in agent definitions combined with any plugin-contributed agents `[internal/agent/agents.go:130-134]`, while `Clients()` filters out WSL twins to track active request client identities used by usage and telemetry views `[internal/agent/agents.go:31-38]`.

```go
// All returns every agent magpie knows about, detected or not: its own,
// then those plugins add.
func All() []*Agent {
	home, cfg := homes()
	own := builtins(home, cfg)
	return append(own, pluggedAgents(home, own, nil)...)
}
```
*Sources: `[internal/agent/agents.go:130-134]()`*

Sources: `[internal/agent/agents.go:31-38]`, `[docs/subsystems/agent-wiring.md:15]()`

---

## The `applied.json` Ledger & Drift/Reapply Mechanisms

Because an agent's configuration can be modified externally by installers, third-party switchers, or the agent's internal logic, magpie maintains a persistent record of what it last set on each agent in `applied.json` `[internal/agent/applied.go:23-36]`, `[docs/subsystems/agent-wiring.md:28-30]`.

```go
type applied struct {
	At     time.Time         `json:"at"`
	Fields map[string]string `json:"fields"` // field key → value
	Kept   bool              `json:"kept,omitempty"`
}
```
*Sources: `[internal/agent/applied.go:33-40]()`*

When configuration values diverge from this ledger without traversing magpie's `Apply` function, the agent state is flagged as **Drift** `[internal/agent/applied.go:162-196]`, `[docs/subsystems/agent-wiring.md:19]`.

### Drift Kinds
* `unwired`: The model is set to magpie, but the underlying configuration no longer routes requests through the gateway (`Check`) `[internal/agent/applied.go:135]`.
* `replaced`: A magpie model previously set was replaced by the agent's own native picker `[internal/agent/applied.go:137]`.
* `bypassed`: The configuration file is correct, but recent requests from the agent did not reach the gateway `[internal/agent/applied.go:138]`.
* `unreachable`: The configuration points to an address off loopback that currently does not answer `[internal/agent/applied.go:141]`.
* `proxied`: The configuration is correct, but the agent sends its requests for the gateway through an un-passing proxy `[internal/agent/applied.go:143]`.

### Diagram: Natural Language to Code Entity Space for Drift and Apply Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserAction["UserSelectsModelOrViewsAgentStatus"]
        UIWarning["UIWarningConfigurationDriftDetected"]
    end

    subgraph "CodeEntitySpace"
        AgentApply["AgentApply[internal/agent/applied.go:100-130]"] -->|"records fields"| RecordFunc["record[internal/agent/applied.go:75-91]"]
        RecordFunc -->|"persists state"| AppliedJSON["appliedJson[internal/agent/applied.go:42]"]
        
        AgentDrift["AgentDrift[internal/agent/applied.go:166-196]"] -->|"loads ledger"| AppliedLoad["appliedLoad[internal/agent/applied.go:45-51]"]
        AppliedLoad -->|"compares values"| DriftEvaluation["DriftComparisonLogic[internal/agent/applied.go:166-196]"]
        DriftEvaluation -->|"returns mismatch"| ReturnDrift["ReturnsDriftStruct[internal/agent/applied.go:133-155]"]
        
        UserAction -->|"Triggers update"| AgentApply
        ReturnDrift --> UIWarning
    end
```
*Sources: `[internal/agent/applied.go:42-196]`, `[docs/subsystems/agent-wiring.md:19-21]()`*

Sources: `[internal/agent/applied.go:23-196]`, `[docs/subsystems/agent-wiring.md:19-21]()`

---

## WSL & Cross-Platform Agent Discovery

Agents running inside WSL distros require cross-environment path resolution. The `place` struct (`internal/agent/wsl.go`) encapsulates home directories, path formatting (`spell`), system directories (`sys`), and reachability handlers (`reach`) `[internal/agent/wsl.go:50-76]`. Magpie queries running distros (`wsl.exe -l -q`) to inspect `$HOME` paths and resolve configuration files over `\\wsl.localhost\<distro>` `[internal/agent/wsl.go:34-46]`.

### Diagram: Natural Language Space to Code Entity Space for WSL Discovery

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserWslQuery["UserOpensAgentPanelWithWslDistros"]
        WslDetectNotice["WslAgentStatusAndHomeDiscovered"]
    end

    subgraph "CodeEntitySpace"
        WslListFunc["wslAgents[internal/agent/wsl.go:34-46]"] -->|"queries distribution"| PlaceStruct["placeStruct[internal/agent/wsl.go:50-76]"]
        PlaceStruct -->|"resolves paths"| OpenFunc["place.open[internal/agent/wsl.go:85-96]"]
        OpenFunc -->|"inspects home"| CodexHomeFunc["place.codexHome[internal/agent/wsl.go:116-121]"]
        CodexHomeFunc -->|"validates files"| ExistsFunc["place.exists[internal/agent/wsl.go:156-164]"]
        
        UserWslQuery --> WslListFunc
        ExistsFunc --> WslDetectNotice
    end
```
*Sources: `[internal/agent/wsl.go:34-164]()`*

Sources: `[internal/agent/wsl.go:34-164]`, `[docs/subsystems/agent-wiring.md:15]()`

---

## Stash, Disconnect, and Preview

To ensure clean rollbacks, `stash.json` preserves the configuration state prior to magpie's initial wiring `[docs/subsystems/agent-wiring.md:20]`. When an agent is disconnected, `Disconnect` triggers `Unwire` and restores configuration parameters from the stash `[docs/subsystems/agent-wiring.md:21]`. Additionally, `DisconnectPreview` simulates this process in a sandboxed temporary directory to generate accurate diffs without mutating live files `[docs/subsystems/agent-wiring.md:21]`.

Sources: `[docs/subsystems/agent-wiring.md:20-21]()`

---

## Reach & Gateway Connectivity Checks

When an agent's configuration points to an address off loopback (such as a WSL twin under NAT), magpie evaluates endpoint reachability asynchronously via the `place` abstraction (`wsl.go`) `[internal/agent/wsl.go:34-46]`. If background probes determine that the gateway address does not answer while loopback binding is active, `Drift` surfaces an `unreachable` condition with diagnostic details `[internal/agent/applied.go:137]`, `[docs/subsystems/agent-wiring.md:24]`.

Sources: `[internal/agent/wsl.go:34-46]`, `[internal/agent/applied.go:137]`, `[docs/subsystems/agent-wiring.md:24]()`

---

## Routing Groups and Group Models into Pickers

Model pickers expose options detailing whether models are accessed directly (`Direct`), through magpie (`Via`), on the same account (`Same`), or via a routing group. Routing groups aggregate provider models and route requests through smart failover, weighing, and fallback chains, which are then injected directly into the agent's picker selection list `[internal/agent/agent.go:25-96]`, `[docs/subsystems/agent-wiring.md:16]`.

Sources: `[internal/agent/agent.go:25-96]`, `[docs/subsystems/agent-wiring.md:16]()`

---

# Page: Surgical Config Editing

# Surgical Config Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/codex_route_test.go](internal/agent/codex_route_test.go)
- [internal/agent/grok.go](internal/agent/grok.go)
- [internal/agent/grok_test.go](internal/agent/grok_test.go)
- [internal/edit/toml.go](internal/edit/toml.go)
- [internal/edit/toml_idle.go](internal/edit/toml_idle.go)
- [internal/edit/toml_idle_test.go](internal/edit/toml_idle_test.go)
- [internal/edit/toml_pack_test.go](internal/edit/toml_pack_test.go)
- [internal/edit/toml_test.go](internal/edit/toml_test.go)
- [internal/filememo/filememo.go](internal/filememo/filememo.go)
- [internal/filememo/filememo_test.go](internal/filememo/filememo_test.go)
- [internal/filememo/filememo_windows_test.go](internal/filememo/filememo_windows_test.go)
- [internal/filememo/idle_test.go](internal/filememo/idle_test.go)
- [internal/filememo/key_alloc_test.go](internal/filememo/key_alloc_test.go)
- [internal/filememo/reread_test.go](internal/filememo/reread_test.go)
- [internal/provider/logins_windows_test.go](internal/provider/logins_windows_test.go)
- [internal/steady/steady.go](internal/steady/steady.go)
- [internal/steady/steady_test.go](internal/steady/steady_test.go)
- [internal/steady/steady_windows_test.go](internal/steady/steady_windows_test.go)
- [internal/steady/write_test.go](internal/steady/write_test.go)

</details>



The purpose of `internal/edit`, `internal/steady`, and `internal/filememo` is to perform precise, "surgical" modifications to configuration files (such as TOML, JSON, JSONC, YAML, text, and `.env` formats) without destroying user comments, whitespace, indentation, or custom formatting. Standard parsers (like standard library `json` or third-party TOML/YAML unmarshalers) strip comments and reorder keys upon serialization, which is unacceptable when modifying configuration files managed or hand-edited by users.

Sources: `[internal/edit/toml.go:1-24](), [internal/filememo/filememo.go:1-3](), [internal/steady/steady.go:1-10]()`

---

## Atomic Writes, BOM, and CRLF Line Ending Handling

To prevent partial writes, race conditions, or file corruption when multiple subsystems update agent configurations concurrently (especially on Windows where file locks trigger "Access is denied" errors), writes are handled robustly via `internal/steady` and `internal/edit` [internal/steady/steady.go:1-22](). 

*   `steady.WriteFile` writes through a temporary file created via `os.CreateTemp` in the target directory, flushes it to disk via `steady.Sync`, and performs an atomic rename via `steady.Rename` (`os.Rename`) [internal/steady/steady.go:151-183]().
*   Stale temporary files left behind by crashed or aborted writes are cleaned up via `steady.RemoveStaleTemps` [internal/steady/steady.go:185-206]().
*   Cross-platform compatibility requires preserving line endings (`\r\n` on Windows vs. `\n` on Unix) via helpers like `keepCRLF` [internal/edit/json.go:75-82](), and handling UTF-8 Byte Order Marks (BOM) injected by Windows tools (`TrimBOM` / `keepBOM`).

Diagram: Config Update Pipeline Bridging Natural Language Space to Code Entity Space
```mermaid
graph TD
    UserConfigurationRequest[""UserConfigurationRequest""] -->|"UpdateAgentSettings"| WriteAtomicCall[""edit.WriteAtomic""]
    WriteAtomicCall -->|"EnsureSteadyWrite"| SteadyWriteFile[""steady.WriteFile""]
    SteadyWriteFile -->|"CreateTempFile"| CreateTempCall[""os.CreateTemp""]
    CreateTempCall -->|"FlushToDisk"| SteadySync[""steady.Sync""]
    SteadySync -->|"RenameAtomically"| SteadyRename[""steady.Rename""]
    SteadyRename -->|"PurgeStale"| RemoveTemps[""steady.RemoveStaleTemps""]
```
Sources: `[internal/steady/steady.go:111-206](), [internal/edit/json.go:75-82]()`

---

## TOML Table-Level and Key Editing

For structured TOML configuration blocks (such as provider definitions or plugin profiles), Magpie treats entire tables as atomic units [internal/edit/toml.go:21-24](). Magpie owns the tables it writes, replacing them verbatim while leaving all other lines of the configuration file untouched.

### Key Functions and Data Flow

*   `TOMLTables(path string)`: Lists all explicit ordinary table headers in file order, backed by cached answers (`tomlAnswers`) [internal/edit/toml.go:39-54]().
*   `GetTOMLTable(path, name string)`: Returns the scalar key-value mapping of a specific TOML table [internal/edit/toml.go:96-127]().
*   `SetTOMLTable(path, name string, kvs ...KV)`: Replaces a named TOML table entirely or appends it if absent, handling inline tables and dotted keys [internal/edit/toml.go:139-197]().
*   `tomlAnswersOf(path string)`: Caches parsed top-level keys and table maps using `filememo` to prevent redundant parsing over large configs like Codex's `config.toml` [internal/edit/toml_idle.go:88-96]().

Diagram: TOML Parsing and Table Replacement Pipeline
```mermaid
graph TD
    TOMLFileStorage[""TOMLFileStorage""] -->|"ReadBytes"| FileMemoRead[""filememo.Read""]
    FileMemoRead -->|"ParseTables"| TableParser[""edit.parseTOMLTables""]
    TableParser -->|"LocateSpan"| TableLocator[""edit.parseTOMLTable""]
    TableLocator -->|"ReplaceOrAppend"| TableModifier[""edit.SetTOMLTable""]
    TableModifier -->|"WriteAtomic"| TOMLWriter[""edit.writeTOML""]
```
Sources: `[internal/edit/toml.go:39-197](), [internal/edit/toml_idle.go:88-96]()`

---

## JSON, JSONC, and Environment File Editors

Beyond TOML and YAML, `internal/edit` provides specialized functions for JSON/JSONC documents, array-based configuration items, and environment files.

### Key Functions and JSONC Processing
*   `GetJSON(path, keyPath string)`: Reads a dot-separated key path from a JSON or JSONC file using `gjson` and `jsonc.ToJSONInPlace` [internal/edit/json.go:20-30]().
*   `SetJSON(path string, kvs ...KV)`: Sets one or more key paths while preserving comments, key order, and indentation [internal/edit/json.go:49-70]().
*   `GetJSONItem` / `SetJSONItem` / `DelJSONItem`: Manages top-level JSON arrays by locating objects matching specific criteria maps [internal/edit/jsonarray.go:18-116]().

Sources: `[internal/edit/json.go:20-141](), [internal/edit/jsonarray.go:18-116]()`

---

## YAML Node-Tree Editing

Nested YAML keys are edited through `yaml.v3`'s node tree, which preserves comments and key order with two-space indentation [internal/edit/yaml.go:14-16](). 

### Key Functions

*   `GetYAML(path, keyPath string)`: Reads a dot-separated key path to a scalar from a YAML file [internal/edit/yaml.go:18-28]().
*   `SetYAML(path string, kvs ...KV)`: Sets key paths in a YAML file, automatically creating missing files and parents [internal/edit/yaml.go:117-148]().
*   `DelYAML(path string, keyPaths ...string)`: Removes key paths from a YAML file [internal/edit/yaml.go:178-206]().
*   `EditYAMLNode(path, keyPath string, fn)`: Hands the node at a key path to a callback function for in-place modification [internal/edit/yaml.go:213-226]().

Sources: `[internal/edit/yaml.go:14-226]()`

---

## File Memoization & Concurrency Integration (`filememo`)

To prevent excessive disk I/O when multiple subsystems inspect agent configurations repeatedly (e.g., during catalog synchronization or GUI state refreshes), `internal/filememo` caches parsed file contents until file modification time (`ModTime`) or size changes [internal/filememo/filememo.go:1-35](). 

*   `Hold()`: Temporarily prevents re-reading unchanged files during request lifecycles using reference counting (`holds`) [internal/filememo/filememo.go:113-122]().
*   `Forget()`: Invalidates memoized file entries and increments generation counters (`gen`) whenever Magpie performs a write operation [internal/filememo/filememo.go:126-132]().
*   `Written()`: Provides channels for background loops to wait on file changes without aggressive polling [internal/filememo/filememo.go:168-175]().
*   Idle sweeping (`sweepIdle`) drops unreferenced parses after `idleFor` (5 minutes) to keep memory consumption low [internal/filememo/filememo.go:79-96]().

Sources: `[internal/filememo/filememo.go:1-197]()`

---

# Page: Profiles

# Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/profile/profile.go](internal/profile/profile.go)
- [internal/profile/profile_test.go](internal/profile/profile_test.go)
- [internal/tui/custom_provider_test.go](internal/tui/custom_provider_test.go)
- [internal/tui/pages.go](internal/tui/pages.go)
- [internal/tui/remote_magpie_test.go](internal/tui/remote_magpie_test.go)
- [internal/tui/tui.go](internal/tui/tui.go)
- [internal/tui/tui_test.go](internal/tui/tui_test.go)
- [internal/tui/usage_test.go](internal/tui/usage_test.go)

</details>



## Purpose and Scope
The `profile` package (`internal/profile`) provides a mechanism for serializing, storing, and applying named configuration snapshots across all detected AI coding agents in `magpie` [internal/profile/profile.go:1-4](). Beyond standard agent-specific fields (such as model identifiers and base URLs), a `Profile` captures an entire multi-agent environment state including shared library setups (MCP servers, instructions, skills) and agent-specific model lists [internal/profile/profile.go:21-34](). This enables users to switch between operational setups instantly [internal/profile/profile.go:1-4]().

Sources: [internal/profile/profile.go:1-35]()

---

## Core Data Structures & Storage
The fundamental unit of state is the `Profile` struct, which contains mapped agent fields (`Fields`), library configurations (`Library`), and model lists (`Models`) [internal/profile/profile.go:21-34]().

Profiles are persisted on disk as a JSON object inside `profiles.json` located under the configuration directory resolved by `appdir.Config()` [internal/profile/profile.go:96-97](). Robust loading uses fallback recovery via `lastgood.Fallback` if a crash leaves a zero-byte or corrupt file [internal/profile/profile.go:109-119]().

### Key Functions & Methods
- `profile.Path()`: Resolves the absolute file system path to `profiles.json` [internal/profile/profile.go:96-97]().
- `profile.Load()`: Reads and unmarshals profiles from disk with crash safety [internal/profile/profile.go:99-121]().
- `profile.UnmarshalJSON()` / `MarshalJSON()`: Handles backward-compatibility with older profiles containing only raw fields as well as newer structures embedding `library` and `models` keys [internal/profile/profile.go:44-94]().

Title: "Profile Snapshot Persistence Flow"
```mermaid
graph TD
    UserCommand["UserCommandRequest"] --> profileLoad["profile.Load"]
    profileLoad --> editRead["edit.Read"]
    editRead --> PathFile["Path:profiles.json"]
    PathFile --> jsonUnmarshal["json.Unmarshal"]
    jsonUnmarshal --> ProfileMap["map[string]Profile"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        profileLoad
        editRead
        jsonUnmarshal
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserCommand
        PathFile
        ProfileMap
    end
```
Sources: [internal/profile/profile.go:21-121]()

---

## Snapshotting and Management Operations
Capturing state involves inspecting discovered agents, model lists, and library states [internal/profile/profile.go:149-184]().

### Snapshotting Logic
- `profile.Fields()`: Iterates over `agent.Detected()` to collect `agent_id.field_name` pairs [internal/profile/profile.go:151-159]().
- `profile.ModelLists()`: Captures model visibility and ordering per agent [internal/profile/profile.go:163-170]().
- `profile.Snapshot()`: Combines fields, model lists, and an optional `library.Snapshot()` into a complete `Profile` instance [internal/profile/profile.go:172-184]().

### CRUD Operations
- **Save**: `profile.Save(name, p)` normalizes whitespace, loads existing profiles, inserts the new map, and flushes atomically using `edit.WriteAtomic()` [internal/profile/profile.go:186-198]().
- **Delete**: `profile.Delete(name)` removes a named snapshot from the loaded map and rewrites the store [internal/profile/profile.go:200-211]().
- **Rename**: `profile.Rename(old, to)` updates the profile key in `profiles.json` without re-snapshotting, ensuring active profile sessions persist under the new name [internal/profile/profile.go:218-240]().

Title: "Snapshot Creation and CRUD Flow"
```mermaid
graph TD
    SaveCommand["SaveProfileRequest"] --> profileSnapshot["profile.Snapshot"]
    profileSnapshot --> agentDetected["agent.Detected"]
    profileSnapshot --> librarySnapshot["library.Snapshot"]
    profileSnapshot --> profileSave["profile.Save"]
    profileSave --> editWriteAtomic["edit.WriteAtomic"]

    subgraph CodeEntitySpace2 ["Code Entity Space"]
        profileSnapshot
        agentDetected
        librarySnapshot
        profileSave
        editWriteAtomic
    end

    subgraph NaturalLanguageSpace2 ["Natural Language Space"]
        SaveCommand
    end
```
Sources: [internal/profile/profile.go:149-240]()

---

## Profile Application (`Apply`)
Applying a profile updates agent configurations, restores model filtering lists, and re-applies library target states. Profiles can name agents that are not currently present on the machine (to support syncing across different hardware setups); `Apply` skips undetected agents to prevent writing unwanted configuration files or marking agents as installed [internal/profile/profile_test.go:174-202]().

Sources: [internal/profile/profile_test.go:174-202]()

---

## User Interfaces: CLI & TUI Integration
Profiles are exposed via terminal commands and interactive TUI states. The core command router dispatches subcommands (`save`, `use`, `rm`, `list`) to profile management functions. In the TUI component (`internal/tui`), users navigate profile lists to instantly reload snapshots without manual configuration editing [internal/tui/tui.go:60-70]().

Sources: [internal/tui/tui.go:60-70](), [internal/profile/profile.go:186-211]()

---

# Page: Per-Agent Adapters

# Per-Agent Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/agentenv_test.go](internal/agent/agentenv_test.go)
- [internal/agent/air.go](internal/agent/air.go)
- [internal/agent/air_test.go](internal/agent/air_test.go)
- [internal/agent/alma.go](internal/agent/alma.go)
- [internal/agent/alma_caps_test.go](internal/agent/alma_caps_test.go)
- [internal/agent/alma_seen_test.go](internal/agent/alma_seen_test.go)
- [internal/agent/alma_test.go](internal/agent/alma_test.go)
- [internal/agent/antigravity_windows_app_test.go](internal/agent/antigravity_windows_app_test.go)
- [internal/agent/apprestart.go](internal/agent/apprestart.go)
- [internal/agent/apprestart_other.go](internal/agent/apprestart_other.go)
- [internal/agent/apprestart_test.go](internal/agent/apprestart_test.go)
- [internal/agent/apprestart_windows.go](internal/agent/apprestart_windows.go)
- [internal/agent/claude_in_desktop_test.go](internal/agent/claude_in_desktop_test.go)
- [internal/agent/claudedesktop.go](internal/agent/claudedesktop.go)
- [internal/agent/claudedesktop_installed_test.go](internal/agent/claudedesktop_installed_test.go)
- [internal/agent/claudedesktop_test.go](internal/agent/claudedesktop_test.go)
- [internal/agent/cline.go](internal/agent/cline.go)
- [internal/agent/cline_test.go](internal/agent/cline_test.go)
- [internal/agent/cliupdate.go](internal/agent/cliupdate.go)
- [internal/agent/cliupdate_opencode2_test.go](internal/agent/cliupdate_opencode2_test.go)
- [internal/agent/cliupdate_runs_test.go](internal/agent/cliupdate_runs_test.go)
- [internal/agent/cliupdate_scripts_test.go](internal/agent/cliupdate_scripts_test.go)
- [internal/agent/cliupdate_shim.go](internal/agent/cliupdate_shim.go)
- [internal/agent/cliupdate_shim_test.go](internal/agent/cliupdate_shim_test.go)
- [internal/agent/cliupdate_test.go](internal/agent/cliupdate_test.go)
- [internal/agent/commandcode.go](internal/agent/commandcode.go)
- [internal/agent/commandcode_test.go](internal/agent/commandcode_test.go)
- [internal/agent/copilotjetbrains.go](internal/agent/copilotjetbrains.go)
- [internal/agent/crush_test.go](internal/agent/crush_test.go)
- [internal/agent/desktopapp.go](internal/agent/desktopapp.go)
- [internal/agent/desktopapp_other.go](internal/agent/desktopapp_other.go)
- [internal/agent/desktopapp_test.go](internal/agent/desktopapp_test.go)
- [internal/agent/desktopapp_windows.go](internal/agent/desktopapp_windows.go)
- [internal/agent/droid.go](internal/agent/droid.go)
- [internal/agent/droid_test.go](internal/agent/droid_test.go)
- [internal/agent/dsh.go](internal/agent/dsh.go)
- [internal/agent/dsh_creds_test.go](internal/agent/dsh_creds_test.go)
- [internal/agent/dsh_desktop_test.go](internal/agent/dsh_desktop_test.go)
- [internal/agent/dsh_idle.go](internal/agent/dsh_idle.go)
- [internal/agent/dsh_idle_test.go](internal/agent/dsh_idle_test.go)
- [internal/agent/dsh_lead_test.go](internal/agent/dsh_lead_test.go)
- [internal/agent/dsh_official_test.go](internal/agent/dsh_official_test.go)
- [internal/agent/dsh_parses_idle_test.go](internal/agent/dsh_parses_idle_test.go)
- [internal/agent/dsh_route_test.go](internal/agent/dsh_route_test.go)
- [internal/agent/dsh_test.go](internal/agent/dsh_test.go)
- [internal/agent/effort_test.go](internal/agent/effort_test.go)
- [internal/agent/fx.go](internal/agent/fx.go)
- [internal/agent/fx_test.go](internal/agent/fx_test.go)
- [internal/agent/gatewaykey.go](internal/agent/gatewaykey.go)
- [internal/agent/goose.go](internal/agent/goose.go)
- [internal/agent/goose_test.go](internal/agent/goose_test.go)
- [internal/agent/group_cost_test.go](internal/agent/group_cost_test.go)
- [internal/agent/hanako.go](internal/agent/hanako.go)
- [internal/agent/hanako_test.go](internal/agent/hanako_test.go)
- [internal/agent/hermes.go](internal/agent/hermes.go)
- [internal/agent/hermes_test.go](internal/agent/hermes_test.go)
- [internal/agent/image_input_test.go](internal/agent/image_input_test.go)
- [internal/agent/install.go](internal/agent/install.go)
- [internal/agent/install_test.go](internal/agent/install_test.go)
- [internal/agent/kept_effort_test.go](internal/agent/kept_effort_test.go)
- [internal/agent/kimi.go](internal/agent/kimi.go)
- [internal/agent/kimi_efforts_test.go](internal/agent/kimi_efforts_test.go)
- [internal/agent/kimi_test.go](internal/agent/kimi_test.go)
- [internal/agent/least_allocs_test.go](internal/agent/least_allocs_test.go)
- [internal/agent/legacy.go](internal/agent/legacy.go)
- [internal/agent/legacy_test.go](internal/agent/legacy_test.go)
- [internal/agent/main_test.go](internal/agent/main_test.go)
- [internal/agent/minimax.go](internal/agent/minimax.go)
- [internal/agent/minimax_test.go](internal/agent/minimax_test.go)
- [internal/agent/new_session_effort_test.go](internal/agent/new_session_effort_test.go)
- [internal/agent/omp.go](internal/agent/omp.go)
- [internal/agent/omp_scope.go](internal/agent/omp_scope.go)
- [internal/agent/omp_scope_test.go](internal/agent/omp_scope_test.go)
- [internal/agent/omp_test.go](internal/agent/omp_test.go)
- [internal/agent/openchamber.go](internal/agent/openchamber.go)
- [internal/agent/opencode_cache_key_test.go](internal/agent/opencode_cache_key_test.go)
- [internal/agent/opencode_providers.go](internal/agent/opencode_providers.go)
- [internal/agent/opencode_v2.go](internal/agent/opencode_v2.go)
- [internal/agent/opencode_v2_test.go](internal/agent/opencode_v2_test.go)
- [internal/agent/opencode_variants_test.go](internal/agent/opencode_variants_test.go)
- [internal/agent/output_kept.go](internal/agent/output_kept.go)
- [internal/agent/output_kept_test.go](internal/agent/output_kept_test.go)
- [internal/agent/pencil.go](internal/agent/pencil.go)
- [internal/agent/pencil_test.go](internal/agent/pencil_test.go)
- [internal/agent/pi_test.go](internal/agent/pi_test.go)
- [internal/agent/qoder.go](internal/agent/qoder.go)
- [internal/agent/qoder_test.go](internal/agent/qoder_test.go)
- [internal/agent/rename.go](internal/agent/rename.go)
- [internal/agent/rename_group_test.go](internal/agent/rename_group_test.go)
- [internal/agent/sync_test.go](internal/agent/sync_test.go)
- [internal/agent/testdata/.gitattributes](internal/agent/testdata/.gitattributes)
- [internal/agent/testdata/mise-windows/node/snow](internal/agent/testdata/mise-windows/node/snow)
- [internal/agent/testdata/mise-windows/node/snow.cmd](internal/agent/testdata/mise-windows/node/snow.cmd)
- [internal/agent/testdata/mise-windows/shims-exe/.mode](internal/agent/testdata/mise-windows/shims-exe/.mode)
- [internal/agent/testdata/mise-windows/shims-file/.mode](internal/agent/testdata/mise-windows/shims-file/.mode)
- [internal/agent/testdata/mise-windows/shims-file/snow](internal/agent/testdata/mise-windows/shims-file/snow)
- [internal/agent/vscode.go](internal/agent/vscode.go)
- [internal/agent/vscode_detect_test.go](internal/agent/vscode_detect_test.go)
- [internal/agent/vscode_portable_test.go](internal/agent/vscode_portable_test.go)
- [internal/agent/vscode_test.go](internal/agent/vscode_test.go)
- [internal/agent/workbuddy.go](internal/agent/workbuddy.go)
- [internal/agent/workbuddy_test.go](internal/agent/workbuddy_test.go)
- [internal/agent/wsl_startup_test.go](internal/agent/wsl_startup_test.go)
- [internal/agent/zcode.go](internal/agent/zcode.go)
- [internal/agent/zcode_restart_test.go](internal/agent/zcode_restart_test.go)
- [internal/agent/zcode_test.go](internal/agent/zcode_test.go)
- [internal/agent/zoocode.go](internal/agent/zoocode.go)
- [internal/appdir/env.go](internal/appdir/env.go)
- [internal/appdir/env_test.go](internal/appdir/env_test.go)
- [internal/appdir/minimax.go](internal/appdir/minimax.go)
- [internal/appdir/minimax_test.go](internal/appdir/minimax_test.go)
- [internal/appdir/zcode.go](internal/appdir/zcode.go)
- [internal/desktopdir/desktopdir.go](internal/desktopdir/desktopdir.go)
- [internal/desktopdir/desktopdir_test.go](internal/desktopdir/desktopdir_test.go)
- [internal/gateway/agy_agent_test.go](internal/gateway/agy_agent_test.go)
- [internal/gateway/claude_code_websearch_test.go](internal/gateway/claude_code_websearch_test.go)
- [internal/gateway/flat_model_test.go](internal/gateway/flat_model_test.go)
- [internal/gateway/kimi_effort_test.go](internal/gateway/kimi_effort_test.go)
- [internal/gateway/lan_proxy_test.go](internal/gateway/lan_proxy_test.go)
- [internal/gateway/vscode_agent_host_test.go](internal/gateway/vscode_agent_host_test.go)
- [internal/gateway/workbuddy_named_test.go](internal/gateway/workbuddy_named_test.go)
- [internal/gui/agent_models_own_test.go](internal/gui/agent_models_own_test.go)
- [internal/gui/assets/icons/air.svg](internal/gui/assets/icons/air.svg)
- [internal/gui/assets/icons/commandcode.svg](internal/gui/assets/icons/commandcode.svg)
- [internal/gui/assets/icons/factory.svg](internal/gui/assets/icons/factory.svg)
- [internal/gui/pencil_state_test.go](internal/gui/pencil_state_test.go)
- [internal/gui/tests/agent-models-own.test.cjs](internal/gui/tests/agent-models-own.test.cjs)
- [internal/gui/tests/claude-in-desktop.test.cjs](internal/gui/tests/claude-in-desktop.test.cjs)
- [internal/gui/tests/desktop-history.test.cjs](internal/gui/tests/desktop-history.test.cjs)
- [internal/gui/tests/hermes-profile-row.test.cjs](internal/gui/tests/hermes-profile-row.test.cjs)
- [internal/gui/tests/kimi-thinking.test.cjs](internal/gui/tests/kimi-thinking.test.cjs)
- [internal/library/agent_mcp_test.go](internal/library/agent_mcp_test.go)
- [internal/library/agent_skills_test.go](internal/library/agent_skills_test.go)
- [internal/library/desktop3p_test.go](internal/library/desktop3p_test.go)
- [internal/library/hermes_mcp_test.go](internal/library/hermes_mcp_test.go)
- [internal/library/hooks.go](internal/library/hooks.go)
- [internal/library/hooks_test.go](internal/library/hooks_test.go)
- [internal/library/mcp_reap.go](internal/library/mcp_reap.go)
- [internal/library/mcp_reap_test.go](internal/library/mcp_reap_test.go)
- [internal/library/mcp_tools_off.go](internal/library/mcp_tools_off.go)
- [internal/library/targets_gone_test.go](internal/library/targets_gone_test.go)
- [internal/proc/family.go](internal/proc/family.go)
- [internal/proc/family_test.go](internal/proc/family_test.go)
- [internal/proc/list.go](internal/proc/list.go)
- [internal/proc/list_other.go](internal/proc/list_other.go)
- [internal/proc/list_test.go](internal/proc/list_test.go)
- [internal/proc/list_windows.go](internal/proc/list_windows.go)
- [internal/proc/list_windows_test.go](internal/proc/list_windows_test.go)
- [internal/provider/flat.go](internal/provider/flat.go)
- [internal/provider/flat_test.go](internal/provider/flat_test.go)
- [site/public/icons/commandcode.svg](site/public/icons/commandcode.svg)
- [site/public/icons/factory.svg](site/public/icons/factory.svg)

</details>



## Purpose and Scope
This page documents the per-agent integration layer in Magpie (`internal/agent/`), which bridges the local gateway proxy with diverse AI coding agents and desktop applications. Magpie abstracts away disparate agent configuration schemas—ranging from JSON/JSONC to YAML, TOML, and SQLite databases—allowing unified model selection, thinking-effort mappings, atomic configuration edits, and local gateway redirection. It also details the CLI update shims (`[internal/agent/cliupdate.go:1-153]()`) and environment isolation via `agentenv` (`[internal/agentenv/agentenv.go:1-117]()`).

Sources: `[internal/agent/dsh.go:1-177]()`, `[internal/agent/cliupdate.go:1-153]()`

---

## Architecture & General Adapter Model

Every supported agent is represented by the `Agent` struct defined across `internal/agent/`. It specifies how Magpie discovers configuration paths, checks wiring status (`Joined`), synchronizes model catalogs (`Sync`), unwires configurations (`Unwire`), and exposes configuration fields (`Fields`) such as model pickers and reasoning efforts to the Magpie UI.

When an agent is configured to run through Magpie, the adapter modifies native configuration files to point to the local loopback gateway (`gateway.URL()`) and injects the appropriate gateway API key or credential reference (`gateway.TokenFor(...)`). If uninstalled or unplugged, the adapter restores stashed previous configurations via atomic surgical file updates (`[internal/agent/zed.go:18-135]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserChoice["User Model Selection"]
        AgentApp["Agent Native Application"]
    end

    subgraph "CodeEntitySpace"
        FieldAPI["Agent.Fields (model, effort)"]
        SyncLogic["Agent.Sync() / Agent.Unwire()"]
        Editor["internal/edit package"]
        ConfigFiles["Native Agent Config Files"]
        ProxyGateway["gateway.URL() / Local Proxy"]
    end

    UserChoice -->|Selects Model| FieldAPI
    FieldAPI --> SyncLogic
    SyncLogic --> Editor
    Editor -->|Atomic Write| ConfigFiles
    ConfigFiles -->|HTTP Requests| ProxyGateway
    ProxyGateway --> AgentApp

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class UserChoice,AgentApp,FieldAPI,SyncLogic,Editor,ConfigFiles,ProxyGateway default;
```

Sources: `[internal/agent/dsh.go:79-167]()`, `[internal/agent/omp.go:119-165]()`, `[internal/agent/zed.go:47-135]()`

---

## Agent Discovery & Environment Isolation (`agentenv`)

The discovery subsystem relies on environment variables defined in `[internal/agentenv/agentenv.go:1-117]()` to locate agent config folders across standard locations, user profiles, WSL boundaries, and containerized runtimes. Test sandboxes clear these variables to ensure isolated testing (`agentenv.Vars`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ScanRequest["Discover Installed Agents"]
    end

    subgraph "CodeEntitySpace"
        EnvList["agentenv.Vars (internal/agentenv/agentenv.go)"]
        FinderFunc["Agent.Detected() / Find()"]
        CheckFunc["Agent.Joined() / Agent.Check()"]
        SyncFunc["Agent.Sync()"]
    end

    ScanRequest --> EnvList
    EnvList --> FinderFunc
    FinderFunc -->|Config Found| CheckFunc
    CheckFunc -->|Needs Update| SyncFunc

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class ScanRequest,EnvList,FinderFunc,CheckFunc,SyncFunc default;
```

Sources: `[internal/agentenv/agentenv.go:1-85]()`, `[internal/agent/goose_test.go:23-47]()`

---

## CLI Update Shims & Lifecycle Management (`cliupdate`)

Magpie tracks and manages agent command-line interfaces through `[internal/agent/cliupdate.go:1-153]()`. The `CLI` struct exposes version details, update availability, and installation vectors (`via`: npm, bun, pnpm, brew, or self-update).

```go
type CLI struct {
	Version string `json:"version,omitempty"`
	Latest  string `json:"latest,omitempty"`
	Via     string `json:"via,omitempty"`
	Command string `json:"command,omitempty"`
	Update  bool   `json:"update,omitempty"`
	App     string `json:"app,omitempty"`
	Admin   bool   `json:"admin,omitempty"`
	Path    string `json:"path,omitempty"`
	OffPath bool   `json:"offPath,omitempty"`
}
```

The `cliSpecs` map defines how different agents (`claude`, `codex`, `gemini`, `grok`, `pi`, etc.) are packaged on npm, Homebrew, or via proprietary vendor updaters.

Sources: `[internal/agent/cliupdate.go:35-153]()`

---

## Catalog of Supported Agent Adapters

### 1. Claude (`claude`)
* **Mechanism:** Integrates via `CLAUDE_CONFIG_DIR`, adjusting settings to point to the gateway's Anthropic messages endpoint and injecting session tracking metadata.
* **Key Files:** `[internal/agent/claudedesktop.go:1-114]`, `[internal/agent/claudedesktop_test.go:1-33]()`

### 2. Codex (`codex`)
* **Mechanism:** Manages configuration under `CODEX_HOME` or `CODEX_SQLITE_HOME`, updating model selection, endpoint bindings, and local request signing/normalization rules.
* **Key Files:** `[internal/agent/sync_test.go:1-56]()`

### 3. Gemini (`gemini`)
* **Mechanism:** Configured via `GEMINI_CLI_HOME`, linking native Gemini protocol formats to Magpie's translation gateway.
* **Key Files:** `[internal/agent/cliupdate.go:110-130]()`

### 4. DeepSeek Harness (`dsh`)
* **Mechanism:** DeepSeek Harness loads configuration from profile-specific patch files (`cordis.patch.yml`) or legacy config structures (`[internal/agent/dsh.go:3-39]()`). Magpie integrates as a custom model provider under the `llm-pi-ai` entry (`[internal/agent/dsh.go:64-68]()`), provisioning `MAGPIE_GATEWAY_KEY` into `~/.dsh/.env`.
* **Key Files:** `[internal/agent/dsh.go:1-177]()`, `[internal/agent/dsh_route_test.go:1-125]()`

### 5. Oh-My-Pi, FX, and Hermes (`omp`, `fx`, `hermes`)
* **Mechanism:** Maintains settings in `~/.omp/agent/config.yml` (or via `PI_CONFIG_DIR`, `OMP_PROFILE`) (`[internal/agent/omp.go:3-117]()`). Magpie registers itself as a keyless loopback provider in `models.yml` and updates role definitions under `modelRoles` and retry fallback chains (`[internal/agent/omp.go:3-39]()`). Hermes updates bot profile configs in `$HERMES_HOME` (`[internal/agent/hermes.go:3-24]()`).
* **Key Files:** `[internal/agent/omp.go:1-148]()`, `[internal/agent/fx.go:1-1]()`, `[internal/agent/hermes.go:1-52]()`, `[internal/agent/omp_test.go:1-1]()`

### 6. Goose (`goose`)
* **Mechanism:** Block's Goose agent maintains configuration under XDG config paths (`~/.config/goose/config.yaml`) and custom provider JSON documents. Magpie provisions a custom provider file (`gooseProviderPath`) with `"engine": "openai"`, the local gateway URL, and context/reasoning capabilities.
* **Key Files:** `[internal/agent/goose.go:1-1]()`, `[internal/agent/goose_test.go:1-50]()`

### 7. Zed Editor (`zed`)
* **Mechanism:** Zed stores editor settings in `settings.json` and gateway API keys directly in the OS native credential store via `saveZedCredential`. Magpie configures `language_models.openai_compatible.magpie` and sets reasoning efforts.
* **Key Files:** `[internal/agent/zed.go:1-50]()`, `[internal/agent/zed_test.go:1-30]()`

### 8. VS Code / GitHub Copilot (`vscode/copilot`)
* **Mechanism:** Manages extension settings and Copilot CLI configurations under `COPILOT_HOME`, translating model bindings to gateway endpoints.
* **Key Files:** `[internal/agent/cliupdate.go:130-150]()`

### 9. Cline (`cline`)
* **Mechanism:** Configures Cline's folder structure (`CLINE_DIR`, `CLINE_DATA_DIR`, `CLINE_MCP_SETTINGS_PATH`), writing API providers and MCP bridge parameters.
* **Key Files:** `[internal/agent/cline.go:1-1]()`, `[internal/agent/cline_test.go:1-1]()`

### 10. Qoder (`qoder`)
* **Mechanism:** Manages Qoder configuration folders (`QODER_CONFIG_DIR`, `QODERCN_CONFIG_DIR`), injecting gateway endpoints and custom provider rules.
* **Key Files:** `[internal/agent/qoder.go:1-1]()`, `[internal/agent/qoder_test.go:1-1]()`

### 11. Kimi Code (`kimi`)
* **Mechanism:** Moonshot's Kimi CLI keeps settings in `config.toml` under `~/.kimi-code` (`KIMI_CODE_HOME`) or legacy `~/.kimi` (`KIMI_SHARE_DIR`). Magpie adds itself as the provider `magpie` with model tables and thinking capability caps.
* **Key Files:** `[internal/agent/kimi.go:1-20]()`, `[internal/agent/kimi_test.go:1-1]()`

### 12. Droid (`droid`)
* **Mechanism:** Overrides factory home paths via `FACTORY_HOME_OVERRIDE` and updates agent endpoint assignments.
* **Key Files:** `[internal/agent/sync_test.go:1-170]()`

### 13. ZCode (`zcode`)
* **Mechanism:** Zhipu's desktop app manages providers in `~/.zcode/v2/config.json` and `provider_config.json` (`[internal/agent/zcode.go:20-52]()`). Magpie writes both legacy and rule-based provider schemas, exposing Anthropic-compatible endpoints with custom context windows, output token limits, and reasoning variant options (`[internal/agent/zcode.go:131-165]()`).
* **Key Files:** `[internal/agent/zcode.go:1-75]()`, `[internal/agent/zcode_test.go:1-50]()`

### 14. OpenHanako (`hanako`)
* **Mechanism:** Manages models and provider catalogs under `HANA_HOME` (defaulting to `~/.hanako`). Magpie updates `provider-catalog.json` with a dedicated `magpie` provider entry.
* **Key Files:** `[internal/agent/hanako.go:1-1]()`, `[internal/agent/hanako_test.go:1-50]()`

### 15. Alma (`alma`)
* **Mechanism:** Configures `alma-server` data directories (`ALMA_DATA_DIR`) for headless or desktop agent integration.
* **Key Files:** `[internal/agentenv/agentenv.go:70-75]()`

### 16. Agravity / Google Antigravity (`agy`)
* **Mechanism:** Integrates with Google Cloud / Vertex AI credentials (`GOOGLE_APPLICATION_CREDENTIALS`, `CLOUDSDK_CONFIG`) to route agent calls through Magpie.
* **Key Files:** `[internal/agentenv/agentenv.go:95-105]()`

### 17. Cursor Private Inference (`cursor-local`)
* **Mechanism:** Identified via `product.json` (`"nameShort": "Cursor Private Inference"`). Reads endpoint configurations from environment variables (`CURSOR_LOCAL_AGENT_BASE_URL`, `CURSOR_LOCAL_AGENT_API_KEY`). Magpie persists these variables into host environment managers.
* **Key Files:** `[internal/agent/cursorlocal.go:1-46]()`, `[internal/agent/cursorlocal_test.go:1-1]()`

### 18. WorkBuddy (`workbuddy`)
* **Mechanism:** Configures `WORKBUDDY_CONFIG_DIR` and model JSON files, capping output tokens and translating endpoint parameters (`[internal/agent/workbuddy.go:3-31]()`). Supports both standard WorkBuddy and WorkBuddy AI (`~/.workbuddy-ai`) international builds.
* **Key Files:** `[internal/agent/workbuddy.go:1-62]()`, `[internal/agent/workbuddy_test.go:1-30]()`

### 19. AtomCode (`atomcode`)
* **Mechanism:** Manages TOML-based configurations under `ATOMCODE_HOME`, applying custom window and output token caps during synchronization.
* **Key Files:** `[internal/agent/atomcode.go:1-1]`, `[internal/agent/sync_test.go:1-172]()`

Sources: `[internal/agent/dsh.go:1-177]()`, `[internal/agent/omp.go:1-148]()`, `[internal/agent/goose.go:1-1]()`, `[internal/agent/zed.go:1-50]()`, `[internal/agent/zcode.go:1-75]()`, `[internal/agent/kimi.go:1-20]()`, `[internal/agent/hermes.go:1-52]()`, `[internal/agent/cliupdate.go:1-153]()`, `[internal/agentenv/agentenv.go:1-117]()`

---

# Page: WSL & Cross-Platform Agent Discovery

# WSL & Cross-Platform Agent Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/reference.md](docs/reference.md)
- [docs/subsystems/agent-wiring.md](docs/subsystems/agent-wiring.md)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/agents.go](internal/agent/agents.go)
- [internal/agent/applied.go](internal/agent/applied.go)
- [internal/agent/claude.go](internal/agent/claude.go)
- [internal/agent/codex.go](internal/agent/codex.go)
- [internal/agent/wsl.go](internal/agent/wsl.go)
- [internal/agent/wsl_more_test.go](internal/agent/wsl_more_test.go)
- [internal/agentenv/agentenv.go](internal/agentenv/agentenv.go)
- [internal/appdir/claude_homes_test.go](internal/appdir/claude_homes_test.go)
- [internal/dirent/each_test.go](internal/dirent/each_test.go)
- [internal/dirent/stat_size_test.go](internal/dirent/stat_size_test.go)
- [internal/dirent/stats.go](internal/dirent/stats.go)
- [internal/dirent/stats_darwin.go](internal/dirent/stats_darwin.go)
- [internal/dirent/stats_other.go](internal/dirent/stats_other.go)
- [internal/dirent/stats_test.go](internal/dirent/stats_test.go)
- [internal/dirent/watch.go](internal/dirent/watch.go)
- [internal/dirent/watch_darwin.go](internal/dirent/watch_darwin.go)
- [internal/dirent/watch_other.go](internal/dirent/watch_other.go)
- [internal/dirent/watch_since_test.go](internal/dirent/watch_since_test.go)
- [internal/dirent/watch_test.go](internal/dirent/watch_test.go)
- [internal/gui/page_memory.go](internal/gui/page_memory.go)
- [internal/gui/page_memory_test.go](internal/gui/page_memory_test.go)
- [internal/netproxy/shell.go](internal/netproxy/shell.go)
- [internal/netproxy/shell_test.go](internal/netproxy/shell_test.go)
- [internal/proc/path_other.go](internal/proc/path_other.go)
- [internal/proc/path_other_test.go](internal/proc/path_other_test.go)
- [internal/proc/path_windows.go](internal/proc/path_windows.go)
- [internal/provider/import_agy.go](internal/provider/import_agy.go)
- [internal/provider/import_agy_test.go](internal/provider/import_agy_test.go)
- [internal/sessions/cache_idle.go](internal/sessions/cache_idle.go)
- [internal/sessions/cache_idle_test.go](internal/sessions/cache_idle_test.go)
- [internal/sessions/calls_codebuddy_test.go](internal/sessions/calls_codebuddy_test.go)
- [internal/sessions/claude_homes_test.go](internal/sessions/claude_homes_test.go)
- [internal/sessions/codex_archive_test.go](internal/sessions/codex_archive_test.go)
- [internal/sessions/codex_discovery.go](internal/sessions/codex_discovery.go)
- [internal/sessions/codex_discovery_windows.go](internal/sessions/codex_discovery_windows.go)
- [internal/sessions/codex_distinct_alloc_test.go](internal/sessions/codex_distinct_alloc_test.go)
- [internal/sessions/files_kept.go](internal/sessions/files_kept.go)
- [internal/sessions/files_kept_test.go](internal/sessions/files_kept_test.go)
- [internal/sessions/lists_kept_test.go](internal/sessions/lists_kept_test.go)
- [internal/sessions/one_listing.go](internal/sessions/one_listing.go)
- [internal/sessions/one_listing_test.go](internal/sessions/one_listing_test.go)
- [internal/sessions/refresh_shared_test.go](internal/sessions/refresh_shared_test.go)
- [internal/sessions/stat_files_listing_test.go](internal/sessions/stat_files_listing_test.go)
- [internal/sessions/uuid_set.go](internal/sessions/uuid_set.go)
- [internal/sessions/uuid_set_test.go](internal/sessions/uuid_set_test.go)
- [internal/update/cli_path_other.go](internal/update/cli_path_other.go)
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



This page details the implementation of Windows Subsystem for Linux (WSL) integration, cross-platform path translation, per-distro agent detection, shell environment discovery (`internal/proc`), and dirent/session management within `magpie`. It covers how `magpie` discovers AI coding agents residing inside WSL distros, bridges the gateway across Windows and Linux boundaries, manages sessions across virtualized file systems, and normalizes execution paths [internal/agent/wsl.go:34-45]().

---

## 1. WSL Architecture & Distro Probing

`magpie` runs natively on Windows while discovering and configuring AI agents (such as Codex, Claude Code, and Pi) housed inside active or stopped WSL distros [internal/agent/wsl.go:34-38](). Instead of relying on Windows home directories, agent configuration files are read and manipulated directly through UNC paths (`\\wsl.localhost\<distro>`) [internal/agent/wsl.go:37-38]().

Distros are enumerated via `wsl.exe -l -q`, and running distros are queried via an embedded probe script to locate their `$HOME` path and inspect configuration directories [internal/agent/wsl.go:34-38](). Each discovered entity is represented as an independent agent instance formatted with the ID schema `<id>@wsl:<distro>` (e.g., `codex@wsl:Ubuntu`) [internal/agent/wsl.go:38-40]().

### Diagram: WSL Distro Discovery and Probing Pipeline

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["WSL Distro Prober"] --> B["Active Distro Scanner"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C["wslDistros()"] --> D["wsl.exe -l -q"]
        D --> E["place struct"]
        E --> F["wslAgent Instance"]
    end

    NaturalLanguage --> CodeSpace

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F default;
```
*Figure 1: WSL Distro Probing Pipeline mapping natural language concepts to `wslDistros` and `place` structs.*

Sources: [internal/agent/wsl.go:34-45](), [internal/agent/wsl.go:50-76]()

### Key Data Structures and Functions
* `distro`: Represents a probed WSL instance holding metadata, root UNC paths, network state, and discovered agent indicators [internal/agent/wsl.go:167-187]().
* `place`: Defines the execution boundary context for an agent, encapsulating home directories (`home`), path formatting functions (`spell`, `sys`), and gateway bindings (`base`) [internal/agent/wsl.go:50-76]().
* `wslDistros()`: Scans, parses, and caches installed WSL distros and their running status [internal/agent/wsl.go:34-45]().

Sources: [internal/agent/wsl.go:34-76](), [internal/agent/wsl.go:167-187]()

---

## 2. Path Translation & Network Modes

Communication between WSL agents and the Windows-hosted `magpie` gateway depends heavily on WSL's networking configuration (`mirrored` vs. `NAT`) and bidirectional path translation [internal/agent/wsl.go:39-45]().

### Diagram: Gateway Network Resolution and Path Translation

```mermaid
graph TD
    subgraph CodeSpace["Code Entity Space"]
        A["place.open()"] -->|Resolves Symlinks| B["place.native()"]
        C["place.gw()"] --> D["place.host()"]
        D -->|Mirrored| E["127.0.0.1"]
        D -->|NAT| F["wslrun.HostLoopback"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F default;
```
*Figure 2: Path and Network Resolution via `place.open`, `place.native`, and `place.host`.*

Sources: [internal/agent/wsl.go:85-97](), [internal/agent/wsl.go:179-198]()

### Path Translation Logic
* `place.open(path)`: Converts an absolute Linux path, resolving links (`~/.codex -> /mnt/c/...`) so files can be accessed over UNC shares [internal/agent/wsl.go:85-97]().
* `place.native(path)`: Formats a path under home as the agent names it in its configuration [internal/agent/wsl.go:192-198]().

### Networking Detection
* `wslMirrored()`: Inspects `.wslconfig` and queries `wslinfo` to determine if WSL uses mirrored networking [internal/agent/wsl.go:167-187]().
* If networking is **mirrored**, agents reach the local gateway via `127.0.0.1` [internal/agent/wsl.go:39-45]().
* If networking is under **NAT**, agents route through the Windows host IP address extracted via `wslrun` [internal/agent/wsl.go:39-45]() [internal/agent/wsl.go:169-175]().

Sources: [internal/agent/wsl.go:85-97](), [internal/agent/wsl.go:167-198](), [internal/wslrun/wslrun.go:1-50]()

---

## 3. Per-Distro Agent Detection & Stashing

Discovered agents within WSL distros maintain isolated configurations and stash stores to prevent collisions with native Windows installations or other distros [internal/agent/wsl.go:34-45]().

### Isolation and Stashing
* **Stash Keys**: Agent configuration state keys are prefixed with the distro-specific identifier (e.g., `codex@wsl:Ubuntu.model`) via `place.key(k)` [internal/agent/wsl.go:199-204]().
* **Stashing Original Configs**: When `magpie` injects its gateway URL and local model catalog paths into WSL agent configurations, original parameters are preserved in `magpie`'s state ledger (`applied.json`) [internal/agent/applied.go:33-65]().
* **Stopped Distro Protection**: Files belonging to stopped distros (`place.cold == true`) are never read or initialized dynamically, preventing `magpie` from inadvertently waking up suspended WSL instances [internal/agent/wsl.go:58-61]() [internal/agent/wsl.go:156-164]().

Sources: [internal/agent/wsl.go:58-61](), [internal/agent/wsl.go:156-204](), [internal/agent/applied.go:33-65]()

---

## 4. WSL Session Management & Transcripts

Session transcripts and usage logs generated by WSL-resident agents are indexed asynchronously by `internal/sessions` [internal/agent/agents.go:39-42]().

### Scanning and Caching Pipeline
* `wslHomes()`: Aggregates session records across all registered WSL homes [internal/agent/agents.go:40]().
* **Caching**: To avoid the performance overhead of traversing UNC shares on every query, file listings and parse states are persisted alongside the primary session cache [internal/agent/agents.go:39-42]().
* **Process Resumption**: Sessions originating from WSL distros are resumed by constructing execution commands wrapped around `wsl.exe` and terminal invocation shims [internal/agent/wsl.go:34-45]().

Sources: [internal/agent/agents.go:39-42](), [internal/agent/wsl.go:34-45]()

---

## 5. Cross-Platform PATH & Environment Lookup (`internal/proc`)

To locate CLI tools and agent binaries (`claude`, `codex`, `pi`) inside user environments—especially when desktop applications launch without full user profile initialization—`internal/proc` manages environment normalization [internal/proc/path_other.go:17-36]() [internal/proc/path_windows.go:13-15]().

### Platform Implementations
* **Non-Windows (`internal/proc/path_other.go`)**: `UserPath()` seeds standard tool directories (`.local/bin`, `.npm-global/bin`, `.bun/bin`, `nvm`, `mise`, `asdf`, Homebrew) and invokes the user's login shell interactively (`-ilc`) to extract shell-exported `PATH` variables [internal/proc/path_other.go:17-55]().
* **Windows (`internal/proc/path_windows.go`)**: `LoginPath()` queries the Windows Registry (`LOCAL_MACHINE` and `CURRENT_USER` environment trees) to construct the active process `PATH`, ensuring newly installed CLI binaries are immediately recognized without restarting `magpie` [internal/proc/path_windows.go:13-69]().

Sources: [internal/proc/path_other.go:17-157](), [internal/proc/path_windows.go:13-69]()

---

# Page: Library: Instructions, MCP Servers & Skills

# Library: Instructions, MCP Servers & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/library.md](docs/subsystems/library.md)
- [docs/subsystems/sync-backup.md](docs/subsystems/sync-backup.md)
- [internal/backup/backup.go](internal/backup/backup.go)
- [internal/backup/backup_test.go](internal/backup/backup_test.go)
- [internal/cli/library_cli.go](internal/cli/library_cli.go)
- [internal/cli/webdav_cli.go](internal/cli/webdav_cli.go)
- [internal/davsync/balance_token_test.go](internal/davsync/balance_token_test.go)
- [internal/davsync/davsync.go](internal/davsync/davsync.go)
- [internal/davsync/plan.go](internal/davsync/plan.go)
- [internal/davsync/restore.go](internal/davsync/restore.go)
- [internal/davsync/signins_except_test.go](internal/davsync/signins_except_test.go)
- [internal/gui/assets/plugins/library/client.js](internal/gui/assets/plugins/library/client.js)
- [internal/gui/assets/plugins/library/i18n.js](internal/gui/assets/plugins/library/i18n.js)
- [internal/gui/assets/plugins/library/library.css](internal/gui/assets/plugins/library/library.css)
- [internal/gui/assets/syncfiles.js](internal/gui/assets/syncfiles.js)
- [internal/gui/backup.go](internal/gui/backup.go)
- [internal/gui/library.go](internal/gui/library.go)
- [internal/gui/tests/sync-signins-except.test.cjs](internal/gui/tests/sync-signins-except.test.cjs)
- [internal/library/carry.go](internal/library/carry.go)
- [internal/library/instructions.go](internal/library/instructions.go)
- [internal/library/library.go](internal/library/library.go)
- [internal/library/library_test.go](internal/library/library_test.go)
- [internal/library/mcp.go](internal/library/mcp.go)
- [internal/library/skills.go](internal/library/skills.go)
- [internal/library/sync.go](internal/library/sync.go)
- [internal/library/targets.go](internal/library/targets.go)
- [internal/provider/backup.go](internal/provider/backup.go)
- [internal/provider/backup_test.go](internal/provider/backup_test.go)
- [internal/provider/signins_except.go](internal/provider/signins_except.go)
- [internal/provider/signins_except_test.go](internal/provider/signins_except_test.go)
- [internal/tui/library.go](internal/tui/library.go)

</details>



Magpie provides a shared library plane implemented in package `internal/library` that acts as a centralized source for global instructions, Model Context Protocol (MCP) servers, reusable agent skills, execution hooks, subagents, and long-term memory [docs/subsystems/library.md:1-10](). Rather than requiring manual configuration updates for every separate AI coding assistant installed on a host, Magpie maintains these assets in a single location and synchronizes them into each agent's native configuration format [docs/subsystems/library.md:3-8](). User customizations are preserved, and modified files are automatically backed up before any write operations occur [docs/subsystems/library.md:6-7](), [internal/library/sync.go:60-74]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Sync[""LibrarySyncPipeline""]
        NL_MCP[""MCPServerRegistry""]
        NL_Skill[""SharedAgentSkills""]
        NL_RTK[""RTKTokenSaverHooks""]
    end

    subgraph "CodeEntitySpace"
        CE_Sync[""internal/library/sync.go:Library.sync()""]
        CE_MCP[""internal/library/mcp.go:Server""]
        CE_Skill[""internal/library/skills.go:Skill""]
        CE_RTK[""internal/library/rtk.go:rtkSpecs""]
    end

    NL_Sync --> CE_Sync
    NL_MCP --> CE_MCP
    NL_Skill --> CE_Skill
    NL_RTK --> CE_RTK
```
**Sources:** [docs/subsystems/library.md:1-10](), [internal/library/sync.go:60-74](), [internal/library/mcp.go:28-49](), [internal/library/skills.go:30-43]()

---

## 6.1. Library State & Sync Pipeline

The library subsystem manages persistent state via `library.json`, utilizing atomic change locks to prevent race conditions during concurrent modifications [docs/subsystems/library.md:15-16](), [internal/library/library.go:23-63](). Target agents are resolved dynamically via `Targets()`, which inspects the local host environment and container distros for supported agent installations [docs/subsystems/library.md:17](), [internal/library/targets.go:94-106](). The core synchronization engine executes pipeline steps such as `syncInstructions`, `syncMCP`, and `syncSkills`, recording applied changes in an internal ledger and backing up modified files before writing [docs/subsystems/library.md:17-18](), [internal/library/sync.go:60-85]().

For deep technical details on state persistence, file locking, target resolution, and backup rotation, see [Library State & Sync Pipeline](#6.1).

**Sources:** [docs/subsystems/library.md:15-20](), [internal/library/library.go:23-63](), [internal/library/targets.go:94-106](), [internal/library/sync.go:60-85]()

---

## 6.2. MCP Servers & Skills

Magpie standardizes Model Context Protocol (MCP) server configurations across multiple agent wire formats, supporting `stdio`, `http`, and `sse` transports [docs/subsystems/library.md:19](), [internal/library/mcp.go:28-49](). Skills are encapsulated in directory structures containing a `SKILL.md` file with YAML front-matter metadata [docs/subsystems/library.md:15](), [internal/library/skills.go:30-55](). The library handles installation, updates from remote repositories, safe removal, markers (`.magpie-library`), marketplace integrations, and integrity checks [docs/subsystems/library.md:15-19](), [internal/library/skills.go:128-146]().

For details on server schema mappings, transport validations, skill linking versus copying, market discovery, and integrity routines, see [MCP Servers & Skills](#6.2).

**Sources:** [docs/subsystems/library.md:15-19](), [internal/library/mcp.go:28-49](), [internal/library/skills.go:30-55](), [internal/library/skills.go:128-146]()

---

## 6.3. RTK Hooks & CLI

To optimize token consumption, Magpie integrates with the RTK token-saver CLI by installing shell execution interceptor hooks into supported agents [docs/subsystems/library.md:8-9](), [internal/library/library.go:29-31](). The subsystem manages per-agent hook installation states, coordinates version upgrades through underlying package managers or custom scripts, and provides command-line control vectors via `library_cli.go` [docs/subsystems/library.md:1-10]().

For details regarding RTK hook registration, agent-specific uninstallation routines, version checks, and CLI commands, see [RTK Hooks & CLI](#6.3).

**Sources:** [docs/subsystems/library.md:1-10](), [internal/library/library.go:29-31]()

---

## 6.4. Memory & Distillation

Magpie provides a long-term memory store and distillation subsystem under `internal/memory`, `memdistill`, `memembed`, and `gateway/memory_mcp`. This plane allows agents to persist contextual knowledge across sessions, generate periodic digests, perform automated dream distillation, and query memories via an exposed Memory MCP tool [docs/subsystems/library.md:10-13]().

For details on memory persistence, vector embedding pipelines, distillation loops, and MCP tool endpoints exposed to agents, see [Memory & Distillation](#6.4).

**Sources:** [docs/subsystems/library.md:10-13]()

---

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_UserAction[""UserTriggersLibrarySync""]
        NL_Backups[""AutomaticFileBackups""]
        NL_AgentTargets[""ResolvedAgentTargets""]
    end

    subgraph "CodeEntitySpace"
        CE_Change[""library.change()""]
        CE_Backups[""internal/library/sync.go:newBackups()""]
        CE_Targets[""internal/library/targets.go:Targets()""]
        CE_SyncEngine[""internal/library/sync.go:Library.sync()""]
    end

    NL_UserAction --> CE_Change
    CE_Change --> CE_Targets
    CE_Targets --> CE_SyncEngine
    CE_SyncEngine --> CE_Backups
```
**Sources:** [internal/library/sync.go:60-74](), [internal/library/targets.go:94-106]()

---

# Page: Library State & Sync Pipeline

# Library State & Sync Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/library.md](docs/subsystems/library.md)
- [docs/subsystems/sync-backup.md](docs/subsystems/sync-backup.md)
- [internal/backup/backup.go](internal/backup/backup.go)
- [internal/backup/backup_test.go](internal/backup/backup_test.go)
- [internal/cli/library_cli.go](internal/cli/library_cli.go)
- [internal/cli/webdav_cli.go](internal/cli/webdav_cli.go)
- [internal/davsync/balance_token_test.go](internal/davsync/balance_token_test.go)
- [internal/davsync/davsync.go](internal/davsync/davsync.go)
- [internal/davsync/plan.go](internal/davsync/plan.go)
- [internal/davsync/restore.go](internal/davsync/restore.go)
- [internal/davsync/signins_except_test.go](internal/davsync/signins_except_test.go)
- [internal/gui/assets/plugins/library/client.js](internal/gui/assets/plugins/library/client.js)
- [internal/gui/assets/plugins/library/i18n.js](internal/gui/assets/plugins/library/i18n.js)
- [internal/gui/assets/plugins/library/library.css](internal/gui/assets/plugins/library/library.css)
- [internal/gui/assets/syncfiles.js](internal/gui/assets/syncfiles.js)
- [internal/gui/backup.go](internal/gui/backup.go)
- [internal/gui/library.go](internal/gui/library.go)
- [internal/gui/tests/project-subagents.test.cjs](internal/gui/tests/project-subagents.test.cjs)
- [internal/gui/tests/sync-signins-except.test.cjs](internal/gui/tests/sync-signins-except.test.cjs)
- [internal/library/carry.go](internal/library/carry.go)
- [internal/library/instructions.go](internal/library/instructions.go)
- [internal/library/library.go](internal/library/library.go)
- [internal/library/library_test.go](internal/library/library_test.go)
- [internal/library/mcp.go](internal/library/mcp.go)
- [internal/library/project_inside_test.go](internal/library/project_inside_test.go)
- [internal/library/project_instructions.go](internal/library/project_instructions.go)
- [internal/library/project_mcp.go](internal/library/project_mcp.go)
- [internal/library/project_scope.go](internal/library/project_scope.go)
- [internal/library/project_subagents.go](internal/library/project_subagents.go)
- [internal/library/project_subagents_test.go](internal/library/project_subagents_test.go)
- [internal/library/project_targets_test.go](internal/library/project_targets_test.go)
- [internal/library/projects.go](internal/library/projects.go)
- [internal/library/projects_test.go](internal/library/projects_test.go)
- [internal/library/skills.go](internal/library/skills.go)
- [internal/library/sync.go](internal/library/sync.go)
- [internal/library/targets.go](internal/library/targets.go)
- [internal/provider/backup.go](internal/provider/backup.go)
- [internal/provider/backup_test.go](internal/provider/backup_test.go)
- [internal/provider/signins_except.go](internal/provider/signins_except.go)
- [internal/provider/signins_except_test.go](internal/provider/signins_except_test.go)
- [internal/tui/library.go](internal/tui/library.go)

</details>



## Purpose and Scope

The library subsystem in Magpie acts as a centralized configuration plane for AI coding agents. Rather than managing settings, instructions, Model Context Protocol (MCP) servers, and skills separately for each agent (such as Claude Code, Codex, Gemini CLI, OpenCode, and others), Magpie maintains a single source of truth in its own library directory. The sync pipeline (`internal/library/sync.go`) propagates these shared assets into each target agent's native configuration files and directories.

This page details the underlying state models (`library.json`), change locking mechanics, target discovery via `Targets()`, execution paths for instruction, MCP, and skill synchronization (`syncInstructions`, `syncMCP`, `syncSkills`), projects scoping, applied state ledgers, and backup/rollback mechanisms.

Sources: `docs/subsystems/library.md:1-20`, `internal/library/sync.go:72-131`

---

## 1. Library State Model & Change Locks

The library state encompasses shared system prompts/instructions, MCP server definitions, registered skills, projects, hooks, subagents, and synchronization metadata. State mutations are funneled through a concurrency-safe change wrapper (`change` function) that locks the library, loads state via `load()`, applies an edit, saves via `save()`, syncs every agent, and saves again.

Key structs and functions controlling state access and locking reside in `internal/library/library.go` and `internal/library/sync.go`:
- `Library` struct [internal/library/library.go:23-119](): Represents the in-memory aggregate of configuration elements, mapping instructions, servers, skills, projects, hooks, and applied ledgers.
- Mutex tracking and change wrappers control concurrent access during state reads and mutations [internal/library/sync.go:159-166]().

```mermaid
graph TD
  subgraph "Natural_Language_Space_To_Code_Entity_Space"
    APIReq["APIRequestOrCLI"] -->|"invokes mutation"| ChangeFn["library.change() internal/library/library.go"]
    ChangeFn -->|"acquires lock"| MutexLock["library.mu.Lock() internal/library/sync.go"]
    MutexLock -->|"loads"| LoadState["library.load() internal/library/sync.go"]
    LoadState -->|"mutates"| LibMem["Library struct internal/library/library.go:23-119"]
    LibMem -->|"syncs"| SyncPipe["library.Library.sync() internal/library/sync.go:89-106"]
    SyncPipe -->|"saves state"| SaveState["Library.save() internal/library/library.go"]
  end
```
Sources: `internal/library/library.go:23-119`, `internal/library/sync.go:159-166`, `docs/subsystems/library.md:16-21`

---

## 2. Target Resolution (`Targets()`)

Before synchronization can occur, Magpie discovers which coding agents are present on the host system and maps their expected configuration files. This discovery process is driven by `Targets()` and `targetOf()` [internal/library/targets.go:145-186](), which inspect user home directories, environment variables (`CLAUDE_CONFIG_DIR`, `CODEX_HOME`, `GROK_HOME`), and system paths.

The `Target` struct defines where each agent stores its instructions, overrides, MCP configuration file, and skill directories [internal/library/targets.go:25-80]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `Agent` | `*agent.Agent` | Underlying agent metadata (ID, binary path, version) [internal/library/targets.go:26](). |
| `Instructions` | `string` | Primary instructions file path (e.g., `CLAUDE.md`, `AGENTS.md`) [internal/library/targets.go:30](). |
| `Override` | `string` | Optional override file read instead of primary (e.g., Codex's `AGENTS.override.md`) [internal/library/targets.go:30](). |
| `MCP` | `*mcpFile` | Structured handler for parsing and writing agent-specific MCP JSON/TOML files [internal/library/targets.go:35](). |
| `Skills` | `string` | Target directory where the agent discovers local skills [internal/library/targets.go:36](). |
| `SkillsAlso` | `[]string` | Additional agents whose skills this target reads [internal/library/targets.go:39](). |
| `Gone` | `bool` | Flag indicating an uninstalled agent that still holds items given by Magpie; sync only extracts unselected items [internal/library/targets.go:66](). |
| `Copy` | `bool` | Flag indicating whether skills must be copied instead of symbolically linked (e.g., WSL distros) [internal/library/targets.go:49](). |

```mermaid
graph TD
  subgraph "Target_Resolution_Pipeline"
    T["library.Targets() internal/library/targets.go"] -->|"iterates agents"| TO["library.targetOf(a *agent.Agent) internal/library/targets.go:145"]
    TO -->|"checks wsl"| WSL["a.WSL != '' -> wslTargetOf(a) internal/library/targets.go:146"]
    TO -->|"checks id"| SW["Switch a.ID"]
    SW -->|"claude"| CT["Target{Instructions, MCP, Skills, Settings} internal/library/targets.go:182-186"]
    SW -->|"codex"| CX["Target{Instructions, Override, MCP, Skills} internal/library/targets.go:141"]
    SW -->|"other agents"| OA["Map paths via appdir & home resolution internal/library/targets.go:145-186"]
  end
```
Sources: `internal/library/targets.go:25-80`, `internal/library/targets.go:145-186`, `docs/subsystems/library.md:18`

---

## 3. The Synchronization Pipeline (`sync()`)

The core engine of the library subsystem is `Library.sync()` and `Sync()` [internal/library/sync.go:89-166](). When triggered, it orchestrates backups, updates instruction blocks, reconciles MCP servers across diverse configuration schemas via `syncMCP()`, processes hooks and subagents, takes back edits from skill copies (`takeEdits`), and links or copies skill packages via `syncSkills()`.

```mermaid
graph TD
  subgraph "Sync_Pipeline_Execution_Flow"
    S["Library.sync() internal/library/sync.go:89"] -->|"newBackups()"| B["backups struct internal/library/sync.go:94"]
    B -->|"syncSteps()"| Steps["syncSteps() internal/library/sync.go:111"]
    Steps -->|"Step 1"| SI["l.syncInstructions(t, all, b, res, true) internal/library/sync.go:117"]
    Steps -->|"Step 2"| SMCP["l.syncMCP(t, b, res) internal/library/sync.go:118"]
    Steps -->|"Step 3"| SH["l.syncHooks(t, b, res) internal/library/sync.go:119"]
    Steps -->|"Step 4"| SSA["l.syncSubagents(t, b, res) internal/library/sync.go:121"]
    Steps -->|"Step 5"| TE["l.takeEdits(all+gone, res) internal/library/sync.go:128"]
    Steps -->|"Step 6"| SS["l.syncSkills(t, res, all) internal/library/sync.go:134"]
    Steps -->|"Step 7"| SP["l.syncProjects(res) internal/library/sync.go:156"]
  end
```
Sources: `internal/library/sync.go:89-157`, `docs/subsystems/library.md:19`

### Pipeline Phases
1. **Instruction Sync (`syncInstructions`)**: Injects or updates the shared instruction blocks enclosed by markers in each agent's designated instruction file (`CLAUDE.md`, `AGENTS.md`, etc.) [internal/library/sync.go:117]().
2. **MCP Reconciliation (`syncMCP`)**: Evaluates the agent's current MCP entries against the library's desired state [internal/library/sync.go:118](). It respects format-specific adapters, handles transport constraints (`stdio`, `http`, `sse`), and updates files using format-aware editors.
3. **Hooks, Env & Subagents (`syncHooks`, `syncEnv`, `syncSubagents`, `syncCommands`)**: Manages pre-tool use hooks, environment variables, slash commands, and subagent prompt files across supported agent configurations [internal/library/sync.go:119-122]().
4. **Skill Linking & Copying (`syncSkills`)**: Manages skill directories [internal/library/sync.go:134](). Depending on platform limitations (such as Windows file system constraints), skills are either symbolically linked or safely copied with transactional markers.
5. **Projects Sync (`syncProjects`)**: Distributes relevant project skills and MCP configurations into project-level directories [internal/library/sync.go:156]().

Sources: `internal/library/sync.go:89-157`, `internal/library/skills.go:34-112`, `internal/library/mcp.go:35-100`, `docs/subsystems/library.md:19-20`

---

## 4. Projects Scoping & Applied Records

To avoid redundant writes and track state drift, Magpie records which items have been applied to each agent inside `library.json`, while also scoping assets to specific project directories.

- **Projects Scoping (`Projects`)**: Allows projects to target specific folders where agents automatically inherit subset configurations, project-level skills, and local MCP entries [internal/library/library.go:27-28]().
- **Applied Records (`Applied`)**: Maintained per agent to track active instruction hashes, MCP server lists, skill arrays, and tool denial lists [internal/library/library.go:45-47]().
- **Result & Problem Reporting (`Result`)**: The synchronization function returns a `Result` struct containing lists of changed agents (`Changed`), successful updates, and `Problem` entries detailing any write failures or schema incompatibilities [internal/library/sync.go:16-67]().

Sources: `internal/library/library.go:27-47`, `internal/library/sync.go:16-67`, `docs/subsystems/library.md:16`

---

## 5. Backups & Rollback Safety

Before mutating any agent configuration file or MCP manifest, the synchronization pipeline captures the original state using the backup subsystem.

- **Snapshot Generation (`backups.keep`)**: Prior to writing into an agent path, backups clone existing files into a timestamped backup directory [internal/library/sync.go:85-96]().
- **Pruning (`pruneBackups`)**: Old backup snapshots are pruned automatically after successful synchronization runs to prevent unbounded disk usage [internal/library/sync.go:101-103]().

```mermaid
graph TD
  subgraph "Backup_And_Safety_Mechanism"
    A["WriteRequestForAgentPath"] -->|"b.keep(id, p)"| B["CreateTimestampedBackupSnapshot"]
    B -->|"ExecuteFileMutation"| C{"MutationError?"}
    C -->|No| D["RecordChangedAgentAndPruneBackups"]
    C -->|Yes| E["RegisterProblemInResultStruct"]
  end
```
Sources: `internal/library/sync.go:85-106`, `docs/subsystems/library.md:4`

---

# Page: MCP Servers & Skills

# MCP Servers & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/mcp-router.md](docs/subsystems/mcp-router.md)
- [internal/gateway/hub_mcp.go](internal/gateway/hub_mcp.go)
- [internal/gateway/hub_mcp_test.go](internal/gateway/hub_mcp_test.go)
- [internal/gateway/hub_ondemand.go](internal/gateway/hub_ondemand.go)
- [internal/gateway/hub_ondemand_test.go](internal/gateway/hub_ondemand_test.go)
- [internal/gateway/hub_visitor_test.go](internal/gateway/hub_visitor_test.go)
- [internal/gateway/mcp_calls.go](internal/gateway/mcp_calls.go)
- [internal/gateway/mcp_test.go](internal/gateway/mcp_test.go)
- [internal/gateway/plugin_workdir_test.go](internal/gateway/plugin_workdir_test.go)
- [internal/gateway/turndone.go](internal/gateway/turndone.go)
- [internal/gateway/turndone_test.go](internal/gateway/turndone_test.go)
- [internal/gateway/turndone_unfinished_test.go](internal/gateway/turndone_unfinished_test.go)
- [internal/gateway/workdir.go](internal/gateway/workdir.go)
- [internal/gateway/workdir_turn_quote_test.go](internal/gateway/workdir_turn_quote_test.go)
- [internal/gui/tests/library-mcp-health.test.cjs](internal/gui/tests/library-mcp-health.test.cjs)
- [internal/gui/tests/library-mcp-router-tools.test.cjs](internal/gui/tests/library-mcp-router-tools.test.cjs)
- [internal/gui/tests/library-mcp-unshown.test.cjs](internal/gui/tests/library-mcp-unshown.test.cjs)
- [internal/gui/tests/mcp-signin-click.test.cjs](internal/gui/tests/mcp-signin-click.test.cjs)
- [internal/gui/tests/mcp-signin.test.cjs](internal/gui/tests/mcp-signin.test.cjs)
- [internal/gui/tests/project-scope.test.cjs](internal/gui/tests/project-scope.test.cjs)
- [internal/gui/tests/skill-groups.test.cjs](internal/gui/tests/skill-groups.test.cjs)
- [internal/gui/tests/skill-online-local.test.cjs](internal/gui/tests/skill-online-local.test.cjs)
- [internal/gui/tests/skill-repo-groups.test.cjs](internal/gui/tests/skill-repo-groups.test.cjs)
- [internal/library/ccswitch.go](internal/library/ccswitch.go)
- [internal/library/main_test.go](internal/library/main_test.go)
- [internal/library/mcp_check.go](internal/library/mcp_check.go)
- [internal/library/mcp_check_test.go](internal/library/mcp_check_test.go)
- [internal/library/mcp_hub.go](internal/library/mcp_hub.go)
- [internal/library/mcp_hub_cards.go](internal/library/mcp_hub_cards.go)
- [internal/library/mcp_hub_test.go](internal/library/mcp_hub_test.go)
- [internal/library/mcp_npx.go](internal/library/mcp_npx.go)
- [internal/library/mcp_npx_test.go](internal/library/mcp_npx_test.go)
- [internal/library/mcp_signin.go](internal/library/mcp_signin.go)
- [internal/library/mcp_signin_refused_test.go](internal/library/mcp_signin_refused_test.go)
- [internal/library/project_git.go](internal/library/project_git.go)
- [internal/library/skill_from.go](internal/library/skill_from.go)
- [internal/library/skill_from_test.go](internal/library/skill_from_test.go)
- [internal/library/skill_groups.go](internal/library/skill_groups.go)
- [internal/library/skill_groups_test.go](internal/library/skill_groups_test.go)
- [internal/library/skill_names_test.go](internal/library/skill_names_test.go)
- [internal/library/skill_stale_origin_test.go](internal/library/skill_stale_origin_test.go)
- [internal/mcpauth/mcpauth.go](internal/mcpauth/mcpauth.go)
- [internal/mcpauth/mcpauth_test.go](internal/mcpauth/mcpauth_test.go)
- [internal/mcpauth/mcpauthtest/fake.go](internal/mcpauth/mcpauthtest/fake.go)
- [internal/provider/workplace.go](internal/provider/workplace.go)
- [internal/provider/workplace_test.go](internal/provider/workplace_test.go)

</details>



The purpose of this page is to document the technical implementation of Model Context Protocol (MCP) servers, remote OAuth authentication, the MCP Hub router, skill libraries, market catalogs, update checking pipelines, health validation routines, and native MCP extensions within `magpie`.

---

## 1. MCP Server Definitions & Transports

`magpie` abstracts MCP servers into a unified model, translating them into the disparate configuration formats required by individual AI coding agents. A server is defined by the `Server` struct, which specifies its unique name, transport layer, command execution parameters, or remote endpoint URLs [internal/library/mcp.go:27-37]().

### Transports and Schema Normalization

Servers support three primary transport modes:
* `stdio`: Local subprocess execution via a `Command` and `Args`, optionally enriched with an `Env` block [internal/library/mcp.go:30-34]().
* `http`: Streamable HTTP endpoints (`URL` and `Headers`) [internal/library/mcp.go:34]().
* `sse`: Server-Sent Events endpoints for remote communication [internal/library/mcp.go:30]().

User inputs or CLI instructions are parsed via `ServerOf` to construct the base `Server` object [internal/library/mcp.go:44-58](). Validation is handled by `Server.check()`, which strips whitespace, checks naming conventions, and ensures transport-specific parameters [internal/library/mcp.go:60-90]().

Agent-specific serialization is managed via `mcpFile`, which maps a target agent's config path to an underlying `mcpFormat` enum [internal/library/mcp.go:102-141, 144-146](). The method `mcpFile.supports(*Server)` evaluates whether an agent supports a specific transport [internal/library/mcp.go:181-194]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserAction["User Adds MCP Server"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Parser["ServerOf() internal/library/mcp.go:44-58"]
        Validator["Server.check() internal/library/mcp.go:60-90"]
        Matcher["mcpFile.supports() internal/library/mcp.go:181-194"]
        Writer["mcpFile.put() internal/library/mcp.go"]
        Syncer["Sync() internal/library/sync.go:92-94"]
    end
    UserAction -->|"CLI / GUI"| Parser
    Parser --> Validator
    Validator --> Matcher
    Matcher --> Writer
    Writer --> Syncer
```
Sources: `internal/library/mcp.go:27-194`, `internal/library/sync.go:92-94`

---

## 2. MCP OAuth Sign-In & Authentication Plane

Remote MCP servers that require OAuth (such as Neon, Notion, or Supabase) are managed centrally by `magpie` via the `internal/mcpauth` package, avoiding fragmented token management across individual coding agents [#615] [internal/mcpauth/mcpauth.go:1-6]().

### Sign-In Protocol & Standards
The sign-in adheres to the MCP and IETF specifications:
* **RFC 9728**: Protected resource metadata retrieved from a 401 response naming the authorization server [internal/mcpauth/mcpauth.go:9-12]().
* **RFC 8414**: Authorization server metadata locating endpoints for client registration and token exchange [internal/mcpauth/mcpauth.go:11-12]().
* **RFC 7591**: Dynamic client registration using loopback redirects (`http://localhost/callback`) [internal/mcpauth/mcpauth.go:12]().
* **PKCE (S256)**: Cryptographic verification during the code exchange phase [internal/mcpauth/mcpauth.go:12]().

Active tokens and metadata are persisted securely in `mcp-signins.json` under the settings directory, protected by file locking mechanisms (`filelock.Mutex`) to coordinate concurrent CLI and gateway processes [internal/mcpauth/mcpauth.go:113-119, 126-128]().

Specialized error conditions handled during authentication include:
* `ErrNotSignedIn`: Server holds no active sign-in record [internal/mcpauth/mcpauth.go:67-68]().
* `ErrExpired`: Sign-in token has expired and requires re-authentication [internal/mcpauth/mcpauth.go:70-71]().
* `ErrNoSignIn`: Server operates without requiring authentication [internal/mcpauth/mcpauth.go:72-77]().
* `ErrClientRefused`: Server authorization endpoint rejects dynamic registration for unrecognized clients [internal/mcpauth/mcpauth.go:79-85]().
* `ErrTurnedAway`: Firewall intercept (e.g., Cloudflare 403) blocks authentication probes [internal/mcpauth/mcpauth.go:87-93]().
* `ErrNoRegistration`: Server lacks dynamic client registration endpoints, requiring manual vendor OAuth app credentials [internal/mcpauth/mcpauth.go:95-100]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AuthTrigger["Agent Requests Protected MCP"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Handler["mcpauth.Start() internal/mcpauth/mcpauth.go"]
        Meta["RFC 9728 / 8414 Metadata Discovery"]
        Reg["RFC 7591 Dynamic Registration"]
        PKCE["PKCE S256 Auth & Callback"]
        Storage["save() internal/mcpauth/mcpauth.go"]
        Persist["mcp-signins.json"]
    end
    AuthTrigger -->|"401 Challenge"| Handler
    Handler --> Meta
    Meta --> Reg
    Reg --> PKCE
    PKCE --> Storage
    Storage --> Persist
```
Sources: `internal/mcpauth/mcpauth.go:1-163`, `internal/mcpauth/mcpauthtest/fake.go`

---

## 3. Skill Folders, SKILL.md & Provenance

Skills are modular capability folders containing a `SKILL.md` file, stored centrally in the library directory and linked or copied into target agent directories [internal/library/skills.go:28-30]().

### Front Matter Parsing & Provenance Tracing
The metadata of each skill is defined in the front matter of `SKILL.md` [internal/library/skills.go:81-85]() and parsed using `parseMeta` via `gopkg.in/yaml.v3` [internal/library/skills.go:96-106](). 
* `repoOf` traces the upstream repository source for a skill by examining its source configuration, skills CLI lock records (`.skill-lock.json`), or git checkouts (`gitRepoOf`) [internal/library/skill_from.go:29-51]().
* `tracer` aggregates lock file states from `~/.agents/.skill-lock.json` or `$XDG_STATE_HOME/skills/.skill-lock.json` to map skill names to their repository origins [internal/library/skill_from.go:64-88]().

### Linking, Copying, and Markers

`magpie` attempts to create symbolic or directory links from the centralized library storage to the agent's expected skills path [internal/library/skills.go:148-154](). On platforms like Windows where symbolic linking might be restricted, `magpie` falls back to directory copying [internal/library/skills.go:152-161]().

To track copied files without pollution, `magpie` injects a `.magpie-library` marker file into the copied directory [internal/library/skills.go:128](). The `ours` function verifies whether an existing filesystem entry is a managed link or copy pointing to the canonical skill path [internal/library/skills.go:131-146]().

Sources: `internal/library/skills.go:28-212`, `internal/library/skill_from.go:29-203`

---

## 4. Library Synchronization Pipeline & Targets

The core synchronization loop updates instructions, MCP servers, and skills across all discovered agent targets on the host machine [internal/library/sync.go:53-88]().

### Execution Flow and State Tracking

The synchronization engine operates via `Library.sync()`, which coordinates the following steps:
1. Resolves all valid agent targets via `Targets()` [internal/library/sync.go:59]().
2. Invokes `syncInstructions()` for configuration guidelines [internal/library/sync.go:61]().
3. Invokes `syncMCP()` to update JSON/TOML configuration files with active server definitions [internal/library/sync.go:62]().
4. Takes local edits into account via `takeEdits()` [internal/library/sync.go:66]().
5. Dispatches `syncSkills()` and `syncDesktopSkills()` to propagate local skills to agent directories [internal/library/sync.go:75,78]().

Results of operations are encapsulated in the `Result` struct, tracking modified files, backup directories, and any `Problem` objects encountered during writing [internal/library/sync.go:13-40]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        TriggerSync["Trigger Library Sync"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        SyncEngine["library.Sync() internal/library/sync.go"]
        TargetResolver["Targets() internal/library/targets.go"]
        MCPSyncer["Library.syncMCP() internal/library/sync.go"]
        SkillSyncer["Library.syncSkills() internal/library/sync.go"]
        ResStruct["Result Struct internal/library/sync.go:13-30"]
    end
    TriggerSync -->|"API / CLI"| SyncEngine
    SyncEngine --> TargetResolver
    TargetResolver --> MCPSyncer
    TargetResolver --> SkillSyncer
    MCPSyncer --> ResStruct
    SkillSyncer --> ResStruct
```
Sources: `internal/library/sync.go:13-94`, `internal/library/targets.go`

---

## 5. MCP Hub Router & On-Demand Execution

With the Library's switch "MCP router" enabled (`Library.MCPHub` / `mcpHub` in `library.json`), `magpie` consolidates individual agent MCP configurations into a single unified endpoint managed by the gateway [docs/subsystems/mcp-router.md:1-10]() [internal/gateway/hub_mcp.go:21-27]().

### Hub Routing Architecture
* **Agent Endpoints**: Each agent is exposed at `/mcp/magpie/hub/<agent>` via Streamable HTTP, delegating incoming tool calls to the underlying Library servers [docs/subsystems/mcp-router.md:3]() [internal/gateway/hub_mcp.go:33]().
* **External App Endpoint**: External applications (Cursor, VS Code, Windsurf) connect to `/mcp/magpie/hub`, accessing all available Library servers [docs/subsystems/mcp-router.md:3]() [internal/gateway/hub_mcp.go:38]().
* **Tool Name Translation**: Tools are listed under the format `<server>__<tool>`, ensuring name collision avoidance and deterministic mapping back to target servers [docs/subsystems/mcp-router.md:12]() [internal/gateway/hub_mcp.go:40-47]().
* **Hub Visitors and Callers**: `HubCaller` and `HubVisitor` control access tiers (`HereOnly`, `Program`, `Keyed`, `Away`), determining whether specialized servers (such as Magpie Browser or local image generators) are accessible over local networks or external proxies [internal/gateway/hub_mcp.go:62-166]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        EnableHub["Enable MCP Router Switch"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        SetHub["library.SetMCPHub() internal/library/mcp_hub.go:66-75"]
        HubServerFor["Library.hubServerFor() internal/library/mcp_hub.go:109-124"]
        HubMCPCall["gateway.hubMCPCall() internal/gateway/hub_mcp.go"]
    end
    EnableHub -->|"API / Settings Toggle"| SetHub
    SetHub --> HubServerFor
    HubServerFor --> HubMCPCall
```
Sources: `docs/subsystems/mcp-router.md:1-12`, `internal/gateway/hub_mcp.go:21-166`, `internal/library/mcp_hub.go:66-124`

---

## 6. Market Catalog, Featured Servers & RTK Upgrade

The market catalog interface provisions pre-checked MCP servers and skills, while integration modules maintain tool dependencies like `rtk`.

### Market Servers & Featured Registry
* **MarketServer Struct**: Defines external servers available via the UI market, complete with transport specifications, required user inputs (`Input`), and run parameters (`npx`, `uvx`, `docker`) [internal/library/market.go:36-78]().
* **Featured Registry**: Pre-vetted servers (Context7, Playwright, Chrome DevTools, GitHub, Filesystem, Memory) are populated via the `featured` slice with automated verification proofs [internal/library/market.go:93-126]().

### RTK Integration & Upgrade Pipeline
* **RTKUpgrader**: Manages the versioning and upgrading of `rtk` (the token-saving CLI helper) depending on how it was installed (`Homebrew`, `winget`, `cargo`, or script installer) [internal/library/rtk_upgrade.go:29-34]().
* **Background Checking**: `CheckLatest` and `CheckChannel` asynchronously query package managers and GitHub release endpoints (`rtkReleasesAPI`) to cache version availability for up to 6 hours without blocking UI tab renders [internal/library/rtk_upgrade.go:57-90, 118-179]().

Sources: `internal/library/market.go:36-126`, `internal/library/rtk_upgrade.go:29-195`

---

## 7. Server Health Checks & Validation

`magpie` executes active probe routines to determine whether configured MCP servers are responding correctly [internal/library/mcp_check.go:30-34]().

### Health Validation Flow
* **ServerHealth Struct**: Captures the health state (`ok`, `auth`, `error`), tool counts, `ToolList`, error classification codes (`Why`), and timeout metadata [internal/library/mcp_check.go:36-83]().
* **Step Budgets**: Each communication stage (`initialize`, `notifications/initialized`, `tools/list`) is assigned an independent execution budget (`stdioStep` at 30s, `remoteStep` at 60s) to accommodate network latency or package manager fetch overhead [internal/library/mcp_check.go:85-94]().
* **Caching**: Results are fingerprinted via `healthKey()` and cached within session memory to avoid redundant subprocess spawning or remote HTTP probes [internal/library/mcp_check.go:113-177]().

Sources: `internal/library/mcp_check.go:30-197`, `internal/library/mcp_check_test.go`

---

## 8. Skill Updates, New Skills & GitHub Check

`magpie` monitors remote repositories for skill modifications and new additions [internal/library/skillcheck.go:31-56]() [internal/library/skillnew.go:20-44]().

### Update Detection and Conditional Requests
* **Last Commit Tracing**: `lastCommit` queries GitHub REST APIs using conditional ETags (`apiGet`) to prevent unchanged trees from counting against rate limits [internal/library/skillcheck.go:120-155, 175-202]().
* **Rate-Limit Handling**: `limitedBy` intercepts GitHub rate-limit headers to surface structured `Limited` structures containing expiration timestamps (`Until`) and token flags [internal/library/skillcheck.go:51-64, 194-196]().
* **New Skill Discovery**: `skillDirsIn` scans repository trees beneath `newBase` for newly added `SKILL.md` files that have not yet been explicitly installed or ignored by the user [internal/library/skillnew.go:153-208]().

Sources: `internal/library/skillcheck.go:31-204`, `internal/library/skillnew.go:20-208`

---

## 9. Native Image & Web Search MCP Servers

In addition to external and third-party MCP servers, `magpie` implements built-in gateway MCP servers for image generation (`imagemcp`) and web search (`search_mcp.go`) [internal/imagemcp/imagemcp.go:1-8]() [internal/gateway/search_mcp.go:21-35]().

### Image & Video Generation MCP (`imagemcp`)
* **Stdio Protocol**: Runs as `magpie mcp image`, providing tools for text-to-image (`generate_image`), video generation (`generate_video`), and asynchronous status polling (`generation_result`) [internal/imagemcp/imagemcp.go:1-49]().
* **Job Asynchronicity**: Long-running generation jobs operate in background goroutines (`job` struct), returning job identifiers if execution exceeds `answerWithin` (20s) to prevent client-side tool timeout failures [internal/imagemcp/imagemcp.go:57-75, 149-177]().

### Web Search MCP Server (`search_mcp.go`)
* **Streamable HTTP Route**: Served at `SearchMCPPath` (`/mcp/magpie/web-search`), enabling agents such as Cursor and Claude Desktop to mount native web search capabilities (`web_search`) [internal/gateway/search_mcp.go:24-34]().
* **Gateway Guarding**: `serveMCP` authenticates incoming requests via gateway keys, validates CORS settings, and manages JSON-RPC message batching and session identifiers (`Mcp-Session-Id`) [internal/gateway/search_mcp.go:100-155]().

Sources: `internal/imagemcp/imagemcp.go:1-178`, `internal/gateway/search_mcp.go:21-174`

---

# Page: RTK Hooks & CLI

# RTK Hooks & CLI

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
- [internal/gui/tests/library-rtk-upgrade.test.cjs](internal/gui/tests/library-rtk-upgrade.test.cjs)
- [internal/imagemcp/imagemcp.go](internal/imagemcp/imagemcp.go)
- [internal/imagemcp/imagemcp_test.go](internal/imagemcp/imagemcp_test.go)
- [internal/library/market.go](internal/library/market.go)
- [internal/library/market_test.go](internal/library/market_test.go)
- [internal/library/rtk.go](internal/library/rtk.go)
- [internal/library/rtk_cargo_test.go](internal/library/rtk_cargo_test.go)
- [internal/library/rtk_test.go](internal/library/rtk_test.go)
- [internal/library/rtk_upgrade.go](internal/library/rtk_upgrade.go)
- [internal/library/rtk_upgrade_test.go](internal/library/rtk_upgrade_test.go)
- [internal/library/rtk_windows_release_test.go](internal/library/rtk_windows_release_test.go)
- [internal/library/rtk_windows_replace_test.go](internal/library/rtk_windows_replace_test.go)
- [internal/library/skillcheck.go](internal/library/skillcheck.go)
- [internal/library/skillcheck_test.go](internal/library/skillcheck_test.go)
- [internal/library/skillnew.go](internal/library/skillnew.go)
- [internal/library/skillnew_test.go](internal/library/skillnew_test.go)
- [internal/library/skilltree.go](internal/library/skilltree.go)
- [internal/library/skilltree_test.go](internal/library/skilltree_test.go)
- [internal/sessions/said_index.go](internal/sessions/said_index.go)
- [internal/sessions/said_text.go](internal/sessions/said_text.go)

</details>



## Purpose and Scope
This document details the integration of RTK (`rtk-ai.app`) within Magpie [internal/library/rtk.go:27-34](). RTK is a CLI tool that intercepts shell commands executed by coding agents (such as `git status`, `cargo test`, `ls`) and condenses their outputs to minimize token consumption [internal/library/rtk.go:27-30](). This page covers the architectural mapping of agent hooks via `rtkSpec` [internal/library/rtk.go:39-63](), state reading and toggling (`ReadRTK`, `SetRTK`) [internal/library/rtk.go:82-174](), the multi-channel upgrade pipeline [internal/library/rtk_upgrade.go:23-28](), package manager ownership tracking, and both the CLI command surface and HTTP/GUI API endpoints [internal/library/rtk.go:27-174]().

---

## 1. RTK Integration & Architecture

Magpie manages RTK token-saver integration by invoking upstream RTK initializers (`rtk init -g`) [internal/library/rtk.go:30-33]() and managing agent configuration files directly when uninstalling or toggling hooks. Because upstream tool installers do not uniformly track all supported agents (recognizing only Claude Code, OpenCode, and Cursor) [internal/library/rtk.go:30-33](), Magpie inspects agent-specific configuration paths to determine hook presence [internal/library/rtk.go:43-44]() and executes targeted cleanups [internal/library/rtk.go:48-53]().

The core abstraction mapping agent structures to RTK behaviors is the `rtkSpec` struct defined in `internal/library/rtk.go` [internal/library/rtk.go:39-63]().

Title: RTK Specification and State Management Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Agent Hook Registration"]
        B["Token Optimization Tracking"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        C["rtkSpec"]
        D["ReadRTK"]
        E["SetRTK"]
        F["rtkSpecs"]
    end

    A --> C
    B --> D
    C --> F
    F --> E
```
Sources: [internal/library/rtk.go:27-64](), [internal/library/rtk.go:82-174]()

---

## 2. Hook Installation & Removal per Agent

Each supported coding agent utilizes a distinct configuration file schema to register pre-tool hooks or wrapper commands. Magpie encapsulates these differences within `rtkSpec` definitions [internal/library/rtk.go:39-63]() inside `internal/library/rtk.go` [internal/library/rtk.go:82-174]().

### The `rtkSpec` Interface
- `flags`: Arguments passed to the `rtk init -g` command [internal/library/rtk.go:40]() (e.g., `--codex`, `--gemini`, `--hook-only`) [internal/library/rtk.go:102,121]().
- `has`: A predicate function checking if the agent's configuration files currently reference the RTK hook [internal/library/rtk.go:43-44]().
- `files`: Returns the absolute file paths affected by the RTK hook for backup and restoration [internal/library/rtk.go:45-47]().
- `remove`: A custom removal routine that strips out RTK configurations without requiring the external `rtk` binary to be present [internal/library/rtk.go:48-53]().
- `dir`: Resolves the agent's configuration directory [internal/library/rtk.go:54-55]().

Title: RTK Hook Toggle Sequence
```mermaid
sequenceDiagram
    participant UI as "Test Harness"
    participant API as "GUI API Router"
    participant LIB as "internal/library/rtk.go"
    participant SPEC as "rtkSpec.remove"

    UI->>API: "POST /api/library/rtk {agent, on}"
    API->>LIB: "SetRTK(agent, on)"
    alt on == true
        LIB->>LIB: "Exec rtk init -g [flags]"
    else on == false
        LIB->>SPEC: "Remove hook via rtkSpec.remove"
        SPEC-->>LIB: "Cleaned configuration files"
    end
    LIB-->>API: "RTKView result"
    API-->>UI: "JSON response"
```
Sources: [internal/library/rtk.go:39-174]()

---

## 3. Upgrade Flow & Package Managers

Magpie monitors and updates the locally installed RTK binary based on its original installation channel (Homebrew, Winget, Cargo, or direct script download) [internal/library/rtk_upgrade.go:23-28](). On Windows, integration with Winget involves scanning registry installation locations to correlate package identifiers with custom paths.

### Version Checks and Channels
- **GitHub Release Resolution**: `RTKLatest()` queries GitHub releases (`https://api.github.com/repos/rtk-ai/rtk/releases/latest`) with caching [internal/library/rtk_upgrade.go:32-42,192-205]().
- **Package Manager Lag Detection**: `CheckLatest()` evaluates whether package managers like Homebrew (`brew`) or Winget (`winget`) have adopted the latest upstream tag [internal/library/rtk_upgrade.go:48-65]() by parsing tool outputs (`brew info --json=v2`, `winget show`) [internal/library/rtk_upgrade.go:131-188]().
- **Upgrade Execution**: `UpgradeRTK()` delegates to the respective package manager command or installation script used to bootstrap RTK [internal/library/rtk_upgrade.go:23-28]().

Title: Upgrades and Channel Resolution Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["GitHub Release Checking"]
        B["Package Manager Upgrades"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        C["RTKLatest"]
        D["CheckLatest"]
        E["askRTKChannel"]
        F["UpgradeRTK"]
    end

    A --> C
    A --> D
    B --> E
    B --> F
```
Sources: [internal/library/rtk_upgrade.go:23-88](), [internal/library/rtk_upgrade.go:192-205]()

---

## 4. Library CLI and GUI API

### Command-Line Interface (`library_cli.go`)
The `libraryCmd` router handles `magpie library rtk` subcommands:
- `magpie library rtk`: Displays status, version, and token savings gain statistics [internal/library/rtk_test.go:24-25]().
- `magpie library rtk on|off <agent>`: Toggles RTK hooks for a specific agent.
- `magpie library rtk install`: Installs RTK via Homebrew, Winget, or the official install script [internal/library/rtk_upgrade.go:23-28]().
- `magpie library rtk upgrade`: Upgrades RTK using its original distribution channel [internal/library/rtk_upgrade.go:23-28]().
- `magpie library rtk path`: Appends RTK to the execution `PATH` exposed to agents.

### GUI HTTP Endpoints (`internal/library/rtk.go`)
The backend exposes the RTK management plane through dedicated REST routes:
- `GET /api/library/rtk`: Returns an `RTKView` object containing installed version, path, agent hook states, and token savings.
- `POST /api/library/rtk`: Accepts JSON payloads `{Agent, On}` to toggle hooks.
- `POST /api/library/rtk/upgrade`: Triggers the binary upgrade workflow.
- `POST /api/library/rtk/path`: Ensures RTK is present on agent-accessible PATH variables.

Sources: [internal/library/rtk_test.go:24-25](), [internal/library/rtk_upgrade.go:23-28](), [internal/library/rtk.go:82-174]()

---

# Page: Memory & Distillation

# Memory & Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/memory.md](docs/subsystems/memory.md)
- [internal/backup/memory_test.go](internal/backup/memory_test.go)
- [internal/gateway/mcp_run_test.go](internal/gateway/mcp_run_test.go)
- [internal/gateway/memory_mcp.go](internal/gateway/memory_mcp.go)
- [internal/gateway/memory_mcp_test.go](internal/gateway/memory_mcp_test.go)
- [internal/gateway/side_effort.go](internal/gateway/side_effort.go)
- [internal/gui/memory_distill.go](internal/gui/memory_distill.go)
- [internal/gui/memory_distill_test.go](internal/gui/memory_distill_test.go)
- [internal/gui/tests/library-memory.test.cjs](internal/gui/tests/library-memory.test.cjs)
- [internal/library/cmdvars.go](internal/library/cmdvars.go)
- [internal/library/cmdvars_test.go](internal/library/cmdvars_test.go)
- [internal/library/mcp_run.go](internal/library/mcp_run.go)
- [internal/library/mcp_run_client_test.go](internal/library/mcp_run_client_test.go)
- [internal/library/mcp_run_order_test.go](internal/library/mcp_run_order_test.go)
- [internal/library/mcp_run_test.go](internal/library/mcp_run_test.go)
- [internal/library/memory_digest_test.go](internal/library/memory_digest_test.go)
- [internal/memdistill/dream.go](internal/memdistill/dream.go)
- [internal/memdistill/dream_test.go](internal/memdistill/dream_test.go)
- [internal/memdistill/memdistill.go](internal/memdistill/memdistill.go)
- [internal/memdistill/memdistill_test.go](internal/memdistill/memdistill_test.go)
- [internal/memory/digest.go](internal/memory/digest.go)
- [internal/memory/memory.go](internal/memory/memory.go)
- [internal/memory/memory_test.go](internal/memory/memory_test.go)
- [internal/memory/store.go](internal/memory/store.go)
- [internal/memory/store_test.go](internal/memory/store_test.go)
- [internal/memory/sync.go](internal/memory/sync.go)

</details>



### Purpose & Scope
This page details magpie's persistent memory and distillation subsystem, which enables AI coding agents to share context across sessions, projects, and agent types (such as Claude Code and Codex). The subsystem comprises four core pillars:
1. The long-term Markdown-backed memory store (`internal/memory`) [docs/subsystems/memory.md:11]().
2. The local MCP server (`internal/gateway/memory_mcp.go`) [internal/gateway/memory_mcp.go:22]() exposing memory tools to agents.
3. The background conversation distillation engine (`internal/memdistill`) [internal/memdistill/memdistill.go:1]().
4. The nightly tidy and dream consolidation process (`internal/memdistill/dream.go`) [internal/memdistill/dream.go:17]().

Sources: `docs/subsystems/memory.md`, `internal/gateway/memory_mcp.go`, `internal/memdistill/memdistill.go`, `internal/memdistill/dream.go`

---

## 1. Long-Term Memory Store & Schema (`internal/memory`)

The memory store manages user and agent preferences, project facts, rules, and procedures across a dedicated folder within magpie's configuration directory [docs/subsystems/memory.md:11]().

### File Layout & Source of Truth
- **`<id>.md`**: Individual memory items. The YAML front matter encodes metadata (scope, kind, tags, origin, status, pinned state), and the markdown body contains the memory text [docs/subsystems/memory.md:13]().
- **`meta.json`**: Tracks projects, published digests, dismissed texts, deletions, declined suggestions, usage frequencies, and file content hashes [docs/subsystems/memory.md:16]().
- **`index.json`**: A parsing cache indexed by file size and modification time (`mtime`) [docs/subsystems/memory.md:21]().
- **`journal.json`**: Transaction log for multi-file operations (merges, syncs) ensuring atomic persistence [docs/subsystems/memory.md:23]().

### Memory Struct and Fields
Defined in [internal/memory/memory.go:66](), a `Memory` record consists of:
- `ID`, `Text`, `Kind`, `Scope`, `Tags`, `Why`, `Origin`, `Status`, `Pinned`, `Sources`, `Created`, `Updated`, `Edited`, `Uses`, and `Skill`.
- **Kinds** (`internal/memory/memory.go:27`): `profile`, `preference`, `rule`, `fact`, `reference`, `procedure`, `episode`.
- **Origins** (`internal/memory/memory.go:43`): `user`, `agent`, `imported`, `inferred`.
- **Statuses** (`internal/memory/memory.go:51`): `active`, `candidate`, `archived`, `superseded`.
- **Scopes** (`docs/subsystems/memory.md:57`): `global`, `project:<key>` (keyed by git remote via `ProjectOf`), and `agent:<id>`.

```mermaid
graph TD
    subcode["Natural Language & Agent Layer"]
    NL1["User States Preference in Claude Code"] --> MCP["memory_save Tool Call"]
    MCP --> GW["gateway/memory_mcp.go"]
    
    substore["Code Entity Space: internal/memory"]
    GW --> SaveFn["memory.Save()"]
    SaveFn --> FileLock["filelock.Lock()"]
    FileLock --> Journal["journal.json"]
    Journal --> MDFile["<id>.md (Front Matter + Body)"]
    Journal --> MetaJSON["meta.json (Hashes & Index)"]
    
    Sources: internal/memory/memory.go, internal/gateway/memory_mcp.go, docs/subsystems/memory.md
```

Sources: `docs/subsystems/memory.md`, `internal/memory/memory.go`

---

## 2. Memory MCP Server & Gateway Integration (`internal/gateway/memory_mcp.go`)

The memory Model Context Protocol (MCP) server runs inside the local gateway at `MemoryMCPPath` (`/mcp/magpie/memory`) [internal/gateway/memory_mcp.go:38](). 

### Security & Guards
To prevent external access or data leaks, `memoryMCP()` enforces strict local checks [internal/gateway/memory_mcp.go:56]():
```go
if !local(r) || fromBrowser(r) {
    http.Error(w, "magpie's memory MCP server answers the agents on this computer alone", http.StatusForbidden)
    return
}
```
Remote gateway keys, external requests, and browser interfaces are strictly forbidden (`TestMemoryMCPGuarded`) [docs/subsystems/memory.md:86]().

### MCP Tools Exposed
Defined in `memoryMCPTools()` [internal/gateway/memory_mcp.go:71](), the server exposes four primary tools to connected coding agents:
1. **`memory_search`**: Searches memory by query, scope, kind, tags, and project context [internal/gateway/memory_mcp.go:74]().
2. **`memory_save`**: Persists or merges a self-contained fact or preference [internal/gateway/memory_mcp.go:92]().
3. **`memory_forget`**: Sets a memory aside (`archived`) when corrected by the user [internal/gateway/memory_mcp.go:111]().
4. **`memory_context`**: Reports the caller identity, project scope, and resolution paths [internal/gateway/memory_mcp.go:122]().

Sources: `internal/gateway/memory_mcp.go`, `docs/subsystems/memory.md`

---

## 3. Conversation Distillation (`internal/memdistill`)

The `internal/memdistill` package scans finished agent conversations and queries a language model to extract durable facts, rules, and user preferences [internal/memdistill/memdistill.go:1]().

### Distillation Lifecycle
- **Quiet Threshold**: Sessions idle for longer than `Quiet` (30 minutes) are eligible for scanning [internal/memdistill/memdistill.go:47]().
- **Throttling & Batching**: Hourly runs process up to `PerRun` (30) sessions to prevent rate limit exhaustion [internal/memdistill/memdistill.go:52]().
- **Model Execution**: Requests are routed through magpie's gateway using `distillComplete()` [internal/gui/memory_distill.go:87](), executing under the dedicated `memory` agent identity (`memdistill.Agent`) [internal/memdistill/memdistill.go:73]() for proper usage accounting.
- **Candidate State**: Extracted facts are stored as `candidate` memories requiring user review (`To review` tab in the GUI), ensuring unverified agent guesses never pollute active instructions [internal/memdistill/memdistill.go:4]().

```mermaid
graph TD
    subdistill["Code Entity Space: internal/memdistill"]
    Sessions["sessions.List()"] --> QuietCheck["Check Quiet > 30m"]
    QuietCheck --> Transcript["sessions.TranscriptOf()"]
    Transcript --> CompleteFn["distillComplete() -> Gateway /v1/messages"]
    CompleteFn --> ParseReply["Parse Model JSON Proposals"]
    ParseReply --> CandidateStore["memory.Save(Status = Candidate)"]
    
    subgui["GUI & State Management"]
    CandidateStore --> GUIAPI["GET /api/memory/distill"]
    GUIAPI --> ReviewTab["User Review UI"]
    
    Sources: internal/memdistill/memdistill.go, internal/gui/memory_distill.go
```

Sources: `internal/memdistill/memdistill.go`, `internal/gui/memory_distill.go`

---

## 4. Nightly Tidy and Dream Consolidation (`internal/memdistill/dream.go`)

The nightly "dream" process (`internal/memdistill/dream.go`) automatically consolidates and prunes stored memories once per day after `DreamHour` (3 AM local time) [internal/memdistill/dream.go:17]().

### Dream Workflow
1. **Trigger Check**: `Dreams()` evaluates whether the last tidy occurred before the most recent `DreamHour` boundary [internal/memdistill/dream.go:53]().
2. **Batch Prompting**: `ask()` groups active and candidate memories by scope, sending chunks of up to `perAsk` (120) items to the designated LLM [internal/memdistill/dream.go:128]().
3. **Merging & Stale Detection**: The model evaluates duplicates, semantically identical items, and unreviewed candidates older than `Unreviewed` (30 days) [internal/memdistill/dream.go:28]().
4. **Application & Reversion**: `memory.Tidy()` executes the plan, recording changes in `State.Changes` [internal/memdistill/dream.go:94](). Users can invoke `Undo()` to revert automated tidy actions if user-authored items were improperly modified [internal/memdistill/dream.go:108]().

Sources: `internal/memdistill/dream.go`

---

## 5. Digest Generation & Agent Injection (`internal/memory/digest.go`)

To prevent agents from needing to search memory on every turn, magpie compiles active memories into a compact Markdown **digest** injected directly into agent instruction files [internal/memory/digest.go:11]().

### Budget & Rendering Rules
- **Global Budget**: 4,000 characters max for global rules/preferences [internal/memory/digest.go:24]().
- **Project Budget**: 1,500 characters max per project repository [internal/memory/digest.go:25]().
- **Agent Budget**: 1,000 characters max for agent-specific notes [internal/memory/digest.go:26]().
- **Publishing & Caching**: `Publish()` re-renders digests when memory updates occur, or daily via `PublishDue()` [internal/memory/digest.go:122](). Caching prevents prompt cache invalidation during ongoing sessions by avoiding mid-session prompt mutations [internal/memory/digest.go:14]().

Sources: `internal/memory/digest.go`

---

# Page: Plugins & Middleware

# Plugins & Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/provider-plugins.md](docs/subsystems/provider-plugins.md)
- [internal/gateway/plugin_head_wait_test.go](internal/gateway/plugin_head_wait_test.go)
- [internal/gateway/plugin_stream_admit_test.go](internal/gateway/plugin_stream_admit_test.go)
- [internal/gateway/plugin_test.go](internal/gateway/plugin_test.go)
- [internal/plugin/host.go](internal/plugin/host.go)
- [internal/plugin/host.js](internal/plugin/host.js)
- [internal/plugin/host_flow_test.go](internal/plugin/host_flow_test.go)
- [internal/plugin/host_send_test.go](internal/plugin/host_send_test.go)
- [internal/plugin/host_test.go](internal/plugin/host_test.go)
- [internal/plugin/info_once_test.go](internal/plugin/info_once_test.go)
- [internal/plugin/plugin_test.go](internal/plugin/plugin_test.go)
- [internal/plugin/providers.go](internal/plugin/providers.go)
- [internal/plugin/store_test.go](internal/plugin/store_test.go)
- [internal/plugin/testdata/fake/index.js](internal/plugin/testdata/fake/index.js)
- [internal/provider/plugins.go](internal/provider/plugins.go)

</details>



Magpie hosts JavaScript and TypeScript plugins (targeting the OpenCode v1 plugin API) to support third-party provider subscriptions, custom authentication flows, and gateway middleware [internal/plugin/host.js:1-17](). Plugins run under **Bun** in an isolated subprocess (`host.js`) managed by the Go runtime (`host.go`), communicating via line-delimited JSON over `stdin`/`stdout` [internal/plugin/host.js:1-12](), [internal/plugin/host.go:29-37](). Additionally, Magpie incorporates a modular built-in Go plugin architecture (`plugins/*`) and extension points for gateway middleware and UI embedding [docs/subsystems/provider-plugins.md:1-21]().

This page serves as an architectural overview of the plugin and middleware subsystems. As a parent page, it introduces the core components and links to dedicated child pages for deep technical details.

Title: "Plugin Subsystem Architecture"
```mermaid
graph TD
    subgraph "GoCoreEngine"
        A["provider.PluginID"] -->|Invokes| B["plugin.Providers"]
        B -->|RPC| C["plugin.Call"]
        D["middleware.States"] -->|Runs| E["GatewayMiddleware"]
        F["pluginrt.Register"] -->|Loads| G["plugins/*"]
    end

    subgraph "SubprocessRuntime"
        C -->|stdio| H["internal/plugin/host.js"]
        H -->|Loads| I["OpenCodePlugins"]
        I -->|Fetches| J["VendorAPIs"]
    end
```
Sources: [internal/plugin/host.js:1-16](), [internal/plugin/host.go:29-41](), [internal/provider/plugins.go:39-47](), [docs/subsystems/provider-plugins.md:1-21]()

Title: "Natural Language Space to Code Entity Space: Plugin Execution & Built-ins"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["PluginHostProcess"]
        NL2["ProviderIntegration"]
        NL3["BuiltinPluginRegistry"]
        NL4["GatewayMiddleware"]
    end

    subgraph "CodeEntitySpace"
        CE1["internal/plugin/host.go"]
        CE2["internal/provider/plugins.go"]
        CE3["internal/plugin/providers.go"]
        CE4["internal/middleware"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```
Sources: [internal/plugin/host.go:31-38](), [internal/provider/plugins.go:20-58](), [internal/plugin/providers.go:1-24]()

---

## 7.1. Plugin Host & Provider Plugins

The plugin host architecture bridges Go and Node.js/Bun by executing provider plugins that implement authentication loaders, OAuth PKCE flows, dynamic model lists, and request interception [internal/plugin/host.js:1-27](), [internal/plugin/host.go:1-35](). 

Go communicates with `host.js` using a line-delimited JSON-RPC mechanism featuring bounded credit windows and backpressure control [internal/plugin/host.js:40-112](), [internal/plugin/host.go:83-149](). Providers declared by plugins are registered as dynamic subscriptions in Magpie's provider layer, enabling seamless integration with existing request routing, model catalogs, and fallback mechanisms [internal/provider/plugins.go:20-47](). Additionally, built-in legacy subscriptions can be migrated onto community plugins via `provider.Moved` without disrupting agent configurations [docs/subsystems/provider-plugins.md:1-21]().

For deep technical details on the process lifecycle, memory budgeting, streaming chunks, OAuth authentication states, and usage reporting, see [Plugin Host & Provider Plugins](#7.1).

Sources: [internal/plugin/host.js:1-27](), [internal/plugin/host.go:83-164](), [internal/provider/plugins.go:20-47](), [docs/subsystems/provider-plugins.md:1-21]()

---

## 7.2. Plugin Market & UI

Magpie features an integrated plugin marketplace and settings view (`plugins.js`, `plugins.css`) that allows users to discover, install, update, and configure plugins from npm, git repositories, or local file paths [docs/subsystems/provider-plugins.md:1-21]().

The backend GUI service aggregates installed plugins, status errors, middleware states, and available marketplace listings. Users can manage plugins via the graphical interface or through terminal commands (`magpie plugin add`, `magpie plugin rm`, `magpie plugin update`) [docs/subsystems/provider-plugins.md:1-21]().

For detailed coverage of the catalog schema (`market.json`), GUI component bindings, CLI actions, and safe replacement or migration flows, see [Plugin Market & UI](#7.2).

Sources: [docs/subsystems/provider-plugins.md:1-21]()

---

## 7.3. Built-in Plugin Pages & Gateway Middleware

Magpie implements internal features and modular optional capabilities as built-in Go plugin packages located under `plugins/*` (`gateway`, `routing`, `usage`, `sessions`, `library`, `redact`, `budget`, `otel`, `rotation`, `search`, `tools`, `warmups`) [internal/provider/plugins.go:1-22](). Managed by the internal plugin framework, these plugins register services, config schemas, and UI components that reconcile dynamically based on user configuration and active system state.

Furthermore, third-party community plugins and extension points can register sandboxed custom UI pages (`internal/gui/pluginpage.go`, `pagebridge.js`) and execute gateway middleware functions for request inspection, transformation, and privacy masking [internal/gui/pluginpage.go:28-48]().

For deep technical details on Go plugin lifecycles, schema validation, CSP-sandboxed plugin pages, and middleware execution hooks, see [Built-in Plugin Pages & Gateway Middleware](#7.3).

Sources: [internal/provider/plugins.go:1-22](), [internal/gui/pluginpage.go:28-48]()

---

# Page: Plugin Host & Provider Plugins

# Plugin Host & Provider Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/plugin-tools.md](docs/subsystems/plugin-tools.md)
- [docs/subsystems/provider-plugins.md](docs/subsystems/provider-plugins.md)
- [internal/cli/plugin_points_cli_test.go](internal/cli/plugin_points_cli_test.go)
- [internal/cli/plugins_cli.go](internal/cli/plugins_cli.go)
- [internal/gateway/aistudio_model_rest_test.go](internal/gateway/aistudio_model_rest_test.go)
- [internal/gateway/plugin_bunready_test.go](internal/gateway/plugin_bunready_test.go)
- [internal/gateway/plugin_head_wait_test.go](internal/gateway/plugin_head_wait_test.go)
- [internal/gateway/plugin_stream_admit_test.go](internal/gateway/plugin_stream_admit_test.go)
- [internal/gateway/plugin_test.go](internal/gateway/plugin_test.go)
- [internal/gui/assets/plugininstalled.js](internal/gui/assets/plugininstalled.js)
- [internal/gui/plugins_leftover_test.go](internal/gui/plugins_leftover_test.go)
- [internal/gui/tests/plugin-leftover.test.cjs](internal/gui/tests/plugin-leftover.test.cjs)
- [internal/gui/tests/plugin-npm-unknown.test.cjs](internal/gui/tests/plugin-npm-unknown.test.cjs)
- [internal/libc/libc.go](internal/libc/libc.go)
- [internal/libc/libc_test.go](internal/libc/libc_test.go)
- [internal/plugin/bun.go](internal/plugin/bun.go)
- [internal/plugin/bunmusl_test.go](internal/plugin/bunmusl_test.go)
- [internal/plugin/bunname_test.go](internal/plugin/bunname_test.go)
- [internal/plugin/bunready.go](internal/plugin/bunready.go)
- [internal/plugin/bunready_test.go](internal/plugin/bunready_test.go)
- [internal/plugin/bunupdate.go](internal/plugin/bunupdate.go)
- [internal/plugin/bunupdate_test.go](internal/plugin/bunupdate_test.go)
- [internal/plugin/dist.go](internal/plugin/dist.go)
- [internal/plugin/dist_test.go](internal/plugin/dist_test.go)
- [internal/plugin/dist_unread_test.go](internal/plugin/dist_unread_test.go)
- [internal/plugin/dist_updates_test.go](internal/plugin/dist_updates_test.go)
- [internal/plugin/distcopy.go](internal/plugin/distcopy.go)
- [internal/plugin/distcopy_test.go](internal/plugin/distcopy_test.go)
- [internal/plugin/host.go](internal/plugin/host.go)
- [internal/plugin/host.js](internal/plugin/host.js)
- [internal/plugin/host_flow_test.go](internal/plugin/host_flow_test.go)
- [internal/plugin/host_send_test.go](internal/plugin/host_send_test.go)
- [internal/plugin/host_test.go](internal/plugin/host_test.go)
- [internal/plugin/info_once_test.go](internal/plugin/info_once_test.go)
- [internal/plugin/leftover.go](internal/plugin/leftover.go)
- [internal/plugin/leftover_test.go](internal/plugin/leftover_test.go)
- [internal/plugin/plugin_git_test.go](internal/plugin/plugin_git_test.go)
- [internal/plugin/plugin_off_kept_test.go](internal/plugin/plugin_off_kept_test.go)
- [internal/plugin/plugin_test.go](internal/plugin/plugin_test.go)
- [internal/plugin/providers.go](internal/plugin/providers.go)
- [internal/plugin/store.go](internal/plugin/store.go)
- [internal/plugin/store_test.go](internal/plugin/store_test.go)
- [internal/plugin/testdata/fake/index.js](internal/plugin/testdata/fake/index.js)
- [internal/provider/client_shapes_test.go](internal/provider/client_shapes_test.go)
- [internal/provider/keep_login_as_test.go](internal/provider/keep_login_as_test.go)
- [internal/provider/logins_held_test.go](internal/provider/logins_held_test.go)
- [internal/provider/logins_shared_test.go](internal/provider/logins_shared_test.go)
- [internal/provider/migrate.go](internal/provider/migrate.go)
- [internal/provider/migrate_handover_test.go](internal/provider/migrate_handover_test.go)
- [internal/provider/migrate_lapse_test.go](internal/provider/migrate_lapse_test.go)
- [internal/provider/migrate_side_test.go](internal/provider/migrate_side_test.go)
- [internal/provider/migrate_test.go](internal/provider/migrate_test.go)
- [internal/provider/migrate_ux_test.go](internal/provider/migrate_ux_test.go)
- [internal/provider/plugin_accounts.go](internal/provider/plugin_accounts.go)
- [internal/provider/plugin_usage.go](internal/provider/plugin_usage.go)
- [internal/provider/plugin_usage_model_window_test.go](internal/provider/plugin_usage_model_window_test.go)
- [internal/provider/plugin_usage_test.go](internal/provider/plugin_usage_test.go)
- [internal/provider/plugins.go](internal/provider/plugins.go)
- [internal/provider/pluginsignin.go](internal/provider/pluginsignin.go)
- [internal/provider/stamp_once_test.go](internal/provider/stamp_once_test.go)
- [internal/provider/test_as.go](internal/provider/test_as.go)

</details>



## Purpose and Scope
This page details the internal plugin hosting subsystem of Magpie (`internal/plugin` and `internal/provider/plugins.go`), which executes OpenCode (v1) server plugins under a managed Bun runtime (`internal/plugin/host.js`) [docs/subsystems/provider-plugins.md:11](). It covers inter-process communication (IPC) via newline-delimited JSON over stdin/stdout, credit-based backpressure windowing, Bun runtime installation and version management (`internal/plugin/bun.go`), plugin configuration persistence (`internal/plugin/store.go`), provider registration, model protocol translation (`internal/provider/plugins.go`), sign-in workflows (`internal/provider/pluginsignin.go`), usage reporting, deferred usage (`docs/subsystems/provider-plugins.md`), and subscription migration (`internal/provider/migrate.go`).

---

## 1. Plugin Architecture & Runtime Process (`host.js` & `host.go`)
Magpie avoids embedding vendor-specific logic for sensitive AI subscriptions directly into the Go binary. Instead, it hosts OpenCode-compatible JavaScript/TypeScript plugins executed via Bun. The Go host manager (`internal/plugin/host.go`) spawns and manages the Node/Bun subprocess running `internal/plugin/host.js` [internal/plugin/host.go:35-43]().

Communication between Go and the plugin host occurs over standard input and standard output using JSON-RPC-style line-delimited messages ([internal/plugin/host.js:1-15]()):
- **Magpie $\to$ Host**: `{id, method, params}` (e.g., fetching providers, executing loader `fetch` calls, initiating OAuth sign-in flows [internal/provider/pluginsignin.go:121]()).
- **Host $\to$ Magpie (Requests/Streams)**: Streaming fetches stream their responses in phases:
  1. Head envelope: `{id, event: "head", status, headers}`
  2. Data chunks: `{id, event: "chunk", data}` (base64 encoded body bytes via `chunkLine` [internal/plugin/host.js:119-122]())
  3. Termination: `{id, result: null}`
- **Host $\to$ Magpie (Unsolicited Events)**: `{event: "log", level, message}`, `{event: "toast", ...}`, or `{event: "auth", provider}` [internal/plugin/host.js:13-15]().

### Backpressure and Credit Windowing
To prevent unbounded memory growth when processing large responses or slow consumers, Magpie implements a strict credit window (`streamWindow`, `streamBudget`, and `frameOverhead`) ([internal/plugin/host.js:8-12](), [internal/plugin/host.go:137-152]()):
- `streamWindow` (default `512 KB`) bounds an individual call's queue [internal/plugin/host.go:168]().
- `streamBudget` (default `64 MB`) bounds all live streaming calls together [internal/plugin/host.go:169]().
- The Go side issues `{method: "credit", params: {id, n}}` messages as the reader consumes payload bytes and frame overhead (`frameOverhead`), allowing the child process to advance safely without buffering unread data indefinitely [internal/plugin/host.js:8-12]().

### Bun Runtime Management (`bun.go`)
Magpie automatically downloads and manages Bun (`BunVersion = "1.4.2"`) [internal/plugin/bun.go:37]() the first time a plugin is loaded. Target architectures and cryptographic checksums are validated via `bunSums` [internal/plugin/bun.go:42-52](). Platform detection accounts for C library differences (glibc vs musl on Alpine Linux via `libc.Musl()`), raising descriptive errors (`cantStart`, `whyDied`) if the host environment lacks required shared libraries like `libstdc++` or `libgcc` [internal/plugin/bun.go:70-144]().

Title: Bun Runtime and IPC Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        BunMgmt["Bun Runtime Management"]
        IPCPipe["JSON-RPC IPC Pipe"]
    end
    subgraph "CodeEntitySpace"
        hostGo["internal/plugin/host.go"]
        bunGo["internal/plugin/bun.go"]
        hostJs["internal/plugin/host.js"]
        callStruct["call struct"]
    end
    BunMgmt --> bunGo
    bunGo --> hostGo
    hostGo -->|"queueLine()"| IPCPipe
    IPCPipe --> hostJs
    hostJs -->|"chunkLine()"| callStruct

    classDef default stroke:#000,fill:none;
```
Sources: [internal/plugin/host.go:35-175](), [internal/plugin/host.js:1-115](), [internal/plugin/bun.go:32-144]()

---

## 2. Plugin Store & Configuration Persistence (`store.go`)
The plugin state is anchored by configuration and authentication files stored in Magpie's settings directory (`internal/plugin/store.go`):
- `plugins.json`: Managed via `List` structs, tracking installed plugin specs (`Entry`), toggles (`Off`), and arbitrary `Options` maps [internal/plugin/store.go:49-74]().
- `plugin-auth.json`: Mirrors OpenCode's `auth.json` format (`AuthPath`), storing OAuth refresh tokens, API keys, and account IDs [internal/plugin/store.go:143-144]().

### Concurrency and Safe File Writes
To prevent race conditions between concurrently running plugin host processes or restarts, writes use file locking (`lockAuth`) on `plugin-auth.json.lock` (with a stale timeout `authLockStale = 10 * time.Second`) and atomic renames utilizing temporary files [internal/plugin/store.go:146-171](). Additionally, `mendPackageJSON` protects against partial writes or truncated files generated by Bun on Windows [internal/plugin/store.go:121-138]().

Title: Configuration Persistence and Concurrency
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PluginsStore["plugins.json"]
        AuthStore["plugin-auth.json"]
    end
    subgraph "CodeEntitySpace"
        storeGo["internal/plugin/store.go"]
        lockAuthFunc["lockAuth()"]
        mendPkg["mendPackageJSON()"]
    end
    PluginsStore --> storeGo
    AuthStore --> storeGo
    storeGo --> lockAuthFunc
    storeGo --> mendPkg

    classDef default stroke:#000,fill:none;
```
Sources: [internal/plugin/store.go:47-174]()

---

## 3. Provider Plugins & Protocol Mapping (`internal/provider/plugins.go`)
Plugins define providers and models using OpenCode specifications. Magpie maps these definitions into internal `Provider` and `catalog.Model` structs (`internal/provider/plugins.go`, `internal/plugin/providers.go`).

### Protocol Determination
Depending on the AI SDK package (`NPM`) specified by the plugin model (`plugin.Model`), Magpie resolves the underlying wire protocol via `pluginProtocol`:
- `@ai-sdk/anthropic` or `@ai-sdk/google-vertex/anthropic` $\to$ `Anthropic` protocol.
- `@ai-sdk/openai` or `@ai-sdk/azure` $\to$ `Responses` (OpenAI Responses / Grok style).
- `@ai-sdk/google` $\to$ `CodeAssist`.
- `@ai-sdk/github-copilot` $\to$ dynamic routing based on model name and version.
- Default $\to$ standard `Chat` (OpenAI-compatible chat completions).

Title: Protocol Mapping Architecture
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        pluginsGo["internal/provider/plugins.go"]
        pluginModel["plugin.Model"]
        pluginProto["pluginProtocol()"]
        catalogModel["catalog.Model"]
    end

    pluginModel -->|"NPM field"| pluginProto
    pluginProto -->|"Evaluates package name"| protocolSelection{{"Protocol Type"}}
    protocolSelection -->|"@ai-sdk/anthropic"| anthropicProto["Anthropic Protocol"]
    protocolSelection -->|"@ai-sdk/openai"| responsesProto["Responses Protocol"]
    protocolSelection -->|"@ai-sdk/google"| codeAssistProto["CodeAssist Protocol"]
    protocolSelection -->|"other"| chatProto["Chat Completions Protocol"]
    
    protocolSelection --> catalogModel

    classDef default stroke:#000,fill:none;
```
Sources: [internal/provider/plugins.go:1-124](), [internal/plugin/providers.go:70-146]()

---

## 4. Sign-In, Authentication & Usage Reporting
Plugins support multiple sign-in methods (`Method`), categorized as either `oauth` (browser flow with token exchange) or `api` (direct API key entry) [internal/plugin/providers.go:26-38]().

### Account Slotting and Sign-In Flow
A provider can support multiple accounts simultaneously. The primary account is saved under the provider's base ID (matching OpenCode's convention), while subsequent accounts are stored under `id#<slot>` (e.g., `fakeco#2`) [internal/plugin/host.js:23-26](). Every API request and loader invocation executes within the specific account scope [internal/plugin/host.js:25-26](). Sign-in flows are orchestrated via `StartPluginSignIn` and related functions, coordinating proxy selection, CLI installations, and OAuth callback loops [internal/provider/pluginsignin.go:22-196]().

### Usage Accounting & Deferred Usage
Plugins can implement an `auth.usage` hook which Magpie queries to display plan status, quotas, and utilization windows (`pluginLoginQuota`, `quotaOfPlugin`) [internal/provider/plugin_usage.go:83-189](). When a plugin learns a step's usage only after the step has ended, it reports it via `usage.magpie_deferred` (`prompt_tokens`, `completion_tokens`, `cached_tokens`, `cache_write_tokens`). The gateway parses this field (`cUsage`) and bills it in usage records, OTel attempt spans, and route pricing while preserving standard client-facing counts [docs/subsystems/provider-plugins.md:35-40](). Furthermore, usage windows that report no share (`used` as `nil` / `*float64`) are properly handled as text/aside displays rather than zero percentages [docs/subsystems/provider-plugins.md:41-44]().

### Daily Check-Ins
Plugins can press vendor daily check-ins using the `checkin` auth hook. Handled through `plugin_checkin.go`, Magpie executes check-in tasks once per Beijing day for active accounts, recording outcomes (`claimed`, `done`, `ineligible`, `inactive`, `captcha`, `failed`) in `plugin-checkin.json` [docs/subsystems/provider-plugins.md:10]().

Sources: [docs/subsystems/provider-plugins.md:1-44](), [internal/provider/plugin_usage.go:83-189](), [internal/provider/pluginsignin.go:22-196](), [internal/plugin/providers.go:26-44]()

---

## 5. Subscription Migration & Fallbacks (`migrate.go`)
Magpie includes a mechanism to gracefully transition built-in subscriptions onto community plugins (`internal/provider/migrate.go`).

### Migration Pipeline
1. **Installation**: The required plugin package is installed via npm/Bun [docs/subsystems/provider-plugins.md:9]().
2. **Account Preservation**: Existing login tokens from `logins.json` are mapped onto the plugin's auth format [docs/subsystems/provider-plugins.md:9]().
3. **Validation**: Test requests are executed against the plugin's loader to verify that every active model is successfully served [docs/subsystems/provider-plugins.md:13-15]().
4. **Commit & Rollback**: If validation succeeds, the provider ID switches to the plugin runtime (`moved` map, `provider.Moved(id)`) [docs/subsystems/provider-plugins.md:16](). Retired built-ins (`retiredBuiltins`, `provider.PluginServes(id)`) have their built-in code entirely removed, with unmigrated accounts exposed via `unmoved` lists in `/api/providers` [docs/subsystems/provider-plugins.md:20-23]().

Title: Subscription Migration Pipeline
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        migrateGo["internal/provider/migrate.go"]
        pluginsGo["internal/provider/plugins.go"]
        pluginHost["internal/plugin"]
    end

    migrateGo -->|"Match subscriptions to plugins"| pluginsGo
    pluginsGo -->|"Load plugin and verify accounts"| pluginHost
    pluginHost -->|"Execute plugin fetch & loader"| gatewayDisp["Gateway Dispatch"]

    classDef default stroke:#000,fill:none;
```
Sources: [docs/subsystems/provider-plugins.md:1-44](), [internal/provider/plugins.go:61-124](), [internal/provider/migrate.go:1-35]()

---

## Sources
- [docs/subsystems/provider-plugins.md]()
- [internal/plugin/host.js]()
- [internal/plugin/host.go]()
- [internal/plugin/store.go]()
- [internal/plugin/bun.go]()
- [internal/plugin/providers.go]()
- [internal/provider/plugins.go]()
- [internal/provider/plugin_usage.go]()
- [internal/provider/plugin_accounts.go]()
- [internal/provider/pluginsignin.go]()
- [internal/provider/migrate.go]()

---

# Page: Plugin Market & UI

# Plugin Market & UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gateway/concurrency_account_test.go](internal/gateway/concurrency_account_test.go)
- [internal/gateway/lane_moves_test.go](internal/gateway/lane_moves_test.go)
- [internal/ghtoken/ghtoken.go](internal/ghtoken/ghtoken.go)
- [internal/ghtoken/ghtoken_test.go](internal/ghtoken/ghtoken_test.go)
- [internal/ghtoken/main_test.go](internal/ghtoken/main_test.go)
- [internal/gui/assets/plugins.css](internal/gui/assets/plugins.css)
- [internal/gui/assets/plugins.js](internal/gui/assets/plugins.js)
- [internal/gui/github_token_test.go](internal/gui/github_token_test.go)
- [internal/gui/plugins.go](internal/gui/plugins.go)
- [internal/gui/plugins_parts_test.go](internal/gui/plugins_parts_test.go)
- [internal/gui/plugins_serves_test.go](internal/gui/plugins_serves_test.go)
- [internal/gui/tests/agent-plugin-agents.test.cjs](internal/gui/tests/agent-plugin-agents.test.cjs)
- [internal/gui/tests/github-token-refused.test.cjs](internal/gui/tests/github-token-refused.test.cjs)
- [internal/gui/tests/plugin-authors-listing.test.cjs](internal/gui/tests/plugin-authors-listing.test.cjs)
- [internal/gui/tests/plugin-card-update.test.cjs](internal/gui/tests/plugin-card-update.test.cjs)
- [internal/gui/tests/plugin-git.test.cjs](internal/gui/tests/plugin-git.test.cjs)
- [internal/gui/tests/plugin-github-filter.test.cjs](internal/gui/tests/plugin-github-filter.test.cjs)
- [internal/gui/tests/plugin-github-hooks.test.cjs](internal/gui/tests/plugin-github-hooks.test.cjs)
- [internal/gui/tests/plugin-github-wait.test.cjs](internal/gui/tests/plugin-github-wait.test.cjs)
- [internal/gui/tests/plugin-github.test.cjs](internal/gui/tests/plugin-github.test.cjs)
- [internal/gui/tests/plugin-kinds-discover.test.cjs](internal/gui/tests/plugin-kinds-discover.test.cjs)
- [internal/gui/tests/plugin-local.test.cjs](internal/gui/tests/plugin-local.test.cjs)
- [internal/gui/tests/plugin-market.test.cjs](internal/gui/tests/plugin-market.test.cjs)
- [internal/gui/tests/plugin-middleware.test.cjs](internal/gui/tests/plugin-middleware.test.cjs)
- [internal/gui/tests/plugin-progressive.test.cjs](internal/gui/tests/plugin-progressive.test.cjs)
- [internal/gui/tests/plugin-release.test.cjs](internal/gui/tests/plugin-release.test.cjs)
- [internal/gui/tests/plugin-update-button.test.cjs](internal/gui/tests/plugin-update-button.test.cjs)
- [internal/gui/tests/plugin-updates.test.cjs](internal/gui/tests/plugin-updates.test.cjs)
- [internal/library/github.go](internal/library/github.go)
- [internal/library/github_test.go](internal/library/github_test.go)
- [internal/pii/mirror_test.go](internal/pii/mirror_test.go)
- [internal/pii/testdata/astrlink-SHA256SUMS](internal/pii/testdata/astrlink-SHA256SUMS)
- [internal/plugin/github.go](internal/plugin/github.go)
- [internal/plugin/github_test.go](internal/plugin/github_test.go)
- [internal/plugin/github_token_test.go](internal/plugin/github_token_test.go)
- [internal/plugin/market.go](internal/plugin/market.go)
- [internal/plugin/market_npm_test.go](internal/plugin/market_npm_test.go)
- [internal/plugin/plugin_missing_test.go](internal/plugin/plugin_missing_test.go)
- [internal/plugin/testdata/github/raw/someone/flaky-entry/main/package.json](internal/plugin/testdata/github/raw/someone/flaky-entry/main/package.json)
- [internal/plugin/updates.go](internal/plugin/updates.go)
- [internal/provider/signin_paste_test.go](internal/provider/signin_paste_test.go)
- [internal/source/china_test.go](internal/source/china_test.go)
- [internal/source/source.go](internal/source/source.go)
- [internal/source/source_test.go](internal/source/source_test.go)
- [site/public/docs/ja/plugins.html](site/public/docs/ja/plugins.html)
- [site/public/docs/plugins.html](site/public/docs/plugins.html)
- [site/public/docs/zh/plugins.html](site/public/docs/zh/plugins.html)

</details>



## Purpose and Scope
This page covers the technical architecture of Magpie's plugin system, focusing on the community plugin catalog (`market.json`), GitHub repository discovery via topics (`[internal/plugin/github.go:18-25]()`), backend state representation (`[internal/gui/plugins.go:29-161]()`), frontend view logic and styling (`[internal/gui/assets/plugins.js:1-105]()` and `[internal/gui/assets/plugins.css:1-96]()`), CLI management, and the installation, migration, and update workflows for provider and middleware plugins.

---

## 1. Plugin Catalog & `market.json`
Magpie maintains a curated registry of community-authored OpenCode provider plugins and gateway middleware. The catalog is stored as a static asset embedded directly into the binary via `go:embed`, allowing offline bootstrapping when GitHub cannot be reached (`[internal/plugin/market.go:34-41]()`).

The remote repository serving the live list is defined by `MarketURL`, which can be overridden via the `MAGPIE_PLUGIN_MARKET` environment variable (`[internal/plugin/market.go:43-45]()`).

```json
{
  "version": 1,
  "plugins": [
    { "package": "@magpie-community/opencode-zed-auth", "name": "Zed", "icon": "zed", "providers": ["zed"], "community": true, "replaces": "zed",
      "summary": { "en": "Claude, GPT, Gemini and Grok hosted by Zed, on your Zed plan.", "zh": "用 Zed 订阅使用 Zed 托管的 Claude、GPT、Gemini 和 Grok。" } }
  ]
}
```

The `Market(ctx)` function coordinates refreshing and caching listings (`[internal/plugin/market.go:183-214]()`):
1. Checks the in-memory cache (`marketList`) to see if it is younger than 6 hours.
2. Fetches the remote JSON registry from `MarketURL` using network fetchers with mirror fallbacks (`[internal/source/source.go:127-147]()`).
3. Falls back to a local disk cache located via `marketCache()` if the network request fails (`[internal/plugin/market.go:182]()`).
4. Falls back to the built-in `builtinMarket` bytes if both remote and disk caches are unavailable (`[internal/plugin/market.go:34-41]()`).

Additionally, repositories tagged with `Topic = "magpie-plugin"` are discovered dynamically via GitHub search API queries inside `TaggedRepos(ctx)` (`[internal/plugin/github.go:24-25]`, `[internal/plugin/github.go:149-162]()`). These are filtered for forks and archived repositories, parsed for `package.json` configurations, and cached on disk (`[internal/plugin/github.go:119]`, `[internal/plugin/github.go:123-128]()`).

Title: Market and GitHub Catalog Resolution
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User opens Discover tab"]
        NL2["GitHub repository discovery"]
    end
    subgraph "Code Entity Space"
        NL1 --> A["Market(ctx)"]
        NL2 --> B["TaggedRepos(ctx)"]
        A --> C{"time.Since(marketAt) < 6h"}
        C -->|Yes| D["return marketList"]
        C -->|No| E["fetchJSONFaithful(ctx, MarketURL)"]
        E --> F["parseMarket(b)"]
        B --> G["githubAPI search/repositories"]
        G --> H["readRepo map[string]*Tagged"]
    end
```
*Sources: `[internal/plugin/market.go:34-214]`, `[internal/plugin/github.go:24-162]`, `[internal/source/source.go:127-147]()`*

---

## 2. Backend Host API & State (`internal/gui/plugins.go`)
The `gui` package exposes plugin status to the frontend via state aggregators (`[internal/gui/plugins.go:85-100]()`). This function aggregates installed entries, Bun runtime status, movable built-in subscriptions, and npm package metadata.

```go
type pluginSubJSON struct {
	ID       string          `json:"id"`
	PID      string          `json:"pid"`
	Name     string          `json:"name"`
	Icon     string          `json:"icon"`
	Spec     string          `json:"spec"`
	Methods  []plugin.Method `json:"methods"`
	SignedIn bool            `json:"signedIn"`
	Single   bool            `json:"single,omitempty"`
	Models   int             `json:"models"`
	Options  []pluginOptionJSON `json:"options,omitempty"`
}
```
*Sources: `[internal/gui/plugins.go:31-49]()`*

Each installed plugin is encapsulated by `pluginEntryJSON`, tracking load status, bound providers, installed vs. latest npm versions, automatic update flags, and middleware state (`[internal/gui/plugins.go:103-160]()`). Plugin-provided options are structured using `pluginOptionJSON` which merges base option metadata with user-selected boolean states (`[internal/gui/plugins.go:53-56]()`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["pluginSubs()"] --> B["plugin.Cached()"]
        A --> C["settings.Load()"]
        B --> D["pluginSubJSON"]
        C --> D
        D --> E["pluginOptionJSON"]
    end
```
*Sources: `[internal/gui/plugins.go:26-100]()`*

---

## 3. CLI Command Surface (`plugins_cli.go`)
The `magpie plugin` command family manages the plugin lifecycle directly from the terminal. 

Supported subcommands include:
* `add <npm | git | path>`: Installs a plugin, automatically provisioning Bun if absent.
* `rm <name>`: Uninstalls a package and restores any overridden built-in subscriptions.
* `update`: Upgrades all installed packages to their latest npm versions.
* `on | off <name>`: Toggles plugin execution state.
* `options <name> [<json> | off]`: Configures middleware options.
* `move <subscription>`: Migrates a built-in subscription's state and accounts to its community plugin equivalent.
* `move-back <subscription>`: Reverts a plugin-backed subscription back to the built-in implementation.

*Sources: `[internal/plugin/updates.go:159-193]()`*

---

## 4. Frontend Views & Logic (`plugins.js` & `plugins.css`)
The frontend component located at `[internal/gui/assets/plugins.js:1-105]()` manages the graphical interface under the `#view-plugins` container (`[internal/gui/assets/plugins.js:6-7]()`).

Key state variables in `plugins.js`:
* `mine`: Installed plugins fetched from `/api/plugins` (`[internal/gui/assets/plugins.js:11]()`).
* `listings`: Curated catalog suggestions from `/api/plugins/listings` (`[internal/gui/assets/plugins.js:12]()`).
* `tagged`: Repositories tagged with `magpie-plugin` from `/api/plugins/github` (`[internal/gui/assets/plugins.js:13]()`).
* `npm`: Cached registry metadata mapped by package name from `/api/plugins/npm` (`[internal/gui/assets/plugins.js:18]()`).
* `busy`: Active operation map tracking installation, removal, or update status per package (`[internal/gui/assets/plugins.js:27]()`).

Helper functions parse package specs and validate paths (`[internal/gui/assets/plugins.js:46-65]()`):
* `name(spec)`: Extracts the package name or folder identifier from a full spec string.
* `isPath(spec)`: Validates if a spec points to a local directory or file URI.
* `isGit(spec)`: Determines whether a spec references a remote Git repository (`github:`, `git+https://`, etc.).

Styling rules in `plugins.css` establish layout grids for plugin discovery cards (`.pm-grid`), search inputs (`.pm-find`), version tags, and UI containers (`[internal/gui/assets/plugins.css:10-96]()`).

Title: Frontend API Integration & UI Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User clicks Discover tab"]
        NL2["User triggers package install"]
    end
    subgraph "Code Entity Space"
        NL1 --> A["GET /api/plugins/listings"]
        NL1 --> B["GET /api/plugins/github"]
        NL2 --> C["POST /api/plugins/add"]
        A --> D["plugins.js render view"]
        B --> D
        C --> E["internal/gui/plugins.go"]
    end
```
*Sources: `[internal/gui/assets/plugins.js:10-36]`, `[internal/gui/plugins.go:85-160]`, `[internal/gui/assets/plugins.css:10-96]()`*

---

## 5. Installation, Migration & Update Workflows
When a community plugin supersedes a built-in provider, Magpie coordinates a migration handshake. Additionally, automatic background update checks (`CheckUpdates`) query npm registries hourly for official `@magpie-community/*` packages, applying safe auto-upgrades while retaining pinned or third-party versions in a pending waiting state (`[internal/plugin/updates.go:159-193]()`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["CheckUpdates(ctx)"] --> B["Load().Plugins"]
        B --> C["latestOf(ctx, names)"]
        C --> D{"Official & Unpinned?"}
        D -->|Yes| E["installNewest(ctx, pkg, now)"]
        D -->|No| F["Append to Waiting list"]
        E --> G["Record Updated State"]
    end
```
*Sources: `[internal/plugin/updates.go:159-193]()`*

### Deprecated Subscriptions
Certain built-in providers that risk upstream terms violations are deprecated in favor of decoupled community plugins. When rendered in the provider list or Add Sheet, these entries explain that decoupling protects Magpie from platform bans. Clicking the notification banner invokes migration inspection flows.

*Sources: `[internal/gui/tests/plugin-market.test.cjs:1-96]()`*

---

# Page: Built-in Plugin Pages & Gateway Middleware

# Built-in Plugin Pages & Gateway Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES)
- [docs/subsystems/plugin-runtime.md](docs/subsystems/plugin-runtime.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/filememo/watch.go](internal/filememo/watch.go)
- [internal/filememo/watch_test.go](internal/filememo/watch_test.go)
- [internal/gui/assets/pluginpages.js](internal/gui/assets/pluginpages.js)
- [internal/gui/assets/plugins/gateway/client.js](internal/gui/assets/plugins/gateway/client.js)
- [internal/gui/assets/plugins/gateway/settings.js](internal/gui/assets/plugins/gateway/settings.js)
- [internal/gui/builtins.go](internal/gui/builtins.go)
- [internal/gui/builtins_test.go](internal/gui/builtins_test.go)
- [internal/gui/pagebridge.js](internal/gui/pagebridge.js)
- [internal/gui/pageinline.go](internal/gui/pageinline.go)
- [internal/gui/pageservice.go](internal/gui/pageservice.go)
- [internal/gui/pageservice_test.go](internal/gui/pageservice_test.go)
- [internal/gui/pluginpage.go](internal/gui/pluginpage.go)
- [internal/gui/pluginpage_test.go](internal/gui/pluginpage_test.go)
- [internal/gui/pluginpanel_test.go](internal/gui/pluginpanel_test.go)
- [internal/gui/tests/builtins.test.cjs](internal/gui/tests/builtins.test.cjs)
- [internal/gui/tests/plugin-page-cookie-proxy.test.cjs](internal/gui/tests/plugin-page-cookie-proxy.test.cjs)
- [internal/gui/tests/plugin-page-csp-hash.test.cjs](internal/gui/tests/plugin-page-csp-hash.test.cjs)
- [internal/gui/tests/plugin-page-foreign-error.test.cjs](internal/gui/tests/plugin-page-foreign-error.test.cjs)
- [internal/gui/tests/plugin-page.test.cjs](internal/gui/tests/plugin-page.test.cjs)
- [internal/middleware/points.go](internal/middleware/points.go)
- [internal/middleware/points_queue_test.go](internal/middleware/points_queue_test.go)
- [internal/otlp/otel.go](internal/otlp/otel.go)
- [internal/otlp/otel_proxy_test.go](internal/otlp/otel_proxy_test.go)
- [internal/otlp/otel_sessions.go](internal/otlp/otel_sessions.go)
- [internal/plugin/page.go](internal/plugin/page.go)
- [internal/plugin/page_test.go](internal/plugin/page_test.go)
- [internal/plugin/store_lock_test.go](internal/plugin/store_lock_test.go)
- [internal/pluginrt/config.go](internal/pluginrt/config.go)
- [internal/pluginrt/config_test.go](internal/pluginrt/config_test.go)
- [internal/pluginrt/pluginrt.go](internal/pluginrt/pluginrt.go)
- [internal/redact/zhdict.txt](internal/redact/zhdict.txt)
- [plugins/all/all.go](plugins/all/all.go)
- [plugins/groups/groups.go](plugins/groups/groups.go)
- [plugins/warmups/warmups.go](plugins/warmups/warmups.go)

</details>



This page details Magpie's built-in plugin architecture, the isolation mechanism and hosting of plugin-driven UI pages, and the JavaScript gateway middleware subsystem (`internal/middleware`). Magpie modularizes optional capabilities into packages under `plugins/` and manages them through `internal/pluginrt`, while the gateway intercepts, modifies, and observes HTTP traffic via sandboxed JavaScript runtimes (`moejs`).

---

## 1. Built-in Plugin Catalog & Runtime Reconciliation

Magpie isolates non-core features into self-contained packages within `plugins/` (such as `gateway`, `routing`, `usage`, `sessions`, `library`, `redact`, `budget`, `otel`, `rotation`, `search`, `tools`, and `warmups`). The runtime engine (`internal/pluginrt`) tracks their enablement state via `plugins.yml`, resolves dependencies, and reconciles active services dynamically.

### Core Registry and Lifecycle
- **Registry & Manifests**: Each plugin registers itself during initialization via `pluginrt.Register(Manifest)` [internal/pluginrt/pluginrt.go:138-162](). The manifest specifies its `ID`, `API` version compatibility, requirements, provided services, default configuration, settings schema, and client assets [internal/pluginrt/pluginrt.go:35-82]().
- **Reconciliation (`Runtime.Reconcile`)**: The reconciliation loop processes disabled plugins (disposing them newest-first along with dependents) and enables wanted plugins whose dependencies (core, settings, providers, gateway, window, or active plugins) are satisfied [docs/subsystems/plugin-runtime.md:27]().
- **Essential vs. Optional**: Essential plugins (e.g., Gateway page, Routing, Usage, Gateway Middleware, Privacy Masking) remain active or are enforced by operational preconditions [docs/subsystems/plugin-runtime.md:31](). Backend state management and API routing are exposed via `builtinRoutes` in `internal/gui/builtins.go` under `GET /api/plugins/builtin` and `POST /api/plugins/builtin` [internal/gui/builtins.go:150-197]().

```mermaid
graph TD
    PluginRuntimeRegistry["pluginrt.Register"] --> PluginManifest["pluginrt.Manifest"]
    PluginManifest --> RuntimeReconcile["pluginrt.Runtime.Reconcile"]
    RuntimeReconcile --> PluginState["Active / Pending / Failed / Disposed"]
    
    SubGateway["plugins/gateway"] --> PluginRuntimeRegistry
    SubRouting["plugins/routing"] --> PluginRuntimeRegistry
    SubUsage["plugins/usage"] --> PluginRuntimeRegistry
    SubSessions["plugins/sessions"] --> PluginRuntimeRegistry
    
    RuntimeReconcile --> SubGateway
    RuntimeReconcile --> SubRouting
    RuntimeReconcile --> SubUsage
    RuntimeReconcile --> SubSessions

    style PluginRuntimeRegistry fill:none,stroke:#000,stroke-width:2px
    style RuntimeReconcile fill:none,stroke:#000,stroke-width:2px
```
Sources: `docs/subsystems/plugin-runtime.md`, `internal/pluginrt/pluginrt.go`, `plugins/all/all.go`, `internal/gui/builtins.go`

---

## 2. Plugin Pages, Isolation & Frame Bridge

Community and built-in plugin pages are rendered inside sandboxed client contexts. The backend server manages secure asset serving, Content Security Policy (CSP) enforcement, and restricted API bridging (`internal/gui/pluginpage.go`).

### Token-Based Serving & Sandboxing
- **Secure Prefixes**: Plugin page files are served under a unique path prefix combined with a cryptographically bound token: `/_magpie/plugin/<token>/<file>` [internal/gui/pluginpage.go:42-42](). Tokens are derived via HMAC-SHA256 using a process-local secret (`pageSecret`) to prevent cross-plugin resource access [internal/gui/pluginpage.go:54-66]().
- **Content Security Policy (CSP)**: The HTTP server injects strict security headers. The sandbox blocks network access (`connect-src 'none'`), script execution outside permitted directories, and disables origin cross-contamination (`sandbox allow-scripts`, `default-src 'none'`) [internal/gui/pluginpage_test.go:111-127]().
- **Bridge Script (`pagebridge.js`)**: Injected into every frame as `_magpie/bridge.js` [internal/gui/pluginpage.go:44-49](), it exposes a `window.magpie` API proxy that communicates with the host window via `postMessage` protocol constraints, gating data reads against explicit package declarations (`PageReads`) [internal/plugin/page.go:96-98]().

```mermaid
graph TD
    GuiWindowParts["gui.windowParts"] --> PageTokenGen["gui.pageToken"]
    PageTokenGen --> ServePluginPage["gui.servePluginPage"]
    ServePluginPage --> CspHeaders["Content-Security-Policy Sandbox"]
    
    BridgeScript["pagebridge.js"] --> WindowMagpie["window.magpie Proxy"]
    WindowMagpie --> PostMessageHost["postMessage Host Bridge"]
    CspHeaders --> BridgeScript

    style GuiWindowParts fill:none,stroke:#000,stroke-width:2px
    style ServePluginPage fill:none,stroke:#000,stroke-width:2px
    style WindowMagpie fill:none,stroke:#000,stroke-width:2px
```
Sources: `internal/gui/pluginpage.go`, `internal/plugin/page.go`, `internal/gui/pagebridge.js`, `internal/gui/pluginpage_test.go`

---

## 3. Gateway Middleware Execution & Lifecycle

The gateway middleware subsystem (`internal/middleware`) allows JavaScript plugins to inspect, mutate, redirect, or reject AI proxy requests and responses through defined execution points (`onRequest`, `onProvider`, `onEvent`, and `Wrap`) [docs/subsystems/plugin-runtime.md:15]().

### Middleware Pipeline & Execution Flow
- **Initialization**: `Begin(info)` checks if middleware hooks are enabled, initializing stateful runtimes (`moejs`) for each active plugin in sequence [docs/subsystems/plugin-runtime.md:15]().
- **Request Hook (`onRequest`)**: Modifies the raw request JSON payload before model routing or vendor dispatch. A middleware can call `ctx.reject(status, message)` to terminate the request with a structured HTTP error response [docs/subsystems/plugin-runtime.md:15]().
- **Provider Hook (`onProvider`)**: Executes when routing a request to a specific upstream vendor/account candidate, allowing dynamic context manipulation per target [docs/subsystems/plugin-runtime.md:15]().
- **Fail-Open Isolation**: If a middleware hook throws an exception, exceeds runtime execution limits (default 50ms for spins), or returns malformed types, the engine fails open—logging the failure state while passing the original request bytes through untouched [docs/subsystems/plugin-runtime.md:15]().

```mermaid
graph TD
    GatewayProxyHandler["gateway.ProxyHandler"] --> MiddlewareBegin["middleware.Begin"]
    MiddlewareBegin --> RunRequest["middleware.Run.Request"]
    RunRequest --> OnRequestHooks["onRequest JS Hooks"]
    OnRequestHooks --> RunTried["middleware.Run.Tried"]
    RunTried --> OnProviderHooks["onProvider JS Hooks"]
    OnProviderHooks --> UpstreamDispatch["Upstream Vendor Dispatch"]
    
    OnRequestHooks --> RequestLimit["Execution Timeout / Limit"]
    RequestLimit --> FailOpen["Fail-Open / errDropped"]
    OnRequestHooks --> CtxReject["ctx.reject HTTP Error"]

    style GatewayProxyHandler fill:none,stroke:#000,stroke-width:2px
    style RunRequest fill:none,stroke:#000,stroke-width:2px
    style RunTried fill:none,stroke:#000,stroke-width:2px
```
Sources: `internal/middleware/run.go`, `internal/middleware/middleware_test.go`, `internal/middleware/points.go`, `internal/middleware/middleware.go`

---

# Page: Usage, Sessions & Observability

# Usage, Sessions & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-sessions.md](docs/subsystems/gateway-sessions.md)
- [internal/agent/wsl_antigravity_test.go](internal/agent/wsl_antigravity_test.go)
- [internal/gui/sessions.go](internal/gui/sessions.go)
- [internal/gui/sessions_codex_test.go](internal/gui/sessions_codex_test.go)
- [internal/gui/sessions_manage.go](internal/gui/sessions_manage.go)
- [internal/gui/usage.go](internal/gui/usage.go)
- [internal/gui/warm_gc_test.go](internal/gui/warm_gc_test.go)
- [internal/provider/kiro_main_test.go](internal/provider/kiro_main_test.go)
- [internal/sessions/agy.go](internal/sessions/agy.go)
- [internal/sessions/agy_test.go](internal/sessions/agy_test.go)
- [internal/sessions/antigravity_app.go](internal/sessions/antigravity_app.go)
- [internal/sessions/antigravity_app_test.go](internal/sessions/antigravity_app_test.go)
- [internal/sessions/call_cache.go](internal/sessions/call_cache.go)
- [internal/sessions/call_cache_load_test.go](internal/sessions/call_cache_load_test.go)
- [internal/sessions/calls.go](internal/sessions/calls.go)
- [internal/sessions/calls_agy.go](internal/sessions/calls_agy.go)
- [internal/sessions/calls_agy_times_test.go](internal/sessions/calls_agy_times_test.go)
- [internal/sessions/calls_droid.go](internal/sessions/calls_droid.go)
- [internal/sessions/calls_droid_test.go](internal/sessions/calls_droid_test.go)
- [internal/sessions/calls_test.go](internal/sessions/calls_test.go)
- [internal/sessions/external.go](internal/sessions/external.go)
- [internal/sessions/manage.go](internal/sessions/manage.go)
- [internal/sessions/raft.go](internal/sessions/raft.go)
- [internal/sessions/sessions.go](internal/sessions/sessions.go)
- [internal/sessions/stats.go](internal/sessions/stats.go)
- [internal/sessions/stats_test.go](internal/sessions/stats_test.go)
- [internal/sessions/testdata/agy-sessions/brain/1fcab41f-d57c-4ef4-b4d3-6bcdb84853e5/.system_generated/logs/transcript_full.jsonl](internal/sessions/testdata/agy-sessions/brain/1fcab41f-d57c-4ef4-b4d3-6bcdb84853e5/.system_generated/logs/transcript_full.jsonl)
- [internal/sessions/testdata/agy-sessions/brain/2c228855-9d7d-4fba-b2a6-9c9af1d279f7/.system_generated/logs/transcript_full.jsonl](internal/sessions/testdata/agy-sessions/brain/2c228855-9d7d-4fba-b2a6-9c9af1d279f7/.system_generated/logs/transcript_full.jsonl)
- [internal/sessions/testdata/agy-sessions/brain/9c462bce-9709-47a1-9655-4ddd39f54270/.system_generated/logs/transcript_full.jsonl](internal/sessions/testdata/agy-sessions/brain/9c462bce-9709-47a1-9655-4ddd39f54270/.system_generated/logs/transcript_full.jsonl)
- [internal/sessions/testdata/agy-sessions/conversation_summaries.db](internal/sessions/testdata/agy-sessions/conversation_summaries.db)
- [internal/sessions/testdata/agy-times/steps.tsv](internal/sessions/testdata/agy-times/steps.tsv)
- [internal/sessions/testdata/agy-times/transcript_full.jsonl](internal/sessions/testdata/agy-times/transcript_full.jsonl)
- [internal/sessions/wsl_antigravity_test.go](internal/sessions/wsl_antigravity_test.go)
- [internal/testenv/offline.go](internal/testenv/offline.go)
- [internal/testenv/offline_test.go](internal/testenv/offline_test.go)
- [internal/usage/agy_match_test.go](internal/usage/agy_match_test.go)
- [internal/usage/block_price.go](internal/usage/block_price.go)
- [internal/usage/block_price_test.go](internal/usage/block_price_test.go)
- [internal/usage/codex_actors.go](internal/usage/codex_actors.go)
- [internal/usage/codex_actors_test.go](internal/usage/codex_actors_test.go)
- [internal/usage/codex_effort_shared_test.go](internal/usage/codex_effort_shared_test.go)
- [internal/usage/codex_fold_ids_test.go](internal/usage/codex_fold_ids_test.go)
- [internal/usage/codex_identity.go](internal/usage/codex_identity.go)
- [internal/usage/codex_identity_test.go](internal/usage/codex_identity_test.go)
- [internal/usage/codex_pairs_ids_test.go](internal/usage/codex_pairs_ids_test.go)
- [internal/usage/direct_test.go](internal/usage/direct_test.go)
- [internal/usage/ledger.go](internal/usage/ledger.go)
- [internal/usage/ledger_test.go](internal/usage/ledger_test.go)
- [internal/usage/main_test.go](internal/usage/main_test.go)
- [internal/usage/match_chunks.go](internal/usage/match_chunks.go)
- [internal/usage/match_chunks_test.go](internal/usage/match_chunks_test.go)
- [internal/usage/pack_archive_test.go](internal/usage/pack_archive_test.go)
- [internal/usage/pair_bench_test.go](internal/usage/pair_bench_test.go)
- [internal/usage/pair_scratch_test.go](internal/usage/pair_scratch_test.go)
- [internal/usage/refset.go](internal/usage/refset.go)
- [internal/usage/refset_test.go](internal/usage/refset_test.go)
- [internal/usage/request_build_share.go](internal/usage/request_build_share.go)
- [internal/usage/request_build_share_test.go](internal/usage/request_build_share_test.go)
- [internal/usage/request_day_test.go](internal/usage/request_day_test.go)
- [internal/usage/request_page.go](internal/usage/request_page.go)
- [internal/usage/request_page_test.go](internal/usage/request_page_test.go)
- [internal/usage/request_snapshot.go](internal/usage/request_snapshot.go)
- [internal/usage/row_shape_test.go](internal/usage/row_shape_test.go)
- [internal/usage/usage.go](internal/usage/usage.go)
- [internal/usage/usage_test.go](internal/usage/usage_test.go)

</details>



This page provides an overview of Magpie's usage accounting, cost estimation, agent session transcript readers, and OpenTelemetry (OTEL) export capabilities [internal/usage/usage.go:1-5](), [internal/sessions/sessions.go:1-12](). Magpie tracks every token consumed across requests served by the local gateway and reads native session files directly from agent directories [internal/sessions/sessions.go:1-7]() to maintain comprehensive audit trails, usage metrics, and cost rollups without leaking metadata externally unless explicitly configured [internal/usage/usage.go:1-5]().

For deep technical details, see the child pages:
- [Usage Ledger & Cost Accounting](#8.1)
- [Sessions & Transcripts](#8.2)
- [OpenTelemetry Export](#8.3)

---

## 8.1 Usage Ledger & Cost Accounting

Magpie records every HTTP request served by the proxy into a local JSON-lines ledger file [internal/usage/usage.go:1-5](). Each `Record` tracks input/output tokens, cache reads/writes (`cache_read`, `cache_write`), reasoning effort, latency metrics (`TTFT`, processing time), and status codes [internal/usage/usage.go:30-106](). 

The `internal/usage` package provides filtering (`Filter`), period summaries (`Period`), cost calculation using dynamic model pricing from catalog syncs, and request page pagination cache (`RequestPage`) [internal/usage/ledger.go:22-120](), [internal/usage/request_page.go:36-67](). HTTP APIs under `internal/gui/usage.go` expose these metrics for the graphical dashboard [internal/gui/usage.go:178-189]().

```mermaid
---
title: "Usage Ledger & Cost Accounting Pipeline"
---
graph TD
    HttpReq["http.Request"] --> RecordAlloc["internal/usage.Record"]
    RecordAlloc --> LedgerAppend["internal/usage.Append"]
    LedgerAppend --> JSONLines["usage.jsonl"]
    JSONLines --> LedgerQuery["internal/usage.LedgerOf"]
    LedgerQuery --> PageCache["internal/usage.RequestPage"]
    
    subgraph NaturalLanguageSpace
        NL1["Natural Language: Request Audit & Cost Ledger"] --> CE1["Code Entities: internal/usage package structures"]
    end
```
*Figure 1: Request logging and ledger aggregation flow bridging Natural Language Space to Code Entity Space.*

Sources: [internal/usage/usage.go:1-130](), [internal/usage/ledger.go:22-120](), [internal/usage/request_page.go:36-67](), [internal/gui/usage.go:178-189]()

For details, see [Usage Ledger & Cost Accounting](#8.1).

---

## 8.2 Sessions & Transcripts

Magpie inspects native session logs stored by various coding agents—such as Claude Code (`projects/*/*.jsonl`), Codex rollout logs, Pi, Droid, Cursor, and WorkBuddy—to extract conversation metadata, token usage, and working directory state [internal/sessions/sessions.go:1-7](). 

The `sessions` package parses these files incrementally, caching state to handle files hundreds of megabytes in size [internal/sessions/sessions.go:9-11]() and exposing structured summaries (`Session`, `Summary`, `Stats`) via the GUI and CLI [internal/sessions/sessions.go:118-160](), [internal/sessions/stats.go:19-42](). Gateway sessions can also be projected independently via `MergeExternal` [internal/sessions/external.go:36-43]().

```mermaid
---
title: "Session Files & Transcript Aggregation Pipeline"
---
graph TD
    AgentFiles["agent.Client Session Files"] --> SessionsRead["internal/sessions.List"]
    SessionsRead --> SessionStruct["internal/sessions.Session"]
    SessionStruct --> TranscriptView["internal/sessions.TranscriptOf"]
    SessionStruct --> StatsAggregation["internal/sessions.StatsFor"]
    
    subgraph NaturalLanguageSpace
        NL2["Natural Language: Agent Conversations & Sessions"] --> CE2["Code Entities: internal/sessions package structures"]
    end
```
*Figure 2: Agent session file ingestion and transcript parsing bridging Natural Language Space to Code Entity Space.*

Sources: [internal/sessions/sessions.go:1-160](), [internal/sessions/stats.go:19-42](), [internal/sessions/external.go:36-43]()

For details, see [Sessions & Transcripts](#8.2).

---

## 8.3 OpenTelemetry Export

When telemetry export is enabled, Magpie translates ledger records and gateway routing attempts into OpenTelemetry (OTEL) spans and metrics. This allows operators to export request metadata, traces, and identity wiring to external collectors without sacrificing privacy for local-only logs [internal/usage/usage.go:3-4](), [internal/usage/usage.go:126-129]().

Sources: [internal/usage/usage.go:1-130]()

For details, see [OpenTelemetry Export](#8.3).

---

# Page: Usage Ledger & Cost Accounting

# Usage Ledger & Cost Accounting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gui/group_share_test.go](internal/gui/group_share_test.go)
- [internal/gui/sessions_codex_test.go](internal/gui/sessions_codex_test.go)
- [internal/gui/tests/api-key-usage.test.cjs](internal/gui/tests/api-key-usage.test.cjs)
- [internal/gui/tests/currency-provider.test.cjs](internal/gui/tests/currency-provider.test.cjs)
- [internal/gui/tests/currency.test.cjs](internal/gui/tests/currency.test.cjs)
- [internal/gui/tests/group-share.test.cjs](internal/gui/tests/group-share.test.cjs)
- [internal/gui/tests/ledger-cache-unknown.test.cjs](internal/gui/tests/ledger-cache-unknown.test.cjs)
- [internal/gui/tests/mobile-web.test.cjs](internal/gui/tests/mobile-web.test.cjs)
- [internal/gui/tests/panel-currency-provider.test.cjs](internal/gui/tests/panel-currency-provider.test.cjs)
- [internal/gui/tests/panel-units-follow.test.cjs](internal/gui/tests/panel-units-follow.test.cjs)
- [internal/gui/tests/routing-credits.test.cjs](internal/gui/tests/routing-credits.test.cjs)
- [internal/gui/tests/usage-accounts.test.cjs](internal/gui/tests/usage-accounts.test.cjs)
- [internal/gui/tests/usage-ledger-chart.test.cjs](internal/gui/tests/usage-ledger-chart.test.cjs)
- [internal/gui/usage.go](internal/gui/usage.go)
- [internal/probelog/probelog.go](internal/probelog/probelog.go)
- [internal/provider/group_share.go](internal/provider/group_share.go)
- [internal/provider/group_share_test.go](internal/provider/group_share_test.go)
- [internal/provider/groupfast.go](internal/provider/groupfast.go)
- [internal/provider/kiro_main_test.go](internal/provider/kiro_main_test.go)
- [internal/provider/rename.go](internal/provider/rename.go)
- [internal/provider/rename_test.go](internal/provider/rename_test.go)
- [internal/testenv/offline.go](internal/testenv/offline.go)
- [internal/testenv/offline_test.go](internal/testenv/offline_test.go)
- [internal/usage/agy_match_test.go](internal/usage/agy_match_test.go)
- [internal/usage/block_price.go](internal/usage/block_price.go)
- [internal/usage/block_price_test.go](internal/usage/block_price_test.go)
- [internal/usage/cache_bounds_test.go](internal/usage/cache_bounds_test.go)
- [internal/usage/catalog_asks.go](internal/usage/catalog_asks.go)
- [internal/usage/catalog_key_test.go](internal/usage/catalog_key_test.go)
- [internal/usage/codex_actors.go](internal/usage/codex_actors.go)
- [internal/usage/codex_actors_test.go](internal/usage/codex_actors_test.go)
- [internal/usage/codex_effort_shared_test.go](internal/usage/codex_effort_shared_test.go)
- [internal/usage/codex_fold_ids_test.go](internal/usage/codex_fold_ids_test.go)
- [internal/usage/codex_identity.go](internal/usage/codex_identity.go)
- [internal/usage/codex_identity_test.go](internal/usage/codex_identity_test.go)
- [internal/usage/codex_pairs_ids_test.go](internal/usage/codex_pairs_ids_test.go)
- [internal/usage/cold_split.go](internal/usage/cold_split.go)
- [internal/usage/cold_split_test.go](internal/usage/cold_split_test.go)
- [internal/usage/cut_advance_test.go](internal/usage/cut_advance_test.go)
- [internal/usage/derived_idle.go](internal/usage/derived_idle.go)
- [internal/usage/derived_idle_test.go](internal/usage/derived_idle_test.go)
- [internal/usage/effort_split.go](internal/usage/effort_split.go)
- [internal/usage/effort_split_test.go](internal/usage/effort_split_test.go)
- [internal/usage/hash_rows_reuse_test.go](internal/usage/hash_rows_reuse_test.go)
- [internal/usage/heat_digest_disk.go](internal/usage/heat_digest_disk.go)
- [internal/usage/heat_digest_disk_test.go](internal/usage/heat_digest_disk_test.go)
- [internal/usage/heat_disk.go](internal/usage/heat_disk.go)
- [internal/usage/heat_pairs_test.go](internal/usage/heat_pairs_test.go)
- [internal/usage/heatmap.go](internal/usage/heatmap.go)
- [internal/usage/heatmap_test.go](internal/usage/heatmap_test.go)
- [internal/usage/ledger.go](internal/usage/ledger.go)
- [internal/usage/ledger_test.go](internal/usage/ledger_test.go)
- [internal/usage/log_disk.go](internal/usage/log_disk.go)
- [internal/usage/log_disk_test.go](internal/usage/log_disk_test.go)
- [internal/usage/log_hash_cost_test.go](internal/usage/log_hash_cost_test.go)
- [internal/usage/log_index.go](internal/usage/log_index.go)
- [internal/usage/main_test.go](internal/usage/main_test.go)
- [internal/usage/match_chunks.go](internal/usage/match_chunks.go)
- [internal/usage/match_chunks_test.go](internal/usage/match_chunks_test.go)
- [internal/usage/pack_archive_test.go](internal/usage/pack_archive_test.go)
- [internal/usage/page_split.go](internal/usage/page_split.go)
- [internal/usage/page_split_test.go](internal/usage/page_split_test.go)
- [internal/usage/pair_bench_test.go](internal/usage/pair_bench_test.go)
- [internal/usage/pair_scratch_test.go](internal/usage/pair_scratch_test.go)
- [internal/usage/probes.go](internal/usage/probes.go)
- [internal/usage/probes_test.go](internal/usage/probes_test.go)
- [internal/usage/refset.go](internal/usage/refset.go)
- [internal/usage/refset_test.go](internal/usage/refset_test.go)
- [internal/usage/rename_usage_test.go](internal/usage/rename_usage_test.go)
- [internal/usage/request_build_share.go](internal/usage/request_build_share.go)
- [internal/usage/request_build_share_test.go](internal/usage/request_build_share_test.go)
- [internal/usage/request_cells.go](internal/usage/request_cells.go)
- [internal/usage/request_disk.go](internal/usage/request_disk.go)
- [internal/usage/request_disk_entry_test.go](internal/usage/request_disk_entry_test.go)
- [internal/usage/request_disk_map_other.go](internal/usage/request_disk_map_other.go)
- [internal/usage/request_disk_map_unix.go](internal/usage/request_disk_map_unix.go)
- [internal/usage/request_disk_map_unix_test.go](internal/usage/request_disk_map_unix_test.go)
- [internal/usage/request_disk_source_test.go](internal/usage/request_disk_source_test.go)
- [internal/usage/request_disk_test.go](internal/usage/request_disk_test.go)
- [internal/usage/request_index_review_test.go](internal/usage/request_index_review_test.go)
- [internal/usage/request_page.go](internal/usage/request_page.go)
- [internal/usage/request_page_test.go](internal/usage/request_page_test.go)
- [internal/usage/request_pairs.go](internal/usage/request_pairs.go)
- [internal/usage/request_pairs_test.go](internal/usage/request_pairs_test.go)
- [internal/usage/request_snapshot.go](internal/usage/request_snapshot.go)
- [internal/usage/request_spill.go](internal/usage/request_spill.go)
- [internal/usage/row_shape_test.go](internal/usage/row_shape_test.go)
- [internal/usage/row_zone_test.go](internal/usage/row_zone_test.go)
- [internal/usage/settled_version_test.go](internal/usage/settled_version_test.go)
- [internal/usage/speed_rank.go](internal/usage/speed_rank.go)
- [internal/usage/speed_rank_test.go](internal/usage/speed_rank_test.go)
- [internal/usage/summary_cache.go](internal/usage/summary_cache.go)
- [internal/usage/usage.go](internal/usage/usage.go)
- [internal/usage/usage_test.go](internal/usage/usage_test.go)
- [internal/usageapi/usageapi.go](internal/usageapi/usageapi.go)

</details>



## Purpose and Scope

The `internal/usage` package provides token accounting, performance timing (such as Time-to-First-Token, generation speed, and queue durations), request logging, log indexing/rotation, summary caching, and cost estimation for all calls passing through the Magpie gateway or recorded directly inside agent session files. Records are serialized as JSON-lines files adjacent to `providers.json`, serving as a local billing ledger. Metadata is kept strictly local unless OpenTelemetry (OTel) export is explicitly enabled.

Sources: `[internal/usage/usage.go:1-5]`, `[internal/usage/ledger.go:1-6]()`

---

## 1. Usage Record Model & Log Storage

Every gateway transaction or recorded session interaction instantiates a `Record` struct holding telemetry, performance metrics, and identification parameters.

```mermaid
graph TD
    subgraph "Natural Language Space"
        IncomingAgentCall["Incoming Agent Call"] --> GatewayProxyExecution["Gateway Proxy Execution"]
        GatewayProxyExecution --> RecordStructPopulation["Record Struct Population"]
        RecordStructPopulation --> JSONLinesAppend["JSON-Lines Append"]
    end

    subgraph "Code Entity Space"
        internalusageRecord["internal/usage.Record"] --> internalusageAppend["internal/usage.Append"]
        internalusageAppend --> usagejsonlStorageFile["usage.jsonl Storage File"]
    end

    IncomingAgentCall -.-> internalusageRecord
    GatewayProxyExecution -.-> internalusageAppend
    JSONLinesAppend -.-> usagejsonlStorageFile
```
*Figure 1: Telemetry Data Flow from Agent Call to Persistent Ledger.*

Sources: `[internal/usage/usage.go:24-130]`, `[internal/usage/ledger.go:1-20]()`

The `Record` struct captures detailed execution dimensions:
* **Identification**: `Operation`, `RouteID`, `Time`, `Agent`, `Provider`, `Host`, `ProviderKeyID`, `ProviderKeyName`, `ProviderAccount`, `CallerKeyID`, `CallerKeyName`, `CallerIssuerID` `[internal/usage/usage.go:30-50]()`.
* **Tokens**: `Input`, `Output`, `CacheRead`, `CacheWrite`, `CacheWrite1h` (Anthropic 1-hour TTL writes), `CacheUnknown`, `Reasoning` `[internal/usage/usage.go:68-90]()`.
* **Timings**: `Millis`, `TTFT` (Time to First Content), `FirstText`, `FirstReasoning`, `Sent`, `Own`, `Retried`, `Queued`, `Flow` `[internal/usage/usage.go:106-130]()`.
* **Status & Diagnostics**: `Status`, `Error`, `ErrType`, `RequestID`, `ResponseID`, `Endpoint`, `Stop`, `Session`, `NativeSession`, `Rejected`, `Kind`, `Via`, `Archive`, `Computer`, `TierAsked`, `TierSent`, `TierServed`, `Compaction`, `ReasoningHidden`.

Sources: `[internal/usage/usage.go:24-130]()`

---

## 2. Ledger Construction & Filtering

The ledger layer transforms raw records into evaluated `Row` entries by applying current pricing catalogs and filtering criteria.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PeriodSelection["Period Selection (Today/7d/30d/All)"] --> FilterCriteriaApplication["Filter Criteria Application"]
        FilterCriteriaApplication --> SessionLogIntegration["Session Log Integration"]
        SessionLogIntegration --> EffectivePricingEvaluation["Effective Pricing Evaluation"]
    end

    subgraph "Code Entity Space"
        internalusagePeriod["internal/usage.Period"] --> internalusageFilter["internal/usage.Filter"]
        internalusageFilter --> internalusageLogCalls["internal/usage.LogCalls"]
        internalusageLogCalls --> internalusageLedgerOf["internal/usage.LedgerOf"]
    end

    PeriodSelection -.-> internalusagePeriod
    FilterCriteriaApplication -.-> internalusageFilter
    SessionLogIntegration -.-> internalusageLogCalls
    EffectivePricingEvaluation -.-> internalusageLedgerOf
```
*Figure 2: Ledger Processing Pipeline.*

Sources: `[internal/usage/ledger.go:22-162]`, `[internal/usage/ledger_test.go:10-54]()`

### Key Types and Functions
* `Row`: Wraps `Record` with calculated `Cost` (in USD), a `Priced` boolean indicating if model pricing is available, `Swapped` (if the vendor answered with a different model than requested), `Routed`, and `Source` (`"log"` if read from agent session files instead of the gateway, or `"reported"` if reported via `POST /v1/magpie/usage/requests`) `[internal/usage/ledger.go:24-46]()`.
* `Filter`: Restricts ledger queries by `Day`, `CallerKey`, `RouteID`, `Model`, `Agent`, `Provider`, `Purpose`, `Account`, `Failed`, `Retried`, `Query`, `Computer`, and `Through` `[internal/usage/ledger.go:90-123]()`.
* `Ledger` / `LedgerOf`: Loads records since period `p`, merges them with agent session file calls, and filters them against `Filter`.

Sources: `[internal/usage/ledger.go:22-178]`

---

## 3. Request Pages, Log Indexing & High-Performance Caching

To support responsive GUI pagination and filtering across thousands of records without repeatedly decoding JSON-lines files, `internal/usage/request_page.go` and `internal/usage/log_index.go` implement an indexed chunk cache (`logSnapshot` and `rowChunk`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        ClientPaginationRequest["Client Pagination Request"] --> LogSnapshotIndexLookup["Log Snapshot Index Lookup"]
        LogSnapshotIndexLookup --> ChunkDeltaEvaluation["Chunk Delta Evaluation"]
        ChunkDeltaEvaluation --> ImmutableBlockCaching["Immutable Block Caching"]
    end

    subgraph "Code Entity Space"
        internalusageRequestPage["internal/usage.RequestPage"] --> internalusagereadLogSnapshot["internal/usage.readLogSnapshot"]
        internalusagereadLogSnapshot --> internalusagerowChunk["internal/usage.rowChunk"]
        internalusagerowChunk --> internalusagepackedRow["internal/usage.packedRow"]
    end

    ClientPaginationRequest -.-> internalusageRequestPage
    LogSnapshotIndexLookup -.-> internalusagereadLogSnapshot
    ChunkDeltaEvaluation -.-> internalusagerowChunk
    ImmutableBlockCaching -.-> internalusagepackedRow
```
*Figure 3: Request Page Caching and Indexing Architecture.*

Sources: `[internal/usage/request_page.go:30-181]`, `[internal/usage/log_index.go:31-65]()`

### Memory Optimization and Packing
* `packedRow`: A fixed-size representation of a request row storing compressed time, token counts (`Tokens`), execution durations (`Millis`, `TTFT`, `FirstText`, `Sent`), route IDs, cost, status codes, and bit-packed `Flags` `[internal/usage/request_page.go:69-113]()`.
* `rowChunk`: Groups packed rows with an internal string interning dictionary to eliminate memory duplication for repeating string fields like agent names, providers, and models. Chunks are compressed using S2 compression `[internal/usage/request_snapshot.go:35-48]()`.
* `logSnapshot`: Keeps immutable, compressed blocks of metadata (`logBlockRows = 512`) to avoid parsing the raw JSON-lines file on every UI refresh or filter change `[internal/usage/log_index.go:37-66]()`.

Sources: `[internal/usage/request_page.go:69-113]`, `[internal/usage/request_snapshot.go:35-48]`, `[internal/usage/log_index.go:37-66]()`

---

## 4. Cost Estimation & Catalog Pricing

Cost accounting relies on matching request models against provider and maker catalogs (`internal/catalog`). 

```mermaid
graph TD
    subgraph "Natural Language Space"
        CallTokenMetrics["Call Token Metrics"] --> ModelProviderResolution["Model & Provider Resolution"]
        ModelProviderResolution --> CatalogPriceLookup["Catalog Price Lookup"]
        CatalogPriceLookup --> EffectiveCostComputation["Effective Cost Computation"]
    end

    subgraph "Code Entity Space"
        internalusageRecord["internal/usage.Record"] --> internalcatalogCachePath["internal/catalog.CachePath"]
        internalcatalogCachePath --> internalusagePricer["internal/usage.Pricer"]
        internalusagePricer --> RowCostCalculation["Row.Cost Calculation"]
    end

    CallTokenMetrics -.-> internalusageRecord
    ModelProviderResolution -.-> internalcatalogCachePath
    CatalogPriceLookup -.-> internalusagePricer
    EffectiveCostComputation -.-> RowCostCalculation
```
*Figure 4: Cost Estimation Execution Path.*

Sources: `[internal/usage/ledger_test.go:103-142]()`

Prices define costs per million tokens for:
* Input tokens `[internal/usage/ledger_test.go:27-27]()`
* Output tokens `[internal/usage/ledger_test.go:27-27]()`
* Cached reads (`cache_read`) `[internal/usage/ledger_test.go:27-27]()`
* Cached writes (`cache_write`) `[internal/usage/ledger_test.go:27-27]()`
* 1-hour TTL cache writes (`cache_write_1h`, billed at 2× input cost compared to 1.25× for 5-minute TTL) `[internal/usage/usage.go:78-83]()`.

If a model is missing from a reseller's catalog, Magpie falls back to the maker's canonical pricing or yields an unpriced zero cost if entirely unknown `[internal/usage/ledger_test.go:103-142]()`.

Sources: `[internal/usage/usage.go:59-88]`, `[internal/usage/ledger_test.go:103-142]()`

---

## 5. Usage CLI & GUI Ledger API

The command-line interface exposes usage metrics through accounting commands (`usage_cli.go`), while the GUI and web UI consume usage data via backend HTTP endpoints defined in `internal/gui/usage.go` and `internal/usageapi/usageapi.go`.

### REST API Endpoints
* `GET /api/usage`: Returns summary totals, time-series distribution buckets (`hour` or `day`), and ranked breakdown shares for agents and models `[internal/gui/usage.go:104-107]()`.
* `GET /api/usage/requests`: Returns paginated request ledger rows filtered by query parameters (`period`, `agent`, `provider`, `failed`, `q`, `offset`, `limit`) `[internal/gui/usage.go:182-187]()`.
* `GET /api/usage/heatmap`: Returns the last 53 weeks of daily request counts for heatmap visualization `[internal/gui/usage.go:196-198]()`.
* `POST /api/usage/clear`: Clears usage statistics up to now for specific providers/models or globally `[internal/gui/usage.go:141-152]()`.

Sources: `[internal/gui/usage.go:101-201]`, `[internal/usageapi/usageapi.go:66-84]`, `[internal/usage/request_page_test.go:1-146]()`

---

# Page: Sessions & Transcripts

# Sessions & Transcripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/session-relocation.md](docs/session-relocation.md)
- [docs/subsystems/gateway-sessions.md](docs/subsystems/gateway-sessions.md)
- [internal/agent/gatewaykey_test.go](internal/agent/gatewaykey_test.go)
- [internal/agent/lists_models_test.go](internal/agent/lists_models_test.go)
- [internal/agent/liveagent.go](internal/agent/liveagent.go)
- [internal/agent/liveagent_test.go](internal/agent/liveagent_test.go)
- [internal/agent/wsl_antigravity_test.go](internal/agent/wsl_antigravity_test.go)
- [internal/gui/assets/plugins/sessions/client.js](internal/gui/assets/plugins/sessions/client.js)
- [internal/gui/assets/plugins/sessions/i18n.js](internal/gui/assets/plugins/sessions/i18n.js)
- [internal/gui/assets/plugins/sessions/sessions.css](internal/gui/assets/plugins/sessions/sessions.css)
- [internal/gui/assets/plugins/sessions/settings.js](internal/gui/assets/plugins/sessions/settings.js)
- [internal/gui/sessions.go](internal/gui/sessions.go)
- [internal/gui/sessions_codex.go](internal/gui/sessions_codex.go)
- [internal/gui/sessions_codex_api_test.go](internal/gui/sessions_codex_api_test.go)
- [internal/gui/sessions_manage.go](internal/gui/sessions_manage.go)
- [internal/gui/terminal_apps_other.go](internal/gui/terminal_apps_other.go)
- [internal/gui/terminal_open.go](internal/gui/terminal_open.go)
- [internal/gui/terminal_open_test.go](internal/gui/terminal_open_test.go)
- [internal/gui/tests/checkbox-look.test.cjs](internal/gui/tests/checkbox-look.test.cjs)
- [internal/gui/tests/click-scroll.test.cjs](internal/gui/tests/click-scroll.test.cjs)
- [internal/gui/tests/readable-focus.test.cjs](internal/gui/tests/readable-focus.test.cjs)
- [internal/gui/tests/session-terminal.test.cjs](internal/gui/tests/session-terminal.test.cjs)
- [internal/gui/tests/sessions-codex-provider-pick.test.cjs](internal/gui/tests/sessions-codex-provider-pick.test.cjs)
- [internal/gui/tests/sessions-folder-list.test.cjs](internal/gui/tests/sessions-folder-list.test.cjs)
- [internal/gui/tests/sessions-folder-paging.test.cjs](internal/gui/tests/sessions-folder-paging.test.cjs)
- [internal/gui/tests/sessions-manage-paging.test.cjs](internal/gui/tests/sessions-manage-paging.test.cjs)
- [internal/gui/tests/sessions-row-narrow.test.cjs](internal/gui/tests/sessions-row-narrow.test.cjs)
- [internal/gui/tests/sessions-subagents.test.cjs](internal/gui/tests/sessions-subagents.test.cjs)
- [internal/gui/tests/sessions-talk-model.test.cjs](internal/gui/tests/sessions-talk-model.test.cjs)
- [internal/gui/tests/sessions-talk-sheet.test.cjs](internal/gui/tests/sessions-talk-sheet.test.cjs)
- [internal/gui/tests/sessions-talk.test.cjs](internal/gui/tests/sessions-talk.test.cjs)
- [internal/gui/tests/sessions-to-settings.test.cjs](internal/gui/tests/sessions-to-settings.test.cjs)
- [internal/gui/tests/sessions-toolbar.test.cjs](internal/gui/tests/sessions-toolbar.test.cjs)
- [internal/gui/tests/sessions-zcode-drafts.test.cjs](internal/gui/tests/sessions-zcode-drafts.test.cjs)
- [internal/gui/warm_gc_test.go](internal/gui/warm_gc_test.go)
- [internal/sessions/access.go](internal/sessions/access.go)
- [internal/sessions/agy.go](internal/sessions/agy.go)
- [internal/sessions/agy_test.go](internal/sessions/agy_test.go)
- [internal/sessions/antigravity_app.go](internal/sessions/antigravity_app.go)
- [internal/sessions/antigravity_app_test.go](internal/sessions/antigravity_app_test.go)
- [internal/sessions/call_cache.go](internal/sessions/call_cache.go)
- [internal/sessions/call_cache_load_test.go](internal/sessions/call_cache_load_test.go)
- [internal/sessions/calls.go](internal/sessions/calls.go)
- [internal/sessions/calls_agy.go](internal/sessions/calls_agy.go)
- [internal/sessions/calls_agy_times_test.go](internal/sessions/calls_agy_times_test.go)
- [internal/sessions/calls_droid.go](internal/sessions/calls_droid.go)
- [internal/sessions/calls_droid_test.go](internal/sessions/calls_droid_test.go)
- [internal/sessions/calls_test.go](internal/sessions/calls_test.go)
- [internal/sessions/cc_copies.go](internal/sessions/cc_copies.go)
- [internal/sessions/cc_copies_test.go](internal/sessions/cc_copies_test.go)
- [internal/sessions/cc_family_memo.go](internal/sessions/cc_family_memo.go)
- [internal/sessions/claude.go](internal/sessions/claude.go)
- [internal/sessions/codex.go](internal/sessions/codex.go)
- [internal/sessions/codex_identity_test.go](internal/sessions/codex_identity_test.go)
- [internal/sessions/external.go](internal/sessions/external.go)
- [internal/sessions/liveagent.go](internal/sessions/liveagent.go)
- [internal/sessions/liveagent_test.go](internal/sessions/liveagent_test.go)
- [internal/sessions/manage.go](internal/sessions/manage.go)
- [internal/sessions/raft.go](internal/sessions/raft.go)
- [internal/sessions/sessions.go](internal/sessions/sessions.go)
- [internal/sessions/skills_every_agent_test.go](internal/sessions/skills_every_agent_test.go)
- [internal/sessions/stats.go](internal/sessions/stats.go)
- [internal/sessions/stats_test.go](internal/sessions/stats_test.go)
- [internal/sessions/testdata/agy-sessions/brain/1fcab41f-d57c-4ef4-b4d3-6bcdb84853e5/.system_generated/logs/transcript_full.jsonl](internal/sessions/testdata/agy-sessions/brain/1fcab41f-d57c-4ef4-b4d3-6bcdb84853e5/.system_generated/logs/transcript_full.jsonl)
- [internal/sessions/testdata/agy-sessions/brain/2c228855-9d7d-4fba-b2a6-9c9af1d279f7/.system_generated/logs/transcript_full.jsonl](internal/sessions/testdata/agy-sessions/brain/2c228855-9d7d-4fba-b2a6-9c9af1d279f7/.system_generated/logs/transcript_full.jsonl)
- [internal/sessions/testdata/agy-sessions/brain/9c462bce-9709-47a1-9655-4ddd39f54270/.system_generated/logs/transcript_full.jsonl](internal/sessions/testdata/agy-sessions/brain/9c462bce-9709-47a1-9655-4ddd39f54270/.system_generated/logs/transcript_full.jsonl)
- [internal/sessions/testdata/agy-sessions/conversation_summaries.db](internal/sessions/testdata/agy-sessions/conversation_summaries.db)
- [internal/sessions/testdata/agy-times/steps.tsv](internal/sessions/testdata/agy-times/steps.tsv)
- [internal/sessions/testdata/agy-times/transcript_full.jsonl](internal/sessions/testdata/agy-times/transcript_full.jsonl)
- [internal/sessions/transcript.go](internal/sessions/transcript.go)
- [internal/sessions/wsl_antigravity_test.go](internal/sessions/wsl_antigravity_test.go)
- [internal/sessions/zcode_gateway_keys_test.go](internal/sessions/zcode_gateway_keys_test.go)
- [internal/usage/direct_test.go](internal/usage/direct_test.go)
- [internal/usage/request_day_test.go](internal/usage/request_day_test.go)

</details>



## Purpose and Scope

The `internal/sessions` package and its companion GUI bindings (`internal/gui/sessions.go`) provide read-only inspection, token accounting, cost rollup, and management of native coding agent session files and transcripts. Rather than routing live traffic, Magpie's session subsystem directly reads local state stores from supported agents—such as Claude Code's `.jsonl` project logs, Codex rollups, Pi, Droid, Cursor, WorkBuddy, Qoder, Omp, Dsh, and Alma chat stores—to compute token consumption, effective financial cost, activity timelines, and terminal resume commands [internal/sessions/sessions.go:1-12]().

Sources: 
- [internal/sessions/sessions.go:1-12]()
- [internal/gui/sessions.go:1-26]()

---

## Architecture & Agent Transcript Readers

Magpie processes high-volume session logs (often hundreds of megabytes) using incremental file scanning and persistent parsing caches stored within the user's Magpie configuration directory [internal/sessions/sessions.go:9-11](). 

The core data structures include `Tokens` (tracking input, output, cache read, cache write, and 1-hour cache writes) [internal/sessions/sessions.go:46-54](), `Model` usage share [internal/sessions/sessions.go:92-97](), and the primary `Session` aggregate [internal/sessions/sessions.go:118-161]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A1["ClaudeCodeSessionFiles"]
      A2["CodexRolloutFiles"]
      A3["OtherAgentChatStores"]
    end

    subgraph "CodeEntitySpace"
      B1["internal/sessions.Session"]
      B2["internal/sessions.Tokens"]
      B3["internal/sessions.callFile"]
      B4["internal/sessions.claudeUsageState"]
      B5["internal/sessions.cxRun"]
    end

    A1 --> B4
    A2 --> B5
    B4 --> B3
    B5 --> B3
    B3 --> B1
    B1 --> B2
```
*Diagram 1: Bridging agent log files to internal session structures.*

Sources:
- [internal/sessions/sessions.go:1-161]()

---

## Call Shards, Caching & Incremental Parsing

Detailed request execution shards (`Call`) are parsed separately from top-level session summaries using append-only checksummed frames governed by `callCacheVersion` (currently `calls-v15`) [internal/sessions/call_cache.go:1-46](). 

`Calls(since time.Time)` scans modified session files, retaining parsed data structures in a memory cache (`callCache`) backed by compressed GOB shards on disk (`callCachePath`) [internal/sessions/call_cache.go:57-203](). Agents whose log formats require whole-file passes rather than streaming line reads are handled via dedicated parsers [internal/sessions/calls.go:71-111]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      NL1["RawAgentLogLines"]
      NL2["SessionProjectJSONL"]
    end

    subgraph "CodeEntitySpace"
      C1["internal/sessions.Calls"]
      C2["internal/sessions.callCache"]
      C3["internal/sessions.callFile"]
      C4["internal/sessions.pruneCalls"]
    end

    NL1 --> C1
    NL2 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
```
*Diagram 2: Incremental call shard parsing and caching data flow bridging raw logs to code structures.*

Sources:
- [internal/sessions/call_cache.go:1-207]()
- [internal/sessions/calls.go:1-160]()

---

## Gateway Session Aggregation & Routing Projections

The Sessions API combines file-backed native sessions with a read-only projection of gateway usage records [docs/subsystems/gateway-sessions.md:1-5](). A gateway session identity is formed by `AgentOf(record.Agent) + record.Session` [docs/subsystems/gateway-sessions.md:1-5](). When the same identity appears in a native session, the native session takes precedence [docs/subsystems/gateway-sessions.md:45-46]().

Furthermore, Claude Desktop gateway rows are enhanced via `DesktopTitles` (`internal/sessions/desktop_titles.go`), which reads local session metadata files from desktop data directories (`DesktopDataDirs`) to resolve human-readable titles even in the absence of a CLI transcript [docs/subsystems/gateway-sessions.md:34-42]().

Sources:
- [docs/subsystems/gateway-sessions.md:1-89]()

---

## Cost Accounting, Rollups & Stats

The stats subsystem aggregates session metrics across arbitrary time ranges via `StatsFor(days int)` [internal/sessions/stats.go:19-42](). It builds daily buckets (`Day`) containing folder-level, agent-level, and model-level `Usage` and `Active` execution durations [internal/sessions/stats.go:160-186]().

| Struct / Type | Key Fields | Purpose |
| :--- | :--- | :--- |
| `Stats` | `From`, `To`, `Days`, `Sessions`, `Keys` | Container for range-bound telemetry and summary aggregates [internal/sessions/stats.go:19-33](). |
| `Summary` | `Key`, `Agent`, `ID`, `Cwd`, `Tokens`, `Cost`, `Models` | Per-session financial and token rollup [internal/sessions/stats.go:85-113](). |
| `Day` | `Date`, `Usage`, `Active` | Fine-grained daily breakdown for UI filtering and trends [internal/sessions/stats.go:160-164](). |

Sources:
- [internal/sessions/stats.go:1-187]()

---

## Session Management, Trash & Codex Provider Migration

Session lifecycle management is handled in `manage.go`. Sessions can be listed via `ListAgent(agent string)` [internal/sessions/manage.go:157-165]() and safely soft-deleted [internal/sessions/manage.go:18-22](). 

Deleted files are moved to Magpie's dedicated trash directory with a manifest, enabling full restoration [internal/sessions/manage.go:18-22](). Active sessions (modified within `ActiveWindow`) return `ErrActive` to prevent interference with running agent subprocesses [internal/sessions/manage.go:111-117](). Additionally, Codex session providers can be migrated across state databases using `MoveCodexProvider` without corrupting message history or thread archives [internal/sessions/codex_provider.go:33-41]().

Sources:
- [internal/sessions/manage.go:1-181]()
- [internal/sessions/codex_provider.go:1-136]()

---

## GUI Integration & API Endpoints

The Wails backend exposes sessions via REST endpoints mounted in `internal/gui/sessions.go` [internal/gui/sessions.go:113-176]() and related modules [internal/gui/sessions_manage.go:1-211](). 

| HTTP Route | Method | Description |
| :--- | :--- | :--- |
| `/api/sessions` | `GET` | Lists recent agent sessions with metadata, paths, and active terminal flags [internal/gui/sessions.go:115-161](). |
| `/api/sessions/stats` | `GET` | Retrieves aggregate token/activity stats by day and agent [internal/gui/sessions.go:1-50](). |
| `/api/sessions/overview` | `GET` | Summarizes range-bound metrics filtered by agent, model, or working directory [internal/gui/sessions.go:1-50](). |
| `/api/sessions/manage` | `GET` | Retrieves agent counts, native session maps, and session management state [internal/gui/sessions.go:120-130](). |

Sources:
- [internal/gui/sessions.go:1-176]()
- [internal/sessions/manage.go:120-130]()

---

# Page: OpenTelemetry Export

# OpenTelemetry Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/filememo/watch.go](internal/filememo/watch.go)
- [internal/filememo/watch_test.go](internal/filememo/watch_test.go)
- [internal/gui/builtins.go](internal/gui/builtins.go)
- [internal/gui/builtins_test.go](internal/gui/builtins_test.go)
- [internal/gui/sessions_codex_test.go](internal/gui/sessions_codex_test.go)
- [internal/gui/tests/builtins.test.cjs](internal/gui/tests/builtins.test.cjs)
- [internal/gui/usage.go](internal/gui/usage.go)
- [internal/middleware/points.go](internal/middleware/points.go)
- [internal/middleware/points_queue_test.go](internal/middleware/points_queue_test.go)
- [internal/otlp/otel.go](internal/otlp/otel.go)
- [internal/otlp/otel_proxy_test.go](internal/otlp/otel_proxy_test.go)
- [internal/otlp/otel_sessions.go](internal/otlp/otel_sessions.go)
- [internal/pluginrt/config.go](internal/pluginrt/config.go)
- [internal/pluginrt/config_test.go](internal/pluginrt/config_test.go)
- [internal/pluginrt/pluginrt.go](internal/pluginrt/pluginrt.go)
- [internal/provider/kiro_main_test.go](internal/provider/kiro_main_test.go)
- [internal/redact/zhdict.txt](internal/redact/zhdict.txt)
- [internal/testenv/offline.go](internal/testenv/offline.go)
- [internal/testenv/offline_test.go](internal/testenv/offline_test.go)
- [internal/usage/agy_match_test.go](internal/usage/agy_match_test.go)
- [internal/usage/block_price.go](internal/usage/block_price.go)
- [internal/usage/block_price_test.go](internal/usage/block_price_test.go)
- [internal/usage/codex_actors.go](internal/usage/codex_actors.go)
- [internal/usage/codex_actors_test.go](internal/usage/codex_actors_test.go)
- [internal/usage/codex_effort_shared_test.go](internal/usage/codex_effort_shared_test.go)
- [internal/usage/codex_fold_ids_test.go](internal/usage/codex_fold_ids_test.go)
- [internal/usage/codex_identity.go](internal/usage/codex_identity.go)
- [internal/usage/codex_identity_test.go](internal/usage/codex_identity_test.go)
- [internal/usage/codex_pairs_ids_test.go](internal/usage/codex_pairs_ids_test.go)
- [internal/usage/ledger.go](internal/usage/ledger.go)
- [internal/usage/ledger_test.go](internal/usage/ledger_test.go)
- [internal/usage/main_test.go](internal/usage/main_test.go)
- [internal/usage/match_chunks.go](internal/usage/match_chunks.go)
- [internal/usage/match_chunks_test.go](internal/usage/match_chunks_test.go)
- [internal/usage/pack_archive_test.go](internal/usage/pack_archive_test.go)
- [internal/usage/pair_bench_test.go](internal/usage/pair_bench_test.go)
- [internal/usage/pair_scratch_test.go](internal/usage/pair_scratch_test.go)
- [internal/usage/refset.go](internal/usage/refset.go)
- [internal/usage/refset_test.go](internal/usage/refset_test.go)
- [internal/usage/request_build_share.go](internal/usage/request_build_share.go)
- [internal/usage/request_build_share_test.go](internal/usage/request_build_share_test.go)
- [internal/usage/request_page.go](internal/usage/request_page.go)
- [internal/usage/request_page_test.go](internal/usage/request_page_test.go)
- [internal/usage/request_snapshot.go](internal/usage/request_snapshot.go)
- [internal/usage/row_shape_test.go](internal/usage/row_shape_test.go)
- [internal/usage/usage.go](internal/usage/usage.go)
- [internal/usage/usage_test.go](internal/usage/usage_test.go)
- [plugins/all/all.go](plugins/all/all.go)
- [plugins/groups/groups.go](plugins/groups/groups.go)
- [plugins/warmups/warmups.go](plugins/warmups/warmups.go)

</details>



Magpie provides a built-in OpenTelemetry (OTel) export subsystem that pushes gateway request traces, model generation spans, metrics, and local AI coding agent session transcripts to OTLP-compatible collectors (such as Langfuse or standard metrics/tracing backends). 

This page details the architecture, request instrumentation, local agent session tailing, identity wiring, attribute privacy filtering, and serialization mechanics implemented across `internal/usage/`, `internal/gateway/`, `internal/otlp/`, and `internal/settings/`.

Sources: `[internal/gateway/otel_test.go:34-42]`, `[internal/otlp/otel_resource.go:1-64]`, `[internal/otlp/otel_wire.go:34-62]`

---

## 1. Settings & Configuration Plane

The OpenTelemetry subsystem is controlled via user settings and environment variables. The configuration structure `settings.OTel` defines the endpoint, headers, metric collection flags, session observation toggles, and body capture strictness. Resource attributes can be customized via standard environment variables such as `OTEL_RESOURCE_ATTRIBUTES` and `OTEL_SERVICE_NAME` `[internal/otlp/otel_resource.go:34-34]()`.

```
+-----------------------------------+
|          settings.OTel            |
+-----------------------------------+
| Enabled           (bool)          |
| Endpoint          (string)        |
| Headers           (map[string]str)|
| Metrics           (bool)          |
| Sessions          (bool)          |
| Bodies            (bool)          |
| BodiesWhole       (bool)          |
+-----------------------------------+
```

* **Environment Overrides**: Settings can be initialized or overridden via environment variables like `MAGPIE_OTEL_ENABLED`, `MAGPIE_OTEL_ENDPOINT`, `MAGPIE_OTEL_HEADERS`, `MAGPIE_OTEL_METRICS`, `MAGPIE_OTEL_SESSIONS`, and `MAGPIE_OTEL_BODIES` `[internal/gateway/otel_test.go:90-94]`.
* **Resource Parsing & Validation**: `parseResourceAttributes` reads percent-encoded key-value pairs from `OTEL_RESOURCE_ATTRIBUTES`, ensuring invalid escapes or missing tokens are safely logged once without leaking private host details `[internal/otlp/otel_resource.go:42-45]`, `[internal/otlp/otel_resource.go:70-93]`, `[internal/otlp/otel_resource_test.go:129-150]()`.
* **Privacy by Default**: Body capture is strictly opt-in. When enabled, fields are scrubbed for API keys and secrets via redaction wrappers before export `[internal/otlp/otel_wire.go:28-33]`.

Diagram: Resource Attribute Resolution Pipeline
```mermaid
graph TD
    EnvAttrs["OS.Getenv(\"OTEL_RESOURCE_ATTRIBUTES\")"] --> Parse["parseResourceAttributes() internal/otlp/otel_resource.go"]
    EnvService["OS.Getenv(\"OTEL_SERVICE_NAME\")"] --> Override["otelResourceAttributes() internal/otlp/otel_resource.go"]
    Parse --> Override
    Override --> FinalAttrs["Exportable Resource Attributes"]

    subgraph CodeSpace ["Code Entity Space"]
    Parse
    Override
    end
```
Sources: `[internal/otlp/otel_resource.go:33-106]`, `[internal/otlp/otel_resource_test.go:20-150]`, `[internal/gateway/otel_test.go:90-94]`

---

## 2. Gateway Request Telemetry & Tracing

When an incoming HTTP request hits the local gateway, proxy observation points watch the request lifecycle and generate structured records via `observeRequest` `[internal/gateway/observe.go:27-47]()`. 

### Request Lifecycle and Observation Points
* **Request Observation**: `observeRequest` inspects the request header, agent type via `callerOf(r)`, and native session IDs to register active watches `[internal/gateway/observe.go:32-47]()`.
* **Attempt Spans**: As routing candidates are evaluated, `observed.attempt` records individual try metrics including input/output token counts, TTFT (Time to First Token), and error status types `[internal/gateway/observe.go:80-118]()`.
* **Body Spooling**: When full or partial body capture is requested, `observed.attempt` handles capturing, truncation limits, and body forwarding safely `[internal/gateway/observe.go:90-114]()`.

Diagram: Gateway Request Lifecycle Integration
```mermaid
graph TD
    Client["ClientRequest"] -->|HTTP POST| Observe["observeRequest() internal/gateway/observe.go"]
    Observe -->|usage.Request| WatchBegin["ob.Begin() internal/gateway/observe.go"]
    WatchBegin --> RouteEval["Routing and Candidate Evaluation"]
    RouteEval -->|Attempt| AttemptSpan["observed.attempt() internal/gateway/observe.go"]
    AttemptSpan -->|usage.Record| Export["usage.Append() internal/usage/otel.go"]

    subgraph CodeSpace ["Code Entity Space"]
    Observe
    WatchBegin
    AttemptSpan
    Export
    end
```
Sources: `[internal/gateway/observe.go:1-119]`, `[internal/gateway/otel_test.go:33-42]`

---

## 3. Agent Session Tracing & Identity Wiring

Magpie tails local files generated by AI coding agents (such as Claude Code, Codex, Pi, OpenCode, and Gemini CLI) to export agent sessions that bypass the local proxy `[internal/gateway/otel_test.go:60-81]()`.

### Deduplication and Loopback Protection
* **Session Deduplication**: To prevent duplicate spans when an agent talks directly through the local gateway *and* writes to its local session ledger, `TestOTelSessionDedupOnlyUnkeyedLoopback` validates that unkeyed loopback requests matching observed agent session transcripts are correctly suppressed `[internal/gateway/otel_test.go:60-166]()`.
* **Gateway Key Attribution**: `gatewayKeyAttr` injects the name given by the user to a gateway key (`magpie.gateway_key.name`), hiding raw secrets or internal key IDs from outbound exports `[internal/otlp/otel_wire.go:54-62]()`.
* **Codex Identity Wiring**: Session roles, parent-subagent structures, and actor attribution are resolved via `codexIdentityRow` and `codexActor` to associate spans with specific execution hierarchies `[internal/usage/codex_identity.go:16-43]()`.

Diagram: Agent Session Tracking and Deduplication
```mermaid
graph TD
    AgentFiles["Local Agent Logs"] -->|Poll Sessions| Watcher["watchSessions() internal/otlp/otel_sessions.go"]
    Watcher -->|offerSession| ExporterQueue["otelExporter internal/usage/otel.go"]
    
    GatewayReq["Gateway Request Loopback"] --> Dedup{"sessionObserved?"}
    Dedup -->|Yes Already Tailed| Drop["Suppress Gateway Duplicate"]
    Dedup -->|No Remote or Keyed| Export["Export to ExporterQueue"]

    subgraph CodeSpace ["Code Entity Space"]
    Watcher
    ExporterQueue
    Dedup
    Export
    end
```
Sources: `[internal/gateway/otel_test.go:60-166]`, `[internal/otlp/otel_wire.go:54-62]`, `[internal/usage/codex_identity.go:16-43]`

---

## 4. OTLP Exporter Pipeline & Serialization

Collected records and session spans are serialized into standard OTLP JSON structures via `otelExporter` `[internal/otlp/otel_wire.go:64-185]()`.

### Serialization Mechanics & Privacy Allowlist
* **Attribute Scrubbing Allowlist**: `otelAttributes` enforces that only allowed keys (`gen_ai.operation.name`, `gen_ai.provider.name`, `gen_ai.request.model`, `magpie.agent`, etc.) leave the machine. Prompts, raw errors, account names, and session titles are systematically excluded `[internal/otlp/otel_wire.go:34-52]()`.
* **Trace and Span Formatting**: `otelExporter.traces` generates valid 16-byte hex `traceId` and 8-byte hex `spanId` strings, mapping statuses and token usage histograms for OTLP collectors `[internal/otlp/otel_wire.go:80-134]()`.
* **Batching and Transport**: Metrics and traces are structured in resource/scope envelopes (`otelEnvelope`) and flushed asynchronously to configured OTLP endpoints `[internal/otlp/otel_wire.go:64-70]`, `[internal/otlp/otel_test.go:37-178]()`.

Sources: `[internal/otlp/otel_wire.go:1-344]`, `[internal/otlp/otel_test.go:37-178]`

---

# Page: Privacy, Redaction & Masking

# Privacy, Redaction & Masking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gateway/keepalive_masked_test.go](internal/gateway/keepalive_masked_test.go)
- [internal/gateway/masked_ping_split_test.go](internal/gateway/masked_ping_split_test.go)
- [internal/gateway/redact.go](internal/gateway/redact.go)
- [internal/gateway/redact_heldback_test.go](internal/gateway/redact_heldback_test.go)
- [internal/gateway/redact_roundtrip_test.go](internal/gateway/redact_roundtrip_test.go)
- [internal/redact/argstail_test.go](internal/redact/argstail_test.go)
- [internal/redact/dateword.go](internal/redact/dateword.go)
- [internal/redact/escape_test.go](internal/redact/escape_test.go)
- [internal/redact/eval_cases_test.go](internal/redact/eval_cases_test.go)
- [internal/redact/eval_test.go](internal/redact/eval_test.go)
- [internal/redact/export_test.go](internal/redact/export_test.go)
- [internal/redact/fieldvalue.go](internal/redact/fieldvalue.go)
- [internal/redact/fieldvalue_test.go](internal/redact/fieldvalue_test.go)
- [internal/redact/hexliteral_test.go](internal/redact/hexliteral_test.go)
- [internal/redact/identname_test.go](internal/redact/identname_test.go)
- [internal/redact/json.go](internal/redact/json.go)
- [internal/redact/keepalive_held_test.go](internal/redact/keepalive_held_test.go)
- [internal/redact/known.go](internal/redact/known.go)
- [internal/redact/model.go](internal/redact/model.go)
- [internal/redact/model_test.go](internal/redact/model_test.go)
- [internal/redact/modelfits_test.go](internal/redact/modelfits_test.go)
- [internal/redact/more.go](internal/redact/more.go)
- [internal/redact/nextfield_test.go](internal/redact/nextfield_test.go)
- [internal/redact/package_known_test.go](internal/redact/package_known_test.go)
- [internal/redact/package_names_test.go](internal/redact/package_names_test.go)
- [internal/redact/publicid_test.go](internal/redact/publicid_test.go)
- [internal/redact/redact.go](internal/redact/redact.go)
- [internal/redact/redact_test.go](internal/redact/redact_test.go)
- [internal/redact/restore_reporter_test.go](internal/redact/restore_reporter_test.go)
- [internal/redact/restore_test.go](internal/redact/restore_test.go)
- [internal/redact/rules_test.go](internal/redact/rules_test.go)
- [internal/redact/scrub.go](internal/redact/scrub.go)
- [internal/redact/scrub_memo_test.go](internal/redact/scrub_memo_test.go)
- [internal/redact/testdata/eval-astrlink.json](internal/redact/testdata/eval-astrlink.json)
- [internal/redact/testdata/eval-model.json](internal/redact/testdata/eval-model.json)
- [internal/redact/thingname.go](internal/redact/thingname.go)
- [internal/redact/thingname_test.go](internal/redact/thingname_test.go)
- [internal/redact/token_count_test.go](internal/redact/token_count_test.go)
- [internal/redact/writer.go](internal/redact/writer.go)
- [internal/redact/zhname.go](internal/redact/zhname.go)
- [internal/redact/zhname_test.go](internal/redact/zhname_test.go)
- [internal/redact/zhword_known_test.go](internal/redact/zhword_known_test.go)

</details>



## Purpose & Scope
Magpie’s privacy plane intercepts outbound AI requests and inbound responses to keep sensitive information—such as API keys, private tokens, passwords, and personal data (PII)—securely on the local machine [internal/redact/redact.go:1-6](). Rather than sending raw text to model vendors, Magpie substitutes sensitive spans with consistent deterministic placeholders (e.g., `{{SECRET_k3v9x2mq}}`) and restores them on the return stream [internal/redact/redact.go:8-16](). 

This page provides a high-level architectural overview of Magpie's privacy subsystems. Detailed implementation specifics are covered in the following child pages:
- [Redaction Engine](#9.1) — internal/redact rule models, JSON-aware rewriting, known words, and streaming rewrites [internal/redact/redact.go:1-17]().
- [PII Detection & Native Privacy Filter](#9.2) — internal/pii token finding, AstrLink Guard BERT/CoreML models, and the `pf-serve` C++ binary [internal/redact/model.go:11-30]().
- [Masking Records & UI](#9.3) — internal/maskrec store, gateway routing integration, and frontend UI views [internal/gateway/redact.go:15-19]().

Sources: [internal/redact/redact.go:1-17](), [internal/gateway/redact.go:15-29]()

---

## 1. Redaction Engine
The redaction engine (`internal/redact`) processes request bodies, headers, and tool arguments before they are transmitted to any upstream AI provider. It relies on a combination of regular expression rule sets, structural JSON inspection, and known-value tracking to ensure placeholders remain consistent across multi-turn conversations.

Key responsibilities managed by the redaction engine include:
- **Rule-Based Scrubbing**: Identifying secrets (`PRIVATE_KEY`, `API_KEY`) and personal identifiers using regex patterns and token boundaries [internal/redact/redact.go:123-162]().
- **JSON-Aware Rewriting**: Respecting vendor schemas, tool argument definitions, and sealed cryptographic signatures (`signature`, `encrypted_content`, `tool_use_id`) to prevent schema validation failures (HTTP 400s) [internal/redact/json.go:19-51]().
- **Deterministic Placeholders**: Maintaining keyed HMAC-derived placeholder hashes so that identical inputs map to identical placeholders throughout a session [internal/redact/redact.go:8-13]().
- **Known-Value Caching**: Remembering previously scrubbed tokens via `addKnown` and `knownSpans` so that un-patterned words referenced by a model are consistently masked [internal/redact/known.go:53-74]().
- **Heuristic Chinese Name Recognition**: Combining surname catalogs (`zhSurnames`) and grammatical contextual rules (`zhWordNotName`) to detect names in free-form Chinese text [internal/redact/zhname.go:19-131]().

For deep technical details, see [Redaction Engine](#9.1).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural_Language_Space"]
        A["RawOutboundPrompt: \"Deploying key sk-ant-api03-xyz... for Alice\""]
    end

    subgraph Code_Entity_Space ["Code_Entity_Space"]
        B["redact.Mask()"] --> C["redact.scan()"]
        C --> D["redact.knownSpans()"]
        D --> E["redact.Replace()"]
    end

    subgraph Protected_Payload_Space ["Protected_Payload_Space"]
        F["ScrubbedPayload: \"Deploying key {{SECRET_a8f1b2c3}} for {{PERSON_9e8d7c6b}}\""]
    end

    A --> B
    E --> F

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Figure 1: Transformation flow from natural language to protected payload via redaction code entities.*

Sources: [internal/redact/redact.go:1-88](), [internal/redact/json.go:19-75](), [internal/redact/known.go:52-74](), [internal/redact/zhname.go:19-27]()

---

## 2. PII Detection Models & Native Privacy Filter
Beyond static regex rules, Magpie incorporates local machine learning models (`internal/pii`) to detect unstructured Personal Identifiable Information (PII) such as unlabelled names, unstructured addresses, and passwords without key prefixes [internal/redact/model.go:11-15](). 

The architecture supports model backends including AstrLink Guard and the Privacy Filter C++ binary (`pf-serve`), which work in tandem with text chunking strategies, bounded timeouts, and LRU caching handled by model wrappers [internal/redact/model.go:26-30]().

For deep technical details, see [PII Detection & Native Privacy Filter](#9.2).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural_Language_Space"]
        T["TextChunk: \"Contact user John Doe at 555-0199\""]
    end

    subgraph Code_Entity_Space ["Code_Entity_Space"]
        T --> F["redact.Model"]
        F --> B{"BackendSelector"}
        B -->|AstrLinkGuard| G["guard.Load()"]
        B -->|PrivacyFilter| S["pf-serve binary"]
        G --> Res["[]redact.Found Spans"]
        S --> Res
    end

    subgraph Redaction_Integration ["Redaction_Integration"]
        Res --> M["redact.modelSpans()"]
    end

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Figure 2: PII detection engine mapping text chunks to model inference backends.*

Sources: [internal/redact/model.go:11-50]()

---

## 3. Masking Records & User Interface
Magpie logs and tracks redaction operations to provide audit visibility and runtime configuration settings. The gateway integrates these components to manage user interactions, live statistics, and diagnostic traces via `gateway.redacted` and related handlers [internal/gateway/redact.go:21-38]().

Key user-facing and storage subsystems include:
- **Masking Store (`internal/maskrec`)**: Persists audit trails and records of masked entities for session auditing [internal/gateway/redact.go:19-119]().
- **Gateway Masking Handlers (`gateway/masked.go`)**: Manages the lifecycle of request/response interception middleware points [internal/gateway/redact.go:32-60]().
- **Redaction Plugin Page & UI (`plugins/redact`)**: Exposes interactive components and configuration panels allowing users to fine-tune active rules, adjust model sensitivity sliders, and view masked replacement mappings.

For deep technical details, see [Masking Records & UI](#9.3).

Sources: [internal/gateway/redact.go:15-119]()

---

# Page: Redaction Engine

# Redaction Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gateway/keepalive_masked_test.go](internal/gateway/keepalive_masked_test.go)
- [internal/gateway/masked_ping_split_test.go](internal/gateway/masked_ping_split_test.go)
- [internal/gateway/redact.go](internal/gateway/redact.go)
- [internal/gateway/redact_heldback_test.go](internal/gateway/redact_heldback_test.go)
- [internal/gateway/redact_kinds_test.go](internal/gateway/redact_kinds_test.go)
- [internal/gateway/redact_roundtrip_test.go](internal/gateway/redact_roundtrip_test.go)
- [internal/redact/argstail_test.go](internal/redact/argstail_test.go)
- [internal/redact/dateword.go](internal/redact/dateword.go)
- [internal/redact/escape_test.go](internal/redact/escape_test.go)
- [internal/redact/eval_cases_test.go](internal/redact/eval_cases_test.go)
- [internal/redact/eval_test.go](internal/redact/eval_test.go)
- [internal/redact/export_test.go](internal/redact/export_test.go)
- [internal/redact/fieldvalue.go](internal/redact/fieldvalue.go)
- [internal/redact/fieldvalue_test.go](internal/redact/fieldvalue_test.go)
- [internal/redact/hexliteral_test.go](internal/redact/hexliteral_test.go)
- [internal/redact/identname_test.go](internal/redact/identname_test.go)
- [internal/redact/json.go](internal/redact/json.go)
- [internal/redact/keepalive_held_test.go](internal/redact/keepalive_held_test.go)
- [internal/redact/known.go](internal/redact/known.go)
- [internal/redact/model.go](internal/redact/model.go)
- [internal/redact/model_test.go](internal/redact/model_test.go)
- [internal/redact/modelfits_test.go](internal/redact/modelfits_test.go)
- [internal/redact/more.go](internal/redact/more.go)
- [internal/redact/more_test.go](internal/redact/more_test.go)
- [internal/redact/nextfield_test.go](internal/redact/nextfield_test.go)
- [internal/redact/package_known_test.go](internal/redact/package_known_test.go)
- [internal/redact/package_names_test.go](internal/redact/package_names_test.go)
- [internal/redact/publicid_test.go](internal/redact/publicid_test.go)
- [internal/redact/redact.go](internal/redact/redact.go)
- [internal/redact/redact_test.go](internal/redact/redact_test.go)
- [internal/redact/restore_reporter_test.go](internal/redact/restore_reporter_test.go)
- [internal/redact/restore_test.go](internal/redact/restore_test.go)
- [internal/redact/rules_test.go](internal/redact/rules_test.go)
- [internal/redact/scrub.go](internal/redact/scrub.go)
- [internal/redact/scrub_memo_test.go](internal/redact/scrub_memo_test.go)
- [internal/redact/shape.go](internal/redact/shape.go)
- [internal/redact/shape_test.go](internal/redact/shape_test.go)
- [internal/redact/standin_case_test.go](internal/redact/standin_case_test.go)
- [internal/redact/standin_ip_test.go](internal/redact/standin_ip_test.go)
- [internal/redact/testdata/eval-astrlink.json](internal/redact/testdata/eval-astrlink.json)
- [internal/redact/testdata/eval-model.json](internal/redact/testdata/eval-model.json)
- [internal/redact/thingname.go](internal/redact/thingname.go)
- [internal/redact/thingname_test.go](internal/redact/thingname_test.go)
- [internal/redact/token_count_test.go](internal/redact/token_count_test.go)
- [internal/redact/writer.go](internal/redact/writer.go)
- [internal/redact/zhname.go](internal/redact/zhname.go)
- [internal/redact/zhname_test.go](internal/redact/zhname_test.go)
- [internal/redact/zhword_known_test.go](internal/redact/zhword_known_test.go)
- [site/public/docs/ja/masking.html](site/public/docs/ja/masking.html)
- [site/public/docs/masking.html](site/public/docs/masking.html)
- [site/public/docs/zh/masking.html](site/public/docs/zh/masking.html)

</details>



## Purpose and Scope

The Redaction Engine (`internal/redact`) is magpie's privacy and security subsystem [internal/redact/redact.go:1-17](). It intercepts outbound prompts and JSON payloads in the local HTTP gateway, stripping secrets (API keys, private keys, bearer tokens) and personal data (emails, phone numbers, IDs, bank cards, names) before they reach third-party AI vendors [internal/redact/redact.go:1-17](). It replaces sensitive spans with consistent, keyed-hash placeholders (e.g., `{{SECRET_k3v9x2mq}}`) [internal/redact/redact.go:8-14](). On the return path, a streaming-aware writer (`internal/redact/writer.go`) dynamically restores the original raw values so that coding agents and users see unmasked outputs while vendors never inspect the real data [internal/redact/redact.go:1-6]().

---

## 1. Rule Model and Options

The core configuration for masking behavior is governed by the `Options` struct, which controls categories of secrets, personal data, custom user words, regex rules, and local inference hooks [internal/redact/redact.go:38-88]().

```go
type Options struct {
	Secrets  bool     // API keys, private keys, tokens, passwords
	Personal bool     // emails, phone numbers, ID and bank card numbers
	Words    []string // the user's own: names, codenames, hosts
	// ...
}
```

Rules are declared as `rule` instances featuring regular expression matchers, boundary constraints, string markers, and validation callbacks [internal/redact/redact.go:112-143]().

### Diagram: Rule Processing Architecture
```mermaid
graph TD
    A["IncomingText"] --> B["internal/redact.MaskJSON"]
    B --> C["internal/redact.Options.covers"]
    C --> D["internal/redact.rule.re Matcher"]
    D --> E["BoundaryCheck (tokenCh)"]
    E --> F["Validation Callback (ok / fix)"]
    F --> G["Placeholder Generation"]

    subgraph "Code Entity Space"
    B["internal/redact/redact.go:MaskJSON"]
    C["internal/redact/redact.go:covers"]
    D["internal/redact/redact.go:rule"]
    E["internal/redact/redact.go:bound"]
    F["internal/redact/redact.go:ok"]
    end
```

Sources: `[internal/redact/redact.go:38-158]()`, `[internal/gateway/redact.go:23-67]()`

---

## 2. JSON-Aware Rewriting and Structural Protection

When evaluating JSON payloads, the redaction engine inspects tree hierarchies to prevent corrupting protocol structure, tool call arguments, identifiers, or compiler/grammar definitions (`definitions`) [internal/redact/json.go:37-51](). 

The `kept` map and `keepIn()` function explicitly whitelist keys that must never be masked—such as `signature`, `model`, `id`, `tool_use_id`, `call_id`, `mime_type`, and vendor-assigned identifiers—preventing parser rejections (e.g., HTTP 400 errors from invalid JSON schemas or malformed Larks grammars) [internal/redact/json.go:19-51]().

### Diagram: JSON Tree Scanning & Whitelisting
```mermaid
graph TD
    A["JSONBody"] --> B["internal/redact.scan"]
    B --> C["Extract signatures, args, defs"]
    C --> D["internal/redact.keepIn"]
    D -->|Is Kept Key / ID / Schema Definition| E["Bypass Masking"]
    D -->|Is Free Text / Prompt Content| F["Apply Rule / Model Redaction"]

    subgraph "Code Entity Space"
    B["internal/redact/json.go:scan"]
    C["internal/redact/json.go:definitions"]
    D["internal/redact/json.go:keepIn"]
    end
```

Sources: `[internal/redact/json.go:19-146]()`

---

## 3. Known Words & In-Memory Persistence

To preserve conversation consistency across multi-turn agent interactions, magpie caches active placeholders in memory (`values` map, guarded by `sync.RWMutex`) [internal/redact/known.go:33-43](). 

- **Bloom-Filter Optimization**: Short n-gram bit arrays (`knownBits`) allow the engine to quickly skip text segments without performing full map lookups [internal/redact/known.go:38-48]().
- **MinKnown Threshold**: Values shorter than `minKnown` (8 bytes) are ignored to prevent ordinary words from generating false positives [internal/redact/known.go:25-30]().
- **Determinism**: The same sensitive value always maps to the exact same placeholder token throughout the process lifecycle [internal/redact/redact.go:8-13]().

Sources: `[internal/redact/known.go:12-86]()`, `[internal/redact/known.go:183-213]()`

---

## 4. Chinese Name Heuristics & Local Model Integration

Local inference engines (such as BERT or CoreML models via `internal/pii`) detect unformatted personal entities like names and addresses [internal/redact/model.go:11-15](). The engine applies rigorous heuristics via `internal/redact/zhname.go` to filter out ordinary Chinese compound words, technical jargon, colors, and nouns (e.g., 文案, 边界, 高度, 毛利) that happen to start with valid single-character surnames (`zhSurnames`, `zhWords`) [internal/redact/zhname.go:19-120]().

Names are confirmed only when preceded by valid roles (`zhRoles`) or followed by titles (`zhTitles`), avoiding false positives on common code terms or technical prompts [internal/redact/zhname.go:126-140]().

Sources: `[internal/redact/model.go:11-101]()`, `[internal/redact/zhname.go:19-140]()`

---

## 5. Shape Substitution & Placeholder Lifecycle

When `Options.Shape` is enabled, the engine substitutes sensitive parameters with synthetically generated stand-in tokens that mimic the exact structural format (shape) of the original secret rather than utilizing standard placeholders (`{{SECRET_...}}`) [internal/redact/redact.go:67-69](). This accommodates strict vendor schema validation rules expecting specific token prefixes or lengths.

Sources: `[internal/redact/redact.go:67-69]()`, `[internal/redact/known.go:87-97]()`

---

## 6. Streaming Writer & Response Restoration

Responses returning from vendors containing placeholders are processed by `internal/redact/writer.go` (tested via `TestWriterStream` in `internal/redact/redact_test.go`) [internal/redact/redact_test.go:99-157](). 

### Diagram: Streaming Response Restoration Pipeline
```mermaid
graph TD
    A["VendorStreamChunk"] --> B["internal/redact.Writer.Write"]
    B --> C["Buffer & Scan Placeholders"]
    C --> D["Lookup Original Values in Memory"]
    D --> E["internal/redact.Restore"]
    E --> F["Client / Coding Agent Stream"]

    subgraph "Code Entity Space"
    B["internal/redact/writer.go:Write"]
    D["internal/redact/known.go:known"]
    E["internal/redact/restore.go:Restore"]
    end
```

The writer handles fragmented Server-Sent Events (SSE) where placeholders may be split across chunk boundaries, ensuring seamless real-time reconstruction before data reaches the client [internal/redact/redact_test.go:103-126]().

Sources: `[internal/redact/redact_test.go:99-157]()`, `[internal/redact/writer.go:1-226]()`, `[internal/redact/known.go:12-86]()`

---

## 7. Evaluation Corpus & Testing Framework

The redaction engine maintains an extensive regression test suite (`eval_cases_test.go` and `eval_test.go`) driven by real-world GitHub issues and commit transcripts [internal/redact/eval_cases_test.go:1-11](). Test cases validate that:
- Secrets are reliably masked [internal/redact/eval_cases_test.go:28-60]().
- Code entities, function names, file paths (e.g., `logo@3x.png`, `mcp__claude-in-chrome__navigate`), and tool arguments are strictly kept [internal/redact/eval_cases_test.go:35-53]().
- JSON round-trip serialization maintains byte-for-byte structural integrity.

Sources: `[internal/redact/eval_cases_test.go:1-151]()`, `[internal/redact/testdata/eval-model.json:1-85]()`

---

# Page: PII Detection & Native Privacy Filter

# PII Detection & Native Privacy Filter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gui/privacymodel.go](internal/gui/privacymodel.go)
- [internal/gui/privacymodel_test.go](internal/gui/privacymodel_test.go)
- [internal/gui/tests/privacy-model.test.cjs](internal/gui/tests/privacy-model.test.cjs)
- [internal/masking/masking.go](internal/masking/masking.go)
- [internal/masking/masking_test.go](internal/masking/masking_test.go)
- [internal/pii/astrlink.go](internal/pii/astrlink.go)
- [internal/pii/astrlink_test.go](internal/pii/astrlink_test.go)
- [internal/pii/cache.go](internal/pii/cache.go)
- [internal/pii/fetch.go](internal/pii/fetch.go)
- [internal/pii/fetch_test.go](internal/pii/fetch_test.go)
- [internal/pii/find.go](internal/pii/find.go)
- [internal/pii/main_test.go](internal/pii/main_test.go)
- [internal/pii/pieces_test.go](internal/pii/pieces_test.go)
- [internal/pii/pii.go](internal/pii/pii.go)
- [internal/pii/rosetta.go](internal/pii/rosetta.go)
- [internal/pii/serve.go](internal/pii/serve.go)
- [internal/pii/serve_test.go](internal/pii/serve_test.go)
- [internal/pii/turn_test.go](internal/pii/turn_test.go)
- [internal/settings/redact_model_test.go](internal/settings/redact_model_test.go)
- [internal/update/rosetta_test.go](internal/update/rosetta_test.go)

</details>



## Purpose and Scope
This page details the internal architecture of magpie's privacy and PII detection plane, managed primarily through the `internal/pii` package (`[internal/pii/pii.go:1-33]()`, `[internal/pii/find.go:21-44]()`, `[internal/pii/serve.go:1-94]()`), the `pii/guard` token classifier (`[internal/pii/astrlink.go:1-24]()`), the `internal/masking` integration layer (`[internal/masking/masking.go:1-24]()`), and the C++-based `pf-serve` native backend (`native/privacy-filter`). It covers text chunking, LRU caching, model supervision, fallback protocols between GPU and CPU execution, and timeout boundaries.

---

## 1. PII Detection Engine & Subsystem Architecture (`internal/pii`)

The PII detection subsystem coordinates two local models: **AstrLink Guard** (a lightweight 39 MB int8 token classifier for Chinese and English) and **Privacy Filter** (a 1.6 GB Q8 GGUF model derived from OpenAI's implementation via LocalAI) (`[internal/pii/pii.go:1-19]()`). 

The core entry point for locating PII entities within slices of strings is `Find` and `FindContext` (`[internal/pii/find.go:21-44]()`). Requests maintain state across agent turns by tracking texts through SHA-256 hashes, sending only unseen texts or text fragments to the active model backend (`[internal/pii/find.go:21-30]()`).

### Core Data Structures & Caching
- `backend`: Manages synchronization tokens (`turn`), LRU caches (`cache`), disk serialization (`disk`), process execution paths (`path`), classification functions (`classify`), and held-back states (`heldBack`) (`[internal/pii/find.go:50-74]()`).
- `sentSet`: Tracks hashes of previously sent segments (`cur`, `prev`) to support lenient bounded contexts (`Bounded`, `IsBounded`) without repeatedly processing identical chat histories (`[internal/pii/find.go:106-130]()`).
- `diskState`: Persists PII findings on disk by hash to survive process restarts without rescan overhead (`[internal/pii/find.go:54]()`, `[internal/pii/turn_test.go:175-182]()`).

Title: PII Finding Data Flow Diagram
```mermaid
graph TD
    subcode["Code Entity Space"]
    direction TB
    A["gateway.Request"] --> B["masking.Masker"]
    B --> C["pii.FindContext"]
    C --> D["pii.backend.find"]
    D --> E{"Cache Hit?"}
    E -- "Yes" --> F["Return Cached Results"]
    E -- "No" --> G["backend.missing & join/pieces"]
    G --> H["guard.Model.Find or pf-serve"]
    H --> I["redact.Found Spans"]
```
Sources: `[internal/pii/find.go:21-44]()`, `[internal/masking/masking.go:1-24]()`

---

## 2. AstrLink Guard & Local Classification (`pii/guard`, `astrlink.go`)

AstrLink Guard executes locally inside the Go process using either direct token classification or Apple CoreML acceleration on macOS (`[internal/pii/pii.go:156-160]()`, `[internal/pii/astrlink.go:17-24]()`). It evaluates text windows with an overlap mechanism to preserve context boundaries across token splits.

### Concurrency and Thread Control
To prevent local CPU saturation during large historical scans, parallel inference threads are bounded via `guardTurn` (`[internal/pii/astrlink.go:161-161]()`) to conserve system resources while processing batched prompt histories. Files are fetched and verified against pinned sha256 checksums (`[internal/pii/astrlink.go:34-42]()`, `[internal/pii/astrlink.go:74-107]()`).

Title: AstrLink Guard Execution Diagram
```mermaid
graph TD
    subcode["Code Entity Space"]
    direction TB
    A["pii.guardBackend.find"] --> B["pii.guardClassifyTurn"]
    B --> C["guard.Load / guard.Model.Find"]
    C --> D["tokenizer.encode & Window Splitting"]
    D --> E{"CoreML Enabled?"}
    E -- "Yes" --> F["CoreML Neural Engine Acceleration"]
    E -- "No" --> G["CPU Inference on guardTurn"]
    F --> H["redact.Found Spans"]
    G --> H
```
Sources: `[internal/pii/astrlink.go:1-219]()`, `[internal/pii/pii.go:156-160]()`

---

## 3. Native Privacy Filter Binary (`pf-serve`, `serve.go`)

The heavy **Privacy Filter** model runs as an external OS process (`pf-serve`), preventing memory bloat in the core gateway and isolating potential GPU driver crashes (`[internal/pii/pii.go:16-33]()`). 

### Supervision and Failure Recovery
- **GPU-to-CPU Fallback:** If `pf-serve` experiences device loss or fails to load within `gpuLoadTimeout` (`[internal/pii/serve.go:117-118]()`), `lostGPULocked` terminates the GPU instance and restarts it on the CPU fallback routine (`[internal/pii/serve.go:150-155]()`, `[internal/pii/serve_test.go:90-116]()`).
- **Integrity Validation:** Downloaded binaries are verified against explicit cryptographic SHA-256 maps for each target architecture (`linux-amd64`, `darwin-arm64`, `windows-amd64`, etc.) (`[internal/pii/pii.go:63-71]()`).
- **Memory-Mapped Execution:** On the CPU, `pf-serve` maps the model's GGUF file directly rather than reading 1.6 GB into private heap memory (`[internal/pii/pii.go:19-23]()`, `[internal/pii/serve_test.go:1-183]()`).

Title: Native Privacy Filter Supervision Diagram
```mermaid
graph TD
    subcode["Code Entity Space"]
    direction TB
    A["pii.Now"] --> B["srv.mu Lock"]
    B --> C{"Process srv.h Running?"}
    C -- "Yes" --> D["Extract srv.h hello metrics"]
    C -- "No" --> E["Report Not Running / Error"]
    D --> F{"GPU Device Lost?"}
    F -- "Yes" --> G["lostGPULocked & Fallback to CPU"]
    F -- "No" --> H["Return pii.Status"]
```
Sources: `[internal/pii/pii.go:143-167]`, `[internal/pii/serve.go:54-155]()`

---

## 4. Masking Integration Layer (`internal/masking`)

The `internal/masking` package bridges gateway HTTP middlewares with local PII finders (`[internal/masking/masking.go:1-6]()`). It evaluates configuration states on every call via `optionsCtx` to determine whether regex rules, personal facets, or local neural models should be applied (`[internal/masking/masking.go:33-64]()`).

### Timeout Boundaries
- `defaultWait`: Bounded duration (`2s`) for models running by default (`[internal/masking/masking.go:179-180]()`). If exceeded, masking falls back to static rule-based scanning.
- `strictWait`: Extended timeout (`15s`) for models explicitly requested by user settings (`[internal/masking/masking.go:181-185]()`).

Title: Masking Integration Flow Diagram
```mermaid
graph TD
    subcode["Code Entity Space"]
    direction TB
    A["masking.Wanted"] --> B["masking.optionsCtx"]
    B --> C{"Model Installed?"}
    C -- "Yes" --> D["pii.Threshold & masking.model"]
    C -- "No" --> E["masking.fetch or masking.toGuard"]
    D --> F["redact.Options Generation"]
    E --> F
```
Sources: `[internal/masking/masking.go:25-78]()`, `[internal/masking/masking.go:142-185]()`

---

## 5. Summary and Data Retention (`internal/maskrec`)

Masking events and anonymized token receipts are logged through `internal/maskrec` to persist analytics across daily ledger files. Raw text values are strictly isolated in memory and never written to disk; records retain only placeholders, lengths, finder tags, and character prefixes (`Head`).

Sources: `[internal/masking/masking.go:1-24]()`

---

# Page: Masking Records & UI

# Masking Records & UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gateway/codex_search.go](internal/gateway/codex_search.go)
- [internal/gateway/codex_search_relay_test.go](internal/gateway/codex_search_relay_test.go)
- [internal/gateway/masked.go](internal/gateway/masked.go)
- [internal/gateway/masked_sent_test.go](internal/gateway/masked_sent_test.go)
- [internal/gateway/masked_test.go](internal/gateway/masked_test.go)
- [internal/gui/assets/plugins/redact/client.js](internal/gui/assets/plugins/redact/client.js)
- [internal/gui/assets/plugins/redact/demo.js](internal/gui/assets/plugins/redact/demo.js)
- [internal/gui/assets/plugins/redact/i18n.js](internal/gui/assets/plugins/redact/i18n.js)
- [internal/gui/assets/plugins/redact/page.js](internal/gui/assets/plugins/redact/page.js)
- [internal/gui/assets/plugins/redact/redact.css](internal/gui/assets/plugins/redact/redact.css)
- [internal/gui/assets/plugins/redact/settings.js](internal/gui/assets/plugins/redact/settings.js)
- [internal/gui/assets/plugins/routing/settings.js](internal/gui/assets/plugins/routing/settings.js)
- [internal/gui/masking.go](internal/gui/masking.go)
- [internal/gui/masking_test.go](internal/gui/masking_test.go)
- [internal/gui/novideo_test.go](internal/gui/novideo_test.go)
- [internal/gui/tests/builtin-places.test.cjs](internal/gui/tests/builtin-places.test.cjs)
- [internal/gui/tests/mask-actions.test.cjs](internal/gui/tests/mask-actions.test.cjs)
- [internal/gui/tests/mask-alert.test.cjs](internal/gui/tests/mask-alert.test.cjs)
- [internal/gui/tests/masking-demo-unblurred.test.cjs](internal/gui/tests/masking-demo-unblurred.test.cjs)
- [internal/gui/tests/masking-demo.test.cjs](internal/gui/tests/masking-demo.test.cjs)
- [internal/gui/tests/masking-records.test.cjs](internal/gui/tests/masking-records.test.cjs)
- [internal/gui/tests/provider-search.test.cjs](internal/gui/tests/provider-search.test.cjs)
- [internal/gui/tests/redact-rules-import.test.cjs](internal/gui/tests/redact-rules-import.test.cjs)
- [internal/gui/tests/redact-words-hidden.test.cjs](internal/gui/tests/redact-words-hidden.test.cjs)
- [internal/gui/tests/redact-words-import.test.cjs](internal/gui/tests/redact-words-import.test.cjs)
- [internal/gui/tests/redact-words-list.test.cjs](internal/gui/tests/redact-words-list.test.cjs)
- [internal/gui/webkit_linux.go](internal/gui/webkit_linux.go)
- [internal/gui/webkit_linux_test.go](internal/gui/webkit_linux_test.go)
- [internal/gui/webkit_other.go](internal/gui/webkit_other.go)
- [internal/maskrec/maskrec.go](internal/maskrec/maskrec.go)
- [internal/maskrec/maskrec_test.go](internal/maskrec/maskrec_test.go)
- [internal/maskrec/sent_test.go](internal/maskrec/sent_test.go)
- [internal/redact/put_test.go](internal/redact/put_test.go)

</details>



## Purpose and Scope
This page details the implementation of Magpie's privacy and redaction telemetry subsystem, covering the `internal/maskrec` storage engine, the gateway's masking recorder (`gateway/masked.go`), the Insights Redact plugin frontend (`plugins/redact/page.js` and `client.js`), the interactive educational demo (`plugins/redact/demo.js`), and associated multi-language user interface and documentation components.

---

## 1. Masking Records Store (`internal/maskrec`)

The `internal/maskrec` package maintains a secure, privacy-preserving audit trail of all substitution events performed before outbound requests reach LLM providers `[internal/maskrec/maskrec.go:1-14]()`.

### Core Data Models
A masking record tracks placeholder mappings without ever storing raw sensitive values (such as API keys, passwords, or personal names) on disk `[internal/maskrec/maskrec.go:5-11]`.
* `Value`: Encapsulates a substitution token (`Placeholder`), its detector type (`Kind`), the finder mechanism (`By`), a truncated prefix or character hint (`Head`), character length (`Len`), frequency (`N`), and any enforcement actions (`Action`) `[internal/maskrec/maskrec.go:58-68]()`.
* `Record`: Represents a single redacted API call containing metadata (`Key`, `Time`, `Route`, `What`, `Agent`, `Provider`, `Model`), total substitutions (`N`), and ephemeral memory-only structures (`Snips`, `Back`, `Sent`) `[internal/maskrec/maskrec.go:71-96]()`.

### Storage Architecture & Compression
* **Daily Files**: Records are appended line-by-line into daily JSON lines files located at `~/.config/magpie/masking/YYYY-MM-DD.jsonl` `[internal/maskrec/maskrec.go:12-13]()`.
* **Retention Limits**: Enforces `keepDays = 30` and a maximum total storage budget of `keepBytes = 100 << 20` (100 MB) `[internal/maskrec/maskrec.go:34-36]()`.
* **Zstd Compression for Outbound Payloads**: The full text of recent requests as sent to providers (`Sent`) is stored in-memory using `github.com/klauspost/compress/zstd` with fast compression settings (`sentMax = 4 << 20`, `sentBudget = 32 << 20`) to prevent excessive memory consumption on high-throughput gateways `[internal/maskrec/maskrec.go:43-49]`, `[internal/maskrec/maskrec.go:120-136]()`.

```mermaid
graph TD
    subcode["Code Entity Space: internal/maskrec"]
        AddFunc["maskrec.Add(r Record)"] --> HoldFunc["maskrec.Hold(r)"]
        HoldFunc --> ZstdEnc["sentEnc().EncodeAll()"]
        HoldFunc --> DiskStore["store.days (~/.config/magpie/masking/YYYY-MM-DD.jsonl)"]
        SumFunc["maskrec.Sum(days)"] --> DiskStore
        ListFunc["maskrec.List(after, limit, filter)"] --> DiskStore
    end

    subnl["Natural Language Space: Privacy Audit & Storage"]
        AddFunc -.->|"Records substitution metadata without raw secrets"| DiskStore
        SumFunc -.->|"Aggregates counts by day, provider, agent, and finder kind"| DiskStore
    end
```
Title: Masking Record Storage Architecture
Sources: `[internal/maskrec/maskrec.go:1-181]()`, `[internal/maskrec/maskrec_test.go:1-164]()`

### Key Functions
* `Add(r Record) Record`: Records a completed request audit entry `[internal/maskrec/maskrec.go:149-153]()`.
* `Hold(r Record) (Record, func(provider, model string))`: Handles requests whose final provider/model might change during fallback routing. It defers persistence until the resolution callback (`done`) executes `[internal/maskrec/maskrec.go:162-177]()`.
* `Sum(days int) Summary`: Aggregates metrics across sliding time windows for the UI dashboard `[internal/gui/masking_test.go:56-59]()`.

Sources: `[internal/maskrec/maskrec.go:1-181]()`, `[internal/maskrec/maskrec_test.go:1-164]()`

---

## 2. Gateway Masking Interceptors (`gateway/masked.go`)

The gateway intercepts outbound HTTP requests, executes masking filters via `gwmw.Teller`, and records the resulting substitutions `[internal/gateway/masked.go:1-45]()`.

### Request Lifecycle Hook
When a request passes through the gateway, `noteMasked` or `noteMaskedUntil` builds the masking record and registers it with `maskrec` `[internal/gateway/masked.go:64-78]()`.

```mermaid
graph TD
    subcode["Code Entity Space: gateway/masked.go"]
        HTTPReq["http.Request"] --> TellerEval["gwmw.Teller / Masking Engine"]
        TellerEval --> MaskHits["gateway.maskHits"]
        MaskHits --> NoteMasked["gateway.noteMasked(...)"]
        NoteMasked --> MaskrecHold["maskrec.Hold(rec)"]
        MaskrecHold --> OnMaskedCB["OnMasked(told) Callback"]
        MaskrecHold --> SnipsGen["gateway.snipsOf(sent, hits)"]
    end

    subnl["Natural Language Space: In-Flight Redaction & Telemetry"]
        HTTPReq -.->|"Intercepted before leaving gateway"| TellerEval
        NoteMasked -.->|"Strips sensitive snips before dispatching UI notifications"| OnMaskedCB
    end
```
Title: Gateway Redaction Interception Flow
Sources: `[internal/gateway/masked.go:1-204]()`

* `noteMasked(...)`: Constructs the record and immediately finalizes it `[internal/gateway/masked.go:68-72]()`.
* `noteMaskedUntil(...)`: Returns a closure used in multi-provider fallback chains where the ultimate vendor backend is determined dynamically `[internal/gateway/masked.go:74-113]()`.
* `snipsOf(sent string, hits []gwmw.Hit) map[string]string`: Extracts isolated snippets of text (surrounding context) around each placeholder as seen by the vendor, kept strictly in memory `[internal/gateway/masked.go:135-189]()`.

Sources: `[internal/gateway/masked.go:1-204]()`

---

## 3. Redact Plugin UI (`plugins/redact/page.js` & `redact.css`)

The Insights Redact panel provides users with a comprehensive view of what information was kept local versus transmitted `[internal/gui/assets/plugins/redact/client.js:1-14]()`.

### Client-Side Architecture
* **Summary Card (`drawMaskCard`)**: Renders metrics over 7 or 30-day sliding windows (`maskDays`), indicating overall request counts, blocked requests, and breakdown by detection rules `[internal/gui/assets/plugins/redact/page.js:44-51]`, `[internal/gui/assets/plugins/redact/page.js:110-145]()`.
* **Placeholder Regex Caching (`maskMatches`)**: Utilizes a `WeakMap` (`maskLookRes`) to cache compiled regular expressions for placeholder lookup and text highlighting `[internal/gui/assets/plugins/redact/page.js:14-24]()`.
* **Layout & Grid Styling (`redact.css`)**: Implements container queries (`container-type: inline-size`) and data-flow diagrams representing agents communicating through Magpie's gateway to cloud providers `[internal/gui/assets/plugins/redact/redact.css:1-78]()`.

Sources: `[internal/gui/assets/plugins/redact/page.js:1-107]()`, `[internal/gui/assets/plugins/redact/redact.css:1-87]()`

---

## 4. Interactive Educational Demo (`plugins/redact/demo.js`)

The demo component ("Little Magpie") provides an interactive, step-by-step visual animation demonstrating the request redaction and restoration lifecycle `[internal/gui/assets/plugins/redact/client.js:21-29]()`.

* **Step State Machine**: Defines discrete stages of masking (e.g., *You send a request*, *She reads it through*, *Tearing out what's private*, *Sticking on placeholders*, *Off to the provider*, *Putting the values back*) `[internal/gui/assets/plugins/redact/i18n.js:68-83]()`.
* **Resource Management**: Video sources are lazily loaded only when the demo row is expanded and release their sources when folded to conserve memory.

Sources: `[internal/gui/assets/plugins/redact/i18n.js:57-96]()`, `[internal/gui/assets/plugins/redact/client.js:15-39]()`

---

## 5. Documentation & Multi-Language Support (`i18n.js` & HTML Docs)

### Localization (`i18n.js`)
All UI strings on the masking insights page and demo widget are fully internationalized supporting English (`en`), Simplified Chinese (`zh`), Traditional Chinese (`zh-TW`), Japanese (`ja`), and German (`de`) `[internal/gui/assets/plugins/redact/i18n.js:3-107]()`.

### Static Documentation Pages
Comprehensive guides explaining local privacy masking are published as static HTML documents under `site/public/docs/` and localized editions.

Sources: `[internal/gui/assets/plugins/redact/i18n.js:1-108]()`

---

# Page: Desktop GUI

# Desktop GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
- [internal/cli/providers_cli.go](internal/cli/providers_cli.go)
- [internal/cli/settings_parity_test.go](internal/cli/settings_parity_test.go)
- [internal/gateway/codex_backend.go](internal/gateway/codex_backend.go)
- [internal/gateway/codex_backend_test.go](internal/gateway/codex_backend_test.go)
- [internal/gateway/cors.go](internal/gateway/cors.go)
- [internal/gateway/cors_test.go](internal/gateway/cors_test.go)
- [internal/gateway/fallback.go](internal/gateway/fallback.go)
- [internal/gateway/gateway.go](internal/gateway/gateway.go)
- [internal/gateway/key_limit.go](internal/gateway/key_limit.go)
- [internal/gateway/key_slots.go](internal/gateway/key_slots.go)
- [internal/gateway/key_slots_test.go](internal/gateway/key_slots_test.go)
- [internal/gateway/lan.go](internal/gateway/lan.go)
- [internal/gateway/lan_test.go](internal/gateway/lan_test.go)
- [internal/gateway/oneport.go](internal/gateway/oneport.go)
- [internal/gateway/readonly.go](internal/gateway/readonly.go)
- [internal/gateway/readonly_test.go](internal/gateway/readonly_test.go)
- [internal/gateway/realtime.go](internal/gateway/realtime.go)
- [internal/gateway/realtime_test.go](internal/gateway/realtime_test.go)
- [internal/gateway/routing.go](internal/gateway/routing.go)
- [internal/gateway/trace.go](internal/gateway/trace.go)
- [internal/gui/api.go](internal/gui/api.go)
- [internal/gui/app.go](internal/gui/app.go)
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
- [internal/gui/assets/wincap.js](internal/gui/assets/wincap.js)
- [internal/gui/core_budget_test.go](internal/gui/core_budget_test.go)
- [internal/gui/groups.go](internal/gui/groups.go)
- [internal/gui/lightweight.go](internal/gui/lightweight.go)
- [internal/gui/mainwindow.go](internal/gui/mainwindow.go)
- [internal/gui/mainwindow_test.go](internal/gui/mainwindow_test.go)
- [internal/gui/providers.go](internal/gui/providers.go)
- [internal/gui/settings_keep_test.go](internal/gui/settings_keep_test.go)
- [internal/gui/tests/README.md](internal/gui/tests/README.md)
- [internal/gui/tests/brand.test.cjs](internal/gui/tests/brand.test.cjs)
- [internal/gui/tests/cors-origins.test.cjs](internal/gui/tests/cors-origins.test.cjs)
- [internal/gui/tests/header-centre.test.cjs](internal/gui/tests/header-centre.test.cjs)
- [internal/gui/tests/old-webkit.test.cjs](internal/gui/tests/old-webkit.test.cjs)
- [internal/gui/web.go](internal/gui/web.go)
- [internal/gui/web_test.go](internal/gui/web_test.go)
- [internal/provider/group.go](internal/provider/group.go)
- [internal/provider/provider.go](internal/provider/provider.go)
- [internal/provider/routing.go](internal/provider/routing.go)
- [internal/settings/origins.go](internal/settings/origins.go)
- [internal/settings/origins_test.go](internal/settings/origins_test.go)
- [internal/settings/settings.go](internal/settings/settings.go)
- [internal/settingsapi/settingsapi.go](internal/settingsapi/settingsapi.go)

</details>



The Desktop GUI is a cross-platform desktop application built on Wails v3 [internal/gui/app.go]() that provides a compact menu bar drop-down panel and a fully-featured main window [docs/subsystems/gui-shell.md:3-8](). It embeds a zero-build-step web UI directly into the Go binary via `embed.FS` [docs/subsystems/gui-shell.md:4-6](), communicating with the Go host through an embedded JSON API [docs/subsystems/gui-shell.md:5-6] rather than complex framework bindings or heavy frontend bundlers.

---

## 10.1 Go Host & HTTP API

The Go host orchestrates the Wails application lifecycle, window management, system tray integration, and local HTTP API endpoints [docs/subsystems/gui-shell.md:14-16](). It manages single-instance handover, platform deep linking (`magpie://`), background gateway initiation, and desktop font catalog discovery.

For details, see [Go Host & HTTP API](#10.1).

*Sources: [internal/gui/app.go](), [docs/subsystems/gui-shell.md:14-16]*

---

## 10.2 Frontend Application (app.js)

The frontend application consists of vanilla JavaScript powering the single-page interface inside the webview [docs/subsystems/gui-shell.md:18]() without frameworks or build tools [docs/subsystems/gui-shell.md:5-7](). It maintains client-side state models per view, handles pickers, dropdowns, and surgical editors, and communicates asynchronously with the Go API client [docs/subsystems/gui-shell.md:18]().

For details, see [Frontend Application (app.js)](#10.2).

*Sources: [internal/gui/assets/app.js](), [docs/subsystems/gui-shell.md:18]*

---

## 10.3 Styling & Theming

Styling utilizes CSS design tokens supporting light and dark mode palettes, smooth transition animations, platform-specific translucency settings (such as macOS translucent panel backing), and embedded vector icon assets [docs/subsystems/gui-shell.md:18]().

For details, see [Styling & Theming](#10.3).

*Sources: [internal/gui/assets/app.css](), [docs/subsystems/gui-shell.md:18]*

---

## 10.4 Localization (i18n)

Localization is managed through an embedded dictionary supporting multiple languages (including Chinese, Japanese, and German, with English serving as the key and fallback) [docs/subsystems/gui-shell.md:18](). The frontend utilizes translation functions like `t()` and elements annotated with `data-t` attributes [docs/subsystems/gui-shell.md:18]().

For details, see [Localization (i18n)](#10.4).

*Sources: [internal/gui/assets/i18n.js](), [docs/subsystems/gui-shell.md:18]*

---

## 10.5 Tray, Quota Badges & Frontend Test Harness

This subsystem covers system tray visual interactions, such as tray animations (`trayflap` / `trayimage`), interactive tray panels (`trayflap`), quota and status badges, what's-new dialogs, and the node-based frontend test harness under `internal/gui/tests` [docs/subsystems/gui-shell.md:3-8]().

For details, see [Tray, Quota Badges & Frontend Test Harness](#10.5).

*Sources: [internal/gui/tests/README.md](), [docs/subsystems/gui-shell.md:3-8]*

---

## GUI Architecture & Component Mapping

Title: "Desktop GUI Architecture and Component Mapping"

```mermaid
graph TD
    subgraph "Go Host"
        HostStruct["host struct\ninternal/gui/api.go:156"] --> WailsApp["application.App\ninternal/gui/app.go"]
        WailsApp --> TrayPanel["panel Window\ninternal/gui/app.go"]
        WailsApp --> MainWindow["main Window\ninternal/gui/app.go"]
        WailsApp --> SystemTray["tray struct\ninternal/gui/app.go"]
    end

    subgraph "HTTP API & Web UI"
        APIHandler["Handler()\ninternal/gui/api.go:18"] --> StaticAssets["embedded assets/\ninternal/gui/api.go:18"]
        APIHandler --> StateRoute["/api/state\ninternal/gui/api.go:123"]
        APIHandler --> SetRoute["/api/settings\ninternal/gui/api.go:131"]
        StaticAssets --> FrontendApp["app.js\ninternal/gui/assets/app.js:1"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: [internal/gui/api.go:1-190](), [internal/gui/assets/app.js:1-10](), [docs/subsystems/gui-shell.md:14-18]*

---

# Page: Go Host & HTTP API

# Go Host & HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gateway/cors.go](internal/gateway/cors.go)
- [internal/gateway/cors_test.go](internal/gateway/cors_test.go)
- [internal/gateway/key_limit.go](internal/gateway/key_limit.go)
- [internal/gateway/key_slots.go](internal/gateway/key_slots.go)
- [internal/gateway/key_slots_test.go](internal/gateway/key_slots_test.go)
- [internal/gateway/lan.go](internal/gateway/lan.go)
- [internal/gateway/lan_test.go](internal/gateway/lan_test.go)
- [internal/gateway/oneport.go](internal/gateway/oneport.go)
- [internal/gateway/readonly.go](internal/gateway/readonly.go)
- [internal/gateway/readonly_test.go](internal/gateway/readonly_test.go)
- [internal/gateway/realtime.go](internal/gateway/realtime.go)
- [internal/gateway/realtime_test.go](internal/gateway/realtime_test.go)
- [internal/gui/app.go](internal/gui/app.go)
- [internal/gui/assets/wincap.js](internal/gui/assets/wincap.js)
- [internal/gui/lightweight.go](internal/gui/lightweight.go)
- [internal/gui/mainwindow.go](internal/gui/mainwindow.go)
- [internal/gui/mainwindow_test.go](internal/gui/mainwindow_test.go)
- [internal/gui/tests/brand.test.cjs](internal/gui/tests/brand.test.cjs)
- [internal/gui/tests/cors-origins.test.cjs](internal/gui/tests/cors-origins.test.cjs)
- [internal/gui/tests/header-centre.test.cjs](internal/gui/tests/header-centre.test.cjs)
- [internal/gui/web.go](internal/gui/web.go)
- [internal/gui/web_test.go](internal/gui/web_test.go)
- [internal/settings/origins.go](internal/settings/origins.go)
- [internal/settings/origins_test.go](internal/settings/origins_test.go)

</details>



This page details the Go backend architecture of the `magpie` desktop application, focusing on the Wails v3 host container (`app.go`), lightweight window management (`lightweight.go`), web server hosting (`web.go`), gateway routing and proxying (`oneport.go`, `lan.go`), access controls, CORS, read-only and rate-limiting guards (`readonly.go`, `key_limit.go`), provider serialization (`providers.go`), usage tracking, and platform deep-linking (`importlink.go`).

---

## 1. Host Architecture & Desktop Lifecycle (`app.go`, `lightweight.go`, `mainwindow.go`)

The desktop container centers around the `host` struct in `internal/gui/app.go`, which manages references to the Wails v3 `application.App` runtime, the menu bar system tray (`tray`), the dropdown quick panel (`panel`), the main management window (`main`), and remote window targets (`remote`) [internal/gui/app.go:75-81]().

In lightweight mode (`internal/gui/lightweight.go`), inactive windows such as `h.main` and `h.panel` are dropped to minimize memory footprints and re-instantiated dynamically on user interactions [internal/gui/lightweight.go:21-28](). Window chrome settings, frameless window properties, and caption injection scripts are handled via `internal/gui/mainwindow.go` [internal/gui/mainwindow.go:22-54]().

Title for the diagram: Host App Lifecycle and Code Entities
```mermaid
graph TD
  A["AppRuntimeStart"] --> B["(*host).Run"]
  B --> C["(*host).openMain"]
  B --> D["(*host).makePanel"]
  C --> E["lightweight.go dropWebView"]
  E -->|InactivityTimeout| F["HostWebViewReleased"]
  F -->|UserInteraction| G["(*host).makeMain"]

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
  style G fill:none,stroke:#000,stroke-width:1px
```
Sources: [internal/gui/app.go:75-125](), [internal/gui/lightweight.go:21-28](), [internal/gui/mainwindow.go:22-54]()

---

## 2. Web Server & Gateway Routing (`web.go`, `oneport.go`, `lan.go`)

When running headless or via `magpie web`, the backend hosts a web interface through `StartWeb` [internal/gui/web.go:90-146](). The gateway front router (`Front()`) combines the core `Handler` with security and socket multiplexing layers (`lanGuard`, `socketEntry`) [internal/gateway/oneport.go:15-21]().

Client-facing API prefixes (`clientPrefixes`) route agent interactions directly through the gateway engine while preserving management routes on the primary host port [internal/gateway/oneport.go:26-41](). Local network exposure is governed by `listenAddr()` and network inspection helpers [internal/gateway/lan.go:36-41]().

Title for the diagram: Gateway and Web Routing Code Entities
```mermaid
graph LR
  A["HTTPRequest"] --> B["(*Server).Front"]
  B --> C["socketEntry"]
  C --> D["lanGuard"]
  D --> E["Handler"]
  E -->|ClientPath Match| F["clientPrefixes /v1"]
  E -->|Admin/Web Match| G["Web Dashboard API"]

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
  style G fill:none,stroke:#000,stroke-width:1px
```
Sources: [internal/gui/web.go:90-146](), [internal/gateway/oneport.go:15-60](), [internal/gateway/lan.go:36-41]()

---

## 3. Security, Gateway Keys, CORS & Read-Only Guards (`cors.go`, `readonly.go`, `key_limit.go`, `key_slots.go`)

Gateway access control relies on multiple interception middleware layers:
* **CORS Enforcement**: Validates requests against configured origins in `settings.CORSOrigins`, handling preflight `OPTIONS` requests for browser-based UI integrations [internal/gateway/cors.go:1-50]().
* **Read-Only Guard**: `readOnlyGuard` restricts read-only gateway keys (`access.Key.ReadOnly`) to read-only paths defined in `readOnlyRoutes`, blocking model execution, writes, and MCP server endpoints [internal/gateway/readonly.go:28-117]().
* **Key Rate Limiting**: `keyLimited` checks key consumption limits against budgets before forwarding requests to upstream providers [internal/gateway/key_limit.go:44-114]().
* **Concurrency Slots**: `TestKeyConcurrency` and key lanes track active concurrent requests per gateway key against `MaxConcurrency` limits [internal/gateway/key_slots.go:78-105]().

Sources: [internal/gateway/cors.go:1-60](), [internal/gateway/readonly.go:28-117](), [internal/gateway/key_limit.go:44-114](), [internal/gateway/key_slots.go:78-174]()

---

## 4. Providers State & Agent Models (`providers.go`)

Provider configurations, API keys, endpoints, and model mappings are handled across provider subsystems. Serialization structs (`providerJSON` and `modelJSON`) bridge internal domain representations (`provider.Provider`) with frontend data models, conveying token allowances, pricing tiers, and protocol capabilities [internal/gui/providers.go:34-92]().

Sources: [internal/gui/providers.go:34-126]()

---

## 5. Usage, Status & Host Utilities (`usage.go`)

Usage metrics, request ledgers, and cost estimates are exposed to the UI via dedicated API routes backed by `internal/usage`. These systems track token consumption, rate window multipliers, and provider quotas across the gateway.

Sources: [internal/usage/ledger.go:1-50]()

---

## 6. Deep Link & Import Handling (`importlink.go`)

Deep links adhering to the `magpie://` URI scheme allow external sources to import provider configurations directly into the application. `stashImport(link string)` parses incoming import URLs, assigns a random hex identifier, and stores them ephemerally in memory [internal/gui/importlink.go:29-44](). The API endpoint retrieves the stashed import payload upon confirmation [internal/gui/importlink.go:58-74]().

Sources: [internal/gui/importlink.go:29-74]()

---

# Page: Frontend Application (app.js)

# Frontend Application (app.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
- [internal/agent/codex_async.go](internal/agent/codex_async.go)
- [internal/agent/codex_async_test.go](internal/agent/codex_async_test.go)
- [internal/agent/tune.go](internal/agent/tune.go)
- [internal/agent/tune_test.go](internal/agent/tune_test.go)
- [internal/cli/providers_cli.go](internal/cli/providers_cli.go)
- [internal/cli/settings_parity_test.go](internal/cli/settings_parity_test.go)
- [internal/gateway/codex_backend.go](internal/gateway/codex_backend.go)
- [internal/gateway/codex_backend_test.go](internal/gateway/codex_backend_test.go)
- [internal/gateway/fallback.go](internal/gateway/fallback.go)
- [internal/gateway/gateway.go](internal/gateway/gateway.go)
- [internal/gateway/prompt_test.go](internal/gateway/prompt_test.go)
- [internal/gateway/routing.go](internal/gateway/routing.go)
- [internal/gateway/trace.go](internal/gateway/trace.go)
- [internal/gui/api.go](internal/gui/api.go)
- [internal/gui/assets/app.css](internal/gui/assets/app.css)
- [internal/gui/assets/app.js](internal/gui/assets/app.js)
- [internal/gui/assets/context.css](internal/gui/assets/context.css)
- [internal/gui/assets/context.js](internal/gui/assets/context.js)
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
- [internal/gui/tests/codex-async-compact.test.cjs](internal/gui/tests/codex-async-compact.test.cjs)
- [internal/gui/tests/context-map.test.cjs](internal/gui/tests/context-map.test.cjs)
- [internal/gui/tests/context-scroll-end.test.cjs](internal/gui/tests/context-scroll-end.test.cjs)
- [internal/gui/tests/context-text.test.cjs](internal/gui/tests/context-text.test.cjs)
- [internal/gui/tests/context-tune.test.cjs](internal/gui/tests/context-tune.test.cjs)
- [internal/gui/tests/context-window.test.cjs](internal/gui/tests/context-window.test.cjs)
- [internal/gui/tests/ctx-route.test.cjs](internal/gui/tests/ctx-route.test.cjs)
- [internal/gui/tests/held-animations.test.cjs](internal/gui/tests/held-animations.test.cjs)
- [internal/gui/tests/old-webkit.test.cjs](internal/gui/tests/old-webkit.test.cjs)
- [internal/gui/tests/routing-context-fold.test.cjs](internal/gui/tests/routing-context-fold.test.cjs)
- [internal/gui/tests/routing-ctx-fold.test.cjs](internal/gui/tests/routing-ctx-fold.test.cjs)
- [internal/gui/tests/routing-ctx-still.test.cjs](internal/gui/tests/routing-ctx-still.test.cjs)
- [internal/gui/tests/routing-live-patch.test.cjs](internal/gui/tests/routing-live-patch.test.cjs)
- [internal/gui/tune.go](internal/gui/tune.go)
- [internal/gui/tune_price_test.go](internal/gui/tune_price_test.go)
- [internal/gui/tune_window_test.go](internal/gui/tune_window_test.go)
- [internal/provider/group.go](internal/provider/group.go)
- [internal/provider/provider.go](internal/provider/provider.go)
- [internal/provider/routing.go](internal/provider/routing.go)
- [internal/settings/settings.go](internal/settings/settings.go)
- [internal/settingsapi/settingsapi.go](internal/settingsapi/settingsapi.go)
- [internal/tune/tune.go](internal/tune/tune.go)
- [internal/tune/tune_test.go](internal/tune/tune_test.go)

</details>



## Purpose and Scope

The frontend application (`internal/gui/assets/app.js`) serves as the single-page interface for the `magpie` desktop GUI `[internal/gui/assets/app.js:1-5]`. Built as a lightweight, zero-framework vanilla JavaScript application, it manages client-side state, view switching, dynamic DOM rendering, custom pickers, model/provider editors, and asynchronous communication with the Go backend HTTP server `[internal/gui/assets/app.js:1-41]`. It operates across multiple container modes (desktop window, tray dropdown panel, and browser-based `magpie web` / gateway modes) `[internal/gui/assets/app.js:4-24]`.

Sources:
- `internal/gui/assets/app.js:1-41`
- `internal/gui/api.go:1-5`

---

## State Model and Initialization

The application bootstraps by parsing query parameters from the Wails container window or web socket, reading cached preferences from `localStorage`, and establishing a global `state` object alongside several UI transient state variables `[internal/gui/assets/app.js:4-69]`.

### Runtime Modes & Global State Fields

* `mode`: Detects `"panel"` (tray drop-down) vs standard window, adjusting draggable regions via CSS variables `[internal/gui/assets/app.js:4-7]()`.
* `web` & `gatewayMode`: Determines if the app runs in a browser tab or as a multi-user gateway instance hiding local agent tabs `[internal/gui/assets/app.js:33-44]()`.
* `state`: Central container holding arrays of `agents`, `profiles`, catalog descriptors, and host settings `[internal/gui/assets/app.js:80-80]()`.
* `prefs`: Settings configuration object covering theme, language, version, directory, and gateway preferences `[internal/gui/assets/app.js:81-81]()`.
* `providers`: Object tracking configured providers, presets, and gateway integrations `[internal/gui/assets/app.js:82-82]()`.
* `pick`: Active picker modal configuration (`{ agent, field, options, items, cursor, anchor }`) `[internal/gui/assets/app.js:88-88]()`.
* `editing` & `draft`: Identifiers and working copy for provider modifications `[internal/gui/assets/app.js:89-90]()`.
* `kept` / `keep`: Local storage helper functions that ensure type safety and handle parsing failures when caching UI flags like `modelFavorites` and `discoveryIgnored` `[internal/gui/assets/app.js:28-29]()`.

```mermaid
graph TD
    A["URLParamsAndBootPrefs"] --> B["ModeResolution_app.js:4-17"]
    B --> C["RuntimeInit_wails_runtime.js"]
    C --> D["StateInitialization_app.js:80-92"]
    D --> E["state_object"]
    D --> F["prefs_and_providers"]
    D --> G["flavor_and_lang"]
```
Sources:
- `internal/gui/assets/app.js:4-69`
- `internal/gui/assets/app.js:28-30`
- `internal/gui/assets/app.js:80-92`

---

## API Client Layer

Backend communication is driven by a lightweight asynchronous wrapper function `api(path, body, heads, signal)`, which targets the Go host HTTP API endpoints under `/api/` `[internal/gui/api.go:1-52]()`.

* **HTTP Methods**: Automatically determines GET vs. POST based on whether the `body` argument is supplied `[internal/gui/assets/app.js:96-110]()`.
* **Headers**: Enforces `Content-Type: application/json` and passes response headers back via optional callbacks `[internal/gui/assets/app.js:100-115]()`.
* **Error Handling**: Handles HTTP `204 No Content` responses by returning `null`, parses JSON payloads, and throws descriptive `Error` instances containing backend error codes `[internal/gui/assets/app.js:110-122]()`.

Sources:
- `internal/gui/assets/app.js:96-122`
- `internal/gui/api.go:1-52`

---

## Views and Rendering Engine

The UI is structured around distinct view panels (such as agents, routing, settings, and plugins) managed via dynamic DOM manipulation. 

* **Scroll Preservation (`steady`)**: Rendering loops use scroll position tracking (`steady`) to prevent page jumps during background polls or interactive DOM updates `[internal/gui/assets/plugins/routing/client.js:69-75]()`.
* **Window Visibility Optimization**: Out-of-sight window throttling (`magpieWindowVisibility`) pauses heavy animations and drops unnecessary layer updates when the window is hidden or minimized for over 30 seconds `[internal/gui/assets/app.js:14-24]()`.

Sources:
- `internal/gui/assets/app.js:14-24`
- `internal/gui/assets/plugins/routing/client.js:69-75`

---

## Pickers, Editors, and Searcher

* **Custom Pickers (`pick`)**: Pop-up select menus (`pick`) manage dropdown choices for agent models, routing groups, and configuration parameters with full keyboard navigation support `[internal/gui/assets/app.js:88-89]()`.
* **Provider Editors**: The provider configuration editor maintains an isolated working copy (`draft`) separate from the saved configuration (`editing`), handling custom parameters, rate windows, and advanced model mappings `[internal/gui/assets/app.js:89-95]()`.
* **Search & Context View**: Integrated search filters catalogs and request history, while context views (`context.js`) provide token usage breakdowns and context window inspection `[internal/gui/assets/plugins/routing/client.js:30-38]()`.

Sources:
- `internal/gui/assets/app.js:88-95`
- `internal/gui/assets/plugins/routing/client.js:30-38`

---

## Natural Language Space to Code Entity Space Mapping (UI & Routing)

This diagram bridges high-level user interface concepts and actions with the underlying frontend state management routines and API client methods.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ViewNavigationBar"]
        B["ProviderConfigurationSheet"]
        C["GatewayAPISnippets"]
        D["ErrorToastMessages"]
    end

    subgraph "CodeEntitySpace"
        E["api_path_body_heads_signal"]
        F["renderAgents_app.js"]
        G["selector_helpers_app.js"]
        H["fetch_api_endpoint"]
    end

    A --> F
    B --> E
    C --> E
    D --> G
```
Sources:
- `internal/gui/assets/app.js:1-122`
- `internal/gui/api.go:1-52`

---

## Localization (i18n) & Theme Integration

The frontend integrates localization dictionaries (`internal/gui/assets/i18n.js`) providing translation maps for multi-language UI rendering (such as English and Chinese) `[internal/gui/assets/i18n.js:1-10]()`. Missing keys gracefully fall back to English, and `{name}` slots are dynamically interpolated `[internal/gui/assets/i18n.js:1-4]()`. Theme configuration (`theme.js`) and font configurations (`fonts.js`) are initialized prior to the first paint `[internal/gui/assets/index.html:9-22]()`.

Sources:
- `internal/gui/assets/i18n.js:1-10`
- `internal/gui/assets/index.html:9-22`

---

## Frontend Test Harness

Client-side behavior and DOM regression safety are verified using Node.js-based test suites and Playwright fixtures located in `internal/gui/tests/` `[internal/gui/tests/README.md:1-50]()`.

* **Font & Cascade Tests**: `fonts.test.cjs`, `font-cascade.test.cjs`, and `win-fonts.test.cjs` exercise interface/code font controls, fallback behavior, rapid queued saves, and narrow window layouts `[internal/gui/tests/README.md:9-21]()`.
* **Gateway & Key Management Suites**: `gateway-caller-keys.test.cjs`, `gateway-connect-keys.test.cjs`, and related scripts validate caller key CRUD operations, rotation, model restrictions, and token limits `[internal/gui/tests/README.md:33-85]()`.
* **Scroll & UI Regressions**: `menu-scroll.test.cjs` verifies scrollable dropdown handling and virtualized lists across Chromium and WebKit engines `[internal/gui/tests/README.md:1-118]()`.

Sources:
- `internal/gui/tests/README.md:1-50`

---

## Natural Language Space to Code Entity Space Mapping (Test Harness & Regressions)

This diagram maps natural language test scenarios and verification checks directly to their corresponding test modules in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["FontPreferenceChecks"]
        B["GatewayCallerKeysUI"]
        C["APIKeyUsageView"]
        D["ScrollableDropdownTests"]
    end

    subgraph "CodeEntitySpace"
        E["fonts_test_cjs"]
        F["gateway_caller_keys_test_cjs"]
        G["api_key_usage_test_cjs"]
        H["menu_scroll_test_cjs"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources:
- `internal/gui/tests/README.md:1-119`

---

# Page: Styling & Theming

# Styling & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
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

</details>



This page details the styling and theming architecture of the Magpie desktop GUI, implemented primarily via CSS custom properties, system dark mode queries, Okabe–Ito colorblind themes, platform-specific window/panel adjustments, animation pause lifecycles for hidden windows, and icon assets within `internal/gui/assets/app.css` [internal/gui/assets/app.css:1-139](), `internal/gui/assets/app.js` [internal/gui/assets/app.js:8-25](), and `internal/gui/assets/index.html` [internal/gui/assets/index.html:1-35]().

---

## 1. Design Token Architecture & CSS Variables

Magpie's visual presentation relies on a centralized set of design tokens defined on the `:root` pseudo-class inside `internal/gui/assets/app.css` [internal/gui/assets/app.css:2-53](). These tokens control background colors, card surfaces, borders, typography, shadows, and syntax highlighting colors for code blocks.

| Token Category | Variable Name | Default (Light Mode) | Role / Usage |
| :--- | :--- | :--- | :--- |
| **Surface** | `--bg`, `--card`, `--card-2` | `#f4f4f6`, `#ffffff`, `#f9f9fb` | App background, primary cards, and expanded editor layers [internal/gui/assets/app.css:3-5]() |
| **Interactivity** | `--pill`, `--pill-hover`, `--sel` | `#f1f1f4`, `#e9e9ee`, `#ecebfb` | Control pills, hover states, and selection highlights [internal/gui/assets/app.css:6-7](), [internal/gui/assets/app.css:25]() |
| **Typography** | `--fg`, `--fg-2`, `--muted`, `--faint` | `#1c1c21`, `#4b4b53`, `#85858d`, `#b9b9c2` | Primary text, secondary text, muted labels, and faint borders/placeholders [internal/gui/assets/app.css:18-21]() |
| **Accent & State** | `--accent`, `--accent-soft`, `--green`, `--red`, `--amber` | `#4f46e5`, `#eeedfd`, `#189a58`, `#d64545`, `#b45309` | Brand accents, success states, error states, and warnings [internal/gui/assets/app.css:22-34]() |
| **Shadows & Fonts** | `--shadow`, `--font`, `--code` | Multi-layered rgba shadows, system fonts, monospace stack | Depth rendering, UI font families, and code blocks [internal/gui/assets/app.css:47-48]() |

Sources: `internal/gui/assets/app.css:2-53`

---

## 2. Theming, Dark Mode & Colorblind Support

Dark mode is handled through a dual-path mechanism supporting both automatic system preference detection via media queries (`prefers-color-scheme: dark`) and explicit user overrides via the `data-theme` attribute (`:root[data-theme="dark"]` or `:root[data-theme="light"]`) [internal/gui/assets/app.css:54-102](). Additionally, Magpie supports an Okabe–Ito qualitative series via `[data-colorblind="1"]` to ensure chart series remain distinguishable for colorblind users [internal/gui/assets/app.css:114-124]().

Theme Resolution and Token Mapping:
```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    NL_SystemDark["System Dark Mode Preference"]
    NL_UserTheme["Explicit User Theme Choice"]
    NL_Colorblind["Colorblind Support Mode"]
  end
  subgraph CodeEntitySpace ["Code Entity Space"]
    MediaDark["@media (prefers-color-scheme: dark) [internal/gui/assets/app.css:54-89]"]
    AttrDark[":root[data-theme='dark'] [internal/gui/assets/app.css:90-102]"]
    ColorblindMode[":root[data-colorblind='1'] [internal/gui/assets/app.css:114-124]"]
    CssVars["CSS Custom Properties (:root) [internal/gui/assets/app.css:2-53]"]
  end
  NL_SystemDark --> MediaDark
  NL_UserTheme --> AttrDark
  NL_Colorblind --> ColorblindMode
  MediaDark --> CssVars
  AttrDark --> CssVars
  ColorblindMode --> CssVars
```
Sources: `internal/gui/assets/app.css:2-124`

When `prefers-color-scheme: dark` is active and `:root` does not explicitly have `data-theme="light"`, the stylesheet re-assigns token variables to dark-themed hex codes [internal/gui/assets/app.css:54-89]. Similarly, explicit data attributes enforce theme selection regardless of system settings [internal/gui/assets/app.css:90-102].

Sources: `internal/gui/assets/app.css:2-124`

---

## 3. Platform-Specific Styling, Tray Panel & Window Visibility

Magpie serves different window contexts, including a macOS menu bar tray panel which sits on top of a frosted native view (`NSVisualEffectView`). Because a hidden window on macOS (`orderOut`) can keep drawing and consuming resources, the frontend monitors window visibility via `magpieWindowVisibility` in `internal/gui/assets/app.js` [internal/gui/assets/app.js:14-24]().

Window Visibility and Animation Pause Lifecycle:
```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    NL_Hide["Mac Window Hidden / OrderOut"]
    NL_Focus["Window Regains Focus"]
  end
  subgraph CodeEntitySpace ["Code Entity Space"]
    VisFunc["magpieWindowVisibility() [internal/gui/assets/app.js:14-24]"]
    DomClass["document.documentElement.classList [internal/gui/assets/app.js:17-18]"]
    AnimPause["html.magpie-out-of-sight * { animation-play-state: paused } [internal/gui/assets/app.css:136-139]"]
    SleepMode["html.magpie-asleep body { content-visibility: hidden } [internal/gui/assets/app.js:22]"]
  end
  NL_Hide --> VisFunc
  VisFunc --> DomClass
  DomClass --> AnimPause
  DomClass --> SleepMode
  NL_Focus --> VisFunc
```
Sources: `internal/gui/assets/app.js:14-24`, `internal/gui/assets/app.css:136-139`

- **User Selection (`user-select`)**: Content elements like paragraphs, preformatted blocks, code, and error hints allow text selection (`user-select: text`), while UI controls like buttons, labels, tabs, and menus explicitly disallow text selection (`user-select: none`).

Sources: `internal/gui/assets/app.js:14-24`, `internal/gui/assets/app.css:136-139`

---

## 4. Component Layout, Typography & Windows Platform Fonts

The layout baseline resets margins, disables text selection, enforces antialiasing (`-webkit-font-smoothing: antialiased`), and locks system cursor defaults across the body [internal/gui/assets/app.css:132-133](). 

- **Windows Font Stacks (`:root.win`)**: Configures native Windows text faces including `Segoe UI Variable Text` and Microsoft YaHei UI for Chinese rendering, alongside Cascadia Mono for monospace code blocks [internal/gui/assets/app.css:127-130]().

Sources: `internal/gui/assets/app.css:127-133`

---

## 5. Icon Assets & Inline SVG Integration

Magpie embeds icon definitions directly within `internal/gui/assets/index.html` using SVG definitions (`<svg>`, `<defs>`, `<use>`), allowing icons and UI components to scale natively and inherit styling attributes.

- **Favicon**: Registered as an SVG resource pointing to asset bundles.
- **Web App Manifest & Meta Tags**: Configures standalone mobile display options, apple touch icons, and theme color definitions for standalone PWA usage.

Sources: `internal/gui/assets/index.html:1-35`

---

# Page: Localization (i18n)

# Localization (i18n)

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
The localization (i18n) subsystem provides multi-language support for magpie's desktop GUI, web interface, and distribution sites. It handles language dictionaries, locale switching (`setLocale`), string interpolation (`t()`), and declarative DOM element translation via `data-t` attributes. English serves as the default language, with fallback mechanisms ensuring missing translations default gracefully to English.

Sources: `[internal/gui/assets/i18n.js:1-6]()`, `[internal/settings/settings.go:48-63]()`

---

## 1. I18N Dictionary & Structure
The localization dictionary is structured as a JavaScript object mapping language codes (such as `zh` for Simplified Chinese) to key-value pairs where keys represent the default English strings.

Key characteristics of the dictionary architecture include:
* **Default Language**: English strings act as native dictionary keys throughout `app.js` and HTML templates `[internal/gui/assets/i18n.js:1-6]()`.
* **Graceful Degradation**: Any missing key in a localized dictionary falls back to the default English string, allowing partially translated languages to remain functional `[internal/gui/assets/i18n.js:2-4]()`.
* **Variable Interpolation**: Dynamic slots using `{name}` syntax are dynamically populated at runtime `[internal/gui/assets/i18n.js:4]()`.

Title: "I18N Dictionary Lookup Flow"
```mermaid
graph TD
  subgraph "Natural_Language_Space"
    EnglishSourceString["EnglishSourceString"]
  end
  subgraph "Code_Entity_Space"
    I18NDictionary["I18NDictionary internal/gui/assets/i18n.js"]
    TranslatedString["TranslatedString"]
    FallbackToEnglishString["FallbackToEnglishString"]
    tFunction["t(str, vars)"]
    RenderedDOMElement["RenderedDOMElement"]
  end
  EnglishSourceString -->|LookupKey| I18NDictionary
  I18NDictionary -->|FoundInZh| TranslatedString
  I18NDictionary -->|MissingKey| FallbackToEnglishString
  TranslatedString --> tFunction
  FallbackToEnglishString --> tFunction
  tFunction --> RenderedDOMElement
```
Sources: `[internal/gui/assets/i18n.js:1-6]()`

---

## 2. Core Runtime Functions: `t()` and `setLocale`
The localization utility exposes runtime functions to manage active locales and translate strings:
* `setLocale(locale)`: Switches the active interface language and triggers a full UI re-render or attribute update `[internal/gui/assets/app.js:78-78]()`.
* `t(str, vars)`: Resolves a given English string `str` against the current active dictionary, replacing any `{var}` placeholders found in `vars` with their corresponding values `[internal/gui/assets/i18n.js:1-6]()`.

Title: "Runtime Localization Call Sequence"
```mermaid
sequenceDiagram
  participant UI as "internal/gui/assets/app.js"
  participant Engine as "internal/gui/assets/i18n.js"
  participant Dict as "I18N"

  UI->>Engine: setLocale("zh")
  Engine->>Engine: store activeLocale = "zh"
  UI->>Engine: t("Add {name}", {name: "provider"})
  Engine->>Dict: lookup "Add {name}" in zh
  Dict-->>Engine: return "添加 {name}"
  Engine->>Engine: interpolate "{name}" -> "provider"
  Engine-->>UI: return "添加 provider"
```
Sources: `[internal/gui/assets/i18n.js:1-6]`, `[internal/gui/assets/app.js:78-78]()`

---

## 3. Declarative Translation via `data-t` Attributes
To minimize imperative DOM manipulation for static interface texts, magpie uses `data-t` attributes embedded directly in HTML elements (`[internal/gui/assets/index.html:1-33]()`). During initialization or language switching, the renderer scans for `data-t` attributes and updates `textContent` or `placeholder` values using the translated string.

Title: "Declarative Translation Architecture"
```mermaid
graph LR
  subgraph "Natural_Language_Space"
    UIStaticText["UIStaticText"]
  end
  subgraph "Code_Entity_Space"
    DOMScanner["DOMScanner internal/gui/assets/app.js"]
    TFunc["t(str, vars) internal/gui/assets/i18n.js"]
  end
  UIStaticText --> DOMScanner
  DOMScanner --> TFunc
  TFunc -->|ResultTranslation| UIStaticText
```
Sources: `[internal/gui/assets/index.html:1-33]`, `[internal/gui/assets/i18n.js:1-6]()`

---

## 4. Site & Documentation i18n
Beyond the desktop GUI, magpie's web distribution site (`site/`) incorporates parallel localization dictionaries (`site/i18n.js`) to serve landing pages and installation instructions in multiple languages (such as English, Simplified Chinese, and Japanese), synchronized with client-side OS and browser language preferences.

Title: "Site and Worker Translation Mapping"
```mermaid
graph TD
  subgraph "Natural_Language_Space"
    BrowserLocale["BrowserLocale"]
  end
  subgraph "Code_Entity_Space"
    BrowserRequest["BrowserRequest site/worker.js"]
    SiteI18N["SiteI18N site/i18n.js"]
    IndexHTML["IndexHTML site/public/index.html"]
  end
  BrowserLocale --> BrowserRequest
  BrowserRequest --> SiteI18N
  SiteI18N --> IndexHTML
```
Sources: `[site/worker.js]()`, `[site/i18n.js]()`

---

# Page: Tray, Quota Badges & Frontend Test Harness

# Tray, Quota Badges & Frontend Test Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/davsync/davsync_test.go](internal/davsync/davsync_test.go)
- [internal/gui/assets/traywindows.js](internal/gui/assets/traywindows.js)
- [internal/gui/tests/api-key-usage.test.cjs](internal/gui/tests/api-key-usage.test.cjs)
- [internal/gui/tests/connect-address-kept.test.cjs](internal/gui/tests/connect-address-kept.test.cjs)
- [internal/gui/tests/currency-provider.test.cjs](internal/gui/tests/currency-provider.test.cjs)
- [internal/gui/tests/currency.test.cjs](internal/gui/tests/currency.test.cjs)
- [internal/gui/tests/ledger-cache-unknown.test.cjs](internal/gui/tests/ledger-cache-unknown.test.cjs)
- [internal/gui/tests/mobile-web.test.cjs](internal/gui/tests/mobile-web.test.cjs)
- [internal/gui/tests/panel-currency-provider.test.cjs](internal/gui/tests/panel-currency-provider.test.cjs)
- [internal/gui/tests/panel-units-follow.test.cjs](internal/gui/tests/panel-units-follow.test.cjs)
- [internal/gui/tests/proto-menu-overflow.test.cjs](internal/gui/tests/proto-menu-overflow.test.cjs)
- [internal/gui/tests/routing-credits.test.cjs](internal/gui/tests/routing-credits.test.cjs)
- [internal/gui/tests/tray-inuse.test.cjs](internal/gui/tests/tray-inuse.test.cjs)
- [internal/gui/tests/tray-totals.test.cjs](internal/gui/tests/tray-totals.test.cjs)
- [internal/gui/tests/tray-usages.test.cjs](internal/gui/tests/tray-usages.test.cjs)
- [internal/gui/tests/usage-accounts.test.cjs](internal/gui/tests/usage-accounts.test.cjs)
- [internal/gui/tests/usage-ledger-chart.test.cjs](internal/gui/tests/usage-ledger-chart.test.cjs)
- [internal/gui/traycolumns_darwin_test.go](internal/gui/traycolumns_darwin_test.go)
- [internal/gui/trayidle_test.go](internal/gui/trayidle_test.go)
- [internal/gui/traynumber_test.go](internal/gui/traynumber_test.go)
- [internal/gui/traytip_lang_test.go](internal/gui/traytip_lang_test.go)
- [internal/gui/trayusage.go](internal/gui/trayusage.go)
- [internal/gui/trayusage_columns_test.go](internal/gui/trayusage_columns_test.go)
- [internal/gui/trayusage_nocost_test.go](internal/gui/trayusage_nocost_test.go)
- [internal/gui/trayusage_pick_test.go](internal/gui/trayusage_pick_test.go)
- [internal/gui/trayusage_shared_test.go](internal/gui/trayusage_shared_test.go)
- [internal/gui/trayusage_test.go](internal/gui/trayusage_test.go)
- [internal/gui/trayusage_total_test.go](internal/gui/trayusage_total_test.go)
- [internal/gui/trayusage_tray.go](internal/gui/trayusage_tray.go)
- [internal/gui/traywindows_darwin_test.go](internal/gui/traywindows_darwin_test.go)

</details>



## Purpose and Scope
This page covers the implementation of Magpie's native menu-bar tray integration (`internal/gui/trayusage.go`, `internal/gui/trayusage_tray.go`) [internal/gui/trayusage.go:1-38](), [internal/gui/trayusage_tray.go:1-22](), quota badges, settings management via `internal/gui/assets/traywindows.js`, tray flap interactions, and the Node.js/Playwright-based frontend test harness conventions located in `internal/gui/tests/` [internal/gui/tests/mobile-web.test.cjs:1-20](), [internal/gui/tests/tray-usages.test.cjs:1-15]().

---

## 1. Tray Usage, Quota Badges & Calculations (`trayusage.go`)

Magpie polls subscription quotas and usage metrics to render real-time summary cards and badges in the system menu bar or tray tooltips [internal/gui/trayusage.go:23-38]().

### Core Logic & Data Structures
- **`SubscriptionQuota` & `QuotaWindow`**: Represent active vendor subscriptions, associated user accounts, and individual rate-limit or time windows [internal/gui/trayusage.go:42-47]().
- **`trayWindows`**: Filters quota windows to exclude on-demand spending or single-model constraints, sorting them by span duration to display the shortest interval first [internal/gui/trayusage.go:56-76]().
- **`trayChoices`**: Gathers all viable count-based windows for user configuration (`settings.TrayWindows`), distinguishing between unpicked base windows and optional extra pools [internal/gui/trayusage.go:169-186]().

```mermaid
graph TD
    sub["Natural Language Space"] -->|Poll Vendor Quota| code1["provider.SubscriptionQuota"]
    code1 --> code2["internal/gui/trayusage.go:trayWindows()"]
    code2 --> code3["internal/gui/trayusage.go:trayChoices()"]
    code3 --> code4["settings.TrayWindows Configuration Storage"]

    style sub fill:#fff,stroke:#000,stroke-width:1px
    style code1 fill:#fff,stroke:#000,stroke-width:1px
    style code2 fill:#fff,stroke:#000,stroke-width:1px
    style code3 fill:#fff,stroke:#000,stroke-width:1px
    style code4 fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `internal/gui/trayusage.go`

---

## 2. Tray Flap & Native Menu Bar Integration (`trayusage_tray.go`)

The background routine `watchTrayUsage()` coordinates tray display loops, refreshing card views, and updating tooltip strings (`trayIdleTip`) based on daily totals and interval settings [internal/gui/trayusage_tray.go:22-35]().

### Polling & Event Triggers
- **`provider.OnSubscriptionUsage`**: Triggers immediate tray state updates when new cached subscription figures become available [internal/gui/trayusage_tray.go:32-32]().
- **`provider.OnServedMoved`**: Re-evaluates cards when the active agent changes or switches user accounts [internal/gui/trayusage_tray.go:35-35]().
- **`events.Windows.SystemThemeChanged`**: Re-renders tray number figures on Windows systems when switching between dark and light themes [internal/gui/trayusage_tray.go:37-39]().

### Cell Click Dispatching
When a user clicks a tray cell element, `onTrayCellClick` invokes application-level dispatch [internal/gui/trayusage_tray.go:41-43]().
- If `settings.Shared().Tray == "window"`, it calls `h.ShowMain(quotaView(id))` to open the main settings window focused on the selected quota view [internal/gui/trayusage_tray.go:160-162]().
- Otherwise, it queries the panel window (`h.panelWin()`), executing injection scripts (`panelQuotaJS(id)`) prior to toggling the tray panel [internal/gui/trayusage_tray.go:164-168]().

```mermaid
graph TD
    sub["Natural Language Space"] -->|User Clicks Tray Cell| code1["internal/gui/trayusage_tray.go:onTrayCellClick()"]
    code1 --> code2["internal/gui/trayusage_tray.go:trayCellClick()"]
    code2 --> code3["internal/gui/trayusage_tray.go:ShowMain()"]
    code2 --> code4["internal/gui/trayusage_tray.go:togglePanel()"]

    style sub fill:#fff,stroke:#000,stroke-width:1px
    style code1 fill:#fff,stroke:#000,stroke-width:1px
    style code2 fill:#fff,stroke:#000,stroke-width:1px
    style code3 fill:#fff,stroke:#000,stroke-width:1px
    style code4 fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `internal/gui/trayusage_tray.go`

---

## 3. Frontend Settings Management (`traywindows.js`)

Frontend components for menu-bar configurations are implemented in `internal/gui/assets/traywindows.js`, which is dynamically loaded when a menu bar card is active [internal/gui/assets/traywindows.js:1-3]().

### Key Functions
- **`window.trayWindowsRow`**: Renders settings rows for configuring which quota windows are exposed on specific subscription cards in the menu bar [internal/gui/assets/traywindows.js:9-42]().
- **`trayClaudeRow` & `anthropicMark`**: Handles custom branding options for Claude cards, toggling between standard Claude colors and the Anthropic `A\` mark (`settings.TrayAnthropicMark`) [internal/gui/assets/traywindows.js:44-71]().

Sources: `internal/gui/assets/traywindows.js`

---

## 4. Frontend Test Harness Conventions (`internal/gui/tests/`)

Magpie utilizes a Node.js-based test suite using native test runners (`node:test`) and Playwright (`chromium`, `webkit`) to validate UI layout, localizations, and interactive behaviors without requiring a running Go backend [internal/gui/tests/mobile-web.test.cjs:1-17](), [internal/gui/tests/tray-usages.test.cjs:1-14]().

### Harness Architecture & API Faking
Tests intercept network requests using Playwright's `page.route("**/*", server)` to supply mocked API payloads for state, providers, quotas, and historical usage logs [internal/gui/tests/mobile-web.test.cjs:80-106](), [internal/gui/tests/tray-usages.test.cjs:42-65]().

### Key Test Suites
| Test Suite File | Description |
| :--- | :--- |
| `mobile-web.test.cjs` | Validates mobile and desktop layouts, localized strings, agent pickers, and baseline screenshot comparisons across ref tags [internal/gui/tests/mobile-web.test.cjs:1-53](). |
| `usage-ledger-chart.test.cjs` | Tests usage trend charts, multi-dimensional filtering (by provider, agent, or model), and metric summaries [internal/gui/tests/usage-ledger-chart.test.cjs:1-57](). |
| `currency.test.cjs` | Verifies currency toggles between USD and CNY using cached exchange rates and scroll-position stability [internal/gui/tests/currency.test.cjs:1-50](). |
| `tray-usages.test.cjs` | Validates multi-card menu-bar allowance selection, dropdown menus, and pill counter accuracy [internal/gui/tests/tray-usages.test.cjs:1-40](). |

Sources: `internal/gui/tests/mobile-web.test.cjs`, `internal/gui/tests/usage-ledger-chart.test.cjs`, `internal/gui/tests/currency.test.cjs`, `internal/gui/tests/tray-usages.test.cjs`

---

# Page: CLI & TUI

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

# Page: Command Router & Agent Commands

# Command Router & Agent Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/access/access.go](internal/access/access.go)
- [internal/access/issue.go](internal/access/issue.go)
- [internal/browsermcp/browsermcp.go](internal/browsermcp/browsermcp.go)
- [internal/browsermcp/browsermcp_test.go](internal/browsermcp/browsermcp_test.go)
- [internal/cli/gateway_keys_cli.go](internal/cli/gateway_keys_cli.go)
- [internal/cli/gateway_keys_cli_test.go](internal/cli/gateway_keys_cli_test.go)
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
- [internal/gui/assets/plugins/gateway/keys.js](internal/gui/assets/plugins/gateway/keys.js)
- [internal/gui/tests/fixtures/caller-keys.cjs](internal/gui/tests/fixtures/caller-keys.cjs)
- [internal/imagemcp/imagemcp.go](internal/imagemcp/imagemcp.go)
- [internal/imagemcp/imagemcp_test.go](internal/imagemcp/imagemcp_test.go)
- [internal/library/market.go](internal/library/market.go)
- [internal/library/market_test.go](internal/library/market_test.go)
- [internal/sessions/said_index.go](internal/sessions/said_index.go)
- [internal/sessions/said_text.go](internal/sessions/said_text.go)

</details>



## Purpose & Scope
This page details the command-line interface (CLI) entry point, argument parsing logic, subcommand routing, agent configuration mutation, model preferences CLI, gateway key management, web/app launch routines, service daemon installation, and the terminal user interface (TUI) for `magpie`. It explains how user inputs map to internal Go functions, how agent models and non-model fields are resolved, how web servers and gateway keys are initialized, and how background daemon services are managed.

---

## 1. CLI Entry Point & Argument Routing

The application entry point is located in `main.go`, which delegates directly to `cli.Main(version)` [main.go:25-28](). The command line logic is housed in `internal/cli/main.go`, where `run` acts as the primary command router [internal/cli/main.go:1-32](). 

Before executing any subcommand, `helpAsked(args)` examines arguments for `-h`, `--help`, or `help` anywhere in the list [internal/cli/help_cli.go:18-28](). If detected, it bypasses normal execution and prints command-specific usage definitions via `helpFor()` [internal/cli/help_cli.go:34-99]().

```mermaid
title "CLI Natural Language Routing to Code Entities"
graph TD
    subgraph "Natural_Language_Space"
        NL_App["magpie (app launch)"]
        NL_TUI["magpie tui"]
        NL_Web["magpie web --gateway"]
        NL_Daemon["magpie daemon install"]
    end

    subgraph "Code_Entity_Space"
        Main["main.go:main() [main.go:25]"] --> Run["cli.Main() [internal/cli/main.go:1]"]
        Run --> HelpCheck["helpAsked() [internal/cli/help_cli.go:18]"]
        HelpCheck -->|No Help| Router["run() [internal/cli/main.go:38]"]
        HelpCheck -->|Help Flag| HelpFor["helpFor() [internal/cli/help_cli.go:34]"]
        Router -->|No Args| GUIRun["runGUI()"]
        Router -->|tui| TUIRun["tui.Run() [internal/tui/tui.go:96]"]
        Router -->|web| WebCmd["webCmd() [internal/cli/web_cli.go:25]"]
        Router -->|daemon| DaemonCmd["daemonCmd() [internal/daemon/daemon.go:1]"]
    end

    NL_App --> Main
    NL_TUI --> Main
    NL_Web --> Main
    NL_Daemon --> Main
```
Sources: [main.go:25-28](), [internal/cli/main.go:1-32](), [internal/cli/help_cli.go:18-28]()

---

## 2. Agent Selection, Listing & Field Setting

When an argument does not match a registered top-level command, `run()` interprets it as an agent target and invokes `agent.Find(args[0])` [internal/agent/agents.go:49-116](). 

Once an agent is matched, subcommand branching occurs based on argument count:
* **Single Argument (`magpie claude`)**: Lists the agent configuration and its current field bindings [internal/cli/main.go:58-60]().
* **Two Arguments (`magpie claude default` or `magpie codex effort`)**: Displays specific field statuses or resets them to defaults [internal/cli/main.go:61-64]().
* **Three Arguments (`magpie claude deepseek/chat` or `magpie codex effort high`)**: Mutates target agent fields or model assignments atomically [internal/cli/main.go:60-62]().

```mermaid
title "Agent Mutation & Field Resolution Flow"
graph TD
    subgraph "Natural_Language_Space"
        NL_AgentSet["magpie claude deepseek/deepseek-chat"]
        NL_AgentInspect["magpie claude"]
    end

    subgraph "Code_Entity_Space"
        Run["run() [internal/cli/main.go:38]"] --> AgentFind["agent.Find() [internal/agent/agents.go:49]"]
        AgentFind --> LenCheck{"len(args)"}
        LenCheck -->|1 Arg| ListAgent["list([]*agent.Agent{a}, true) [internal/cli/main.go:147]"]
        LenCheck -->|3 Args| SetField["set(a, args[1], args[2]) [internal/cli/main.go:164]"]
        SetField --> FieldWrite["edit.SetJSON() [internal/edit/]"]
    end

    NL_AgentSet --> Run
    NL_AgentInspect --> Run
```
Sources: [internal/cli/main.go:45-105](), [internal/agent/agents.go:49-116]()

---

## 3. Model Configuration CLI (`model_cli.go`)

The `magpie model` subcommand (`modelCmd`) manages model metadata overrides, custom display names, reasoning levels (`efforts`), pricing parameters, context/output limits, and wire mapping names [internal/cli/help_cli.go:39-43]().

Operations include:
* `name`: Overrides model display handles globally across configuration ledgers.
* `efforts`: Constrains reasoning configuration profiles (`low`, `medium`, `high`).
* `price`: Configures token cost matrices per million tokens.
* `context` / `output`: Adjusts context limits per model identifier.

Sources: [internal/cli/help_cli.go:39-43]()

---

## 4. Gateway Keys & Access Management

Gateway keys secure multi-tenant or LAN-shared gateway instances. Managed via the `gateway-key` CLI primitives (`add`, `list`, `rotate`, `remove`, `issue`, `limits`), requests handled through `gatewayKeysTo()` [internal/cli/gateway_keys_cli.go:24-176]() validate incoming bearer or API tokens against the `access` package store [internal/access/access.go:28-184]().

Issued keys utilize the `sk-magpie-key-` prefix [internal/access/access.go:28](). Short-lived and bounded tokens can be provisioned programmatically via `IssueKey()` [internal/access/issue.go:83-181](), which enforces parent issuer boundaries, maximum Time-To-Live (TTL) constraints, and consumption caps.

```mermaid
title "Gateway Key Authentication & Issuance Pipeline"
graph TD
    subgraph "Natural_Language_Space"
        NL_AddKey["magpie gateway-key add Laptop"]
        NL_IssueKey["magpie gateway-key issue --ttl 24h"]
    end

    subgraph "Code_Entity_Space"
        CLI["gatewayKeysTo() [internal/cli/gateway_keys_cli.go:24]"] -->|add/rotate| AccessUpdate["access.Update() [internal/access/access.go]"]
        CLI -->|issue| IssueFn["access.IssueKey() [internal/access/issue.go:83]"]
        IssueFn --> ValidateIssuer["foldIssuer() / Bounds Check [internal/access/issue.go:117]"]
        ValidateIssuer --> SaveStore["save(keys) [internal/access/issue.go:177]"]
        AccessUpdate --> Authenticate["access.Authenticate() [internal/cli/gateway_keys_cli.go:41]"]
    end

    NL_AddKey --> CLI
    NL_IssueKey --> CLI
```
Sources: [internal/access/access.go:28-184](), [internal/cli/gateway_keys_cli.go:24-176](), [internal/access/issue.go:83-181]()

---

## 5. Web & App Launch (`web_cli.go`, `gui/web.go`)

The `magpie web` command (`webCmd`) launches the browser-based web dashboard alongside an embedded gateway server for headless or remote environments [internal/cli/main.go:52-57]().

CLI flags supported by `webCmd`:
* `--addr`: Binds the HTTP server to a specified host and port [internal/cli/main.go:52]()
* `--lan`: Exposes the dashboard and gateway across local network interfaces (`0.0.0.0`) [internal/cli/main.go:52]()
* `--no-open`: Prevents automatic default browser invocation [internal/cli/main.go:52]()
* `--gateway`: Operates in lightweight gateway mode without agent management panes [internal/cli/main.go:56]()

Authentication is handled via ephemeral tokens or `MAGPIE_WEB_KEY` environment variables [internal/cli/main.go:54]().

Sources: [internal/cli/main.go:52-57]()

---

## 6. Daemon & Service Installation (`daemon.go`, `daemon_cli.go`)

The `magpie daemon` subcommand manages background execution of `magpie serve` as native platform services (systemd user units on Linux, launch agents on macOS) [internal/cli/main.go:76-81]().

Commands provided:
* `install`: Registers, configures, and enables background user services.
* `uninstall`: Disables and removes service unit files.
* `start` / `stop` / `restart`: Controls service process lifecycles.
* `status`: Queries system managers for active state and process telemetry.

Sources: [internal/cli/main.go:76-81]()

---

# Page: Provider, Accounts & Import Commands

# Provider, Accounts & Import Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/accounts_cli.go](internal/cli/accounts_cli.go)
- [internal/gui/fetch_ticks_keys_test.go](internal/gui/fetch_ticks_keys_test.go)
- [internal/gui/importapps.go](internal/gui/importapps.go)
- [internal/gui/importapps_test.go](internal/gui/importapps_test.go)
- [internal/gui/tests/account-models-available.test.cjs](internal/gui/tests/account-models-available.test.cjs)
- [internal/gui/tests/account-models.test.cjs](internal/gui/tests/account-models.test.cjs)
- [internal/gui/tests/import-collision.test.cjs](internal/gui/tests/import-collision.test.cjs)
- [internal/gui/tests/import-opencode.test.cjs](internal/gui/tests/import-opencode.test.cjs)
- [internal/gui/tests/key-weight-fit.test.cjs](internal/gui/tests/key-weight-fit.test.cjs)
- [internal/gui/tests/login-import.test.cjs](internal/gui/tests/login-import.test.cjs)
- [internal/gui/tests/provider-discovery.test.cjs](internal/gui/tests/provider-discovery.test.cjs)
- [internal/plugin/plugin_off_listed_test.go](internal/plugin/plugin_off_listed_test.go)
- [internal/provider/import_codex.go](internal/provider/import_codex.go)
- [internal/provider/import_opencode.go](internal/provider/import_opencode.go)
- [internal/provider/import_opencode_test.go](internal/provider/import_opencode_test.go)
- [internal/provider/importapps.go](internal/provider/importapps.go)
- [internal/provider/importapps_reserved_test.go](internal/provider/importapps_reserved_test.go)
- [internal/provider/importapps_test.go](internal/provider/importapps_test.go)
- [internal/provider/importclaude_test.go](internal/provider/importclaude_test.go)
- [internal/provider/importurl.go](internal/provider/importurl.go)
- [internal/provider/importurl_test.go](internal/provider/importurl_test.go)
- [internal/provider/key_models_prefill.go](internal/provider/key_models_prefill.go)
- [internal/provider/key_models_prefill_test.go](internal/provider/key_models_prefill_test.go)
- [internal/provider/key_models_refresh.go](internal/provider/key_models_refresh.go)
- [internal/provider/key_models_refresh_test.go](internal/provider/key_models_refresh_test.go)
- [internal/provider/login_import.go](internal/provider/login_import.go)
- [internal/provider/login_import_codexbar_test.go](internal/provider/login_import_codexbar_test.go)
- [internal/provider/login_import_cswap_test.go](internal/provider/login_import_cswap_test.go)
- [internal/provider/login_import_test.go](internal/provider/login_import_test.go)
- [internal/provider/off_asked_nothing_test.go](internal/provider/off_asked_nothing_test.go)
- [internal/provider/testdata/cswap_0.29.0_export.json](internal/provider/testdata/cswap_0.29.0_export.json)

</details>



## Purpose and Scope

This page covers the command-line interface (CLI) surface, underlying persistence layers, and runtime logic for managing AI providers, subscription accounts, routing groups, quota reporting, and configuration imports (including `magpie://` links, third-party login tokens, and external app state discovery). It details `providers_cli.go` [internal/cli/providers_cli.go:28-94](), `accounts_cli.go` [internal/cli/accounts_cli.go:23-195](), `groups_cli.go`, quota reporting modules, link parsers (`internal/provider/importurl.go` [internal/provider/importurl.go:11-49]()), login importers (`internal/provider/login_import.go` [internal/provider/login_import.go:1-29]()), and app import pipelines (`internal/provider/importapps.go` [internal/provider/importapps.go:1-60](), `internal/gui/importapps.go` [internal/gui/importapps.go:12-25]()).

---

## 1. Provider Commands & Storage (`providers_cli.go`)

The CLI provides commands for listing configured providers, inspecting presets, testing provider connectivity, managing API keys, and updating exposed models [internal/cli/providers_cli.go:28-79]().

### Core Commands and Implementation
*   `magpie providers`: Lists configured providers, masked active keys, hosting status, exposed model counts, and routing mappings [internal/cli/providers_cli.go:29]().
*   `magpie presets`: Enumerates built-in vendor presets categorized by type (`vendor`, `relay`, `local`) [internal/cli/providers_cli.go:30]().
*   `magpie provider add <preset> <key>`: Adds a preset vendor or custom `k=v` pairs (`url`, `anthropic`, `responses`, `gemini`, `decide`, `key`, `models`, `catalog`, `icon`, `header.X-Foo`) [internal/cli/providers_cli.go:32-34]().
*   `magpie provider set <id> k=v…`: Modifies provider settings, including protocol behaviors like `codex=as-sent` or `user-agent=agent` [internal/cli/providers_cli.go:36-41]().
*   `magpie provider test <id>`: Sends a test request through each endpoint or model [internal/cli/providers_cli.go:76-78]().

Sources: [internal/cli/providers_cli.go:28-94]()

---

## 2. Accounts & Subscriptions (`accounts_cli.go`)

The `magpie accounts` subcommand manages remembered agent subscriptions, balance allowances, account switching, project mappings, and alias labeling [internal/cli/accounts_cli.go:23-29]().

### Account Command Routing
`accountsCmd` handles verb routing [internal/cli/accounts_cli.go:29-33]():
*   `magpie accounts [agent] [--json]`: Reports account states, plans, usage windows, and balances for supported agents (Claude Code, Codex, Gemini CLI, Antigravity, Zed, Factory, Xiaomi MiMo, Copilot, and plugins).
*   `magpie accounts add <agent>`: Initiates sign-in or device-code authorization flows (including GitHub Enterprise hosts via `--host`) [internal/cli/accounts_cli.go:33-156]().
*   `magpie accounts switch|forget <agent> <email>`: Switches the active account used by Magpie or forgets stored credentials [internal/cli/accounts_cli.go:33]().
*   `magpie accounts project <gemini|antigravity> <email> <project>`: Configures specific Google Cloud project IDs for Gemini or Antigravity accounts [internal/cli/accounts_cli.go:25]().
*   `magpie accounts alias <agent> <email> [<name>|--clear]`: Assigns local custom names to accounts without modifying vendor sign-ins [internal/cli/accounts_cli.go:26]().

Sources: [internal/cli/accounts_cli.go:23-195]()

---

## 3. Login Imports & Third-Party Credentials (`login_import.go`)

Magpie supports importing ChatGPT (Codex) and Claude accounts directly from configuration files generated by external tools rather than requiring fresh browser sign-ins [internal/provider/login_import.go:1-29]().

### Supported Formats and Parsing Pipeline
`parseLoginImport` handles multiple external data schemas:
*   **CLIProxyAPI / Cockpit Tools**: JSON objects containing type identifiers, tokens, and account IDs [internal/provider/login_import.go:4-10]().
*   **Codex CLI (`auth.json`)**: Nested token structures [internal/provider/login_import.go:6-7]().
*   **Claude Code (`.credentials.json`)**: OAuth structures under `claudeAiOauth` [internal/provider/login_import.go:7-8]().
*   **Sub2API & codexbar**: Array-based multi-account configuration exports [internal/provider/login_import.go:8-14]().
*   **claude-swap (`cswap`)**: Encrypted or raw JSON exports containing credential groups and aliases [internal/provider/login_import.go:14-17]().
*   **Bare Tokens & Setup-Tokens**: Raw lines or `CLAUDE_CODE_OAUTH_TOKEN` environment variables, including `sk-ant-oat` setup-tokens [internal/provider/login_import.go:17-20]().

ChatGPT tokens are verified and rotated via upstream token endpoints during import, whereas Claude tokens are preserved as-is [internal/provider/login_import.go:21-28]().

Sources: [internal/provider/login_import.go:1-120]()

---

## 4. Routing Groups CLI (`groups_cli.go`)

The `magpie groups` command surface manages routing groups, weighting models, and failover pools.

### Group Subcommands
*   `magpie groups`: Lists all configured routing groups, their selected routing mode (`smart`, `order`, `rotate`, `usage`, `pace`), and member pools [internal/cli/main.go:88-89]().
*   `magpie group add <name>`: Creates a new routing group with specified weighted fallback candidates [internal/cli/main.go:89]().
*   `magpie group set <name> <k=v…>`: Adjusts routing mode, affinity parameters, or pool members [internal/cli/main.go:90]().
*   `magpie group rm <name>`: Deletes an existing routing group [internal/cli/main.go:90]().

Sources: [internal/cli/main.go:88-90]()

---

## 5. Quotas, Balances & Key-Model Refreshing (`key_models_refresh.go`)

The quota CLI command and internal provider packages inspect subscription windows, plan quotas, and key balances [internal/provider/key_models_refresh.go:1-30]().

### Key-Level Model Tracking
*   `refreshKeyModels()` tracks model availability per individual API key (`AccountModels`), propagating gains and losses detected during live model catalog synchronization (`catalog.Live`) without overwriting user-configured overrides [internal/provider/key_models_refresh.go:56-157]().
*   `KeyListed()` queries model fingerprints to determine which models a specific key ref can access [internal/provider/key_models_refresh.go:166-184]().
*   `balanceSourceOf(p Provider)` determines endpoint URLs and parsing methods for checking API key balances across known hosts (DeepSeek, Kimi, OpenRouter, SiliconFlow, StepFun, Command Code, AiHubMix, and generic New-API/Sub2API relays) [internal/provider/importapps.go:1-50]().

Sources: [internal/provider/key_models_refresh.go:1-184](), [internal/provider/importapps.go:1-50]()

---

## 6. Importing Providers: `magpie://` Links & App Discovery

Magpie registers the `magpie://` URL scheme [internal/provider/importurl.go:50-51]() and provides local app discovery to bring over configurations from external tools (CC Switch, Alma, Claude Code settings, Codex config, and OpenCode auth files) [internal/provider/importapps.go:3-90](), [internal/provider/import_opencode.go:16-29]().

### URL Import Processing (`importurl.go`)
`ParseImport()` reads `magpie://import?preset=...&key=...` links or `ccswitch://` translation schemes [internal/provider/importurl.go:54-74]():
*   Resolves built-in presets or custom endpoints (`chat`, `responses`, `anthropic`, `gemini`, `decide`) [internal/provider/importurl.go:84-125]().
*   Validates keys against malformed inputs and prevents conflicting ID assignments with core agents [internal/provider/importurl.go:143-160]().
*   Configures balance checking endpoints safely (`linkBalance`) [internal/provider/importurl.go:171-173]().

### App Discovery & Import Pipeline (`importapps.go`)
`ImportSources()` scans configured paths for external application states, turning entries into `AppImport` structs [internal/provider/importapps.go:32-104]():
1.  **Source Scanning**: Iterates through known `appReaders` (`alma`, `agy`, `cc-switch`, `claude-code`, `codex`, `opencode`) [internal/provider/importapps.go:79-90]().
2.  **Settle & Match**: `settle()` matches imported items against existing providers in `providers.json`, labeling statuses as `"new"`, `"same"`, or `"taken"` [internal/provider/importapps.go:87-104]().
3.  **Import Execution**: `ImportFromApps(picks)` processes user selections, supporting modes like `"add"`, `"replace"`, or appending keys (`"key"`) to existing providers [internal/provider/importapps.go:130-182](). Opaque fingerprints (`importFingerprint`) generated via `internal/gui/importapps.go` [internal/gui/importapps.go:16-25]() allow the frontend UI to track dismissed candidate configurations securely.

Sources: [internal/provider/importurl.go:1-183](), [internal/provider/importapps.go:3-182](), [internal/gui/importapps.go:12-91]()

---

## 7. Architecture & Data Flow Diagrams

### Diagram 1: CLI Command Router to Subsystem Execution
Mapping user CLI invocation commands (`providers_cli.go`, `accounts_cli.go`) to internal provider and storage entities, bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
    UserCLI["User CLI Input"] --> Router["Command Router main.go"]
    
    Router -->|magpie providers| ProvCLI["providersCmd internal/cli/providers_cli.go"]
    Router -->|magpie accounts| AcctCLI["accountsCmd internal/cli/accounts_cli.go"]
    Router -->|magpie groups| GroupCLI["groupsCmd internal/cli/main.go"]
    Router -->|magpie quota| QuotaCLI["quotaCmd internal/cli/main.go"]
    
    ProvCLI --> ProvStore["provider.Save internal/provider"]
    AcctCLI --> AcctSwitch["provider.SwitchLogin internal/provider"]
    GroupCLI --> GroupStore["group.Save internal/gateway"]
    QuotaCLI --> QuotaRep["provider.QuotaReport internal/provider"]
    
    ProvStore --> Disk["providers.json"]
    AcctSwitch --> Disk
    GroupStore --> Disk
    QuotaRep --> VendorAPI["Vendor APIs"]

    subgraph "Code Entity Space"
        Router
        ProvCLI
        AcctCLI
        ProvStore
        AcctSwitch
    end
```
Sources: [internal/cli/providers_cli.go:28-94](), [internal/cli/accounts_cli.go:29-33]()

### Diagram 2: External App Discovery and Import Pipeline
Flow for scanning, fingerprinting, and importing external tool configurations, mapping discovery steps to Go routines.

```mermaid
graph TD
    Scan["ImportSources internal/provider/importapps.go"] --> Readers["appReaders internal/provider/importapps.go"]
    Readers --> Settle["settle internal/provider/importapps.go"]
    Settle --> Fingerprint["importFingerprint internal/gui/importapps.go"]
    Fingerprint --> GUIAPI["GET /api/importapps/discovery internal/gui/importapps.go"]
    GUIAPI --> UserPick["POST /api/importapps internal/gui/importapps.go"]
    UserPick --> ImportExec["ImportFromApps internal/provider/importapps.go"]
    ImportExec --> SaveStore["Save internal/provider"]
    
    subgraph "Code Entity Space"
        Scan
        Readers
        Settle
        ImportExec
    end
```
Sources: [internal/provider/importapps.go:32-182](), [internal/gui/importapps.go:27-85]()

### Diagram 3: Link Parsing & Login Import Pipeline
Bridging URL import schemas and login token files to internal provider state.

```mermaid
graph TD
    LinkInput["magpie:// Link"] --> ParseImp["ParseImport internal/provider/importurl.go"]
    ParseImp --> QueryTrans["importFromQuery internal/provider/importurl.go"]
    QueryTrans --> ProvSave["Save internal/provider"]
    
    FileInput["Credential File"] --> ParseLogin["parseLoginImport internal/provider/login_import.go"]
    ParseLogin --> TokenVerify["ImportLogins internal/provider/login_import.go"]
    TokenVerify --> LoginStore["Logins internal/provider"]

    subgraph "Code Entity Space"
        ParseImp
        QueryTrans
        ParseLogin
        TokenVerify
    end
```
Sources: [internal/provider/importurl.go:54-79](), [internal/provider/login_import.go:100-156]()

---

# Page: Usage & Update Commands

# Usage & Update Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/serve_follow.go](internal/cli/serve_follow.go)
- [internal/cli/serve_follow_test.go](internal/cli/serve_follow_test.go)
- [internal/cli/update_cli.go](internal/cli/update_cli.go)
- [internal/cli/update_find.go](internal/cli/update_find.go)
- [internal/cli/update_find_test.go](internal/cli/update_find_test.go)
- [internal/cli/update_restart_cli_test.go](internal/cli/update_restart_cli_test.go)
- [internal/gateway/restart.go](internal/gateway/restart.go)
- [internal/gateway/restart_test.go](internal/gateway/restart_test.go)
- [internal/gui/sessions_codex_test.go](internal/gui/sessions_codex_test.go)
- [internal/gui/update.go](internal/gui/update.go)
- [internal/gui/update_autorestart_test.go](internal/gui/update_autorestart_test.go)
- [internal/gui/update_beside.go](internal/gui/update_beside.go)
- [internal/gui/update_fresh_test.go](internal/gui/update_fresh_test.go)
- [internal/gui/update_notes_test.go](internal/gui/update_notes_test.go)
- [internal/gui/update_test.go](internal/gui/update_test.go)
- [internal/gui/update_wait.go](internal/gui/update_wait.go)
- [internal/gui/update_wait_test.go](internal/gui/update_wait_test.go)
- [internal/gui/usage.go](internal/gui/usage.go)
- [internal/provider/kiro_main_test.go](internal/provider/kiro_main_test.go)
- [internal/testenv/offline.go](internal/testenv/offline.go)
- [internal/testenv/offline_test.go](internal/testenv/offline_test.go)
- [internal/update/update.go](internal/update/update.go)
- [internal/usage/agy_match_test.go](internal/usage/agy_match_test.go)
- [internal/usage/block_price.go](internal/usage/block_price.go)
- [internal/usage/block_price_test.go](internal/usage/block_price_test.go)
- [internal/usage/codex_actors.go](internal/usage/codex_actors.go)
- [internal/usage/codex_actors_test.go](internal/usage/codex_actors_test.go)
- [internal/usage/codex_effort_shared_test.go](internal/usage/codex_effort_shared_test.go)
- [internal/usage/codex_fold_ids_test.go](internal/usage/codex_fold_ids_test.go)
- [internal/usage/codex_identity.go](internal/usage/codex_identity.go)
- [internal/usage/codex_identity_test.go](internal/usage/codex_identity_test.go)
- [internal/usage/codex_pairs_ids_test.go](internal/usage/codex_pairs_ids_test.go)
- [internal/usage/ledger.go](internal/usage/ledger.go)
- [internal/usage/ledger_test.go](internal/usage/ledger_test.go)
- [internal/usage/main_test.go](internal/usage/main_test.go)
- [internal/usage/match_chunks.go](internal/usage/match_chunks.go)
- [internal/usage/match_chunks_test.go](internal/usage/match_chunks_test.go)
- [internal/usage/pack_archive_test.go](internal/usage/pack_archive_test.go)
- [internal/usage/pair_bench_test.go](internal/usage/pair_bench_test.go)
- [internal/usage/pair_scratch_test.go](internal/usage/pair_scratch_test.go)
- [internal/usage/refset.go](internal/usage/refset.go)
- [internal/usage/refset_test.go](internal/usage/refset_test.go)
- [internal/usage/request_build_share.go](internal/usage/request_build_share.go)
- [internal/usage/request_build_share_test.go](internal/usage/request_build_share_test.go)
- [internal/usage/request_page.go](internal/usage/request_page.go)
- [internal/usage/request_page_test.go](internal/usage/request_page_test.go)
- [internal/usage/request_snapshot.go](internal/usage/request_snapshot.go)
- [internal/usage/row_shape_test.go](internal/usage/row_shape_test.go)
- [internal/usage/usage.go](internal/usage/usage.go)
- [internal/usage/usage_test.go](internal/usage/usage_test.go)

</details>



## Purpose & Scope
This page details the implementation of usage accounting, cost estimation, session transcript management, currency rate conversions, and self-update routines exposed via the command-line interface (`usage_cli.go`, `sessions_cli.go`, `update_cli.go`) and their underlying backend engines (`internal/usage`, `internal/sessions`, `internal/update`, `internal/gui`) [usage_cli.go:1-45]().

---

## 1. Usage & Sessions CLI Subsystem (`usage_cli.go`, `sessions_cli.go`, `internal/usage`)

The command-line interface for usage reporting handles token usage and cost accounting across different time spans and dimensions [usage_cli.go:39-45](), while `sessions_cli.go` exposes transcripts, call statistics, and rollups per agent session.

### Key Functions and Data Flow
- **`usageCmd` & `usageTo`**: These functions parse flags such as `--csv` and `--account <name>`, alongside period specifiers (`today`/`day`, `7d`/`week`, `30d`/`month`, `all`) [usage_cli.go:43-77]().
- **Currency Conversion**: `loadCostCurrency()` fetches exchange rates from internal packages when the currency is set to CNY, relying on cached data [usage_cli.go:26-36]().
- **Summary Rendering**: `printUsage()` compiles totals for input/output tokens, cache read/write, reasoning, and time-to-first-token (TTFT) performance metrics, breaking them down into ranked tables for active agents, models, upstream keys, subscription accounts, gateway keys, and sessions [usage_cli.go:113-198]().
- **Sessions CLI (`sessions_cli.go`)**: Reads transcript readers across supported agents (`claude`, `codex`, `pi`, `droid`, `cursor`, `workbuddy`), displaying historical calls, session stats, and rollups.

```mermaid
graph TD
  UserCommand["UserCommand: magpie usage [--csv --account] [period]"] --> usageTo["usageTo(out, args) [usage_cli.go:47]"]
  usageTo --> loadCostCurrency["loadCostCurrency() [usage_cli.go:29]"]
  loadCostCurrency --> Summarize["stats.Summarize(period) [internal/usage]"]
  Summarize --> Direct["stats.Direct(period) [internal/usage]"]
  Direct --> printUsage["printUsage(out, s, title, names) [usage_cli.go:113]"]
  printUsage --> TerminalTables["Terminal Tables (Agents, Models, Accounts, Sessions)"]

  SessionsCommand["UserCommand: magpie sessions [agent]"] --> sessionsCmd["sessionsCmd(args) [sessions_cli.go]"]
  sessionsCmd --> FindCall["sessions.FindCall() [internal/sessions]"]
  FindCall --> printSessions["printSessions(out, transcripts)"]
```
*Diagram: Natural Language Space to Code Entity Space mapping for Usage and Sessions CLI.*
Sources: [usage_cli.go:26-198](), [sessions_cli.go:1-100]()

---

## 2. Usage Ledger, Token Accounting & Cost Estimation (`internal/usage`, `request_page.go`)

Underpinning the CLI summaries is the `internal/usage` package, which logs every gateway interaction into a JSON-lines log file and materializes query pages.

### Data Structures and Caching
- **`Record` Struct**: Captures the state of a single model invocation, including `Operation`, `RouteID`, `Agent`, `Provider`, `ProviderKeyID`, `ProviderAccount`, `Model`, `Requested`, `Served`, token volumes (`Input`, `Output`, `CacheRead`, `CacheWrite`, `Reasoning`), timing metrics (`Millis`, `TTFT`, `FirstText`, `Sent`), and status codes [internal/usage/usage.go:24-132]().
- **`Filter` Struct**: Narrows queries by day, caller key, route ID, model, agent, provider, purpose, account, failure status, query string, and computer node [internal/usage/ledger.go:90-123]().
- **`RequestPage` & Request Caching**: Bounded memory cache storing packed row chunks (`packedRow`, `rowChunk`) to serve high-performance UI and CLI data slices without repeatedly decoding raw JSON-lines logs [internal/usage/request_page.go:36-76](). S2 compression is utilized for block snapshots to maximize decoding speed across historical logs [internal/usage/request_snapshot.go:1-21]().

```mermaid
graph TD
  GatewayRequest["Gateway Request / Session Log"] --> Append["Append(Record) [internal/usage/usage.go:24]"]
  Append --> LogFile["usage.jsonl Log File"]
  LogFile --> QueryPage["QueryPage(period, filter, offset, limit) [internal/usage/request_page.go:30]"]
  QueryPage --> RequestCache["requestCache [internal/usage/request_page.go:184]"]
  RequestCache --> PackedSerialization["packedRow / rowChunk Serialization"]
  PackedSerialization --> ReturnPage["RequestPage Returned to CLI / GUI"]
```
*Diagram: Data flow for usage ledger logging and request page caching.*
Sources: [internal/usage/usage.go:24-132](), [internal/usage/request_page.go:36-192](), [internal/usage/request_snapshot.go:1-21]()

---

## 3. Update CLI & Self-Update Subsystem (`update_cli.go`, `internal/update`, `internal/gui/update.go`)

The self-update subsystem coordinates version checking, asset hashing verification, binary replacement, and daemonized automatic checks.

### Key Commands and Mechanics
- **`updateCmd`**: Orchestrates update execution with optional `--proxy` and `--mirror` parameters extracted by flag parsers [update_cli.go:86-121]().
- **Release Feed & Version Comparison**: Queries `update.Latest(ctx)` against remote endpoints, comparing semantic versions and verifying asset signatures [internal/update/update.go:44-145]().
- **Platform-Specific Installation**:
  - **macOS Bundles**: Stages the `.zip` archive via staging methods, validates permissions and code signing, and executes an atomic replacement [internal/update/update.go:1-10]().
  - **Binaries (Linux/Windows)**: Replaces the standalone binary executable safely via underlying replace routines [internal/update/update.go:1-10]().
- **Background Daemon (`internal/gui/update.go`)**: The `updater` struct background loop checks for updates at regular intervals, respecting user settings (`settings.UpdateEvery`, `settings.NoAutoUpdate`) and safely waiting for active gateway requests to drain before restarting [internal/gui/update.go:32-122]().

```mermaid
graph TD
  UserCommandUpdate["UserCommand: magpie update [--proxy --mirror]"] --> updateCmd["updateCmd(args) [update_cli.go:120]"]
  updateCmd --> Latest["update.Latest(ctx) [internal/update/update.go:132]"]
  Latest --> VersionCheck{"Version Comparison & Release Verification"}
  VersionCheck -- "New Version Available" --> BundleCheck{"Is macOS App Bundle?"}
  BundleCheck -- "Yes" --> StageInstall["Stage & Install Bundle"]
  BundleCheck -- "No" --> ReplaceBinary["Replace Standalone Binary"]
  VersionCheck -- "Up to Date / Source Build" --> ExitStatus["Print Status / Exit"]
  
  DaemonStart["updater start loop [internal/gui/update.go:101]"] --> PeriodicCheck["Periodic checkByClock() [internal/gui/update.go:63]"]
  PeriodicCheck --> DownloadAsset["Download & Stage Update Asset"]
  DownloadAsset --> WaitIdle["Wait for Gateway Idle State"]
  WaitIdle --> RestartApp["Restart into New Version"]
```
*Diagram: Natural Language Space to Code Entity Space mapping for Update and Self-Update Subsystem.*
Sources: [update_cli.go:86-191](), [internal/update/update.go:44-145](), [internal/gui/update.go:32-122]()

---

# Page: Terminal UI

# Terminal UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gui/tests/usage-checkin.test.cjs](internal/gui/tests/usage-checkin.test.cjs)
- [internal/profile/profile.go](internal/profile/profile.go)
- [internal/profile/profile_test.go](internal/profile/profile_test.go)
- [internal/provider/checkin.go](internal/provider/checkin.go)
- [internal/provider/checkin_unreadable_test.go](internal/provider/checkin_unreadable_test.go)
- [internal/provider/minimax_checkin.go](internal/provider/minimax_checkin.go)
- [internal/provider/minimax_checkin_test.go](internal/provider/minimax_checkin_test.go)
- [internal/provider/plugin_checkin.go](internal/provider/plugin_checkin.go)
- [internal/provider/plugin_checkin_test.go](internal/provider/plugin_checkin_test.go)
- [internal/provider/qoder_checkin.go](internal/provider/qoder_checkin.go)
- [internal/provider/qoder_checkin_test.go](internal/provider/qoder_checkin_test.go)
- [internal/provider/trae_checkin.go](internal/provider/trae_checkin.go)
- [internal/provider/trae_checkin_test.go](internal/provider/trae_checkin_test.go)
- [internal/provider/workbuddy_checkin.go](internal/provider/workbuddy_checkin.go)
- [internal/provider/workbuddy_checkin_test.go](internal/provider/workbuddy_checkin_test.go)
- [internal/tui/checkin_test.go](internal/tui/checkin_test.go)
- [internal/tui/custom_provider_test.go](internal/tui/custom_provider_test.go)
- [internal/tui/pages.go](internal/tui/pages.go)
- [internal/tui/remote_magpie_test.go](internal/tui/remote_magpie_test.go)
- [internal/tui/tui.go](internal/tui/tui.go)
- [internal/tui/tui_test.go](internal/tui/tui_test.go)
- [internal/tui/usage_test.go](internal/tui/usage_test.go)

</details>



## Purpose and Scope
The `internal/tui` package implements an interactive terminal user interface for magpie using the `bubbletea` framework (`github.com/charmbracelet/bubbletea`) [internal/tui/tui.go:1-28](). It provides terminal-based management for local AI agents, provider credentials, routing groups, usage monitoring, session transcripts, and library assets [internal/tui/tui.go:1-5]() via `Run()` [internal/tui/tui.go:156-174]() and `newModel()` [internal/tui/tui.go:183-189](). This page details the core navigation model, page renderers, routing view implementations, check-in integrations, and data flows.

Sources: [internal/tui/tui.go:1-189](), [internal/tui/pages.go:1-40]()

---

## Navigation Model & State Machine
The core application state is represented by the `model` struct [internal/tui/tui.go:92-143]() which tracks active view modes (`mode`) [internal/tui/tui.go:60-69]() and pagination targets (`page`) [internal/tui/pages.go:30-39](). The top-level navigation permits switching between six distinct views using numerical keys `1` through `6` [internal/tui/tui.go:1-5]():
1. `agents` (`pageAgents`) [internal/tui/pages.go:33]()
2. `providers` (`pageProviders`) [internal/tui/pages.go:34]()
3. `routing` (`pageGroups`) [internal/tui/pages.go:35]()
4. `usage` (`pageUsage`) [internal/tui/pages.go:36]()
5. `sessions` (`pageSessions`) [internal/tui/pages.go:37]()
6. `library` (`pageLibrary`) [internal/tui/pages.go:38]()

```mermaid
graph TD
    subgraph "Natural Language Space: Terminal Navigation"
        A["Agent List View"]
        B["Provider Credentials View"]
        C["Routing Groups View"]
        D["Usage Ledger View"]
        E["Sessions Transcripts View"]
        F["Library & MCP View"]
    end

    subgraph "Code Entity Space: internal/tui"
        M["model struct\n(internal/tui/tui.go:92-143)"]
        PAG["page enum\n(pageAgents, pageProviders, pageGroups,\npageUsage, pageSessions, pageLibrary)\n(internal/tui/pages.go:30-39)"]
        MOD["mode enum\n(modeList, modePick, modeProfiles,\nmodeName, modeAsk, modeGroup)\n(internal/tui/tui.go:60-69)"]
        UPD["Run() / newModel()\n(internal/tui/tui.go:156-189)"]
    end

    A -->|"Key 1"| PAG
    B -->|"Key 2"| PAG
    C -->|"Key 3"| PAG
    D -->|"Key 4"| PAG
    E -->|"Key 5"| PAG
    F -->|"Key 6"| PAG

    PAG --> M
    MOD --> M
    UPD --> M
```
Sources: [internal/tui/tui.go:60-189](), [internal/tui/pages.go:30-39]()

The `model` tracks inputs via `picker` structs for dynamic search selection and `ask` structs for text prompts [internal/tui/tui.go:71-90](), [internal/tui/pages.go:43-50](). Pressing `esc` reverts current input modes back to `modeList` or standard list navigation using `back` [internal/tui/tui.go:110-113]().

Sources: [internal/tui/tui.go:71-113](), [internal/tui/pages.go:43-50]()

---

## Routing View & Intent Routing Integration
The routing view (`internal/tui/routing.go`) renders routing groups, governing model order, fallback behaviors, and weighted routing metrics. Users can configure rule-based intent routing by declaring match conditions (`tokens`, `intent`, `classifier`) that select specific upstream models for an agent's turn start [internal/tui/tui_test.go:133-172]().

```mermaid
graph TD
    subgraph "Natural Language Space: Routing & Rules"
        RG["Routing Group Configuration"]
        MR["Member Model Selection"]
        CR["Intent Classifier Assignment"]
    end

    subgraph "Code Entity Space: gateway & tui"
        GV["reloadGroups()\n(internal/tui/routing.go:21-41)"]
        SG["saveGroup()\n(internal/tui/routing.go:125-139)"]
        RF["ruleKey()\n(internal/gateway/rules.go:139-143)"]
        RH["RuleHit struct\n(internal/gateway/rules.go:27-81)"]
        CLS["classify()\n(internal/gateway/classify.go:152-173)"]
    end

    RG --> GV
    GV --> SG
    SG --> RF
    RF --> RH
    RH --> CLS
```
Sources: [internal/tui/routing.go:21-139](), [internal/gateway/rules.go:27-143](), [internal/gateway/classify.go:152-173]()

When a request enters the gateway, rule evaluation inspects conversation state, message attributes, and token counters against `provider.Rule` definitions, attaching a `RuleHit` trace object and leveraging classifier models when intents are evaluated [internal/gateway/rules.go:27-81](), [internal/gateway/classify.go:53-87]().

Sources: [internal/gateway/rules.go:27-81](), [internal/gateway/classify.go:53-87]()

---

## Sessions View & Usage Analytics
The sessions view processes underlying JSONL transcript logs from supported AI coding agents (Claude Code, Codex, Pi, Droid, Cursor, WorkBuddy) via the `internal/sessions` package [internal/tui/tui.go:20-28](), [internal/tui/tui.go:130-147](). 

The TUI allows filtering transcripts by:
- Time period (`usage.Period`, default week) [internal/tui/tui.go:126]()
- Target model (`smodel`) [internal/tui/tui.go:137]()
- Working directory (`sfolder`) [internal/tui/tui.go:138]()
- Cost estimation vs token metrics (`scost`) [internal/tui/tui.go:139]()

Session stats and session lists are aggregated in `sessions.Stats` and rendered dynamically inside the terminal interface [internal/tui/tui.go:135-141]().

Sources: [internal/tui/tui.go:126-141]()

---

## Provider Management & Check-In Flows
The providers view (`pageProviders`) displays configured AI provider endpoints, keys, unlisted status, and connection health [internal/tui/pages.go:34](), [internal/tui/pages.go:58-221](). 

Features include:
- **Balance Probing**: `balancesCmd()` queries vendor endpoints concurrently using timeout contexts [internal/tui/pages.go:67-96]().
- **Credential & Key Management**: Handled via `updateProviders()`, allowing interactive entry of API keys or custom base addresses [internal/tui/pages.go:99-221]().
- **Integration with Subscriptions & Daily Check-Ins**: Coordinates account verification, check-in runners (`checkiner`), and outcome tracking (`WorkBuddyCheckin`) across providers and plugins [internal/provider/checkin.go:27-60](), [internal/provider/workbuddy_checkin.go:101-140]().

Sources: [internal/tui/pages.go:58-221](), [internal/provider/checkin.go:27-60](), [internal/provider/workbuddy_checkin.go:101-140]()

---

# Page: Platform Services

# Platform Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/serve_follow.go](internal/cli/serve_follow.go)
- [internal/cli/serve_follow_test.go](internal/cli/serve_follow_test.go)
- [internal/cli/update_cli.go](internal/cli/update_cli.go)
- [internal/cli/update_find.go](internal/cli/update_find.go)
- [internal/cli/update_find_test.go](internal/cli/update_find_test.go)
- [internal/cli/update_restart_cli_test.go](internal/cli/update_restart_cli_test.go)
- [internal/gateway/restart.go](internal/gateway/restart.go)
- [internal/gateway/restart_test.go](internal/gateway/restart_test.go)
- [internal/gui/update.go](internal/gui/update.go)
- [internal/gui/update_autorestart_test.go](internal/gui/update_autorestart_test.go)
- [internal/gui/update_beside.go](internal/gui/update_beside.go)
- [internal/gui/update_fresh_test.go](internal/gui/update_fresh_test.go)
- [internal/gui/update_notes_test.go](internal/gui/update_notes_test.go)
- [internal/gui/update_test.go](internal/gui/update_test.go)
- [internal/gui/update_wait.go](internal/gui/update_wait.go)
- [internal/gui/update_wait_test.go](internal/gui/update_wait_test.go)
- [internal/netproxy/boot_test.go](internal/netproxy/boot_test.go)
- [internal/netproxy/desktop.go](internal/netproxy/desktop.go)
- [internal/netproxy/desktop_test.go](internal/netproxy/desktop_test.go)
- [internal/netproxy/netproxy.go](internal/netproxy/netproxy.go)
- [internal/netproxy/netproxy_test.go](internal/netproxy/netproxy_test.go)
- [internal/netproxy/scutil.go](internal/netproxy/scutil.go)
- [internal/netproxy/stuckread_test.go](internal/netproxy/stuckread_test.go)
- [internal/netproxy/system_darwin.go](internal/netproxy/system_darwin.go)
- [internal/netproxy/system_linux.go](internal/netproxy/system_linux.go)
- [internal/netproxy/system_linux_test.go](internal/netproxy/system_linux_test.go)
- [internal/netproxy/system_other.go](internal/netproxy/system_other.go)
- [internal/netproxy/system_windows.go](internal/netproxy/system_windows.go)
- [internal/netproxy/windows.go](internal/netproxy/windows.go)
- [internal/update/update.go](internal/update/update.go)

</details>



Magpie implements a set of cross-cross-cutting host services that manage user preferences, resolve network proxy configurations, handle application self-updates, support cloud synchronization/backups, and provide miscellaneous host utilities. These services operate independently of the local HTTP gateway and desktop GUI, providing foundational infrastructure across CLI, TUI, and desktop environments.

For detailed specifications, see the child pages:
- [Settings Persistence](#12.1) — settings.json schema, validation, migration, lightweight mode, app directories ([internal/appdir/appdir.go]()), shortcuts/autostart.
- [Network Proxy Detection](#12.2) — [internal/netproxy/netproxy.go](): scutil on macOS, Windows registry, generic fallback, LAN and IPv4 fallback.
- [Self-Update](#12.3) — [internal/update/update.go]() download, CLI shim paths, process handoff, rollback on Windows, release notes, GUI restart flow.
- [Backup & Cloud Sync (WebDAV/S3)](#12.4) — internal/davsync and internal/backup: config snapshots, WebDAV/S3 remotes, usage sync, conflict handling, webdav_cli and GUI backup.
- [Misc Host Utilities](#12.5) — awake (sleep prevention), fonts, filememo, redact, steady, omarchy widget, stats, source, proc helpers.

Title: Platform Services Subsystem Architecture
```mermaid
graph TD
  PS["PlatformServices"] --> ST["settings.Load\ninternal/settings/settings.go"]
  PS --> AD["appdir.Resolve\ninternal/appdir/appdir.go"]
  PS --> NP["netproxy.Func\ninternal/netproxy/netproxy.go"]
  PS --> UP["update.LatestIn\ninternal/update/update.go"]
  PS --> BK["backup.Export\ninternal/backup"]
  ST --> SJSON["settings.json"]
  AD --> DDIR["appdirPath"]
```
Sources: [internal/settings/settings.go:1-20](), [internal/netproxy/netproxy.go:77-92](), [internal/update/update.go:137-140]()

---

## 12.1 Settings Persistence

The settings subsystem manages persistent user configurations, including UI themes, localization, currency choices, warm-up policies, and masking rules. Settings are serialized to disk inside the standard XDG configuration directory or portable data folder (`settings.json`). The module provides automatic fallback to default configurations when fields are omitted, validates allowed theme values, currency types (`usd`, `cny`), and handles legacy data migrations from older installation paths via [internal/settings/settings.go]() and [internal/appdir/appdir.go]().

For details, see [Settings Persistence](#12.1).

Title: Settings Persistence Flow
```mermaid
graph TD
  MIG["settings.Load()\ninternal/settings/settings.go"] --> CHK["settings.LoadChecked()\ninternal/settings/settings.go"]
  CHK --> |"Valid"| MERGE["settings.Merge()\ninternal/settings/settings.go"]
  MERGE --> SAVE["settings.Save()\ninternal/settings/settings.go"]
  SAVE --> DISK["Write settings.json"]
```
Sources: [internal/settings/settings.go:1-50](), [internal/appdir/appdir.go:1-30]()

---

## 12.2 Network Proxy Detection

Magpie includes a dedicated network proxy detection package ([internal/netproxy/netproxy.go]()) that queries underlying operating system settings to route outbound requests correctly when users operate behind corporate or local proxies. On macOS, it inspects system configurations using `scutil`; on Windows, it reads proxy parameters directly from the system registry; and it provides generic environment variable fallbacks for cross-platform compatibility through functions like `netproxy.Func` [internal/netproxy/netproxy.go:77-92]() and proxy chaining via `netproxy.With` [internal/netproxy/netproxy.go:129-147]().

For details, see [Network Proxy Detection](#12.2).

Title: Network Proxy Routing Pipeline
```mermaid
graph TD
  REQ["http.Request"] --> HELD["netproxy.Held\ninternal/netproxy/netproxy.go"]
  HELD --> |"No Hold"| LOOP["netproxy.loopback\ninternal/netproxy/netproxy.go"]
  LOOP --> |"External"| CHC["netproxy.choiceOf\ninternal/netproxy/netproxy.go"]
  CHC --> |"Global or Custom"| FOR["netproxy.For\ninternal/netproxy/netproxy.go"]
  FOR --> PROXY["URL Proxy Result"]
```
Sources: [internal/netproxy/netproxy.go:77-92](), [internal/netproxy/netproxy_test.go:81-118]()

---

## 12.3 Self-Update

The self-update subsystem ([internal/update/update.go]() and [internal/gui/update.go]()) enables Magpie binaries to update themselves in place. It handles checking remote release channels via `update.LatestIn` [internal/update/update.go:137-140](), securely downloading binary updates through `fileClient` [internal/update/update.go:95-99](), executing process handoffs, and signaling the desktop graphical interface to restart cleanly upon completion while honoring active gateway request drains (`restartDrain`) [internal/gui/update_wait.go:27-31]().

For details, see [Self-Update](#12.3).

Title: Self Update and Release Resolution Flow
```mermaid
graph TD
  CHK["update.Latest\ninternal/update/update.go"] --> FEED["update.Feed\ninternal/update/update.go"]
  FEED --> CLI["update.client\ninternal/update/update.go"]
  CLI --> REL["update.Release struct"]
  REL --> UGR["updater.check\ninternal/gui/update.go"]
  UGR --> WAIT["updater.waitIdle\ninternal/gui/update_wait.go"]
```
Sources: [internal/update/update.go:49-54](), [internal/update/update.go:132-133](), [internal/gui/update_wait.go:98-118]()

---

## 12.4 Backup & Cloud Sync (WebDAV/S3)

The backup and synchronization subsystem (`internal/davsync` and `internal/backup`) manages configuration snapshots, remote synchronization via WebDAV or S3 storage backends, usage statistics sync, and conflict resolution policies. It supports CLI commands (`webdav_cli`) as well as desktop GUI backup operations.

For details, see [Backup & Cloud Sync (WebDAV/S3)](#12.4).

Sources: [internal/cli/settings_parity_test.go:182-198]()

---

## 12.5 Misc Host Utilities

Magpie hosts various platform-level utilities including sleep prevention (`awake`), font loading, file memoization (`internal/filememo`), log/data redaction (`internal/redact`), steady state tracking, UI widgets, and usage statistics.

For details, see [Misc Host Utilities](#12.5).

Sources: [internal/cli/settings_parity_test.go:182-198]()

---

# Page: Settings Persistence

# Settings Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-routing.md](docs/subsystems/gateway-routing.md)
- [docs/subsystems/gui-shell.md](docs/subsystems/gui-shell.md)
- [docs/subsystems/providers-accounts.md](docs/subsystems/providers-accounts.md)
- [internal/cli/providers_cli.go](internal/cli/providers_cli.go)
- [internal/cli/settings_parity_test.go](internal/cli/settings_parity_test.go)
- [internal/gateway/codex_backend.go](internal/gateway/codex_backend.go)
- [internal/gateway/codex_backend_test.go](internal/gateway/codex_backend_test.go)
- [internal/gateway/cors.go](internal/gateway/cors.go)
- [internal/gateway/cors_test.go](internal/gateway/cors_test.go)
- [internal/gateway/fallback.go](internal/gateway/fallback.go)
- [internal/gateway/gateway.go](internal/gateway/gateway.go)
- [internal/gateway/key_limit.go](internal/gateway/key_limit.go)
- [internal/gateway/key_slots.go](internal/gateway/key_slots.go)
- [internal/gateway/key_slots_test.go](internal/gateway/key_slots_test.go)
- [internal/gateway/lan.go](internal/gateway/lan.go)
- [internal/gateway/lan_test.go](internal/gateway/lan_test.go)
- [internal/gateway/oneport.go](internal/gateway/oneport.go)
- [internal/gateway/readonly.go](internal/gateway/readonly.go)
- [internal/gateway/readonly_test.go](internal/gateway/readonly_test.go)
- [internal/gateway/realtime.go](internal/gateway/realtime.go)
- [internal/gateway/realtime_test.go](internal/gateway/realtime_test.go)
- [internal/gateway/routing.go](internal/gateway/routing.go)
- [internal/gateway/trace.go](internal/gateway/trace.go)
- [internal/gui/api.go](internal/gui/api.go)
- [internal/gui/app.go](internal/gui/app.go)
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
- [internal/gui/assets/wincap.js](internal/gui/assets/wincap.js)
- [internal/gui/core_budget_test.go](internal/gui/core_budget_test.go)
- [internal/gui/groups.go](internal/gui/groups.go)
- [internal/gui/lightweight.go](internal/gui/lightweight.go)
- [internal/gui/mainwindow.go](internal/gui/mainwindow.go)
- [internal/gui/mainwindow_test.go](internal/gui/mainwindow_test.go)
- [internal/gui/providers.go](internal/gui/providers.go)
- [internal/gui/settings_keep_test.go](internal/gui/settings_keep_test.go)
- [internal/gui/tests/README.md](internal/gui/tests/README.md)
- [internal/gui/tests/brand.test.cjs](internal/gui/tests/brand.test.cjs)
- [internal/gui/tests/cors-origins.test.cjs](internal/gui/tests/cors-origins.test.cjs)
- [internal/gui/tests/header-centre.test.cjs](internal/gui/tests/header-centre.test.cjs)
- [internal/gui/tests/old-webkit.test.cjs](internal/gui/tests/old-webkit.test.cjs)
- [internal/gui/web.go](internal/gui/web.go)
- [internal/gui/web_test.go](internal/gui/web_test.go)
- [internal/provider/group.go](internal/provider/group.go)
- [internal/provider/provider.go](internal/provider/provider.go)
- [internal/provider/routing.go](internal/provider/routing.go)
- [internal/settings/origins.go](internal/settings/origins.go)
- [internal/settings/origins_test.go](internal/settings/origins_test.go)
- [internal/settings/settings.go](internal/settings/settings.go)
- [internal/settingsapi/settingsapi.go](internal/settingsapi/settingsapi.go)

</details>



## Purpose and Scope
This page details the technical implementation of settings persistence within `magpie`. It covers the configuration schema (`settings.json`), validation and normalization rules, the `internal/appdir` resolution logic for standard XDG paths and portable modes, device-scoped lightweight mode settings, legacy migration routines from older builds, and system integrations such as shortcuts and autostart capabilities [internal/settings/settings.go:1-135](), [internal/appdir/appdir.go:1-32](), [internal/gui/lightweight.go:1-192]().

---

## 1. Settings Schema and Data Model
The configuration data model is anchored by the `Settings` struct defined in `internal/settings/settings.go`. It manages user preferences for theme appearance, localization language, tray click behavior, currency display, session terminal, warmup schedules, text sizing, redaction rules, and custom network proxy routing [internal/settings/settings.go:38-135]().

```go
type Settings struct {
	Theme string `json:"theme,omitempty"` // system | light | dark
	Lang  string `json:"lang,omitempty"`  // system | en | zh
	Tray  string `json:"tray,omitempty"`  // panel | window
	// SessionTerminal is the Mac app that opens a resumed session, by bundle id.
	SessionTerminal string `json:"sessionTerminal,omitempty"`
	Currency        string `json:"currency,omitempty"`
	ChineseUnits    bool   `json:"chineseUnits,omitempty"`
	Dock            bool   `json:"dock,omitempty"`
	DockWindow      bool   `json:"dockWindow,omitempty"`
	Proxy           string `json:"proxy,omitempty"`
	OTel  OTel   `json:"otel,omitempty"`
	GitHubToken string         `json:"githubToken,omitempty"`
	Redact         bool            `json:"redact,omitempty"`
	RedactPersonal bool            `json:"redactPersonal,omitempty"`
	RedactKinds    map[string]bool `json:"redactKinds,omitempty"`
	RedactWords    []string        `json:"redactWords,omitempty"`
	RedactRules    []redact.Rule   `json:"redactRules,omitempty"`
	LAN    bool   `json:"lan,omitempty"`
	LANKey string `json:"lanKey,omitempty"`
	Port int `json:"port,omitempty"`
	Lightweight bool `json:"lightweight,omitempty"`
	Window      []int  `json:"window,omitempty"`
	WindowMaximised bool `json:"windowMaximised,omitempty"`
}
```

### Data Flow: Settings Processing & Persistence
```mermaid
graph TD
    subgraph "API Layer"
        API_GET["GET /api/settings<br/>internal/gui/api.go"]
        API_POST["POST /api/settings<br/>internal/gui/api.go"]
        API_STATE["settingsState()<br/>internal/gui/api.go"]
    end

    subgraph "Settings Subsystem"
        Load["settings.Load()<br/>internal/settings/settings.go"]
        Save["settings.Save()<br/>internal/settings/settings.go"]
        Normal["Settings.normal()<br/>internal/settings/settings.go"]
        PathFn["settings.Path()<br/>internal/settings/settings.go"]
    end

    subgraph "Filesystem"
        JSONFile["settings.json"]
    end

    API_GET --> API_STATE --> Load
    Load --> PathFn --> JSONFile
    API_POST --> Save --> Normal --> PathFn --> JSONFile
```
Title: Settings Processing and Persistence Flow
Sources: [internal/gui/api.go:73-190](), [internal/settings/settings.go:20-135]()

---

## 2. App Directories & Portable Mode (`internal/appdir`)
The `internal/appdir` package determines where `magpie` stores its configuration, caches, and WebView profiles [internal/appdir/appdir.go:1-32](). It supports two distinct operating modes:

1. **Installed Mode**: Relies on standard XDG environment variables (`XDG_CONFIG_HOME`, `XDG_CACHE_HOME`), falling back to `~/.config/magpie` and `~/.cache/magpie`.
2. **Portable Mode**: Triggered when a `data` folder or a `.portable` marker file exists beside the executable or inside portable distribution roots. In portable mode, all configuration and caches are kept locally inside the `data` directory.

### App Directory Resolution Flow (Natural Language to Code Space)
```mermaid
graph TD
    subgraph "Code Entity Space"
        Resolve["appdir.Resolve()<br/>internal/appdir/appdir.go"]
        Portable["appdir.Portable()<br/>internal/appdir/appdir.go"]
        Beside["appdir.Beside()<br/>internal/appdir/appdir.go"]
        Installed["appdir.installed()<br/>internal/appdir/appdir.go"]
    end

    subgraph "Filesystem Inspection"
        CheckMarker["Check for .portable marker<br/>internal/appdir/appdir.go"]
        CheckDataFolder["Check for data/ directory<br/>internal/appdir/appdir.go"]
        CheckShared["Check shared folder /Applications<br/>internal/appdir/appdir.go"]
    end

    subgraph "Storage Targets"
        PortableDir["data/ (Portable Root)"]
        XDGDir["~/.config/magpie (XDG Root)"]
    end

    Resolve --> Beside
    Beside --> CheckMarker
    Beside --> CheckDataFolder
    CheckMarker --> PortableDir
    CheckDataFolder --> CheckShared
    CheckShared -->|"Not Shared / Valid"| PortableDir
    SharedFail["Shared Folder & Existing Installed Files"] --> Installed
    Installed --> XDGDir
```
Title: App Directory Resolution Flow
Sources: [internal/appdir/appdir.go:1-188]()

---

## 3. Validation, Normalization, and Lightweight Mode
Before writing data to disk, configuration updates undergo rigorous validation and normalization rules. 

- **Theme & Language**: Validated against permitted lists (`system`, `light`, `dark`).
- **Redaction Rules**: Compiled and verified via `redact.Rule` validation; invalid patterns abort the save operation without mutating active files [internal/settings/settings_keep_test.go:19-56]().
- **Lightweight Mode & Device-Specific State**: Fields such as `Lightweight`, `Window`, and `WindowMaximised` capture device-specific graphical state. In `lightweight.go`, closed windows are pruned periodically to free resources when lightweight mode is enabled [internal/gui/lightweight.go:183-192]().

Sources: [internal/gui/lightweight.go:183-192](), [internal/settings/settings_keep_test.go:19-56]()

---

## 4. Migration & File Path Resolution
Configuration files are accessed through helpers that resolve absolute paths on the underlying filesystem. `settings.Path()` resolves `settings.json` relative to the configured app directory. Furthermore, legacy configuration properties are automatically detected and normalized during `settings.Load()` to maintain backwards compatibility across version upgrades. Handlers ensure that corrupted configuration writes do not overwrite valid existing settings files, preserving backup integrity [internal/settings/settings_keep_test.go:19-56]().

Sources: [internal/settings/settings_keep_test.go:19-56]()

---

## 5. Shortcuts, Autostart, and System Integrations
Integration with host operating systems includes autostart configuration (`internal/autostart`) and CLI command registration (`update.AddCLI`) [internal/gui/api.go:114-132](). These services register system-level hooks or startup scripts to ensure background gateway availability when requested by user preferences.

### System Integration Flow
```mermaid
graph TD
    subgraph "Host OS Integration"
        API_CLI["POST /api/cli<br/>internal/gui/api.go"]
        AddCLI["update.AddCLI()<br/>internal/update/update.go"]
        AutoStart["internal/autostart"]
    end

    subgraph "Configuration Plane"
        SettingsLoad["settings.Load()"]
        SettingsSave["settings.Save()"]
    end

    API_CLI --> AddCLI
    AddCLI --> SettingsLoad
    SettingsLoad --> SettingsSave
```
Title: System Integration and CLI Registration Flow
Sources: [internal/gui/api.go:114-132](), [internal/autostart]()

---

## 6. Summary of Key Functions and Structs

| Entity Type | Identifier | Location | Role |
| :--- | :--- | :--- | :--- |
| Struct | `Settings` | `internal/settings/settings.go:38-135` | Core preferences schema holding themes, localization, and toggles. |
| Function | `Load()` | `internal/settings/settings.go` | Reads and normalizes settings from `settings.json`. |
| Function | `Save()` | `internal/settings/settings.go` | Validates constraints and writes JSON data atomically to disk. |
| Function | `appdir.Portable()` | `internal/appdir/appdir.go` | Resolves portable data storage root if present. |
| Function | `lighten()` | `internal/gui/lightweight.go:183-192` | Prunes closed webview windows under lightweight mode. |

Sources: [internal/settings/settings.go:38-135](), [internal/appdir/appdir.go:1-188](), [internal/gui/lightweight.go:183-192]()

---

# Page: Network Proxy Detection

# Network Proxy Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/netproxy/boot_test.go](internal/netproxy/boot_test.go)
- [internal/netproxy/desktop.go](internal/netproxy/desktop.go)
- [internal/netproxy/desktop_test.go](internal/netproxy/desktop_test.go)
- [internal/netproxy/netproxy.go](internal/netproxy/netproxy.go)
- [internal/netproxy/netproxy_test.go](internal/netproxy/netproxy_test.go)
- [internal/netproxy/scutil.go](internal/netproxy/scutil.go)
- [internal/netproxy/stuckread_test.go](internal/netproxy/stuckread_test.go)
- [internal/netproxy/system_darwin.go](internal/netproxy/system_darwin.go)
- [internal/netproxy/system_linux.go](internal/netproxy/system_linux.go)
- [internal/netproxy/system_linux_test.go](internal/netproxy/system_linux_test.go)
- [internal/netproxy/system_other.go](internal/netproxy/system_other.go)
- [internal/netproxy/system_windows.go](internal/netproxy/system_windows.go)
- [internal/netproxy/windows.go](internal/netproxy/windows.go)

</details>



## Purpose and Scope

The `internal/netproxy` package manages outgoing proxy resolution for Magpie's internal HTTP client when communicating with LLM providers and model APIs `[internal/netproxy/netproxy.go:1-11]`. Desktop applications launched via the macOS Dock or Windows Start Menu do not inherit terminal environment variables such as `HTTPS_PROXY`. To solve this, `internal/netproxy` inspects Magpie configuration settings, environment variables, OS-level system proxy configurations (such as macOS `scutil`, the Windows Registry, Linux GNOME `gsettings`, and KDE `kioslaverc`), local network (LAN) destinations, and network-level IPv4 fallbacks.

Sources: `[internal/netproxy/netproxy.go:1-11]()`

---

## Resolution Precedence, Dispatch, and Context (`With`)

When an HTTP request is dispatched, `netproxy.Func` intercepts requests via `http.DefaultTransport` `[internal/netproxy/netproxy.go:27-34]`. Loopback addresses (`localhost` or `127.0.0.1`) are explicitly excluded from proxying `[internal/netproxy/netproxy.go:77-83]()`.

The resolution order follows a strict hierarchy defined in `Func` `[internal/netproxy/netproxy.go:77-92]`:
1. **Per-Provider Context (`With`)**: If a request context specifies an explicit proxy choice via `netproxy.With`, that choice is used unless set to `"direct"` `[internal/netproxy/netproxy.go:74-86]`, `[internal/netproxy/netproxy.go:129-147]()`.
2. **Magpie Settings & Global Choice**: If a custom proxy string is defined in configuration settings or via context, it takes precedence. If set to `"direct"`, proxying is disabled entirely `[internal/netproxy/netproxy.go:84-86]()`.
3. **System Proxy & Environment**: Standard environment variables and OS system proxy settings (`System()`) are queried through `For(req.URL)` `[internal/netproxy/netproxy.go:87-91]()`.
4. **LAN Bypass**: Even if a global proxy is active, hosts identified as residing on the user's local area network (`onLAN`) bypass the proxy and connect directly `[internal/netproxy/netproxy.go:88-90]()`.

To isolate connection reuse and handle per-provider custom proxies, `Dispatch` wraps the base `http.Transport` to maintain dedicated sub-transports mapped to distinct proxy addresses `[internal/netproxy/netproxy.go:29-44]()`.

Diagram: Proxy Resolution Flow
```mermaid
graph TD
    Req[""HTTPRequest""] --> Func[""netproxy.Func(req)""]
    Func --> Loop{"'loopback(req.URL.Hostname())'"}
    Loop -- "Yes" --> Direct[""DirectConnection(nil)""]
    Loop -- "No" --> Choice{"'choiceOf(req.Context())'"}
    Choice -- "Has Choice" --> ForChoice["'forChoice(c)'"]
    Choice -- "Empty" --> ForFunc["'netproxy.For(req.URL)'"]
    ForFunc --> Settings{"'settings.Load().Proxy'"}
    Settings -- "direct" --> Direct
    Settings -- "Custom URL" --> Parse["'netproxy.Parse(s)'"]
    Settings -- "Empty" --> SysProxy["'netproxy.System()'"]
    SysProxy --> LAN{"'onLAN(host)'"}
    LAN -- "Yes" --> Direct
    LAN -- "No" --> SysURL[""ProxyURL""]

    sub1[""Code Entity Space: netproxy.go""]
    style sub1 fill:none,stroke:none
```

Sources: `[internal/netproxy/netproxy.go:27-92]()`, `[internal/netproxy/netproxy.go:129-160]()`

---

## Platform-Specific System Proxy Detection

Magpie abstracts platform-specific proxy retrieval using build constraints (`//go:build`) and dedicated helper routines.

### macOS Implementation (`scutil`)
On macOS, `system()` executes the `scutil --proxy` command to query the dynamic store dictionary utilized by CFNetwork `[internal/netproxy/system_darwin.go:1-5]()`.
* `parseScutil` parses the key-value dictionary output `[internal/netproxy/scutil.go:29-35]()`.
* Evaluation precedence selects **HTTPS** over **HTTP** over **SOCKS** `[internal/netproxy/scutil.go:66-71]()`.
* The `ExceptionsList` array is extracted into `Proxy.Bypass` `[internal/netproxy/scutil.go:33-43]()`.

### Windows Registry Implementation
On Windows, `system()` opens the `Software\Microsoft\Windows\CurrentVersion\Internet Settings` registry key under `CURRENT_USER` `[internal/netproxy/system_windows.go:12-17]()`.
* It checks the `ProxyEnable` DWORD value `[internal/netproxy/system_windows.go:18-20]()`.
* It reads `ProxyServer` and `ProxyOverride` strings `[internal/netproxy/system_windows.go:21-26]()`.
* `parseWindows` handles both single host-port configurations and protocol-delimited configuration strings (e.g., `http=127.0.0.1:1;https=127.0.0.1:2`) and parses bypass lists `[internal/netproxy/windows.go:9-41]()`.

### Linux Desktop Implementation
On Linux, `system()` checks the desktop environment via `XDG_CURRENT_DESKTOP` to route between KDE (`kioslaverc`) and GNOME/Cinnamon/MATE (`gsettings`) `[internal/netproxy/system_linux.go:18-38]()`.
* `parseGsettings` reads `gsettings list-recursively org.gnome.system.proxy` when mode is set to `'manual'` `[internal/netproxy/desktop.go:16-47]()`.
* `parseKioslaverc` reads KDE's `kioslaverc` config file under `[Proxy Settings]` when `ProxyType=1` `[internal/netproxy/desktop.go:49-95]()`.

### Generic Fallback
On other operating systems (`!darwin && !windows && !linux`), `system()` returns an empty `Proxy` struct, relying solely on environment variables and manual settings `[internal/netproxy/system_other.go:1-6]()`.

Diagram: Platform Proxy Dispatch
```mermaid
graph TD
    SysCall[""PlatformSystemProxy""] --> BuildTag{"'BuildConstraints'"}
    BuildTag -- "darwin" --> DarwinSys["'system_darwin.go:system()'"]
    DarwinSys --> ScutilExec["'exec.Command(\"scutil\", \"--proxy\")'"]
    ScutilExec --> ParseScutil["'netproxy.parseScutil(out)'"]
    
    BuildTag -- "windows" --> WinSys["'system_windows.go:system()'"]
    WinSys --> RegOpen["'registry.OpenKey(InternetSettings)'"]
    RegOpen --> ParseWin["'netproxy.parseWindows(server, override)'"]

    BuildTag -- "linux" --> LinuxSys["'system_linux.go:system()'"]
    LinuxSys --> KDECheck{"'XDG_CURRENT_DESKTOP contains KDE'"}
    KDECheck -- "Yes" --> ParseKDE["'parseKioslaverc()'"]
    KDECheck -- "No" --> ParseGnome["'gnome(): gsettings list-recursively'"]

    BuildTag -- "other" --> OtherSys["'system_other.go:system()'"]
    OtherSys --> EmptyProxy["'ReturnEmptyProxy'"]

    sub2[""Code Entity Space: Platform Handlers""]
    style sub2 fill:none,stroke:none
```

Sources: `[internal/netproxy/scutil.go:1-73]()`, `[internal/netproxy/system_darwin.go:1-5]()`, `[internal/netproxy/system_windows.go:1-27]()`, `[internal/netproxy/system_other.go:1-6]()`, `[internal/netproxy/windows.go:1-41]()`, `[internal/netproxy/system_linux.go:1-38]`, `[internal/netproxy/desktop.go:1-109]()`

---

## LAN Bypass and Local Network Detection (`lan.go`)

To prevent proxy errors when reaching local resources (such as another Magpie instance running on the local network or a NAS-hosted Ollama server), `netproxy` validates hostnames against local network criteria via `onLAN` `[internal/netproxy/netproxy.go:88-90]()`.

* **IP Criteria**: Validates whether an IP address is private (`ip.IsPrivate()`), link-local (`ip.IsLinkLocalUnicast()`), loopback (`ip.IsLoopback()`), or carrier-grade NAT ranges.
* **Domain Criteria**: Automatically matches any host ending in `.local`.
* **DNS Resolution & Caching**: Resolves hostnames with a tight timeout to prevent blocking requests, caching results with a 1-minute TTL to avoid repeated DNS queries.

Sources: `[internal/netproxy/netproxy.go:88-90]()`, `[internal/netproxy/netproxy_test.go:81-118]()`

---

## IPv4 Fallback, HTTP/2 Health, and Resilience

Where a tunneling proxy captures all traffic but fails to route IPv6 packets correctly, connection attempts to dual-stack endpoints can hang or terminate abruptly. `netproxy` incorporates mechanisms to handle stuck reads and ensure robust connection fallbacks.
* **HTTP/2 Health and Ping Budgets**: Configures `HTTP2Health` with `SendPingTimeout` and `PingTimeout` to proactively detect dead or silent proxy tunnels (`PingAfter`, `PingWait`) `[internal/netproxy/netproxy.go:34-72]()`.
* **Stuck Read Protection**: Tool executions such as `scutil` are bound by `toolWait` (defaulting to 10 seconds) to prevent hanging system proxy reads from locking out concurrent HTTP requests `[internal/netproxy/scutil.go:12-27]()`.
* **Cache Resilience**: Failed or slow system proxy reads fall back to previously cached proxy states so that requests are never indefinitely blocked by unresponsive system configuration tools `[internal/netproxy/stuckread_test.go:129-167]()`.

Sources: `[internal/netproxy/netproxy.go:34-72]()`, `[internal/netproxy/scutil.go:12-27]()`, `[internal/netproxy/stuckread_test.go:129-167]()`

---

## Bypass Matching and Caching

System proxy results are cached via `sysCache` with a TTL to avoid expensive shell commands or registry queries on every network request `[internal/netproxy/netproxy_test.go:87-88]()`.

Bypass exception evaluation supports:
* **`<local>`**: Matches dotless hostnames (internal server names without periods).
* **Wildcards & Suffixes**: Matches patterns starting with `*.` or `.` (e.g., `*.corp` or `.corp`).
* **Exact Matches**: Direct case-insensitive string equality against the request hostname.

Sources: `[internal/netproxy/netproxy_test.go:75-97]()`

---

# Page: Self-Update

# Self-Update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/serve_follow.go](internal/cli/serve_follow.go)
- [internal/cli/serve_follow_test.go](internal/cli/serve_follow_test.go)
- [internal/cli/update_cli.go](internal/cli/update_cli.go)
- [internal/cli/update_find.go](internal/cli/update_find.go)
- [internal/cli/update_find_test.go](internal/cli/update_find_test.go)
- [internal/cli/update_restart_cli_test.go](internal/cli/update_restart_cli_test.go)
- [internal/gateway/restart.go](internal/gateway/restart.go)
- [internal/gateway/restart_test.go](internal/gateway/restart_test.go)
- [internal/gui/update.go](internal/gui/update.go)
- [internal/gui/update_autorestart_test.go](internal/gui/update_autorestart_test.go)
- [internal/gui/update_beside.go](internal/gui/update_beside.go)
- [internal/gui/update_fresh_test.go](internal/gui/update_fresh_test.go)
- [internal/gui/update_notes_test.go](internal/gui/update_notes_test.go)
- [internal/gui/update_test.go](internal/gui/update_test.go)
- [internal/gui/update_wait.go](internal/gui/update_wait.go)
- [internal/gui/update_wait_test.go](internal/gui/update_wait_test.go)
- [internal/update/update.go](internal/update/update.go)

</details>



## Purpose and Scope

The self-update subsystem manages live version inspection, secure asset downloading with resume/retry capabilities and progress reporting, signature verification, GitHub API route fallbacks, staging of application bundles or binaries, CLI shim paths, process handoff, rollback mechanisms on Windows, release notes internationalization, and desktop GUI restart flows. It spans backend platform utilities in `internal/update/`, desktop integration logic in `internal/gui/update.go`, `internal/gui/update_wait.go`, `internal/gui/update_beside.go`, command-line routines in `internal/cli/update_cli.go`, and background daemon follow loops in `internal/cli/serve_follow.go`.

---

## 1. Release Feed & Version Logic

The updater discovers new releases by querying an update feed endpoint, parsing semantic version strings, and validating whether the running build is eligible for automated upgrades.

* **Feed Resolution**: `update.Feed()` inspects the `MAGPIE_UPDATE_FEED` environment variable, falling back to `https://usemagpie.ai/api/latest` [internal/update/update.go:47-54]().
* **Release Inspection**: `update.LatestIn()` executes an HTTP `GET` request with context, decoding the response into a `Release` struct containing version metadata (`Version`), markdown notes (`Notes`), release page URLs (`URL`), and asset definitions (`Assets`) mapping filenames to cryptographic hashes and download sizes [internal/update/update.go:57-64](), [internal/update/update.go:137-139]().
* **Stable & Alternate Channels**: `update.LatestStable()` queries the stable channel explicitly via query parameters (`?channel=stable`), while `update.LatestEvery()` retrieves newest builds irrespective of settings channel constraints [internal/update/update.go:143-160]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Update Feed Check"] --> B["Release Feed Query"]
        B --> C["Semantic Version Comparison"]
    end

    subgraph "Code Entity Space"
        D["update.Feed()"] --> E["update.LatestIn(ctx, lang)"]
        E --> F["update.LatestStable(ctx)"]
        F --> G["update.latestAt(ctx, feed, lang)"]
    end

    A -.-> D
    B -.-> E
    C -.-> G

    classDef default stroke:#000,fill:none;
```
Sources: [internal/update/update.go:47-160]()

---

## 2. Staging, Verification & Asset Selection

Once a newer version is identified, platform-specific asset names are resolved and securely staged with robust resilience features.

* **Asset Download & Resume**: Downloads use `fileClient()` without rigid total timeouts, supporting HTTP `Range` headers to resume interrupted transfers on slow connections [internal/update/update.go:95-99]().
* **Proxy and Mirror Redirection**: `updateProxy` customizes standard transport roundtrips by respecting `settings.Shared().UpdateProxy` and fallback update mirrors (`settings.UpdateMirror`) [internal/update/update.go:115-122]().
* **Cryptographic Verification**: Staged binaries and archives are checked against SHA-256 hashes supplied by the release manifest before acceptance [internal/update/update.go:67-70]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        SelectAsset["Select Platform Asset"] --> TryDownload["Download Asset Stream"]
        TryDownload -->|Through Proxy| UpdateProxy["updateProxy.RoundTrip"]
        UpdateProxy --> VerifyHash["Verify SHA256 Checksum"]
        VerifyHash -->|Valid| StageReady["Stage File for Activation"]
        VerifyHash -->|Invalid| AbortCleanup["Delete Corrupt Staged File"]
    end

    subgraph "Code Entity Space"
        D1["update.Asset"] --> D2["update.fileClient()"]
        D2 --> D3["update.updateProxy"]
        D3 --> D4["sha256.Sum256()"]
    end

    SelectAsset -.-> D1
    TryDownload -.-> D2
    UpdateProxy -.-> D3
    VerifyHash -.-> D4

    classDef default stroke:#000,fill:none;
```
Sources: [internal/update/update.go:67-122]()

---

## 3. Desktop GUI Updater State Machine & HTTP Routes

The desktop application wraps the update mechanism in a background worker and exposes control endpoints via the embedded GUI HTTP server (`internal/gui/update.go`).

* **Background Worker**: `updater` tracks states (`checking`, `latest`, `found`, `downloading`, `ready`, `available`, `source`, `error`, `blocked`) and reports progress (`done`, `total`, `step`, `rate`) [internal/gui/update.go:32-88]().
* **Gateway Idle Coordination**: Restarts triggered by updates wait for active gateway requests to settle unless forced, evaluating busy states through `gateway.Busy` integration via `updater.idle()` and `updater.waitIdle()` [internal/gui/update.go:76-81](), [internal/gui/update_wait.go:93-118]().
* **Auto-Restart Flow**: With `AutoRestart` settings enabled, `updater.autoTick()` coordinates background checks and grace periods, ensuring active user windows (`inUseAt`) are respected before executing restarts [internal/gui/update_autorestart_test.go:23-53](), [internal/gui/update_autorestart_test.go:106-147]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        StateCheck["Evaluate Updater State"] --> RunDownload["Download and Stage Update"]
        RunDownload --> ReadyState["State: ready"]
        ReadyState --> CheckGateway["Wait for Gateway Idle & Settle"]
        CheckGateway --> AutoRestart["Execute Graceful Restart"]
    end

    subgraph "Code Entity Space"
        S1["updater struct"] --> S2["updater.idle()"]
        S2 --> S3["updater.waitIdle()"]
        S3 --> S4["updater.autoRestart()"]
    end

    StateCheck -.-> S1
    RunDownload -.-> S2
    CheckGateway -.-> S3
    AutoRestart -.-> S4

    classDef default stroke:#000,fill:none;
```
Sources: [internal/gui/update.go:32-88](), [internal/gui/update_wait.go:93-118](), [internal/gui/update_autorestart_test.go:23-53]()

---

## 4. CLI Shim Paths, Process Handoff, Windows Rollback & Release Notes

Platform-specific installation nuances include CLI symlink/copy tracking, Windows file move recovery, process handoff, and release note localization.

* **CLI Commands (`internal/cli/update_cli.go`)**: Implements `updateAutoCmd`, `updateMirrorCmd`, and `updateChannelCmd` to configure update intervals (`updateEveries`), mirrors, and update channels via command line interfaces [internal/cli/update_cli.go:38-145]().
* **Process Handoff & Daemon Following**: `serveFollow` monitors the core binary file on disk (`serveFollow.check()`) for background services and gateway daemons, waiting for gateway idleness before safely executing `update.Reexec()` [internal/cli/serve_follow.go:53-78](), [internal/cli/serve_follow.go:101-124]().
* **Release Notes Internationalization**: Markdown release notes are retrieved via `/api/update/notes` routing, integrating localization params (`lang`) and fallback mechanisms [internal/gui/update_notes_test.go:19-76]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        MonitorExe["Monitor Binary on Disk"] --> DetectChange{"File Changed/Replaced?"}
        DetectChange -->|Yes| CheckBusy["Verify Gateway is Idle"]
        CheckBusy -->|Idle| StopGateway["Stop Gateway Gracefully"]
        StopGateway --> ReexecProcess["Execute update.Reexec() in Place"]
        DetectChange -->|No| ContinueRunning["Continue Normal Loop"]
    end

    subgraph "Code Entity Space"
        F1["cli.serveFollow"] --> F2["serveFollow.check()"]
        F2 --> F3["gateway.Busy"]
        F3 --> F4["update.Reexec()"]
    end

    MonitorExe -.-> F1
    DetectChange -.-> F2
    CheckBusy -.-> F3
    ReexecProcess -.-> F4

    classDef default stroke:#000,fill:none;
```
Sources: [internal/cli/update_cli.go:38-145](), [internal/cli/serve_follow.go:53-124](), [internal/gui/update_notes_test.go:19-76]()

---

## 5. Worker Integration & Distribution Feed

Releases are published via GitHub (`yetone/magpie-releases`) and distributed through static workers and install scripts.

* **Installer Script (`install.sh`)**: Fetches release assets, verifies SHA-256 sums, supports proxy and mirror configurations, and handles uninstallation/purge workflows [site/public/install.sh:17-45]().
* **Feed Distribution**: Worker routes serve version manifests, asset mappings, and download URLs [site/worker.js:70-82]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        CurlInstall["curl install.sh | sh"] --> DetectPlatform["Detect OS and Architecture"]
        DetectPlatform --> FetchManifest["Fetch Feed Manifest & Assets"]
        FetchManifest --> VerifyChecksum["Verify SHA256 Checksum"]
        VerifyChecksum --> InstallBinary["Install to Target Path"]
    end

    subgraph "Code Entity Space"
        I1["install.sh"] --> I2["uname / arch detection"]
        I2 --> I3["apiroute() / get()"]
        I3 --> I4["sha256sum verification"]
    end

    CurlInstall -.-> I1
    DetectPlatform -.-> I2
    FetchManifest -.-> I3
    VerifyChecksum -.-> I4

    classDef default stroke:#000,fill:none;
```
Sources: [site/public/install.sh:17-45](), [site/worker.js:70-82]()

---
Sources: [internal/update/update.go:47-160](), [internal/gui/update.go:32-88](), [internal/gui/update_wait.go:93-118](), [internal/cli/update_cli.go:38-145](), [internal/cli/serve_follow.go:53-124]()

---

# Page: Backup & Cloud Sync (WebDAV/S3)

# Backup & Cloud Sync (WebDAV/S3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/library.md](docs/subsystems/library.md)
- [docs/subsystems/sync-backup.md](docs/subsystems/sync-backup.md)
- [internal/backup/backup.go](internal/backup/backup.go)
- [internal/backup/backup_test.go](internal/backup/backup_test.go)
- [internal/cli/library_cli.go](internal/cli/library_cli.go)
- [internal/cli/webdav_cli.go](internal/cli/webdav_cli.go)
- [internal/davsync/balance_token_test.go](internal/davsync/balance_token_test.go)
- [internal/davsync/conditional_test.go](internal/davsync/conditional_test.go)
- [internal/davsync/dav.go](internal/davsync/dav.go)
- [internal/davsync/dav_test.go](internal/davsync/dav_test.go)
- [internal/davsync/davsync.go](internal/davsync/davsync.go)
- [internal/davsync/digest.go](internal/davsync/digest.go)
- [internal/davsync/digest_test.go](internal/davsync/digest_test.go)
- [internal/davsync/plan.go](internal/davsync/plan.go)
- [internal/davsync/restore.go](internal/davsync/restore.go)
- [internal/davsync/s3.go](internal/davsync/s3.go)
- [internal/davsync/s3_test.go](internal/davsync/s3_test.go)
- [internal/davsync/signins_except_test.go](internal/davsync/signins_except_test.go)
- [internal/gateway/archive_bucket.go](internal/gateway/archive_bucket.go)
- [internal/gateway/archive_bucket_test.go](internal/gateway/archive_bucket_test.go)
- [internal/gui/assets/plugins/library/client.js](internal/gui/assets/plugins/library/client.js)
- [internal/gui/assets/plugins/library/i18n.js](internal/gui/assets/plugins/library/i18n.js)
- [internal/gui/assets/plugins/library/library.css](internal/gui/assets/plugins/library/library.css)
- [internal/gui/assets/syncfiles.js](internal/gui/assets/syncfiles.js)
- [internal/gui/backup.go](internal/gui/backup.go)
- [internal/gui/library.go](internal/gui/library.go)
- [internal/gui/tests/sync-signins-except.test.cjs](internal/gui/tests/sync-signins-except.test.cjs)
- [internal/library/carry.go](internal/library/carry.go)
- [internal/library/instructions.go](internal/library/instructions.go)
- [internal/library/library.go](internal/library/library.go)
- [internal/library/library_test.go](internal/library/library_test.go)
- [internal/library/mcp.go](internal/library/mcp.go)
- [internal/library/skills.go](internal/library/skills.go)
- [internal/library/sync.go](internal/library/sync.go)
- [internal/library/targets.go](internal/library/targets.go)
- [internal/provider/backup.go](internal/provider/backup.go)
- [internal/provider/backup_test.go](internal/provider/backup_test.go)
- [internal/provider/signins_except.go](internal/provider/signins_except.go)
- [internal/provider/signins_except_test.go](internal/provider/signins_except_test.go)
- [internal/tui/library.go](internal/tui/library.go)

</details>



## Purpose and Scope

This page documents the technical architecture and implementation details of Magpie's backup and cloud synchronization subsystems, located in `internal/backup` and `internal/davsync` [docs/subsystems/sync-backup.md:1-7](). These packages handle local configuration bundling, cryptographic sealing (`AES-256-GCM` + `PBKDF2-SHA256`), automated or manual synchronization against WebDAV folders, S3-compatible object storage buckets, or GitHub repositories, conflict resolution strategies, cross-machine usage telemetry pooling, and the associated GUI/CLI interfaces [internal/davsync/davsync.go:1-16](), [docs/subsystems/sync-backup.md:3-7]().

---

## 1. Subsystem Architecture & Code Entities

The synchronization engine operates by packing providers, settings, profiles, agent configurations, and library elements into an encrypted backup bundle. This bundle is synchronized over a pluggable `remote` interface supporting WebDAV, S3, and GitHub protocols [docs/subsystems/sync-backup.md:3-21]().

Title: "Subsystem Architecture Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Config Snapshot"] --> B["Encryption Passphrase"]
        B --> C["Cloud Remote"]
        C --> D["Shared Usage & Quotas"]
    end

    subgraph "Code Entity Space"
        E["backup.Bundle\n(internal/backup/backup.go)"] --> F["backup.Seal / backup.Open\n(internal/backup/backup.go)"]
        F --> G["davsync.remote\n(internal/davsync/dav.go)"]
        G --> H["davsync.s3 / dav / github\n(internal/davsync/s3.go, dav.go, github.go)"]
        H --> I["davsync.SyncNow\n(internal/davsync/davsync.go)"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> I
```
Sources: [docs/subsystems/sync-backup.md:3-21](), [internal/davsync/davsync.go:1-16]()

---

## 2. Backup Packaging and Cryptographic Sealing

The `internal/backup` package serializes Magpie's operational state into a JSON structure called `Bundle` [docs/subsystems/sync-backup.md:22-25]().

### The `Bundle` Struct and Collection

A bundle aggregates configuration elements including providers, encrypted credentials, UI settings, routing groups, profiles, agent configurations, and MCP/instruction libraries [docs/subsystems/sync-backup.md:22-25]().

Title: "Backup Collection Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Provider & Group Gathering"] --> B["Settings & Profile Snapshots"]
        B --> C["Agent & Library State"]
        C --> D["Envelope Sealing"]
    end

    subgraph "Code Entity Space"
        E["provider.Stored\n(internal/provider/backup.go)"] -->|Gather Providers| F["backup.Bundle\n(internal/backup/backup.go)"]
        G["settings.Load\n(internal/settings/settings.go)"] -->|Gather Settings| F
        H["profile.Load\n(internal/profile/profile.go)"] -->|Gather Profiles| F
        I["library.Collect\n(internal/library/carry.go)"] -->|Gather Library| F
        F -->|backup.Seal| J["envelope\n(AES-256-GCM)"]
    end

    A -.-> E
    B -.-> G
    C -.-> I
    D -.-> J
```
Sources: [docs/subsystems/sync-backup.md:22-25]()

### Encryption Scheme

Backups are sealed using authenticated encryption:
1. **Key Derivation**: A 256-bit key is derived from the user-provided passphrase using `crypto/pbkdf2` with `PBKDF2-SHA256` running for `600,000` iterations [docs/subsystems/sync-backup.md:3-5]().
2. **Cipher**: Encryption is performed using `crypto/aes` and `crypto/cipher` in GCM mode (`AES-256-GCM`) with a randomly generated nonce and salt [docs/subsystems/sync-backup.md:3-5]().
3. **Envelope**: The serialized `envelope` contains the format specifier (`magpie-backup`), version, KDF metadata, salt, nonce, and ciphertext [docs/subsystems/sync-backup.md:3-5]().
4. **Credential Scoping**: Bundle version management includes independent credential markers (`ProvidersKeys`, `SettingsKeys`, `LibraryKeys`) to independently manage whether secrets are included in specific segments [docs/subsystems/sync-backup.md:22-25]().

Sources: [docs/subsystems/sync-backup.md:3-25]()

---

## 3. Cloud Sync Protocols & Remotes

The `internal/davsync` package synchronizes local state with a remote store every few minutes (`Every = 3 * time.Minute`) or via user invocation [internal/davsync/davsync.go:55-66]().

### The `remote` Interface

WebDAV, S3, and GitHub backends implement the `remote` interface, providing conditional read and write operations [docs/subsystems/sync-backup.md:14-21]():

```go
type remote interface {
	get(ctx context.Context, have version) (data []byte, v version, err error)
	put(ctx context.Context, data []byte, etag string) (version, error)
}
```
Sources: [docs/subsystems/sync-backup.md:14-21]()

### Backend Implementations

Title: "Remote Backend Routing"
```mermaid
graph TD
    subgraph "Backend Resolution"
        A["davsync.newRemote\n(internal/davsync/dav.go)"] -->|GitHub Scheme| B["davsync.newGitHub\n(internal/davsync/github.go)"]
        A -->|S3 Scheme| C["davsync.newS3\n(internal/davsync/s3.go)"]
        A -->|HTTP/HTTPS Scheme| D["davsync.newDAV\n(internal/davsync/dav.go)"]
    end
```
Sources: [docs/subsystems/sync-backup.md:14-21]()

* **WebDAV (`dav`)**: Communicates over HTTP using standard methods (`GET`, `PUT`, `PROPFIND`, `MKCOL`). It handles `ETag` and `Last-Modified` headers for conditional requests (`If-None-Match`, `If-Match`), detects missing remote parent collections, and manages rate-limiting (`HTTP 429` / `503` with `Retry-After` parsing) [docs/subsystems/sync-backup.md:14-21]().
* **S3 (`s3`)**: Supports AWS S3, Cloudflare R2, Backblaze B2, MinIO, Garage, and NAS endpoints [docs/subsystems/sync-backup.md:14-21](). It implements AWS Signature Version 4 (`SigV4`) signing, custom endpoint resolution, path-style vs. virtual-hosted style bucket routing, bucket region redirection, and signs requests while keeping conditions (`If-Match`, `If-None-Match`) unsigned to prevent signature mismatches [docs/subsystems/sync-backup.md:14-21]().
* **GitHub (`github`)**: Accepts `github://owner/repo[/prefix]` addresses [docs/subsystems/sync-backup.md:14-21](). It verifies that the target repository is private and supports split-part uploads for backups exceeding standard payload limits [docs/subsystems/sync-backup.md:14-21]().

Sources: [docs/subsystems/sync-backup.md:14-21]()

---

## 4. Local State Preservation & Exclusions

Certain settings and local properties remain strictly on each computer and are excluded from sync bundles or restored locally after import [docs/subsystems/sync-backup.md:37-76]().

### Host-Specific Settings (`Settings.KeepOwn`)
`Settings.KeepOwn` re-applies local-only preferences after a sync, join, restore, or undo operation [docs/subsystems/sync-backup.md:37-51](). These include:
* Window geometry, maximization state, fonts, and network proxy [docs/subsystems/sync-backup.md:37-51]().
* Gateway port, LAN sharing state (`LAN`), allowed IP addresses (`AllowIPs`), and private download permissions (`FetchPrivate`) [docs/subsystems/sync-backup.md:37-51]().
* Account sign-in scoping (`KeepLogin`, `KeepLoginAs`, `SwitchOnly`), allowing separate work and personal accounts on different machines [docs/subsystems/sync-backup.md:59-66]().

Sources: [docs/subsystems/sync-backup.md:37-76]()

---

## 5. Conflict Resolution, Notices, & Recovery

When concurrent modifications occur across multiple computers, `davsync` executes a part-by-part merge strategy across five categories defined in `Parts`: `providers`, `settings`, `profiles`, `agents`, and `library` [internal/davsync/davsync.go:67-69](), [docs/subsystems/sync-backup.md:3-7]().

### Conflict Handling Flow

Title: "Conflict Resolution Flow"
```mermaid
graph TD
    A["Local State Change"] --> B["Background Sync Triggered"]
    B --> C["Fetch Remote Backup"]
    C --> D{"Remote Version Changed?"}
    D -->|No| E["No-Op / Skip Write"]
    D -->|Yes| F{"Local and Remote Diverged?"}
    F -->|Single-Side Edit| G["Apply Newer / Remote Part"]
    F -->|Both Edited Simultaneously| H["Merge Parts & Archive Replaced Copy"]
    H --> I["Write Notice to davsync Status"]
    I --> J["Push Sealed Bundle to Remote"]
```
Sources: [internal/davsync/davsync.go:1-16](), [docs/subsystems/sync-backup.md:3-33]()

* **Notice & Recovery**: When parts collide, replaced local state is backed up into a local snapshot folder (`sync/`) alongside `sync.json` [docs/subsystems/sync-backup.md:10-13](). A notice logs what was replaced [docs/subsystems/sync-backup.md:10-13](). Users can invoke `Restore` to overwrite local configuration with the server's state, or `Undo` to revert using the pre-restore backup snapshot [docs/subsystems/sync-backup.md:28-30]().

Sources: [internal/davsync/davsync.go:1-16](), [docs/subsystems/sync-backup.md:10-33]()

---

## 6. Shared Usage & Quota History Sync

With `Config.Usage` enabled, Magpie synchronizes compute usage logs and account quota windows across peer computers [internal/davsync/davsync.go:105-107]().

### Usage Synchronization Mechanics
1. **Daily Logs**: Each computer generates daily usage files containing local call statistics, compressed with gzip and sealed with the sync passphrase [docs/subsystems/sync-backup.md:29-30]().
2. **Quota History**: Account quota windows are synchronized across peers to drive unified UI quota graphs [docs/subsystems/sync-backup.md:29-30]().
3. **Partition Isolation**: Computers write and delete strictly their own named objects, preventing race conditions or accidental overwrites of peer files.

Sources: [internal/davsync/davsync.go:105-107](), [docs/subsystems/sync-backup.md:29-30]()

---

## 7. GUI & CLI Command Interfaces

### Wails GUI API & CLI Endpoints
The desktop GUI and CLI commands expose backup and synchronization controls through structured API routes and handlers:
* **Export**: Triggers collection and seals the bundle into the system downloads or target path [docs/subsystems/sync-backup.md:33-35]().
* **Import**: Decodes base64 backup payloads, opens the envelope, and restores requested configuration parts [docs/subsystems/sync-backup.md:33-35]().
* **WebDAV/S3 Management**: Manages remote configurations, manual sync execution (`now`), rollbacks (`undo`), state restoration (`restore`), and auto-sync intervals (`auto`) [docs/subsystems/sync-backup.md:33-35]().

Sources: [docs/subsystems/sync-backup.md:33-35]()

---

# Page: Misc Host Utilities

# Misc Host Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/codex_route_test.go](internal/agent/codex_route_test.go)
- [internal/agent/grok.go](internal/agent/grok.go)
- [internal/agent/grok_test.go](internal/agent/grok_test.go)
- [internal/appdir/claude_homes_test.go](internal/appdir/claude_homes_test.go)
- [internal/dirent/each_test.go](internal/dirent/each_test.go)
- [internal/dirent/stat_size_test.go](internal/dirent/stat_size_test.go)
- [internal/dirent/stats.go](internal/dirent/stats.go)
- [internal/dirent/stats_darwin.go](internal/dirent/stats_darwin.go)
- [internal/dirent/stats_other.go](internal/dirent/stats_other.go)
- [internal/dirent/stats_test.go](internal/dirent/stats_test.go)
- [internal/dirent/watch.go](internal/dirent/watch.go)
- [internal/dirent/watch_darwin.go](internal/dirent/watch_darwin.go)
- [internal/dirent/watch_other.go](internal/dirent/watch_other.go)
- [internal/dirent/watch_since_test.go](internal/dirent/watch_since_test.go)
- [internal/dirent/watch_test.go](internal/dirent/watch_test.go)
- [internal/edit/toml.go](internal/edit/toml.go)
- [internal/edit/toml_idle.go](internal/edit/toml_idle.go)
- [internal/edit/toml_idle_test.go](internal/edit/toml_idle_test.go)
- [internal/edit/toml_pack_test.go](internal/edit/toml_pack_test.go)
- [internal/edit/toml_test.go](internal/edit/toml_test.go)
- [internal/filememo/filememo.go](internal/filememo/filememo.go)
- [internal/filememo/filememo_test.go](internal/filememo/filememo_test.go)
- [internal/filememo/filememo_windows_test.go](internal/filememo/filememo_windows_test.go)
- [internal/filememo/idle_test.go](internal/filememo/idle_test.go)
- [internal/filememo/key_alloc_test.go](internal/filememo/key_alloc_test.go)
- [internal/filememo/reread_test.go](internal/filememo/reread_test.go)
- [internal/ghtoken/ghtoken.go](internal/ghtoken/ghtoken.go)
- [internal/ghtoken/ghtoken_test.go](internal/ghtoken/ghtoken_test.go)
- [internal/ghtoken/main_test.go](internal/ghtoken/main_test.go)
- [internal/gui/github_token_test.go](internal/gui/github_token_test.go)
- [internal/gui/page_memory.go](internal/gui/page_memory.go)
- [internal/gui/page_memory_test.go](internal/gui/page_memory_test.go)
- [internal/gui/tests/github-token-refused.test.cjs](internal/gui/tests/github-token-refused.test.cjs)
- [internal/library/github.go](internal/library/github.go)
- [internal/library/github_test.go](internal/library/github_test.go)
- [internal/netproxy/shell.go](internal/netproxy/shell.go)
- [internal/netproxy/shell_test.go](internal/netproxy/shell_test.go)
- [internal/pii/mirror_test.go](internal/pii/mirror_test.go)
- [internal/pii/testdata/astrlink-SHA256SUMS](internal/pii/testdata/astrlink-SHA256SUMS)
- [internal/plugin/github.go](internal/plugin/github.go)
- [internal/plugin/github_test.go](internal/plugin/github_test.go)
- [internal/plugin/github_token_test.go](internal/plugin/github_token_test.go)
- [internal/plugin/testdata/github/raw/someone/flaky-entry/main/package.json](internal/plugin/testdata/github/raw/someone/flaky-entry/main/package.json)
- [internal/proc/path_other.go](internal/proc/path_other.go)
- [internal/proc/path_other_test.go](internal/proc/path_other_test.go)
- [internal/proc/path_windows.go](internal/proc/path_windows.go)
- [internal/provider/import_agy.go](internal/provider/import_agy.go)
- [internal/provider/import_agy_test.go](internal/provider/import_agy_test.go)
- [internal/provider/logins_windows_test.go](internal/provider/logins_windows_test.go)
- [internal/sessions/cache_idle.go](internal/sessions/cache_idle.go)
- [internal/sessions/cache_idle_test.go](internal/sessions/cache_idle_test.go)
- [internal/sessions/calls_codebuddy_test.go](internal/sessions/calls_codebuddy_test.go)
- [internal/sessions/claude_homes_test.go](internal/sessions/claude_homes_test.go)
- [internal/sessions/codex_archive_test.go](internal/sessions/codex_archive_test.go)
- [internal/sessions/codex_discovery.go](internal/sessions/codex_discovery.go)
- [internal/sessions/codex_discovery_windows.go](internal/sessions/codex_discovery_windows.go)
- [internal/sessions/codex_distinct_alloc_test.go](internal/sessions/codex_distinct_alloc_test.go)
- [internal/sessions/files_kept.go](internal/sessions/files_kept.go)
- [internal/sessions/files_kept_test.go](internal/sessions/files_kept_test.go)
- [internal/sessions/lists_kept_test.go](internal/sessions/lists_kept_test.go)
- [internal/sessions/one_listing.go](internal/sessions/one_listing.go)
- [internal/sessions/one_listing_test.go](internal/sessions/one_listing_test.go)
- [internal/sessions/refresh_shared_test.go](internal/sessions/refresh_shared_test.go)
- [internal/sessions/stat_files_listing_test.go](internal/sessions/stat_files_listing_test.go)
- [internal/sessions/uuid_set.go](internal/sessions/uuid_set.go)
- [internal/sessions/uuid_set_test.go](internal/sessions/uuid_set_test.go)
- [internal/source/china_test.go](internal/source/china_test.go)
- [internal/source/source.go](internal/source/source.go)
- [internal/source/source_test.go](internal/source/source_test.go)
- [internal/steady/steady.go](internal/steady/steady.go)
- [internal/steady/steady_test.go](internal/steady/steady_test.go)
- [internal/steady/steady_windows_test.go](internal/steady/steady_windows_test.go)
- [internal/steady/write_test.go](internal/steady/write_test.go)
- [internal/update/cli_path_other.go](internal/update/cli_path_other.go)

</details>



This page documents the cross-platform host utility subsystems in `magpie`, which handle OS-level integration tasks including sleep prevention (`awake`), desktop font discovery (`fonts`), file memoization caching (`filememo`), robust steady file operations (`steady`), directory entry monitoring and fast stat caching (`dirent`), process environment and `PATH` resolution (`proc`), network guard & IP filtering (`netguard`), and desktop theme synchronization (`omarchy`). These utilities ensure background stability, typography alignment, security compliance, efficient disk I/O, and desktop environment integration across macOS, Windows, and Linux.

---

## 1. Sleep Prevention (`internal/awake`)

The `internal/awake` package prevents the host computer from entering idle sleep while AI coding agents are actively executing tasks through `magpie`'s gateway `[internal/awake/awake.go:1-18]()`. 

### Architecture & Data Flow

When `settings.KeepAwake` is enabled, the background loop checks the gateway's state periodically. Sleep suppression activates if a request is currently in flight, a Claude Code turn is awaiting tool responses, or a request finished less than `Grace` (10 minutes) ago `[internal/awake/awake.go:26-53]()`.

```mermaid
graph TD
  A["Gateway State"] --> B["awake.want"]
  B -->|IsTrue| C["awake.Keep"]
  C -->|Level.Display| D["hold"]
  C -->|Level.System| E["hold"]
  D --> F["Platform Command /usr/bin/caffeinate"]
  E --> F
  
  subgraph "Code Entities"
  B["awake.want"]
  C["awake.Keep"]
  D["hold"]
  E["hold"]
  end
```
Sources: `[internal/awake/awake.go:20-104]()`

### Platform-Specific Implementations

Depending on the host operating system, power management calls invoke native binaries or APIs:
- **macOS**: Executes `/usr/bin/caffeinate` with `-i` (idle sleep prevention) and optionally `-d` (display sleep prevention) bound to the parent process ID `[internal/awake/hold_darwin.go:10-31]()`.
- **Linux**: Runs `systemd-inhibit` with `--what=idle:sleep` and `--mode=block` `[internal/awake/hold_linux.go:15-29]()`.
- **Windows**: Invokes `SetThreadExecutionState` with `ES_SYSTEM_REQUIRED` and `ES_DISPLAY_REQUIRED`.

Sources: `[internal/awake/hold_darwin.go:10-31]`, `[internal/awake/hold_linux.go:15-29]()`

---

## 2. Desktop Font Discovery (`internal/fonts`)

The `internal/fonts` package queries system font catalogs to populate settings UI dropdowns with installed font families and styles `[docs/subsystems/gui-shell.md:34-40]()`. It extracts font names and CSS traits (weight, style, stretch) rather than raw file paths `[docs/subsystems/gui-shell.md:37-38]()`.

### Core Functions & Validation

- `fonts.List()` queries the underlying OS typography stack (DirectWrite on Windows, CoreText on macOS, and Fontconfig on Linux) and returns a grouped list of `Family` and `Face` definitions `[docs/subsystems/gui-shell.md:34-38]()`, `[internal/fonts/fonts.go:54-62]()`.
- `fonts.Validate()` ensures that family names, control characters, weights ($1 \le \text{weight} \le 1000$), slopes (`normal`, `italic`, `oblique`), and stretches are well-formed `[internal/fonts/fonts.go:31-52]()`.

```mermaid
graph TD
  A["GET /api/fonts"] --> B["fonts.List"]
  B --> C["Installed OS Font API"]
  C --> D["fonts.group"]
  D --> E["fonts.Validate"]
  E --> F["JSON Family/Face Response"]

  subgraph "Code Entities"
  B["fonts.List"]
  D["fonts.group"]
  E["fonts.Validate"]
  end
```
Sources: `[internal/fonts/fonts.go:31-86]()`

---

## 3. File Memoization Cache (`internal/filememo`)

The `internal/filememo` package caches parsed structures from configuration files in memory until the underlying files change on disk, reducing repetitive filesystem overhead when components inspect agent configurations thousands of times per session `[internal/filememo/filememo.go:1-16]()`.

### Implementation & Data Structures

- `filememo.Read(kind, path, parse)` checks whether a file's modification time and size match its cached entry `[internal/filememo/filememo.go:160-209]()`. If unchanged within a held window, it returns the cached parsed object directly without hitting the disk.
- `filememo.Hold()` increments a reference counter (`holds`) indicating that a request is currently executing a batch read, allowing `Read` to bypass disk `stat` checks for up to one second `[internal/filememo/filememo.go:69-83]()`.
- `filememo.Forget()` increments the global generation counter (`gen`), invalidating all caches when `magpie` writes a configuration file `[internal/filememo/filememo.go:85-93]()`.
- `filememo.Written()` provides a channel closed on the next write event, allowing background loops to wait efficiently without polling `[internal/filememo/filememo.go:129-136]()`.
- `filememo.sweepIdle()` discards unread entries that have remained idle past `idleFor` (5 minutes) to prevent memory bloat over long-running sessions `[internal/filememo/filememo.go:71-96]()`.

```mermaid
graph TD
  A["Client Read Request"] --> B["filememo.Read"]
  B --> C{"Holds Active & Unchanged?"}
  C -->|Yes| D["Return Cached Parsed Object"]
  C -->|No| E["statFile and Parse Disk Content"]
  E --> F["Store in seen map and Return"]
  G["magpie Write Action"] --> H["filememo.Forget"]
  H --> I["Increment gen and Invalidate Cache"]

  subgraph "Code Entities"
  B["filememo.Read"]
  C["filememo.Hold"]
  H["filememo.Forget"]
  end
```
Sources: `[internal/filememo/filememo.go:1-265]()`

---

## 4. Steady File Operations (`internal/steady`)

The `internal/steady` package works in conjunction with `internal/edit` and `filememo` to perform reliable, atomic file writes across platforms `[internal/edit/file.go:115-196]()`.

### Mechanisms

- **Atomic Replacement**: `WriteAtomic` writes data to a temporary file (`.` + filename + `.*.tmp`) in the destination directory, issues a synchronization flush (`steady.Sync`), and then performs an atomic rename (`steady.Rename`) to prevent half-written or zero-byte configuration files during crashes `[internal/edit/file.go:156-193]()`.
- **Hardlink & Symlink Handling**: Handles symlinks by resolving targets (`edit.Target`) and handles hardlinks in place (`writeInPlace`) to preserve dotfile tracking and file permissions `[internal/edit/file.go:115-150]()`.

Sources: `[internal/edit/file.go:115-196]`, `[internal/filememo/filememo.go:15-16]()`

---

## 5. Directory Entry Watchers & Fast Stats (`internal/dirent`)

The `internal/dirent` package optimizes recursive directory scanning for session transcripts and agent project ledgers (such as Codex day folders and Claude Code workspaces), which often contain tens of thousands of files `[internal/dirent/watch.go:14-22]()`.

### Implementation & Watch Pipeline

- **FSEvents / OS Monitoring**: `dirent.Watch(dir)` registers directory paths with system event streams (e.g., FSEvents on macOS) so that subsequent reads skip listing unchanged folders `[internal/dirent/watch.go:14-22]`, `[internal/dirent/watch.go:84-90]()`.
- **Probe Synchronization**: `dirent.Mark()` and `dirent.WatchSince()` use a temporary probe file to wait until every filesystem change preceding the read operation has been captured by the OS event watcher `[internal/dirent/watch.go:92-124]()`.
- **Fast Stats**: `dirent.Stats(dir)` returns cached or batched lstat metadata for directory entries, drastically reducing CPU overhead during high-frequency session polls `[internal/dirent/stats_test.go:18-43]()`.

```mermaid
graph TD
  A["Session Poll Request"] --> B["dirent.Watch"]
  B --> C["Check watched.roots & FSEvents"]
  C -->|Clean / Unchanged| D["Return Cached dirent.Stats"]
  C -->|Modified / Expired| E["Full os.ReadDir & lstat Scan"]
  E --> F["Update cached listings"]

  subgraph "Code Entities"
  B["dirent.Watch"]
  C["dirent.WatchSince"]
  D["dirent.Stats"]
  end
```
Sources: `[internal/dirent/watch.go:1-206]`, `[internal/dirent/stats_test.go:1-130]()`

---

## 6. Process Environment & `PATH` Helpers (`internal/proc`)

The `internal/proc` package bridges desktop applications started from application launchers (like macOS Finder, Dock, or Windows Start Menu) with the full user terminal environment `[internal/proc/path_other.go:18-26]()`.

### Core Functions & Path Resolution

- `proc.UserPath()`: On macOS/Linux, desktop apps launched via `launchd` inherit a minimal default `PATH` (`/usr/bin:/bin:/usr/sbin:/sbin`). `UserPath()` scans common tool installation directories (npm global prefixes, nvm, bun, volta, pnpm, mise, and Homebrew) via `proc.UserBinDirs()` and queries the user's login shell environment via `proc.LoginPath()` to populate the full `PATH` and propagate agent environment variables (`agentenv.Vars`) `[internal/proc/path_other.go:40-62]`, `[internal/proc/path_other.go:137-175]()`, `[internal/proc/path_windows.go:25-58]()`.
- `proc.LoginEnv()` / `proc.LoginVars()`: Queries the login shell environment or Windows registry (`SYSTEM\CurrentControlSet\Control\Session Manager\Environment` and `CURRENT_USER\Environment`) to resolve environment variables, proxy configurations (`ProxyVars`), and registry settings (`RegistryVars`) without polluting `magpie`'s own global execution environment `[internal/proc/path_other.go:112-142]`, `[internal/proc/path_windows.go:111-142]()`.

```mermaid
graph TD
  A["Desktop App Launch"] --> B["proc.UserPath"]
  B --> C["proc.UserBinDirs"]
  C --> D["Scan nvm, npm, bun, volta, mise, brew"]
  B --> E["proc.shellEnv"]
  E --> F["Extract agentenv.Vars and ProxyVars"]
  F --> G["Merge into Process Environment"]

  subgraph "Code Entities"
  B["proc.UserPath"]
  C["proc.UserBinDirs"]
  E["proc.shellEnv"]
  end
```
Sources: `[internal/proc/path_other.go:1-183]`, `[internal/proc/path_windows.go:1-142]()`

---

## 7. Network Guard & IP Filtering (`internal/netguard`)

The `internal/netguard` package intercepts outbound network connections and icon/asset fetches to prevent Server-Side Request Forgery (SSRF) and DNS rebinding attacks when downloading external resources (such as custom provider icons or avatars) `[internal/provider/icon.go:73-126]()`.

### IP Validation & Proxy Tunneling

- `netguard.LoonPaired()` and `netguard.FakePaired()` inspect resolved IP address lists to handle synthetic DNS answers returned by tunneling tools (such as Clash TUN or Surge enhanced mode using `198.18/15` fake IPs or Loon IPv6 ULA pairings) `[internal/provider/icon.go:143-161]()`, `[internal/netguard/netguard.go:1-50]()`.
- `publicDial()` and `publicHost()` resolve destination hosts and reject any connections mapping to private, loopback, or link-local address ranges unless verified as paired proxy artifacts `[internal/provider/icon.go:131-199]()`.

```mermaid
graph TD
  A["FetchIcon URL Request"] --> B["provider.guardClient"]
  B --> C["provider.publicHost"]
  C --> D["net.DefaultResolver.LookupIPAddr"]
  D --> E["provider.iconIPs"]
  E --> F["netguard.LoonPaired / FakePaired"]
  F -->|Valid Public / Paired IP| G["publicDial Connection"]
  F -->|Private / Unpaired IP| H["Refuse Connection"]

  subgraph "Code Entities"
  B["provider.guardClient"]
  C["provider.publicHost"]
  E["provider.iconIPs"]
  F["netguard.LoonPaired"]
  G["publicDial"]
  end
```
Sources: `[internal/provider/icon.go:78-199]`, `[internal/netguard/netguard.go:1-60]()`

---

## 8. Omarchy Theme Widget (`site/public/omarchy.js`)

On Linux distributions running the Hyprland desktop via Omarchy (`omarchy.org`), web UIs automatically adopt the system color palette and monospace styling `[site/public/omarchy.js:1-15]()`.

### Mechanics

- The script queries `GET http://127.0.0.1:3425/v1/magpie/omarchy` to fetch active Omarchy color variables (`--bg`, `--fg`, `--accent`, etc.) `[site/public/omarchy.js:10-15]()`.
- It dynamically injects theme stylesheets (`/omarchy.css`) and overrides document-level CSS variables, matching native desktop terminal styling `[site/public/omarchy.js:103-121]()`.

Sources: `[site/public/omarchy.js:1-121]()`

---

# Page: Website & Distribution

# Website & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/docs-index.sums](site/docs-index.sums)
- [site/public/docs/claude-code-models.html](site/public/docs/claude-code-models.html)
- [site/public/docs/codex-models.html](site/public/docs/codex-models.html)
- [site/public/docs/gemini-cli-models.html](site/public/docs/gemini-cli-models.html)
- [site/public/docs/ja/claude-code-models.html](site/public/docs/ja/claude-code-models.html)
- [site/public/docs/ja/codex-models.html](site/public/docs/ja/codex-models.html)
- [site/public/docs/ja/gemini-cli-models.html](site/public/docs/ja/gemini-cli-models.html)
- [site/public/docs/ja/opencode-models.html](site/public/docs/ja/opencode-models.html)
- [site/public/docs/opencode-models.html](site/public/docs/opencode-models.html)
- [site/public/docs/zh/claude-code-models.html](site/public/docs/zh/claude-code-models.html)
- [site/public/docs/zh/codex-models.html](site/public/docs/zh/codex-models.html)
- [site/public/docs/zh/gemini-cli-models.html](site/public/docs/zh/gemini-cli-models.html)
- [site/public/docs/zh/opencode-models.html](site/public/docs/zh/opencode-models.html)
- [site/public/llms-full.txt](site/public/llms-full.txt)
- [site/public/llms.txt](site/public/llms.txt)
- [site/public/search/en.json](site/public/search/en.json)
- [site/public/search/ja.json](site/public/search/ja.json)
- [site/public/search/zh.json](site/public/search/zh.json)
- [site/public/sitemap.xml](site/public/sitemap.xml)

</details>



## Purpose & Scope

The Website & Distribution subsystem handles public-facing assets, the main landing page, installation routines, import documentation, and CDN-backed edge distribution via Cloudflare Workers (`site/worker.js`). It ensures users can discover `magpie`, check system requirements, select their operating system, acquire binaries or run install scripts, and interact with import badges (`add-to-magpie`).

This is a parent page providing a high-level architectural overview. For deep implementation details, refer to the child pages:
- **Landing Page**: For details, see [Landing Page](#13.1)
- **Worker, Install Script & Import Docs**: For details, see [Worker, Install Script & Import Docs](#13.2)

```mermaid
graph TD
    UserBrowser["UserBrowser"] -->|Requests usemagpie.ai| CloudflareWorker["site/worker.js:fetch"]
    CloudflareWorker -->|Serves Landing Page| IndexHTML["site/public/index.html"]
    CloudflareWorker -->|Serves Update Feed| LatestAPI["site/worker.js:latest"]
    CloudflareWorker -->|Serves Docs| DocsPages["site/public/docs/"]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class CloudflareWorker,IndexHTML,LatestAPI,DocsPages code
```
Sources: [site/worker.js:1-51](), [site/public/index.html:1-42]()

---

## 13.1 Landing Page

The landing page (`site/public/index.html`) serves as the primary storefront for `magpie`. It highlights gateway features, supports cross-platform OS detection, hosts download buttons, and embeds rich media assets and OpenGraph meta tags [site/public/index.html:31-41](). 

A lightweight inline script initializes the theme state before the document paints, avoiding layout shifts [site/public/index.html:10-27](). It checks `localStorage` for a persisted preference or falls back to the system `prefers-color-scheme` media query via `matchMedia`, updating `document.documentElement.dataset.theme` accordingly [site/public/index.html:14-32]().

For deep technical details on the DOM structure, CSS design tokens, OS detection logic, partner lists, and asset references, see [Landing Page](#13.1).

```mermaid
graph TD
    ThemeInit["site/public/index.html:10"] -->|Reads localStorage| LocalStorageStorage["localStorage.getItem('theme')"]
    ThemeInit -->|Queries matchMedia| MediaMatch["matchMedia('(prefers-color-scheme: dark)')"]
    ThemeInit -->|Sets Attribute| DOMNode["document.documentElement.dataset.theme"]
    DOMNode -->|Applies CSS Vars| CSSStyles[":root[data-theme='dark']"]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class ThemeInit,LocalStorageStorage,MediaMatch,DOMNode,CSSStyles code
```
Sources: [site/public/index.html:10-33]()

---

## 13.2 Worker, Install Script & Import Docs

Edge distribution is managed via Cloudflare Workers (`site/worker.js`), which route incoming HTTP traffic, serve static files, and deliver update feeds (`/api/latest`, `/api/notes`) and shell-based installation scripts [site/worker.js:6-49](). The worker handles protocol rewrites, caching policies, and clean URL routing for the project domain across multiple languages (`zh`, `ja`) using `latest(ctx, env)` and release asset maps (`SHORT`) [site/worker.js:61-71](), [site/worker.js:88-100]().

Additionally, the site hosts import documentation and `add-to-magpie` badge endpoints, allowing users to share configuration presets and import third-party provider targets directly into their local gateway using custom URI schemes.

For full implementation specifics regarding worker routing rules, script execution flows, and badge rendering, see [Worker, Install Script & Import Docs](#13.2).

```mermaid
graph TD
    IncomingReq["HTTPRequest"] --> CFWorker["site/worker.js:fetch"]
    CFWorker -->|Route /api/latest| LatestAPI["site/worker.js:latest"]
    CFWorker -->|Route /download/*| DownloadRedirect["site/worker.js:SHORT"]
    CFWorker -->|Route /docs/*| DocsPages["site/worker.js:DOCS"]
    CFWorker -->|Route Static| StaticAssets["env.ASSETS.fetch"]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class CFWorker,LatestAPI,DownloadRedirect,DocsPages,StaticAssets code
```
Sources: [site/worker.js:6-74](), [site/worker.test.mjs:105-117]()

---

# Page: Landing Page

# Landing Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/reference.md](docs/reference.md)
- [docs/subsystems/agent-wiring.md](docs/subsystems/agent-wiring.md)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/agents.go](internal/agent/agents.go)
- [internal/agent/applied.go](internal/agent/applied.go)
- [internal/agent/claude.go](internal/agent/claude.go)
- [internal/agent/codex.go](internal/agent/codex.go)
- [internal/agent/wsl.go](internal/agent/wsl.go)
- [internal/agent/wsl_more_test.go](internal/agent/wsl_more_test.go)
- [internal/agentenv/agentenv.go](internal/agentenv/agentenv.go)
- [site/i18n.js](site/i18n.js)
- [site/partners.js](site/partners.js)
- [site/public/docs/ja/privacy.html](site/public/docs/ja/privacy.html)
- [site/public/docs/ja/start.html](site/public/docs/ja/start.html)
- [site/public/docs/privacy.html](site/public/docs/privacy.html)
- [site/public/docs/start.html](site/public/docs/start.html)
- [site/public/docs/zh/privacy.html](site/public/docs/zh/privacy.html)
- [site/public/docs/zh/start.html](site/public/docs/zh/start.html)
- [site/public/img/partner-apikeyfan.png](site/public/img/partner-apikeyfan.png)
- [site/public/img/partner-corecode.png](site/public/img/partner-corecode.png)
- [site/public/img/partner-kimi.png](site/public/img/partner-kimi.png)
- [site/public/img/partner-sidrune.png](site/public/img/partner-sidrune.png)
- [site/public/img/partner-wandapi.png](site/public/img/partner-wandapi.png)
- [site/public/img/sponsor-aigocode.png](site/public/img/sponsor-aigocode.png)
- [site/public/img/sponsor-modelgo-dark.svg](site/public/img/sponsor-modelgo-dark.svg)
- [site/public/img/sponsor-modelgo.svg](site/public/img/sponsor-modelgo.svg)
- [site/public/img/sponsor-x6ai-dark.svg](site/public/img/sponsor-x6ai-dark.svg)
- [site/public/img/sponsor-x6ai.svg](site/public/img/sponsor-x6ai.svg)
- [site/public/index.html](site/public/index.html)
- [site/sponsors.js](site/sponsors.js)
- [site/stable.test.mjs](site/stable.test.mjs)
- [site/worker.js](site/worker.js)
- [site/worker.test.mjs](site/worker.test.mjs)
- [site/wrangler.jsonc](site/wrangler.jsonc)

</details>



## Purpose and Scope
This page documents the technical design, structural composition, theme management logic, OS and desktop environment detection, download link routing, and asset integration of the `magpie` landing page (`site/public/index.html`) and its distribution worker (`site/worker.js`). It provides a detailed breakdown of how client-side state, styling architecture, and dynamic runtime integrations (such as Omarchy theme bridging and direct binary downloads) are delivered to visitors prior to binary installation or web usage.

Sources: `site/public/index.html:1-42` [], `site/worker.js:22-26` []

---

## HTML Structure & Meta Layout
The landing page markup uses a modern HTML5 document layout optimized for fast initial rendering, search engine indexing, and social media preview generation.

- **Head & Metadata**: Configures the UTF-8 character set, responsive viewport scaling (`viewport`), page title (`magpie`), description via data attributes (`data-i18n-attr`), and standard browser UI hints (`color-scheme`) [site/public/index.html:1-9]().
- **OpenGraph & Twitter Cards**: Provides rich previews for platforms like Twitter, Discord, and Slack, pointing to canonical URIs and Open Graph assets (`site/public/img/og.png`) [site/public/index.html:37-53]().
- **Styling Architecture**: Employs a design token system built on CSS custom properties within `:root` and `:root[data-theme="dark"]` [site/public/index.html:66-91]().

```mermaid
graph TD
    HTMLDocument["index.html"] --> HTMLHead["HTMLHead[head]"]
    HTMLDocument --> Nav["Navigation[nav]"]
    HTMLDocument --> HeroSection["HeroSection[.hero]"]
    HTMLHead --> ThemeScript["ThemeScript[index.html:20-34]"]
    HTMLHead --> OmarchyLoader["OmarchyLoaderScript[index.html:36]"]
    HTMLHead --> CSSVariables["CSSVariables[index.html:66-91]"]
    HTMLHead --> SocialMeta["SocialMeta[index.html:37-53]"]
    
    subgraph "Code Entity Space"
        ThemeScript
        OmarchyLoader
        CSSVariables
    end
```
Sources: `site/public/index.html:1-91` []

---

## Client-Side Theme Logic
To prevent layout flickering (flash of unstyled light content) during page load, an inline Immediately Invoked Function Expression (IIFE) executes before any DOM elements are painted [site/public/index.html:20-34]().

### Core Theme Functions
- **State Resolution**: Reads `localStorage.getItem("theme")` for a persistent user preference, falling back to `"system"` [site/public/index.html:22]().
- **Media Query Listener**: Evaluates `matchMedia("(prefers-color-scheme: dark)")` to detect OS-level preference changes in real-time [site/public/index.html:23]().
- **Dataset Application**: Sets `document.documentElement.dataset.theme` to `"dark"` or `"light"`, updates the mobile browser chrome via `<meta name="theme-color">`, and synchronizes theme toggle button attributes [site/public/index.html:24-28]().
- **Global Handlers**: Exposes `window.setTheme(m)` and `window.themeMode()` to allow external controls or user-triggered toggles to update and persist theme states [site/public/index.html:31-32]().

```mermaid
graph TD
    Start([PageLoad]) --> ReadStorage["localStorage.getItem('theme')"]
    ReadStorage --> CheckMode{ModeEqualsSystem}
    CheckMode -- Yes --> CheckQuery["matchMedia(prefers-color-scheme: dark).matches"]
    CheckMode -- No --> SetExplicit["Apply Mode: light/dark"]
    CheckQuery --> ApplyTheme["document.documentElement.dataset.theme = t"]
    SetExplicit --> ApplyTheme
    ApplyTheme --> UpdateMeta["meta[name=theme-color] update"]
    UpdateMeta --> BindListeners["q.addEventListener('change') and window.setTheme()"]
    
    subgraph "Code Entity Space"
        ReadStorage["localStorage.getItem"]
        CheckQuery["matchMedia"]
        ApplyTheme["document.documentElement.dataset.theme"]
        BindListeners["window.setTheme"]
    end
```
Sources: `site/public/index.html:20-34` []

---

## Omarchy Desktop & Dynamic Script Injection
The landing page includes conditional logic to detect Linux desktop environments running Omarchy (Hyprland-based desktop setups) or explicit query parameters (`?omarchy=1`) [site/public/index.html:36]().

- **Detection Rule**: Checks `navigator.userAgent` for Linux (excluding Android), inspects `localStorage.getItem("omarchy")`, or scans `location.search` for `omarchy` flags [site/public/index.html:36]().
- **Script Injection**: Dynamically writes a script tag loading `/omarchy.js` when matched [site/public/index.html:36]().
- **Theme Bridge**: Parses local Omarchy theme configurations, communicates with local gateway endpoints (`http://127.0.0.1:3425/v1/magpie/omarchy`), and injects styles to harmonize the web page palette with the host desktop environment [site/public/index.html:36]().

```mermaid
graph TD
    DetectCheck["navigator.userAgent / localStorage / location.search"] --> ConditionEvaluator{IsOmarchyEnvironment}
    ConditionEvaluator -- Yes --> InjectScript["document.write(script src='/omarchy.js')"]
    InjectScript --> LoadOmarchy["omarchy.js Execution"]
    LoadOmarchy --> FetchTheme["FetchThemeVars(http://127.0.0.1:3425/v1/magpie/omarchy)"]
    FetchTheme --> ApplyOmarchyCSS["Inject omarchy.css & Apply CSS Variables"]
    
    subgraph "Code Entity Space"
        ConditionEvaluator["navigator.userAgent"]
        InjectScript["document.write"]
        LoadOmarchy["omarchy.js"]
        FetchTheme["fetchAPI"]
        ApplyOmarchyCSS["applyCSS"]
    end
```
Sources: `site/public/index.html:36` []

---

## Download Links & Worker Routing
Binary assets and direct downloads on the landing page are managed via Cloudflare Worker routing rules defined in `site/worker.js`. 

- **Shortcuts Mapping**: Maps target short identifiers (`mac-arm64`, `mac-intel`, `windows`, `linux-arm64`, etc.) to exact release asset file names [site/worker.js:42-52]().
- **Redirect Handlers**: Intercepts `/download` and `/download/*` paths, fetches the latest release metadata using `latest(ctx, env)`, and executes a 302 redirect to the corresponding pre-signed GitHub release storage URL [site/worker.js:100-106]().

Sources: `site/worker.js:42-52` [], `site/worker.js:100-106` []

---

## Styling Tokens and Dark Mode
The styling layer implements automatic system-level dark mode switching via CSS media queries alongside explicit overrides triggered by the `[data-theme="dark"]` attribute [site/public/index.html:66-91]().

- **Design Tokens**: Standardizes background layers (`--bg`, `--bg2`, `--card`), typography inks (`--ink`, `--ink2`, `--ink3`), structural borders (`--line`), and interaction buttons (`--btn`, `--btn-ink`) [site/public/index.html:66-78]().
- **Asset Filtering**: Automatically inverts graphic assets (such as bird icons and UI mockups) when running under dark mode contexts via CSS filters (`[data-theme="dark"] .bird`) [site/public/index.html:107]().

Sources: `site/public/index.html:66-107` []

---

## Media Assets & Visuals
The landing page relies on optimized visual assets stored in the static directory to demonstrate the desktop application interface, menu bar integration, and configuration pickers.

| Asset Path | Description | Role / Context |
| :--- | :--- | :--- |
| `site/public/img/og.png` | Open Graph Social Preview | Rendered on social media card scrapers [site/public/index.html:44]() |
| `site/public/img/agents-dark.png` | Agents Page Showcase (Dark) | Visual showcase of agents list in dark mode [README.md:28]() |
| `site/public/img/agents-light.png` | Agents Page Showcase (Light) | Visual showcase of agents list in light mode [README.md:29]() |

Sources: `site/public/index.html:37-46` [], `README.md:25-30` []

---

# Page: Worker, Install Script & Import Docs

# Worker, Install Script & Import Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Dockerfile](Dockerfile)
- [LESSONS.md](LESSONS.md)
- [docs/code-standards.md](docs/code-standards.md)
- [docs/contributors.md](docs/contributors.md)
- [internal/agent/wsl_windows_test.go](internal/agent/wsl_windows_test.go)
- [internal/gui/tests/mcp-no-browser.test.cjs](internal/gui/tests/mcp-no-browser.test.cjs)
- [internal/library/mcp_browser.go](internal/library/mcp_browser.go)
- [internal/library/mcp_browser_test.go](internal/library/mcp_browser_test.go)
- [internal/testenv/docsindex.go](internal/testenv/docsindex.go)
- [internal/testenv/docsindex_test.go](internal/testenv/docsindex_test.go)
- [internal/testenv/main_test.go](internal/testenv/main_test.go)
- [internal/testenv/testenv.go](internal/testenv/testenv.go)
- [internal/testenv/testenv_test.go](internal/testenv/testenv_test.go)
- [site/docs-index.mjs](site/docs-index.mjs)
- [site/docs-index.sums](site/docs-index.sums)
- [site/llms-full.mjs](site/llms-full.mjs)
- [site/public/docs-search.js](site/public/docs-search.js)
- [site/public/docs.css](site/public/docs.css)
- [site/public/docs.js](site/public/docs.js)
- [site/public/docs/claude-code-models.html](site/public/docs/claude-code-models.html)
- [site/public/docs/codex-models.html](site/public/docs/codex-models.html)
- [site/public/docs/docker.html](site/public/docs/docker.html)
- [site/public/docs/gemini-cli-models.html](site/public/docs/gemini-cli-models.html)
- [site/public/docs/ja/claude-code-models.html](site/public/docs/ja/claude-code-models.html)
- [site/public/docs/ja/codex-models.html](site/public/docs/ja/codex-models.html)
- [site/public/docs/ja/docker.html](site/public/docs/ja/docker.html)
- [site/public/docs/ja/gemini-cli-models.html](site/public/docs/ja/gemini-cli-models.html)
- [site/public/docs/ja/opencode-models.html](site/public/docs/ja/opencode-models.html)
- [site/public/docs/ja/remote.html](site/public/docs/ja/remote.html)
- [site/public/docs/opencode-models.html](site/public/docs/opencode-models.html)
- [site/public/docs/remote.html](site/public/docs/remote.html)
- [site/public/docs/zh/claude-code-models.html](site/public/docs/zh/claude-code-models.html)
- [site/public/docs/zh/codex-models.html](site/public/docs/zh/codex-models.html)
- [site/public/docs/zh/docker.html](site/public/docs/zh/docker.html)
- [site/public/docs/zh/gemini-cli-models.html](site/public/docs/zh/gemini-cli-models.html)
- [site/public/docs/zh/opencode-models.html](site/public/docs/zh/opencode-models.html)
- [site/public/docs/zh/remote.html](site/public/docs/zh/remote.html)
- [site/public/llms-full.txt](site/public/llms-full.txt)
- [site/public/llms.txt](site/public/llms.txt)
- [site/public/search/en.json](site/public/search/en.json)
- [site/public/search/ja.json](site/public/search/ja.json)
- [site/public/search/zh.json](site/public/search/zh.json)
- [site/public/sitemap.xml](site/public/sitemap.xml)
- [site/search-index.mjs](site/search-index.mjs)
- [site/search.browser.mjs](site/search.browser.mjs)
- [site/search.test.mjs](site/search.test.mjs)

</details>



## Purpose and Scope
This page details the distribution, edge routing, installation, and integration documentation layer for `magpie` hosted via `usemagpie.ai`. It covers the Cloudflare Worker routing logic (`site/worker.js`), the automated POSIX shell installer (`site/public/install.sh`), the client-side import preview page (`site/public/import.html`), multilingual documentation endpoints (`site/public/docs/`), search index generation scripts (`site/search-index.mjs`, `site/docs-index.mjs`), and localization test harnesses (`site/worker.test.mjs`). These components synchronize remote web traffic, release feeds, terminal scripts, search indices, and custom URI schemes (`magpie://`) into local desktop and CLI applications.

---

## 1. Cloudflare Worker Routing (`site/worker.js`)

The `usemagpie.ai` Cloudflare Worker acts as the edge coordinator for release distribution, API translation feeds, static documentation delivery, and internationalized (i18n) landing pages [site/worker.js:1-51]().

### Endpoint Routing & Caching
The worker intercepts requests at the edge, normalizes domains from `www.usemagpie.ai` to `usemagpie.ai`, and routes specific path prefixes before falling back to static asset bundles [site/worker.js:84-123]():

*   `/api/latest`: Queries or pulls cached release information via `latest()` or `stable()`, parsing asset maps and SHA-256 sums. It accepts an optional `?lang=zh` query parameter to filter release notes by language markers (e.g., `<!-- lang:zh -->`) [site/worker.js:88-100](), [site/worker.test.mjs:105-117]().
*   `/api/notes`: Aggregates release history for client update dialogs, filtering by `?after=` and `?upto=` semver bounds [site/worker.js:118-123](), [site/worker.test.mjs:119-136]().
*   `/go/*`: Tracks partner and sponsor link clicks (`goTarget`, `sponsorTarget`), counts metrics via `waitUntil(capture(...))`, and issues HTTP 302 redirects to destination URLs [site/worker.js:107-117]().
*   `/download/*`: Resolves platform shortcuts (e.g., `mac-arm64`, `windows`, `linux`) using the `SHORT` dictionary lookup table and issues an HTTP 302 redirect to the corresponding release artifact URL [site/worker.js:61-71]().
*   `/docs/*`: Manages language negotiation for documentation pages, rewriting requests to localized subpaths (`/docs/zh/`, `/docs/ja/`) based on browser preferences or cookies [site/worker.js:73-80]().

### Localization & Language Negotiation
The worker inspects `Cookie` (`lang=...`) and `Accept-Language` headers, matching them against supported language dictionaries and rendering localized pages [site/worker.js:52-56]().

```mermaid
title "WorkerRequestRoutingAndLocalization"

graph TD
    ClientRequest["Client Request"] --> WorkerFetch["worker.fetch(req, env, ctx)" ]
    WorkerFetch --> CheckHost{{"hostname starts with www?"}}
    CheckHost -- Yes --> RedirectRoot["HTTP 302 Redirect to root domain"]
    CheckHost -- No --> CheckPath{{"url.pathname match"}}
    
    CheckPath -- "/api/latest" --> LatestHandler["latest() or stable() query"]
    CheckPath -- "/download/*" --> DownloadHandler["Resolve SHORT map & HTTP 302"]
    CheckPath -- "/go/*" --> GoHandler["goTarget() / sponsorTarget() & 302"]
    CheckPath -- "/docs/*" --> DocLangCheck{{"Language has dedicated subpath?"}}
    DocLangCheck -- Yes --> ServeLocalizedDoc["Return localized doc asset"]
    DocLangCheck -- No --> ServeEnglishDoc["Return English document asset"]
    CheckPath -- "Root /" --> PreferredLang["preferred(req) evaluation"]
    PreferredLang --> MatchLang{{"Match Cookie or Accept-Language"}}
    MatchLang -- Non-English --> RedirectLang["HTTP 302 Redirect to /lang/"]
    MatchLang -- English --> TranslateBase["env.ASSETS.fetch(req)"]
```
Sources: [site/worker.js:1-123](), [site/worker.test.mjs:1-136]()

---

## 2. Unix Installer Script (`site/public/install.sh`)

The POSIX shell script located at `site/public/install.sh` automates the download, verification, and installation of `magpie` on macOS and Linux systems via piped execution:
```sh
curl -fsSL https://usemagpie.ai/install.sh | sh
```

### System & Architecture Detection
The script executes environment probes to identify the host operating system and machine architecture:
*   **Architecture Mapping**: Evaluates `uname -m`, mapping `arm64`/`aarch64` to `arm64`, and `x86_64`/`amd64` to `amd64`.
*   **OS & GUI Detection**: 
    *   On `Darwin`, it targets the universal or architecture-specific Mac bundle (`magpie-darwin-$arch.zip`).
    *   On `Linux`, it checks for WebKit dependencies (`libwebkit2gtk-4.1.so.0`) via `ldconfig` to determine whether to install the full GUI desktop build or fall back to the headless terminal binary (`magpie-cli-linux-$arch`).

### Verification and Deployment Workflow
1.  **Release Resolution**: Fetches release metadata from `https://usemagpie.ai/api/latest` to locate the asset URL and SHA-256 checksum.
2.  **Checksum Integrity**: Downloads the artifact to a temporary directory (`mktemp -d`), computes its cryptographic hash using `sha256sum` or `shasum`, and aborts if verification fails.
3.  **Local Placement**:
    *   **macOS**: Unpacks `magpie.app` into `/Applications` (or `$HOME/Applications` if root privileges are unavailable) and creates a symbolic link at `$HOME/.local/bin/magpie`.
    *   **Linux**: Installs the binary directly to `$HOME/.local/bin/magpie`, writes an XDG desktop entry (`magpie.desktop`), copies icon assets, and registers `x-scheme-handler/magpie` handlers for deep-link integration.

Sources: [site/public/install.sh:1-93]()

---

## 3. Import Web Interface, Badges & Search Index Build

The import page (`site/public/import.html`) enables zero-config provider onboarding via shareable links. Because sensitive tokens (such as API keys) are passed via URL fragments (`#name=...&chat=...&key=...`), they never traverse network requests to the edge server.

### Fragment Processing & Custom Scheme Generation
The client-side script parses the fragment using `URLSearchParams`, matches known vendor presets, renders a confirmation card detailing the target models and endpoints, and builds a custom URI scheme link (`magpie://import?...`).

```mermaid
title "ImportFragmentProcessingToGatewayAction"

graph TD
    UserImportLink["User clicks Add-to-magpie URL"] --> LoadImportHTML["import.html load"]
    LoadImportHTML --> ExtractHash["Extract location.hash via URLSearchParams"]
    ExtractHash --> LookupPresets{{"Preset matches PRESETS dictionary?"}}
    LookupPresets -- Yes --> LoadPresetMeta["Assign Brand Name & Endpoints"]
    LookupPresets -- No --> FallbackRaw["Use raw URL parameter values"]
    
    LoadPresetMeta --> RenderPreviewCard["Render UI card with hosts & model badges"]
    FallbackRaw --> RenderPreviewCard
    
    RenderPreviewCard --> ClickOpen["User clicks Open in magpie"]
    ClickOpen --> TriggerScheme["Invoke magpie://import?preset=...&key=..."]
    TriggerScheme --> LocalGateway["Local Desktop / CLI Application Import Handler"]
```
Sources: [site/public/import.html:1-162]()

### Add-to-Magpie Badge Integration
External documentation and provider hubs embed standardized SVG badges (`site/public/img/add-to-magpie.svg`) to invite users to add relay services directly to their local gateway instances.

Sources: [site/public/img/add-to-magpie.svg:1-6]()

### Search Index Generation (`site/search-index.mjs` & `site/docs-index.mjs`)
Documentation search capabilities are powered by static search indices built at release time. The `site/search-index.mjs` and `site/docs-index.mjs` scripts crawl HTML documents across English, Chinese, and Japanese directories, extracting headings, semantic text fragments, and metadata sums (`site/docs-index.sums`) to compile localized search dictionaries (`site/public/search/en.json`, `zh.json`, `ja.json`).

```mermaid
title "SearchIndexBuildPipeline"

graph TD
    CrawlDocs["Crawl /site/public/docs/"] --> ParseHTML["Parse HTML DOM structures"]
    ParseHTML --> ExtractNodes["Extract titles, headings, and paragraph tokens"]
    ExtractNodes --> ComputeSums["Generate checksums via site/docs-index.mjs"]
    ComputeSums --> BuildJSON["Compile localized dictionaries in site/public/search/"]
    BuildJSON --> OutputEn["en.json"]
    BuildJSON --> OutputZh["zh.json"]
    BuildJSON --> OutputJa["ja.json"]
```
Sources: [site/search-index.mjs:1-79](), [site/docs-index.mjs:1-39](), [site/public/search/en.json:1]()

Sources: [site/public/import.html:1-162](), [site/public/img/add-to-magpie.svg:1-6](), [site/search-index.mjs:1-79](), [site/docs-index.mjs:1-39]()

---

## 4. Documentation & Multi-Language Synchronization (`docs/`, `zh/`, `ja/`)

The documentation corpus provides structured guides for getting started (`start`), intent routing (`intent`), plugin development (`plugins`), and provider imports (`import`), maintained in English, Chinese (`zh`), and Japanese (`ja`) [site/public/docs/start.html:1-413](), [site/public/docs/zh/start.html:1-413](), [site/public/docs/ja/start.html:1-413]().

### Multilingual Validation & Test Suite
To prevent desynchronization between localized dictionaries and code templates, `site/worker.test.mjs` executes assertions against translation keys (`data-i18n`), release note markers (`<!-- lang:zh -->`), and content formatting rules [site/worker.test.mjs:1-140](). The test suite mocks Cloudflare KV caches and GitHub API responses to guarantee robust localization behavior under network partitions or rate-limiting events.

Sources: [site/worker.test.mjs:1-140](), [site/public/docs/start.html:1-413](), [site/public/docs/zh/start.html:1-413](), [site/public/docs/ja/start.html:1-413]()

---

# Page: Glossary

# Glossary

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
This page defines core domain concepts, architectural terms, and specialized features specific to `magpie`. Each entry includes its technical definition, role in the system, and primary code pointers to facilitate navigation through the codebase.

---

## 1. Core Domain Entities

### Agent
An AI coding assistant (e.g., Claude Code, Codex CLI, Gemini CLI, OpenCode) that runs locally on the user's machine and expects a standard LLM backend API. Magpie detects these agents, intercepts or rewrites their configuration files, and routes their requests through the local proxy [internal/agent/agents.go:28-77]().

### Provider
A configured model vendor or endpoint (such as DeepSeek, Anthropic, or a custom relay) defined by a base URL, API key, and exposed model lists. Providers are stored persistently in providers configuration files [docs/reference.md:56-61]().

### Preset
A built-in template representing a known vendor, relay, or local server (e.g., Ollama, DeepSeek, OpenRouter) containing default endpoints, documentation links, and model pick heuristics [docs/reference.md:56-61]().

### Protocol
An API wire format that magpie can speak or translate between. Supported values include OpenAI Chat Completions (`chat`), OpenAI Responses (`responses`), Anthropic Messages (`anthropic`), and Google Gemini (`gemini`) [docs/subsystems/gateway-routing.md:3-6]().

### Catalog
The unified model database synchronized from `models.dev` and vendor APIs, which defines available models, display names, pricing, and reasoning effort levels across all connected providers [docs/reference.md:62-72]().

### Group
User-made routing groups from the Routing view or derived auto-groups, combining multiple provider models into a single virtual endpoint (`group/<id>`) that distributes load and provides resilience [docs/subsystems/gateway-routing.md:1-8]().

### Profile
A named snapshot of agent configurations and settings that allows users to save and restore complete setup states with a single click [docs/reference.md:81-84]().

Title: Core Domain Entities Mapping
```mermaid
graph TD
  AgentNode["agent.Clients" / "internal/agent/agents.go"] -->|"HTTP Request"| ServerNode["Server.ServeHTTP" / "internal/gateway/gateway.go"]
  ServerNode -->|"Catalog Lookup"| CatalogNode["catalog.Get" / "internal/catalog/catalog.go"]
  ServerNode -->|"Resolves Provider"| ProviderNode["provider.Provider" / "internal/provider/provider.go"]
  ProviderNode -->|"Applies Preset"| PresetNode["Preset" / "internal/provider/preset.go"]
  ProviderNode -->|"Target Protocol"| ProtocolNode["Protocol" / "internal/provider/provider.go"]
  ServerNode -->|"Routing Group"| GroupNode["GroupFor" / "internal/provider/group.go"]
```
Sources: internal/agent/agents.go:28-70, internal/gateway/gateway.go:56-88, internal/catalog/catalog.go:1-60, internal/provider/provider.go:19-85, internal/provider/group.go:1-40

Sources: internal/agent/agents.go:28-77, internal/gateway/gateway.go:56-88, internal/catalog/catalog.go:1-60, internal/provider/provider.go:19-85, internal/provider/group.go:1-40, docs/reference.md:56-84, docs/subsystems/gateway-routing.md:1-8

---

## 2. Authentication & Sessions

### Account
An authenticated session linked to an agent subscription (such as a Claude Pro/Max or ChatGPT Plus subscription). Magpie reads these native credentials directly from disk or the OS Keychain so other agents can utilize the subscription models through the gateway [docs/reference.md:52-55]().

### Login
A remembered subscription account stored in `logins.json`, enabling users to switch between multiple credentials for the same agent without re-running the browser OAuth flow [README.md:71-72]().

### Exclusion
An agent sign-in detected on the machine that the user has explicitly chosen to remove or hide from magpie’s provider list [docs/reference.md:71-72]().

### PKCE
Proof Key for Code Exchange (RFC 7636), utilized during OAuth sign-in flows to securely authenticate users against vendor authorization servers like Anthropic and OpenAI without exposing client secrets [docs/subsystems/gateway-routing.md:1-25]().

Title: Authentication Data Flow
```mermaid
graph TD
  OAuthNode["OAuthCallback" / "internal/provider/signin.go"] -->|"Persists"| LoginNode["LoginRecord" / "internal/provider/logins.go"]
  LoginNode -->|"Hydrates"| AccountNode["Account Struct" / "internal/provider/account.go"]
  AccountNode -->|"Filters Exclusion"| ExclusionNode["Exclusion Check" / "internal/provider/account.go"]
```
Sources: internal/provider/signin.go:80-124, internal/provider/logins.go:25-32, internal/provider/account.go:35-86

Sources: internal/provider/signin.go:80-124, internal/provider/logins.go:25-32, internal/provider/account.go:35-86, docs/reference.md:52-55, docs/subsystems/gateway-routing.md:1-25

---

## 3. Gateway, Routing & Resilience

### Gateway
The local HTTP proxy running on a loopback address (`127.0.0.1:3425`) that accepts agent requests, performs protocol translation, handles fallbacks, and records telemetry [internal/gateway/gateway.go:41-48]().

### Call
A data structure representing an individual request handled by the gateway, storing execution timing, status codes, token usage statistics, and request/response payloads for debugging views [internal/gateway/gateway.go:56-74]().

### Passthrough
A routing mode where requests are forwarded directly to the upstream vendor without schema transformation because the client and upstream speak the exact same protocol [docs/subsystems/gateway-routing.md:4-8]().

### Translate
The process of converting wire formats between different vendor schemas on the fly (e.g., transforming an Anthropic Messages request into OpenAI Chat Completions when routing through a non-Anthropic compatible backend) [docs/subsystems/gateway-routing.md:4-8]().

### Candidate
An eligible upstream key, account, or fallback model evaluated during request planning for a provider or routing group [internal/gateway/fallback.go:38-61]().

### Weighed
The process of evaluating candidates using allowance metrics, rate-limit state, and weighting modes (`smart`, `order`, `rotate`, `usage`, `pace`) to determine dispatch order [docs/subsystems/gateway-routing.md:1-15]().

### Affinity
A conversation stickiness mechanism ensuring subsequent turns stay with the key or account that answered previously, preserving vendor prompt caches [internal/gateway/fallback.go:54-60]().

### Sink
A resilience behavior where a key or account returning 429 despite available quota is temporarily moved to the back of the candidate queue [internal/gateway/fallback.go:36-36]().

### Fallback
An automated resilience mechanism where, if a primary provider fails due to rate limits, quota exhaustion, or server errors before any response bytes are sent, magpie automatically retries the request against an ordered list of backup models [internal/gateway/fallback.go:3-15]().

### Intent Routing
A small decider model mechanism that classifies each incoming turn to route complex requests to powerful models and quick queries to fast, cheap models [docs/subsystems/gateway-routing.md:1-25]().

### Gateway Key
An access key managed via `magpie gateway-key` that allows external clients or shared gateway instances to authenticate against magpie with per-key quotas and model restrictions [docs/subsystems/gateway-routing.md:18-18]().

### Sub2API
An integration pattern for API relays offering windowed token usage limits (e.g., 5-hour, daily, weekly windows) where allowances are read via usage endpoints [docs/reference.md:57-59]().

### Luna Reserve
Internal backend resource management and state handling for Codex / ChatGPT bridge interactions [internal/gateway/codex_backend.go:28-40]().

### Cloak
Specialized request proxying (`claude_cloak`) managing MCP bridging and header injections required to serve Claude Pro/Max subscriptions correctly via the local gateway [docs/subsystems/gateway-routing.md:1-25]().

Title: Gateway Routing and Fallback Pipeline
```mermaid
graph TD
  ServerNode["gateway.Server.ServeHTTP" / "internal/gateway/gateway.go"] -->|"Match Route"| ProtocolCheck{"Compatible Protocol?"}
  ProtocolCheck -->|"Yes"| PassthroughNode["gateway.PassthroughHandler" / "internal/gateway/gateway.go"]
  ProtocolCheck -->|"No"| TranslateNode["gateway.TranslateSchema" / "internal/gateway/gateway.go"]
  PassthroughNode --> CandidateNode["fallback.Candidate" / "internal/gateway/fallback.go"]
  TranslateNode --> CandidateNode
  CandidateNode -->|"Weighed Selection"| AffinityNode["fallback.AffinityCheck" / "internal/gateway/fallback.go"]
  AffinityNode -->|"Rate Limit / 429"| FallbackNode["fallback.Chain" / "internal/gateway/fallback.go"]
  AffinityNode -->|"Success"| VendorNode["Upstream Vendor"]
  FallbackNode --> VendorNode
```
Sources: internal/gateway/gateway.go:41-74, internal/gateway/fallback.go:3-149, docs/subsystems/gateway-routing.md:4-8

Sources: internal/gateway/gateway.go:38-74, internal/gateway/fallback.go:3-61, internal/gateway/codex_backend.go:28-40, docs/subsystems/gateway-routing.md:1-25, docs/reference.md:57-59

---

## 4. Configuration, Storage & System Operations

### Surgical Edit
Precise file modification logic (`internal/edit`) capable of updating JSON, TOML, environment files, or text configurations while strictly preserving existing comments, whitespace, and formatting [docs/reference.md:43-45]().

### Stash
A temporary storage mechanism used by agent adapters to back up original configuration files before performing modifications or legacy migrations [docs/subsystems/agent-wiring.md:20-20]().

### Drift
The state where an agent's underlying configuration file has been modified externally or drifted from magpie's applied state ledger (`applied.json`) [docs/subsystems/agent-wiring.md:8-19]().

### Wired / Joined
The status of an agent whose configuration has been successfully integrated or linked to magpie's local gateway endpoint and managed model pointer [docs/subsystems/agent-wiring.md:3-9]().

### Tier / Flavor
Configuration parameters representing reasoning effort levels (e.g., minimal, low, medium, high, max) passed to advanced reasoning models [docs/reference.md:80-90]().

### Mover / Retired Built-in
Built-in vendor endpoints or model definitions that have been deprecated, migrated, or marked as retired (`provider.Unretire`) by upstream changes, tracked dynamically to clean up routing catalogs [internal/gateway/routing.go:89-91]().

### Mask Record
Persistent audit logs and storage entries (`internal/maskrec`, `gateway/masked.go`) that record PII redaction and masking events applied to outbound prompts before transmission [internal/gateway/gateway.go:43-46]().

Title: Configuration Drift and Surgical Editing Flow
```mermaid
graph TD
  ConfigFile["agent.Config" / "internal/agent/applied.go"] -->|"Drift Check"| AppliedLedger["agent.AppliedLedger" / "internal/agent/applied.go"]
  AppliedLedger -->|"External Modification"| DriftState["Drift State" / "docs/subsystems/agent-wiring.md"]
  DriftState -->|"Reapply / Surgical Edit"| EditEngine["edit.SetJSON" / "internal/edit"]
  EditEngine -->|"Preserves Formatting"| ConfigFile
  StashBackup["agent.Stash" / "internal/agent/stash.go"] -->|"Snapshots"| ConfigFile
```
Sources: docs/reference.md:43-45, docs/subsystems/agent-wiring.md:3-21, internal/agent/applied.go:1-50, internal/gateway/routing.go:89-91, internal/gateway/gateway.go:43-46

Sources: docs/reference.md:43-45, docs/subsystems/agent-wiring.md:3-20, internal/agent/applied.go:1-50, internal/gateway/routing.go:89-91, internal/gateway/gateway.go:43-46

---

## 5. Library, Plugins & Extensions

### RTK
Token-saver tool integration hooks installed per agent to reduce context overhead [docs/subsystems/library.md:1-25]().

### Skill
Sharable capability bundles containing `SKILL.md` definitions synced across agent environments from the shared library plane [docs/subsystems/library.md:1-25]().

### MCP Server
Model Context Protocol servers (stdio, HTTP, SSE) distributed via the library and integrated into agents for tool execution [docs/subsystems/library.md:1-25]().

### Plugin
JavaScript-based runtimes (`internal/plugin`) supporting community provider packages and custom gateway middleware [internal/gateway/gateway.go:34-39]().

### Middleware
Gateway interceptors implemented through plugins or internal hooks that inspect, rewrite, or log every incoming request and outgoing response [docs/subsystems/gateway-routing.md:10-12]().

### Quick Panel
A compact desktop GUI component or tray menu panel designed for rapid switching of default models, checking usage limits, and managing active agents [docs/reference.md:15-18]().

### Usage Ledger
Persistent accounting ledger tracking token counts, cache hits, cost estimates, and rate-limit windows across sessions and providers [internal/gateway/gateway.go:38-38]().

Title: Library and Plugin Integration Architecture
```mermaid
graph TD
  LibrarySync["library.Sync" / "internal/library/sync.go"] -->|"Installs"| RTKHook["RTK Hook" / "docs/subsystems/library.md"]
  LibrarySync -->|"Syncs"| SkillMarkdown["Skill SKILL.md" / "internal/library/skills.go"]
  LibrarySync -->|"Deploys"| MCPServer["MCP Server" / "internal/library/mcp.go"]
  PluginHost["plugin.Host" / "internal/plugin/host.go"] -->|"Executes"| MiddlewareInterceptor["gwmw.Middleware" / "docs/subsystems/gateway-routing.md"]
  PluginHost -->|"Reports"| UsageLedger["usage.Ledger" / "internal/usage/ledger.go"]
```
Sources: internal/gateway/gateway.go:34-39, internal/library/sync.go:1-30, internal/library/skills.go:1-20, internal/library/mcp.go:1-20, docs/subsystems/library.md:1-25, docs/reference.md:15-18

Sources: internal/gateway/gateway.go:34-39, docs/subsystems/library.md:1-25, docs/subsystems/gateway-routing.md:10-12, docs/reference.md:15-18