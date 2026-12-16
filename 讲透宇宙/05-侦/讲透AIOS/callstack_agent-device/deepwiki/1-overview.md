<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [packages/provider-testmu/README.md](packages/provider-testmu/README.md)
- [packages/provider-testmu/package.json](packages/provider-testmu/package.json)
- [packages/provider-testmu/src/connection.ts](packages/provider-testmu/src/connection.ts)
- [packages/provider-testmu/src/index.ts](packages/provider-testmu/src/index.ts)
- [packages/provider-testmu/src/plugin.ts](packages/provider-testmu/src/plugin.ts)
- [packages/provider-testmu/tsconfig.json](packages/provider-testmu/tsconfig.json)
- [packages/provider-testmu/tsdown.config.ts](packages/provider-testmu/tsdown.config.ts)
- [packages/proxy/package.json](packages/proxy/package.json)
- [scripts/__tests__/mcp-metadata.test.ts](scripts/__tests__/mcp-metadata.test.ts)
- [scripts/check-provider-plugin.mjs](scripts/check-provider-plugin.mjs)
- [scripts/sync-mcp-metadata.mjs](scripts/sync-mcp-metadata.mjs)
- [server.json](server.json)
- [skills/agent-device/SKILL.md](skills/agent-device/SKILL.md)
- [smithery.yaml](smithery.yaml)
- [src/__tests__/cloud-connect-testmu.test.ts](src/__tests__/cloud-connect-testmu.test.ts)
- [src/cli.ts](src/cli.ts)
- [src/daemon.ts](src/daemon.ts)
- [test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts](test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts)
- [website/docs/docs/commands.md](website/docs/docs/commands.md)
- [website/docs/docs/introduction.md](website/docs/docs/introduction.md)
- [website/docs/docs/testmu.md](website/docs/docs/testmu.md)

</details>



`agent-device` is an agent-native CLI and automation framework designed to give AI agents (like Codex, Cursor, or Claude) direct operational capabilities on real mobile, TV, desktop, and web applications [README.md:16-22](). Unlike traditional E2E testing frameworks, it is specifically optimized for the agentic loop by providing token-efficient UI accessibility snapshots, semantic element references (e.g., `@ref`), and on-demand evidence collection [README.md:16-22]().

It supports a broad spectrum of platforms including **iOS**, **Android**, **HarmonyOS**, **tvOS**, **Android TV**, **Amazon Vega OS TV**, **macOS**, **Linux**, and **Web** [package.json:4-5](), [website/docs/docs/introduction.md:6-10]().

Sources: [README.md:16-22](), [package.json:4-5](), [website/docs/docs/introduction.md:6-10]()

## Architecture Layers

The system is organized into three primary architectural layers that coordinate communication between client interfaces and execution environments.

### 1. User Interface Layer (CLI & MCP Server)
The primary entry point for human users and AI agents:
* **CLI (`bin/agent-device.mjs`)**: A Node.js command-line interface [package.json:85-87]() managed by `runCli` [src/cli.ts:135-144](). It parses raw arguments and routes commands to the background daemon.
* **MCP Server (`server.json`)**: Implements the Model Context Protocol [server.json:1-5](), exposing CLI commands as structured tools over a `stdio` JSON-RPC 2.0 pipeline.

### 2. Daemon Layer
The background orchestration engine:
* **Daemon Runtime (`src/daemon.ts`)**: Initiated via `runDaemon` [src/daemon.ts:32-44](), it coordinates local background state, handles session management, and exposes an HTTP/JSON-RPC server.
* **Request Handling & Routing**: Manages request admission, target resolution, execution locking, and handler chain execution.

### 3. Platform & Provider Layer
The execution backends:
* **Platform Runtimes**: Low-level platform drivers (such as Apple `simctl`/XCTest wrappers, Android ADB executors, and Linux AT-SPI2 bridges) that translate abstract commands into system-level actions.
* **Provider Plugins**: Extensions supporting cloud device providers (e.g., TestMu, BrowserStack, AWS Device Farm) via WebDriver or custom adapters [packages/provider-testmu/package.json:34-51]().

Sources: [package.json:85-87](), [src/cli.ts:135-144](), [server.json:1-5](), [src/daemon.ts:32-44](), [packages/provider-testmu/package.json:34-51]()

### System Entity Map

The following diagram bridges the high-level architecture to the specific code entities responsible for each layer.

```mermaid
graph TD
  subgraph "Interface_Layer"
    CLI["bin/agent-device.mjs"]
    MCP["server.json"]
    CLIParser["src/cli.ts:runCli"]
  end

  subgraph "Daemon_Layer"
    DaemonRuntime["src/daemon.ts:runDaemon"]
  end

  subgraph "Platform_Layer"
    TestMuPlugin["packages/provider-testmu/package.json"]
  end

  CLI --> CLIParser
  MCP --> DaemonRuntime
  CLIParser --> DaemonRuntime
  DaemonRuntime --> TestMuPlugin
```
Sources: [package.json:85-87](), [src/cli.ts:135-144](), [server.json:1-5](), [src/daemon.ts:32-44](), [packages/provider-testmu/package.json:34-51]()

## Core Flow: From Command to Device

When an agent issues a command (e.g., opening an application or pressing an element), it flows through the system via a standardized client-daemon pipeline:

1. **Invocation**: The CLI entry point parses inputs and initializes command execution [src/cli.ts:135-144]().
2. **Transport**: The client transport ensures the local daemon is running and transmits the JSON-RPC request over HTTP [src/cli.ts:75-85]().
3. **Execution & Dispatch**: The daemon routes the request to the appropriate platform handler or provider plugin [src/daemon.ts:32-44]().

### Execution Pipeline Sequence

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant CLI as "src/cli.ts:runCli"
    participant Daemon as "src/daemon.ts:runDaemon"
    participant Plugin as "packages/provider-testmu"

    Agent->>CLI: "agent-device open App"
    CLI->>Daemon: "JSON-RPC Request"
    Daemon->>Plugin: "Allocate & Open"
    Plugin-->>Agent: "{ success: true }"
```
Sources: [src/cli.ts:135-144](), [src/daemon.ts:32-44](), [packages/provider-testmu/package.json:34-51]()

## Navigation and Child Pages

For more detailed technical documentation, refer to the child pages below:

* For installation, environment setup, and first-run workflows, see [Getting Started](#1.1).
* For foundational terminology including `Session`, `Interactor`, `Provider`, `Lease`, and `@ref`, see [Core Concepts and Domain Vocabulary](#1.2).

Sources: [README.md:38-46](), [website/docs/docs/commands.md:5-10]()

---

