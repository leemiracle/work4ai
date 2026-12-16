<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/cli.ts](packages/cli/src/cli.ts)
- [packages/cli/test/integration/cli-help.test.mjs](packages/cli/test/integration/cli-help.test.mjs)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/profiles/launch-service.ts](packages/core/src/profiles/launch-service.ts)
- [packages/core/test/architecture/gateway-service-architecture.test.mjs](packages/core/test/architecture/gateway-service-architecture.test.mjs)
- [packages/core/test/unit/profiles/profile-gateway-probe.test.mjs](packages/core/test/unit/profiles/profile-gateway-probe.test.mjs)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Claude Code Router (CCR) is a local model gateway and control plane designed to route requests from AI coding agents—such as Claude Code, Codex, and ZCode—to your preferred LLM providers [README.md:35-40](). This page provides a high-level quick-start overview of installing CCR, configuring providers, launching the gateway, and connecting agents, while linking to detailed child pages for deeper configuration.

## Quick Start Workflow

To get up and running, follow these core steps:

1. **Installation**: Download the desktop application for macOS, Windows, or Linux, or install the npm CLI package [README.md:164-180]().
2. **Add a Provider**: Configure your first LLM provider using built-in presets or custom endpoints [README.md:72]().
3. **Start the Gateway**: Activate the local HTTP server to begin intercepting traffic [package.json:33-36]().
4. **Connect an Agent**: Configure an agent profile to route your coding tools through the CCR gateway endpoint [packages/cli/src/cli.ts:122-150]().

Title: CCR Desktop Initialization and Logic Mapping
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["User wants to route Claude Code"]
        Launch["First Launch of Desktop App"]
    end

    subgraph "Code Entity Space (Electron Main)"
        Main["main.ts / main-app.ts"]
        InitDB["loadAppConfig()"]
        Sqlite["config.sqlite"]
    end

    subgraph "Code Entity Space (Services)"
        Gateway["GatewayService"]
        ProviderStore["GatewayProviderConfig"]
        AgentStore["ProfileConfig"]
    end

    User --> Launch
    Launch --> Main
    Main --> InitDB
    InitDB -->|creates/reads| Sqlite
    Main --> Gateway
    Gateway -->|loads| ProviderStore
    Gateway -->|loads| AgentStore
```

Sources: [README.md:44-55](), [README.md:80-84]()

---

## 2.1. Installation

CCR is distributed as a standalone desktop application for macOS, Windows, and Linux, as well as an npm CLI package (`@musistudio/claude-code-router`) [package.json:2-3](). On first launch, it initializes a local configuration directory and SQLite database (`config.sqlite`) to store credentials, routing rules, and logs.

For detailed instructions on platform-specific installation, config directory paths, and legacy migration, see [Installation](#2.1).

Sources: [package.json:2-3](), [README.md:164-180]()

---

## 2.2. Adding Your First Provider

Before routing requests, you must add at least one upstream LLM provider. CCR includes presets for popular services like OpenAI, Anthropic, Gemini, and DeepSeek, as well as support for custom OpenAI-compatible endpoints [README.md:72]().

Title: Provider Configuration and Probing Bridge
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserIntent["User adds Anthropic provider preset"]
        TestConn["Verify model connectivity"]
    end

    subgraph "Code Entity Space"
        UI["Packages/ui ProvidersView"]
        IPC["Electron IPC main handlers"]
        Probe["probeProtocolSupport()"]
        Store["config.sqlite / api-keys.sqlite"]
    end

    UserIntent --> UI
    UI -->|invoke addProvider| IPC
    IPC --> Probe
    Probe -->|save valid schema| Store
    Store --> TestConn
```

For a walkthrough on using presets, running protocol probing, and saving configurations, see [Adding Your First Provider](#2.2).

Sources: [README.md:72](), [packages/cli/src/cli.ts:122-126]()

---

## 2.3. Starting the Gateway and Connecting an Agent

The **Gateway** is the core HTTP server component that listens for incoming agent requests [packages/core/package.json:5-9](). Once running, agent profiles can be configured via environment variables or settings injections to direct traffic through CCR [packages/cli/src/cli.ts:122-189]().

| Agent Tool | Configuration Method | Primary Override / Target |
| :--- | :--- | :--- |
| **Claude Code** | CLI Wrapper / Env Vars | `ANTHROPIC_BASE_URL` [README.md:80-85]() |
| **Codex** | `.codex/config.toml` | `endpoint` [README.md:89-94]() |
| **ZCode** | App Settings Injection | Local Gateway Port [README.md:133-138]() |

For details on starting the gateway, creating client API keys, and verifying traffic via request logs, see [Starting the Gateway and Connecting an Agent](#2.3).

Sources: [packages/core/package.json:5-9](), [packages/cli/src/cli.ts:122-189]()

---

## 2.4. CLI and Web Management UI

For headless or CLI-first environments, CCR provides the `ccr` command-line interface supporting commands like `ccr start`, `ccr ui`, `ccr stop`, `ccr serve`, and profile launches [packages/cli/src/cli.ts:74-115](). It manages background services, management token authentication, and the headless web management server.

For comprehensive CLI usage and management server options, see [CLI and Web Management UI](#2.4).

Sources: [packages/cli/src/cli.ts:74-115](), [packages/cli/test/integration/cli-help.test.mjs:25-35]()

---

## 2.5. Docker Deployment

CCR can be run headlessly inside Docker containers using the provided Dockerfiles, docker-compose configurations, and build scripts [package.json:39-60](). This enables containerized gateway setups and continuous integration workflows.

For details on container setup, volumes, and release workflows, see [Docker Deployment](#2.5).

Sources: [package.json:39-60]()

---

