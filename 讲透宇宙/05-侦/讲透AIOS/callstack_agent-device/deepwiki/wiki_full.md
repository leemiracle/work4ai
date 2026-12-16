# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/__tests__/agent-setup-startup-contract.test.ts](scripts/__tests__/agent-setup-startup-contract.test.ts)
- [scripts/__tests__/npm-skills-exclusion.test.ts](scripts/__tests__/npm-skills-exclusion.test.ts)
- [scripts/__tests__/simulator-skills-contract.test.ts](scripts/__tests__/simulator-skills-contract.test.ts)
- [skills/android-emulator/SKILL.md](skills/android-emulator/SKILL.md)
- [skills/ios-simulator/SKILL.md](skills/ios-simulator/SKILL.md)
- [website/docs/docs/agent-setup.md](website/docs/docs/agent-setup.md)
- [website/docs/docs/installation.md](website/docs/docs/installation.md)
- [website/docs/docs/quick-start.md](website/docs/docs/quick-start.md)
- [website/docs/index.md](website/docs/index.md)
- [website/rspress.config.ts](website/rspress.config.ts)

</details>



This page covers the installation, platform requirements, daemon setup, first-run walkthrough, and AI agent configuration for `agent-device`. It establishes the foundational connection path between the CLI, background daemon, and target platform runners across mobile, TV, desktop, and web environments [website/docs/docs/installation.md:1-15]().

---

## Installation and System Requirements

Install `agent-device` on the machine where your coding agent or terminal commands run [website/docs/docs/installation.md:8-8]().

### Requirements
- **Node.js**: Version `22.12` or newer is required [website/docs/docs/installation.md:12-12](). Node.js `24` or newer is required for web automation [website/docs/docs/installation.md:13-13]().
- **iOS / macOS**: Xcode for simulator and device automation using `simctl` and `devicectl` [website/docs/docs/installation.md:16-16](). Set `DEVELOPER_DIR` or use `xcode-select -p` [website/docs/docs/installation.md:17-20](). Swift 5.9+ is required for building local macOS desktop helper binaries [website/docs/docs/installation.md:24-24]().
- **Android**: Android SDK and ADB (`adb`) [website/docs/docs/installation.md:21-21]().
- **HarmonyOS**: HarmonyOS Command Line Tools (`hdc` via `HDC_SDK_PATH`, `DEVECO_SDK_HOME`, or `HARMONYOS_COMMAND_LINE_TOOLS`) [website/docs/docs/installation.md:22-22]().
- **Vega OS TV**: Amazon Vega Developer Tools and a matching Vega SDK / Virtual Device (VVD) [website/docs/docs/installation.md:23-23]().

### Global Installation
```bash
npm install -g agent-device@latest
agent-device doctor
agent-device --version
```
Run `agent-device doctor` to verify local toolchains and device states before executing automated runs [website/docs/docs/installation.md:35-36](). To install nightly builds directly from the main branch:
```bash
npm install -g agent-device@nightly
```
Set `AGENT_DEVICE_NO_UPDATE_NOTIFIER=1` to disable periodic update checks [website/docs/docs/installation.md:56-56]().

Sources: [website/docs/docs/installation.md:10-68]()

---

## Architecture and Daemon Lifecycle

The system operates via a client-daemon architecture. The CLI or MCP server communicates with a background `agent-device` daemon over JSON-RPC [website/docs/docs/commands.md:84-84](). 

### State Directory and Connection Types
The daemon manages device sessions, leases, and command executions, caching state in `~/.agent-device` (overridden via `AGENT_DEVICE_STATE_DIR`) [src/cli.ts:174-183](), [website/docs/docs/installation.md:88-88](). Connections can be local (default socket/port), remote (using `--daemon-base-url` and `--daemon-auth-token`) [website/docs/docs/commands.md:87-88](), or via the stdio Model Context Protocol (MCP) server [website/docs/docs/agent-setup.md:56-56]().

**Diagram: Command Dispatch Pipeline**
```mermaid
graph TD
  subgraph "CLI Space"
    A["runCli()"] --> B["resolveCliOptions()"]
    B --> C["tryRunClientBackedCommand()"]
  end

  subgraph "Daemon Space"
    C --> D["sendToDaemon()"]
    D -- "JSON-RPC" --> E["startDaemonRuntime()"]
    E --> F["dispatchCommand()"]
    F --> G["getInteractor()"]
  end

  subgraph "Code Entity Space"
    G --> H["iosInteractor"]
    G --> I["androidInteractor"]
    G --> J["webInteractor"]
  end
```
Sources: [src/cli.ts:75-114](), [src/cli.ts:15-15](), [src/daemon.ts:4-8](), [src/core/dispatch.ts:42-60](), [src/core/dispatch.ts:146-186]()

---

## First-Run Walkthrough and Core Workflow

Device automation typically follows an open-snapshot-act-verify loop [website/docs/docs/quick-start.md:11-37]().

### 1. Booting a Target
```bash
agent-device boot --platform ios
agent-device boot --platform android --device Pixel_9_Pro_XL --headless
```
The `boot` command ensures the target environment is initialized without launching a specific application package [website/docs/docs/commands.md:57-57]().

### 2. Opening an Application
```bash
agent-device open SampleApp --platform ios
```
Opens the target app bundle ID, package name, or URL [website/docs/docs/commands.md:44-44]().

### 3. Snapshotting and Interaction
Snapshots render the accessibility tree into structured, token-efficient text nodes assigned with semantic references (e.g., `@e1`, `@e2`) [README.md:85-85]().
```bash
agent-device snapshot -i
agent-device click @e2
agent-device fill @e3 "test@example.com"
```

**Diagram: Interaction Execution and Parsing**
```mermaid
graph LR
  subgraph "Command Parsing"
    P["parseRawArgs()"] --> S["getCommandSchema()"]
    S --> F["finalizeParsedArgs()"]
  end

  subgraph "Interaction Handlers"
    F --> H1["handleFillCommand()"]
    F --> H2["handlePressCommand()"]
    F --> H3["handleScrollCommand()"]
  end

  subgraph "Platform Interactor"
    H1 --> INT["Interactor.fill()"]
    H2 --> INT
    H3 --> INT
  end
```
Sources: [src/utils/args.ts:43-109](), [src/utils/command-schema.ts:27-30](), [src/core/dispatch.ts:19-34](), [src/core/dispatch.ts:146-186]()

Sources: [website/docs/docs/quick-start.md:11-73]()

---

## AI Agent and MCP Setup

Coding agents can interact with `agent-device` via skills and project rules or structured tools over MCP [website/docs/docs/agent-setup.md:8-10]().

### Installing Agent Skills
```bash
npx skills add callstack/agent-device
```
Skills configure agents to start work immediately with `open` and reference installed CLI help topics [website/docs/docs/agent-setup.md:22-29]().

### MCP Server Configuration
To expose installed CLI commands as structured tools for MCP clients (such as Claude Desktop or Cursor), add the following configuration [website/docs/docs/agent-setup.md:56-76]():
```json
{
  "mcpServers": {
    "agent-device": {
      "command": "agent-device",
      "args": ["mcp"]
    }
  }
}
```

Sources: [website/docs/docs/agent-setup.md:8-92]()

---

# Page: Core Concepts and Domain Vocabulary

# Core Concepts and Domain Vocabulary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTEXT.md](CONTEXT.md)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+AXSnapshotFallback.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+AXSnapshotFallback.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandDispatch.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandDispatch.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandExecution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandExecution.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandJournal.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandJournal.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Environment.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Environment.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Lifecycle.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Lifecycle.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Models.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Models.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+PrivateAXPresentation.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+PrivateAXPresentation.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Snapshot.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Snapshot.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotCapturePlan.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotCapturePlan.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Transport.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Transport.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertDispatchTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertDispatchTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+CommandDispatchTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+CommandDispatchTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+LifecycleCacheTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+LifecycleCacheTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+LifecycleTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+LifecycleTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+ModelsTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+ModelsTests.swift)
- [contracts/fixtures/alert-command-traits.json](contracts/fixtures/alert-command-traits.json)
- [contracts/fixtures/dispatch-disclosure.json](contracts/fixtures/dispatch-disclosure.json)
- [docs/adr/0004-ios-snapshot-backend-strategy.md](docs/adr/0004-ios-snapshot-backend-strategy.md)
- [packages/platform-apple/src/runner/__tests__/index-dispatch-disclosure.test.ts](packages/platform-apple/src/runner/__tests__/index-dispatch-disclosure.test.ts)
- [packages/platform-apple/src/runner/runner-contract.ts](packages/platform-apple/src/runner/runner-contract.ts)
- [website/docs/docs/configuration.md](website/docs/docs/configuration.md)
- [website/docs/docs/sessions.md](website/docs/docs/sessions.md)

</details>



This page defines the foundational domain terms, architectural layers, and technical entities used throughout the `agent-device` codebase. These canonical names govern code structures, tests, issues, and Architecture Decision Records (ADRs), bridging human automation intent with low-level platform drivers.

---

## Sessions, Targets, and Platform Taxonomy

Automation in `agent-device` is structured around platform families, leaves, runtime owners, and stateful sessions [CONTEXT.md:9-30]().

*   **Platform family**: An internal ownership group of related automation platforms, such as Apple, Android, HarmonyOS, Vega, Linux, and Web [CONTEXT.md:9-11]().
*   **Platform leaf**: A concrete operating system and device shape classified independently, such as an iOS simulator, physical iOS device, tvOS, or macOS [CONTEXT.md:13-15]().
*   **Runtime owner**: The specific local platform module or provider runtime that executes behavior for an ownership-qualified device [CONTEXT.md:27-29]().
*   **Session**: Daemon-owned state for one selected target and its open application or surface [CONTEXT.md:55-56](). Sessions tie commands to a device and app so state and snapshots carry forward across steps [website/docs/docs/sessions.md:7-8]().
*   **Device lease**: Logical remote ownership of a selected device for a tenant, run, or client [CONTEXT.md:61-62]().
*   **Runner lease**: A mutual-exclusion guard for a platform helper process (such as an XCTest runner bundle), distinct from remote client ownership [CONTEXT.md:67-68]().

### Platform and Runtime Resolution Diagram

The following diagram bridges the natural language concept of targeting a platform to its concrete code execution path in the daemon and platform modules.

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL["'Open Settings on iOS simulator'"]
  end

  subgraph "Code Entity Space"
    NL -->|"Parsed by"| CLI["src/cli/run-cli.ts"]
    CLI -->|"Dispatched via"| Router["src/daemon/request-router.ts"]
    Router --> Scope["withRequestPlatformProviderScope()"]
    Scope --> Owner["AppleRunnerProvider / Runtime Owner"]
  end

  subgraph "Execution Boundary"
    Owner --> Runner["AgentDeviceRunner XCTest Bundle"]
  end
```
**Sources:** [CONTEXT.md:9-30](), [src/daemon/request-router.ts:13-33]()

---

## Commands, Routing, and Command Surface

The **Command Surface** represents the catalog of public command identity, exposure, adapter policy, and metadata across entrypoints like the CLI, MCP server, and TypeScript SDK [CONTEXT.md:87-89]().

*   **Daemon Command Registry**: The daemon-side source of truth for route ownership, validation, and request-policy traits [CONTEXT.md:96-97]().
*   **Runner Command Traits**: Per-command classes steering runner lifecycle, launch policies, and recovery independently of the public surface [CONTEXT.md:99-100](), implemented as `CommandTraits` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Models.swift:77-106]().
*   **CommandLaunchPolicy**: Decides what the runner may do when a command's app is not running (e.g., `noApp`, `presentedSurface`, `existingApp`, `mayLaunch`) [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Models.swift:44-75]().
*   **ResponseLevel**: Controls command output verbosity, separating `default` wire shapes, token-optimized `digest` views for AI agents, and `full` payload details.

### Command Routing and Traits Diagram

This diagram maps how user-facing commands resolve their traits and execution policies through the daemon request router and runner models.

```mermaid
graph LR
  subgraph "Command Surface"
    Cmd["CLI / MCP / SDK Command"]
  end

  subgraph "Code Entity Space"
    Cmd --> Router["createRequestHandler()"]
    Router --> Traits["CommandTraits"]
    Traits --> Policy["CommandLaunchPolicy (mayLaunch/existingApp)"]
  end

  subgraph "Execution Result"
    Policy --> Exec["executeLockedRequest()"]
  end
```
**Sources:** [CONTEXT.md:87-101](), [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Models.swift:44-123](), [src/daemon/request-router.ts:80-99]()

---

## Interactions, Selectors, and Refs

Interactions bridge element resolution with touch/gesture execution [CONTEXT.md:114-121]().

*   **Ref frame**: The session's authorization namespace for mutating `@ref` targets, consisting of a frozen observation epoch and issuance scope [CONTEXT.md:146-148]().
*   **Frame expiry seam**: The point just before a mutating device operation where the active ref frame becomes invalid [CONTEXT.md:150-151]().
*   **Mutation admission**: The decision that an active ref frame's epoch and issuance scope authorize a ref mutation [CONTEXT.md:153-155]().
*   **Ref generation pin**: An optional `~s<n>` suffix carrying the snapshot generation an `@ref` was minted from [CONTEXT.md:156-158]().
*   **Settled observation**: An optional post-action observation that waits for a quiet UI and diffs against the pre-action tree [CONTEXT.md:163-165]().

**Sources:** [CONTEXT.md:114-169]()

---

## Snapshots and Capture Strategy

Observability relies on structured **Snapshots** and multi-backend capture plans defined in ADR 0004 [docs/adr/0004-ios-snapshot-backend-strategy.md:1-12]().

*   **Raw AX node**: A backend-owned accessibility value before snapshot presentation [CONTEXT.md:185-186]().
*   **Snapshot acquisition**: One backend attempt's raw AX nodes and attempt-level capture facts [CONTEXT.md:188-189]().
*   **Snapshot producer**: The acquisition component that produced a snapshot's raw tree [CONTEXT.md:191-193]().
*   **Regular visible strategy**: Uses recursive XCTest snapshots to emit the effective user-visible tree, visible ancestors, and scroll-hidden hints without arbitrary node-count cutoffs [docs/adr/0004-ios-snapshot-backend-strategy.md:91-97]().
*   **Raw diagnostic strategy**: Preserves raw hierarchies for diagnostics and debugging, failing explicitly if payloads exceed transport limits rather than silently truncating [docs/adr/0004-ios-snapshot-backend-strategy.md:99-102]().
*   **Snapshot Quality**: Structured quality verdicts (`healthy`, `recovered`, `sparse`) stamped onto capture responses [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotCapturePlan.swift:14-42]().

**Sources:** [CONTEXT.md:183-195](), [docs/adr/0004-ios-snapshot-backend-strategy.md:1-104](), [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotCapturePlan.swift:14-68]()

---

## Leases, Claims, and Provider Architecture

Device allocation and tenant isolation prevent hardware contention [CONTEXT.md:58-74]().

*   **Device key**: A stable provider-scoped identity for device ownership and contention [CONTEXT.md:58-60]().
*   **Lease provider**: The remote connection source that routes and owns a device lease [CONTEXT.md:64-66]().
*   **Device claim**: Host-global exclusive ownership of one local device by an open session or a sessionless mutating command [CONTEXT.md:71-74]().
*   **Human-control hold**: A device-scoped pause on agent mutations during human operation [CONTEXT.md:82-84]().

**Sources:** [CONTEXT.md:58-84]()

---

## Vocabulary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Artifact** | A file generated during a session (screenshot, video, log). | `DaemonArtifact` [src/contracts.ts:113-119]() |
| **Cost Graft** | Metadata added to a response indicating execution cost and round trips. | `applyAgentCostGrafts` [src/daemon/request-router.ts:122-122]() |
| **Diagnostic Scope** | A wrapper attaching request IDs and command names to logs and errors. | `withDiagnosticsScope` [src/utils/diagnostics.ts:29-29]() |
| **Install Source** | Definition of where an app originates (URL, local path, CI artifact). | `DaemonInstallSource` [src/contracts.ts:21-46]() |
| **Runtime Hints** | Environment configuration (such as Metro host/port) passed to apps on launch. | `SessionRuntimeHints` [src/contracts.ts:13-19]() |
| **Target** | The category of device automation destination (e.g., mobile, tv, desktop). | `DeviceTarget` [src/kernel/device.ts:15-15]() |

**Sources:** [src/contracts.ts:13-119](), [src/daemon/request-router.ts:122-122](), [src/utils/diagnostics.ts:29-29](), [src/kernel/device.ts:15-15]()

---

# Page: CLI and MCP Interface

# CLI and MCP Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/agent-device/SKILL.md](skills/agent-device/SKILL.md)
- [src/cli.ts](src/cli.ts)
- [src/daemon.ts](src/daemon.ts)
- [website/docs/docs/commands.md](website/docs/docs/commands.md)
- [website/docs/docs/introduction.md](website/docs/docs/introduction.md)

</details>



The `agent-device` codebase provides two primary user-facing interfaces for interacting with mobile, TV, and desktop devices: a standalone **CLI** for terminal-based agent workflows and an **MCP (Model Context Protocol) Server** for direct integration into AI IDEs and agent runtimes. Both interfaces act as clients to the underlying `agent-device` daemon, which manages device sessions and executes platform-specific automation [src/cli.ts:135-144]().

### Interface Overview

The CLI and MCP server share a common command catalog and argument parsing logic, ensuring consistent behavior whether an agent invokes a shell command or a structured tool.

| Interface | Primary Use Case | Transport | Entry Point |
| :--- | :--- | :--- | :--- |
| **CLI** | Manual exploration, CI/CD scripts, terminal-based agents (Cursor, terminal). | Process execution | `src/cli.ts` [src/cli.ts:135-144]() |
| **MCP Server** | IDE integrations (Claude Desktop, Windsurf), direct tool calling. | stdio JSON-RPC 2.0 | `src/mcp/server.ts` |

### Interface Architecture

The following diagram illustrates how natural language intent from an agent is transformed into structured commands through both the CLI and MCP entry points, bridging natural language space to specific code entities.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Tap the Login button'"]
        B["'Open the iOS simulator'"]
    end

    subgraph "CLI Interface (src/cli.ts)"
        CLI_RUN["runCli()"]
        PARSE_ARGS["parseRawArgs()"]
    end

    subgraph "MCP Interface (src/mcp/)"
        MCP_REQ["JSON-RPC Tool Call"]
        MCP_ROUTER["mcpRouter"]
    end

    subgraph "Core Dispatch (src/core/dispatch.ts)"
        DISPATCH["dispatchCommand()"]
    end

    A --> CLI_RUN
    B --> MCP_REQ
    CLI_RUN --> PARSE_ARGS
    PARSE_ARGS --> DISPATCH
    MCP_REQ --> MCP_ROUTER
    MCP_ROUTER --> DISPATCH
```
Sources: [src/cli.ts:135-144](), [src/utils/args.ts:43-109]()

---

### CLI Commands and Argument Parsing

The CLI entry point, `runCli`, handles the lifecycle of a command execution, including diagnostic scoping, version checking, and help routing [src/cli.ts:135-144](). It utilizes a multi-stage parsing pipeline tokenizing inputs, validating flags against the command schema, and finalizing session bindings.

For details, see [CLI Commands and Argument Parsing](#2.1).

Sources: [src/cli.ts:135-186]()

---

### MCP Server (Model Context Protocol)

The MCP server allows agents to discover and invoke `agent-device` capabilities as structured tools. It implements the Model Context Protocol over `stdio`, exposing tools that map directly to underlying client methods. Metadata synchronization ensures that `server.json` aligns with the active command catalog.

For details, see [MCP Server (Model Context Protocol)](#2.2).

Sources: [server.json:1-21]()

---

### Remote Connection and Configuration

Both interfaces support interacting with remote daemons. This is managed via remote configuration profiles and connection-runtime setup that materialize a connection to a remote host for cross-machine automation.

For details, see [Remote Connection and Configuration](#2.3).

Sources: [src/cli.ts:1-55]()

---

### CLI Help System and Agent Guidance

The CLI includes a robust help system designed for both humans and LLMs, featuring progressive help cards, `HELP_TOPICS`, and agent-facing guidance topics defined via skill sets.

For details, see [CLI Help System and Agent Guidance](#2.4).

Sources: [website/docs/docs/commands.md:1-29](), [skills/agent-device/SKILL.md:1-22]()

---

### Interface Component Interaction

The diagram below maps out how the user-facing interfaces interact with the client SDK and daemon runtime layers.

**Interface to Client/Daemon Relationship**
```mermaid
graph LR
    subgraph "User Interfaces"
        CLI["CLI (src/cli.ts)"]
        MCP["MCP Server (src/mcp/server.ts)"]
    end

    subgraph "Client SDK (src/agent-device-client.ts)"
        ADC["AgentDeviceClient"]
        TRANS["createEnsuredDaemonTransport()"]
    end

    subgraph "Daemon (src/daemon.ts)"
        DR["runDaemon()"]
    end

    CLI --> ADC
    MCP --> ADC
    ADC --> TRANS
    TRANS -- "JSON-RPC over HTTP" --> DR
```
Sources: [src/cli.ts:18-35](), [src/daemon.ts:32-44]()

---
**Sources:**
*   `src/cli.ts` [src/cli.ts:1-186]()
*   `src/daemon.ts` [src/daemon.ts:1-73]()
*   `src/utils/args.ts` [src/utils/args.ts:39-109]()
*   `server.json` [server.json:1-21]()
*   `website/docs/docs/commands.md` [website/docs/docs/commands.md:1-29]()
*   `skills/agent-device/SKILL.md` [skills/agent-device/SKILL.md:1-22]()

---

# Page: CLI Commands and Argument Parsing

# CLI Commands and Argument Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sdk/client-session.ts](examples/sdk/client-session.ts)
- [packages/contracts/src/client-request.ts](packages/contracts/src/client-request.ts)
- [packages/contracts/src/facades/command.ts](packages/contracts/src/facades/command.ts)
- [src/__tests__/cli-client-commands.test.ts](src/__tests__/cli-client-commands.test.ts)
- [src/__tests__/cli-grammar.test.ts](src/__tests__/cli-grammar.test.ts)
- [src/__tests__/cli-help.test.ts](src/__tests__/cli-help.test.ts)
- [src/__tests__/daemon-client-progress.test.ts](src/__tests__/daemon-client-progress.test.ts)
- [src/cli/commands/__tests__/generic.test.ts](src/cli/commands/__tests__/generic.test.ts)
- [src/cli/commands/__tests__/screenshot.test.ts](src/cli/commands/__tests__/screenshot.test.ts)
- [src/cli/commands/generic.ts](src/cli/commands/generic.ts)
- [src/cli/commands/router-types.ts](src/cli/commands/router-types.ts)
- [src/cli/commands/router.ts](src/cli/commands/router.ts)
- [src/cli/commands/screenshot.ts](src/cli/commands/screenshot.ts)
- [src/cli/parser/__tests__/args-validation.test.ts](src/cli/parser/__tests__/args-validation.test.ts)
- [src/cli/parser/__tests__/command-suggestions.test.ts](src/cli/parser/__tests__/command-suggestions.test.ts)
- [src/cli/parser/args.ts](src/cli/parser/args.ts)
- [src/cli/parser/command-suggestions.ts](src/cli/parser/command-suggestions.ts)
- [src/commands/__tests__/command-flags.test.ts](src/commands/__tests__/command-flags.test.ts)
- [src/commands/capture/runtime/diff-screenshot.ts](src/commands/capture/runtime/diff-screenshot.ts)
- [src/commands/capture/snapshot.ts](src/commands/capture/snapshot.ts)
- [src/commands/capture/wait.ts](src/commands/capture/wait.ts)
- [src/commands/cli-grammar/common.test.ts](src/commands/cli-grammar/common.test.ts)
- [src/commands/cli-grammar/common.ts](src/commands/cli-grammar/common.ts)
- [src/commands/cli-grammar/types.ts](src/commands/cli-grammar/types.ts)
- [src/commands/common-input-fields.ts](src/commands/common-input-fields.ts)
- [src/commands/interaction/interactions.test.ts](src/commands/interaction/interactions.test.ts)
- [src/commands/interaction/interactions.ts](src/commands/interaction/interactions.ts)
- [src/commands/interaction/selectors.ts](src/commands/interaction/selectors.ts)
- [src/commands/output/diff.ts](src/commands/output/diff.ts)
- [src/mcp/__tests__/command-tools-capture-wait-schemas.test.ts](src/mcp/__tests__/command-tools-capture-wait-schemas.test.ts)

</details>



This page provides a deep technical dive into the `agent-device` CLI architecture, covering the CLI entrypoint (`runCli`), the command routing pipeline, argument parsing (`parseRawArgs` and `finalizeParsedArgs`), command grammar readers, and schema definitions.

---

## CLI Entrypoint and Lifecycle

The CLI lifecycle begins when the shell executes the binary, invoking the root runner which delegates to `runCli`. This orchestrates diagnostic scoping, option parsing, session bindings, remote connection materialization, and command dispatch.

### Execution Flow: `runCli`

1. **Diagnostic Scoping**: A unique request identifier is generated, establishing a tracing context for the invocation [src/cli.ts]()
2. **Initial Option Parsing**: `parseArgs` or `resolveCliOptions` inspects `argv` to extract global options (`--json`, `--help`, `--version`, `--device`, `--platform`) and identify the target command [src/cli/parser/args.ts:49-51]().
3. **Help & Version Interception**: If `--help` or `-h` is present, help text is rendered (progressive help system or command-specific cards) and execution terminates with exit code `0` [src/__tests__/cli-help.test.ts:5-13]().
4. **Command Routing**: The parsed command name and positionals are routed via `tryRunClientBackedCommand` [src/cli/commands/router.ts:28-37]() or dedicated handlers.

Diagram: CLI Entry and Routing Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_OPEN[""agent-device open Demo""]
        CLI_CONNECT[""agent-device connect --cloud""]
        CLI_SNAPSHOT[""agent-device snapshot --json""]
    end

    subgraph "CodeEntitySpace"
        CLI_RUN["runCli (src/cli.ts)"] --> PARSE_ARGS["parseArgs (src/cli/parser/args.ts)"]
        PARSE_ARGS --> FINALIZE["finalizeParsedArgs (src/cli/parser/args.ts)"]
        
        FINALIZE --> ROUTER["tryRunClientBackedCommand (src/cli/commands/router.ts)"]
        
        ROUTER -->|Dedicated Match| DEDICATED["dedicatedCliCommandHandlerLoaders (connection.ts, screenshot.ts)"]
        ROUTER -->|Generic Match| GENERIC["runGenericClientBackedCommand (src/cli/commands/generic.ts)"]
        
        GENERIC --> CLI_RUNNER["runCliCommandWithOutput (src/commands/cli-runner.ts)"]
        CLI_RUNNER --> CLIENT["AgentDeviceClient (agent-device-client.ts)"]
    end

    CLI_OPEN --> CLI_RUN
    CLI_CONNECT --> CLI_RUN
    CLI_SNAPSHOT --> CLI_RUN

    subgraph "ExecutionSurface"
        CLIENT --> DAEMON["Daemon HTTP / JSON-RPC Server"]
    end
```

Sources: [src/cli.ts](), [src/cli/parser/args.ts:49-51](), [src/cli/commands/router.ts:28-37]()

---

## Argument Parsing Pipeline

The argument parsing engine is implemented in `src/cli/parser/args.ts`. It operates in two explicit phases: raw tokenization (`parseRawArgs`) and strict semantic finalization (`finalizeParsedArgs`).

### Phase 1: Raw Tokenization (`parseRawArgs`)
`parseRawArgs` performs a linear scan over `argv` [src/cli/parser/args.ts:53-125]():
* **Token Classification**: Recognizes long flags (`--`), short flags (`-`), command names, and positional parameters.
* **Inline Values**: Handles `--flag=value` assignments via `splitLongFlag` [src/cli/parser/args.ts:89]().
* **Flag Definition Resolution**: Maps command-line flags to internal `FlagKey` entries via `resolveFlagDefinition` [src/cli/parser/args.ts:151-161]().
* **Passthrough Rules**: Preserves trailing unparsed arguments for local tool wrappers such as `cdp` or `react-devtools` using `shouldPreservePostCommandArgs` [src/cli/parser/args.ts:147-149]() and `shouldPassThroughLocalToolFlag` [src/cli/parser/args.ts:138-145]().

### Phase 2: Finalization (`finalizeParsedArgs`)
`finalizeParsedArgs` validates the raw flag record against command schemas and global constraints [src/cli/parser/args.ts:163-195]():
* **Command Validity Check**: Verifies whether the command is known via `isKnownCliCommandName`, suggesting corrections using `suggestCommandFor` if an unknown command is supplied [src/cli/parser/args.ts:178-184]().
* **Strict Flag Enforcement**: If `strictFlags` is enabled (default), providing an unsupported flag for a specific command throws an `AppError` with code `INVALID_ARGS` [src/cli/parser/args.ts:186-194]().
* **Default Merging**: Applies baseline flags (`{ json: false, help: false, version: false }`) and command-specific default values [src/cli/parser/args.ts:169-173]().

Sources: [src/cli/parser/args.ts:53-195]()

---

## Command Grammar and Readers

Once arguments are successfully parsed, command-specific grammar readers transform positionals and flags into structured input objects for execution.

### Grammar Readers (`CliReader`)
Each command defines a `CliReader` function (e.g., in `src/commands/capture/snapshot.ts`, `src/commands/interaction/interactions.ts`, and `src/commands/capture/wait.ts`) that maps raw string positionals into strongly-typed parameter structures.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        PARSED["ParsedArgs (positionals, flags)"] --> READER["CliReader (e.g. waitCliReader)"]
        READER --> COMMON["commonInputFromFlags / selectorSnapshotInputFromFlags (src/commands/cli-grammar/common.ts)"]
        COMMON --> INPUT["Typed CommandInput Object"]
        INPUT --> WRITER["DaemonWriter / direct() / request()"]
    end
```

For instance, the `wait` command parser (`src/commands/capture/wait.ts`) handles complex positionals such as `wait 1500`, `wait text Continue`, `wait @e3`, or `wait absent id=foo`:

```typescript
export const waitCliReader: CliReader = (positionals, flags) =>
  readWaitOptionsFromPositionals(positionals, flags);
```

Sources: [src/commands/capture/wait.ts:89-94](), [src/commands/cli-grammar/common.ts:76-78]()

---

## Command Routing and Execution Dispatch

The routing tier in `src/cli/commands/router.ts` acts as the dispatcher for all client-backed CLI interactions [src/cli/commands/router.ts:28-52]().

### Routing Strategy
1. **Dedicated Handlers**: Checks `dedicatedCliCommandHandlerLoaders` for commands requiring specialized CLI formatting or heavy imports (e.g., `connect`, `screenshot`, `diff`, `replay`, `device`) [src/cli/commands/router.ts:12-26]().
2. **Generic Handlers**: If no dedicated handler matches, delegates to `runGenericClientBackedCommand` in `src/cli/commands/generic.ts`, which invokes `runCliCommandWithOutput` and streams or formats the resulting output [src/cli/commands/generic.ts:14-52]().

Diagram: Command Router Dispatch (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CMD_SHOT[""agent-device screenshot --out /tmp/shot.png""]
        CMD_DIFF[""agent-device diff screenshot --baseline base.png""]
        CMD_CLICK[""agent-device click @e1""]
    end

    subgraph "CodeEntitySpace"
        ROUTER["tryRunClientBackedCommand (src/cli/commands/router.ts)"] --> DEDICATED_MAP["dedicatedCliCommandHandlerLoaders"]
        
        DEDICATED_MAP -->|screenshot| SCREENSHOT_HDLR["screenshotCommand (src/cli/commands/screenshot.ts)"]
        DEDICATED_MAP -->|diff| DIFF_HDLR["diffCommand (src/cli/commands/screenshot.ts)"]
        
        ROUTER -->|Fallback| GENERIC_HDLR["runGenericClientBackedCommand (src/cli/commands/generic.ts)"]
        
        GENERIC_HDLR --> GENERIC_RUN["runCliCommandWithOutput (src/commands/cli-runner.ts)"]
    end

    CMD_SHOT --> ROUTER
    CMD_DIFF --> ROUTER
    CMD_CLICK --> ROUTER

    subgraph "ExecutionSurface"
        SCREENSHOT_HDLR --> CLI_CLIENT["AgentDeviceClient"]
        DIFF_HDLR --> LOCAL_RUNNER["Local Artifact Adapter & Diff Engine"]
        GENERIC_RUN --> CLI_CLIENT
    end
```

Sources: [src/cli/commands/router.ts:12-61](), [src/cli/commands/screenshot.ts:15-110](), [src/cli/commands/generic.ts:14-52]()

---

# Page: MCP Server (Model Context Protocol)

# MCP Server (Model Context Protocol)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/contracts/src/batch-contract.test.ts](packages/contracts/src/batch-contract.test.ts)
- [packages/contracts/src/batch-contract.ts](packages/contracts/src/batch-contract.ts)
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
- [smithery.yaml](smithery.yaml)
- [src/__tests__/cloud-connect-testmu.test.ts](src/__tests__/cloud-connect-testmu.test.ts)
- [src/commands/batch/cli.test.ts](src/commands/batch/cli.test.ts)
- [src/commands/batch/projection.ts](src/commands/batch/projection.ts)
- [src/commands/capture/diff.ts](src/commands/capture/diff.ts)
- [src/commands/command-contract.ts](src/commands/command-contract.ts)
- [src/commands/command-metadata.ts](src/commands/command-metadata.ts)
- [src/commands/command-projection.ts](src/commands/command-projection.ts)
- [src/commands/command-surface.ts](src/commands/command-surface.ts)
- [src/commands/family/types.ts](src/commands/family/types.ts)
- [src/commands/management/doctor.ts](src/commands/management/doctor.ts)
- [src/commands/management/prepare.ts](src/commands/management/prepare.ts)
- [src/mcp/__tests__/command-tools-capture-diff-schemas.test.ts](src/mcp/__tests__/command-tools-capture-diff-schemas.test.ts)
- [src/mcp/__tests__/command-tools-management-device-schemas.test.ts](src/mcp/__tests__/command-tools-management-device-schemas.test.ts)
- [src/mcp/__tests__/command-tools-management-doctor-schemas.test.ts](src/mcp/__tests__/command-tools-management-doctor-schemas.test.ts)
- [src/mcp/__tests__/command-tools-management-prepare-schemas.test.ts](src/mcp/__tests__/command-tools-management-prepare-schemas.test.ts)
- [src/mcp/__tests__/command-tools-replay-schemas.test.ts](src/mcp/__tests__/command-tools-replay-schemas.test.ts)
- [src/mcp/__tests__/command-tools.test.ts](src/mcp/__tests__/command-tools.test.ts)
- [src/mcp/__tests__/output-schema-validator.ts](src/mcp/__tests__/output-schema-validator.ts)
- [src/mcp/__tests__/router.test.ts](src/mcp/__tests__/router.test.ts)
- [src/mcp/__tests__/server-validation.test.ts](src/mcp/__tests__/server-validation.test.ts)
- [src/mcp/command-output-schemas.ts](src/mcp/command-output-schemas.ts)
- [src/mcp/command-tools.ts](src/mcp/command-tools.ts)
- [src/mcp/mcp-output-schemas.ts](src/mcp/mcp-output-schemas.ts)
- [src/mcp/router.ts](src/mcp/router.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/mcp/tool-result.ts](src/mcp/tool-result.ts)
- [test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts](test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts)
- [website/docs/docs/testmu.md](website/docs/docs/testmu.md)

</details>



The `agent-device` MCP server allows AI agents (such as Claude Desktop or other MCP-compatible clients) to inspect, control, and debug real iOS, Android, and desktop applications using a structured tool-calling interface. It implements the Model Context Protocol over a standard I/O (stdio) transport using JSON-RPC 2.0.

## Architecture Overview

The MCP server acts as a bridge between the Model Context Protocol and the internal client SDK. It translates MCP `tools/call` requests into daemon commands via `createCommandToolExecutor` and formats results into agent-friendly text and structured data.

### Message Pipeline

The server operates on a line-delimited JSON-RPC pipeline over `process.stdin` and `process.stdout`.

Title: MCP Server Message Flow
```mermaid
graph TD
    subgraph "Process Boundary (stdio)"
        STDIN["process.stdin"]
        STDOUT["process.stdout"]
    end

    subgraph "McpServer Runtime"
        DECODER["McpMessageDecoder"]
        QUEUE["McpPayloadQueue"]
        ROUTER["handleMcpMessage"]
        EXECUTOR["CommandToolExecutor"]
    end

    subgraph "Internal Core"
        CLIENT["AgentDeviceClient"]
        SURFACE["runCommand"]
    end

    STDIN -->|"raw chunks"| DECODER
    DECODER -->|"parsed JSON"| QUEUE
    QUEUE -->|"sequential dispatch"| ROUTER
    ROUTER -->|"tools/call"| EXECUTOR
    EXECUTOR -->|"instantiate"| CLIENT
    EXECUTOR -->|"execute"| SURFACE
    SURFACE -->|"result"| EXECUTOR
    EXECUTOR -->|"ToolResult"| ROUTER
    ROUTER -->|"JSON-RPC Response"| QUEUE
    QUEUE -->|"write"| STDOUT
```
Sources: [src/mcp/server.ts:9-37](), [src/mcp/router.ts:14-33](), [src/mcp/command-tools.ts:148-159]()

## Key Components and Router

### McpMessageDecoder and Queue
The low-level stream processor buffers incoming data chunks from `process.stdin` and splits them by newlines to extract individual JSON-RPC messages [src/mcp/server.ts:127-160](). The payload queue (`createMcpPayloadQueue`) serializes incoming requests to prevent race conditions during rapid tool calls [src/mcp/server.ts:39-74]().

### Router and Lifecycle Dispatch
The `handleMcpMessage` function processes JSON-RPC envelopes [src/mcp/router.ts:32-61]() and routes them across protocol eras and lifecycle methods in `handleRequest` [src/mcp/router.ts:63-112]():
* `server/discover`: Modern capability discovery providing supported versions, capabilities, and server instructions [src/mcp/router.ts:72-81]().
* `initialize`: Legacy handshake returning protocol version, server info, and instructions [src/mcp/router.ts:84-95]().
* `tools/list`: Returns tool definitions synthesized from `listCommandTools()` and the built-in `help` guide tool [src/mcp/router.ts:99-106]().
* `tools/call`: Dispatches incoming tool execution requests [src/mcp/router.ts:107-108]().

Title: Natural Language to Code Entity Routing
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CALL["Agent Tool Call: tools/call {name: fill}"]
        NL_LIST["Agent Tool Listing: tools/list"]
    end

    subgraph "Code Entity Space"
        ROUTER["handleMcpMessage / handleRequest<br/>src/mcp/router.ts:32-112"]
        LIST_TOOLS["listCommandTools<br/>src/mcp/command-tools.ts:123-146"]
        CALL_TOOL["callTool / commandToolExecutor.execute<br/>src/mcp/command-tools.ts:148-160"]
        EXEC["runCommand<br/>src/commands/command-surface.ts"]
    end

    NL_LIST -->|"methods/list"| ROUTER
    ROUTER -->|"dispatch"| LIST_TOOLS
    NL_CALL -->|"methods/call"| ROUTER
    ROUTER -->|"dispatch"| CALL_TOOL
    CALL_TOOL -->|"invokes"| EXEC
```
Sources: [src/mcp/router.ts:32-112](), [src/mcp/command-tools.ts:123-160]()

## Tool Listing and Execution

Tools are dynamically generated from the command catalog. Every automatable CLI command is exposed as an MCP tool [src/mcp/__tests__/router.test.ts:15-31]().

### Command Tool Executor
The `createCommandToolExecutor` adapts the internal execution pipeline to the MCP `ToolResult` format [src/mcp/command-tools.ts:148-160]():
1. **Admission & Validation**: Validates input parameters against advertised schemas and enforces input audience rules [src/mcp/command-tools.ts:155-175]().
2. **Client Instantiation**: Instantiates an `AgentDeviceClient` instance using configuration options [src/mcp/command-tools.ts:180-210]().
3. **Execution**: Invokes the target command via `runCommand` [src/mcp/command-tools.ts:211-230]().
4. **Formatting**: Formats outputs into structured JSON and human-readable text representations based on `mcpOutputFormat` [src/mcp/command-tools.ts:231-280]().

### Output Formatting
The server supports two formatting modes for tool outputs:
* `optimized` (default): Renders a token-efficient text summary (e.g., node trees for snapshots) [src/mcp/__tests__/command-tools.test.ts:42-64]().
* `json`: Outputs raw JSON strings [src/mcp/__tests__/command-tools.test.ts:88-114]().

Sources: [src/mcp/command-tools.ts:123-280](), [src/mcp/__tests__/command-tools.test.ts:42-114]()

## Output Schemas and Tool Errors

### Output Schemas
The MCP server includes strict JSON schemas for tool results. The `MCP_COMMAND_OUTPUT_SCHEMAS` map associates daemon command names with hand-authored schemas from `src/mcp/command-output-schemas.ts` [src/mcp/command-output-schemas.ts:27-53](). These are type-checked against `CommandResultMap` to guarantee exact alignment.

### Tool Errors
When tool execution fails, errors are intercepted by `normalizeToolError` and formatted into readable messages via `formatToolErrorText` [src/mcp/tool-error.ts](), returning a `ToolResult` with `isError: true` [src/mcp/router.ts:117-126]().

Sources: [src/mcp/command-output-schemas.ts:27-53](), [src/mcp/router.ts:117-126]()

## Metadata and Schema Sync

The MCP server relies on metadata alignment between configuration manifests and TypeScript types.

Title: MCP Schema and Metadata Synchronization
```mermaid
classDiagram
    class PackageJSON {
        +string name
        +string version
        +string mcpName
    }
    class ServerJSON {
        +string name
        +string version
        +Array packages
    }
    class CommandResultMap {
        <<interface>>
        +PressResult press
        +FillResult fill
    }
    class COMMAND_OUTPUT_SCHEMAS {
        +JsonSchema press
        +JsonSchema fill
    }

    PackageJSON ..> ServerJSON : "scripts/sync-mcp-metadata.mjs"
    CommandResultMap --|> COMMAND_OUTPUT_SCHEMAS : "compiler-enforced keys"
    COMMAND_OUTPUT_SCHEMAS ..> ToolResult : "defines structuredContent shape"
```
Sources: [server.json:1-27](), [package.json:1-25](), [src/mcp/command-output-schemas.ts:27-53]()

### server.json Integration
The `server.json` manifest declares package mappings, transport settings (`stdio`), and version identifiers [server.json:1-27](). Version and naming consistency with `package.json` [package.json:1-25]() is maintained via automated sync scripts (`scripts/sync-mcp-metadata.mjs`), which are validated during continuous integration checks.

Sources: [server.json:1-27](), [package.json:1-25]()

---

# Page: Remote Connection and Configuration

# Remote Connection and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/capture-kit/src/durable-resource-envelope.ts](packages/capture-kit/src/durable-resource-envelope.ts)
- [packages/contracts/src/__tests__/lease-scope.test.ts](packages/contracts/src/__tests__/lease-scope.test.ts)
- [packages/contracts/src/lease-scope.ts](packages/contracts/src/lease-scope.ts)
- [packages/daemon/src/resources/__tests__/lease-registry.test.ts](packages/daemon/src/resources/__tests__/lease-registry.test.ts)
- [packages/daemon/src/resources/lease-registry.ts](packages/daemon/src/resources/lease-registry.ts)
- [packages/daemon/src/server/request-router.ts](packages/daemon/src/server/request-router.ts)
- [packages/daemon/src/sessions/handlers/__tests__/lease.test.ts](packages/daemon/src/sessions/handlers/__tests__/lease.test.ts)
- [packages/daemon/src/sessions/handlers/lease.ts](packages/daemon/src/sessions/handlers/lease.ts)
- [packages/daemon/src/sessions/request-handler-chain.ts](packages/daemon/src/sessions/request-handler-chain.ts)
- [src/__tests__/cli-config.test.ts](src/__tests__/cli-config.test.ts)
- [src/__tests__/cloud-connect-auth.test.ts](src/__tests__/cloud-connect-auth.test.ts)
- [src/__tests__/cloud-connect-profile.test.ts](src/__tests__/cloud-connect-profile.test.ts)
- [src/__tests__/remote-connection-proxy-allocate-by-spec.test.ts](src/__tests__/remote-connection-proxy-allocate-by-spec.test.ts)
- [src/__tests__/remote-connection-proxy-lease-id.test.ts](src/__tests__/remote-connection-proxy-lease-id.test.ts)
- [src/__tests__/remote-connection.fixtures.ts](src/__tests__/remote-connection.fixtures.ts)
- [src/__tests__/remote-connection.test.ts](src/__tests__/remote-connection.test.ts)
- [src/cli/commands/connection-context.test.ts](src/cli/commands/connection-context.test.ts)
- [src/cli/commands/connection-context.ts](src/cli/commands/connection-context.ts)
- [src/cli/commands/connection-presentation.ts](src/cli/commands/connection-presentation.ts)
- [src/cli/commands/connection-runtime.ts](src/cli/commands/connection-runtime.ts)
- [src/cli/commands/connection.ts](src/cli/commands/connection.ts)
- [src/cli/commands/proxy-lease-device.ts](src/cli/commands/proxy-lease-device.ts)
- [src/cli/commands/react-devtools.ts](src/cli/commands/react-devtools.ts)
- [src/daemon-client/daemon-client-rpc.test.ts](src/daemon-client/daemon-client-rpc.test.ts)
- [src/daemon-composition-credentials.test.ts](src/daemon-composition-credentials.test.ts)
- [src/sdk/limrun.ts](src/sdk/limrun.ts)
- [test/integration/remote-connection-process-isolation.test.ts](test/integration/remote-connection-process-isolation.test.ts)
- [website/docs/docs/aws-device-farm.md](website/docs/docs/aws-device-farm.md)
- [website/docs/docs/browserstack.md](website/docs/docs/browserstack.md)
- [website/docs/docs/device-clouds.md](website/docs/docs/device-clouds.md)
- [website/docs/docs/plugins.md](website/docs/docs/plugins.md)
- [website/docs/docs/remote-proxy.md](website/docs/docs/remote-proxy.md)

</details>



This page covers the architecture and implementation of remote daemon connections, connection-runtime setup, remote-config profiles, direct proxy modes, CLI diagnostics, and command flows for `connect` and `disconnect` within `agent-device`.

---

## 1. Remote Connection Lifecycle and Commands

The CLI manages remote connections through a stateful lifecycle. Unlike local execution, remote execution requires a materialization phase where the local CLI ensures the remote environment is ready (lease acquired, apps installed, bundlers connected) before dispatching commands.

### Connection Initialization (`connect`)
The `connect` command initializes a remote session by resolving a configuration profile and persisting it to the local state directory (`stateDir`) [src/cli/commands/connection.ts:63-66]().

*   **Provider Resolution**: Validates and primes provider connections using `primeProviderConnection` and `readConnectProvider` [src/cli/commands/connection.ts:67-68]().
*   **Scope Requirements**: Enforces that `tenant` and `runId` are present either via configuration or explicit CLI flags (`--tenant`, `--run-id`) [src/cli/commands/connection.ts:133-145]().
*   **State Persistence**: Writes a `RemoteConnectionState` record via `writeRemoteConnectionState` [src/cli/commands/connection.ts:102]().

### Command Materialization
Commands executed with a remote configuration pass through `materializeRemoteConnectionForCommand` [src/cli/commands/connection-runtime.ts:63-76]().

*   **Session Conflict Check**: Ensures that an active session does not mismatch configuration paths [src/cli/commands/connection-runtime.ts:101-111]().
*   **Lease Allocation**: If the command requires a device lease (e.g., `open`), the runtime allocates or reuses a lease via `materializeLeaseForCommand` [src/cli/commands/connection-runtime.ts:134-147]().
*   **Daemon RPC Handling**: Lease requests are handled on the daemon side via `handleLeaseCommands`, managing `lease_allocate`, `lease_heartbeat`, and `lease_release` RPC actions [packages/daemon/src/sessions/handlers/lease.ts:74-173]().

Diagram: Natural Language Space to Code Entity Space — Remote Connection Materialization
```mermaid
sequenceDiagram
    participant CLI as "CLI Command Router"
    participant MRC as "materializeRemoteConnectionForCommand (src/cli/commands/connection-runtime.ts)"
    participant CC as "connectCommand (src/cli/commands/connection.ts)"
    participant DR as "handleLeaseCommands (packages/daemon/src/sessions/handlers/lease.ts)"

    CLI->>MRC: "Evaluate command flags and remoteConfig"
    MRC->>CC: "Resolve profile and write RemoteConnectionState"
    CLI->>DR: "Dispatch lease_allocate or command RPC"
    DR-->>CLI: "Return device lease and session status"
```
Sources: [src/cli/commands/connection-runtime.ts:63-147](), [src/cli/commands/connection.ts:57-119](), [packages/daemon/src/sessions/handlers/lease.ts:74-147]()

---

## 2. Remote Configuration Profiles and Resolution

Remote configurations map high-level execution intent to technical transport details. Profiles are defined in JSON files or via environment variables and parsed through structured options.

### Profile Resolution Order
Settings are merged with the following precedence:
1. Explicit CLI Flags (e.g., `--daemon-base-url`, `--tenant`)
2. Environment Variables (e.g., `AGENT_DEVICE_DAEMON_BASE_URL`)
3. Remote Config Profile file (`--remote-config <path>`)
4. Local Project Configuration (`agent-device.json`)

### Key Configuration Fields and Data Structures
The lease scope defines the parameters required to isolate multi-tenant workloads across remote instances [packages/contracts/src/lease-scope.ts:27-37]():

| Field | Code Entity | Description |
| :--- | :--- | :--- |
| `tenantId` | `LeaseScope.tenantId` | Multi-tenant isolation identifier. |
| `runId` | `LeaseScope.runId` | Execution grouping identifier for test runs. |
| `leaseId` | `LeaseScope.leaseId` | Unique 16 to 128 hex character lease identifier. |
| `leaseBackend` | `LeaseBackend` | The target backend platform runtime (`ios-instance`, `android-instance`, etc.). |
| `leaseProvider` | `LeaseScope.leaseProvider` | Provider plugin name (`proxy`, `limrun`, `browserstack`, etc.). |

Sources: [packages/contracts/src/lease-scope.ts:27-37](), [packages/contracts/src/__tests__/lease-scope.test.ts:19-60]()

---

## 3. Direct Proxy Mode and Lease Scoping

When executing commands through a remote device host, the system supports a direct proxy mode. The proxy fronts the local daemon over HTTP, authenticating clients via bearer tokens.

### Proxy Lease Constraints
Proxy-backed connections require explicit scope validation to ensure complete ownership [packages/contracts/src/lease-scope.ts:19-25]():
*   `findMissingProxyLeaseFields` verifies that `leaseId`, `tenantId`, `runId`, `clientId`, and `deviceKey` are fully populated when using the `proxy` lease provider [packages/contracts/src/lease-scope.ts:180-196]().
*   Retained leases (`retainOnClose`) survive session disconnections until explicitly released via `lease_release` or lease expiry [packages/contracts/src/lease-scope.ts:62-81]().

Sources: [website/docs/docs/remote-proxy.md:1-54](), [packages/contracts/src/lease-scope.ts:19-37](), [packages/contracts/src/__tests__/lease-scope.test.ts:180-196]()

---

## 4. CLI Diagnostics and Status Inspection

The CLI provides introspection commands to inspect active remote connections, session state, and diagnostic metadata.

### Connection Status (`connection` command)
The `connection` command reads the active connection state from the state directory via `readActiveConnectionState` and presents readiness reports, session metadata, and lease bindings [src/cli/commands/connection.ts:47-118]().

Diagram: Natural Language Space to Code Entity Space — Connection State Introspection
```mermaid
graph TD
    subgraph "CLI Layer"
    CC["connectionCommand (src/cli/commands/connection.ts)"]
    RC["readActiveConnectionState (src/cli/commands/connection-runtime.ts)"]
    end

    subgraph "Storage Layer"
    SD["stateDir / RemoteConnectionState"]
    end

    subgraph "Daemon Layer"
    LR["LeaseRegistry (packages/daemon/src/resources/lease-registry.ts)"]
    end

    CC --> RC
    RC --> SD
    CC -- "RPC: leases.heartbeat" --> LR
```
Sources: [src/cli/commands/connection.ts:47-118](), [src/cli/commands/connection-runtime.ts:63-100](), [packages/daemon/src/resources/lease-registry.ts:1-30]()

---

# Page: CLI Help System and Agent Guidance

# CLI Help System and Agent Guidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/0013-unified-gesture-plans.md](docs/adr/0013-unified-gesture-plans.md)
- [packages/contracts/src/gesture-admission.ts](packages/contracts/src/gesture-admission.ts)
- [packages/contracts/src/gesture-runtime.ts](packages/contracts/src/gesture-runtime.ts)
- [packages/daemon/src/core/gesture-runtime-admission.test.ts](packages/daemon/src/core/gesture-runtime-admission.test.ts)
- [packages/platform-apple/src/gesture-facts.test.ts](packages/platform-apple/src/gesture-facts.test.ts)
- [packages/platform-apple/src/gesture-facts.ts](packages/platform-apple/src/gesture-facts.ts)
- [packages/platform-apple/src/interactions.test.ts](packages/platform-apple/src/interactions.test.ts)
- [packages/platform-apple/src/multitouch-support.ts](packages/platform-apple/src/multitouch-support.ts)
- [scripts/__tests__/help-conformance-bench.test.ts](scripts/__tests__/help-conformance-bench.test.ts)
- [scripts/__tests__/help-conformance-error-recovery-coverage.test.ts](scripts/__tests__/help-conformance-error-recovery-coverage.test.ts)
- [scripts/__tests__/help-conformance-expectation-falsification.test.ts](scripts/__tests__/help-conformance-expectation-falsification.test.ts)
- [scripts/__tests__/help-conformance-expectation-fixtures.ts](scripts/__tests__/help-conformance-expectation-fixtures.ts)
- [scripts/__tests__/help-conformance-sample-outputs.test.ts](scripts/__tests__/help-conformance-sample-outputs.test.ts)
- [scripts/__tests__/help-conformance-sample-producers.ts](scripts/__tests__/help-conformance-sample-producers.ts)
- [scripts/help-conformance-bench.mjs](scripts/help-conformance-bench.mjs)
- [scripts/help-conformance-case-checks.mjs](scripts/help-conformance-case-checks.mjs)
- [scripts/help-conformance-cases.mjs](scripts/help-conformance-cases.mjs)
- [scripts/help-conformance-command-validator.ts](scripts/help-conformance-command-validator.ts)
- [scripts/help-conformance-plan-validator.mjs](scripts/help-conformance-plan-validator.mjs)
- [scripts/help-conformance-runner-output.d.mts](scripts/help-conformance-runner-output.d.mts)
- [scripts/help-conformance-runner-output.mjs](scripts/help-conformance-runner-output.mjs)
- [scripts/help-conformance-sample-outputs.mjs](scripts/help-conformance-sample-outputs.mjs)
- [scripts/help-conformance-summary.mjs](scripts/help-conformance-summary.mjs)
- [src/cli/replay-test/progress.ts](src/cli/replay-test/progress.ts)
- [src/cli/replay-test/reporters/default.ts](src/cli/replay-test/reporters/default.ts)
- [src/commands/output/color.test.ts](src/commands/output/color.test.ts)
- [src/commands/output/color.ts](src/commands/output/color.ts)
- [src/commands/output/diff.test.ts](src/commands/output/diff.test.ts)
- [src/commands/output/error.ts](src/commands/output/error.ts)
- [src/commands/schema/cli-help-first-screen.test.ts](src/commands/schema/cli-help-first-screen.test.ts)
- [src/commands/schema/cli-help-topics.test.ts](src/commands/schema/cli-help-topics.test.ts)
- [src/commands/schema/cli-help.ts](src/commands/schema/cli-help.ts)
- [src/mcp/__tests__/tool-error.test.ts](src/mcp/__tests__/tool-error.test.ts)
- [src/mcp/tool-error.ts](src/mcp/tool-error.ts)
- [src/platform-runtime-gateway-gesture-admission.test.ts](src/platform-runtime-gateway-gesture-admission.test.ts)

</details>



The `agent-device` CLI is engineered to serve both human developers and autonomous AI agents. To ensure rigorous, token-efficient, and error-free automation planning, the codebase includes a structured help hierarchy (`HELP_TOPICS`), agent-facing guidance topics, progressive help cards, CLI command overrides, and a robust help-conformance benchmarking harness (`scripts/help-conformance-bench.mjs`).

## The `HELP_TOPICS` System and Progressive Help Cards

The help system is organized into topical areas defined in `src/commands/schema/cli-help.ts` and surfaced via the `agent-device help <topic>` command. It provides progressive disclosure of rules, command shapes, configuration defaults, and environment variables.

### Guidance Categories and Environment Configuration
The system aggregates configuration lines, environment variables, examples, and workflow guidance topics:

| Topic / Category | Purpose / Scope | Code Reference |
| :--- | :--- | :--- |
| `commands` | Full command catalog, global flags, and selector sections | [src/commands/schema/cli-help.ts:66-69]() |
| `workflow` | Core bootstrap, exploration, snapshot refs, and validation loop | [src/commands/schema/cli-help.ts:72-84]() |
| `Configuration` | Default paths (`~/.agent-device/config.json`, `./agent-device.json`) and `--config` overrides | [src/commands/schema/cli-help.ts:27-30]() |
| `Environment` | Variables like `AGENT_DEVICE_SESSION`, `AGENT_DEVICE_PLATFORM`, and `AGENT_DEVICE_DAEMON_BASE_URL` | [src/commands/schema/cli-help.ts:32-53]() |

Sources: [src/commands/schema/cli-help.ts:1-110]()

---

## CLI Command Overrides and Virtual Commands

Certain CLI commands or expanded help topics act as virtual facades or gateways to specialized sub-systems rather than mapping 1:1 to a single daemon RPC. These are managed via command schemas and catalog overrides.

### Virtual and Passthrough Categories
* **`batch`**: Accepts structured JSON steps (`--steps` or `--steps-file`) and executes them sequentially without nesting replay scripts [src/commands/schema/cli-help-topics.test.ts:63-80]().
* **`gesture`**: Normalizes multi-touch, pan, fling, swipe, pinch, rotate, transform, and target-authored drag topologies [docs/adr/0013-unified-gesture-plans.md:46-75]().
* **`cdp` & `react-devtools`**: Passthrough mechanisms connecting to the application's JavaScript runtime and Metro dev server [scripts/__tests__/help-conformance-bench.test.ts:70-82]().

Sources: [src/commands/schema/cli-help-topics.test.ts:63-80](), [docs/adr/0013-unified-gesture-plans.md:46-75]()

---

## Agent Guidance and "The Core Loop"

Agents are instructed via `help workflow` and `help manual-qa` to follow a strict, deterministic lifecycle to maintain session health and state consistency.

### The Recommended Workflow
1. **Bootstrap & Open**: `agent-device open <app> --foreground` (avoiding probing first with raw device or app-state dumps) [src/commands/schema/cli-help-first-screen.test.ts:14-20]().
2. **Observation**: `snapshot -i` to capture current interactive refs only (e.g., `@e12`) [src/commands/schema/cli-help.ts:91-93]().
3. **Action & Settlement**: Interact using exact refs or selectors, leveraging `--settle` to wait for stabilization and diff output [src/commands/schema/cli-help.ts:95-95]().
4. **Verification**: Verify using explicit commands (`wait text`, `wait selector`, `is`) rather than relying on bare screenshots [src/commands/schema/cli-help-first-screen.test.ts:30-30]().
5. **Teardown**: `agent-device close` [src/commands/schema/cli-help-first-screen.test.ts:19-19]().

### Key Rules and Failure Handling
* **Stale Refs**: Refs are bound to a specific snapshot generation (e.g., `@e12~s4`). Mutating state invalidates prior refs; stale refs are rejected prior to dispatch [scripts/help-conformance-sample-outputs.mjs:102-111]().
* **Ambiguous Matches**: Multiple matching accessibility wrappers fail explicitly with `AMBIGUOUS_MATCH` and candidate lists rather than guessing coordinates [scripts/help-conformance-sample-outputs.mjs:113-129]().

Sources: [src/commands/schema/cli-help.ts:72-105](), [scripts/help-conformance-sample-outputs.mjs:102-129]()

---

## Help-Conformance Benchmarking Harness

The help-conformance bench (`scripts/help-conformance-bench.mjs`) feeds a help text slice and an agent task into non-agentic LLM calls, scoring the generated command plans against production parser-backed syntax and expectation validators.

### Harness Architecture
* **`scripts/help-conformance-bench.mjs`**: CLI runner supporting `--runner`, `--case`, `--repeat`, and `--override-doc` options [scripts/help-conformance-bench.mjs:31-46]().
* **`scripts/help-conformance-cases.mjs`**: Defines test tasks (e.g., `raw-first-screen-bluesky`, `metamorphic-community-search`) paired with strict expectations and matchers [scripts/help-conformance-cases.mjs:47-114]().
* **`scripts/help-conformance-sample-outputs.mjs`**: Contains pinned captured command outputs (`SETTLE_TAIL_SAMPLE`, `AMBIGUOUS_MATCH_SAMPLE`, `STALE_REF_SAMPLE`) guaranteed to match production formatters [scripts/help-conformance-sample-outputs.mjs:1-139]().

### Diagram: Help-Conformance Benchmarking Pipeline
This diagram bridges the Natural Language Space (agent task and prompt generation) to the Code Entity Space (runner execution and production parsers).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentTaskDefinition:CASES"] --> B["buildPromptWithDocs()"]
        C["HelpTopicSlice:--help:first30"] --> B
    end

    subgraph "BenchmarkingHarnessCode"
        B --> D["help-conformance-bench.mjs"]
        D --> E["LLMRunnerCall:codex/claude"]
        E --> F["CapturedCommandPlanString"]
    end

    subgraph "CodeEntitySpace"
        F --> G["validatePlanCommands()"]
        G --> H["validateAgentDeviceCommand()"]
        H --> I["scoreExpectations()"]
        I --> J["ReportJSONWriter"]
    end

    Sources: [scripts/help-conformance-bench.mjs:140-166](), [scripts/help-conformance-cases.mjs:28-60](), [scripts/__tests__/help-conformance-bench.test.ts:30-47]()
```

### Diagram: Help Topic Resolution and Data Flow
This diagram illustrates how CLI command routing resolves help topics and overrides through schema registries.

```mermaid
graph LR
    subgraph "CLIEntrypoint"
        A["runCli()"] --> B["Command: 'help <topic>'"]
    end

    subgraph "SchemaRegistrySpace"
        B --> C["src/commands/schema/cli-help.ts"]
        C --> D["HELP_TOPICS Catalog"]
        C --> E["Configuration & Environment Rules"]
        F["src/commands/schema/command-schema.ts"] --> G["getCliCommandSchema()"]
    end

    subgraph "OutputRendering"
        D --> H["Formatted Help Output"]
        G --> H
    end

    Sources: [src/commands/schema/cli-help.ts:1-25](), [src/commands/schema/command-schema.ts:1-15]()
```

Sources: [scripts/help-conformance-bench.mjs:1-175](), [scripts/help-conformance-cases.mjs:1-120]()

---

# Page: Daemon Architecture

# Daemon Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon-contracts/src/daemon-registration-owner.ts](packages/daemon-contracts/src/daemon-registration-owner.ts)
- [packages/daemon-contracts/src/daemon-registration.ts](packages/daemon-contracts/src/daemon-registration.ts)
- [packages/daemon-contracts/src/daemon-resolution-quiesce.test.ts](packages/daemon-contracts/src/daemon-resolution-quiesce.test.ts)
- [packages/daemon-contracts/src/daemon-resolution.ts](packages/daemon-contracts/src/daemon-resolution.ts)
- [packages/daemon-contracts/src/daemon-stop.ts](packages/daemon-contracts/src/daemon-stop.ts)
- [packages/daemon/package.json](packages/daemon/package.json)
- [packages/daemon/src/core/__tests__/session-store-lifetime.test.ts](packages/daemon/src/core/__tests__/session-store-lifetime.test.ts)
- [packages/daemon/src/server/__tests__/request-router-screenshot.test.ts](packages/daemon/src/server/__tests__/request-router-screenshot.test.ts)
- [packages/daemon/src/server/http/daemon-runtime-quiesce.test.ts](packages/daemon/src/server/http/daemon-runtime-quiesce.test.ts)
- [packages/daemon/src/server/http/daemon-runtime.ts](packages/daemon/src/server/http/daemon-runtime.ts)
- [packages/daemon/src/sessions/server/daemon-idle-reap.test.ts](packages/daemon/src/sessions/server/daemon-idle-reap.test.ts)
- [packages/daemon/src/sessions/server/daemon-idle-reap.ts](packages/daemon/src/sessions/server/daemon-idle-reap.ts)
- [src/__tests__/daemon-registration-embedded-owner.test.ts](src/__tests__/daemon-registration-embedded-owner.test.ts)
- [src/cli/commands/__tests__/daemon.test.ts](src/cli/commands/__tests__/daemon.test.ts)
- [src/cli/commands/daemon.ts](src/cli/commands/daemon.ts)
- [src/commands/capture/runtime/screenshot.test.ts](src/commands/capture/runtime/screenshot.test.ts)
- [src/daemon-client/__tests__/daemon-client-embedded-lifecycle.test.ts](src/daemon-client/__tests__/daemon-client-embedded-lifecycle.test.ts)
- [src/daemon-client/__tests__/daemon-client-metadata.test.ts](src/daemon-client/__tests__/daemon-client-metadata.test.ts)
- [src/daemon-client/daemon-client-metadata.ts](src/daemon-client/daemon-client-metadata.ts)
- [test/integration/provider-scenarios/harness-proxy.ts](test/integration/provider-scenarios/harness-proxy.ts)
- [test/integration/provider-scenarios/harness-rpc.ts](test/integration/provider-scenarios/harness-rpc.ts)
- [test/integration/provider-scenarios/harness.ts](test/integration/provider-scenarios/harness.ts)

</details>



The `agent-device` daemon is a background process that acts as the central orchestrator for device automation. It manages the lifecycle of device sessions, routes commands to platform-specific providers, and provides a unified HTTP and JSON-RPC interface for clients (CLI, SDK, or MCP) [packages/daemon/package.json:6]().

## System Overview

The daemon is designed around a request-response pipeline that transforms high-level intent into platform-specific actions. It maintains persistent state for active sessions, allowing it to keep devices booted, apps running, and performance monitors active across multiple independent client requests [packages/daemon/src/server/http/daemon-runtime.ts:10-31]().

### Core Responsibilities
- **HTTP/RPC Server & Transport**: Exposes endpoints and manages the `daemon.json` and `daemon.lock` lifecycle via registration owners [packages/daemon-contracts/src/daemon-registration-owner.ts:78-151]().
- **Session Management**: Tracks `SessionState` via `SessionStore` across lifecycle transitions [packages/daemon/src/server/http/daemon-runtime.ts:10-10](), [packages/daemon/src/sessions/server/daemon-idle-reap.ts:84-93]().
- **Request Routing**: Dispatches requests through handler chains and execution scopes [packages/daemon/src/server/http/daemon-runtime.ts:33-37]().
- **Lease Registry**: Manages exclusive access and cleanup for physical or virtual hardware resources [packages/daemon/src/server/http/daemon-runtime.ts:31-31]().

### Code-to-Entity Mapping
The following diagram illustrates how high-level architectural components map to specific code entities within the daemon.

**Daemon Component Mapping**
```mermaid
graph TD
    subgraph "Transport Layer"
        HTTP["startDaemonRuntime"]
        Metadata["tryAcquireDaemonRegistration"]
    end

    subgraph "Orchestration Layer"
        Router["createRequestHandler"]
        Store["SessionStore"]
        Lease["LeaseRegistry"]
    end

    subgraph "Lifecycle Layer"
        Idle["createDaemonIdleReap"]
        Reap["hasReapBlockingOpenSessions"]
    end

    HTTP --> Metadata
    Metadata --> Router
    Router --> Store
    Router --> Lease
    Store --> Idle
    Idle --> Reap
```
**Sources:** [packages/daemon/src/server/http/daemon-runtime.ts:10-61](), [packages/daemon-contracts/src/daemon-registration-owner.ts:78-91](), [packages/daemon/src/sessions/server/daemon-idle-reap.ts:68-93]()

---

## 3.1 Daemon HTTP Server and Client Transport
The daemon communicates via HTTP endpoints, handling startup registration through `tryAcquireDaemonRegistration` [packages/daemon-contracts/src/daemon-registration-owner.ts:78-91]() and maintaining state synchronization via `daemon.json` and `daemon.lock` files. Idle reaps and resource cleanup are managed by controllers such as `createDaemonIdleReap` [packages/daemon/src/sessions/server/daemon-idle-reap.ts:106-124]().

For details, see [Daemon HTTP Server and Client Transport](#3.1).

**Sources:** [packages/daemon-contracts/src/daemon-registration-owner.ts:78-151](), [packages/daemon/src/sessions/server/daemon-idle-reap.ts:106-124]()

---

## 3.2 Request Router and Handler Chain
Incoming requests are dispatched through `createRequestHandler` [packages/daemon/src/server/http/daemon-runtime.ts:33-37](), which coordinates diagnostic scopes [packages/daemon/src/server/http/daemon-runtime.ts:60-60](), execution locking, and handler chains to enrich responses and manage wire compatibility.

For details, see [Request Router and Handler Chain](#3.2).

**Sources:** [packages/daemon/src/server/http/daemon-runtime.ts:33-37](), [packages/daemon/src/server/http/daemon-runtime.ts:60-60]()

---

## 3.3 Command Descriptor Registry
The command registry serves as the single source of truth for command declarations, parameter validation, batch policies, and timeout configurations used across the CLI, MCP server, and TypeScript client SDK [packages/daemon/package.json:11]().

For details, see [Command Descriptor Registry](#3.3).

**Sources:** [packages/daemon/package.json:7-25]()

---

## 3.4 Session Management and State
The `SessionStore` tracks active sessions, their lifecycles (open, close, boot, shutdown), device selections, and runtime hints [packages/daemon/src/server/http/daemon-runtime.ts:10-10](), [packages/daemon/src/sessions/server/daemon-idle-reap.ts:68-93](). Idle detection logic prevents inactive sessions from leaking background resources [packages/daemon/src/sessions/server/daemon-idle-reap.ts:84-93]().

For details, see [Session Management and State](#3.4).

**Sources:** [packages/daemon/src/server/http/daemon-runtime.ts:10-10](), [packages/daemon/src/sessions/server/daemon-idle-reap.ts:68-93]()

---

## 3.5 Selectors, Find, and Snapshot Capture
The selector system parses and resolves UI element queries, powering the find pipeline and `captureSnapshot` routines with freshness evaluation, settling logic, and stabilization checks [packages/daemon/package.json:23]().

For details, see [Selectors, Find, and Snapshot Capture](#3.5).

**Sources:** [packages/daemon/package.json:23-23]()

---

## 3.6 Interaction Handlers and Gestures
Daemon-side interaction handling coordinates touch inputs, unified gesture plans, targeting, and reference frame calculations, ensuring interaction guarantees and accurate dispatch execution [packages/daemon/package.json:10]().

For details, see [Interaction Handlers and Gestures](#3.6).

**Sources:** [packages/daemon/package.json:10-25]()

---

## 3.7 Lease Registry and Device Leasing
The `LeaseRegistry` governs the lifecycle of device leases—including allocation, heartbeats, and release [packages/daemon/src/server/http/daemon-runtime.ts:31-31]()—providing multi-tenant isolation and support for remote proxy leasing.

For details, see [Lease Registry and Device Leasing](#3.7).

**Sources:** [packages/daemon/src/server/http/daemon-runtime.ts:31-31]()

---

## Execution Flow Diagram

The following diagram bridges the gap between the high-level request flow and the internal code entities that manage the daemon's lifecycle.

**Request Execution Flow**
```mermaid
sequenceDiagram
    participant C as Client
    participant R as tryAcquireDaemonRegistration
    participant D as startDaemonRuntime
    participant S as SessionStore
    participant I as createDaemonIdleReap

    C->>D: HTTP Request
    D->>R: Verify daemon.json / lock
    R-->>D: Registration Active
    D->>S: get(sessionId)
    S->>I: noteActivity()
    I-->>D: Reset Idle Timer
    D-->>C: DaemonResponse
```
**Sources:** [packages/daemon/src/server/http/daemon-runtime.ts:10-61](), [packages/daemon-contracts/src/daemon-registration-owner.ts:78-91](), [packages/daemon/src/sessions/server/daemon-idle-reap.ts:95-104]()

---

# Page: Daemon HTTP Server and Client Transport

# Daemon HTTP Server and Client Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/contracts/src/client-connection.ts](packages/contracts/src/client-connection.ts)
- [packages/daemon-contracts/src/daemon-registration-owner.ts](packages/daemon-contracts/src/daemon-registration-owner.ts)
- [packages/daemon-contracts/src/daemon-registration.ts](packages/daemon-contracts/src/daemon-registration.ts)
- [packages/daemon-contracts/src/daemon-resolution-quiesce.test.ts](packages/daemon-contracts/src/daemon-resolution-quiesce.test.ts)
- [packages/daemon-contracts/src/daemon-resolution.ts](packages/daemon-contracts/src/daemon-resolution.ts)
- [packages/daemon-contracts/src/daemon-stop.ts](packages/daemon-contracts/src/daemon-stop.ts)
- [packages/daemon/src/core/__tests__/session-store-lifetime.test.ts](packages/daemon/src/core/__tests__/session-store-lifetime.test.ts)
- [packages/daemon/src/core/session-store.ts](packages/daemon/src/core/session-store.ts)
- [packages/daemon/src/server/http/daemon-runtime-quiesce.test.ts](packages/daemon/src/server/http/daemon-runtime-quiesce.test.ts)
- [packages/daemon/src/server/http/daemon-runtime.ts](packages/daemon/src/server/http/daemon-runtime.ts)
- [packages/daemon/src/sessions/server/daemon-idle-reap.test.ts](packages/daemon/src/sessions/server/daemon-idle-reap.test.ts)
- [packages/daemon/src/sessions/server/daemon-idle-reap.ts](packages/daemon/src/sessions/server/daemon-idle-reap.ts)
- [packages/platform-apple/src/runner/__tests__/fake-runner-server.ts](packages/platform-apple/src/runner/__tests__/fake-runner-server.ts)
- [packages/platform-apple/src/runner/__tests__/runner-error-classification.test.ts](packages/platform-apple/src/runner/__tests__/runner-error-classification.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-exchange.test.ts](packages/platform-apple/src/runner/__tests__/runner-exchange.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-startup-failure-fixtures.ts](packages/platform-apple/src/runner/__tests__/runner-startup-failure-fixtures.ts)
- [packages/platform-apple/src/runner/__tests__/runner-startup-transport-service-hub.test.ts](packages/platform-apple/src/runner/__tests__/runner-startup-transport-service-hub.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-transport.test.ts](packages/platform-apple/src/runner/__tests__/runner-transport.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-xctestrun-startup-failure-reasons.test.ts](packages/platform-apple/src/runner/__tests__/runner-xctestrun-startup-failure-reasons.test.ts)
- [packages/platform-apple/src/runner/runner-device-set.ts](packages/platform-apple/src/runner/runner-device-set.ts)
- [packages/platform-apple/src/runner/runner-error-classification.ts](packages/platform-apple/src/runner/runner-error-classification.ts)
- [packages/platform-apple/src/runner/runner-exchange.ts](packages/platform-apple/src/runner/runner-exchange.ts)
- [packages/platform-apple/src/runner/runner-startup-transport.ts](packages/platform-apple/src/runner/runner-startup-transport.ts)
- [packages/platform-apple/src/runner/runner-transport.ts](packages/platform-apple/src/runner/runner-transport.ts)
- [packages/platform-apple/src/runner/runner-usbmux.ts](packages/platform-apple/src/runner/runner-usbmux.ts)
- [scripts/clean-daemon.ts](scripts/clean-daemon.ts)
- [src/__tests__/daemon-exit-wait.test.ts](src/__tests__/daemon-exit-wait.test.ts)
- [src/__tests__/daemon-registration-embedded-owner.test.ts](src/__tests__/daemon-registration-embedded-owner.test.ts)
- [src/cli/commands/__tests__/daemon.test.ts](src/cli/commands/__tests__/daemon.test.ts)
- [src/cli/commands/daemon.ts](src/cli/commands/daemon.ts)
- [src/daemon-client/__tests__/daemon-client-embedded-lifecycle.test.ts](src/daemon-client/__tests__/daemon-client-embedded-lifecycle.test.ts)
- [src/daemon-client/__tests__/daemon-client-ensure-drain.test.ts](src/daemon-client/__tests__/daemon-client-ensure-drain.test.ts)
- [src/daemon-client/__tests__/daemon-client-explicit-lifecycle.test.ts](src/daemon-client/__tests__/daemon-client-explicit-lifecycle.test.ts)
- [src/daemon-client/__tests__/daemon-client-metadata.test.ts](src/daemon-client/__tests__/daemon-client-metadata.test.ts)
- [src/daemon-client/__tests__/daemon-client-startup-race.test.ts](src/daemon-client/__tests__/daemon-client-startup-race.test.ts)
- [src/daemon-client/__tests__/daemon-client-timeout-route.test.ts](src/daemon-client/__tests__/daemon-client-timeout-route.test.ts)
- [src/daemon-client/__tests__/daemon-client-timeout.test.ts](src/daemon-client/__tests__/daemon-client-timeout.test.ts)
- [src/daemon-client/__tests__/explicit-lifecycle-fixture.ts](src/daemon-client/__tests__/explicit-lifecycle-fixture.ts)
- [src/daemon-client/daemon-client-ensure.ts](src/daemon-client/daemon-client-ensure.ts)
- [src/daemon-client/daemon-client-ensuring.ts](src/daemon-client/daemon-client-ensuring.ts)
- [src/daemon-client/daemon-client-lifecycle.ts](src/daemon-client/daemon-client-lifecycle.ts)
- [src/daemon-client/daemon-client-metadata.ts](src/daemon-client/daemon-client-metadata.ts)
- [src/daemon-client/daemon-client-timeout.ts](src/daemon-client/daemon-client-timeout.ts)
- [src/daemon-client/daemon-client.ts](src/daemon-client/daemon-client.ts)
- [src/daemon-client/daemon-lifecycle-errors.ts](src/daemon-client/daemon-lifecycle-errors.ts)
- [test/integration/daemon-leak-oracle-cli.test.ts](test/integration/daemon-leak-oracle-cli.test.ts)
- [test/integration/provider-scenarios/session-close-leak-oracle.test.ts](test/integration/provider-scenarios/session-close-leak-oracle.test.ts)
- [test/integration/smoke-daemon-clean.test.ts](test/integration/smoke-daemon-clean.test.ts)
- [test/integration/smoke-daemon-http.test.ts](test/integration/smoke-daemon-http.test.ts)
- [test/integration/support/daemon-leak-model.test.ts](test/integration/support/daemon-leak-model.test.ts)
- [test/integration/support/daemon-leak-model.ts](test/integration/support/daemon-leak-model.ts)
- [test/integration/support/daemon-leak-oracle.ts](test/integration/support/daemon-leak-oracle.ts)
- [test/integration/support/daemon-test-cleanup.ts](test/integration/support/daemon-test-cleanup.ts)
- [test/repo-guards/runner-startup-reason-docs.test.ts](test/repo-guards/runner-startup-reason-docs.test.ts)

</details>



This page details the implementation of the `agent-device` daemon HTTP server, its JSON-RPC 2.0 interface, NDJSON progress streaming mechanisms, authentication hooks, file-based daemon lifecycle (`daemon.json`/`daemon.lock`), and the client-side transport layer (`sendToDaemon`, `ensureDaemon`, timeout policies).

## createDaemonHttpServer Implementation and Endpoints

The daemon initializes an HTTP and/or Unix socket server to handle RPC invocations, health monitoring, and resource retrieval. 

### Key Endpoints
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/rpc` | `POST` | The primary JSON-RPC 2.0 gateway for device automation commands. |
| `/health` | `GET` | Returns daemon status, version, capability flags, and protocol metadata. |
| `/artifacts` | `GET` | Serves session artifacts (screenshots, video recordings, logs). |
| `/upload` | `POST` | Handles multi-part payload uploads for app packages and test scripts. |

The transport resolution relies on paths determined by `resolveDaemonPaths` in `[packages/daemon-contracts/src/daemon-resolution.ts:40-53]()`. 

### Data Flow: RPC Ingestion Pipeline
The diagram below maps the natural language request flow to the specific functions and modules handling inbound JSON-RPC traffic.

```mermaid
sequenceDiagram
    participant Client as "sendToDaemon"
    participant HttpServer as "HttpServer node:http"
    participant ZodValidation as "commandRpcParamsSchema"
    participant RequestRouter as "createRequestHandler"

    Client->>HttpServer: "POST /rpc"
    HttpServer->>HttpServer: "readBody (buffer chunks)"
    HttpServer->>ZodValidation: "parse(params)"
    ZodValidation-->>HttpServer: "Validated Params"
    HttpServer->>HttpServer: "toDaemonRequest()"
    Note right of HttpServer: "Injects Token & Session"
    HttpServer->>RequestRouter: "invoke(daemonRequest)"
    RequestRouter-->>HttpServer: "DaemonResponse"
    HttpServer->>Client: "HTTP 200 {result: {...}}"
```
Sources: `[packages/daemon/src/server/http/daemon-runtime.ts:33-37]()`, `[packages/daemon-contracts/src/daemon-resolution.ts:40-53]()`

## JSON-RPC 2.0 and NDJSON Progress Streaming

For long-running operations (such as test suites or replay scripts), the daemon streams real-time progress events before returning the final JSON-RPC response.

### Streaming Protocol
1. **Request Inspection**: The server evaluates request flags using progress hooks.
2. **Chunked Encoding**: When streaming is requested, the transport switches to `Transfer-Encoding: chunked`.
3. **Envelope Serialization**: Progress increments are serialized into newline-delimited JSON (NDJSON) payloads over the active HTTP connection, followed by the terminal JSON-RPC response envelope.

Sources: `[src/daemon-client/daemon-client.ts:28-30]()`

## Auth Hooks and Security

Security relies on a shared-secret token generated during daemon bootstrap and persisted in `daemon.json`.

### Token Resolution Precedence
The server extracts and validates tokens using the following priority order:
1. The `token` parameter inside the JSON-RPC request body.
2. The `x-agent-device-token` HTTP header.
3. The standard `Authorization: Bearer <token>` HTTP header.

Optional `HttpAuthHook` bindings allow embedding hosts or multi-tenant proxies to intercept and validate requests, extracting headers like `tenantId` prior to command execution.

Sources: `[packages/daemon-contracts/src/daemon-registration-owner.ts:52-66]()`

## Daemon Lifecycle: daemon.json and daemon.lock

The daemon coordinates multi-process mutual exclusion and state tracking via two structural artifacts inside the designated state directory (`AGENT_DEVICE_STATE_DIR`):

| File | Associated Type / Symbol | Purpose |
| :--- | :--- | :--- |
| `daemon.json` | `DaemonInfo` | Stores the active PID, socket/HTTP ports, shared token, software version, and code signatures `[src/daemon-client/daemon-client-metadata.ts:17-41]()`. |
| `daemon.lock` | `ProcessLock` | File-based lock containing the owner's PID and process start timestamp to prevent split-brain daemons `[packages/daemon-contracts/src/daemon-registration-owner.ts:78-91]()`. |

### Startup and Takeover Architecture
The daemon registration cycle is governed by `tryAcquireDaemonRegistration` [packages/daemon-contracts/src/daemon-registration-owner.ts:78-91]() and client-side resolution functions:

```mermaid
graph TD
    subgraph StateResolution ["daemon-resolution.ts"]
        RDP["resolveDaemonPaths"] --> InfoPath["daemon.json"]
        RDP --> LockPath["daemon.lock"]
    end

    subgraph OwnershipFlow ["daemon-registration-owner.ts"]
        TADR["tryAcquireDaemonRegistration"] --> LockCheck["tryAcquireProcessLock"]
        LockCheck -->|Acquired| Pub["owner.publish(DaemonRegistrationFields)"]
        LockCheck -->|Contended| Refuse["Exit 75 (Busy) / Exit 78"]
    end

    subgraph ClientMetadata ["daemon-client-metadata.ts"]
        RDI["readDaemonInfo"] --> Parse["Read & Parse JSON Record"]
        Parse --> ValidateToken["Verify Required Token"]
    end

    StateResolution --> ClientMetadata
    ClientMetadata --> OwnershipFlow
```
Sources: `[packages/daemon-contracts/src/daemon-resolution.ts:40-53](), [packages/daemon-contracts/src/daemon-registration-owner.ts:78-91](), [src/daemon-client/daemon-client-metadata.ts:48-55]()`

## Daemon-Client Transport, Timeouts, and Ensure Logic

Client interactions with the daemon are brokered by `sendToDaemon` and wrapped by process-level or host-bound factories `[src/daemon-client/daemon-client.ts:33-49]()`.

### Client Transport Execution Pipeline
```mermaid
graph TD
    subgraph ClientTransportSpace ["src/daemon-client.ts"]
        STD["sendToDaemon(req, options)"] --> RCS["resolveClientSettings"]
        RCS --> TimeoutCalc["resolveCommandRequestTimeoutMs"]
        TimeoutCalc --> Guard["createRequestGuard"]
        Guard --> Connect["connectToDaemon(settings)"]
    end

    subgraph RequestDispatch ["daemon-client-transport.ts"]
        Connect --> Prep["prepareRemoteRequestArtifacts"]
        Prep --> SendReq["sendRequest(info, request, preference)"]
        SendReq -->|Remote| HTTP["sendHttpRequest"]
        SendReq -->|Local| Socket["sendSocketRequest"]
    end

    ClientTransportSpace --> RequestDispatch
```
Sources: `[src/daemon-client/daemon-client.ts:33-160](), [src/daemon-client/daemon-client-lifecycle.ts:81-127]()`

### Transport Selection and Timeout Policies
* **Transport Preference**: The client respects `DaemonTransportPreference`. Remote instances (`baseUrl` present) strictly route over HTTP `[src/daemon-client-metadata.ts:123-125]`. Local clients prioritize high-performance Unix domain sockets, falling back to HTTP if the daemon operates in `http` or `dual` mode.
* **Request Timeouts**: Timeouts are calculated dynamically based on command descriptors and policies. Long-running tasks like test executions omit standard request timeouts, whereas prepare and snapshot commands enforce strict boundary budgets (e.g., 90 to 240 seconds) unless overridden by explicit flags.

Sources: `[src/daemon-client/daemon-client.ts:87-90](), [src/daemon-client/daemon-client-metadata.ts:123-125]()`

---

# Page: Request Router and Handler Chain

# Request Router and Handler Chain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+PresentedSurfacePayloadTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+PresentedSurfacePayloadTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotQualityStateTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotQualityStateTests.swift)
- [packages/capture-kit/src/durable-resource-envelope.ts](packages/capture-kit/src/durable-resource-envelope.ts)
- [packages/capture-kit/src/snapshot-state.ts](packages/capture-kit/src/snapshot-state.ts)
- [packages/contracts/src/__tests__/lease-scope.test.ts](packages/contracts/src/__tests__/lease-scope.test.ts)
- [packages/contracts/src/daemon-http.test.ts](packages/contracts/src/daemon-http.test.ts)
- [packages/contracts/src/daemon-http.ts](packages/contracts/src/daemon-http.ts)
- [packages/contracts/src/facades/capture.ts](packages/contracts/src/facades/capture.ts)
- [packages/contracts/src/interactor-operation-catalog.ts](packages/contracts/src/interactor-operation-catalog.ts)
- [packages/contracts/src/lease-scope.ts](packages/contracts/src/lease-scope.ts)
- [packages/contracts/src/orientation-runtime.test.ts](packages/contracts/src/orientation-runtime.test.ts)
- [packages/contracts/src/orientation-runtime.ts](packages/contracts/src/orientation-runtime.ts)
- [packages/contracts/src/snapshot-capture-annotations.test.ts](packages/contracts/src/snapshot-capture-annotations.test.ts)
- [packages/contracts/src/snapshot-capture-annotations.ts](packages/contracts/src/snapshot-capture-annotations.ts)
- [packages/daemon/src/core/config.ts](packages/daemon/src/core/config.ts)
- [packages/daemon/src/core/session-tenant-scope.ts](packages/daemon/src/core/session-tenant-scope.ts)
- [packages/daemon/src/resources/__tests__/lease-registry.test.ts](packages/daemon/src/resources/__tests__/lease-registry.test.ts)
- [packages/daemon/src/resources/lease-registry-scope.ts](packages/daemon/src/resources/lease-registry-scope.ts)
- [packages/daemon/src/resources/lease-registry.ts](packages/daemon/src/resources/lease-registry.ts)
- [packages/daemon/src/server/__tests__/response-views.test.ts](packages/daemon/src/server/__tests__/response-views.test.ts)
- [packages/daemon/src/server/request-router.ts](packages/daemon/src/server/request-router.ts)
- [packages/daemon/src/server/response-views.ts](packages/daemon/src/server/response-views.ts)
- [packages/daemon/src/sessions/__tests__/request-admission.test.ts](packages/daemon/src/sessions/__tests__/request-admission.test.ts)
- [packages/daemon/src/sessions/handlers/__tests__/lease.test.ts](packages/daemon/src/sessions/handlers/__tests__/lease.test.ts)
- [packages/daemon/src/sessions/handlers/lease.ts](packages/daemon/src/sessions/handlers/lease.ts)
- [packages/daemon/src/sessions/request-admission.ts](packages/daemon/src/sessions/request-admission.ts)
- [packages/daemon/src/sessions/request-handler-chain.ts](packages/daemon/src/sessions/request-handler-chain.ts)
- [packages/platform-apple/src/__tests__/interactor-runner-provider.test.ts](packages/platform-apple/src/__tests__/interactor-runner-provider.test.ts)
- [packages/platform-apple/src/interactor.ts](packages/platform-apple/src/interactor.ts)
- [packages/platform-apple/src/runner/__tests__/snapshot-presentation.test.ts](packages/platform-apple/src/runner/__tests__/snapshot-presentation.test.ts)
- [packages/platform-apple/src/runner/snapshot-presentation.ts](packages/platform-apple/src/runner/snapshot-presentation.ts)
- [packages/proxy/README.md](packages/proxy/README.md)
- [packages/proxy/src/daemon-proxy.test.ts](packages/proxy/src/daemon-proxy.test.ts)
- [packages/proxy/src/daemon-proxy.ts](packages/proxy/src/daemon-proxy.ts)
- [packages/proxy/src/index.ts](packages/proxy/src/index.ts)
- [src/__tests__/remote-connection-proxy-allocate-by-spec.test.ts](src/__tests__/remote-connection-proxy-allocate-by-spec.test.ts)
- [src/__tests__/remote-connection-proxy-lease-id.test.ts](src/__tests__/remote-connection-proxy-lease-id.test.ts)
- [src/__tests__/remote-connection.fixtures.ts](src/__tests__/remote-connection.fixtures.ts)
- [src/cli/commands/proxy-lease-device.ts](src/cli/commands/proxy-lease-device.ts)
- [src/cli/commands/proxy.ts](src/cli/commands/proxy.ts)
- [src/commands/output/result-serialization.ts](src/commands/output/result-serialization.ts)
- [src/commands/output/snapshot-serialization.test.ts](src/commands/output/snapshot-serialization.test.ts)
- [src/daemon-client/__tests__/daemon-client-lease-header.test.ts](src/daemon-client/__tests__/daemon-client-lease-header.test.ts)
- [src/daemon-client/__tests__/daemon-client-transport.test.ts](src/daemon-client/__tests__/daemon-client-transport.test.ts)
- [src/daemon-client/daemon-client-rpc.test.ts](src/daemon-client/daemon-client-rpc.test.ts)
- [src/daemon-client/daemon-client-rpc.ts](src/daemon-client/daemon-client-rpc.ts)
- [src/daemon-client/daemon-client-transport.ts](src/daemon-client/daemon-client-transport.ts)
- [src/daemon-composition-credentials.test.ts](src/daemon-composition-credentials.test.ts)
- [test/integration/provider-scenarios/remote-daemon-client.test.ts](test/integration/provider-scenarios/remote-daemon-client.test.ts)
- [test/integration/provider-scenarios/remote-proxy-artifact-tenant.test.ts](test/integration/provider-scenarios/remote-proxy-artifact-tenant.test.ts)
- [test/integration/provider-scenarios/remote-proxy-parity.test.ts](test/integration/provider-scenarios/remote-proxy-parity.test.ts)
- [test/integration/provider-scenarios/remote-proxy-request-diagnostics.test.ts](test/integration/provider-scenarios/remote-proxy-request-diagnostics.test.ts)
- [test/wire-compat/ledger.json](test/wire-compat/ledger.json)
- [test/wire-compat/surface.ts](test/wire-compat/surface.ts)
- [test/wire-compat/wire-mutations.test.ts](test/wire-compat/wire-mutations.test.ts)
- [website/docs/docs/plugins.md](website/docs/docs/plugins.md)
- [website/docs/docs/remote-proxy.md](website/docs/docs/remote-proxy.md)

</details>



The Request Router is the central nervous system of the `agent-device` daemon. It is responsible for taking a raw `DaemonRequest`, resolving the target device, enforcing execution locks, and driving the request through a chain of specialized handlers to produce a `DaemonResponse`.

## Overview of createRequestHandler

The entry point for all daemon command execution is `createRequestHandler` [packages/daemon/src/server/request-router.ts](). It returns a `handleRequest` function that wraps the entire execution lifecycle in a **Diagnostics Scope**.

### Request Lifecycle
1.  **Authentication**: Validates the request token.
2.  **Target Resolution**: Resolves the abstract device selector (e.g., `--device "iPhone 15"`) into a concrete `DeviceInfo`.
3.  **Execution Scoping**: Creates a `RequestExecutionScope` which identifies the session and any active leases.
4.  **Locking**: Prepares a `LockedRequestScope`, applying policies to handle concurrent access to the same session or device.
5.  **Provider Resolution**: Injects platform-specific executors into the execution context.
6.  **Handler Chain**: Dispatches the command to the appropriate handler.
7.  **Response Enrichment**: Grafts cost metadata, error signals, and wire protocol version checks onto the final response.

### Request Routing Data Flow
The following diagram illustrates how a request flows from the HTTP server into the router and through the various scoping layers, mapping natural language concepts to concrete code entities in `packages/daemon/src/server/request-router.ts` and `packages/daemon/src/sessions/request-handler-chain.ts`.

Title: "Daemon Request Routing Pipeline"
```mermaid
graph TD
    subgraph "HTTP_Transport"
        A["DaemonRequest"] --> B["createRequestHandler"]
    end

    subgraph "Routing_Pipeline"
        B --> C["withDiagnosticsScope"]
        C --> D["withTargetDeviceResolutionScope"]
        D --> E["createRequestExecutionScope"]
        E --> F["prepareLockedRequestScope"]
        F --> G["withRequestPlatformProviderScope"]
    end

    subgraph "Execution"
        G --> H["runRequestHandlerChain"]
        H --> I["dispatchGenericCommand"]
        I --> J["Handler (e.g., handleTouch)"]
    end

    J --> K["applyAgentCostGrafts"]
    K --> L["DaemonResponse"]
```
Sources: [packages/daemon/src/server/request-router.ts](), [packages/daemon/src/sessions/request-handler-chain.ts]()

## Diagnostic Scoping and Cost Grafts

Every request is wrapped in `withDiagnosticsScope`. This scope tracks diagnostic events and maintains phase timing maps.

### Cost Enrichment
When `meta.includeCost` is true, the router applies agent cost grafts. This adds a `cost` object to the response containing:
*   `wallClockMs`: Total execution time.
*   `runnerRoundTrips`: Number of real network round-trips to the device runner.
*   `nodeCount`: If the response contains a UI tree (e.g., `snapshot`), the total number of nodes calculated.

Sources: [packages/daemon/src/server/request-router.ts](), [test/wire-compat/ledger.json:33-34]()

## Target Resolution and Execution Locking

### Target Resolution
The router uses target resolution scopes to match abstract selectors against the live device inventory, ensuring subsequent handlers have access to a concrete `DeviceInfo` object.

### Execution Locking
The locking layer enforces request lock policies (`reject` or `strip`) to handle concurrent access to shared sessions and device leases.

Sources: [packages/kernel/src/contracts.ts:18-23](), [packages/daemon/src/server/request-router.ts]()

## Request Platform Provider Scope

Before reaching the handler, the router resolves the necessary platform tools using `withRequestPlatformProviderScope`. This function maps the resolved `DeviceInfo` to the specific executors required.

Title: "Code Entity Mapping: Providers to Executors"
```mermaid
graph LR
    subgraph "Provider_Resolvers"
        A["AndroidAdbProviderResolver"]
        B["AppleRunnerProviderResolver"]
        C["WebProviderResolver"]
    end

    subgraph "Platform_Executors"
        D["AndroidAdbExecutor"]
        E["AppleRunnerCommandExecutor"]
        F["WebProvider"]
    end

    A -- "resolves to" --> D
    B -- "resolves to" --> E
    C -- "resolves to" --> F

    subgraph "Code_Files"
        D_File["packages/platform-android/src/adb-executor.ts"]
        E_File["packages/platform-apple/src/runner/runner-provider.ts"]
        F_File["packages/platform-web/src/provider.ts"]
    end

    D -.-> D_File
    E -.-> E_File
    F -.-> F_File
```
Sources: [packages/daemon/src/server/request-router.ts]()

## Response Levels and Wire Compatibility Ledger

The daemon supports multiple **Response Levels** (`digest`, `default`, `full`) to control the verbosity of returned payloads, minimizing token usage for AI agents. Additionally, the **Wire Compatibility Ledger** (`test/wire-compat/ledger.json`) tracks cryptographic hashes of core protocol types, ensuring producer-consumer compatibility across RPC boundaries.

Sources: [packages/kernel/src/contracts.ts:32-34](), [test/wire-compat/ledger.json:1-42]()

---

# Page: Command Descriptor Registry

# Command Descriptor Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/0001-provider-first-integration-scenarios.md](docs/adr/0001-provider-first-integration-scenarios.md)
- [docs/adr/0002-persistent-platform-helper-sessions.md](docs/adr/0002-persistent-platform-helper-sessions.md)
- [docs/adr/0003-daemon-command-registry.md](docs/adr/0003-daemon-command-registry.md)
- [docs/adr/0005-ios-runner-interaction-lifecycle.md](docs/adr/0005-ios-runner-interaction-lifecycle.md)
- [docs/adr/0006-daemon-rpc-protocol-version.md](docs/adr/0006-daemon-rpc-protocol-version.md)
- [docs/adr/0007-remote-device-leases.md](docs/adr/0007-remote-device-leases.md)
- [docs/adr/0008-command-descriptor-registry.md](docs/adr/0008-command-descriptor-registry.md)
- [docs/adr/0009-apple-platform-consolidation.md](docs/adr/0009-apple-platform-consolidation.md)
- [docs/adr/0010-error-system.md](docs/adr/0010-error-system.md)
- [docs/adr/0011-interaction-guarantee-contract.md](docs/adr/0011-interaction-guarantee-contract.md)
- [docs/adr/0014-session-ref-frame-lifetime.md](docs/adr/0014-session-ref-frame-lifetime.md)
- [docs/adr/0019-request-bound-platform-runtime.md](docs/adr/0019-request-bound-platform-runtime.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/dependency-graph-findings.md](docs/dependency-graph-findings.md)
- [packages/capture-kit/src/recording/__tests__/overlay.test.ts](packages/capture-kit/src/recording/__tests__/overlay.test.ts)
- [packages/capture-kit/src/recording/overlay.ts](packages/capture-kit/src/recording/overlay.ts)
- [packages/capture-kit/src/recording/video.test.ts](packages/capture-kit/src/recording/video.test.ts)
- [packages/capture-kit/src/recording/video.ts](packages/capture-kit/src/recording/video.ts)
- [packages/command-registry/src/batch-policy.ts](packages/command-registry/src/batch-policy.ts)
- [packages/command-registry/src/command-result.ts](packages/command-registry/src/command-result.ts)
- [packages/command-registry/src/owner-files.ts](packages/command-registry/src/owner-files.ts)
- [packages/command-registry/src/registry.ts](packages/command-registry/src/registry.ts)
- [packages/command-registry/src/timeout-policy.ts](packages/command-registry/src/timeout-policy.ts)
- [packages/command-registry/src/types.ts](packages/command-registry/src/types.ts)
- [src/__tests__/command-descriptor-timeout-policy.test.ts](src/__tests__/command-descriptor-timeout-policy.test.ts)
- [src/platform-runtime-screen-recording-finalizer-host.test.ts](src/platform-runtime-screen-recording-finalizer-host.test.ts)
- [src/platform-runtime-screen-recording-finalizer-host.ts](src/platform-runtime-screen-recording-finalizer-host.ts)
- [test/integration/provider-scenarios/ios-fold.test.ts](test/integration/provider-scenarios/ios-fold.test.ts)

</details>



The Command Descriptor Registry is the single source of truth for all command declarations within `agent-device`. Governed by [docs/adr/0008-command-descriptor-registry.md:1-29](), it replaces manually synchronized command lists across CLI, MCP, client SDK, and daemon layers with a single module-scope literal array (`RAW_COMMAND_DESCRIPTORS` / `commandDescriptors`) that is metadata-eager and implementation-lazy [docs/adr/0019-request-bound-platform-runtime.md:43-45](). Every consumer table—including the public command catalog, batch allowlist, MCP tool list, client timeout parameters, and daemon routing rules—is derived as a pure projection of this registry [docs/adr/0008-command-descriptor-registry.md:11-30]().

Sources: [docs/adr/0008-command-descriptor-registry.md:1-30](), [docs/adr/0019-request-bound-platform-runtime.md:43-45]()

---

## Architecture and `CommandDescriptor` Data Model

Commands are declared in `packages/command-registry/src/registry.ts` using `as const satisfies` assertions against the `CommandDescriptor` type [docs/adr/0008-command-descriptor-registry.md:27-51](). Each descriptor composes domain-specific facets:

- **Catalog Identity**: Group (`'public'`, `'local-cli'`, etc.), key, name, and description.
- **Platform Execution (`platformExecution`)**: Declares the exact execution shape (`none`, `host`, `inventory`, or `device-runtime`) and required runtime use [docs/adr/0019-request-bound-platform-runtime.md:27-27,65-69]().
- **Daemon Facet (`daemon`)**: Governs request routing (`'session'`, `'generic'`, `'admin'`), request policy traits, and lease exemptions [packages/command-registry/src/registry.ts:145-164](), [docs/adr/0008-command-descriptor-registry.md:15-18]().
- **Timeout Policy (`timeoutPolicy`)**: Defines daemon-preservation rules (`preserve-daemon` vs `reset-daemon`), request envelopes (`envelopeMs`), and budget sources [packages/command-registry/src/timeout-policy.ts](), [src/__tests__/command-descriptor-timeout-policy.test.ts:34-55]().
- **Surface Ownership (`ownerFiles`)**: Links descriptors directly to their implementing source files via `ownerFiles` tuples [packages/command-registry/src/registry.ts:104-104]().

```mermaid
graph TD
    sub5["Raw Declaration Space"]
    A["RAW_COMMAND_DESCRIPTORS / commandDescriptors\npackages/command-registry/src/registry.ts"] --> B["CommandDescriptor Facets"]

    subgraph Facets ["Composed Domain Facets"]
        B --> C["Catalog Identity\npackages/command-registry/src/types.ts"]
        B --> D["platformExecution\npackages/contracts/src/command-platform-execution.ts"]
        B --> E["daemon Facet\npackages/command-registry/src/daemon-command-descriptor.ts"]
        B --> F["timeoutPolicy\npackages/command-registry/src/timeout-policy.ts"]
        B --> G["ownerFiles\npackages/command-registry/src/owner-files.ts"]
    end

    Sources: [docs/adr/0008-command-descriptor-registry.md:23-32](), [packages/command-registry/src/registry.ts:99-106]()
```

Sources: [docs/adr/0008-command-descriptor-registry.md:23-32](), [packages/command-registry/src/registry.ts:99-106]()

---

## Derived Projections: CLI, MCP, and Client Surfaces

Because the registry is synchronously loaded and module-scoped, derived views compute instantly at startup without runtime reflection overhead [docs/adr/0008-command-descriptor-registry.md:25-28](). Consumer surfaces project from `commandDescriptors`:

1. **CLI Surface**: The CLI option parser and command catalog (`PUBLIC_COMMANDS`) derive their routing and option validation directly from public-group descriptors [packages/command-registry/src/registry.ts:126-137](), [src/__tests__/command-descriptor-timeout-policy.test.ts:3-8]().
2. **MCP Server**: Model Context Protocol tool declarations filter descriptors where `mcpExposed` is true, automatically synchronizing tool schemas with command line options.
3. **Client SDK and `CommandResultMap`**: The programmatic TypeScript client SDK (`createAgentDeviceClient`) maps command names to strongly typed result structures via `CommandResultMap`, ensuring end-to-end type safety from CLI invocation down to daemon response [docs/dependency-graph-findings.md:105-115]().

```mermaid
graph TD
    subgraph Registry ["Source Registry"]
        RC["commandDescriptors\npackages/command-registry/src/registry.ts"]
    end

    subgraph Projections ["Derived Pure Projections"]
        RC -->|PUBLIC_COMMANDS| CLI["CLI Command Catalog\npackages/command-registry/src/catalog.ts"]
        RC -->|mcpExposed filter| MCP["MCP Tool Definitions\npackages/mcp/src/server.ts"]
        RC -->|typed hooks| SDK["CommandResultMap & Client SDK\npackages/client/src/client.ts"]
        RC -->|daemon facet| DR["Daemon Command Registry\npackages/daemon/src/core/daemon-command-registry.ts"]
    end

    Sources: [docs/adr/0008-command-descriptor-registry.md:25-30](), [packages/command-registry/src/registry.ts:126-137]()
```

Sources: [docs/adr/0008-command-descriptor-registry.md:25-30](), [packages/command-registry/src/registry.ts:126-137]()

---

## Timeout Policies, Batch Rules, and Owner Files

### Timeout Policies
Every command descriptor defines a `timeoutPolicy` specifying an `envelopeMs` and an `onTimeout` directive (`'preserve-daemon'` or `'reset-daemon'`) [src/__tests__/command-descriptor-timeout-policy.test.ts:34-40](). Commands whose dominant failure mode is a blocked platform accessibility bridge (such as `snapshot`, `click`, `fill`, `press`, and lease operations) declare `preserve-daemon` to prevent client timeouts from triggering a daemon restart that would orphan active sessions [src/__tests__/command-descriptor-timeout-policy.test.ts:57-73]().

### Batch Policy
Commands participating in transactional execution declare batch compatibility rules. Descriptors indicate whether they can be aggregated within a `batch` request block without breaking session-state isolation or lock semantics.

### Owner Files
The `ownerFiles` metadata property on `RawCommandDescriptorShape` enforces static traceability by binding each command declaration to its corresponding implementation files [packages/command-registry/src/registry.ts:101-106](). Test harnesses verify that every declared owner file exists and contains the handler logic for that command.

Sources: [packages/command-registry/src/registry.ts:101-106](), [src/__tests__/command-descriptor-timeout-policy.test.ts:34-73]()

---

# Page: Session Management and State

# Session ManagementandsState

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/contracts/src/application-lifecycle-interaction.ts](packages/contracts/src/application-lifecycle-interaction.ts)
- [packages/contracts/src/application-lifecycle-runtime.ts](packages/contracts/src/application-lifecycle-runtime.ts)
- [packages/daemon/src/core/snapshot-session.ts](packages/daemon/src/core/snapshot-session.ts)
- [packages/daemon/src/execution/selector-runtime-backend.ts](packages/daemon/src/execution/selector-runtime-backend.ts)
- [packages/daemon/src/resources/session-device-resolution.ts](packages/daemon/src/resources/session-device-resolution.ts)
- [packages/daemon/src/sessions/handlers/__tests__/record-runtime-start.test.ts](packages/daemon/src/sessions/handlers/__tests__/record-runtime-start.test.ts)
- [packages/daemon/src/sessions/handlers/__tests__/record-runtime-stop-recovery.test.ts](packages/daemon/src/sessions/handlers/__tests__/record-runtime-stop-recovery.test.ts)
- [packages/daemon/src/sessions/handlers/record-runtime.ts](packages/daemon/src/sessions/handlers/record-runtime.ts)
- [packages/daemon/src/sessions/handlers/session-appstate.ts](packages/daemon/src/sessions/handlers/session-appstate.ts)
- [packages/daemon/src/sessions/session-lifecycle/internal/__tests__/session-open-runtime.test.ts](packages/daemon/src/sessions/session-lifecycle/internal/__tests__/session-open-runtime.test.ts)
- [packages/daemon/src/sessions/session-lifecycle/internal/inventory.ts](packages/daemon/src/sessions/session-lifecycle/internal/inventory.ts)
- [packages/daemon/src/sessions/session-lifecycle/internal/session-close.ts](packages/daemon/src/sessions/session-lifecycle/internal/session-close.ts)
- [packages/device-selection/src/__tests__/dispatch-resolve.test.ts](packages/device-selection/src/__tests__/dispatch-resolve.test.ts)
- [packages/device-selection/src/dispatch-resolve.ts](packages/device-selection/src/dispatch-resolve.ts)
- [packages/kernel/src/device-selector-flags.test.ts](packages/kernel/src/device-selector-flags.test.ts)
- [packages/kernel/src/device.ts](packages/kernel/src/device.ts)
- [packages/platform-android/src/__tests__/app-lifecycle-close.test.ts](packages/platform-android/src/__tests__/app-lifecycle-close.test.ts)
- [packages/platform-android/src/__tests__/app-lifecycle-kill.test.ts](packages/platform-android/src/__tests__/app-lifecycle-kill.test.ts)
- [packages/platform-android/src/__tests__/app-lifecycle-open.test.ts](packages/platform-android/src/__tests__/app-lifecycle-open.test.ts)
- [packages/platform-android/src/app-lifecycle.ts](packages/platform-android/src/app-lifecycle.ts)
- [packages/platform-android/src/lifecycle.test.ts](packages/platform-android/src/lifecycle.test.ts)
- [packages/platform-android/src/lifecycle.ts](packages/platform-android/src/lifecycle.ts)
- [packages/platform-android/src/open-target-resolution.test.ts](packages/platform-android/src/open-target-resolution.test.ts)
- [packages/platform-android/src/open-target-resolution.ts](packages/platform-android/src/open-target-resolution.ts)
- [packages/replay-port/src/daemon-port/replay-script-selection.ts](packages/replay-port/src/daemon-port/replay-script-selection.ts)
- [packages/replay-port/src/daemon-port/session-test-shard-devices.ts](packages/replay-port/src/daemon-port/session-test-shard-devices.ts)
- [src/__tests__/platform-runtime-android-application-tools-infer-open-target.test.ts](src/__tests__/platform-runtime-android-application-tools-infer-open-target.test.ts)
- [src/__tests__/platform-runtime-apple-application-tools.test.ts](src/__tests__/platform-runtime-apple-application-tools.test.ts)
- [src/core/__tests__/device.test.ts](src/core/__tests__/device.test.ts)
- [src/core/interactors/android.test.ts](src/core/interactors/android.test.ts)
- [src/platform-runtime-android-application-tools.ts](src/platform-runtime-android-application-tools.ts)
- [src/platform-runtime-android-mechanics.ts](src/platform-runtime-android-mechanics.ts)
- [src/platform-runtime-apple-application-tools.ts](src/platform-runtime-apple-application-tools.ts)
- [website/docs/docs/configuration.md](website/docs/docs/configuration.md)
- [website/docs/docs/sessions.md](website/docs/docs/sessions.md)

</details>



Session management is the central mechanism in the `agent-device` daemon for tracking the lifecycle of device interactions, maintaining application state (such as bundle IDs, surfaces, and runtime hints), and routing incoming commands to the correct hardware or simulator targets.

## Purpose and Scope

This page covers session storage, the session lifecycle (`open`, `close`, boot, and shutdown), session state tracking, session selector resolution, device binding, and runtime hint injection across local and remote daemon transports.

Sources: `website/docs/docs/sessions.md:1-23]`, `packages/daemon/src/sessions/session-lifecycle/internal/inventory.ts:1-72]()

---

## Overview of Session State and SessionStore

A **Session** represents an active or historical engagement with a specific device and application. Unlike stateless RPC calls, sessions allow the daemon to retain context regarding the active application under test, its bundle identifier, and environment variables (runtime hints) applied during launch.

### SessionStore Implementation

The `SessionStore` class serves as the primary authority for session persistence and retrieval in memory and on disk.

* **Data Persistence**: Sessions are stored in a dedicated directory. Each session maintains a subdirectory containing an `app.log` for application output and a `requests/` folder for structured diagnostic logs [website/docs/docs/sessions.md:30-36]().
* **Event Timeline**: `events.ndjson` tracks the session event timeline for requests and recorded actions, rotating past 5 MB while preserving windowed cursors [website/docs/docs/sessions.md:33-33]().
* **Runtime Hints**: Stores track runtime configurations like Metro bundler endpoints and deep link URLs used to bootstrap applications [website/docs/docs/sessions.md:26-28]().

### Session State Metadata

| Field | Description |
| :--- | :--- |
| `name` | Unique identifier for the session (implicit or named via `--session`). |
| `device` | `DeviceInfo` object describing platform, ID, kind (`simulator`, `emulator`, `device`), and target [packages/kernel/src/device.ts:49-67](). |
| `appBundleId` | The resolved package name (Android) or Bundle ID (iOS). |
| `surface` | The current interaction surface (e.g., `app`, `home`, `settings`) [packages/contracts/src/application-lifecycle-runtime.ts:61-61](). |
| `createdAt` | Timestamp of session initialization [packages/daemon/src/sessions/session-lifecycle/internal/inventory.ts:139-139](). |

Sources: `website/docs/docs/sessions.md:7-46]`, `packages/kernel/src/device.ts:49-67]`, `packages/daemon/src/sessions/session-lifecycle/internal/inventory.ts:123-146]()

---

## Session Lifecycle

The session lifecycle is governed by `open` and `close` commands, which coordinate hardware readiness, app deployment, and environment configuration.

### 1. Opening a Session (`openApplication`)
When an `open` command executes:
1. **Target Resolution**: Resolves the target application specifier or local `.ipa`/`.apk` path to a bundle ID [packages/contracts/src/application-lifecycle-runtime.ts:57-69]().
2. **Device Readiness**: Ensures the target device is booted and responsive [packages/platform-android/src/lifecycle.ts:56-63]().
3. **Runtime Hint Application**: Injects configuration properties (such as Metro port and host bindings) into the application sandbox [packages/contracts/src/application-lifecycle-runtime.ts:22-27]().
4. **Platform Dispatch**: Invokes platform-specific launching primitives (`am start` on Android, `simctl launch` on iOS) [packages/platform-android/src/app-lifecycle.ts:157-175]().

### 2. Closing a Session (`closeApplication`)
Closing a session involves:
1. **App Termination**: Sending teardown signals to terminate running application processes [packages/platform-android/src/app-lifecycle.ts:36-39]().
2. **Cleanup and Teardown**: Restoring test IMEs and clearing injected runtime hints to prevent state leakage [packages/platform-android/src/lifecycle.ts:86-93]().
3. **Shutdown Option**: Optionally shutting down the underlying simulator or emulator instance when `--shutdown` is passed [website/docs/docs/sessions.md:109-122]().

### Session Initialization Pipeline

Title: Session Initialization Pipeline
```mermaid
sequenceDiagram
    participant CLI as "CLI/MCP"
    participant Router as "RequestRouter"
    participant SOpen as "openApplication"
    participant Store as "SessionStore"
    participant Device as "PlatformRuntime"

    CLI->>Router: "open" Request (app: "com.example.app")
    Router->>SOpen: handleOpenCommand()
    SOpen->>SOpen: resolveOpenTarget()
    SOpen->>Device: ensureAndroidReady() / prepareIosRunner()
    SOpen->>Device: applyRuntimeHintValues()
    SOpen->>Device: invokeApplicationOpen()
    SOpen->>Store: set(sessionName, sessionState)
    Store-->>SOpen: Session Persisted
    SOpen-->>CLI: DaemonResponse (ok: true)
```
Sources: `website/docs/docs/sessions.md:10-23]`, `packages/platform-android/src/lifecycle.ts:44-103]`, `packages/contracts/src/application-lifecycle-runtime.ts:93-113]()`

---

## Session Selection, Locking, and Routing

The daemon supports both implicit worktree scoping and explicit named session handles [website/docs/docs/sessions.md:17-23]().

### Implicit vs. Named Sessions
* **Implicit Sessions**: Scoped automatically to the current git worktree or working directory and selected platform (`--platform ios` vs `--platform android`) [website/docs/docs/sessions.md:17-19](). If multiple implicit sessions exist without an explicit selector, the daemon fails with `AMBIGUOUS_MATCH` [website/docs/docs/sessions.md:102-106]().
* **Named Sessions**: Created using `--session <name>` or `AGENT_DEVICE_SESSION`, sharing state across worktrees [website/docs/docs/sessions.md:20-22]().

### Session Locking
Setting `AGENT_DEVICE_SESSION` enables session locking in `reject` mode by default [website/docs/docs/sessions.md:67-68]().
* **`reject`**: Fails commands whose per-call selectors conflict with the locked session [website/docs/docs/sessions.md:75-75]().
* **`strip`**: Drops conflicting platform and scope selectors (`--platform`, `--target`) and executes the command on the locked device [website/docs/docs/sessions.md:76-78]().
* **Device Conflicts**: Selectors naming a different hardware device (`--udid`, `--serial`) always trigger an `INVALID_ARGS` error rather than silent stripping [website/docs/docs/sessions.md:79-82]().

Sources: `website/docs/docs/sessions.md:17-89]`, `website/docs/docs/configuration.md:116-118]()`

---

## Device Resolution and Runtime Hints

Commands are mapped to specific device hardware through the device resolution engine, which evaluates `DeviceInfo` attributes and platform selectors [packages/kernel/src/device.ts:69-75]().

### Device Selection Rules
The resolver parses `DeviceSelector` inputs containing `platform`, `target`, `deviceName`, `udid`, or `serial`, matching against discovered local devices and cloud provider runtimes [packages/kernel/src/device.ts:69-75](). Explicit identities take precedence over broad platform filters [packages/kernel/src/device.ts:78-84]().

### Command Routing and Target Resolution

Title: Command Routing and Target Resolution
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        REQ["User Command: 'click'"]
        SEL["Selector: '--platform android'"]
    end

    subgraph "CodeEntitySpace"
        Router["createRequestHandler"]
        SStore["SessionStore"]
        SDevice["resolveCommandDevice"]
        Dispatch["dispatchCommand"]
        
        Router -->|1. Get Session| SStore
        Router -->|2. Resolve Target| SDevice
        SDevice -->|3. Exec| Dispatch
    end

    REQ --> Router
    SEL --> SDevice
```
Sources: `packages/kernel/src/device.ts:49-84]`, `packages/daemon/src/sessions/session-lifecycle/internal/inventory.ts:74-105]()`

---

# Page: Selectors, Find, and Snapshot Capture

# Selectors, Find, and Snapshot Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/command-registry/src/flag-definitions-action.ts](packages/command-registry/src/flag-definitions-action.ts)
- [packages/contracts/src/backend.ts](packages/contracts/src/backend.ts)
- [packages/daemon/src/execution/generic-settle.ts](packages/daemon/src/execution/generic-settle.ts)
- [packages/kernel/src/snapshot.ts](packages/kernel/src/snapshot.ts)
- [packages/platform-android/src/__tests__/ui-hierarchy-builder.test.ts](packages/platform-android/src/__tests__/ui-hierarchy-builder.test.ts)
- [packages/platform-android/src/ui-hierarchy-builder.ts](packages/platform-android/src/ui-hierarchy-builder.ts)
- [packages/platform-android/src/ui-hierarchy-node.ts](packages/platform-android/src/ui-hierarchy-node.ts)
- [packages/platform-android/src/ui-hierarchy.ts](packages/platform-android/src/ui-hierarchy.ts)
- [packages/replay-port/src/daemon-port/__tests__/target-classification.test.ts](packages/replay-port/src/daemon-port/__tests__/target-classification.test.ts)
- [packages/selectors/package.json](packages/selectors/package.json)
- [packages/selectors/src/interaction-targeting.test.ts](packages/selectors/src/interaction-targeting.test.ts)
- [packages/selectors/src/interaction-targeting.ts](packages/selectors/src/interaction-targeting.ts)
- [packages/selectors/src/selector-pipeline.test.ts](packages/selectors/src/selector-pipeline.test.ts)
- [packages/selectors/src/selector-pipeline.ts](packages/selectors/src/selector-pipeline.ts)
- [packages/selectors/tsconfig.json](packages/selectors/tsconfig.json)
- [packages/test-kit/src/interaction-targeting.fixtures.ts](packages/test-kit/src/interaction-targeting.fixtures.ts)
- [src/__tests__/android-ui-hierarchy.test.ts](src/__tests__/android-ui-hierarchy.test.ts)
- [src/commands/capture/runtime/snapshot-unchanged.test.ts](src/commands/capture/runtime/snapshot-unchanged.test.ts)
- [src/commands/capture/runtime/snapshot-unchanged.ts](src/commands/capture/runtime/snapshot-unchanged.ts)
- [src/commands/capture/runtime/snapshot.test.ts](src/commands/capture/runtime/snapshot.test.ts)
- [src/commands/capture/runtime/snapshot.ts](src/commands/capture/runtime/snapshot.ts)
- [src/commands/interaction/runtime/__tests__/test-utils/index.ts](src/commands/interaction/runtime/__tests__/test-utils/index.ts)
- [src/commands/interaction/runtime/interaction-snapshot-capture.ts](src/commands/interaction/runtime/interaction-snapshot-capture.ts)
- [src/commands/interaction/runtime/resolution-disclosure.test.ts](src/commands/interaction/runtime/resolution-disclosure.test.ts)
- [src/commands/interaction/runtime/selector-action-resolution.test.ts](src/commands/interaction/runtime/selector-action-resolution.test.ts)
- [src/commands/interaction/runtime/selector-action-resolution.ts](src/commands/interaction/runtime/selector-action-resolution.ts)
- [src/commands/interaction/runtime/selector-is.test.ts](src/commands/interaction/runtime/selector-is.test.ts)
- [src/commands/interaction/runtime/selector-read-shared.ts](src/commands/interaction/runtime/selector-read-shared.ts)
- [src/commands/interaction/runtime/selector-read.test.ts](src/commands/interaction/runtime/selector-read.test.ts)
- [src/commands/interaction/runtime/selector-read.ts](src/commands/interaction/runtime/selector-read.ts)
- [src/commands/interaction/runtime/settle-presented-surface.test.ts](src/commands/interaction/runtime/settle-presented-surface.test.ts)
- [src/commands/interaction/runtime/settle-unavailable.test.ts](src/commands/interaction/runtime/settle-unavailable.test.ts)
- [src/commands/interaction/runtime/settle-unavailable.ts](src/commands/interaction/runtime/settle-unavailable.ts)
- [src/commands/interaction/runtime/settle.test.ts](src/commands/interaction/runtime/settle.test.ts)
- [src/commands/interaction/runtime/settle.ts](src/commands/interaction/runtime/settle.ts)
- [src/commands/interaction/runtime/stable-capture.fixtures.ts](src/commands/interaction/runtime/stable-capture.fixtures.ts)
- [src/commands/interaction/runtime/stable-capture.test.ts](src/commands/interaction/runtime/stable-capture.test.ts)
- [src/commands/interaction/runtime/stable-capture.ts](src/commands/interaction/runtime/stable-capture.ts)
- [src/commands/interaction/runtime/wait-absent.test.ts](src/commands/interaction/runtime/wait-absent.test.ts)
- [src/commands/post-action-observation-grammar.ts](src/commands/post-action-observation-grammar.ts)
- [website/docs/docs/snapshots.md](website/docs/docs/snapshots.md)

</details>



The selector system is the primary mechanism for identifying and acting upon UI elements across all supported platforms. It bridges the gap between high-level user queries (e.g., "click the 'Submit' button") and low-level platform accessibility trees. This system is composed of a parsing pipeline, a resolution engine, a find execution pipeline, snapshot capture logic with freshness/stabilization checks, and the settle/stable-capture loop.

## 1. Selector System Architecture

The selector system follows a multi-stage pipeline: parsing a query into a structured chain, resolving that chain against a UI snapshot, and matching specific nodes based on visibility and attributes.

*   **`parseFindSelectorExpression`**: Parses query expressions into structured selectors [packages/selectors/src/selector-pipeline.ts:1-15]() (and `src/commands/interaction/runtime/selector-read.ts:1-8]`).
*   **`resolveSelectorPipeline`**: Orchestrates the search through the `SnapshotState` tree [packages/selectors/src/selector-pipeline.ts:10-15]().
*   **`SnapshotOptions`**: Defines capture parameters such as `interactiveOnly`, `depth`, `scope`, `raw`, `observeOnly`, and `customActions` [packages/kernel/src/snapshot.ts:98-117]().

**Diagram: Natural Language to Code Entity Mapping (Selector Resolution)**
```mermaid
graph TD
    NL["Natural Language Query ('label=Continue')"] --> CLI["CLI Argument Reader"]
    CLI --> Code1["findCommand / getCommand\n[src/commands/interaction/runtime/selector-read.ts:60-155]()"]
    Code1 --> Code2["resolveSelectorPipeline\n[packages/selectors/src/selector-pipeline.ts:10-15]()"]
    Code2 --> Code3["SnapshotState Nodes\n[packages/kernel/src/snapshot.ts:1-10]()"]
```
Sources: [src/commands/interaction/runtime/selector-read.ts:60-155](), [packages/selectors/src/selector-pipeline.ts:10-15](), [packages/kernel/src/snapshot.ts:1-10]()

Sources: [src/commands/interaction/runtime/selector-read.ts:1-50](), [packages/kernel/src/snapshot.ts:98-117]()

---

## 2. Find Command Pipeline

The `findCommand` function is the core execution handler for locator-based queries. It supports actions such as `exists`, `wait`, `get_text`, `get_attrs`, and `list` [src/commands/interaction/runtime/selector-read.ts:60-65]().

### 2.1 Execution Flow
1.  **Validation**: Verifies that a non-empty query string is provided, throwing an `AppError` with code `INVALID_ARGS` if missing [src/commands/interaction/runtime/selector-read.ts:130-132]().
2.  **Action Dispatch**: Routes to specific sub-handlers (`waitForFindMatch`, `listFindMatches`, or `findFirstLocatorMatch`) based on `options.action` [src/commands/interaction/runtime/selector-read.ts:133-144]().
3.  **Property Retrieval**: Reads text via `readText` or returns attribute mapping for resolved target nodes [src/commands/interaction/runtime/selector-read.ts:145-149]().

Sources: [src/commands/interaction/runtime/selector-read.ts:125-150]()

---

## 3. Snapshot Capture, Freshness, and Stabilization

The `snapshotCommand` and `diffSnapshotCommand` handlers manage active session trees, updating the session baseline and emitting metadata like clickability evidence, visibility, and quality verdicts [src/commands/capture/runtime/snapshot.ts:88-170]().

### 3.1 Freshness and Stale Drop Detection
*   **`captureRuntimeSnapshot`**: Validates backend support (`runtime.backend.captureSnapshot`) before executing [src/commands/capture/runtime/snapshot.ts:172-179]().
*   **`buildUnchangedSnapshotMetadata`**: Compares current and previous session snapshots to detect equivalent layout bounds and optimize redundant tree transmissions [src/commands/capture/runtime/snapshot.ts:93-101]().
*   **Quality Verdicts**: Captures carry structured `SnapshotQualityVerdict` objects (`healthy`, `recovered`, `sparse`) defined in the kernel [packages/kernel/src/snapshot.ts:46-76]().

Sources: [src/commands/capture/runtime/snapshot.ts:88-179](), [packages/kernel/src/snapshot.ts:46-76]()

---

## 4. Settle and Stable-Capture Logic

The `--settle` flag and `wait stable` commands invoke the quiet-window stabilization loop (`runStableCaptureLoop`), which samples the interactive tree until structural changes cease for a designated duration (`quietMs`) [src/commands/interaction/runtime/stable-capture.ts:27-36]().

### 4.1 Stable Capture Loop Execution
*   **`runStableCaptureLoop`**: Evaluates successive captures against stability signals using `stableCaptureSignalsEqual` [src/commands/interaction/runtime/stable-capture.ts:110-141]() (referencing `stable-capture-signal.ts`).
*   **`settleAfterAction`**: Combines post-action observation with diff building (`buildSnapshotDiff`), updating session stores with the settled tree [src/commands/interaction/runtime/settle.ts:126-156]().

**Diagram: Natural Language to Code Entity Mapping (Settle & Stable Capture)**
```mermaid
graph TD
    NL2["User Flag '--settle' / 'wait stable'"] --> CLI2["Action Command Options"]
    CLI2 --> Code4["settleAfterAction / settleObservationCommand\n[src/commands/interaction/runtime/settle.ts:81-110]()"]
    Code4 --> Code5["runStableCaptureLoop\n[src/commands/interaction/runtime/stable-capture.ts:110-141]()"]
    Code5 --> Code6["buildSnapshotDiff / Session Update\n[src/commands/interaction/runtime/settle.ts:126-156]()"]
```
Sources: [src/commands/interaction/runtime/settle.ts:81-156](), [src/commands/interaction/runtime/stable-capture.ts:110-141]()

Sources: [src/commands/interaction/runtime/settle.ts:126-156](), [src/commands/interaction/runtime/stable-capture.ts:110-141]()

---

## 5. Output, Presentation, and Quality Verdicts

Snapshots are structured using standard geometry and presentation parameters across platform modules like Android (`buildUiHierarchySnapshot`) and Apple runners.

*   **`AndroidBuiltSnapshot`**: Assembles hierarchy nodes, source nodes, occlusion context, and quality notes (`regular-geometry-clipped`) [packages/platform-android/src/ui-hierarchy-builder.ts:50-61]().
*   **`SNAPSHOT_OPTION_FLAGS`**: Maps internal snapshot option names (such as `interactiveOnly`, `depth`, `scope`, `raw`) to CLI and daemon flag keys [packages/kernel/src/snapshot.ts:142-152]().

Sources: [packages/platform-android/src/ui-hierarchy-builder.ts:50-61](), [packages/kernel/src/snapshot.ts:142-152]()

---

# Page: Interaction Handlers and Gestures

# Interaction Handlers and Gestures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/capture-kit/src/snapshot/__tests__/scroll-edge-state-passes.test.ts](packages/capture-kit/src/snapshot/__tests__/scroll-edge-state-passes.test.ts)
- [packages/capture-kit/src/snapshot/scroll-edge-state.ts](packages/capture-kit/src/snapshot/scroll-edge-state.ts)
- [packages/contracts/src/interaction-guarantees.ts](packages/contracts/src/interaction-guarantees.ts)
- [packages/contracts/src/interaction.ts](packages/contracts/src/interaction.ts)
- [packages/contracts/src/scroll-command.test.ts](packages/contracts/src/scroll-command.test.ts)
- [packages/contracts/src/scroll-command.ts](packages/contracts/src/scroll-command.ts)
- [packages/contracts/src/scroll-gesture-container.test.ts](packages/contracts/src/scroll-gesture-container.test.ts)
- [packages/contracts/src/scroll-gesture.ts](packages/contracts/src/scroll-gesture.ts)
- [packages/contracts/src/scroll-runtime.test.ts](packages/contracts/src/scroll-runtime.test.ts)
- [packages/contracts/src/scroll-runtime.ts](packages/contracts/src/scroll-runtime.ts)
- [packages/contracts/src/wait.ts](packages/contracts/src/wait.ts)
- [packages/daemon/src/__tests__/support/command-surface-override-fake.ts](packages/daemon/src/__tests__/support/command-surface-override-fake.ts)
- [packages/daemon/src/__tests__/support/screenshot-runtime-fixture.ts](packages/daemon/src/__tests__/support/screenshot-runtime-fixture.ts)
- [packages/daemon/src/__tests__/support/target-evidence-fixture.ts](packages/daemon/src/__tests__/support/target-evidence-fixture.ts)
- [packages/daemon/src/__tests__/support/touch-command-surface-fake.ts](packages/daemon/src/__tests__/support/touch-command-surface-fake.ts)
- [packages/daemon/src/execution/__tests__/scroll-runtime.test.ts](packages/daemon/src/execution/__tests__/scroll-runtime.test.ts)
- [packages/daemon/src/execution/interaction/internal/interaction-android-escape-dispatch-disclosure.test.ts](packages/daemon/src/execution/interaction/internal/interaction-android-escape-dispatch-disclosure.test.ts)
- [packages/daemon/src/execution/interaction/internal/interaction-capture-disclosure.test.ts](packages/daemon/src/execution/interaction/internal/interaction-capture-disclosure.test.ts)
- [packages/daemon/src/execution/interaction/internal/interaction-common.test.ts](packages/daemon/src/execution/interaction/internal/interaction-common.test.ts)
- [packages/daemon/src/execution/interaction/internal/interaction-dispatch-disclosure.test.ts](packages/daemon/src/execution/interaction/internal/interaction-dispatch-disclosure.test.ts)
- [packages/daemon/src/execution/interaction/internal/interaction-settle-private-ax-route.test.ts](packages/daemon/src/execution/interaction/internal/interaction-settle-private-ax-route.test.ts)
- [packages/daemon/src/execution/interaction/internal/interaction-settle.test.ts](packages/daemon/src/execution/interaction/internal/interaction-settle.test.ts)
- [packages/daemon/src/execution/interaction/internal/interaction-target-evidence.test.ts](packages/daemon/src/execution/interaction/internal/interaction-target-evidence.test.ts)
- [packages/daemon/src/execution/request-dispatch-disclosure.test.ts](packages/daemon/src/execution/request-dispatch-disclosure.test.ts)
- [packages/daemon/src/execution/scroll-movement.ts](packages/daemon/src/execution/scroll-movement.ts)
- [packages/daemon/src/execution/scroll-runtime.ts](packages/daemon/src/execution/scroll-runtime.ts)
- [packages/daemon/src/execution/scroll-until.ts](packages/daemon/src/execution/scroll-until.ts)
- [packages/daemon/src/execution/selector-runtime-target-evidence.test.ts](packages/daemon/src/execution/selector-runtime-target-evidence.test.ts)
- [packages/daemon/src/server/__tests__/request-router-android-modal.test.ts](packages/daemon/src/server/__tests__/request-router-android-modal.test.ts)
- [packages/platform-android/src/__tests__/input-actions.test.ts](packages/platform-android/src/__tests__/input-actions.test.ts)
- [packages/platform-android/src/input-actions.ts](packages/platform-android/src/input-actions.ts)
- [packages/test-kit/src/dispatch-disclosure.fixtures.ts](packages/test-kit/src/dispatch-disclosure.fixtures.ts)
- [src/commands/interaction/runtime/gestures.ts](src/commands/interaction/runtime/gestures.ts)
- [src/commands/interaction/runtime/interactions.test.ts](src/commands/interaction/runtime/interactions.test.ts)
- [src/commands/interaction/runtime/interactions.ts](src/commands/interaction/runtime/interactions.ts)
- [src/commands/interaction/runtime/resolution.test.ts](src/commands/interaction/runtime/resolution.test.ts)
- [src/commands/interaction/runtime/resolution.ts](src/commands/interaction/runtime/resolution.ts)
- [src/commands/interaction/runtime/selector-read-resolution-payload.test.ts](src/commands/interaction/runtime/selector-read-resolution-payload.test.ts)
- [src/commands/interaction/runtime/selector-wait.ts](src/commands/interaction/runtime/selector-wait.ts)
- [src/commands/interaction/runtime/settle-default-quiet.test.ts](src/commands/interaction/runtime/settle-default-quiet.test.ts)
- [src/commands/interaction/runtime/wait-absent.ts](src/commands/interaction/runtime/wait-absent.ts)
- [src/commands/interaction/runtime/wait-polling.test.ts](src/commands/interaction/runtime/wait-polling.test.ts)
- [src/commands/interaction/runtime/wait-polling.ts](src/commands/interaction/runtime/wait-polling.ts)
- [src/commands/interaction/runtime/wait-selector.test.ts](src/commands/interaction/runtime/wait-selector.test.ts)
- [src/commands/interaction/runtime/wait-selector.ts](src/commands/interaction/runtime/wait-selector.ts)
- [src/commands/interaction/runtime/wait-stable.test.ts](src/commands/interaction/runtime/wait-stable.test.ts)
- [src/commands/interaction/runtime/wait-stable.ts](src/commands/interaction/runtime/wait-stable.ts)
- [src/commands/interaction/runtime/wait-text.test.ts](src/commands/interaction/runtime/wait-text.test.ts)
- [src/commands/interaction/runtime/wait-text.ts](src/commands/interaction/runtime/wait-text.ts)

</details>



## Purpose and Scope
This page details daemon-side interaction handling within `agent-device`. It covers how high-level user intents (such as clicking selectors, tapping coordinates, filling text fields, and executing complex scrolls) are parsed, targeted, validated against the ADR 0011 interaction guarantee contract, and dispatched to device runtimes. It also documents reference frames, wait/polling utilities, and pre-action dispatch disclosure.

Sources: `src/commands/interaction/runtime/resolution.ts:34-50]`, `packages/contracts/src/interaction-guarantees.ts:1-28]()

---

## Natural Language Space to Code Entity Space

To bridge abstract automation concepts with the actual codebase implementation, the following diagram and mapping table associate user-facing interaction commands with their corresponding runtime modules and functions.

### Diagram: Natural Language Commands to Daemon Code Entities
```mermaid
graph TD
    NLPress["User Command: Press / Click (@ref or selector)"] --> CodePress["pressCommand / clickCommand \n src/commands/interaction/runtime/interactions.ts"]
    NLFill["User Command: Fill Text Field"] --> CodeFill["fillCommand \n src/commands/interaction/runtime/interactions.ts"]
    NLScroll["User Command: Scroll Direction / Edge / Until"] --> CodeScroll["resolveBoundScrollRuntime \n packages/daemon/src/execution/scroll-runtime.ts"]
    NLWait["User Command: Wait For Selector / Text / Stability"] --> CodeWait["waitForSelector / waitForText \n src/commands/interaction/runtime/wait-selector.ts"]

    CodePress --> Target["resolveInteractionTarget \n src/commands/interaction/runtime/resolution.ts"]
    CodeFill --> Target
    Target --> Guarantees["INTERACTION_GUARANTEES \n packages/contracts/src/interaction-guarantees.ts"]
    Guarantees --> Backend["AgentDeviceBackend / Platform Interactor"]
```
Sources: `src/commands/interaction/runtime/interactions.ts:67-136]`, `src/commands/interaction/runtime/resolution.ts:34-50]`, `packages/contracts/src/interaction-guarantees.ts:30-89]`, `packages/daemon/src/execution/scroll-runtime.ts:103-167]()

| Natural Language Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Press / Click Action** | `pressCommand`, `clickCommand` | `[src/commands/interaction/runtime/interactions.ts:67-76]()` |
| **Fill Text Action** | `fillCommand` | `[src/commands/interaction/runtime/interactions.ts:77-136]()` |
| **Target Resolution** | `resolveInteractionTarget` | `[src/commands/interaction/runtime/resolution.ts:34-50]()` |
| **Scroll Execution** | `resolveBoundScrollRuntime` | `[packages/daemon/src/execution/scroll-runtime.ts:103-167]()` |
| **Interaction Guarantees** | `INTERACTION_GUARANTEES` | `[packages/contracts/src/interaction-guarantees.ts:30-89]()` |

Sources: `[src/commands/interaction/runtime/interactions.ts:67-136]()`, `[src/commands/interaction/runtime/resolution.ts:34-50]`, `[packages/contracts/src/interaction-guarantees.ts:30-89]()`, `[packages/daemon/src/execution/scroll-runtime.ts:103-167]()`

---

## Targeting and Reference Frames

The interaction subsystem supports three primary target kinds defined in `packages/contracts/src/interaction.ts`: `selector`, `ref` (`@ref`), and `point` (`{x, y}`).

### Target Resolution Flow
```mermaid
graph TD
    Start["resolveInteractionTarget"] --> CheckKind{"Target Kind?"}
    CheckKind -- "point" --> PointRes["resolvePointInteractionTarget"]
    CheckKind -- "ref" --> RefRes["resolveRefInteractionTarget"]
    CheckKind -- "selector" --> SelectorRes["resolveSelectorInteractionTarget"]
    PointRes --> PointWarn["resolvePointTargetWarning"]
    SelectorRes --> AttemptRes["attemptSelectorResolution"]
    AttemptRes --> Pipeline["runInteractionPipelineStages"]
    Pipeline --> ReturnResolved["ResolvedInteractionTarget"]
```
Sources: `[src/commands/interaction/runtime/resolution.ts:34-50]()`, `[packages/contracts/src/interaction.ts:11-30]()`

When interacting via raw coordinates (`point`), `resolvePointTargetWarning` checks whether the point falls outside the known viewport or is occluded by the software keyboard (`[src/commands/interaction/runtime/resolution.ts:57-84]()`). For selector and reference targets, resolution evaluates visibility, hierarchy, and bounding boxes using interaction pipeline policies (`[src/commands/interaction/runtime/resolution.ts:124-179]()`).

Sources: `[src/commands/interaction/runtime/resolution.ts:34-179]()`, `[packages/contracts/src/interaction.ts:11-30]()`

---

## Interaction Guarantee Contract (ADR 0011)

Every interaction dispatch path must classify and enforce a strict set of interaction guarantees defined in `INTERACTION_GUARANTEES` (`[packages/contracts/src/interaction-guarantees.ts:30-89]()`). These guarantees ensure behavior across heterogeneous backend implementations (native runner, WebDriver, ADB injection, etc.).

Key guarantees include:
- **`disambiguation`**: Collapses duplicate wrappers only when ancestry chains resolve to the same actionable node (`[packages/contracts/src/interaction-guarantees.ts:31-34]()`).
- **`occlusion`**: Refuses targets covered by another visible element (`[packages/contracts/src/interaction-guarantees.ts:35-36]()`).
- **`keyboardOcclusion`**: Refuses tap points positioned behind the software keyboard (`[packages/contracts/src/interaction-guarantees.ts:37-39]()`).
- **`parentOwnedTouchPoint`**: Selects points outside independently interactive descendants for container taps (`[packages/contracts/src/interaction-guarantees.ts:40-43]()`).
- **`offscreen`**: Ensures the tap point lies inside the root viewport (`[packages/contracts/src/interaction-guarantees.ts:44-46]()`).
- **`targetStability`**: Re-observes the target against the previous action's tree to prevent dispatching on moving UI elements (`[packages/contracts/src/interaction-guarantees.ts:81-88]()`).

Sources: `[packages/contracts/src/interaction-guarantees.ts:30-89]()`

---

## Scroll Runtime and Gesture Plans

Scroll commands (`scroll up`, `scroll down`, `scroll top`, `scroll bottom`, or `--until <selector>`) are managed by the scroll runtime (`[packages/daemon/src/execution/scroll-runtime.ts:103-167]()`). 

### Scroll Admission and Execution Flow
```mermaid
graph TD
    ScrollReq["Daemon Request: scroll down 0.5"] --> Admission["resolveBoundScrollRuntime"]
    Admission --> ParsePlan["resolveScrollRuntimePlan"]
    ParsePlan -- "direction" --> DirectionPlan["executeDirectionScroll"]
    ParsePlan -- "edge" --> EdgePlan["runScrollEdgePasses"]
    ParsePlan -- "until" --> UntilPlan["runScrollUntilVisible"]
    DirectionPlan --> ObserveMovement["observeScrollMovement"]
    EdgePlan --> CaptureEdge["captureScrollEdgeState"]
    UntilPlan --> StuckCheck["scrollSurfaceIsStuck"]
```
Sources: `[packages/daemon/src/execution/scroll-runtime.ts:103-167]()`, `[packages/capture-kit/src/snapshot/scroll-edge-state.ts:72-133]()`

- **Scroll Options & Distances:** `ScrollCommandOptions` accepts either relative amounts (`amount`) or absolute pixels (`pixels`), validated via `assertExclusiveScrollDistanceInputs` (`[packages/contracts/src/scroll-command.ts:33-80]()`).
- **Movement Observation:** Post-gesture surface changes are categorized into `ScrollMovementObservation` values (`'moved'`, `'at-edge'`, `'unchanged'`, `'unobserved'`) (`[packages/contracts/src/scroll-command.ts:31-31]()`).
- **Stuck Detection:** `scrollSurfaceIsStuck` analyzes recent screen fingerprints to detect rubber-banding or unresponsive containers during multi-pass scrolls (`[packages/capture-kit/src/snapshot/scroll-edge-state.ts:127-133]()`).

Sources: `[packages/daemon/src/execution/scroll-runtime.ts:103-167]()`, `[packages/contracts/src/scroll-command.ts:31-80]`, `[packages/capture-kit/src/snapshot/scroll-edge-state.ts:72-133]()`

---

## Touch and Fill Execution Pipeline

Runtime commands like `pressCommand`, `clickCommand`, and `fillCommand` (`[src/commands/interaction/runtime/interactions.ts:67-136]`) orchestrate target resolution, backend invocation, and post-action observation.

```mermaid
graph TD
    Command["clickCommand / fillCommand"] --> PlanObs["planPostActionObservation"]
    PlanObs --> ResolveTgt["resolveInteractionTarget"]
    ResolveTgt --> MovingGate["guardResolvedTargetAgainstMotion"]
    MovingGate --> BackendInvoke["runtime.backend.tap / fill"]
    BackendInvoke --> PostObs["applyPostActionObservation"]
```
Sources: `[src/commands/interaction/runtime/interactions.ts:67-136]()`, `[src/commands/interaction/runtime/resolution.ts:34-50]()`

- **Fill Handling:** `fillCommand` checks if text is provided as a valid string (including empty strings for clearing fields), resolves target coordinates, and verifies input element compatibility (`[src/commands/interaction/runtime/interactions.ts:77-136]()`).
- **Moving-Target Gate:** Before touching the device, `guardResolvedTargetAgainstMotion` ensures the UI has not shifted between capture and dispatch (`[src/commands/interaction/runtime/interactions.ts:163-164]()`).

Sources: `[src/commands/interaction/runtime/interactions.ts:67-136]()`

---

## Wait and Polling Runtimes

Interaction handlers incorporate polling primitives to pause execution until UI conditions are met:
- **Selector Polling:** Waits for an element matching a selector expression to appear or disappear (`src/commands/interaction/runtime/wait-selector.ts`).
- **Text Polling:** Polls the accessibility tree until specific text content is observed (`src/commands/interaction/runtime/wait-text.ts`).
- **Stability Polling:** Waits for the snapshot state to settle and remain invariant across consecutive captures (`src/commands/interaction/runtime/wait-stable.ts`).

Sources: `[src/commands/interaction/runtime/wait-selector.ts]()`, `[src/commands/interaction/runtime/wait-text.ts]`, `[src/commands/interaction/runtime/wait-stable.ts]()`

---

## Dispatch Disclosure and Provenance

To provide complete transparency into how actions are resolved, the daemon attaches pre-action `ResolutionDisclosure` metadata (`[packages/contracts/src/interaction.ts:69-82]()`). This disclosure records provenance (`'unique'`, `'disambiguated'`, `'exact'`, `'label-fallback'`, or `'not-observed'`), ensuring clients and test reporters can inspect tie-breaks and alternative candidate matching without issuing new references (`[packages/contracts/src/interaction.ts:43-82]()`).

Sources: `[packages/contracts/src/interaction.ts:43-82]()`

---

# Page: Lease Registry and Device Leasing

# Lease Registry and Device Leasing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/capture-kit/src/durable-resource-envelope.ts](packages/capture-kit/src/durable-resource-envelope.ts)
- [packages/contracts/src/__tests__/lease-scope.test.ts](packages/contracts/src/__tests__/lease-scope.test.ts)
- [packages/contracts/src/daemon-http.test.ts](packages/contracts/src/daemon-http.test.ts)
- [packages/contracts/src/daemon-http.ts](packages/contracts/src/daemon-http.ts)
- [packages/contracts/src/lease-scope.ts](packages/contracts/src/lease-scope.ts)
- [packages/daemon/src/core/config.ts](packages/daemon/src/core/config.ts)
- [packages/daemon/src/core/session-tenant-scope.ts](packages/daemon/src/core/session-tenant-scope.ts)
- [packages/daemon/src/resources/__tests__/lease-registry.test.ts](packages/daemon/src/resources/__tests__/lease-registry.test.ts)
- [packages/daemon/src/resources/lease-registry-scope.ts](packages/daemon/src/resources/lease-registry-scope.ts)
- [packages/daemon/src/resources/lease-registry.ts](packages/daemon/src/resources/lease-registry.ts)
- [packages/daemon/src/server/request-router.ts](packages/daemon/src/server/request-router.ts)
- [packages/daemon/src/sessions/__tests__/request-admission.test.ts](packages/daemon/src/sessions/__tests__/request-admission.test.ts)
- [packages/daemon/src/sessions/handlers/__tests__/lease.test.ts](packages/daemon/src/sessions/handlers/__tests__/lease.test.ts)
- [packages/daemon/src/sessions/handlers/lease.ts](packages/daemon/src/sessions/handlers/lease.ts)
- [packages/daemon/src/sessions/request-admission.ts](packages/daemon/src/sessions/request-admission.ts)
- [packages/daemon/src/sessions/request-handler-chain.ts](packages/daemon/src/sessions/request-handler-chain.ts)
- [packages/proxy/README.md](packages/proxy/README.md)
- [packages/proxy/src/daemon-proxy.test.ts](packages/proxy/src/daemon-proxy.test.ts)
- [packages/proxy/src/daemon-proxy.ts](packages/proxy/src/daemon-proxy.ts)
- [packages/proxy/src/index.ts](packages/proxy/src/index.ts)
- [src/__tests__/remote-connection-proxy-allocate-by-spec.test.ts](src/__tests__/remote-connection-proxy-allocate-by-spec.test.ts)
- [src/__tests__/remote-connection-proxy-lease-id.test.ts](src/__tests__/remote-connection-proxy-lease-id.test.ts)
- [src/__tests__/remote-connection.fixtures.ts](src/__tests__/remote-connection.fixtures.ts)
- [src/cli/commands/proxy-lease-device.ts](src/cli/commands/proxy-lease-device.ts)
- [src/cli/commands/proxy.ts](src/cli/commands/proxy.ts)
- [src/daemon-client/__tests__/daemon-client-lease-header.test.ts](src/daemon-client/__tests__/daemon-client-lease-header.test.ts)
- [src/daemon-client/__tests__/daemon-client-transport.test.ts](src/daemon-client/__tests__/daemon-client-transport.test.ts)
- [src/daemon-client/daemon-client-rpc.test.ts](src/daemon-client/daemon-client-rpc.test.ts)
- [src/daemon-client/daemon-client-rpc.ts](src/daemon-client/daemon-client-rpc.ts)
- [src/daemon-client/daemon-client-transport.ts](src/daemon-client/daemon-client-transport.ts)
- [src/daemon-composition-credentials.test.ts](src/daemon-composition-credentials.test.ts)
- [test/integration/provider-scenarios/remote-daemon-client.test.ts](test/integration/provider-scenarios/remote-daemon-client.test.ts)
- [test/integration/provider-scenarios/remote-proxy-artifact-tenant.test.ts](test/integration/provider-scenarios/remote-proxy-artifact-tenant.test.ts)
- [test/integration/provider-scenarios/remote-proxy-parity.test.ts](test/integration/provider-scenarios/remote-proxy-parity.test.ts)
- [test/integration/provider-scenarios/remote-proxy-request-diagnostics.test.ts](test/integration/provider-scenarios/remote-proxy-request-diagnostics.test.ts)
- [test/wire-compat/ledger.json](test/wire-compat/ledger.json)
- [test/wire-compat/surface.ts](test/wire-compat/surface.ts)
- [test/wire-compat/wire-mutations.test.ts](test/wire-compat/wire-mutations.test.ts)
- [website/docs/docs/plugins.md](website/docs/docs/plugins.md)
- [website/docs/docs/remote-proxy.md](website/docs/docs/remote-proxy.md)

</details>



The **Lease Registry** and device leasing system manage the lifecycle of exclusive access to physical or virtual devices within the `agent-device` daemon. This subsystem guarantees multi-tenant isolation, prevents resource contention through explicit scoping, and provides automated resource cleanup via heartbeats and session termination [packages/daemon/src/resources/lease-registry.ts]().

---

## Lease Lifecycle

A device lease follows a strictly defined lifecycle managed through the `LeaseRegistry` class and driven by RPC commands (`lease_allocate`, `lease_heartbeat`, `lease_release`) handled in `handleLeaseCommands` [packages/daemon/src/sessions/handlers/lease.ts]().

### 1. Allocation
A lease is created when a client requests exclusive access to a device via `lease_allocate` or implicitly during session startup when a `leaseBackend` or proxy metadata is provided [packages/contracts/src/lease-scope.ts:41](), [packages/daemon/src/sessions/handlers/lease.ts:88](). Clients can supply a deterministic `leaseId` (16 to 128 hex characters) to ensure retry safety [website/docs/docs/remote-proxy.md:52]().

### 2. Heartbeat
To maintain an active lease, clients periodically issue `lease_heartbeat` commands which extend the lease's Time-To-Live (`ttlMs`) window [packages/contracts/src/lease-scope.ts:41](), [packages/daemon/src/sessions/handlers/lease.ts:148](). If a lease's TTL expires without a heartbeat or explicit release, the `LeaseRegistry` triggers backend-specific cleanup [packages/daemon/src/resources/lease-registry.ts]().

### 3. Release
Leases are terminated explicitly via `lease_release`, automatically when a session closes (unless `retainOnClose` is specified), or upon inactivity timeout [website/docs/docs/remote-proxy.md:48](), [packages/daemon/src/sessions/handlers/lease.ts:159](). When a lease ends, any associated sessions opened under that lease are also cleaned up, reporting ended leases back to the caller [website/docs/docs/remote-proxy.md:48](), [packages/daemon/src/sessions/handlers/lease.ts:160]().

**Lease Lifecycle Data Flow (Natural Language to Code Entities)**
```mermaid
sequenceDiagram
    participant C as "AgentDeviceClient"
    participant R as "RequestRouter (request-router.ts)"
    participant H as "handleLeaseCommands (handlers/lease.ts)"
    participant LR as "LeaseRegistry (lease-registry.ts)"
    participant LB as "LeaseLifecycleProvider"

    C->>R: "POST /rpc (lease_allocate)"
    R->>H: "handleLeaseCommands()"
    H->>LR: "allocateLease(scope)"
    LR->>LB: "allocate(lease, context)"
    LB-->>LR: "providerData"
    LR-->>H: "DeviceLease"
    H-->>C: "DaemonResponse (ok: true)"

    loop "Heartbeat Window"
        C->>R: "POST /rpc (lease_heartbeat)"
        R->>H: "handleLeaseCommands()"
        H->>LR: "heartbeatLease(scope)"
    end

    alt "Explicit Release"
        C->>R: "POST /rpc (lease_release)"
        R->>H: "handleLeaseCommands()"
        H->>LR: "getReleaseRequest()"
        LR->>LB: "release(lease)"
        LB-->>LR: "released"
    end
```
Sources: [packages/daemon/src/sessions/handlers/lease.ts:60-173](), [packages/daemon/src/resources/lease-registry.ts](), [packages/contracts/src/lease-scope.ts:41-53]()

---

## Lease Scope and Multi-Tenant Isolation

The leasing subsystem supports multi-tenancy and distributed coordination via `LeaseScope`, which packages tenant identifiers, run IDs, lease backends, and client metadata [packages/contracts/src/lease-scope.ts:27]().

### LeaseScope Fields
- `tenantId`: Isolates leases and sessions per tenant [packages/contracts/src/lease-scope.ts:28]().
- `runId`: Groups related automation runs under a single tenant [packages/contracts/src/lease-scope.ts:29]().
- `leaseId`: Unique identifier for the lease (auto-generated or client-supplied) [packages/contracts/src/lease-scope.ts:30]().
- `leaseTtlMs`: Expiry window in milliseconds [packages/contracts/src/lease-scope.ts:31]().
- `leaseRetainOnClose`: When true, session closure does not automatically release the lease [packages/contracts/src/lease-scope.ts:32]().
- `leaseBackend`: Target platform backend (e.g., `ios-simulator`, `ios-instance`, `android-instance`) [packages/kernel/src/contracts.ts:30-38]().
- `deviceKey`: Specific device identifier or selector bound to the lease [packages/contracts/src/lease-scope.ts:35]().

**Lease Scope Resolution and Daemon Code Integration**
```mermaid
graph TD
    subgraph "Client Request Space"
        Req["DaemonRequest"]
        Flags["CommandFlags"]
    end

    subgraph "Contracts & Scope Space (packages/contracts)"
        LS["leaseScopeFromRequest (lease-scope.ts)"]
        Scope["LeaseScope"]
    end

    subgraph "Daemon Registry Space (packages/daemon)"
        Resolver["resolveLeaseScope (lease-context.ts)"]
        Handler["handleLeaseCommands (handlers/lease.ts)"]
        Registry["LeaseRegistry (lease-registry.ts)"]
    end

    Req --> LS
    Flags --> LS
    LS --> Scope
    Scope --> Resolver
    Resolver --> Handler
    Handler --> Registry
```
Sources: [packages/contracts/src/lease-scope.ts:95-110](), [packages/daemon/src/sessions/handlers/lease.ts:73](), [packages/daemon/src/resources/lease-registry.ts]()

---

## LeaseRegistry Implementation and Request Handlers

The `LeaseRegistry` is instantiated within the daemon environment and acts as the central authority for tracking active leases, enforcing isolation rules, and managing resource locks (`runDeviceMutation`) [packages/daemon/src/sessions/handlers/lease.ts:106](), [packages/daemon/src/resources/lease-registry.ts]().

Key methods provided by `LeaseRegistry`:
- `allocateLease(scope)`: Validates and registers a new lease or returns an existing valid lease on idempotency retries [packages/daemon/src/sessions/__tests__/lease.test.ts:28]().
- `heartbeatLease(scope)`: Updates the last-seen timestamp and extends the TTL for active leases [packages/daemon/src/sessions/handlers/lease.ts:149]().
- `getLease(scope)` / `listActiveLeases()`: Queries active resource allocations [packages/daemon/src/sessions/__tests__/lease.test.ts:80]().

Sources: [packages/daemon/src/resources/lease-registry.ts](), [packages/daemon/src/sessions/handlers/lease.ts:148-173]()

---

## Remote Proxy Leasing and Human Takeover

When running behind a remote proxy (`agent-device proxy`), clients connect over an HTTP tunnel with bearer token authentication [website/docs/docs/remote-proxy.md:8](). 

### Proxy Allocation & Device Binding
In proxy mode, `open` commands transmit `--platform`, `--target`, and `--device` parameters as part of the lease request. The daemon behind the proxy resolves and allocates a matching device dynamically [website/docs/docs/remote-proxy.md:50](). Retries carrying the same tenant, run, client, and lease parameters safely reuse the existing lease without double allocation [website/docs/docs/remote-proxy.md:52]().

### Human Takeover and Control Latches
Remote sessions support a `takeover` command that pauses automated mutations while permitting read-only operations (like snapshots and log streaming) [website/docs/docs/remote-proxy.md:65-71](). 
- State-changing commands executed during an active takeover fail with `DEVICE_IN_USE` and `details.reason: "human_control_active"` [website/docs/docs/remote-proxy.md:69]().
- Holds are managed via `human_control` RPC commands or host-side PUT/DELETE primitives against the daemon loopback listener [website/docs/docs/remote-proxy.md:83-91]().

Sources: [website/docs/docs/remote-proxy.md:8-92](), [packages/daemon/src/sessions/handlers/lease.ts]()

---

# Page: Platform Implementations

# Platform Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/contracts/src/client-system.ts](packages/contracts/src/client-system.ts)
- [packages/contracts/src/device-rotation.ts](packages/contracts/src/device-rotation.ts)
- [packages/contracts/src/facades/device.ts](packages/contracts/src/facades/device.ts)
- [packages/contracts/src/platform-runtime-operations.ts](packages/contracts/src/platform-runtime-operations.ts)
- [packages/contracts/src/platform-runtime-unavailable.test.ts](packages/contracts/src/platform-runtime-unavailable.test.ts)
- [packages/contracts/src/platform-runtime-unavailable.ts](packages/contracts/src/platform-runtime-unavailable.ts)
- [packages/contracts/src/telephony-input.test.ts](packages/contracts/src/telephony-input.test.ts)
- [packages/contracts/src/telephony-input.ts](packages/contracts/src/telephony-input.ts)
- [packages/contracts/src/telephony-runtime.ts](packages/contracts/src/telephony-runtime.ts)
- [packages/platform-android/src/runtime.test.ts](packages/platform-android/src/runtime.test.ts)
- [packages/platform-android/src/runtime.ts](packages/platform-android/src/runtime.ts)
- [packages/platform-apple/src/runtime.test.ts](packages/platform-apple/src/runtime.test.ts)
- [packages/platform-apple/src/runtime.ts](packages/platform-apple/src/runtime.ts)
- [packages/platform-harmonyos/src/runtime.test.ts](packages/platform-harmonyos/src/runtime.test.ts)
- [packages/platform-harmonyos/src/runtime.ts](packages/platform-harmonyos/src/runtime.ts)
- [packages/platform-linux/src/runtime.test.ts](packages/platform-linux/src/runtime.test.ts)
- [packages/platform-linux/src/runtime.ts](packages/platform-linux/src/runtime.ts)
- [packages/platform-vega/src/runtime.test.ts](packages/platform-vega/src/runtime.test.ts)
- [packages/platform-vega/src/runtime.ts](packages/platform-vega/src/runtime.ts)
- [packages/platform-web/src/runtime.test.ts](packages/platform-web/src/runtime.test.ts)
- [packages/platform-web/src/runtime.ts](packages/platform-web/src/runtime.ts)
- [packages/provider-limrun/src/app-log-runtime.test.ts](packages/provider-limrun/src/app-log-runtime.test.ts)
- [packages/provider-limrun/src/app-log-runtime.ts](packages/provider-limrun/src/app-log-runtime.ts)
- [packages/provider-limrun/src/interaction-operations.ts](packages/provider-limrun/src/interaction-operations.ts)
- [packages/provider-webdriver/src/platform-runtime.test.ts](packages/provider-webdriver/src/platform-runtime.test.ts)
- [packages/provider-webdriver/src/platform-runtime.ts](packages/provider-webdriver/src/platform-runtime.ts)
- [packages/session-journal/src/__tests__/session-event-action.test.ts](packages/session-journal/src/__tests__/session-event-action.test.ts)
- [packages/session-journal/src/session-event-action-presentation.ts](packages/session-journal/src/session-event-action-presentation.ts)
- [src/commands/system/index.test.ts](src/commands/system/index.test.ts)
- [src/commands/system/index.ts](src/commands/system/index.ts)
- [src/commands/system/output.ts](src/commands/system/output.ts)
- [src/mcp/__tests__/command-tools-system-schemas.test.ts](src/mcp/__tests__/command-tools-system-schemas.test.ts)
- [src/platform-runtime-gateway.test.ts](src/platform-runtime-gateway.test.ts)
- [src/platform-runtime-gateway.ts](src/platform-runtime-gateway.ts)

</details>



`agent-device` provides a unified automation interface across multiple platforms and providers. The architecture abstracts platform-specific interactions through request-bound platform runtimes (`PlatformRuntimeOperations`), which bridge high-level daemon requests to platform-native automation backends such as `simctl`/`devicectl` for Apple, `adb` for Android, AT-SPI2 for Linux, CDP for Web, `hdc` for HarmonyOS, and runtimes for Amazon Vega OS/TV [packages/contracts/src/platform-runtime-operations.ts:64-95](), [packages/platform-android/src/runtime.ts:1-70](), [packages/platform-web/src/runtime.ts:1-67]().

For details on each specific platform and its runtime mechanics, see the child pages:
- iOS and macOS Platform ([iOS and macOS Platform](#4.1))
- Android Platform ([Android Platform](#4.2))
- Linux, Web, HarmonyOS, and Vega Platforms ([Linux, Web, HarmonyOS, and Vega Platforms](#4.3))
- Native Helpers ([Native Helpers (macOS, Android APKs, Snapshot Bridge)](#4.4))
- Platform Runtime Gateway and Host Kit ([Platform Runtime Gateway and Host Kit](#4.5))

---

## Overview of Supported Platforms

The platform architecture standardizes capabilities through a set of uniform runtime operation contracts (`PlatformRuntimeOperations`) managed by platform-specific owners (`PlatformRuntimeOwner`) [packages/contracts/src/platform-runtime-operations.ts:64-95](), [packages/contracts/src/platform-runtime.ts:34-47](). 

The table below outlines the primary platform families, their supported targets, and their execution backends:

| Platform Family | Target Kinds | Primary Tooling / Backend | Runtime Module / Owner |
| :--- | :--- | :--- | :--- |
| **Apple** (`apple`) | Mobile, TV, Desktop, Watch, Vision | `simctl`, `devicectl`, XCTest runner, Accessibility APIs | `createApplePlatformRuntime` [packages/platform-apple/src/runtime.ts]() |
| **Android** (`android`) | Mobile, TV, Foldable | `adb`, UIAutomator, helper APKs | `createAndroidPlatformRuntime` [packages/platform-android/src/runtime.ts:1-70]() |
| **Web** (`web`) | Browser / Desktop | Chrome DevTools Protocol (`agent-browser`) | `createWebPlatformRuntime` [packages/platform-web/src/runtime.ts:1-68]() |
| **Linux** (`linux`) | Desktop | AT-SPI2 D-Bus accessibility bridge | `createLinuxPlatformRuntime` [packages/platform-linux/src/runtime.ts]() |
| **HarmonyOS** (`harmonyos`) | Mobile, TV | `hdc` (HarmonyOS Device Connector) | `createHarmonyOSPlatformRuntime` [packages/platform-harmonyos/src/runtime.ts]() |
| **Vega / TV** (`vega`) | TV / Embedded | Vega OS remote protocols and runtimes | `createVegaPlatformRuntime` [packages/platform-vega/src/runtime.ts]() |

Sources: [packages/contracts/src/platform-runtime-operations.ts:64-95](), [packages/platform-android/src/runtime.ts:1-70](), [packages/platform-web/src/runtime.ts:1-68]()

---

## Platform Runtime Gateway

The platform gateway (`createComposedPlatformRuntimeGateway`) dynamically resolves and loads the appropriate platform runtime module based on device parameters and capabilities [src/platform-runtime-gateway.ts](). It ensures lazy initialization of platform drivers, verifying whether operations are available via local toolchains or provider runtimes [src/platform-runtime-gateway.test.ts:30-127]().

```mermaid
graph TD
  subgraph "Gateway Space"
    Gateway["createComposedPlatformRuntimeGateway (src/platform-runtime-gateway.ts)"]
    Inspect["inspectFacts(device)"]
    Bind["bind(intent, scope)"]
  end

  subgraph "Code Entity Space"
    AppleRuntime["createApplePlatformRuntime (packages/platform-apple/src/runtime.ts)"]
    AndroidRuntime["createAndroidPlatformRuntime (packages/platform-android/src/runtime.ts)"]
    WebRuntime["createWebPlatformRuntime (packages/platform-web/src/runtime.ts)"]
    WebDriverOwner["createWebDriverPlatformRuntimeOwner (packages/provider-webdriver/src/platform-runtime.ts)"]
  end

  Gateway --> Inspect
  Gateway --> Bind
  Inspect -- "platform: apple" --> AppleRuntime
  Inspect -- "platform: android" --> AndroidRuntime
  Inspect -- "platform: web" --> WebRuntime
  Inspect -- "provider mode" --> WebDriverOwner
```
Sources: [src/platform-runtime-gateway.ts](), [src/platform-runtime-gateway.test.ts:30-127](), [packages/provider-webdriver/src/platform-runtime.ts:1-51]()

---

## Capability Admittance and Unavailability

Each platform runtime explicitly declares its operation facts (`RuntimeFacts`), classifying every supported or unsupported action (e.g., screenshot capture, gesture execution, text input, navigation) with reasons such as `unsupported-platform-leaf`, `unsupported-device-kind`, or `unsupported-provider-mode` [packages/contracts/src/platform-runtime-unavailable.ts:35-79](), [packages/platform-android/src/runtime.ts:71-138](), [packages/platform-web/src/runtime.ts:68-140]().

```mermaid
graph LR
  subgraph "Natural Language Space"
    CheckCap["'Is screen recording supported on this target?'"]
  end

  subgraph "Code Entity Space"
    RuntimeFacts["RuntimeFacts (packages/contracts/src/platform-runtime.ts)"]
    AndroidFacts["androidRuntimeFacts (packages/platform-android/src/runtime.ts)"]
    WebFacts["webLifecycleFacts (packages/platform-web/src/runtime.ts)"]
    Unavailable["unavailableFact (packages/contracts/src/platform-runtime-unavailable.ts)"]
  end

  CheckCap --> RuntimeFacts
  RuntimeFacts --> AndroidFacts
  RuntimeFacts --> WebFacts
  AndroidFacts --> Unavailable
  WebFacts --> Unavailable
```
Sources: [packages/contracts/src/platform-runtime.ts:34-47](), [packages/contracts/src/platform-runtime-unavailable.ts:35-79](), [packages/platform-android/src/runtime.ts:71-138](), [packages/platform-web/src/runtime.ts:68-140]()

---

## Child Page References

- For iOS and macOS automation details, see [iOS and macOS Platform](#4.1).
- For Android ADB transport and execution details, see [Android Platform](#4.2).
- For Linux, Web, HarmonyOS, and Vega platforms, see [Linux, Web, HarmonyOS, and Vega Platforms](#4.3).
- For native helpers (`macos-helper`, snapshot APKs), see [Native Helpers (macOS, Android APKs, Snapshot Bridge)](#4.4).
- For the platform runtime gateway and host primitives, see [Platform Runtime Gateway and Host Kit](#4.5).

---

# Page: iOS and macOS Platform

# iOS and macOS Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/smoke-ios-run/action.yml](.github/actions/smoke-ios-run/action.yml)
- [contracts/fixtures/screenshot-crop-geometry.json](contracts/fixtures/screenshot-crop-geometry.json)
- [packages/capture-kit/src/snapshot-rect-projection.test.ts](packages/capture-kit/src/snapshot-rect-projection.test.ts)
- [packages/contracts/src/client-settings.ts](packages/contracts/src/client-settings.ts)
- [packages/contracts/src/interactor-types.ts](packages/contracts/src/interactor-types.ts)
- [packages/contracts/src/settings-catalog.ts](packages/contracts/src/settings-catalog.ts)
- [packages/contracts/src/settings.test.ts](packages/contracts/src/settings.test.ts)
- [packages/contracts/src/settings.ts](packages/contracts/src/settings.ts)
- [packages/daemon/src/__tests__/support/snapshot-runtime-fixture.ts](packages/daemon/src/__tests__/support/snapshot-runtime-fixture.ts)
- [packages/daemon/src/execution/__tests__/screenshot-crop-target.test.ts](packages/daemon/src/execution/__tests__/screenshot-crop-target.test.ts)
- [packages/daemon/src/execution/handlers/__tests__/snapshot-settings-handler.test.ts](packages/daemon/src/execution/handlers/__tests__/snapshot-settings-handler.test.ts)
- [packages/daemon/src/execution/screenshot-crop-target.ts](packages/daemon/src/execution/screenshot-crop-target.ts)
- [packages/daemon/src/execution/screenshot-runtime-execution.test.ts](packages/daemon/src/execution/screenshot-runtime-execution.test.ts)
- [packages/daemon/src/execution/screenshot-runtime.ts](packages/daemon/src/execution/screenshot-runtime.ts)
- [packages/daemon/src/sessions/handlers/session-prepare.ts](packages/daemon/src/sessions/handlers/session-prepare.ts)
- [packages/host-kit/src/internal/diagnostics.test.ts](packages/host-kit/src/internal/diagnostics.test.ts)
- [packages/host-kit/src/internal/diagnostics.ts](packages/host-kit/src/internal/diagnostics.ts)
- [packages/host-kit/src/internal/exec-trace.test.ts](packages/host-kit/src/internal/exec-trace.test.ts)
- [packages/host-kit/src/internal/exec-trace.ts](packages/host-kit/src/internal/exec-trace.ts)
- [packages/host-kit/src/internal/exec.test.ts](packages/host-kit/src/internal/exec.test.ts)
- [packages/host-kit/src/internal/exec.ts](packages/host-kit/src/internal/exec.ts)
- [packages/maestro/package.json](packages/maestro/package.json)
- [packages/platform-android/src/__tests__/settings.test.ts](packages/platform-android/src/__tests__/settings.test.ts)
- [packages/platform-android/src/deployment/native.ts](packages/platform-android/src/deployment/native.ts)
- [packages/platform-android/src/deployment/runtime.ts](packages/platform-android/src/deployment/runtime.ts)
- [packages/platform-android/src/settings.ts](packages/platform-android/src/settings.ts)
- [packages/platform-apple/src/core/__tests__/app-settings.test.ts](packages/platform-apple/src/core/__tests__/app-settings.test.ts)
- [packages/platform-apple/src/core/__tests__/apple-core-stub-helpers.ts](packages/platform-apple/src/core/__tests__/apple-core-stub-helpers.ts)
- [packages/platform-apple/src/core/__tests__/physical-device-control.test.ts](packages/platform-apple/src/core/__tests__/physical-device-control.test.ts)
- [packages/platform-apple/src/core/__tests__/screenshot.test.ts](packages/platform-apple/src/core/__tests__/screenshot.test.ts)
- [packages/platform-apple/src/core/__tests__/simctl-settings.test.ts](packages/platform-apple/src/core/__tests__/simctl-settings.test.ts)
- [packages/platform-apple/src/core/__tests__/simulator.test.ts](packages/platform-apple/src/core/__tests__/simulator.test.ts)
- [packages/platform-apple/src/core/app-settings.ts](packages/platform-apple/src/core/app-settings.ts)
- [packages/platform-apple/src/core/physical-device-control.ts](packages/platform-apple/src/core/physical-device-control.ts)
- [packages/platform-apple/src/core/physical-device-screenshot.ts](packages/platform-apple/src/core/physical-device-screenshot.ts)
- [packages/platform-apple/src/core/screenshot.ts](packages/platform-apple/src/core/screenshot.ts)
- [packages/platform-apple/src/core/settings-text-size.ts](packages/platform-apple/src/core/settings-text-size.ts)
- [packages/platform-apple/src/core/simctl-settings.ts](packages/platform-apple/src/core/simctl-settings.ts)
- [packages/platform-apple/src/core/simulator.ts](packages/platform-apple/src/core/simulator.ts)
- [packages/platform-apple/src/lifecycle-prepare-diagnostics.test.ts](packages/platform-apple/src/lifecycle-prepare-diagnostics.test.ts)
- [packages/platform-apple/src/lifecycle.ts](packages/platform-apple/src/lifecycle.ts)
- [packages/platform-apple/src/os/macos/helper-build.test.ts](packages/platform-apple/src/os/macos/helper-build.test.ts)
- [packages/platform-apple/src/readiness/runtime.test.ts](packages/platform-apple/src/readiness/runtime.test.ts)
- [packages/platform-apple/src/readiness/runtime.ts](packages/platform-apple/src/readiness/runtime.ts)
- [packages/platform-apple/src/runner/runner-sequence.ts](packages/platform-apple/src/runner/runner-sequence.ts)
- [packages/platform-apple/src/shutdown/runtime.test.ts](packages/platform-apple/src/shutdown/runtime.test.ts)
- [packages/platform-apple/src/shutdown/runtime.ts](packages/platform-apple/src/shutdown/runtime.ts)
- [packages/platform-apple/src/simulator-state.ts](packages/platform-apple/src/simulator-state.ts)
- [packages/provider-limrun/package.json](packages/provider-limrun/package.json)
- [packages/provider-limrun/src/client-options.test.ts](packages/provider-limrun/src/client-options.test.ts)
- [packages/provider-limrun/src/ios-settings.test.ts](packages/provider-limrun/src/ios-settings.test.ts)
- [packages/provider-limrun/src/ios-settings.ts](packages/provider-limrun/src/ios-settings.ts)
- [packages/provision-kit/package.json](packages/provision-kit/package.json)
- [src/commands/capture/screenshot.ts](src/commands/capture/screenshot.ts)
- [src/commands/capture/settings.test.ts](src/commands/capture/settings.test.ts)
- [src/commands/capture/settings.ts](src/commands/capture/settings.ts)
- [src/commands/schema/cli-help-command-usage.test.ts](src/commands/schema/cli-help-command-usage.test.ts)
- [src/core/interactors/android.ts](src/core/interactors/android.ts)

</details>



The `agent-device` codebase provides comprehensive automation for Apple platforms, covering iOS (Simulators and Physical Devices), tvOS, and macOS. The implementation leverages a combination of native Apple CLI tools (`simctl`, `devicectl`, `xcrun`) and a specialized XCTest-based runner to provide deep inspection and interaction capabilities.

As a parent page, this section offers a high-level overview of Apple platform automation. For deep technical implementation details, refer to the child pages:
- **[iOS XCTest Runner](#4.1.1)**
- **[iOS Snapshot Capture Strategy](#4.1.2)**
- **[Alerts and System Modals (Apple)](#4.1.3)**

---

## App Lifecycle and Resolution

The platform handles app installation, launching, and termination across different Apple targets. Application management is coordinated through platform runtime operations and lifecycle bindings [packages/platform-apple/src/lifecycle.ts:62-114]().

- **`prepareApplicationOpen` / `openApplication`**: Manages pre-warming, runtime hints, and app startup sequences [packages/platform-apple/src/lifecycle.ts:78-98]().
- **`closeApplication`**: Terminates running applications using native tooling or runner protocols [packages/platform-apple/src/lifecycle.ts:99-106]().

Sources: [packages/platform-apple/src/lifecycle.ts:62-114]()

---

## Device Discovery and Management

Device discovery is unified under a selector-based system that differentiates between physical hardware and virtual simulators. The system manages simulator boot states, device UDIDs, and environment provisioning via host-kit execution primitives [packages/host-kit/src/internal/exec.ts:160-168]().

### Simulator and Physical Tooling
- **`simctl`**: Used for simulator management (boot, install, screenshot, status bar overrides) [packages/platform-apple/src/core/app-settings.ts:104-164]().
- **`devicectl`**: Addresses modern iOS physical device connectivity and interaction [packages/platform-apple/src/core/app-settings.ts:1-41]().

Sources: [packages/host-kit/src/internal/exec.ts:160-168](), [packages/platform-apple/src/core/app-settings.ts:104-164]()

---

## Screenshot Pipeline with Fallback

Capturing screenshots on Apple platforms involves a multi-tiered pipeline supporting cropping, scaling, status bar normalization, and backend selection [src/commands/capture/screenshot.ts:31-50]().

- **Capture Options**: Supports pixel density scaling, fullscreen captures, stabilization, and surface targeting [src/commands/capture/screenshot.ts:39-48]().
- **Status Bar Normalization**: Cleans simulator status bars for deterministic visual output [packages/platform-apple/src/core/app-settings.ts:107-136]().

Sources: [src/commands/capture/screenshot.ts:31-50](), [packages/platform-apple/src/core/app-settings.ts:107-136]()

---

## Settings, Permissions, and Biometrics

The platform provides deep integration with system-level settings, permission grants, appearance toggles, and biometric simulation [packages/platform-apple/src/core/app-settings.ts:62-168]().

- **Settings Operations**: Handles settings such as `appearance`, `permission`, `location`, `wifi`, `airplane`, `text-size`, `clear-app-state`, and `reset-keychain` [packages/platform-apple/src/core/app-settings.ts:46-59]().
- **Biometrics**: Simulates FaceID and TouchID match/non-match and enrollment changes via `simctl spawn` notifications [packages/platform-apple/src/core/__tests__/app-settings.test.ts:85-94]().

Sources: [packages/platform-apple/src/core/app-settings.ts:62-168](), [packages/platform-apple/src/core/__tests__/app-settings.test.ts:85-94]()

---

## Code Entity Map: Apple Automation

The following diagram bridges natural language intents to code entities within the Apple platform packages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        direction LR
        A["'Open Application'"]
        B["'Capture Screenshot'"]
        C["'Update iOS Setting'"]
    end

    subgraph "Code Entity Space (packages/platform-apple/)"
        A -->|"bindAppleApplicationLifecycle()"| LIFECYCLE["lifecycle.ts"]
        B -->|"captureSimulatorScreenshotWithFallback()"| SCREEN["core/screenshot.ts"]
        C -->|"setIosSetting()"| SETTINGS["core/app-settings.ts"]

        LIFECYCLE -->|"runSimctlForDevice()"| SIMCTL["core/simctl.ts"]
        SETTINGS -->|"applySimctlSetting()"| SIMSET["core/simctl-settings.ts"]
    end

    subgraph "External Tool Space"
        SIMCTL --> XC["xcrun simctl"]
        SIMSET --> XC
    end
```
Sources: [packages/platform-apple/src/lifecycle.ts:62-114](), [packages/platform-apple/src/core/app-settings.ts:62-168]()

---

## Platform Architecture Overview

```mermaid
sequenceDiagram
    participant D as Daemon (TS)
    participant L as bindAppleApplicationLifecycle (TS)
    participant S as simctl / devicectl
    participant R as XCTest Runner

    D->>L: prepareApplicationOpen() / openApplication()
    L->>S: ensureBootedSimulator() / launch app
    S-->>L: Launch Confirmed
    
    rect "Runner Interaction & Snapshot"
        D->>R: dispatchAppleOpen() / XCTest Command
        R-->>D: Execution Result / Snapshot Tree
    end
```
Sources: [packages/platform-apple/src/lifecycle.ts:78-106](), [packages/platform-apple/src/core/app-settings.ts:75-76]()

---

## Detailed Subsystems (Child Pages)

For comprehensive technical documentation, refer to the child pages:
- **[iOS XCTest Runner](#4.1.1)** — Details the `AgentDeviceRunner` lifecycle, xctestrun artifacts, command execution pipeline, text entry, and gesture synthesis.
- **[iOS Snapshot Capture Strategy](#4.1.2)** — Covers snapshot capture plans, multi-backend chains (recursive tree, query sweep, private AX), presentation projection, and visibility folding.
- **[Alerts and System Modals (Apple)](#4.1.3)** — Explains alert detection, button choice contracts, blocking system modal resolution, and launch confirmations.

---

# Page: iOS XCTest Runner

# iOS XCTest Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apple/runner/AgentDeviceRunner/AgentDeviceRunner/AgentDeviceRunnerApp.m](apple/runner/AgentDeviceRunner/AgentDeviceRunner/AgentDeviceRunnerApp.m)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAppScreenCapture.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAppScreenCapture.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedGesture.h](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedGesture.h)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedGesture.m](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedGesture.m)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedTextEntry.h](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedTextEntry.h)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedTextEntry.m](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedTextEntry.m)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+GestureExecution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+GestureExecution.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Keyboard.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Keyboard.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Navigation.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Navigation.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+ScrollDragExecution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+ScrollDragExecution.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SequenceExecution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SequenceExecution.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedCommitDeadline.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedCommitDeadline.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedGesturePolicy.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedGesturePolicy.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedInteraction.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedInteraction.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntry.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntry.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntryFocus.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntryFocus.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntryReadiness.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntryReadiness.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextInputProbe.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextInputProbe.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextTyping.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextTyping.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TypeExecution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TypeExecution.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerXCTestEventBridge.h](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerXCTestEventBridge.h)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerXCTestEventBridge.m](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerXCTestEventBridge.m)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+CommandExecutionTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+CommandExecutionTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+CoordinateTextEntryTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+CoordinateTextEntryTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+InteractionTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+InteractionTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+NavigationTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+NavigationTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SequenceExecutionTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SequenceExecutionTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedCommitDeadlineTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedCommitDeadlineTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedGesturePolicyTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedGesturePolicyTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedTextEntryTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedTextEntryTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextEntryLatencyTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextEntryLatencyTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextEntryPolicyTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextEntryPolicyTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextInputProbeTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextInputProbeTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextTypingTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextTypingTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+XCTestEventBridgeTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+XCTestEventBridgeTests.swift)
- [docs/evidence/ios-e2e-engine-pr1236-2026-10-19.md](docs/evidence/ios-e2e-engine-pr1236-2026-10-19.md)
- [docs/evidence/ios-fill-clear-latency-2026-10-19.json](docs/evidence/ios-fill-clear-latency-2026-10-19.json)
- [docs/evidence/ios-other-paths-latency-2026-10-19.json](docs/evidence/ios-other-paths-latency-2026-10-19.json)
- [docs/evidence/ios-other-paths-latency-2026-10-19.md](docs/evidence/ios-other-paths-latency-2026-10-19.md)
- [docs/evidence/ios-text-daemon-latency-2026-10-19.json](docs/evidence/ios-text-daemon-latency-2026-10-19.json)
- [docs/evidence/ios-text-daemon-latency-2026-10-19.md](docs/evidence/ios-text-daemon-latency-2026-10-19.md)
- [packages/capture-kit/src/png-worker-client-unavailable.test.ts](packages/capture-kit/src/png-worker-client-unavailable.test.ts)
- [packages/capture-kit/src/png-worker-client.test.ts](packages/capture-kit/src/png-worker-client.test.ts)
- [packages/capture-kit/src/png-worker-client.ts](packages/capture-kit/src/png-worker-client.ts)
- [packages/capture-kit/src/png-worker.test.ts](packages/capture-kit/src/png-worker.test.ts)
- [packages/capture-kit/src/png-worker.ts](packages/capture-kit/src/png-worker.ts)
- [packages/platform-apple/src/core/runner-host.ts](packages/platform-apple/src/core/runner-host.ts)
- [packages/platform-apple/src/core/runner-owner-state.ts](packages/platform-apple/src/core/runner-owner-state.ts)
- [packages/platform-apple/src/runner-owner-facade.ts](packages/platform-apple/src/runner-owner-facade.ts)
- [packages/platform-apple/src/runner/__tests__/apple-toolchain-fixtures.ts](packages/platform-apple/src/runner/__tests__/apple-toolchain-fixtures.ts)
- [packages/platform-apple/src/runner/__tests__/runner-adoption.test.ts](packages/platform-apple/src/runner/__tests__/runner-adoption.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-artifact-env.test.ts](packages/platform-apple/src/runner/__tests__/runner-artifact-env.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-artifact-phase-budget.test.ts](packages/platform-apple/src/runner/__tests__/runner-artifact-phase-budget.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-artifact-start-admission.test.ts](packages/platform-apple/src/runner/__tests__/runner-artifact-start-admission.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-cache-metadata.test.ts](packages/platform-apple/src/runner/__tests__/runner-cache-metadata.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-cache-retention.test.ts](packages/platform-apple/src/runner/__tests__/runner-cache-retention.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-cache.test.ts](packages/platform-apple/src/runner/__tests__/runner-cache.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-client-prewarm.test.ts](packages/platform-apple/src/runner/__tests__/runner-client-prewarm.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-client.test.ts](packages/platform-apple/src/runner/__tests__/runner-client.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-command-recovery.test.ts](packages/platform-apple/src/runner/__tests__/runner-command-recovery.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-command-traits.test.ts](packages/platform-apple/src/runner/__tests__/runner-command-traits.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-disposal.test.ts](packages/platform-apple/src/runner/__tests__/runner-disposal.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-lease-claim-takeover.test.ts](packages/platform-apple/src/runner/__tests__/runner-lease-claim-takeover.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-lifecycle-prepare-artifact.test.ts](packages/platform-apple/src/runner/__tests__/runner-lifecycle-prepare-artifact.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-lifecycle-readiness-preflight.test.ts](packages/platform-apple/src/runner/__tests__/runner-lifecycle-readiness-preflight.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-session-fixtures.ts](packages/platform-apple/src/runner/__tests__/runner-session-fixtures.ts)
- [packages/platform-apple/src/runner/__tests__/runner-session-lifecycle.test.ts](packages/platform-apple/src/runner/__tests__/runner-session-lifecycle.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-session-types.test.ts](packages/platform-apple/src/runner/__tests__/runner-session-types.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-session.test.ts](packages/platform-apple/src/runner/__tests__/runner-session.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-source.test.ts](packages/platform-apple/src/runner/__tests__/runner-source.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-start-budget.test.ts](packages/platform-apple/src/runner/__tests__/runner-start-budget.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-startup-transport.test.ts](packages/platform-apple/src/runner/__tests__/runner-startup-transport.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-toolchain-probe.test.ts](packages/platform-apple/src/runner/__tests__/runner-toolchain-probe.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-xctestrun.test.ts](packages/platform-apple/src/runner/__tests__/runner-xctestrun.test.ts)
- [packages/platform-apple/src/runner/apple-runner-platform.ts](packages/platform-apple/src/runner/apple-runner-platform.ts)
- [packages/platform-apple/src/runner/host.ts](packages/platform-apple/src/runner/host.ts)
- [packages/platform-apple/src/runner/runner-adoption.ts](packages/platform-apple/src/runner/runner-adoption.ts)
- [packages/platform-apple/src/runner/runner-artifact-env.ts](packages/platform-apple/src/runner/runner-artifact-env.ts)
- [packages/platform-apple/src/runner/runner-artifact.ts](packages/platform-apple/src/runner/runner-artifact.ts)
- [packages/platform-apple/src/runner/runner-cache-metadata.ts](packages/platform-apple/src/runner/runner-cache-metadata.ts)
- [packages/platform-apple/src/runner/runner-cache.ts](packages/platform-apple/src/runner/runner-cache.ts)
- [packages/platform-apple/src/runner/runner-client.ts](packages/platform-apple/src/runner/runner-client.ts)
- [packages/platform-apple/src/runner/runner-command-recovery.ts](packages/platform-apple/src/runner/runner-command-recovery.ts)
- [packages/platform-apple/src/runner/runner-command-traits.ts](packages/platform-apple/src/runner/runner-command-traits.ts)
- [packages/platform-apple/src/runner/runner-disposal.ts](packages/platform-apple/src/runner/runner-disposal.ts)
- [packages/platform-apple/src/runner/runner-lease.ts](packages/platform-apple/src/runner/runner-lease.ts)
- [packages/platform-apple/src/runner/runner-lifecycle.ts](packages/platform-apple/src/runner/runner-lifecycle.ts)
- [packages/platform-apple/src/runner/runner-process-launch.ts](packages/platform-apple/src/runner/runner-process-launch.ts)
- [packages/platform-apple/src/runner/runner-session-types.ts](packages/platform-apple/src/runner/runner-session-types.ts)
- [packages/platform-apple/src/runner/runner-session.ts](packages/platform-apple/src/runner/runner-session.ts)
- [packages/platform-apple/src/runner/runner-source.ts](packages/platform-apple/src/runner/runner-source.ts)
- [packages/platform-apple/src/runner/runner-start-budget.ts](packages/platform-apple/src/runner/runner-start-budget.ts)
- [packages/platform-apple/src/runner/runner-toolchain-probe.ts](packages/platform-apple/src/runner/runner-toolchain-probe.ts)
- [packages/platform-apple/src/runner/runner-xctestrun.ts](packages/platform-apple/src/runner/runner-xctestrun.ts)
- [packages/platform-apple/src/system-surface-presence.test.ts](packages/platform-apple/src/system-surface-presence.test.ts)
- [packages/platform-apple/src/system-surface-presence.ts](packages/platform-apple/src/system-surface-presence.ts)

</details>



The **AgentDeviceRunner** is a native iOS/macOS XCTest bundle that serves as the primary automation engine for Apple platforms. It bypasses the limitations of standard `simctl` or `devicectl` by maintaining a persistent HTTP-based command session within an XCUITest process. This allows for sub-second interaction latency, advanced gesture synthesis, and high-fidelity accessibility snapshots.

## Runner Architecture and Lifecycle

The runner operates as a client-server system where the TypeScript daemon acts as the client and the `xcodebuild` process (running the `AgentDeviceRunnerUITests` target) acts as the server.

### TypeScript Runner Client
The runner client coordinates command execution, session lifecycle management, and host-capability integration [packages/platform-apple/src/runner/host.ts:22-35]().

### Runner Session Management
Sessions are managed via `ensureRunnerSession`, which utilizes a keyed lock per device to prevent race conditions during startup [packages/platform-apple/src/runner/runner-session.ts:98-105]().

**Runner Startup Sequence:**
1.  **Lease Acquisition**: Ensures no other `agent-device` instance is using the device [packages/platform-apple/src/runner/runner-session.ts:142-145]().
2.  **Artifact Preparation**: Validates or builds the `.xctestrun` file via `ensureXctestrunArtifact` [packages/platform-apple/src/runner/runner-session.ts:20-25]().
3.  **Process Launch**: Executes `xcodebuild` test runner processes through `launchRunnerProcess` [packages/platform-apple/src/runner/runner-session.ts:78]().

### Runner Session Flow
The following diagram illustrates the relationship between the TypeScript `RunnerSession` and native process spawning.

**Natural Language to Code Entity Mapping: Session Lifecycle**
```mermaid
sequenceDiagram
    participant D as "ensureRunnerSession()"
    participant S as "runner-session.ts"
    participant A as "runner-artifact.ts"
    participant X as "xcodebuild"

    D->>S: "ensureRunnerSession(device, options)"
    S->>A: "ensureXctestrunArtifact()"
    A->>X: "runCmdStreaming(xcodebuild)"
    X-->>S: "Runner Process Ready"
```
Sources: [packages/platform-apple/src/runner/runner-session.ts:102-145](), [packages/platform-apple/src/runner/runner-artifact.ts:31-54]()

---

## Artifact Management and xctestrun

The runner relies on a pre-compiled `.xctestrun` artifact to avoid the overhead of building the project during every session [packages/platform-apple/src/runner/runner-artifact.ts:31-54]().

-   **Caching**: Managed through cache metadata and derived path resolution utilities [packages/platform-apple/src/runner/runner-artifact.ts:39-43]().
-   **Environment Injection**: `prepareXctestrunWithEnv` clones base artifacts and injects runtime environment variables [packages/platform-apple/src/runner/runner-artifact.ts:67]().

Sources: [packages/platform-apple/src/runner/runner-artifact.ts:31-67]()

---

## RunnerLease and Process Isolation

To prevent multiple `xcodebuild` instances from colliding on the same physical or simulated device, the runner implements a `RunnerLease` system [packages/platform-apple/src/runner/runner-lease.ts:46-51]().

-   **Lease Locking**: `withRunnerLeaseLock` coordinates exclusive access per device ID [packages/platform-apple/src/runner/runner-session.ts:49-51]().
-   **Cleanup Adapters**: `runnerLeaseCleanupAdapter` handles stale lease releases and process termination [packages/platform-apple/src/runner/runner-disposal.ts:62]().

Sources: [packages/platform-apple/src/runner/runner-session.ts:46-51](), [packages/platform-apple/src/runner/runner-lease.ts:46-51](), [packages/platform-apple/src/runner/runner-disposal.ts:59-66]()

---

## Command Execution Pipeline and Text Entry

Commands are dispatched from TypeScript as JSON payloads over TCP/HTTP. Native text entry and typing pipelines manage focus, readiness, clearing, and character synthesis [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntry.swift:3-12]().

### Text Entry and Synthesis Pipeline
Text entry uses either standard XCUICoordinate interactions or the private XCTest synthesis path [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift:36-63]().
-   **Synthesizer Protocol**: `TextEntrySynthesizing` declares `enterText(app:text:replacingExistingText:)` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift:28-34]().
-   **Private Synthesizer**: `PrivateXCTestTextEntrySynthesizer` wraps `RunnerSynthesizedTextEntry` for direct key injection [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift:36-63]().

**Natural Language to Code Entity Mapping: Text Entry & Gesture Execution**
```mermaid
graph TD
    subgraph TS_Space ["TypeScript Host Space"]
        RC["runIosRunnerCommand()"]
    end

    subgraph Native_Space ["Native XCTest Space"]
        TTR["typeTextReliably()"]
        SYNTH["PrivateXCTestTextEntrySynthesizer"]
        RSTE["RunnerSynthesizedTextEntry"]
        GEST["performCoordinateBackGesture()"]
    end

    RC --> TTR
    TTR --> SYNTH
    SYNTH --> RSTE
    RC --> GEST
```
Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextTyping.swift:7-16](), [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift:28-63](), [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift:76-83]()

Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntry.swift:3-50](), [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift:28-63](), [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextTyping.swift:7-16]()

---

## Gesture Synthesis and Interaction Handling

Gestures and interactions are handled via helper methods supporting coordinate targets, drag profiles, and element filtering [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift:15-83]().

-   **Drag Profiles**: `scrollDragProfile` determines whether to use `.controlledScroll` or `.fastSwipe` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift:25-29]().
-   **Selector Matching**: `findElement` resolves element candidates against selectors with optional non-hittable fallbacks [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift:150-202]().

Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift:15-202]()

---

# Page: iOS Snapshot Capture Strategy

# iOS Snapshot Capture Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+MainThreadWork.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+MainThreadWork.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+ScreenRecorder.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+ScreenRecorder.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotAcquisition.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotAcquisition.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotExecution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotExecution.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SystemModal.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SystemModal.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TvRemote.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TvRemote.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+MainThreadWorkTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+MainThreadWorkTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+RecordingTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+RecordingTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotAcquisitionTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotAcquisitionTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotCapturePlanOccupancyTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotCapturePlanOccupancyTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotPresentationConformanceTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotPresentationConformanceTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotPresentationTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotPresentationTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotVisibilityFoldTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotVisibilityFoldTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TransportTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TransportTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TvRemoteTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TvRemoteTests.swift)
- [apple/runner/README.md](apple/runner/README.md)
- [apple/snapshot-bridge/README.md](apple/snapshot-bridge/README.md)
- [apple/snapshot-bridge/SnapshotBridgeRuntime.m](apple/snapshot-bridge/SnapshotBridgeRuntime.m)
- [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotModels.swift](apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotModels.swift)
- [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotPresentation.swift](apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotPresentation.swift)
- [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotPresentationProjection.swift](apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotPresentationProjection.swift)
- [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotVisibilityFold.swift](apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotVisibilityFold.swift)
- [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotVisibilityFoldProjection.swift](apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotVisibilityFoldProjection.swift)
- [apple/snapshot-presentation/Tests/AgentDeviceSnapshotPresentationTests/ConformanceTests.swift](apple/snapshot-presentation/Tests/AgentDeviceSnapshotPresentationTests/ConformanceTests.swift)
- [apple/snapshot-presentation/Tests/AgentDeviceSnapshotPresentationTests/SnapshotPresentationProjectionTests.swift](apple/snapshot-presentation/Tests/AgentDeviceSnapshotPresentationTests/SnapshotPresentationProjectionTests.swift)
- [apple/snapshot-presentation/Tests/AgentDeviceSnapshotPresentationTests/SnapshotVisibilityFoldTests.swift](apple/snapshot-presentation/Tests/AgentDeviceSnapshotPresentationTests/SnapshotVisibilityFoldTests.swift)
- [contracts/fixtures/ios-snapshot-capture-hint.json](contracts/fixtures/ios-snapshot-capture-hint.json)
- [contracts/fixtures/snapshot-presentation-conformance.json](contracts/fixtures/snapshot-presentation-conformance.json)
- [packages/capture-kit/src/ios-snapshot-acquisition.ts](packages/capture-kit/src/ios-snapshot-acquisition.ts)
- [packages/capture-kit/src/ios-snapshot-engine/engine.test.ts](packages/capture-kit/src/ios-snapshot-engine/engine.test.ts)
- [packages/capture-kit/src/ios-snapshot-engine/engine.ts](packages/capture-kit/src/ios-snapshot-engine/engine.ts)
- [packages/capture-kit/src/ios-snapshot-engine/geometry.ts](packages/capture-kit/src/ios-snapshot-engine/geometry.ts)
- [packages/capture-kit/src/ios-snapshot-engine/index.ts](packages/capture-kit/src/ios-snapshot-engine/index.ts)
- [packages/capture-kit/src/ios-snapshot-engine/tree.ts](packages/capture-kit/src/ios-snapshot-engine/tree.ts)
- [packages/capture-kit/src/ios-snapshot-engine/types.ts](packages/capture-kit/src/ios-snapshot-engine/types.ts)
- [packages/capture-kit/src/ios-snapshot-planning.test.ts](packages/capture-kit/src/ios-snapshot-planning.test.ts)
- [packages/capture-kit/src/ios-snapshot-planning.ts](packages/capture-kit/src/ios-snapshot-planning.ts)
- [packages/capture-kit/src/snapshot/ios-snapshot-runtime.ts](packages/capture-kit/src/snapshot/ios-snapshot-runtime.ts)
- [packages/contracts/src/ios-snapshot.test.ts](packages/contracts/src/ios-snapshot.test.ts)
- [packages/contracts/src/ios-snapshot.ts](packages/contracts/src/ios-snapshot.ts)
- [packages/platform-android/src/__tests__/ui-hierarchy-inclusion.test.ts](packages/platform-android/src/__tests__/ui-hierarchy-inclusion.test.ts)
- [packages/platform-android/src/snapshot-capture.ts](packages/platform-android/src/snapshot-capture.ts)
- [packages/platform-apple/src/snapshot-observability.test.ts](packages/platform-apple/src/snapshot-observability.test.ts)
- [packages/platform-apple/src/snapshot-observability.ts](packages/platform-apple/src/snapshot-observability.ts)
- [packages/platform-apple/src/snapshot-route.test.ts](packages/platform-apple/src/snapshot-route.test.ts)
- [packages/platform-apple/src/snapshot-route.ts](packages/platform-apple/src/snapshot-route.ts)
- [packages/platform-apple/src/snapshot-source/adapter.test.ts](packages/platform-apple/src/snapshot-source/adapter.test.ts)
- [packages/platform-apple/src/snapshot-source/adapter.ts](packages/platform-apple/src/snapshot-source/adapter.ts)
- [packages/platform-apple/src/snapshot-source/fixtures/wire-vocabulary.json](packages/platform-apple/src/snapshot-source/fixtures/wire-vocabulary.json)
- [packages/platform-apple/src/snapshot-source/host.test.ts](packages/platform-apple/src/snapshot-source/host.test.ts)
- [packages/platform-apple/src/snapshot-source/lifecycle.test.ts](packages/platform-apple/src/snapshot-source/lifecycle.test.ts)
- [packages/platform-apple/src/snapshot-source/lifecycle.ts](packages/platform-apple/src/snapshot-source/lifecycle.ts)
- [packages/platform-apple/src/snapshot-source/protocol.test.ts](packages/platform-apple/src/snapshot-source/protocol.test.ts)
- [packages/platform-apple/src/snapshot-source/protocol.ts](packages/platform-apple/src/snapshot-source/protocol.ts)
- [packages/platform-apple/src/snapshot-source/tree.test.ts](packages/platform-apple/src/snapshot-source/tree.test.ts)
- [packages/platform-apple/src/snapshot-source/tree.ts](packages/platform-apple/src/snapshot-source/tree.ts)
- [packages/platform-apple/src/snapshot-source/types.ts](packages/platform-apple/src/snapshot-source/types.ts)
- [packages/platform-apple/src/snapshot-target.test.ts](packages/platform-apple/src/snapshot-target.test.ts)
- [packages/platform-apple/src/snapshot-target.ts](packages/platform-apple/src/snapshot-target.ts)
- [scripts/layering/contracts-implementation-policy.test.ts](scripts/layering/contracts-implementation-policy.test.ts)
- [scripts/layering/contracts-implementation-policy.ts](scripts/layering/contracts-implementation-policy.ts)
- [scripts/layering/rule-ids.ts](scripts/layering/rule-ids.ts)
- [scripts/layering/snapshot-assembly-presentation-policy.test.ts](scripts/layering/snapshot-assembly-presentation-policy.test.ts)

</details>



## Purpose and Scope

This page documents the iOS snapshot capture strategy for the `agent-device` platform. It covers the multi-tiered capture plan, the multi-backend execution chain (recursive tree traversal, private accessibility AX bridges, query sweeps, and simulator AX sources), the snapshot-source/tree bridge decoding logic, presentation projection and visibility folding, and the evaluation of quality verdicts and failure fallbacks across the Swift runner and TypeScript platform layers.

---

## Snapshot Capture Plan

The capture process is orchestrated by a structured capture plan executed within the XCTest runner (`AgentDeviceRunner`) and managed by route resolution on the TypeScript daemon side. The plan balances payload detail, traversal depth, and execution latency by bounding XCTest XPC calls within strict time slices.

When a snapshot is requested, the runner evaluates prerequisites such as system modal presence and application responsiveness. If the primary recursive tree capture encounters main-thread blocking or XPC timeouts (e.g., in complex feeds), the capture plan abandons the stalled XCTest tier without queueing subsequent queries, falling back to private accessibility or alternative acquisition channels [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotAcquisition.swift:75-107]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Incoming Snapshot Request"]
        B["System Surface / Modal Check"]
        C["Primary Bounded Tree Capture"]
        D["Private AX / Fallback Acquisition"]
        E["Quality and Projection Pipeline"]
    end

    subgraph "Code Entity Space"
        A --> SnapshotRoute["createAppleSnapshotRoute()"]
        SnapshotRoute --> B1["captureSnapshotRootBounded()"]
        B1 --> C1["runSnapshotCapturePlan()"]
        C1 --> D1["decodeSnapshotBridgeTree()"]
        D1 --> E1["SnapshotVisibilityFold.fold()"]
    end
```
Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotAcquisition.swift:35-107](), [packages/platform-apple/src/snapshot-route.ts](), [packages/platform-apple/src/snapshot-source/tree.ts:164-199]().

---

## Multi-Backend Chain

The capture subsystem routes requests through several backends depending on the target environment (Simulator vs. Physical Device) and runtime health:

1. **Recursive Tree (Public XCTest)**: The standard mechanism using `XCUIElement` snapshots. It performs a depth-first traversal, filtering nodes by visibility and interaction capability.
2. **Simulator AX Bridge (`simulator-ax-bridge`)**: On simulators, an out-of-process native bridge (`SnapshotBridge`) connects directly to the accessibility hierarchy via socket IPC, bypassing slow XCTest XPC roundtrips for eligible app targets [packages/platform-apple/src/snapshot-source/tree.test.ts:25-48]().
3. **Private AX Fallback**: When public XCTest serialization throws or times out (e.g., due to deep React Native DOMs or `kAXErrorIllegalArgument`), the runner utilizes private accessibility APIs with a depth ladder (e.g., limiting traversal depth recursively) to recover partial hierarchies.
4. **Query Sweep**: A flat element query fallback executed when tree serialization fails completely.

Sources: [packages/platform-apple/src/snapshot-source/tree.test.ts:25-85](), [packages/platform-apple/src/snapshot-route.test.ts:48-91]().

---

## Snapshot-Source / Tree Bridge

Raw accessibility hierarchies acquired from the out-of-process simulator bridge are decoded and normalized into structured nodes by `decodeSnapshotBridgeTree` [packages/platform-apple/src/snapshot-source/tree.ts:164-199]().

### Attribute Decoding & Viewport Evidence
The bridge parses standard Apple accessibility attributes (`XC_kAXXCAttributeElementType`, `XC_kAXXCAttributeFrame`, `XC_kAXXCAttributeTraits`, etc.) and derives runtime properties:
- **Hittability**: Derived geometrically from the node's enabled state, its bounding frame, and the reported viewport evidence (`SnapshotViewport`) [packages/platform-apple/src/snapshot-source/tree.test.ts:87-138]().
- **Remote Elements (`AXRemoteElement`)**: Identifies web views (`WKContentView`) and scene-hosting views (`_UISceneHostingView`) where UI content resides in a separate process boundary. If an opaque remote leaf reaches the viewport without cross-process traversal, it is tracked as an uncrossed boundary [packages/platform-apple/src/snapshot-source/tree.test.ts:174-205]().

```typescript
export type IosViewportEvidence =
  | Readonly<{ kind: 'reported'; rect: Rect }>
  | Readonly<{ kind: 'derived'; rect: Rect }>
  | Readonly<{ kind: 'missing'; reason: 'not-provided' | 'not-supported' | 'invalid' }>;
```
Sources: [packages/platform-apple/src/snapshot-source/tree.ts:1-199](), [packages/contracts/src/ios-snapshot.ts:110-116]().

---

## Presentation Projection and Visibility Fold

Once raw nodes are gathered, they pass through the visibility fold and presentation projection engines to eliminate occluded elements, truncate out-of-bounds hierarchies, and filter nodes based on user intent (e.g., `interactiveOnly` or specific semantic scoping).

### Visibility Folding
`SnapshotVisibilityFold` evaluates node bounding boxes against ancestor clipping rectangles (such as scroll containers like `ScrollView`, `CollectionView`, and `Table`) [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotVisibilityFold.swift:18-152](). 

### Presentation Projection
`SnapshotPresentation.project` transforms raw traversal nodes into presentation-ready nodes, applying projection policies (`regular` vs `raw`), depth restrictions, and subtree scoping [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotPresentationProjection.swift:32-56]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Accessibility Nodes"]
        B["Visibility Fold & Clipping"]
        C["Interactive Projection Filter"]
        D["Scope and Depth Limiting"]
        E["Presented Snapshot Nodes"]
    end

    subgraph "Code Entity Space"
        A --> Fold["SnapshotVisibilityFold.fold()"]
        Fold --> Decision["SnapshotVisibilityFold.traversalDecision()"]
        Decision --> Project["SnapshotPresentation.project()"]
        Project --> Presented["SnapshotPresentation.presentedNodes()"]
    end
```
Sources: [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotVisibilityFold.swift:100-164](), [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotPresentationProjection.swift:32-98]().

---

## Quality Verdicts and Fallbacks

The daemon and capture kit evaluate acquisition outcomes against expected schemas, recording any missing facts or degraded capabilities in `residue` arrays [packages/contracts/src/ios-snapshot.ts:127-167]().

### Acquisition Residue & Warnings
When certain facts cannot be proven by the primary source (e.g., hittability evidence missing due to an absent viewport, or interactive queries unsupported by raw source bridges), an `IosAcquisitionResidue` note is attached to the payload [packages/contracts/src/ios-snapshot.ts:127-167](). If an accessibility capture fails or encounters a system surface presentation (such as an alert modal over the app), the router falls back to the XCTest runner and attributes the capture lineaging to the host process rather than the app bundle [packages/platform-apple/src/snapshot-route.test.ts:96-121]().

Sources: [packages/contracts/src/ios-snapshot.ts:110-167](), [packages/platform-apple/src/snapshot-route.test.ts:96-146]().

---

# Page: Alerts and System Modals (Apple)

# Alerts and System Modals (Apple)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+AlertObservation.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+AlertObservation.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertButtonChoiceTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertButtonChoiceTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertObservationTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertObservationTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SelectorMatchPolicyTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SelectorMatchPolicyTests.swift)
- [contracts/fixtures/ios-alert-button-choice.json](contracts/fixtures/ios-alert-button-choice.json)
- [packages/contracts/src/alert-contract.test.ts](packages/contracts/src/alert-contract.test.ts)
- [packages/contracts/src/alert-contract.ts](packages/contracts/src/alert-contract.ts)
- [packages/platform-android/src/__tests__/alert-detection.test.ts](packages/platform-android/src/__tests__/alert-detection.test.ts)
- [packages/platform-apple/src/alert.ts](packages/platform-apple/src/alert.ts)
- [packages/platform-apple/src/launch-confirmation.test.ts](packages/platform-apple/src/launch-confirmation.test.ts)
- [packages/platform-apple/src/launch-confirmation.ts](packages/platform-apple/src/launch-confirmation.ts)
- [packages/platform-apple/src/lifecycle.fixtures.ts](packages/platform-apple/src/lifecycle.fixtures.ts)
- [packages/platform-apple/src/lifecycle.test.ts](packages/platform-apple/src/lifecycle.test.ts)
- [packages/platform-apple/src/open-policy.ts](packages/platform-apple/src/open-policy.ts)
- [packages/provider-limrun/src/interaction-operations.test.ts](packages/provider-limrun/src/interaction-operations.test.ts)
- [packages/provider-limrun/src/ios.ts](packages/provider-limrun/src/ios.ts)
- [src/commands/capture/alert.ts](src/commands/capture/alert.ts)
- [website/docs/docs/limrun.md](website/docs/docs/limrun.md)

</details>



This leaf page details the technical implementation of alert detection, button choice selection contracts, blocking system modal resolution, and launch confirmation mechanics across Apple platforms (`iOS`, `iPadOS`, `tvOS`, `visionOS`, and `macOS`) within `agent-device`. 

---

## 1. Alert Detection and Representation Architecture

The Apple XCUITest runner handles system and application alerts through `RunnerAlert` structures managed inside `RunnerTests+Alert.swift` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:1-15](). The resolver scans active applications for modal indicators using `resolveAlert` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:30-61]().

The discovery pipeline categorizes alerts into three distinct sources defined by `RunnerAlertSource` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:4-8]():
- `blockingSystemModal`: System-level barriers blocking automation (e.g., connectivity or biometric prompts).
- `appAlert`: In-app modal dialogs captured via `app.alerts.allElementsBoundByIndex` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:54]().
- `dismissPopup`: Popover containers or custom cancelable elements matched via popup markers (`dismiss popup`) [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:57]().

```mermaid
graph TD
  A["Client Request: agent-device alert"] --> B["Command Definition: alertCommandFacet\n(src/commands/capture/alert.ts)"]
  B --> C["XCTest Runner Seam: resolveAlert()\n(RunnerTests+Alert.swift)"]
  C --> D{"Check Source"}
  D -->|System Level| E["resolveBlockingSystemModal()\n(RunnerTests+Alert.swift)"]
  D -->|App Modal| F["app.alerts.allElementsBoundByIndex\n(RunnerTests+Alert.swift)"]
  D -->|Dismiss Popup| G["firstDismissPopupWindow()\n(RunnerTests+Alert.swift)"]
  E --> H["Construct RunnerAlert"]
  F --> H
  G --> H
  H --> I["Evaluate via RunnerAlertButtonChoice\n(RunnerAlertButtonChoice.swift)"]

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
  style G fill:none,stroke:#000,stroke-width:1px
  style H fill:none,stroke:#000,stroke-width:1px
  style I fill:none,stroke:#000,stroke-width:1px
```

Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:1-61](), [src/commands/capture/alert.ts:46-57]()

---

## 2. Button Choice Contract and Safety Rules

To avoid unintended authorizations (addressing bug `#3627` where localized prompts could trigger accidental affirmative clicks), `agent-device` enforces a strict label preference evaluation model via `RunnerAlertButtonChoice` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift:17-43]() and the shared `alert-contract.ts` [packages/contracts/src/alert-contract.ts:114-148]().

### Preference Tables
- **Accept Preferences**: Includes regular expressions matching `allow while using app`, `ok`, `continue`, `confirm`, `done`, and one-time grants (`allow once`, `only this time`) [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift:18-23]().
- **Dismiss Preferences**: Includes patterns matching `cancel`, `deny`, `don't allow`, `not now`, `dismiss`, and `ask app not to track` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift:24-27]().

When executing an `accept` or `dismiss` operation, `buttonIndex(for:action:popupMarkerSurface:)` iterates through preference patterns. If multiple matching elements have equal rank, or if no known decline label matches during a `dismiss` command, the runner refuses to tap, returning `ALERT_BUTTON_NOT_FOUND` (`details.runnerErrorCode`) to prevent guessing on localized or unknown strings [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift:29-37]().

```mermaid
graph TD
  A["Action Input: alert accept/dismiss"] --> B["RunnerAlertButtonChoice.buttonIndex()\n(RunnerAlertButtonChoice.swift)"]
  B --> C{"Action Type?"}
  C -->|Accept| D["Evaluate ACCEPT_LABEL_PREFERENCES\n(RunnerAlertButtonChoice.swift)"]
  C -->|Dismiss| E["Evaluate DISMISS_LABEL_PREFERENCES\n(RunnerAlertButtonChoice.swift)"]
  D --> F{"Match Found?"}
  E --> G{"Match Found?"}
  F -->|Yes| H["Return Matching Button Index"]
  F -->|No| I["Refuse: ALERT_BUTTON_NOT_FOUND\n(alert-contract.ts)"]
  G -->|Yes| H
  G -->|No| J{"Popup Marker Surface?"}
  J -->|Yes| K["Pick Last Actionable Element"]
  J -->|No| I

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
  style G fill:none,stroke:#000,stroke-width:1px
  style H fill:none,stroke:#000,stroke-width:1px
  style I fill:none,stroke:#000,stroke-width:1px
  style J fill:none,stroke:#000,stroke-width:1px
  style K fill:none,stroke:#000,stroke-width:1px
```

Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift:1-43](), [packages/contracts/src/alert-contract.ts:1-148]()

---

## 3. Blocking System Modal Resolution

Before inspecting application-level alerts, non-macOS Apple targets invoke `resolveBlockingSystemModal` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:36-45](). This step checks for system-level overlays, permissions dialogs spawned by system daemons, or AccessorySetupKit pickers that intercept target application focus.

If a blocking modal is detected, it is wrapped as a `RunnerAlert` with `.blockingSystemModal` source attribution [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:4-5, 37-40](). If absent, resolution proceeds to standard application alert queries [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:42-60]().

Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:30-61]()

---

## 4. Apple Launch Confirmation Pipeline

Application launch workflows on Apple platforms rely on pre-warming mechanisms and state verification checks to confirm that target apps transition successfully from cold states without hanging on unhandled startup modals.

As tested in `lifecycle.test.ts` and managed via platform runtime components, application lifecycle operations coordinate pre-warm runners, health checks, and state resets [packages/platform-apple/src/lifecycle.test.ts:16-59]() to guarantee that target binaries are active before command execution begins.

Sources: [packages/platform-apple/src/lifecycle.test.ts:1-60]()

---

# Page: Android Platform

# Android Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AutomationCommandHandler.java](android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AutomationCommandHandler.java)
- [packages/contracts/src/application-lifecycle-interaction.ts](packages/contracts/src/application-lifecycle-interaction.ts)
- [packages/contracts/src/application-lifecycle-runtime.ts](packages/contracts/src/application-lifecycle-runtime.ts)
- [packages/contracts/src/screen-recording-runtime-host.ts](packages/contracts/src/screen-recording-runtime-host.ts)
- [packages/contracts/src/snapshot-types.ts](packages/contracts/src/snapshot-types.ts)
- [packages/daemon/src/sessions/session-lifecycle/internal/__tests__/session-open-runtime.test.ts](packages/daemon/src/sessions/session-lifecycle/internal/__tests__/session-open-runtime.test.ts)
- [packages/platform-android/src/__tests__/adb-executor.test.ts](packages/platform-android/src/__tests__/adb-executor.test.ts)
- [packages/platform-android/src/__tests__/app-deployment.test.ts](packages/platform-android/src/__tests__/app-deployment.test.ts)
- [packages/platform-android/src/__tests__/app-lifecycle-close.test.ts](packages/platform-android/src/__tests__/app-lifecycle-close.test.ts)
- [packages/platform-android/src/__tests__/app-lifecycle-kill.test.ts](packages/platform-android/src/__tests__/app-lifecycle-kill.test.ts)
- [packages/platform-android/src/__tests__/app-lifecycle-open.test.ts](packages/platform-android/src/__tests__/app-lifecycle-open.test.ts)
- [packages/platform-android/src/__tests__/fill-verification.test.ts](packages/platform-android/src/__tests__/fill-verification.test.ts)
- [packages/platform-android/src/__tests__/ime-helper.test.ts](packages/platform-android/src/__tests__/ime-helper.test.ts)
- [packages/platform-android/src/__tests__/snapshot-helper-session-protocol.test.ts](packages/platform-android/src/__tests__/snapshot-helper-session-protocol.test.ts)
- [packages/platform-android/src/__tests__/snapshot-helper-session.fixtures.ts](packages/platform-android/src/__tests__/snapshot-helper-session.fixtures.ts)
- [packages/platform-android/src/__tests__/snapshot-helper.test.ts](packages/platform-android/src/__tests__/snapshot-helper.test.ts)
- [packages/platform-android/src/__tests__/snapshot.test.ts](packages/platform-android/src/__tests__/snapshot.test.ts)
- [packages/platform-android/src/__tests__/text-input-fill.test.ts](packages/platform-android/src/__tests__/text-input-fill.test.ts)
- [packages/platform-android/src/adb-executor-host.test.ts](packages/platform-android/src/adb-executor-host.test.ts)
- [packages/platform-android/src/adb-executor.ts](packages/platform-android/src/adb-executor.ts)
- [packages/platform-android/src/adb-failure.test.ts](packages/platform-android/src/adb-failure.test.ts)
- [packages/platform-android/src/adb-failure.ts](packages/platform-android/src/adb-failure.ts)
- [packages/platform-android/src/adb-provider-scope.test.ts](packages/platform-android/src/adb-provider-scope.test.ts)
- [packages/platform-android/src/adb-provider-scope.ts](packages/platform-android/src/adb-provider-scope.ts)
- [packages/platform-android/src/adb-transfer.ts](packages/platform-android/src/adb-transfer.ts)
- [packages/platform-android/src/adb-transport.test.ts](packages/platform-android/src/adb-transport.test.ts)
- [packages/platform-android/src/adb-transport.ts](packages/platform-android/src/adb-transport.ts)
- [packages/platform-android/src/app-lifecycle.ts](packages/platform-android/src/app-lifecycle.ts)
- [packages/platform-android/src/automation-helper-app.test.ts](packages/platform-android/src/automation-helper-app.test.ts)
- [packages/platform-android/src/automation-helper-fallback.test.ts](packages/platform-android/src/automation-helper-fallback.test.ts)
- [packages/platform-android/src/automation-helper.test.ts](packages/platform-android/src/automation-helper.test.ts)
- [packages/platform-android/src/automation-helper.ts](packages/platform-android/src/automation-helper.ts)
- [packages/platform-android/src/fill-verification.ts](packages/platform-android/src/fill-verification.ts)
- [packages/platform-android/src/helper-package-install.ts](packages/platform-android/src/helper-package-install.ts)
- [packages/platform-android/src/ime-helper.ts](packages/platform-android/src/ime-helper.ts)
- [packages/platform-android/src/ime-lifecycle.test.ts](packages/platform-android/src/ime-lifecycle.test.ts)
- [packages/platform-android/src/ime-lifecycle.ts](packages/platform-android/src/ime-lifecycle.ts)
- [packages/platform-android/src/inventory-parsers.test.ts](packages/platform-android/src/inventory-parsers.test.ts)
- [packages/platform-android/src/inventory-parsers.ts](packages/platform-android/src/inventory-parsers.ts)
- [packages/platform-android/src/inventory.test.ts](packages/platform-android/src/inventory.test.ts)
- [packages/platform-android/src/inventory.ts](packages/platform-android/src/inventory.ts)
- [packages/platform-android/src/lifecycle.test.ts](packages/platform-android/src/lifecycle.test.ts)
- [packages/platform-android/src/lifecycle.ts](packages/platform-android/src/lifecycle.ts)
- [packages/platform-android/src/mechanics.ts](packages/platform-android/src/mechanics.ts)
- [packages/platform-android/src/observation.ts](packages/platform-android/src/observation.ts)
- [packages/platform-android/src/open-target-resolution.test.ts](packages/platform-android/src/open-target-resolution.test.ts)
- [packages/platform-android/src/open-target-resolution.ts](packages/platform-android/src/open-target-resolution.ts)
- [packages/platform-android/src/recording/cleanup.ts](packages/platform-android/src/recording/cleanup.ts)
- [packages/platform-android/src/recording/finalize.ts](packages/platform-android/src/recording/finalize.ts)
- [packages/platform-android/src/recording/fixtures.ts](packages/platform-android/src/recording/fixtures.ts)
- [packages/platform-android/src/recording/launch-boundary.test.ts](packages/platform-android/src/recording/launch-boundary.test.ts)
- [packages/platform-android/src/recording/launch.test.ts](packages/platform-android/src/recording/launch.test.ts)
- [packages/platform-android/src/recording/launch.ts](packages/platform-android/src/recording/launch.ts)
- [packages/platform-android/src/recording/manifest-store.ts](packages/platform-android/src/recording/manifest-store.ts)
- [packages/platform-android/src/recording/recovery-cleanup.test.ts](packages/platform-android/src/recording/recovery-cleanup.test.ts)
- [packages/platform-android/src/recording/runtime.ts](packages/platform-android/src/recording/runtime.ts)
- [packages/platform-android/src/recording/start-reconciliation.test.ts](packages/platform-android/src/recording/start-reconciliation.test.ts)
- [packages/platform-android/src/screenshot.ts](packages/platform-android/src/screenshot.ts)
- [packages/platform-android/src/snapshot-helper-capture.ts](packages/platform-android/src/snapshot-helper-capture.ts)
- [packages/platform-android/src/snapshot-helper-retirement.ts](packages/platform-android/src/snapshot-helper-retirement.ts)
- [packages/platform-android/src/snapshot-helper-session-lifecycle.ts](packages/platform-android/src/snapshot-helper-session-lifecycle.ts)
- [packages/platform-android/src/snapshot-helper-session-protocol.ts](packages/platform-android/src/snapshot-helper-session-protocol.ts)
- [packages/platform-android/src/snapshot-helper-session.ts](packages/platform-android/src/snapshot-helper-session.ts)
- [packages/platform-android/src/snapshot-helper-types.ts](packages/platform-android/src/snapshot-helper-types.ts)
- [packages/platform-android/src/snapshot-types.ts](packages/platform-android/src/snapshot-types.ts)
- [packages/platform-android/src/snapshot.ts](packages/platform-android/src/snapshot.ts)
- [packages/platform-android/src/text-input.ts](packages/platform-android/src/text-input.ts)
- [packages/provider-limrun/src/android-text-entry.test.ts](packages/provider-limrun/src/android-text-entry.test.ts)
- [packages/provider-limrun/src/android-text-entry.ts](packages/provider-limrun/src/android-text-entry.ts)
- [packages/provider-limrun/src/android.test.ts](packages/provider-limrun/src/android.test.ts)
- [packages/provider-limrun/src/android.ts](packages/provider-limrun/src/android.ts)
- [packages/provider-limrun/src/runtime-dependencies.test.ts](packages/provider-limrun/src/runtime-dependencies.test.ts)
- [packages/provider-limrun/src/runtime-dependencies.ts](packages/provider-limrun/src/runtime-dependencies.ts)
- [src/__tests__/platform-runtime-android-application-tools-infer-open-target.test.ts](src/__tests__/platform-runtime-android-application-tools-infer-open-target.test.ts)
- [src/__tests__/platform-runtime-apple-application-tools.test.ts](src/__tests__/platform-runtime-apple-application-tools.test.ts)
- [src/commands/recording/index.ts](src/commands/recording/index.ts)
- [src/core/interactors/android.test.ts](src/core/interactors/android.test.ts)
- [src/platform-runtime-android-application-tools.ts](src/platform-runtime-android-application-tools.ts)
- [src/platform-runtime-android-mechanics.ts](src/platform-runtime-android-mechanics.ts)
- [src/platform-runtime-apple-application-tools.ts](src/platform-runtime-apple-application-tools.ts)
- [src/platform-runtime-screen-recording-android-host.test.ts](src/platform-runtime-screen-recording-android-host.test.ts)
- [src/platform-runtime-screen-recording-android-host.ts](src/platform-runtime-screen-recording-android-host.ts)
- [test/integration/provider-scenarios/android-recording.test.ts](test/integration/provider-scenarios/android-recording.test.ts)

</details>



The Android platform implementation within `packages/platform-android/src/` provides comprehensive automation capabilities for Android emulators and physical hardware. It relies on the Android Debug Bridge (ADB) for low-level shell execution, port forwarding, and package management, augmented by specialized persistent helper APKs (`android-snapshot-helper`, `android-ime-helper`) for high-fidelity UI tree traversal, persistent session caching, and text/gesture input mechanics.

---

## ADB Executor and Transport

Low-level communication with target Android devices is governed by ADB invocation wrappers, transport serializers, and process executors.

*   **ADB Transport Serialization:** `androidAdbInvocation` and related helpers construct raw argument vectors for host ADB execution, resolving target serial numbers (`androidAdbSerialTarget`) or host targets (`androidAdbHostTarget`) [packages/platform-android/src/mechanics.ts:8-16]().
*   **Adb Executor & Providers:** `createDeviceAdbExecutor` and `createLocalAndroidAdbProvider` manage process execution, stream output capturing, error classification (`classifyAdbFailure`), and port reverse mappings (`createAndroidPortReverseManager`) [packages/platform-android/src/mechanics.ts:17-45]().

### Diagram: ADB Transport Execution
```mermaid
graph TD
    subgraph "Natural Language Space"
        RunShell[""Execute Shell Command""]
        ResolveExec[""Resolve ADB Executor""]
    end

    subgraph "Code Entity Space"
        ResolveExec -->|calls| createDeviceAdbExecutor["createDeviceAdbExecutor()"]
        createDeviceAdbExecutor -->|uses| androidAdbInvocation["androidAdbInvocation()"]
        androidAdbInvocation -->|lowers| lowerAndroidAdbInvocation["lowerAndroidAdbInvocation()"]
        RunShell -->|runs| runAndroidShell["runAndroidShell()"]
        runAndroidShell -->|invokes| runAndroidHostAdb["runAndroidHostAdb()"]
    end
```
Sources: [packages/platform-android/src/mechanics.ts:8-50]()

---

## Device Inventory and App Lifecycle

Device discovery, inventory profiling, and application lifecycle management are built on top of package manager (`pm`) and activity manager (`am`) shell commands.

*   **Application Control:** `openAndroidApp`, `closeAndroidApp`, and `listAndroidApps` interact with package resolvers (`resolveAndroidApp`) and activity launch components (`parseAndroidLaunchComponent`) [packages/platform-android/src/mechanics.ts:78-92]().
*   **Runtime Binding:** `bindAndroidApplicationLifecycle` connects the runtime host layer to device-specific application launch, close, and test IME restore operations [packages/platform-android/src/lifecycle.ts:12-14]() [packages/platform-android/src/lifecycle.test.ts:134-138]().

### Diagram: App Lifecycle and Binding
```mermaid
graph TD
    subgraph "Natural Language Space"
        OpenApp[""Open Target Application""]
        CloseApp[""Terminate Active App""]
    end

    subgraph "Code Entity Space"
        OpenApp --> bindAndroidApplicationLifecycle["bindAndroidApplicationLifecycle()"]
        bindAndroidApplicationLifecycle --> openAndroidApp["openAndroidApp()"]
        openAndroidApp --> AM_START[""am start -n component""]
        CloseApp --> closeAndroidApp["closeAndroidApp()"]
        closeAndroidApp --> AM_STOP[""am force-stop""]
    end
```
Sources: [packages/platform-android/src/lifecycle.ts:12-14](), [packages/platform-android/src/app-lifecycle.ts:40-92]()

---

## UI Hierarchy Parsing and Snapshot Helper Session

Snapshot acquisition uses a multi-tier strategy combining persistent instrumentation sessions and XML-based UI hierarchy parsing.

*   **Snapshot Helper Session:** `acquireAndroidSnapshotHelperSession` and `captureFromAndroidSnapshotHelperSession` manage a long-running instrumentation helper process communicating over a forwarded local TCP port [packages/platform-android/src/snapshot-helper-session.ts:31-93]().
*   **Session Protocol:** `sendAndroidSnapshotHelperSessionCommand` and `requestAndroidSnapshotHelperSessionSnapshot` handle raw socket communication, command timeout enforcement, and response header parsing (`parseAndroidSnapshotHelperSessionTouchResponse`) [packages/platform-android/src/snapshot-helper-session-protocol.ts:37-101]().
*   **UI Hierarchy Nodes:** `androidUiNodes` processes raw XML hierarchies from `captureAndroidUiHierarchy` into structured `AndroidUiNodeMetadata` elements [packages/platform-android/src/fill-verification.ts:15-18]().

Sources: [packages/platform-android/src/snapshot-helper-session.ts:31-93](), [packages/platform-android/src/snapshot-helper-session-protocol.ts:37-101](), [packages/platform-android/src/fill-verification.ts:15-18]()

---

## Input Actions, Text Input, and IME Helper

Input dispatching coordinates between native provider injection, test IME services, and standard `adb shell input` commands [packages/platform-android/src/text-input.ts:1-6]().

*   **Text Typing and Filling:** `typeAndroid` and `fillAndroid` evaluate whether to dispatch via native providers (`resolveAndroidTextInjector`), test IME helpers (`typeAndroidImeHelper`), or chunked shell commands (`typeAndroidShell`) [packages/platform-android/src/text-input.ts:48-138]().
*   **IME Helper Integration:** `ensureAndroidImeHelper`, `sendAndroidImeHelperText`, and `clearAndroidImeHelperText` manage specialized input method service components (`ANDROID_IME_HELPER_SERVICE_COMPONENT`) to inject text safely without triggering third-party keyboard blocks [packages/platform-android/src/mechanics.ts:150-160]().

Sources: [packages/platform-android/src/text-input.ts:48-138](), [packages/platform-android/src/mechanics.ts:150-160]()

---

## Fill Verification Engine

To guarantee that text entry operations successfully reach app UI components rather than being intercepted by the system keyboard or dropped by asynchronous renders, `agent-device` implements a dedicated fill verification loop.

*   **Sampling Rule:** `verifyAndroidFilledText` polls the UI hierarchy every `150` ms (`FILL_VERIFICATION_SAMPLE_INTERVAL_MS`) up to `1500` ms (`FILL_VERIFICATION_DEADLINE_MS`) until the expected text holds for two consecutive samples [packages/platform-android/src/fill-verification.ts:68-114]().
*   **Target Mutation Tracking:** `readAndroidFillTargetBeforeMutation` captures pre-action target state and uniqueness guarantees before text mutation occurs [packages/platform-android/src/fill-verification.ts:130-164]().

### Diagram: Fill Verification Data Flow
```mermaid
sequenceDiagram
    participant TA as text-input.ts
    participant FV as fill-verification.ts
    participant SS as snapshot-helper-session.ts
    participant D as Android Device

    TA->>FV: fillAndroid(device, x, y, text)
    FV->>FV: readAndroidFillTargetBeforeMutation()
    FV->>D: Dispatch text input
    loop Polling (150ms interval)
        FV->>SS: captureAndroidSnapshotWithHelperSession()
        SS->>D: Request UI hierarchy XML
        FV->>FV: verifyAndroidFilledTextInObservation()
    end
    FV-->>TA: Return AndroidFillVerification result
```
Sources: [packages/platform-android/src/fill-verification.ts:68-114](), [packages/platform-android/src/text-input.ts:72-100]()

---

## Screen Recording and Tracing

Device screen capture and video recording are controlled via the `record` and `trace` command facets [src/commands/recording/index.ts:27-60]().

*   **Recording Actions:** Supports starting (`record start`), stopping (`record stop`), and generating contact sheets (`record contact-sheet`) with configurable scopes, FPS, and quality parameters [src/commands/recording/index.ts:38-51]().
*   **Artifact Extraction:** Long recordings or interrupted sessions pull active active JSON manifests and stream raw chunk buffers into collected output files [test/integration/provider-scenarios/android-recording.test.ts:36-56]().

Sources: [src/commands/recording/index.ts:27-60](), [test/integration/provider-scenarios/android-recording.test.ts:36-56]()

---

# Page: Linux, Web, HarmonyOS, and Vega Platforms

# Linux, Web, HarmonyOS, and Vega Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/contracts/src/client-system.ts](packages/contracts/src/client-system.ts)
- [packages/contracts/src/device-rotation.ts](packages/contracts/src/device-rotation.ts)
- [packages/contracts/src/facades/device.ts](packages/contracts/src/facades/device.ts)
- [packages/contracts/src/platform-runtime-operations.ts](packages/contracts/src/platform-runtime-operations.ts)
- [packages/contracts/src/platform-runtime-unavailable.test.ts](packages/contracts/src/platform-runtime-unavailable.test.ts)
- [packages/contracts/src/platform-runtime-unavailable.ts](packages/contracts/src/platform-runtime-unavailable.ts)
- [packages/contracts/src/telephony-input.test.ts](packages/contracts/src/telephony-input.test.ts)
- [packages/contracts/src/telephony-input.ts](packages/contracts/src/telephony-input.ts)
- [packages/contracts/src/telephony-runtime.ts](packages/contracts/src/telephony-runtime.ts)
- [packages/platform-android/src/runtime.test.ts](packages/platform-android/src/runtime.test.ts)
- [packages/platform-android/src/runtime.ts](packages/platform-android/src/runtime.ts)
- [packages/platform-apple/src/runtime.test.ts](packages/platform-apple/src/runtime.test.ts)
- [packages/platform-apple/src/runtime.ts](packages/platform-apple/src/runtime.ts)
- [packages/platform-harmonyos/src/runtime.test.ts](packages/platform-harmonyos/src/runtime.test.ts)
- [packages/platform-harmonyos/src/runtime.ts](packages/platform-harmonyos/src/runtime.ts)
- [packages/platform-linux/src/runtime.test.ts](packages/platform-linux/src/runtime.test.ts)
- [packages/platform-linux/src/runtime.ts](packages/platform-linux/src/runtime.ts)
- [packages/platform-vega/src/runtime.test.ts](packages/platform-vega/src/runtime.test.ts)
- [packages/platform-vega/src/runtime.ts](packages/platform-vega/src/runtime.ts)
- [packages/platform-web/src/__tests__/agent-browser-snapshot-refless.test.ts](packages/platform-web/src/__tests__/agent-browser-snapshot-refless.test.ts)
- [packages/platform-web/src/__tests__/test-utils.ts](packages/platform-web/src/__tests__/test-utils.ts)
- [packages/platform-web/src/agent-browser-install-paths.test.ts](packages/platform-web/src/agent-browser-install-paths.test.ts)
- [packages/platform-web/src/agent-browser-install-paths.ts](packages/platform-web/src/agent-browser-install-paths.ts)
- [packages/platform-web/src/agent-browser-lifecycle.test.ts](packages/platform-web/src/agent-browser-lifecycle.test.ts)
- [packages/platform-web/src/agent-browser-lifecycle.ts](packages/platform-web/src/agent-browser-lifecycle.ts)
- [packages/platform-web/src/agent-browser-process-record.ts](packages/platform-web/src/agent-browser-process-record.ts)
- [packages/platform-web/src/agent-browser-provider-rects.test.ts](packages/platform-web/src/agent-browser-provider-rects.test.ts)
- [packages/platform-web/src/agent-browser-provider.test.ts](packages/platform-web/src/agent-browser-provider.test.ts)
- [packages/platform-web/src/agent-browser-provider.ts](packages/platform-web/src/agent-browser-provider.ts)
- [packages/platform-web/src/agent-browser-snapshot.ts](packages/platform-web/src/agent-browser-snapshot.ts)
- [packages/platform-web/src/agent-browser-tool.test.ts](packages/platform-web/src/agent-browser-tool.test.ts)
- [packages/platform-web/src/agent-browser-tool.ts](packages/platform-web/src/agent-browser-tool.ts)
- [packages/platform-web/src/provider.ts](packages/platform-web/src/provider.ts)
- [packages/platform-web/src/runtime.test.ts](packages/platform-web/src/runtime.test.ts)
- [packages/platform-web/src/runtime.ts](packages/platform-web/src/runtime.ts)
- [packages/provider-limrun/src/app-log-runtime.test.ts](packages/provider-limrun/src/app-log-runtime.test.ts)
- [packages/provider-limrun/src/app-log-runtime.ts](packages/provider-limrun/src/app-log-runtime.ts)
- [packages/provider-limrun/src/interaction-operations.ts](packages/provider-limrun/src/interaction-operations.ts)
- [packages/provider-webdriver/src/platform-runtime.test.ts](packages/provider-webdriver/src/platform-runtime.test.ts)
- [packages/provider-webdriver/src/platform-runtime.ts](packages/provider-webdriver/src/platform-runtime.ts)
- [packages/session-journal/src/__tests__/session-event-action.test.ts](packages/session-journal/src/__tests__/session-event-action.test.ts)
- [packages/session-journal/src/session-event-action-presentation.ts](packages/session-journal/src/session-event-action-presentation.ts)
- [src/commands/system/index.test.ts](src/commands/system/index.test.ts)
- [src/commands/system/index.ts](src/commands/system/index.ts)
- [src/commands/system/output.ts](src/commands/system/output.ts)
- [src/mcp/__tests__/command-tools-system-schemas.test.ts](src/mcp/__tests__/command-tools-system-schemas.test.ts)
- [src/platform-runtime-gateway.test.ts](src/platform-runtime-gateway.test.ts)
- [src/platform-runtime-gateway.ts](src/platform-runtime-gateway.ts)

</details>



This page covers the implementation details, architecture, and runtime contracts for smaller platform modules in `agent-device`: the Linux AT-SPI2 bridge, Web automation via `agent-browser` and CDP, HarmonyOS `hdc` integration, and Amazon Vega OS/TV runtimes. These platform runtimes implement the standard platform runtime gateway interface to integrate into the daemon session lifecycle.

## Platform Runtime Gateway Integration

The platform runtime gateway dynamically loads platform modules based on the targeted device descriptor. The following diagram bridges natural language concepts to the concrete code entities involved in platform runtime resolution.

Title: Platform Runtime Gateway and Leaf Module Resolution
```mermaid
graph TD
    subgraph "Gateway Space"
        GR["createComposedPlatformRuntimeGateway\n(src/platform-runtime-gateway.ts)"] -->|inspectFacts/bind| ModMap["modules Map"]
    end

    subgraph "Leaf Platform Module Space"
        ModMap -->|web| WebMod["createWebPlatformRuntime\n(packages/platform-web/src/runtime.ts)"]
        ModMap -->|linux| LinuxMod["createLinuxPlatformRuntime\n(packages/platform-linux/src/runtime.ts)"]
        ModMap -->|harmonyos| HarmonyMod["createHarmonyOSPlatformRuntime\n(packages/platform-harmonyos/src/runtime.ts)"]
        ModMap -->|vega| VegaMod["createVegaPlatformRuntime\n(packages/platform-vega/src/runtime.ts)"]
    end

    subgraph "Provider & Tool Backend Space"
        WebMod -->|delegates to| ABP["AgentBrowserWebProvider\n(packages/platform-web/src/agent-browser-provider.ts)"]
        LinuxMod -->|AT-SPI2 bridge| ATSPI["Linux Accessibility Bridge"]
        HarmonyMod -->|hdc CLI| HDCTool["HarmonyOS hdc Transport"]
        VegaMod -->|Vega runtime| VegaExec["Vega TV Runtime Executor"]
    end
```
Sources: `[src/platform-runtime-gateway.ts:1-114](), [packages/platform-web/src/runtime.ts:1-68](), [packages/platform-linux/src/runtime.ts:1-50](), [packages/platform-harmonyos/src/runtime.ts:1-50](), [packages/platform-vega/src/runtime.ts:1-50]()`

---

## Web Platform Automation

The Web Platform in `agent-device` provides automated control over web browsers using a managed backend called `agent-browser`. It bridges the high-level `agent-device` command surface to the Chrome DevTools Protocol (CDP) through a dedicated provider interface.

### WebProvider Interface

The `WebProvider` interface defines the contract for web automation within the daemon (`packages/platform-web/src/provider.ts`). It abstracts low-level browser operations into semantic actions used by the request router:
*   **Lifecycle**: `open`, `close`, `setViewport` [packages/platform-web/src/provider.ts:32-51]().
*   **Interactions**: `click`, `clickRef`, `fill`, `fillRef`, `typeText`, `scroll` [packages/platform-web/src/provider.ts:32-51]().
*   **Observation**: `snapshot`, `screenshot`, `dumpNetwork` [packages/platform-web/src/provider.ts:32-51]().
*   **Media**: `startRecording`, `stopRecording` [packages/platform-web/src/provider.ts:32-51]().

### Managed Browser Backend: agent-browser

The implementation of `WebProvider` is primarily handled by `createAgentBrowserWebProvider`, which communicates with a managed binary called `agent-browser` [packages/platform-web/src/agent-browser-provider.ts:58-144]().

Title: Web Automation Data Flow
```mermaid
graph TD
    subgraph "Daemon Space"
        A["RequestRouter"] --> B["WebProvider\n(agent-browser-provider.ts)"]
    end

    subgraph "Process Space"
        B -- "spawn(agent-browser --json --session ID)" --> C["agent-browser binary"]
    end

    subgraph "Browser Space"
        C -- "CDP Protocol" --> D["Chromium / Chrome"]
    end

    D -- "Accessibility Tree / DOM" --> C
    C -- "JSON Result" --> B
```
Sources: `[packages/platform-web/src/agent-browser-provider.ts:58-84](), [packages/platform-web/src/agent-browser-provider.ts:186-197]()`

### Snapshot and Interaction Logic
*   **Accessibility Snapshots**: `snapshot` retrieves a hierarchical view of the web page prioritizing the accessibility tree for LLM agents [packages/platform-web/src/agent-browser-snapshot.ts:1-50]().
*   **Ref Management**: Elements receive stable identifiers (e.g., `@e1`).
*   **Targeting**: `clickRef` and `fillRef` target elements via their references directly, while coordinate-based methods (`click`, `fill`) simulate pointer movements and keyboard shortcuts [packages/platform-web/src/agent-browser-provider.ts:88-125]().

Sources: `[packages/platform-web/src/runtime.ts:1-74](), [packages/platform-web/src/agent-browser-provider.ts:58-144]()`

---

## Linux AT-SPI2 Bridge Platform

The Linux platform module (`packages/platform-linux/src/runtime.ts`) implements local accessibility-driven automation for Linux desktop targets using the AT-SPI2 (Assistive Technology Service Provider Interface) bus architecture.

### Implementation and Runtime Facts
*   **Runtime Owner**: Instantiated via `localRuntimeOwner('linux')` [packages/platform-linux/src/runtime.ts:1-20]().
*   **Capabilities**: Exposes snapshot capture, screenshot capture via desktop display servers (Wayland/X11 helpers), pointer click/move interactions, and text entry via AT-SPI2 text action interfaces.
*   **Unavailable Operations**: Unsupported system operations (such as iOS/Android specific app deployment or mobile telemetry) are explicitly marked unavailable via `unavailableFact('unsupported-platform-leaf')` [packages/platform-linux/src/runtime.ts:21-60]().

Sources: `[packages/platform-linux/src/runtime.ts:1-80]()`

---

## HarmonyOS Platform (`hdc`)

The HarmonyOS platform module (`packages/platform-harmonyos/src/runtime.ts`) provides device communication and management via the HarmonyOS Device Connector (`hdc`) CLI utility.

### Transport and Execution
*   **Command Bridge**: Interacts with physical devices and emulators running OpenHarmony/HarmonyOS using `hdc shell` commands and package management wrappers.
*   **Operations**: Exposes device discovery, application installation/uninstallation, process lifecycle control, app logs (`hdc logcat`), and basic input injection.
*   **Unavailable Gaps**: Non-applicable mobile commands (such as iOS-specific CoreDevice pipelines) return structured unavailabilities [packages/platform-harmonyos/src/runtime.ts:1-70]().

Sources: `[packages/platform-harmonyos/src/runtime.ts:1-75]()`

---

## Amazon Vega OS/TV Runtimes

The Amazon Vega platform module (`packages/platform-vega/src/runtime.ts`) implements automation bindings for Amazon Vega OS and Vega TV devices.

### Runtimes and Capabilities
*   **TV Remote Integration**: Integrates directly with the `tv-remote` command surface to dispatch directional navigation (up, down, left, right, select, back, home) and media transport controls.
*   **Snapshot and Navigation**: Maps screen interaction primitives to Vega's display layout engine, providing snapshot observation and remote key-event injection.
*   **Runtime Facts**: Declares strict operation availability reflecting Vega's TV-centric command profile, disabling unsupported touch/gesture rungs while enabling remote control and app lifecycle operations [packages/platform-vega/src/runtime.ts:1-80]().

Sources: `[packages/platform-vega/src/runtime.ts:1-85]()`

---

# Page: Native Helpers (macOS, Android APKs, Snapshot Bridge)

# Native Helpers (macOS, Android APKs, Snapshot Bridge)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/snapshot-helper/README.md](android/snapshot-helper/README.md)
- [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityNodeReads.java](android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityNodeReads.java)
- [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityReadBatch.java](android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityReadBatch.java)
- [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeCapture.java](android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeCapture.java)
- [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeXml.java](android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeXml.java)
- [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/GestureViewportReader.java](android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/GestureViewportReader.java)
- [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/PointerEventSchedule.java](android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/PointerEventSchedule.java)
- [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/SnapshotInstrumentation.java](android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/SnapshotInstrumentation.java)
- [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/TouchCommandHandler.java](android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/TouchCommandHandler.java)
- [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/TouchPlan.java](android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/TouchPlan.java)
- [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/TouchPlanInjector.java](android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/TouchPlanInjector.java)
- [android/snapshot-helper/src/test/java/com/callstack/agentdevice/snapshothelper/AccessibilityReadBatchTest.java](android/snapshot-helper/src/test/java/com/callstack/agentdevice/snapshothelper/AccessibilityReadBatchTest.java)
- [android/snapshot-helper/src/test/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeXmlTest.java](android/snapshot-helper/src/test/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeXmlTest.java)
- [android/snapshot-helper/src/test/java/com/callstack/agentdevice/snapshothelper/GestureViewportReaderTest.java](android/snapshot-helper/src/test/java/com/callstack/agentdevice/snapshothelper/GestureViewportReaderTest.java)
- [android/snapshot-helper/src/test/java/com/callstack/agentdevice/snapshothelper/PointerEventScheduleTest.java](android/snapshot-helper/src/test/java/com/callstack/agentdevice/snapshothelper/PointerEventScheduleTest.java)
- [android/snapshot-helper/src/test/java/com/callstack/agentdevice/snapshothelper/SnapshotHelperTestSuite.java](android/snapshot-helper/src/test/java/com/callstack/agentdevice/snapshothelper/SnapshotHelperTestSuite.java)
- [apple/macos-helper/Sources/AgentDeviceMacOSHelper/AppWindowScreenshot.swift](apple/macos-helper/Sources/AgentDeviceMacOSHelper/AppWindowScreenshot.swift)
- [apple/macos-helper/Sources/AgentDeviceMacOSHelper/BackgroundInteraction.swift](apple/macos-helper/Sources/AgentDeviceMacOSHelper/BackgroundInteraction.swift)
- [apple/macos-helper/Sources/AgentDeviceMacOSHelper/GhostCursor.swift](apple/macos-helper/Sources/AgentDeviceMacOSHelper/GhostCursor.swift)
- [apple/macos-helper/Sources/AgentDeviceMacOSHelper/main.swift](apple/macos-helper/Sources/AgentDeviceMacOSHelper/main.swift)
- [apple/macos-helper/Tests/AgentDeviceMacOSHelperTests/AppWindowScreenshotTests.swift](apple/macos-helper/Tests/AgentDeviceMacOSHelperTests/AppWindowScreenshotTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedInteractionTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedInteractionTests.swift)
- [contracts/fixtures/runner-requests.json](contracts/fixtures/runner-requests.json)
- [docs/evidence/android-automation-performance-2026-10-19-base.json](docs/evidence/android-automation-performance-2026-10-19-base.json)
- [docs/evidence/android-automation-performance-2026-10-19-change.json](docs/evidence/android-automation-performance-2026-10-19-change.json)
- [docs/evidence/android-automation-performance-2026-10-19.md](docs/evidence/android-automation-performance-2026-10-19.md)
- [docs/evidence/android-e2e-parity-2026-10-19-cases.json](docs/evidence/android-e2e-parity-2026-10-19-cases.json)
- [docs/evidence/android-e2e-parity-2026-10-19-operations.json](docs/evidence/android-e2e-parity-2026-10-19-operations.json)
- [packages/platform-android/src/__tests__/touch-helper-session.test.ts](packages/platform-android/src/__tests__/touch-helper-session.test.ts)
- [packages/platform-android/src/__tests__/touch-helper.test.ts](packages/platform-android/src/__tests__/touch-helper.test.ts)
- [packages/platform-android/src/gesture-viewport.ts](packages/platform-android/src/gesture-viewport.ts)
- [packages/platform-android/src/touch-executor.ts](packages/platform-android/src/touch-executor.ts)
- [packages/platform-android/src/touch-helper.ts](packages/platform-android/src/touch-helper.ts)
- [packages/platform-android/src/touch-plan-lowering.ts](packages/platform-android/src/touch-plan-lowering.ts)
- [packages/platform-apple/src/__tests__/index-runner-requests.test.ts](packages/platform-apple/src/__tests__/index-runner-requests.test.ts)
- [packages/platform-apple/src/core/__tests__/display-inventory.test.ts](packages/platform-apple/src/core/__tests__/display-inventory.test.ts)
- [packages/platform-apple/src/core/display-inventory.ts](packages/platform-apple/src/core/display-inventory.ts)
- [packages/platform-apple/src/interactions.ts](packages/platform-apple/src/interactions.ts)
- [packages/platform-apple/src/os/macos/helper.test.ts](packages/platform-apple/src/os/macos/helper.test.ts)
- [packages/platform-apple/src/os/macos/helper.ts](packages/platform-apple/src/os/macos/helper.ts)
- [packages/platform-apple/src/os/macos/native-app-interactor.test.ts](packages/platform-apple/src/os/macos/native-app-interactor.test.ts)
- [test/integration/provider-scenarios/macos-desktop.test.ts](test/integration/provider-scenarios/macos-desktop.test.ts)
- [test/integration/provider-scenarios/macos-world.ts](test/integration/provider-scenarios/macos-world.ts)

</details>



The purpose of this page is to detail the architecture, protocols, and data flows of the platform-specific native helper binaries and packages used by `agent-device`. This includes the Swift-based `macos-helper` executable, the Android `snapshot-helper` instrumentation APK (which covers accessibility tree traversal, viewports, and touch/gesture injection protocols), and how these native components integrate with the TypeScript daemon and platform runtime gateway.

---

## macOS Helper (Swift Executable)

The `macos-helper` is a Swift command-line executable located in `apple/macos-helper/` that runs natively on the macOS host [packages/platform-apple/src/os/macos/helper.ts:160-164](). It provides deep automation capabilities for macOS desktops, menubars, and native applications by wrapping CoreGraphics, ApplicationServices, and Accessibility APIs (`AXUIElement`) [apple/macos-helper/Sources/AgentDeviceMacOSHelper/BackgroundInteraction.swift:1-4]().

### Implementation and Actions
The TypeScript daemon interacts with the binary by resolving its package root, checking source fingerprints, compiling or locating the release binary, and executing it via `runAppleToolCommand` or `runCmdBackground` [packages/platform-apple/src/os/macos/helper.ts:180-216](). It supports actions such as:
*   **Desktop & App Snapshots**: Traversing the accessibility hierarchy to produce structured node trees (`MacOsSnapshotNode`) [packages/platform-apple/src/os/macos/helper.ts:36-60]().
*   **Permissions Management**: Checking and modifying TCC permissions (Accessibility, Screen Recording, Input Monitoring) [packages/platform-apple/src/os/macos/helper.ts:32-32]().
*   **Background Interactions**: Delivering clicks, text insertion (`axSelectedText`, `key-events`), and value filling on background or frontmost applications using `BackgroundDeliveryMechanism` enums (`ax-press`, `ax-focus`, `key-events`) [apple/macos-helper/Sources/AgentDeviceMacOSHelper/BackgroundInteraction.swift:10-19]() [apple/macos-helper/Sources/AgentDeviceMacOSHelper/BackgroundInteraction.swift:85-162]().
*   **Ghost Cursor**: Rendering a visual cursor overlay during automated gestures (`AGENT_DEVICE_MACOS_GHOST_CURSOR`) [packages/platform-apple/src/os/macos/helper.ts:112-126]().

### Data Flow: macOS Native Helper Integration

```mermaid
graph TD
    TS["helper.ts (runMacOsPressAction)"] -->|"spawns executable"| HELPER["agent-device-macos-helper (Swift)"]
    HELPER -->|"AXUIElementCreateApplication"| AX["ApplicationServices APIs"]
    HELPER -->|"NSRunningApplication"| APP["App Lifecycle Management"]
    
    subgraph "Natural Language Space"
        S1["macOS App Click Action"] --> S2["Background Press Dispatch"]
    end
    subgraph "Code Entity Space"
        S1 -.->|"invokes"| TS
        S2 -.->|"executes"| HELPER
        AX -.->|"resolved by"| BackgroundInteraction["BackgroundInteraction.swift"]
    end
```
**Sources:** [packages/platform-apple/src/os/macos/helper.ts:180-216](), [apple/macos-helper/Sources/AgentDeviceMacOSHelper/BackgroundInteraction.swift:85-162]()

---

## Android Snapshot & Touch Helper APK

The `android/snapshot-helper` is an instrumentation APK (`com.callstack.agentdevice.snapshothelper`) designed to capture UI accessibility trees, viewports, and inject complex gesture plans without relying on `uiautomator dump` [android/snapshot-helper/README.md:3-7]().

### Architecture & Modes
The helper runs inside the target device via `adb shell am instrument` [android/snapshot-helper/README.md:35-41](). It operates in two primary execution models:
1.  **One-Shot Mode**: Spawns an instrumentation session, performs a single requested action (`snapshot`, `viewport`, or `gesture`), and exits [android/snapshot-helper/README.md:59-66]().
2.  **Persistent Session Mode (`sessionPort`)**: Keeps the instrumentation process alive, exposing a local TCP server on `127.0.0.1:<port>` that handles repeated short-lived connection commands (`snapshot`, `snapshot-immediate`, `input`, `focus`, `screenshot`, `viewport`, `gesture`, `quit`) [android/snapshot-helper/README.md:91-107]().

### Accessibility Tree Serialization
Inside `SnapshotInstrumentation.java`, accessibility node hierarchies are traversed recursively using `AccessibilityTreeXml.java` [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeXml.java:16-24]() and `AccessibilityTreeCapture.java` [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeCapture.java:36-41]().
*   **Interactive Windows**: Enables `FLAG_RETRIEVE_INTERACTIVE_WINDOWS` to capture multiple window roots (keyboards, system dialogs, status bars) in a single tree [android/snapshot-helper/README.md:4-7]() [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeCapture.java:26-34]().
*   **Batching**: Reads child accessibility nodes in batches of up to 8 using `AccessibilityReadBatch.java` on a shared worker pool to optimize traversal speed [android/snapshot-helper/README.md:54-55]() [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeXml.java:106-122]().

### Gesture and Viewport Protocols
Planned touch gestures are passed using the `android-touch-plan-v1` protocol [android/snapshot-helper/README.md:78-80]() via base64-encoded JSON payloads [packages/platform-android/src/touch-helper.ts:64-66](). The payload describes pointer trajectories (`swipe`, `transform`, `tap`), durations, and sample offsets [android/snapshot-helper/README.md:80-89]().
`GestureViewportReader.java` reads application boundaries and active `TYPE_INPUT_METHOD` window regions simultaneously, allowing touch planners to avoid flinging gestures into overlapping software keyboards [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/GestureViewportReader.java:10-29]().

### Data Flow: Android Snapshot & Touch Execution

```mermaid
sequenceDiagram
    participant TS as "touch-helper.ts / snapshot-helper-capture.ts"
    participant ADB as "ADB Executor"
    participant APK as "SnapshotInstrumentation.java"
    
    TS->>ADB: adb shell am instrument -w ...
    ADB->>APK: onCreate() / onStart()
    APK->>APK: AccessibilityTreeCapture.capture()
    APK->>APK: GestureViewportReader.readReading()
    APK->>ADB: INSTRUMENTATION_STATUS / Socket Response
    ADB->>TS: Output stream / Payload
    TS->>TS: parseInstrumentationRecords()
```
**Sources:** [android/snapshot-helper/README.md:35-114](), [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeCapture.java:36-41](), [packages/platform-android/src/touch-helper.ts:52-106]()

---

## Native Helpers Integration with the TypeScript Daemon

Native helpers integrate into the TypeScript daemon through platform runtime abstractions and session management. 
*   **Lifecycle Management**: The daemon checks helper version freshness against manifest versions, automatically building or pushing helper APKs (`prepareAndroidAutomationHelper`) or resolving binaries (`resolveInstalledMacOsHelperPath`) on session boot [packages/platform-apple/src/os/macos/helper.ts:184-186]() [packages/platform-android/src/touch-helper.ts:56-58]().
*   **Fallback Paths**: When persistent session connections time out or fail, components fall back to one-shot instrumentation commands or standard ADB/Simctl shells without failing the parent session [packages/platform-android/src/touch-helper.ts:136-154]().

### Code Entity Map: Native Helper Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Android Gesture Plan Execution"]
        NL2["macOS Background App Press"]
        NL3["Android Accessibility Snapshot"]
    end
    subgraph "Code Entity Space"
        CE1["executeAndroidTouchHelperPlan()"] --> CE2["runAndroidSnapshotHelperSessionTouchCommand()"]
        CE3["pressInBackground()"] --> CE4["BackgroundInteraction.swift"]
        CE5["AccessibilityTreeCapture.capture()"] --> CE6["SnapshotInstrumentation.java"]
    end
    NL1 -.-> CE1
    NL2 -.-> CE3
    NL3 -.-> CE5
```
**Sources:** [packages/platform-android/src/touch-helper.ts:52-106](), [apple/macos-helper/Sources/AgentDeviceMacOSHelper/BackgroundInteraction.swift:85-124](), [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeCapture.java:36-41]()

---
**Sources:** [android/snapshot-helper/README.md:1-124](), [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeCapture.java:1-163](), [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/AccessibilityTreeXml.java:1-157](), [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/GestureViewportReader.java:1-151](), [android/snapshot-helper/src/main/java/com/callstack/agentdevice/snapshothelper/SnapshotInstrumentation.java:1-100](), [apple/macos-helper/Sources/AgentDeviceMacOSHelper/BackgroundInteraction.swift:1-178](), [packages/platform-android/src/touch-helper.ts:1-155](), [packages/platform-apple/src/os/macos/helper.ts:1-216]()

---

# Page: Platform Runtime Gateway and Host Kit

# Platform Runtime Gateway and Host Kit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/contracts/src/platform-runtime-operations.ts](packages/contracts/src/platform-runtime-operations.ts)
- [packages/contracts/src/platform-runtime-unavailable.test.ts](packages/contracts/src/platform-runtime-unavailable.test.ts)
- [packages/contracts/src/platform-runtime-unavailable.ts](packages/contracts/src/platform-runtime-unavailable.ts)
- [packages/host-kit/src/internal/host-process-liveness.test.ts](packages/host-kit/src/internal/host-process-liveness.test.ts)
- [packages/host-kit/src/internal/host-process-stop-confirm.test.ts](packages/host-kit/src/internal/host-process-stop-confirm.test.ts)
- [packages/host-kit/src/internal/host-process-windows.test.ts](packages/host-kit/src/internal/host-process-windows.test.ts)
- [packages/host-kit/src/internal/host-process.ts](packages/host-kit/src/internal/host-process.ts)
- [packages/host-kit/src/process.ts](packages/host-kit/src/process.ts)
- [packages/platform-android/src/runtime.test.ts](packages/platform-android/src/runtime.test.ts)
- [packages/platform-android/src/runtime.ts](packages/platform-android/src/runtime.ts)
- [packages/platform-apple/src/runtime.test.ts](packages/platform-apple/src/runtime.test.ts)
- [packages/platform-apple/src/runtime.ts](packages/platform-apple/src/runtime.ts)
- [packages/platform-harmonyos/src/runtime.test.ts](packages/platform-harmonyos/src/runtime.test.ts)
- [packages/platform-harmonyos/src/runtime.ts](packages/platform-harmonyos/src/runtime.ts)
- [packages/platform-linux/src/runtime.test.ts](packages/platform-linux/src/runtime.test.ts)
- [packages/platform-linux/src/runtime.ts](packages/platform-linux/src/runtime.ts)
- [packages/platform-vega/src/runtime.ts](packages/platform-vega/src/runtime.ts)
- [packages/platform-web/src/__tests__/agent-browser-process-record.test.ts](packages/platform-web/src/__tests__/agent-browser-process-record.test.ts)
- [packages/platform-web/src/runtime.test.ts](packages/platform-web/src/runtime.test.ts)
- [packages/platform-web/src/runtime.ts](packages/platform-web/src/runtime.ts)
- [packages/provider-limrun/src/app-log-runtime.test.ts](packages/provider-limrun/src/app-log-runtime.test.ts)
- [packages/provider-limrun/src/app-log-runtime.ts](packages/provider-limrun/src/app-log-runtime.ts)
- [packages/provider-limrun/src/interaction-operations.ts](packages/provider-limrun/src/interaction-operations.ts)
- [packages/provider-webdriver/src/platform-runtime.test.ts](packages/provider-webdriver/src/platform-runtime.test.ts)
- [packages/provider-webdriver/src/platform-runtime.ts](packages/provider-webdriver/src/platform-runtime.ts)
- [src/__tests__/platform-runtime-runtime-hints.test.ts](src/__tests__/platform-runtime-runtime-hints.test.ts)
- [src/__tests__/provider-device-runtimes.test.ts](src/__tests__/provider-device-runtimes.test.ts)
- [src/__tests__/test-utils/builtin-plugin-inventory.ts](src/__tests__/test-utils/builtin-plugin-inventory.ts)
- [src/builtin-provider-plugins.ts](src/builtin-provider-plugins.ts)
- [src/daemon-composition.ts](src/daemon-composition.ts)
- [src/platform-runtime-android-adb-binding.test.ts](src/platform-runtime-android-adb-binding.test.ts)
- [src/platform-runtime-android-adb-host.test.ts](src/platform-runtime-android-adb-host.test.ts)
- [src/platform-runtime-android-adb-host.ts](src/platform-runtime-android-adb-host.ts)
- [src/platform-runtime-app-log-android-transport.ts](src/platform-runtime-app-log-android-transport.ts)
- [src/platform-runtime-app-log-process.test.ts](src/platform-runtime-app-log-process.test.ts)
- [src/platform-runtime-app-log-process.ts](src/platform-runtime-app-log-process.ts)
- [src/platform-runtime-gateway.test.ts](src/platform-runtime-gateway.test.ts)
- [src/platform-runtime-gateway.ts](src/platform-runtime-gateway.ts)
- [src/platform-runtime-operation-host.ts](src/platform-runtime-operation-host.ts)
- [src/provider-device-runtimes.ts](src/provider-device-runtimes.ts)
- [src/provider-limrun-runtime.ts](src/provider-limrun-runtime.ts)
- [src/sdk/android-adb.test.ts](src/sdk/android-adb.test.ts)
- [src/sdk/android-adb.ts](src/sdk/android-adb.ts)
- [src/sdk/limrun-runtime-dependencies.test.ts](src/sdk/limrun-runtime-dependencies.test.ts)
- [src/sdk/limrun-runtime-dependencies.ts](src/sdk/limrun-runtime-dependencies.ts)
- [website/docs/docs/build-an-integration.md](website/docs/docs/build-an-integration.md)

</details>



The platform runtime gateway manages device interaction routing by binding device requests to either local platform implementations (Apple, Android, Web, Linux, HarmonyOS, Vega) or remote cloud provider runtimes. It enforces uniform operation contracts, structured runtime unavailability semantics, and relies on the host-kit for process execution, command multiplexing, and toolchain probes.

---

## 1. Request-Bound Platform Runtime and Gateway Architecture

The platform runtime gateway (`createPlatformRuntimeGateway`) serves as the central multiplexer for device execution. When a client requests an operation against a target device, the gateway inspects the device's metadata (`platform`, `appleOs`, `kind`, `target`, `providerMode`), evaluates available capabilities, and resolves the correct `PlatformRuntimeOwner`.

```mermaid
graph TD
    Client[""ClientRequest""] --> Gateway[""createComposedPlatformRuntimeGateway src/platform-runtime-gateway.ts""]
    Gateway --> Inspect[""inspectFacts DeviceInfo""]
    Gateway --> Bind[""bind DeviceBinding""]
    Inspect --> Local[""localRuntimeOwner packages/contracts/src/platform-runtime.ts""]
    Inspect --> Provider[""providerRuntimeOwner packages/contracts/src/platform-runtime.ts""]
    Local --> Apple[""createApplePlatformRuntime""]
    Local --> Android[""createAndroidPlatformRuntime""]
    Local --> Web[""createPlatformRuntime web""]
    Provider --> Limrun[""createLimrunRuntime packages/provider-limrun""]
    Provider --> WebDriver[""createWebDriverPlatformRuntimeOwner packages/provider-webdriver""]

    sub-graph Code Entities
    Gateway
    Local
    Provider
    end
```
*Figure 1: Gateway Routing Architecture bridging high-level intent to concrete runtime factories.*

Sources: `src/platform-runtime-gateway.test.ts:30-128]`, `src/daemon-composition.ts:118-126]`, `packages/contracts/src/platform-runtime.ts:1-50]()`

---

## 2. Platform-Runtime Operations Contracts

Every platform runtime exposes a standardized set of operations defined in `PlatformRuntimeOperations`. These operations span app lifecycle, touch interaction, accessibility snapshot capture, log streaming, and device settings. Rather than letting individual platforms define arbitrary interfaces, capability domains are factored into distinct operation contracts.

| Capability Domain | Contract Module | Key Operations |
| :--- | :--- | :--- |
| **Application Lifecycle** | `application-lifecycle-runtime.ts` | `openApplication`, `closeApplication`, `listApps` |
| **Snapshot & Accessibility** | `snapshot-runtime.ts` | `captureSnapshot`, `readTextAtPoint` |
| **Gesture & Touch** | `touch-runtime.ts`, `gesture-runtime.ts` | `focusPoint`, `typeText`, `scroll` |
| **Settings & System** | `settings-runtime.ts`, `system-button-runtime.ts` | `setSetting`, `readSetting`, `home`, `appSwitcher` |
| **Diagnostics & Logging** | `app-log-runtime.ts`, `network-runtime.ts` | `appLogInspect`, `networkDump` |

The concrete operation bindings use runtime use declarations (`defineUse`) to statically enforce that required functions exist on the bound runtime instance before command execution [packages/contracts/src/platform-runtime-operations.ts:64-136]().

Sources: `packages/contracts/src/platform-runtime-operations.ts:1-136]`, `packages/contracts/src/platform-runtime-unavailable.ts:1-79]()`

---

## 3. Runtime Unavailability System and Refusal Taxonomy

When an operation is not supported by a target device, provider mode, or platform leaf, the runtime gateway does not throw arbitrary errors at execution time. Instead, it reports deterministic structured unavailability facts (`RuntimeOperationUnavailability`).

```mermaid
graph TD
    Check[""inspectFacts""] --> Evaluate{"Operation Supported?"}
    Evaluate -->|Yes| Available[""available: true""]
    Evaluate -->|No| Unavailable[""unavailableFact reason, hint""]
    Unavailable --> Reasons[""Unavailability Reasons""]
    Reasons --> R1[""unsupported-provider-mode""]
    Reasons --> R2[""unsupported-platform-leaf""]
    Reasons --> R3[""unsupported-device-kind""]
    Reasons --> R4[""owner-capability-missing""]

    sub-graph Code Entities
    Unavailable --> createUnavailablePlatformRuntimeFacts[""createUnavailablePlatformRuntimeFacts packages/contracts/src/platform-runtime-unavailable.ts""]
    end
```
*Figure 2: Runtime Unavailability evaluation flow and taxonomy mapping.*

The refusal reasons are strictly categorized:
- `unsupported-provider-mode`: The cloud or proxy provider mode does not route this operation (e.g., WebDriver limitations) [packages/provider-webdriver/src/platform-runtime.ts:87-126]().
- `unsupported-platform-leaf`: The specific target leaf (e.g., Web targets for keyboard actions or audio probe capture) lacks the physical or logical capability [packages/platform-web/src/runtime.ts:68-113]().
- `unsupported-device-kind`: The device kind (e.g., synthetic simulator vs physical device) cannot perform the operation [packages/platform-android/src/runtime.ts:71-125]().
- `owner-capability-missing`: The provider implementation does not expose the capability interface.

Sources: `packages/contracts/src/platform-runtime-unavailable.ts:35-135]`, `packages/provider-limrun/src/interaction-operations.ts:43-73]`, `packages/provider-webdriver/src/platform-runtime.ts:82-126]()`

---

## 4. Host-Kit Process, Exec, and Liveness Primitives

The host-kit (`@agent-device/host-kit`) provides low-level process management, command execution wrappers, and orphan process cleanup utilities used across local platform runtimes and daemons.

Key primitives include:
- `runCmd`: Executes system binaries with timeout guards and standardized exit code handling [src/sdk/limrun-runtime-dependencies.ts:102-113]().
- `withCommandHost`: Binds method scopes and execution environments to host configurations [src/sdk/limrun-runtime-dependencies.ts:18-20]().
- `OwnedProcessRecordStore`: Tracks background tool processes (such as `agent-browser` instances or test runners) associated with daemon sessions to guarantee cleanup on crash or shutdown [src/daemon-composition.ts:104-108]().

Sources: `src/daemon-composition.ts:52-108]`, `src/sdk/limrun-runtime-dependencies.ts:18-116]`

---

## 5. Toolchain Probes and Provisioning

Before executing platform-specific commands (such as ADB invocations, simctl wrappers, or xcrun operations), the runtime relies on toolchain probes to discover binaries, verify paths, and validate versions.

- **Version Resolution**: `readVersion()` extracts package version metadata for client-server compatibility checks [src/sdk/limrun-runtime-dependencies.ts:16-22]().
- **Tool Discovery**: Utilities like `which` and custom toolchain hooks verify environmental dependencies prior to invoking device readiness checks [packages/platform-android/src/runtime.test.ts:50-70]().
- **Dependency Wiring**: The daemon composition injects host environments and command executors into platform-specific factories (e.g., `createLimrunRuntimeDependencies`) to maintain strict separation between core business logic and host OS execution primitives [src/sdk/limrun-runtime-dependencies.ts:18-138]().

Sources: `src/sdk/limrun-runtime-dependencies.ts:1-138]`, `packages/platform-android/src/runtime.test.ts:47-70]()`

---

# Page: Providers and Device Clouds

# Providers and Device Clouds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [smithery.yaml](smithery.yaml)
- [src/__tests__/cli-config.test.ts](src/__tests__/cli-config.test.ts)
- [src/__tests__/cloud-connect-auth.test.ts](src/__tests__/cloud-connect-auth.test.ts)
- [src/__tests__/cloud-connect-profile.test.ts](src/__tests__/cloud-connect-profile.test.ts)
- [src/__tests__/cloud-connect-testmu.test.ts](src/__tests__/cloud-connect-testmu.test.ts)
- [src/__tests__/remote-connection.test.ts](src/__tests__/remote-connection.test.ts)
- [src/cli/commands/connection-context.test.ts](src/cli/commands/connection-context.test.ts)
- [src/cli/commands/connection-context.ts](src/cli/commands/connection-context.ts)
- [src/cli/commands/connection-presentation.ts](src/cli/commands/connection-presentation.ts)
- [src/cli/commands/connection-runtime.ts](src/cli/commands/connection-runtime.ts)
- [src/cli/commands/connection.ts](src/cli/commands/connection.ts)
- [src/cli/commands/react-devtools.ts](src/cli/commands/react-devtools.ts)
- [src/sdk/limrun.ts](src/sdk/limrun.ts)
- [test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts](test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts)
- [test/integration/remote-connection-process-isolation.test.ts](test/integration/remote-connection-process-isolation.test.ts)
- [website/docs/docs/aws-device-farm.md](website/docs/docs/aws-device-farm.md)
- [website/docs/docs/browserstack.md](website/docs/docs/browserstack.md)
- [website/docs/docs/device-clouds.md](website/docs/docs/device-clouds.md)
- [website/docs/docs/testmu.md](website/docs/docs/testmu.md)

</details>



This page provides a high-level overview of the provider plugin architecture and cloud/remote device provider integrations in `agent-device`. The platform abstracts physical hardware, local virtual runtimes, and remote cloud infrastructure behind a unified command and session interface.

For detailed documentation, refer to the child pages:
- [Provider Plugin Registry and Contracts](#5.1) — Plugin API (ADR 0034), manifests, credential fingerprinting, and the plugin validation script.
- [WebDriver Cloud Providers (TestMu, BrowserStack, AWS Device Farm)](#5.2) — The `@agent-device/provider-webdriver` integration, capability negotiation, and TestMu credential flows.
- [Limrun Provider](#5.3) — The `@agent-device/provider-limrun` package for session allocation, connection verification, and cloud runner wiring.

---

## Provider Architecture Overview

The agent daemon uses a provider-first integration model where execution targets are resolved via provider plugins or built-in runtimes. When a client executes `agent-device connect <provider>` or passes `--remote-config`, the CLI resolves profiles, fingerprints credentials, and establishes lease scopes before routing device commands [`src/cli/commands/connection-runtime.ts:63-147`].

```mermaid
graph TD
  sub0["CLI Command Input"] --> sub1["materializeRemoteConnectionForCommand"]
  sub1 --> sub2["primeProviderConnection"]
  sub2 --> sub3["resolveConnectProviderProfile"]
  sub3 --> sub4["Lease & Runtime Allocation"]
  sub4 --> sub5["AgentDeviceClient Execution"]

  classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for provider connection and materialization (`materializeRemoteConnectionForCommand`, `primeProviderConnection`, `resolveConnectProviderProfile`).*

Sources: `src/cli/commands/connection-runtime.ts:63-181`, `src/cli/commands/connection.ts:57-119`

---

## 5.1 Provider Plugin Registry and Contracts

The provider plugin architecture defines a strict separation between core daemon logic and external provider integrations. Plugins declare their capabilities, supported lease kinds, and required environment variables inside their package manifests using `agentDevicePlugin` metadata blocks [packages/provider-testmu/package.json:34-51].

Key aspects covered in the child page:
- **ADR 0034 & Plugin API**: Contracts governing how plugins register device runtimes, install routines, and artifact extractors.
- **Credential Fingerprinting**: Safe serialization of non-secret profiles without exposing private access tokens or API keys [website/docs/docs/device-clouds.md:38-41].
- **Builtin & External Inventory**: Discovery mechanisms for plugins like TestMu [`packages/provider-testmu/src/index.ts:1-27`] alongside core runtimes.
- **Validation Script**: The `scripts/check-provider-plugin.mjs` harness used in CI to verify plugin manifest conformance.

For details, see [Provider Plugin Registry and Contracts](#5.1).

Sources: `packages/provider-testmu/package.json:34-51`, `packages/provider-testmu/src/index.ts:1-27`, `website/docs/docs/device-clouds.md:27-41`

---

## 5.2 WebDriver Cloud Providers (TestMu, BrowserStack, AWS Device Farm)

Cloud providers that leverage WebDriver protocols are integrated via the `@agent-device/provider-webdriver` package. This layer translates agent commands into W3C WebDriver actions, handles cloud app uploads, and maps device feature profiles (such as orientation, locale, and network throttling) into vendor-specific capabilities like `bstack:options` [test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts:91-143].

```mermaid
graph TD
  node0["User Command open/install"] --> node1["bundledCloudWebDriverProvider"]
  node1 --> node2["createCloudWebDriverRuntime"]
  node2 --> node3["W3C WebDriver Session"]
  node3 --> node4["TestMu / BrowserStack / AWS Device Farm API"]

  classDef default stroke:#000,fill:none;
```
*Figure 2: Lease allocation and WebDriver runtime mapping across cloud providers (`bundledCloudWebDriverProvider`, `createCloudWebDriverRuntime`).*

Key aspects covered in the child page:
- **WebDriver Client & Interactor**: Abstracting element interaction, text typing with focus verification, and iOS snapshot capture over WebDriver sessions [website/docs/docs/device-clouds.md:52-55].
- **TestMu Integration**: Connection verification [`packages/provider-testmu/src/connection.ts:1-30`], environment variable bindings (`LT_USERNAME`, `LT_ACCESS_KEY`) [packages/provider-testmu/package.json:47-50], and plugin setup [`packages/provider-testmu/src/plugin.ts:1-30`].
- **Artifact Retrieval**: Post-close log, video, and report collection via `agent-device artifacts` [website/docs/docs/device-clouds.md:56-64].

For details, see [WebDriver Cloud Providers (TestMu, BrowserStack, AWS Device Farm)](#5.2).

Sources: `packages/provider-testmu/package.json:34-70`, `packages/provider-testmu/src/connection.ts:1-35`, `packages/provider-testmu/src/plugin.ts:1-35`, `test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts:35-150`, `website/docs/docs/device-clouds.md:1-64`

---

## 5.3 Limrun Provider

The `@agent-device/provider-limrun` package integrates on-demand virtualized iOS simulators and Android emulators through the Limrun cloud service. Unlike WebDriver-based cloud providers that allocate sessions during `open`, Limrun instances can be provisioned and verified during initial command preparation or explicitly via `agent-device connect limrun` [website/docs/docs/device-clouds.md:22-29].

Key aspects covered in the child page:
- **Session Allocation & Connection Verification**: Using `verifyLimrunConnection` to validate `LIMRUN_API_KEY` credentials and target availability [src/__tests__/cloud-connect-profile.test.ts:61-74].
- **Runtime Wiring**: Setting up platform runtimes for iOS and Android, app log streaming, and dependency configuration within client SDK integrations [`src/sdk/limrun.ts:1-40`].

For details, see [Limrun Provider](#5.3).

Sources: `src/sdk/limrun.ts:1-45`, `src/__tests__/cloud-connect-profile.test.ts:60-110`, `website/docs/docs/device-clouds.md:13-30`

---

# Page: Provider Plugin Registry and Contracts

# Provider Plugin Registry and Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [smithery.yaml](smithery.yaml)
- [src/__tests__/cloud-connect-testmu.test.ts](src/__tests__/cloud-connect-testmu.test.ts)
- [src/__tests__/platform-runtime-runtime-hints.test.ts](src/__tests__/platform-runtime-runtime-hints.test.ts)
- [src/__tests__/provider-device-runtimes.test.ts](src/__tests__/provider-device-runtimes.test.ts)
- [src/__tests__/test-utils/builtin-plugin-inventory.ts](src/__tests__/test-utils/builtin-plugin-inventory.ts)
- [src/builtin-provider-plugins.ts](src/builtin-provider-plugins.ts)
- [src/daemon-composition.ts](src/daemon-composition.ts)
- [src/platform-runtime-android-adb-binding.test.ts](src/platform-runtime-android-adb-binding.test.ts)
- [src/platform-runtime-android-adb-host.test.ts](src/platform-runtime-android-adb-host.test.ts)
- [src/platform-runtime-android-adb-host.ts](src/platform-runtime-android-adb-host.ts)
- [src/platform-runtime-app-log-android-transport.ts](src/platform-runtime-app-log-android-transport.ts)
- [src/platform-runtime-app-log-process.test.ts](src/platform-runtime-app-log-process.test.ts)
- [src/platform-runtime-app-log-process.ts](src/platform-runtime-app-log-process.ts)
- [src/platform-runtime-operation-host.ts](src/platform-runtime-operation-host.ts)
- [src/provider-device-runtimes.ts](src/provider-device-runtimes.ts)
- [src/provider-limrun-runtime.ts](src/provider-limrun-runtime.ts)
- [src/sdk/android-adb.test.ts](src/sdk/android-adb.test.ts)
- [src/sdk/android-adb.ts](src/sdk/android-adb.ts)
- [src/sdk/limrun-runtime-dependencies.test.ts](src/sdk/limrun-runtime-dependencies.test.ts)
- [src/sdk/limrun-runtime-dependencies.ts](src/sdk/limrun-runtime-dependencies.ts)
- [test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts](test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts)
- [website/docs/docs/testmu.md](website/docs/docs/testmu.md)

</details>



## Purpose and Scope

This section covers the provider plugin architecture defined by ADR 0034 in `agent-device`. It details how external and builtin device providers (such as cloud farms and virtual execution engines) register themselves via plugin manifests, authenticate using credential fingerprinting, expose typed `ProviderDeviceRuntime` interfaces, and undergo validation via the provider plugin check script.

Sources: [src/provider-device-runtimes.ts:1-58](), [packages/provider-testmu/package.json:34-51]()

---

## Provider Plugin API (ADR 0034) and Manifests

The provider plugin API allows third-party device providers to integrate with the `agent-device` daemon and CLI without modifying core packages. Plugins declare their metadata, API version, and execution constraints inside their package manifests using the `agentDevicePlugin` key.

For example, the TestMu plugin manifest configures its lease kind, artifact support, and credential variables as follows:

```json
"agentDevicePlugin": {
  "apiVersion": 1,
  "provider": "testmu",
  "entry": "./dist/plugin.mjs",
  "connection": {
    "leaseKind": "direct-device-provider",
    "requiresAppAttachment": false,
    "requiresRemoteDaemon": false,
    "supportsArtifacts": true,
    "supportsDeferredAppSelection": false,
    "supportsDirectPortReverse": false,
    "usesCloudWebDriverLease": true
  },
  "credentialVariables": [
    "LT_USERNAME",
    "LT_ACCESS_KEY"
  ]
}
```

Sources: [packages/provider-testmu/package.json:34-51]()

### Plugin Registration Flow

```mermaid
graph TD
    A["DaemonStart"] --> B["storePluginCandidates(host.env)"]
    B --> C["builtinProviderCandidates(host)"]
    C --> D["resolveProviderPlugins()"]
    D --> E["startProviderRegistry()"]
    E --> F["ProviderRuntimeComposition"]

    subgraph "Code Entities"
    B
    C
    D
    E
    end
```

Sources: [src/provider-device-runtimes.ts:25-58]()

---

## Credential Fingerprinting and Daemon Composition

During daemon initialization, runtime dependencies and provider compositions are constructed via `composeDaemonRuntimeDeps` and `createEmbeddedProviderRuntimeComposition`. Credential variables specified in plugin manifests are fingerprinted to detect changes in environment authentication tokens across daemon restarts.

The daemon runtime composition coordinates builtin providers and discovered plugin candidates into a unified runtime registry:

```typescript
export async function createEmbeddedProviderRuntimeComposition(
  host: HostEnvironment,
  candidates: readonly PluginCandidate[],
): Promise<ProviderRuntimeComposition> {
  const { resolveProviderPlugins, startProviderRegistry } =
    await import('@agent-device/plugins/registry');
  const resolved = await resolveProviderPlugins([
    ...builtinProviderCandidates(host),
    ...candidates,
  ]);
  const registry = await startProviderRegistry(resolved, host.env, PROVIDER_PLUGIN_POLICY);
  return Object.freeze({
    runtimes: Object.freeze(registry.registrations.map(({ runtime }) => runtime)),
    platformModules: Object.freeze(
      registry.registrations.map(({ runtime, platformModule }) => ({
        runtime,
        module: platformModule,
      })),
    ),
    inventory: registry.inventory,
    shutdown: registry.close,
  });
}
```

Sources: [src/daemon-composition.ts:84-113](), [src/provider-device-runtimes.ts:36-58]()

Sources: [src/daemon-composition.ts:84-113](), [src/provider-device-runtimes.ts:36-58]()

---

## Builtin Plugin Inventory and Provider Device Runtimes

All active providers implement the `ProviderDeviceRuntime` interface, exposing lease lifecycles, device inventory providers, and app installation capabilities. Concrete implementations wrap specific device backends, such as the `LimrunRuntime` wrapper around the Limrun API.

```mermaid
classDiagram
    class ProviderDeviceRuntime {
        <<interface>>
        +provider: DeviceProvider
        +leaseLifecycle: LeaseLifecycleProvider
        +deviceInventoryProvider: DeviceInventoryProvider
        +ownsDevice(device) boolean
        +getInteractor(device) Interactor
        +installApp(...)
        +shutdown() Promise
    }

    class LimrunRuntime {
        -implementation: LimrunRuntimeImplementation
        +provider: DeviceProvider
        +leaseLifecycle: LeaseLifecycleProvider
        +deviceInventoryProvider: DeviceInventoryProvider
        +ownsDevice(device) boolean
        +getInteractor(device) Interactor
        +installApp(...)
        +shutdown() Promise
    }

    ProviderDeviceRuntime <|-- LimrunRuntime : implements
```

Sources: [src/provider-limrun-runtime.ts:22-87](), [src/sdk/limrun-runtime-dependencies.ts:18-138]()

The `LimrunRuntime` delegates host mechanics and SDK dependencies to `createLimrunRuntimeDependencies`:

```typescript
export class LimrunRuntime implements ProviderDeviceRuntime {
  private readonly implementation: LimrunRuntimeImplementation;
  readonly provider = LIMRUN_PROVIDER;

  constructor(options: LimrunRuntimeOptions) {
    this.implementation = createLimrunRuntime(
      options,
      createLimrunRuntimeDependencies(captureSdkHost()),
    );
  }
  // ...
}
```

Sources: [src/provider-limrun-runtime.ts:22-32](), [src/sdk/limrun-runtime-dependencies.ts:18-21]()

Sources: [src/provider-limrun-runtime.ts:22-87](), [src/sdk/limrun-runtime-dependencies.ts:18-138]()

---

## The Plugin Check Script

To guarantee that provider plugins adhere to structural and contract requirements, the build and validation toolchain executes `scripts/check-provider-plugin.mjs`. This script inspects package exports, verifies manifest schemas, and ensures that exported entry points match the declared `apiVersion` and transport settings before publishing or test packaging.

Sources: [package.json:121-124]()

---

# Page: WebDriver Cloud Providers (TestMu, BrowserStack, AWS Device Farm)

# WebDriver Cloud Providers (TestMu, BrowserStack, AWS Device Farm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/fixtures/android-field-values.json](contracts/fixtures/android-field-values.json)
- [package.json](package.json)
- [packages/contracts/src/facades/snapshot.ts](packages/contracts/src/facades/snapshot.ts)
- [packages/contracts/src/snapshot-text.test.ts](packages/contracts/src/snapshot-text.test.ts)
- [packages/contracts/src/snapshot-text.ts](packages/contracts/src/snapshot-text.ts)
- [packages/contracts/src/snapshot-visibility.ts](packages/contracts/src/snapshot-visibility.ts)
- [packages/maestro/src/internal/runtime-port-geometry.ts](packages/maestro/src/internal/runtime-port-geometry.ts)
- [packages/maestro/src/internal/snapshot-policy.ts](packages/maestro/src/internal/snapshot-policy.ts)
- [packages/platform-android/src/__tests__/ui-hierarchy-field-metadata.test.ts](packages/platform-android/src/__tests__/ui-hierarchy-field-metadata.test.ts)
- [packages/platform-android/src/__tests__/ui-hierarchy-placeholder.test.ts](packages/platform-android/src/__tests__/ui-hierarchy-placeholder.test.ts)
- [packages/provider-testmu/README.md](packages/provider-testmu/README.md)
- [packages/provider-testmu/package.json](packages/provider-testmu/package.json)
- [packages/provider-testmu/src/connection.ts](packages/provider-testmu/src/connection.ts)
- [packages/provider-testmu/src/index.ts](packages/provider-testmu/src/index.ts)
- [packages/provider-testmu/src/plugin.ts](packages/provider-testmu/src/plugin.ts)
- [packages/provider-testmu/tsconfig.json](packages/provider-testmu/tsconfig.json)
- [packages/provider-testmu/tsdown.config.ts](packages/provider-testmu/tsdown.config.ts)
- [packages/provider-webdriver/src/capabilities.ts](packages/provider-webdriver/src/capabilities.ts)
- [packages/provider-webdriver/src/webdriver-client.test.ts](packages/provider-webdriver/src/webdriver-client.test.ts)
- [packages/provider-webdriver/src/webdriver-client.ts](packages/provider-webdriver/src/webdriver-client.ts)
- [packages/provider-webdriver/src/webdriver-interactor.test.ts](packages/provider-webdriver/src/webdriver-interactor.test.ts)
- [packages/provider-webdriver/src/webdriver-interactor.ts](packages/provider-webdriver/src/webdriver-interactor.ts)
- [packages/provider-webdriver/src/webdriver-ios-snapshot.test.ts](packages/provider-webdriver/src/webdriver-ios-snapshot.test.ts)
- [packages/provider-webdriver/src/webdriver-ios-snapshot.ts](packages/provider-webdriver/src/webdriver-ios-snapshot.ts)
- [packages/provider-webdriver/src/webdriver-scroll-frame.ts](packages/provider-webdriver/src/webdriver-scroll-frame.ts)
- [packages/provider-webdriver/src/webdriver-source.test.ts](packages/provider-webdriver/src/webdriver-source.test.ts)
- [packages/provider-webdriver/src/webdriver-source.ts](packages/provider-webdriver/src/webdriver-source.ts)
- [packages/proxy/package.json](packages/proxy/package.json)
- [scripts/__tests__/mcp-metadata.test.ts](scripts/__tests__/mcp-metadata.test.ts)
- [scripts/check-provider-plugin.mjs](scripts/check-provider-plugin.mjs)
- [scripts/sync-mcp-metadata.mjs](scripts/sync-mcp-metadata.mjs)
- [server.json](server.json)
- [smithery.yaml](smithery.yaml)
- [src/__tests__/cloud-connect-testmu.test.ts](src/__tests__/cloud-connect-testmu.test.ts)
- [test/integration/provider-scenarios/cloud-webdriver-ios-text-entry.test.ts](test/integration/provider-scenarios/cloud-webdriver-ios-text-entry.test.ts)
- [test/integration/provider-scenarios/cloud-webdriver-lease-http.test.ts](test/integration/provider-scenarios/cloud-webdriver-lease-http.test.ts)
- [test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts](test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts)
- [test/integration/provider-scenarios/cloud-webdriver-runtime.test.ts](test/integration/provider-scenarios/cloud-webdriver-runtime.test.ts)
- [test/integration/provider-scenarios/cloud-webdriver-test-server.ts](test/integration/provider-scenarios/cloud-webdriver-test-server.ts)
- [test/integration/provider-scenarios/stale-provider-runtime-admission.test.ts](test/integration/provider-scenarios/stale-provider-runtime-admission.test.ts)
- [website/docs/docs/testmu.md](website/docs/docs/testmu.md)

</details>



### Purpose and Scope
This section covers the implementation of remote cloud mobile execution within `agent-device`, specifically focusing on the `@agent-device/provider-webdriver` package and the TestMu plugin (`@agent-device/provider-testmu`). It details the W3C WebDriver client protocol, capability negotiation across commercial device clouds (TestMu, BrowserStack, AWS Device Farm), the `WebDriverInteractor` input and text-entry discipline, the translation of remote accessibility trees into unified snapshot formats, and plugin-specific credential verification flows.

Sources: `packages/provider-webdriver/src/webdriver-client.ts:71-108]`, `packages/provider-testmu/package.json:1-51]()`

---

## 1. WebDriver Client and Transport Layer

The `@agent-device/provider-webdriver` package communicates with cloud vendor grids via `WebDriverClient` [packages/provider-webdriver/src/webdriver-client.ts:71-80]() and `WebDriverTransport` [packages/provider-webdriver/src/webdriver-transport.ts]() classes. 

Because cloud device acquisition is non-idempotent and frequently slow (particularly for physical iOS devices on BrowserStack or AWS Device Farm), session creation implements an extended timeout policy (`DEFAULT_SESSION_CREATE_TIMEOUT_MS = 180_000` ms) [packages/provider-webdriver/src/webdriver-client.ts:18-20]() and refuses client-side retry logic on `POST /session` to avoid spawning redundant billing sessions [packages/provider-webdriver/src/webdriver-client.ts:83-88]().

```mermaid
graph TD
    subgraph "Agent Daemon"
        AI[WebDriverInteractor] --> WC[WebDriverClient]
        WC --> WT[WebDriverTransport]
    end
    subgraph "Cloud WebDriver Hub"
        WT -->|POST /session| GS[Cloud Grid Session]
        WT -->|POST /actions| GS
        WT -->|GET /appium/device/is_keyboard_shown| GS
    end

    classDef default stroke:#000,fill:#fff;
```
*Diagram: WebDriver Transport Pipeline from Interactor to Cloud Grid.*

Sources: `packages/provider-webdriver/src/webdriver-client.ts:71-112]`, `packages/provider-webdriver/src/webdriver-transport.ts()`

---

## 2. Capabilities Negotiation and Vendor Facades

Capabilities handling in `agent-device` abstracts differences between Appium-compliant grids. The capability builder (`capabilities.ts`) nests provider-specific parameters (such as `bstack:options` for BrowserStack or execution options for AWS Device Farm) without leaking legacy JSON Wire Protocol attributes into W3C `alwaysMatch` blocks [test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts:91-150]().

Vendor-specific adapters translate generic lease profiles into cloud-specific parameters:
* **BrowserStack**: Injects `bstack:options` containing project identifiers, build hashes, session titles, and device features [test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts:131-142]().
* **AWS Device Farm**: Validates device capability parameters against strict schema limitations at session preparation time [test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts:152-162]().
* **TestMu**: Configures remote execution parameters targeting TestMu mobile automation endpoints.

Sources: `packages/provider-webdriver/src/capabilities.ts()`, `test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts:91-150]()`

---

## 3. WebDriver Interactor and Input Discipline

Interactions against cloud WebDriver targets are driven by `WebDriverInteractor` [packages/provider-webdriver/src/webdriver-interactor.ts:120-127]() which implements the core `Interactor` interface.

To prevent silent failures where text keys are dispatched before an asynchronous WebView or native field takes text-entry focus (addressing #1658), the `fill` operation withholds keys until field readiness is verified [packages/provider-webdriver/src/webdriver-interactor.test.ts:15-32]().

```mermaid
graph TD
    subgraph "WebDriverInteractor.fill"
        T[Tap Coordinate x, y] --> CK{Check Keyboard / Active Element}
        CK -->|Focus Acquired| SK[Send Keys via /keys]
        CK -->|Timeout / Missed| EF[Throw text_entry_focus_not_observed]
    end

    classDef default stroke:#000,fill:#fff;
```
*Diagram: Text-Entry Focus Verification Flow in `WebDriverInteractor`.*

Sources: `packages/provider-webdriver/src/webdriver-interactor.ts:120-181]`, `packages/provider-webdriver/src/webdriver-interactor.test.ts:15-32]()`

---

## 4. iOS and Android Snapshot Over WebDriver

Cloud providers rely on page source XML extraction (`GET /source`) to construct the device snapshot tree. The parser module (`webdriver-source.ts`) transforms XML hierarchies into unified `RawSnapshotNode` graphs [packages/provider-webdriver/src/webdriver-source.ts:90-101]().

* **Android (UiAutomator2)**: Maps `text`, `content-desc`, `resource-id`, and `bounds` attributes into standard accessibility node properties, resolving hit-testing and editability dynamically [packages/provider-webdriver/src/webdriver-source.test.ts:10-86]().
* **iOS (XCUITest / Appium)**: Preserves native element attributes (`XCUIElementTypeButton`, `XCUIElementTypeTextField`, etc.) for semantic acquisition and snapshot interpretation [packages/provider-webdriver/src/webdriver-source.test.ts:107-121]().

Sources: `packages/provider-webdriver/src/webdriver-source.ts:90-101]`, `packages/provider-webdriver/src/webdriver-source.test.ts:10-121]`, `packages/provider-webdriver/src/webdriver-ios-snapshot.ts()`

---

## 5. TestMu Plugin and Credential Connection Flow

The `@agent-device/provider-testmu` package exposes a plugin manifest (`package.json`) registering the `testmu` provider with the daemon's plugin registry [packages/provider-testmu/package.json:34-51]().

Credential resolution and connection validation are handled via environment variables (`LT_USERNAME`, `LT_ACCESS_KEY`) and the verification routine `verifyTestMuConnection` [src/__tests__/cloud-connect-testmu.test.ts:11-83]().

```mermaid
graph TD
    subgraph "CLI / Connect Command"
        CLI[agent-device connect testmu] --> ENV[Read LT_USERNAME & LT_ACCESS_KEY]
        ENV --> VTC[verifyTestMuConnection]
        VTC --> PR[Generate Remote Config Profile]
        PR --> SState[Store Active Connection State]
    end

    classDef default stroke:#000,fill:#fff;
```
*Diagram: TestMu Connection and Credential Verification Flow.*

Sources: `packages/provider-testmu/package.json:34-51]`, `src/__tests__/cloud-connect-testmu.test.ts:11-83]`, `packages/provider-testmu/src/connection.ts()`

---

# Page: Limrun Provider

# Limrun Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertButtonChoiceTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertButtonChoiceTests.swift)
- [contracts/fixtures/ios-alert-button-choice.json](contracts/fixtures/ios-alert-button-choice.json)
- [packages/contracts/src/alert-contract.test.ts](packages/contracts/src/alert-contract.test.ts)
- [packages/contracts/src/alert-contract.ts](packages/contracts/src/alert-contract.ts)
- [packages/maestro/package.json](packages/maestro/package.json)
- [packages/platform-android/src/__tests__/alert-detection.test.ts](packages/platform-android/src/__tests__/alert-detection.test.ts)
- [packages/platform-android/src/deployment/native.ts](packages/platform-android/src/deployment/native.ts)
- [packages/platform-android/src/deployment/runtime.ts](packages/platform-android/src/deployment/runtime.ts)
- [packages/platform-apple/src/core/__tests__/simulator.test.ts](packages/platform-apple/src/core/__tests__/simulator.test.ts)
- [packages/platform-apple/src/core/simulator.ts](packages/platform-apple/src/core/simulator.ts)
- [packages/platform-apple/src/os/macos/helper-build.test.ts](packages/platform-apple/src/os/macos/helper-build.test.ts)
- [packages/platform-apple/src/readiness/runtime.test.ts](packages/platform-apple/src/readiness/runtime.test.ts)
- [packages/platform-apple/src/readiness/runtime.ts](packages/platform-apple/src/readiness/runtime.ts)
- [packages/platform-apple/src/shutdown/runtime.test.ts](packages/platform-apple/src/shutdown/runtime.test.ts)
- [packages/platform-apple/src/shutdown/runtime.ts](packages/platform-apple/src/shutdown/runtime.ts)
- [packages/provider-limrun/package.json](packages/provider-limrun/package.json)
- [packages/provider-limrun/src/client-options.test.ts](packages/provider-limrun/src/client-options.test.ts)
- [packages/provider-limrun/src/client-options.ts](packages/provider-limrun/src/client-options.ts)
- [packages/provider-limrun/src/connection-verification.test.ts](packages/provider-limrun/src/connection-verification.test.ts)
- [packages/provider-limrun/src/connection-verification.ts](packages/provider-limrun/src/connection-verification.ts)
- [packages/provider-limrun/src/interaction-operations.test.ts](packages/provider-limrun/src/interaction-operations.test.ts)
- [packages/provider-limrun/src/ios.ts](packages/provider-limrun/src/ios.ts)
- [packages/provider-limrun/src/runtime.ts](packages/provider-limrun/src/runtime.ts)
- [packages/provider-limrun/src/session-allocation.ts](packages/provider-limrun/src/session-allocation.ts)
- [packages/provision-kit/package.json](packages/provision-kit/package.json)
- [src/__tests__/limrun-runtime.test.ts](src/__tests__/limrun-runtime.test.ts)
- [src/cli/connection/connect-provider-adapters.ts](src/cli/connection/connect-provider-adapters.ts)
- [src/commands/capture/alert.ts](src/commands/capture/alert.ts)
- [website/docs/docs/limrun.md](website/docs/docs/limrun.md)

</details>



The `@agent-device/provider-limrun` package implements the provider runtime for Limrun cloud iOS simulators and Android emulators. It handles remote session allocation, credential and connection verification, platform-specific iOS and Android runtime initialization, app installation via asset storage, app-log runtimes, and host dependency wiring [packages/provider-limrun/package.json:1-22, packages/provider-limrun/src/runtime.ts:59-72].

---

## 1. Core Runtime Architecture and Registry

The Limrun provider plugin exposes a factory function `createLimrunRuntime` which instantiates `LimrunRuntimeImplementation` [packages/provider-limrun/src/runtime.ts:79-105]. This class implements the `ProviderDeviceRuntime` contract, managing lease lifecycles, app catalogs, inventory queries, and platform runtime owners [packages/provider-limrun/src/runtime.ts:107-145].

The architecture bridges user-facing cloud commands to cloud API clients (`@limrun/api`) via typed session wrappers for iOS and Android.

```mermaid
graph TD
  subcode["Natural-Language to Code Space"]
  CLI[""User CLI / SDK Lease Request""] --> Runtime[""createLimrunRuntime (packages/provider-limrun/src/runtime.ts)""]
  Runtime --> Impl[""LimrunRuntimeImplementation (packages/provider-limrun/src/runtime.ts)""]
  Impl --> Lease[""leaseLifecycle.allocate / release""]
  Impl --> IOS[""createLimrunIosSession (packages/provider-limrun/src/ios.ts)""]
  Impl --> Android[""createLimrunAndroidSession (packages/provider-limrun/src/android.ts)""]
  IOS --> ClientIOS[""LimrunIosClient (@limrun/api)""]
  Android --> ClientAndroid[""Android Instance Client (@limrun/api)""]
```
*Sources: [packages/provider-limrun/src/runtime.ts:79-145](), [packages/provider-limrun/src/ios.ts:54-80]*

---

## 2. Session Allocation and Lease Lifecycle

Lease allocation is managed through `leaseLifecycle.allocate` within `LimrunRuntimeImplementation` [packages/provider-limrun/src/runtime.ts:119-122]. The runtime supports two operational modes:
1. **Organization API Key Mode**: Uses `LIMRUN_API_KEY` to dynamically create, lease, and terminate cloud simulator/emulator instances [website/docs/docs/limrun.md:10-17, packages/provider-limrun/src/runtime.ts:159-164].
2. **Attached Instance Mode**: Binds directly to an already running instance via environment variables (`LIM_IOS_INSTANCE_URL`, `LIM_ANDROID_INSTANCE_URL`, etc.) without creating or destroying the backing cloud container [website/docs/docs/limrun.md:23-45].

```mermaid
sequenceDiagram
  participant Client as "ClientSDK / CLI"
  participant Runtime as "LimrunRuntimeImplementation (src/runtime.ts)"
  participant LimrunAPI as "Limrun Cloud API (@limrun/api)"
  participant Session as "LimrunRuntimeSession"

  Client->>Runtime: allocate(lease, context)
  alt API Key Provided
    Runtime->>LimrunAPI: iosInstances.create() / androidInstances.create()
    LimrunAPI-->>Runtime: Instance Metadata & Tokens
  else Attached Instance Variables
    Runtime->>Runtime: Read LIM_IOS_INSTANCE_URL / Token
  end
  Runtime->>Session: createLimrunIosSession() / createLimrunAndroidSession()
  Runtime-->>Client: DeviceInfo & Active Session
```
*Sources: [website/docs/docs/limrun.md:10-45](), [packages/provider-limrun/src/runtime.ts:119-122](), [packages/provider-limrun/src/ios.ts:54-80]*

To prevent Limrun's inactivity timeout from terminating idle sessions during long agent thinking steps, the runtime supports an optional keep-alive loop (`LIMRUN_KEEP_ALIVE=1`) which pings the leased instance every 30 seconds [website/docs/docs/limrun.md:52-55, packages/provider-limrun/src/runtime.ts:57-64].

Sources: [website/docs/docs/limrun.md:10-55](), [packages/provider-limrun/src/runtime.ts:57-122]()

---

## 3. Connection Verification and Credentials

Before running commands, the CLI runs connection verification via `verifyLimrunConnection` [src/cli/connection/connect-provider-adapters.ts:77-80]. This process validates user credentials or instance bearer tokens against the Limrun region endpoint without provisioning resources.

| Validation Target | Environment Variables Checked | Failure Behavior |
| :--- | :--- | :--- |
| **API Key Mode** | `LIMRUN_API_KEY`, `LIMRUN_REGION` | Fails with invalid credential error. |
| **Attached iOS** | `LIM_IOS_INSTANCE_URL`, `LIM_IOS_INSTANCE_TOKEN` | Partial sets fail; daemon marks instance `failed` [website/docs/docs/limrun.md:32]. |
| **Attached Android** | `LIM_ANDROID_INSTANCE_URL`, `LIM_ANDROID_INSTANCE_TOKEN`, `LIM_ANDROID_INSTANCE_ADB_URL` | Partial sets fail verification. |

Sources: [website/docs/docs/limrun.md:8-45](), [src/cli/connection/connect-provider-adapters.ts:32-81]()

---

## 4. iOS and Android Runtimes

### iOS Runtime
The iOS runtime (`LimrunIosSession`) initializes a Limrun iOS client via `createIosInstanceClient` [packages/provider-limrun/src/ios.ts:54-80]. App installation utilizes Limrun's asset storage (`limrun.assets.getOrUpload`) to push signed artifacts before invoking `client.installApp()` [packages/provider-limrun/src/ios.ts:82-116]. 

The Limrun iOS interactor (`LimrunIosInteractor`) handles deep links, application launching, text input readiness (verifying field focus before typing), and automated system alert resolution (such as App Tracking Transparency prompts) using English preference heuristics [website/docs/docs/limrun.md:74-78, packages/provider-limrun/src/ios.ts:178-208].

### Android Runtime
The Android runtime establishes an ADB WebSocket tunnel (`startAdbTunnel`) to route standard ADB commands, device UI hierarchy parsing, and snapshot helpers through the remote cloud emulator [website/docs/docs/limrun.md:72, __tests__/limrun-runtime.test.ts:112-120]. Port reverse mappings (such as Metro bundler ports) are configured over the ADB tunnel during initialization [website/docs/docs/limrun.md:46, 72].

Sources: [website/docs/docs/limrun.md:72-78](), [packages/provider-limrun/src/ios.ts:54-208](), [src/__tests__/limrun-runtime.test.ts:112-120]()

---

## 5. App-Log Runtime and Dependency Wiring

The Limrun provider receives platform runtime dependencies through `LimrunRuntimeDependencies`, wiring host utilities, tool execution paths, and logging hooks into the session environment [packages/provider-limrun/src/runtime.ts:79-91]. 

App logs (iOS syslog and Android logcat equivalents) are surfaced through the `LimrunAppLogReader` abstraction, enabling log streaming and debugging pipelines during cloud test executions [packages/provider-limrun/src/runtime.ts:47-48].

Sources: [packages/provider-limrun/src/runtime.ts:40-91]()

---

# Page: Client SDK

# Client SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/0034-provider-plugin-registry.md](docs/adr/0034-provider-plugin-registry.md)
- [packages/contracts/src/client-gesture.ts](packages/contracts/src/client-gesture.ts)
- [packages/contracts/src/facades/client.ts](packages/contracts/src/facades/client.ts)
- [src/__tests__/agent-device-client-gesture-tap.test.ts](src/__tests__/agent-device-client-gesture-tap.test.ts)
- [src/agent-device-client.ts](src/agent-device-client.ts)
- [src/client/client-types.ts](src/client/client-types.ts)
- [src/commands/command-input.ts](src/commands/command-input.ts)
- [src/commands/interaction/index.test.ts](src/commands/interaction/index.test.ts)
- [src/commands/interaction/index.ts](src/commands/interaction/index.ts)
- [src/commands/interaction/metadata.ts](src/commands/interaction/metadata.ts)
- [src/host.test.ts](src/host.test.ts)
- [src/host.ts](src/host.ts)
- [src/mcp/__tests__/command-tools-gesture-tap.test.ts](src/mcp/__tests__/command-tools-gesture-tap.test.ts)
- [src/sdk/index.test.ts](src/sdk/index.test.ts)
- [src/sdk/index.ts](src/sdk/index.ts)
- [test/integration/installed-package-metro.test.ts](test/integration/installed-package-metro.test.ts)
- [website/docs/docs/client-api.md](website/docs/docs/client-api.md)

</details>



The **Client SDK** provides a programmatic TypeScript interface for interacting with the `agent-device` daemon [website/docs/docs/client-api.md:7-9](). It abstracts the underlying transport layers into a structured, type-safe API [website/docs/docs/client-api.md:7-8]() for controlling physical and virtual devices across supported platforms [src/sdk/index.ts:7-10]().

## Overview

The SDK is designed around the `AgentDeviceClient` interface, which organizes functionality into logical namespaces such as devices, applications, and interactions. It handles session lifecycle, command routing, and result normalization [src/agent-device-client.ts:78-154]().

### System Mapping: Client to Daemon

The following diagram illustrates how the Client SDK entities map to the execution pipeline within the Daemon.

**Client-to-Daemon Execution Flow**
```mermaid
graph TD
  subgraph "Client SDK (Code Entity Space)"
    A["createAgentDeviceClient()"] -- "creates" --> B["AgentDeviceClient"]
    B -- "calls" --> C["execute()"]
    C -- "uses" --> D["createDaemonTransport()"]
  end

  subgraph "Daemon (Code Entity Space)"
    D -- "HTTP POST" --> E["createDaemonHttpServer()"]
    E -- "routes" --> F["createRequestHandler()"]
    F -- "executes" --> G["COMMAND_DESCRIPTORS"]
  end

  subgraph "Natural Language Space"
    direction LR
    H["User Script"] --> I["Command Request"]
    I --> J["Device Action"]
  end

  A -.-> H
  C -.-> I
  G -.-> J
```
Sources: [src/agent-device-client.ts:78-83](), [src/agent-device-client.ts:116-151](), [src/sdk/index.ts:3-10]()

## Key Components

### AgentDeviceClient API
The primary entry point is the `createAgentDeviceClient` factory [website/docs/docs/client-api.md:33](). It returns an object with namespaced methods that cover the entire command surface.
*   **Typed Results**: The SDK uses typed result maps to provide specific TypeScript types for command outputs [website/docs/docs/client-api.md:18]().
*   **Normalizers**: Raw JSON responses from the daemon are processed by normalizer modules [src/agent-device-client.ts:36-53]() to provide consistent object shapes.
*   **Response Levels**: Supports `digest`, `default`, and `full` views to control the verbosity of data returned by the daemon [src/agent-device-client.ts:112-115]().

For details, see [AgentDeviceClient API](#6.1).

Sources: [website/docs/docs/client-api.md:33-48](), [src/agent-device-client.ts:36-53](), [src/agent-device-client.ts:112-115]()

### Configuration and Transport
The client is configured via `AgentDeviceClientConfig`, which includes connection details, session preferences, and platform-specific paths [website/docs/docs/client-api.md:44]().

| Configuration Field | Description |
| :--- | :--- |
| `daemonBinding` | Authentication and instance pinning configuration [src/agent-device-client.ts:86-88](). |
| `daemonLifecycle` | Management policy for embedded or remote daemon processes [website/docs/docs/client-api.md:93-103](). |
| `responseLevel` | Response verbosity control (`digest`, `default`, `full`) [src/agent-device-client.ts:112-115](). |
| `signal` | AbortSignal for request cancellation [src/agent-device-client.ts:127-130](). |

Sources: [src/agent-device-client.ts:78-151](), [packages/contracts/src/facades/client.ts:31-43]()

### Metro and React Native Integration
The SDK includes specialized support for React Native development via integration helpers [src/agent-device-client.ts:64-108](). This includes:
*   **Companion Tunnel**: Establishing a bridge between the local Metro bundler and the remote device [test/integration/installed-package-metro.test.ts:167-189]().
*   **Reloading**: Programmatic triggering of Metro reloads [src/agent-device-client.ts:91]().
*   **Session Runtime**: Reading and recording Metro session runtime hints [src/agent-device-client.ts:97-108]().

For details, see [Metro and React Native Integration](#6.2).

Sources: [src/agent-device-client.ts:64-108](), [test/integration/installed-package-metro.test.ts:167-189]()

### Remote Daemon, Proxy, and Artifact Handling
When interacting with remote daemons or device clouds, the SDK manages artifact uploads and downloads [website/docs/docs/client-api.md:75-89]().
*   **Cloud Artifacts**: Retrieving session videos, logs, and outputs from cloud providers [website/docs/docs/client-api.md:75-89]().
*   **Artifact Adapters**: Local artifact handling through `createLocalArtifactAdapter` [website/docs/docs/client-api.md:37]().

For details, see [Remote Daemon, Proxy, and Artifact Handling](#6.3).

Sources: [website/docs/docs/client-api.md:37](), [website/docs/docs/client-api.md:75-89]()

## Command Pipeline Architecture

The SDK transforms high-level method calls into structured request objects that are sent over the transport layer [src/agent-device-client.ts:116-151]().

**Request Transformation Diagram**
```mermaid
graph TD
  subgraph "Client Side"
    A["client.apps.open()"] -- "prepares request" --> B["InternalRequestOptions"]
    B -- "buildRequestFlags" --> C["DaemonRequest"]
  end

  subgraph "Wire Protocol"
    C -- "transport()" --> D["Daemon Transport"]
  end

  subgraph "Daemon Side"
    D -- "HTTP POST" --> E["createDaemonHttpServer()"]
    E -- "dispatch" --> F["Handler Chain"]
  end
```
Sources: [src/agent-device-client.ts:116-151](), [src/commands/command-flags.ts:1-10]() (referenced)

## Related Pages
*   [AgentDeviceClient API](#6.1) — Detailed breakdown of client namespaces, factory options, and normalizers.
*   [Metro and React Native Integration](#6.2) — Deep dive into the Metro companion, tunneling, and CDP interfaces.
*   [Remote Daemon, Proxy, and Artifact Handling](#6.3) — Technical details on remote proxies, uploads, and artifact management.

---

# Page: AgentDeviceClient API

# AgentDeviceClient API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/0034-provider-plugin-registry.md](docs/adr/0034-provider-plugin-registry.md)
- [docs/evidence/android-long-scroll-2026-10-19-results.json](docs/evidence/android-long-scroll-2026-10-19-results.json)
- [docs/evidence/android-long-scroll-2026-10-19.md](docs/evidence/android-long-scroll-2026-10-19.md)
- [packages/ad-script/src/internal/__tests__/script-utils.test.ts](packages/ad-script/src/internal/__tests__/script-utils.test.ts)
- [packages/ad-script/src/internal/__tests__/script.test.ts](packages/ad-script/src/internal/__tests__/script.test.ts)
- [packages/ad-script/src/internal/script-utils.ts](packages/ad-script/src/internal/script-utils.ts)
- [packages/ad-script/src/internal/script.ts](packages/ad-script/src/internal/script.ts)
- [packages/contracts/src/cli-flags.ts](packages/contracts/src/cli-flags.ts)
- [packages/contracts/src/client-app.ts](packages/contracts/src/client-app.ts)
- [packages/contracts/src/client-gesture.ts](packages/contracts/src/client-gesture.ts)
- [packages/contracts/src/facades/client.ts](packages/contracts/src/facades/client.ts)
- [packages/contracts/src/request-envelope.ts](packages/contracts/src/request-envelope.ts)
- [packages/daemon/src/core/context.ts](packages/daemon/src/core/context.ts)
- [scripts/integration-progress-model.ts](scripts/integration-progress-model.ts)
- [src/__tests__/agent-device-client-gesture-tap.test.ts](src/__tests__/agent-device-client-gesture-tap.test.ts)
- [src/agent-device-client.ts](src/agent-device-client.ts)
- [src/client/client-normalizers.test.ts](src/client/client-normalizers.test.ts)
- [src/client/client-normalizers.ts](src/client/client-normalizers.ts)
- [src/client/client-types.ts](src/client/client-types.ts)
- [src/commands/command-flags.ts](src/commands/command-flags.ts)
- [src/commands/command-input.ts](src/commands/command-input.ts)
- [src/commands/interaction/index.test.ts](src/commands/interaction/index.test.ts)
- [src/commands/interaction/index.ts](src/commands/interaction/index.ts)
- [src/commands/interaction/metadata.ts](src/commands/interaction/metadata.ts)
- [src/commands/management/app.ts](src/commands/management/app.ts)
- [src/commands/management/output.test.ts](src/commands/management/output.test.ts)
- [src/commands/management/output.ts](src/commands/management/output.ts)
- [src/commands/schema/cli-help-gestures.ts](src/commands/schema/cli-help-gestures.ts)
- [src/host.test.ts](src/host.test.ts)
- [src/host.ts](src/host.ts)
- [src/mcp/__tests__/command-tools-gesture-tap.test.ts](src/mcp/__tests__/command-tools-gesture-tap.test.ts)
- [src/sdk/index.test.ts](src/sdk/index.test.ts)
- [src/sdk/index.ts](src/sdk/index.ts)
- [test/integration/installed-package-metro.test.ts](test/integration/installed-package-metro.test.ts)
- [website/docs/docs/client-api.md](website/docs/docs/client-api.md)

</details>



## Purpose and Scope

This page documents the `AgentDeviceClient` programmatic TypeScript API, implemented in `[src/agent-device-client.ts:78-81]()` and defined across client contracts in `[src/client/client-types.ts:1-21]()`. The client SDK provides typed, deterministic automation over devices and sessions by communicating with the daemon's JSON-RPC transport layer, avoiding the overhead and parsing complexity of shell CLI commands.

---

## Factory and Configuration

Clients are instantiated via the `createAgentDeviceClient()` factory function, which accepts an `AgentDeviceClientConfig` options object and an optional dependency injection container (`[src/agent-device-client.ts:78-81]()`).

### Configuration Options and Lifecycle

The factory validates `daemonLifecycle` options (`'managed'` or `'attach'`) and binds daemon authentication credentials (`[src/agent-device-client.ts:85-88]()`). 

| Option | Type | Description |
| :--- | :--- | :--- |
| `session` | `string` | Default session identifier for requests [website/docs/docs/client-api.md:46-48]() |
| `daemonLifecycle` | `'managed'` \| `'attach'` | Controls whether the client starts/manages an embedded daemon or attaches to an existing one [website/docs/docs/client-api.md:99-103]() |
| `daemonBinding` | `DaemonBinding` | Security pin/identity constraints for daemon communication [src/agent-device-client.ts:88]() |
| `responseLevel` | `ResponseLevel` | Default payload verbosity (`'default'`, `'digest'`, `'full'`) [src/agent-device-client.ts:114]() |

Embedded hosts are started via `startAgentDevice()`, returning an `AgentDeviceHost` handle containing the corresponding `clientConfig` [test/integration/installed-package-metro.test.ts:102-104]().

Sources: `[src/agent-device-client.ts:78-88]()`, `[website/docs/docs/client-api.md:32-45]()`, `[test/integration/installed-package-metro.test.ts:98-107]()`

---

## Client Architecture and Namespaces

The `AgentDeviceClient` facade groups operations into logical namespaces that mirror the system's capabilities (`[src/client/client-types.ts:169-176]()`).

### Data Flow Diagram: Command Execution Pipeline

Title: Client Command Pipeline
```mermaid
graph TD
    User["UserCode"] --> Namespace["ClientNamespaceHandler"]
    Namespace --> Projection["prepareDaemonCommandRequest"]
    Projection --> Merged["MergedClientOptions"]
    Merged --> Exec["execute"]
    Exec --> Guard["createRequestGuard"]
    Guard --> Transport["createDaemonTransport"]
    Transport --> Server["DaemonHTTPProtocol"]
    Server --> Response["DaemonResponse"]
    Response --> Normalizer["ClientNormalizer"]
    Normalizer --> Return["TypedResult"]
```
Sources: `[src/agent-device-client.ts:116-154]`, `[src/client/client-normalizers.ts:53-125]()`

---

## Command Execution Pipeline

All namespace methods delegate to the internal `execute()` function defined in `[src/agent-device-client.ts:116-154]()`. 

The execution pipeline performs the following steps:
1. **Option Merging:** Merges global client configuration with per-call overrides (`[src/agent-device-client.ts:123]()`).
2. **Request Guarding:** Generates an execution `requestId` and wraps execution in `createRequestGuard()` to respect cancellation signals (`[src/agent-device-client.ts:127-129]()`).
3. **Envelope Construction:** Builds a `DaemonWireRequest` object containing the resolved `session`, `command`, `positionals`, `flags`, and `meta` (`[src/agent-device-client.ts:131-138]()`).
4. **Transport Dispatch:** Submits the request using `createDaemonTransport()` (`[src/agent-device-client.ts:143-151]()`).
5. **Error Interception:** Inspects the response wrapper and throws structured errors via `throwDaemonError()` if `response.ok` is false (`[src/agent-device-client.ts:152-154]()`).

Sources: `[src/agent-device-client.ts:116-154]()`, `[src/daemon-client/daemon-client.ts:1-5]()`

---

## Typed Command Results and CommandResultMap

The client maps commands to strongly typed results via `CommandResultMap` (`[src/client/client-types.ts:155]()`). This ensures strict output checking for actions like `rotate`, `clipboard`, and `viewport`.

### Natural Language to Code Entity Space: Command Results

Title: Result Types Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["RotateDeviceCommand"]
        NL2["ReadClipboardCommand"]
        NL3["GetViewportCommand"]
    end

    subgraph "CodeEntitySpace"
        CE1["RotateCommandResult"]
        CE2["ClipboardCommandResult"]
        CE3["ViewportCommandResult"]
    end

    subgraph "TypeScriptRegistry"
        TR["CommandResultMap"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE1 --> TR
    CE2 --> TR
    CE3 --> TR
```
Sources: `[src/client/client-types.ts:147-176]`, `[packages/contracts/src/facades/client.ts:1-145]()`

---

## Response Level Logic

The client supports response verbosity levels (`'default'`, `'digest'`, `'full'`) governed by `ResponseLevel` (`[src/agent-device-client.ts:32]()`). 

When a non-default response level is configured (`isLeveledResponse()`), the client bypasses per-command normalizers to return the raw, enriched daemon payload structure (`[src/agent-device-client.ts:113-115]()`). This prevents flat normalized interfaces from dropping rich diagnostic or cost metrics (`[src/commands/interaction/index.ts:86-97]()`).

Sources: `[src/agent-device-client.ts:32-115]`, `[src/commands/interaction/index.ts:86-97]()`

---

## Client Normalizers

Before delivering responses to callers, the client applies normalization utilities from `[src/client/client-normalizers.ts:1-48]()` to coerce daemon outputs into well-typed domain objects.

### Natural Language to Code Entity Space: Normalizers

Title: Normalizer Transformation Map
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["RawDeviceRecord"]
        N2["RawSessionRecord"]
        N3["RawDeployRecord"]
    end

    subgraph "CodeEntitySpace"
        CE1["normalizeDevice"]
        CE2["normalizeSession"]
        CE3["normalizeDeployResult"]
    end

    subgraph "OutputDomain"
        O1["AgentDeviceDevice"]
        O2["AgentDeviceSession"]
        O3["AppDeployResult"]
    end

    N1 --> CE1 --> O1
    N2 --> CE2 --> O2
    N3 --> CE3 --> O3
```

Key normalizer functions include:
- `normalizeDevice()`: Coerces raw device dictionaries into `AgentDeviceDevice` instances (`[src/client/client-normalizers.ts:107-125]()`).
- `normalizeSession()`: Formats active session metadata and embedded device attributes (`[src/client/client-normalizers.ts:149-177]()`).
- `normalizeDeployResult()`: Resolves application bundles and identifiers following deployment (`[src/client/client-normalizers.ts:53-68]()`).

Sources: `[src/client/client-normalizers.ts:53-177]()`, `[src/agent-device-client.ts:35-53]()`

---

# Page: Metro and React Native Integration

# Metro and React Native Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agents/code-ownership.md](docs/agents/code-ownership.md)
- [scripts/layering/process-globals-policy.test.ts](scripts/layering/process-globals-policy.test.ts)
- [scripts/layering/process-globals-policy.ts](scripts/layering/process-globals-policy.ts)
- [src/__tests__/cli-config.test.ts](src/__tests__/cli-config.test.ts)
- [src/__tests__/cloud-connect-auth.test.ts](src/__tests__/cloud-connect-auth.test.ts)
- [src/__tests__/cloud-connect-profile.test.ts](src/__tests__/cloud-connect-profile.test.ts)
- [src/__tests__/remote-connection.test.ts](src/__tests__/remote-connection.test.ts)
- [src/cli/commands/connection-context.test.ts](src/cli/commands/connection-context.test.ts)
- [src/cli/commands/connection-context.ts](src/cli/commands/connection-context.ts)
- [src/cli/commands/connection-presentation.ts](src/cli/commands/connection-presentation.ts)
- [src/cli/commands/connection-runtime.ts](src/cli/commands/connection-runtime.ts)
- [src/cli/commands/connection.ts](src/cli/commands/connection.ts)
- [src/cli/commands/react-devtools.ts](src/cli/commands/react-devtools.ts)
- [src/sdk/artifacts.test.ts](src/sdk/artifacts.test.ts)
- [src/sdk/artifacts.ts](src/sdk/artifacts.ts)
- [src/sdk/host.ts](src/sdk/host.ts)
- [src/sdk/limrun-host-scope.test.ts](src/sdk/limrun-host-scope.test.ts)
- [src/sdk/limrun.ts](src/sdk/limrun.ts)
- [src/sdk/metro.ts](src/sdk/metro.ts)
- [src/sdk/remote-config.ts](src/sdk/remote-config.ts)
- [test/integration/remote-connection-process-isolation.test.ts](test/integration/remote-connection-process-isolation.test.ts)
- [website/docs/docs/aws-device-farm.md](website/docs/docs/aws-device-farm.md)
- [website/docs/docs/browserstack.md](website/docs/docs/browserstack.md)
- [website/docs/docs/device-clouds.md](website/docs/docs/device-clouds.md)

</details>



The `agent-device` system provides specialized infrastructure for managing React Native applications, specifically focusing on the Metro bundler lifecycle, remote debugging via the Chrome DevTools Protocol (CDP), and React DevTools connectivity through secure tunnels [src/sdk/metro.ts:1-20](), [src/cli/commands/react-devtools.ts:5-12]().

Sources: [src/sdk/metro.ts:1-20](), [src/cli/commands/react-devtools.ts:5-12]()

## Metro Bundler Companion Tunnel

To support remote development and CI environments where the device and the Metro bundler are not on the same local network, `agent-device` implements a **Companion Tunnel**. This tunnel bridges a local Metro instance to a remote proxy, allowing the device to fetch bundles as if it were local.

### Architecture and Data Flow

The companion tunnel operates as a background process that establishes a WebSocket connection to a remote bridge, proxying requests between the remote device and the local Metro server [src/cli/commands/connection-runtime.ts:5-5](), [src/sdk/metro.ts:8-13]().

Sources: [src/cli/commands/connection-runtime.ts:5-5](), [src/sdk/metro.ts:8-13]()

Title: Companion Tunnel Request Flow
```mermaid
sequenceDiagram
    participant D as "RemoteDevice"
    participant S as "RemoteBridgeServer"
    participant C as "CompanionWorker"
    participant M as "LocalMetroServer"

    D->>S: "HTTP GET /index.bundle"
    S->>C: "WebSocket Frame (MetroTunnelRequestMessage)"
    C->>M: "HTTP GET /index.bundle"
    M-->>C: "200 OK (Bundle JS)"
    C->>S: "WebSocket Frame (MetroTunnelResponseMessage)"
    S-->>D: "200 OK (Bundle JS)"
```
Sources: [src/sdk/metro.ts:8-13]()

## Auto-Companion Lifecycle

The runtime preparation utilities manage the lifecycle of this tunnel automatically. They ensure that a companion tunnel runs only when a bridged connection requires it [src/cli/commands/connection-runtime.ts:5-5](), [src/sdk/metro.ts:16-20]().

| Function | Responsibility |
| :--- | :--- |
| `prepareMetroRuntime` | High-level orchestrator that initializes Metro and validates tunnel state [src/sdk/metro.ts:16-20]() |
| `stopMetroTunnel` | Stops active tunnel connections and cleans up active background processes [src/cli/commands/connection-runtime.ts:5-5](), [src/sdk/metro.ts:8-13]() |

Sources: [src/cli/commands/connection-runtime.ts:5-5](), [src/sdk/metro.ts:16-20]()

## React DevTools Passthrough

`agent-device` facilitates React DevTools connectivity by pinning versions and managing companion processes for inspection tools [src/cli/commands/react-devtools.ts:5-12]().

### Technical Implementation

The integration delegates execution to specialized commands within the React Native package boundary [src/cli/commands/react-devtools.ts:5-12]().
*   **Command Execution**: `runReactDevtoolsCommand` wraps `runReactDevtools` from `@agent-device/react-native` [src/cli/commands/react-devtools.ts:5-12]().
*   **Output Handling**: Standard CLI output writer handles JSON or text formatting of the devtools status [src/cli/commands/react-devtools.ts:10-10]().

Sources: [src/cli/commands/react-devtools.ts:5-12]()

## Chrome DevTools Protocol (CDP) Interface

The CDP interface permits direct inspection and script evaluation against the React Native JavaScript runtime environment.

### CDP Command Routing

Commands targeting CDP are routed via the CLI and daemon infrastructure to establish local WebSocket proxies or execute snippets directly against registered debug targets [src/cli/commands/connection-runtime.ts:11-11]().

Sources: [src/cli/commands/connection-runtime.ts:11-11]()

## Code Entity Map: Metro & Companion

The following diagram bridges natural language concepts of Metro management to their corresponding code entities.

Title: Metro Integration Code Map
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PrepareMetroRuntime"]
        B["StopMetroTunnel"]
        C["RunReactDevtools"]
    end

    subgraph "CodeEntitySpace"
        A --> PREPARE["prepareMetroRuntime() in src/sdk/metro.ts"]
        B --> STOP["stopMetroTunnel() in src/cli/commands/connection-runtime.ts"]
        C --> DEVTOOLS["runReactDevtoolsCommand() in src/cli/commands/react-devtools.ts"]
    end

    PREPARE -.->|"invokes"| DEVTOOLS
```
Sources: [src/sdk/metro.ts:16-20](), [src/cli/commands/connection-runtime.ts:5-5](), [src/cli/commands/react-devtools.ts:5-12]()

---

# Page: Remote Daemon, Proxy, and Artifact Handling

# Remote Daemon, Proxy, and Artifact Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agents/code-ownership.md](docs/agents/code-ownership.md)
- [packages/capture-kit/src/durable-resource-envelope.ts](packages/capture-kit/src/durable-resource-envelope.ts)
- [packages/contracts/src/__tests__/lease-scope.test.ts](packages/contracts/src/__tests__/lease-scope.test.ts)
- [packages/contracts/src/daemon-http.test.ts](packages/contracts/src/daemon-http.test.ts)
- [packages/contracts/src/daemon-http.ts](packages/contracts/src/daemon-http.ts)
- [packages/contracts/src/lease-scope.ts](packages/contracts/src/lease-scope.ts)
- [packages/daemon/src/core/config.ts](packages/daemon/src/core/config.ts)
- [packages/daemon/src/core/session-tenant-scope.ts](packages/daemon/src/core/session-tenant-scope.ts)
- [packages/daemon/src/resources/__tests__/lease-registry.test.ts](packages/daemon/src/resources/__tests__/lease-registry.test.ts)
- [packages/daemon/src/resources/lease-registry-scope.ts](packages/daemon/src/resources/lease-registry-scope.ts)
- [packages/daemon/src/resources/lease-registry.ts](packages/daemon/src/resources/lease-registry.ts)
- [packages/daemon/src/server/request-router.ts](packages/daemon/src/server/request-router.ts)
- [packages/daemon/src/sessions/__tests__/request-admission.test.ts](packages/daemon/src/sessions/__tests__/request-admission.test.ts)
- [packages/daemon/src/sessions/handlers/__tests__/lease.test.ts](packages/daemon/src/sessions/handlers/__tests__/lease.test.ts)
- [packages/daemon/src/sessions/handlers/lease.ts](packages/daemon/src/sessions/handlers/lease.ts)
- [packages/daemon/src/sessions/request-admission.ts](packages/daemon/src/sessions/request-admission.ts)
- [packages/daemon/src/sessions/request-handler-chain.ts](packages/daemon/src/sessions/request-handler-chain.ts)
- [packages/proxy/README.md](packages/proxy/README.md)
- [packages/proxy/src/daemon-proxy.test.ts](packages/proxy/src/daemon-proxy.test.ts)
- [packages/proxy/src/daemon-proxy.ts](packages/proxy/src/daemon-proxy.ts)
- [packages/proxy/src/index.ts](packages/proxy/src/index.ts)
- [scripts/layering/process-globals-policy.test.ts](scripts/layering/process-globals-policy.test.ts)
- [scripts/layering/process-globals-policy.ts](scripts/layering/process-globals-policy.ts)
- [src/__tests__/remote-connection-proxy-allocate-by-spec.test.ts](src/__tests__/remote-connection-proxy-allocate-by-spec.test.ts)
- [src/__tests__/remote-connection-proxy-lease-id.test.ts](src/__tests__/remote-connection-proxy-lease-id.test.ts)
- [src/__tests__/remote-connection.fixtures.ts](src/__tests__/remote-connection.fixtures.ts)
- [src/cli/commands/proxy-lease-device.ts](src/cli/commands/proxy-lease-device.ts)
- [src/cli/commands/proxy.ts](src/cli/commands/proxy.ts)
- [src/daemon-client/__tests__/daemon-client-lease-header.test.ts](src/daemon-client/__tests__/daemon-client-lease-header.test.ts)
- [src/daemon-client/__tests__/daemon-client-transport.test.ts](src/daemon-client/__tests__/daemon-client-transport.test.ts)
- [src/daemon-client/daemon-client-rpc.test.ts](src/daemon-client/daemon-client-rpc.test.ts)
- [src/daemon-client/daemon-client-rpc.ts](src/daemon-client/daemon-client-rpc.ts)
- [src/daemon-client/daemon-client-transport.ts](src/daemon-client/daemon-client-transport.ts)
- [src/daemon-composition-credentials.test.ts](src/daemon-composition-credentials.test.ts)
- [src/sdk/artifacts.test.ts](src/sdk/artifacts.test.ts)
- [src/sdk/artifacts.ts](src/sdk/artifacts.ts)
- [src/sdk/host.ts](src/sdk/host.ts)
- [src/sdk/limrun-host-scope.test.ts](src/sdk/limrun-host-scope.test.ts)
- [src/sdk/metro.ts](src/sdk/metro.ts)
- [src/sdk/remote-config.ts](src/sdk/remote-config.ts)
- [test/integration/provider-scenarios/remote-daemon-client.test.ts](test/integration/provider-scenarios/remote-daemon-client.test.ts)
- [test/integration/provider-scenarios/remote-proxy-artifact-tenant.test.ts](test/integration/provider-scenarios/remote-proxy-artifact-tenant.test.ts)
- [test/integration/provider-scenarios/remote-proxy-parity.test.ts](test/integration/provider-scenarios/remote-proxy-parity.test.ts)
- [test/integration/provider-scenarios/remote-proxy-request-diagnostics.test.ts](test/integration/provider-scenarios/remote-proxy-request-diagnostics.test.ts)
- [test/wire-compat/ledger.json](test/wire-compat/ledger.json)
- [test/wire-compat/surface.ts](test/wire-compat/surface.ts)
- [test/wire-compat/wire-mutations.test.ts](test/wire-compat/wire-mutations.test.ts)
- [website/docs/docs/plugins.md](website/docs/docs/plugins.md)
- [website/docs/docs/remote-proxy.md](website/docs/docs/remote-proxy.md)

</details>



The `agent-device` ecosystem supports remote operation where the CLI client and the background daemon run on different machines. This capability is facilitated by a remote daemon proxy, an artifact upload/download pipeline, and a resumable upload protocol.

## Overview of Remote Operations

When the CLI connects to a remote daemon (e.g., via `agent-device connect proxy`), the client detects the remote environment and initiates the artifact preparation pipeline `[src/daemon-client.ts:29-40]()` (or equivalent transport adapters).

### Data Flow: Local vs Remote
1.  **Local Mode**: The client communicates with a local daemon via Unix Sockets or Loopback HTTP. Artifacts (like `.ipa` or `.apk` files) are referenced by local file paths.
2.  **Remote Mode**: The client must upload local artifacts to the remote daemon's temporary storage before issuing commands. Conversely, generated artifacts (screenshots, recordings) must be downloaded back to the client machine `[packages/remote/src/daemon-artifacts.ts:32-78]().

Sources: `[src/daemon-client.ts:29-40]()`, `[packages/remote/src/daemon-artifacts.ts:32-78]()`

## Remote Daemon Proxy

The `DaemonProxyServer` acts as an intermediary that fronts a local daemon and exposes it over a public-facing HTTP endpoint. It handles token translation, request forwarding, and URL rewriting for resumable uploads.

### Proxy Implementation
The proxy is created via `createDaemonProxyServer` `[packages/proxy/src/daemon-proxy.ts:37-44]()`. It performs the following key tasks:
*   **Token Translation**: Validates the client token from the remote agent and replaces it with the upstream token required by the local daemon `[packages/proxy/src/daemon-proxy.ts:74-79]()`.
*   **Route Filtering**: Only exposes a subset of the daemon's API: `/health`, `/rpc`, `/upload`, and `/artifacts` `[packages/proxy/src/daemon-proxy.ts:57-61]()`.
*   **URL Rewriting**: For direct/resumable uploads, the proxy rewrites the upload URLs returned by the daemon to point back to the proxy's public address `[packages/proxy/src/daemon-proxy.ts:189-206]()`.

### Proxy Logic Diagram
The following diagram bridges natural language requests to code entities in `packages/proxy/src/daemon-proxy.ts`.

Title: "Daemon Proxy Request Forwarding"
```mermaid
sequenceDiagram
    participant C as "Remote Client"
    participant P as "DaemonProxyServer"
    participant D as "Upstream Daemon"

    C->>P: "POST /rpc (Authorization: Bearer client-token)"
    Note over P: "isAuthorized(req, options.clientToken)"
    P->>D: "POST /rpc (Authorization: Bearer upstream-token)"
    D-->>P: "200 OK (Result)"
    P-->>C: "200 OK (Result)"

    C->>P: "POST /upload/preflight"
    P->>D: "POST /upload/preflight"
    D-->>P: "200 OK (JSON with upload.url)"
    Note over P: "rewriteUploadPreflightResponse()"
    P-->>C: "200 OK (JSON with proxy upload.url)"
```
Sources: `[packages/proxy/src/daemon-proxy.ts:37-44]`, `[packages/proxy/src/daemon-proxy.ts:57-61]`, `[packages/proxy/src/daemon-proxy.ts:74-79]`, `[packages/proxy/src/daemon-proxy.ts:189-206]()`

## Artifact Upload Pipeline

The `uploadArtifact` function manages the transmission of local files to the daemon `[packages/remote/src/upload-client.ts:46-95]()`. It uses a multi-stage strategy to optimize performance and reliability.

### 1. Upload Preflight
Before uploading, the client sends metadata (SHA-256 hash, size, filename) to `/upload/preflight` `[packages/remote/src/upload-client.ts:192-217]()`.
*   **Cache Hit**: If the daemon already has an artifact with the same hash, it returns a cache hit and the `uploadId` immediately, skipping the byte transfer `[packages/remote/src/upload-client.ts:59-61]()`.
*   **Direct Upload**: The daemon may provide a specific URL and headers for a resumable/direct upload `[packages/remote/src/upload-client.ts:62-71]()`.

### 2. Resumable and Legacy Uploads
If a cache hit does not occur:
*   **Direct Upload**: The client attempts to stream the file to the provided direct URL `[packages/remote/src/upload-client.ts:105-114]()`.
*   **Legacy Fallback**: If direct upload fails or is unsupported, the client falls back to a standard chunked POST to `/upload` `[packages/remote/src/upload-client.ts:145-180]()`.

### Upload Strategy Entity Map
The following diagram maps high-level upload operations to code entities in `packages/remote/src/upload-client.ts`.

Title: "Upload Client Entity Mapping"
```mermaid
graph TD
    UC["uploadArtifact()"] --> PRE["requestUploadPreflight()"]
    PRE -->|cacheHit| DONE["Return uploadId"]
    PRE -->|direct-upload| DU["uploadDirectArtifact()"]
    DU -->|failure| LU["uploadLegacyArtifact()"]
    LU --> POST["POST /upload"]
    
    subgraph "Code Entities"
        UC
        PRE
        DU
        LU
    end

    subgraph "Daemon Endpoints"
        POST
        PF_EP["POST /upload/preflight"]
    end

    PRE -.-> PF_EP
```
Sources: `[packages/remote/src/upload-client.ts:46-95]`, `[packages/remote/src/upload-client.ts:105-114]`, `[packages/remote/src/upload-client.ts:145-180]`, `[packages/remote/src/upload-client.ts:192-217]()`

## Artifact Download and Request Preparation

When a command like `screenshot` or `record` is issued to a remote daemon, the client-side `prepareRemoteRequestArtifacts` function modifies the request `[packages/remote/src/daemon-artifacts.ts:32-78]()`.

### Request Modification
1.  **Output Path Redirection**: The client changes the output flag or positional path to a temporary remote path (e.g., `remote:/tmp/artifact.png`) `[packages/remote/src/daemon-artifacts.ts:205-224]()`.
2.  **Tracking**: The client records the intended local destination in `clientArtifactPaths` `[packages/remote/src/daemon-artifacts.ts:106-120]()`.
3.  **Post-Execution Download**: After the daemon returns a successful response containing artifact metadata, the client calls `downloadRemoteArtifact` to pull the file from the daemon's `/artifacts/:id` endpoint `[packages/remote/src/daemon-artifacts.ts:255-270]()`.

### Key Functions
| Function | File | Description |
| :--- | :--- | :--- |
| `prepareRemoteRequestArtifacts` | `[packages/remote/src/daemon-artifacts.ts:32]()` | Entry point for preparing remote requests and uploading needed packages. |
| `uploadArtifact` | `[packages/remote/src/upload-client.ts:46]()` | High-level orchestrator for artifact transmission. |
| `downloadRemoteArtifact` | `[packages/remote/src/artifact-download.ts:15]()` | Downloads a file from the daemon and saves it locally. |
| `streamFileToHttpRequest` | `[packages/remote/src/upload-stream.ts:5]()` | Low-level utility for streaming file buffers to HTTP with progress tracking. |

Sources: `[packages/remote/src/daemon-artifacts.ts:32-78]`, `[packages/remote/src/daemon-artifacts.ts:106-120]`, `[packages/remote/src/daemon-artifacts.ts:255-270]`, `[packages/remote/src/upload-client.ts:46-95]`, `[packages/remote/src/artifact-download.ts:15]`, `[packages/remote/src/upload-stream.ts:5]()`

## Daemon-Side Handling

On the daemon, the HTTP server handles artifact-related routes via `createDaemonHttpServer` `[packages/daemon/src/server/http/http-server.ts:61-84]()`.

### Upload Routes
The daemon supports two primary upload mechanisms:
*   **Legacy `/upload`**: Handled by HTTP route handlers that accept chunked transfers and store them in the daemon's artifact directory `[packages/daemon/src/server/upload-http.ts:110-118]()`.
*   **Resumable `/upload/:id`**: Implemented for large file transfers that can survive network interruptions `[packages/daemon/src/server/upload-http.ts:115-116]()`.

### Artifact Tracking
The daemon tracks artifacts using tracking utilities `[packages/daemon/src/resources/artifact-tracking.ts:12-13]()`. Artifacts are typically associated with a `requestId` and are cleaned up after a configurable TTL or when the session closes to prevent disk exhaustion.

Sources: `[packages/daemon/src/server/http/http-server.ts:61-84]`, `[packages/daemon/src/server/upload-http.ts:110-118]`, `[packages/daemon/src/resources/artifact-tracking.ts:12-13]()`

---

# Page: Replay, Testing, and Observability

# Replay, Testing, and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/maestro/src/internal/__tests__/export-navigation.test.ts](packages/maestro/src/internal/__tests__/export-navigation.test.ts)
- [packages/maestro/src/internal/export-flow.ts](packages/maestro/src/internal/export-flow.ts)
- [packages/maestro/src/internal/export-navigation.ts](packages/maestro/src/internal/export-navigation.ts)
- [packages/maestro/src/internal/export-types.ts](packages/maestro/src/internal/export-types.ts)
- [src/cli/commands/__tests__/replay-maestro-export.test.ts](src/cli/commands/__tests__/replay-maestro-export.test.ts)
- [src/commands/replay/index.test.ts](src/commands/replay/index.test.ts)
- [src/commands/replay/index.ts](src/commands/replay/index.ts)
- [website/docs/docs/replay-e2e.md](website/docs/docs/replay-e2e.md)

</details>



This page provides an overview of the execution engine for automated tests and scripts, compatibility with external tools like Maestro, performance profiling capabilities, and the observability stack used for debugging and diagnostics.

For deep technical details, refer to the following child pages:
- [Replay Engine and Test Runner](#7.1) — The `.ad` script format, script execution, test suites, sharding, and retry logic.
- [Maestro Compatibility Layer](#7.2) — YAML flow parsing, command mapping, assertions, and variable scopes.
- [Performance Profiling and Tracing](#7.3) — Profiling commands, `xctrace`, `simpleperf`/`perfetto`, and tracing backends.
- [Observability: Logs, Network, and Screenshot Diff](#7.4) — Log streaming, network traffic capture, and visual regression snapshot comparison.

## Replay Engine and Test Runner

The Replay Engine is responsible for executing `.ad` scripts (the agent-device native execution format) and YAML-based flows. It features a robust test runner capable of discovery, sharding, and parallel or serial execution across multiple target devices [website/docs/docs/replay-e2e.md:1-126](). 

Users work in two passes: exploring and recording actions via snapshots and interactions, and subsequently replaying the recorded `.ad` scripts for deterministic validation [website/docs/docs/replay-e2e.md:11-17](). The `replay` command handles single script runs, while `test` processes folders or globs of scripts as an E2E suite [src/commands/replay/index.ts:38-45]().

For details, see [Replay Engine and Test Runner](#7.1).

### Test Execution Flow

The following diagram illustrates the high-level transition from CLI command input to script execution.

```mermaid
graph TD
    subgraph "CLI Space"
        CLI["index.ts"] -- "reads input" --> Reader["replayCliReader"]
    end

    subgraph "Daemon Space"
        Reader -- "writes request" --> Writer["replayDaemonWriter"]
    end

    subgraph "Replay Runtime"
        Writer -- "interprets" --> Script[".ad script file"]
    end

    linkStyle 0,1,2 stroke-width:2px;
```
Sources: [src/commands/replay/index.ts:38-75]()

---

## Maestro Compatibility Layer

Agent-device provides a native compatibility layer for **Maestro**, allowing users to run existing Maestro YAML flows directly on agent-device infrastructure [website/docs/docs/replay-e2e.md:9](). This layer translates Maestro-specific commands, assertions, and app configurations into the underlying agent-device command surface and runtime operations [packages/maestro/src/internal/export-flow.ts:51-99]().

For details, see [Maestro Compatibility Layer](#7.2).

---

## Performance Profiling and Tracing

The performance subsystem provides tooling for measuring application responsiveness, frame rates, and resource utilization during test execution. It integrates with platform-native diagnostic engines such as `xctrace` on Apple platforms and `simpleperf`/`perfetto` on Android.

For details, see [Performance Profiling and Tracing](#7.3).

---

## Observability: Logs, Network, and Screenshot Diff

To simplify failure analysis, the platform captures a wide array of telemetry and artifacts during sessions. This includes real-time log streaming from system daemons (`syslog`, `logcat`), network traffic capture, and automated screenshot diffing leveraging OCR and region-based splitting.

For details, see [Observability: Logs, Network, and Screenshot Diff](#7.4).

### Observability Entity Mapping

```mermaid
graph LR
    subgraph "Observability Concept"
        NET["Network Traffic"]
        VIS["Visual Regression"]
    end

    subgraph "Code Implementation"
        NET_C["replay-e2e.md"]
        VIS_C["export-flow.ts"]
    end

    NET --- NET_C
    VIS --- VIS_C
```
Sources: [website/docs/docs/replay-e2e.md:113-122](), [packages/maestro/src/internal/export-flow.ts:51-99]()

---

### Comparison of Replay Modes

| Feature | .ad (Native) | Maestro YAML |
| :--- | :--- | :--- |
| **Parser** | Native script parser | Maestro YAML Parser |
| **Interactions** | Standard Command Surface | `packages/maestro` Runtime |
| **Variables** | Environment/Shell (`AD_VAR_`) | YAML Env / Context |

Sources: [src/commands/replay/index.ts:31-35](), [packages/maestro/src/internal/export-flow.ts:1-20]()

---

# Page: Replay Engine and Test Runner

# Replay Engine and Test Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/0012-interactive-replay.md](docs/adr/0012-interactive-replay.md)
- [docs/adr/0016-active-session-script-publication.md](docs/adr/0016-active-session-script-publication.md)
- [docs/adr/0017-parameterized-recorded-inputs.md](docs/adr/0017-parameterized-recorded-inputs.md)
- [docs/adr/0018-unified-event-journal.md](docs/adr/0018-unified-event-journal.md)
- [docs/adr/0020-composable-recorded-fragments.md](docs/adr/0020-composable-recorded-fragments.md)
- [docs/adr/0024-screen-recording-provable-signal.md](docs/adr/0024-screen-recording-provable-signal.md)
- [docs/adr/0028-capability-family-cell-vocabulary.md](docs/adr/0028-capability-family-cell-vocabulary.md)
- [packages/daemon/src/execution/interaction/internal/__tests__/interaction-touch-response.test.ts](packages/daemon/src/execution/interaction/internal/__tests__/interaction-touch-response.test.ts)
- [packages/daemon/src/execution/interaction/internal/interaction-touch-response.ts](packages/daemon/src/execution/interaction/internal/interaction-touch-response.ts)
- [packages/daemon/src/sessions/__tests__/replay-repair/session-replay-repair-empty-tail.test.ts](packages/daemon/src/sessions/__tests__/replay-repair/session-replay-repair-empty-tail.test.ts)
- [packages/daemon/src/sessions/__tests__/replay-target/session-replay-dispatch-selector-miss.test.ts](packages/daemon/src/sessions/__tests__/replay-target/session-replay-dispatch-selector-miss.test.ts)
- [packages/maestro/src/internal/__tests__/export-navigation.test.ts](packages/maestro/src/internal/__tests__/export-navigation.test.ts)
- [packages/maestro/src/internal/export-flow.ts](packages/maestro/src/internal/export-flow.ts)
- [packages/maestro/src/internal/export-navigation.ts](packages/maestro/src/internal/export-navigation.ts)
- [packages/maestro/src/internal/export-types.ts](packages/maestro/src/internal/export-types.ts)
- [packages/replay-port/package.json](packages/replay-port/package.json)
- [packages/replay-port/src/daemon-port/__tests__/session-replay-resume.test.ts](packages/replay-port/src/daemon-port/__tests__/session-replay-resume.test.ts)
- [packages/replay-port/src/daemon-port/__tests__/session-replay-runtime-failure-response.test.ts](packages/replay-port/src/daemon-port/__tests__/session-replay-runtime-failure-response.test.ts)
- [packages/replay-port/src/daemon-port/session-replay-resume.ts](packages/replay-port/src/daemon-port/session-replay-resume.ts)
- [packages/replay-port/src/daemon-port/session-replay-runtime-failure-response.ts](packages/replay-port/src/daemon-port/session-replay-runtime-failure-response.ts)
- [packages/replay-port/tsconfig.json](packages/replay-port/tsconfig.json)
- [packages/test-kit/src/target-classification-fixtures.ts](packages/test-kit/src/target-classification-fixtures.ts)
- [src/cli/commands/__tests__/replay-maestro-export.test.ts](src/cli/commands/__tests__/replay-maestro-export.test.ts)
- [src/commands/replay/index.test.ts](src/commands/replay/index.test.ts)
- [src/commands/replay/index.ts](src/commands/replay/index.ts)
- [test/integration/provider-scenarios/active-session-script-publication.test.ts](test/integration/provider-scenarios/active-session-script-publication.test.ts)
- [website/docs/docs/replay-e2e.md](website/docs/docs/replay-e2e.md)

</details>



The Replay Engine and Test Runner form the core automation layer of `agent-device`. It is responsible for parsing `.ad` scripts, discovering test suites, executing them across devices with sharding and retry logic, streaming real-time progress via NDJSON, managing interactive replay repairs (ADR 0012), and active-session script publication (ADR 0016).

---

## 1. Package Architecture and Scope

The replay subsystem is modularized across several packages coordinated by `@agent-device/replay-port`:
- **`@agent-device/ad-script`**: Parses `.ad` line grammar, environment variables (`AD_VAR_*`), and script metadata [website/docs/docs/replay-e2e.md:45-74]().
- **`@agent-device/ad-replay`**: Manages step-by-step replay execution, command translation, and divergence detection.
- **`@agent-device/replay-test`**: Handles test suite discovery, sharding, execution policies, retry logic, and result reporting.
- **`@agent-device/replay-port`**: Acts as the daemon-side adapter binding the ad packages to daemon session stores, runtime actions, and transport serialization [packages/replay-port/package.json:7-21]().

```mermaid
graph TD
    CLI["replayCommandMetadata\nsrc/commands/replay/index.ts"] -->|RPC: replay/test| DaemonRouter["Request Router"]
    DaemonRouter --> ReplayPort["@agent-device/replay-port\npackages/replay-port"]
    ReplayPort --> AdScript["@agent-device/ad-script"]
    ReplayPort --> AdReplay["@agent-device/ad-replay"]
    ReplayPort --> ReplayTest["@agent-device/replay-test"]
    ReplayTest --> PlatformGateway["Platform Runtime Gateway"]
```
Sources: `[packages/replay-port/package.json:7-21]()`, `[src/commands/replay/index.ts:47-108]()`

---

## 2. The `.ad` Script Format and Grammar

An `.ad` script is a line-based format representing shell-like CLI command invocations (`<command> [positional ...] [flag ...]`) [website/docs/docs/replay-e2e.md:45-47]().

- **Line Grammar**: Whitespace separates tokens. Single and double quotes govern string escaping [website/docs/docs/replay-e2e.md:57-58]().
- **Context Blocks**: Header lines such as `context platform=ios` or `context platform=android` define platform requirements for test filtering [website/docs/docs/replay-e2e.md:125-126]().
- **Target Annotations**: Recorded steps include versioned target JSON comments (`# agent-device:target-v1 {...}`) capturing unique element identifiers, roles, labels, ancestry prefixes, and sibling/viewport signals [docs/adr/0012-interactive-replay.md:41-45]().

Sources: `[website/docs/docs/replay-e2e.md:45-74]()`, `[docs/adr/0012-interactive-replay.md:41-45]()`

---

## 3. Interactive Replay, Divergence, and Repair (ADR 0012)

When an automated script diverges from the current screen state, the replay engine enforces strict validation and reporting contracts instead of silent healing.

### Divergence Detection (`REPLAY_DIVERGENCE`)
If a target is missing or mutated, replay stops with `ok: false`, error code `REPLAY_DIVERGENCE`, and structured divergence details (`kind`: `action-failure`, `selector-miss`, `identity-mismatch`, or `identity-unverifiable`) [docs/adr/0012-interactive-replay.md:56-62]().

### Repurposing `--update` into Ranked Suggestions
Per ADR 0012 decision 1, `--update` never performs silent file rewrites [docs/adr/0012-interactive-replay.md:24-28](). Instead, its underlying candidate selection machinery populates a ranked `suggestions` list inside the divergence report ordered by:
1. Identity component matches (id > role+label > label-only) [docs/adr/0012-interactive-replay.md:99-100].
2. Region-scoped `scrollRegion` proximity for verified `target-v1` annotations [docs/adr/0012-interactive-replay.md:101-102].
3. Document order [docs/adr/0012-interactive-replay.md:103].

### Resuming and Repair Transactions
- **Resume**: Replay supports resuming from a specific step ordinal via `--resume-from <N>` and `--resume-plan-digest <sha>` [docs/adr/0012-interactive-replay.md:65-66]().
- **Re-Record Repair**: Passing `--save-script` during replay arms an interactive transaction (`ARMED` -> `COMPLETE` -> `COMMITTED`) that allows agent-supervised re-recording of drifted flow segments [docs/adr/0012-interactive-replay.md:74-82]().

Sources: `[docs/adr/0012-interactive-replay.md:1-126]()`, `[src/commands/replay/index.ts:59-78]()`

---

## 4. Active-Session Script Publication (ADR 0016)

The daemon supports publishing recorded session histories mid-flow without tearing down the session or app (ADR 0016) [docs/adr/0016-active-session-script-publication.md:15-16]().

- **Lifecycle States**: Ordinary script recording moves through **ARMED** (established by `open --save-script`), **ABORTED** (if a second plain `open` occurs), and **PUBLISHED** (established by `session save-script`) [docs/adr/0016-active-session-script-publication.md:17-21]().
- **Live Handoff**: `session save-script` serializes the accumulated actions up to the destination landmark (verified via `target-v1` evidence) [docs/adr/0016-active-session-script-publication.md:23-24](). The session remains active (`sessionActive: true`), allowing an interactive agent to take over the open session [docs/adr/0016-active-session-script-publication.md:15-16]().

Sources: `[docs/adr/0016-active-session-script-publication.md:1-109]()`, `[test/integration/provider-scenarios/active-session-script-publication.test.ts:12-54]()`

---

## 5. Test Discovery, Sharding, and Retry Logic

The `test` command discovers and runs suites of `.ad` scripts serially or across distributed devices [src/commands/replay/index.ts:85-108]().

```mermaid
graph TD
    subgraph "Test Execution Engine"
        TestEntry["discoverReplayTestEntries()\nsrc/source-discovery.ts"] --> Plan["prepareReplayTestSuitePlan()"]
        Plan --> SuiteRunner["runReplayTestSuite()"]
        SuiteRunner -->|For each test| CaseRunner["runReplayTestCase()"]
        CaseRunner -->|Retry Loop| AttemptRunner["runSingleReplayTestAttempt()"]
        AttemptRunner -->|Exec| ScriptEngine["runReplayTestAttempt()"]
    end
    Sources: [src/commands/replay/index.ts:85-108](), [packages/replay-port/package.json:7-21]()
```

- **Discovery**: Discovers files via globs and filters them using `context platform=` header matches against CLI filters (`--platform`) [website/docs/docs/replay-e2e.md:123-126]().
- **Sharding**: Distributes tests across devices using `--shard-all` and `--shard-split` parameters [src/commands/replay/index.ts:102-103]().
- **Retries**: Flaky runs are retried up to configured thresholds (`--retries`). Infrastructure errors (such as runner connection timeouts) immediately short-circuit the suite to prevent cascading failures [website/docs/docs/replay-e2e.md:118]().

Sources: `[website/docs/docs/replay-e2e.md:113-126]`, `[src/commands/replay/index.ts:85-108]()`

---

## 6. Progress Streaming and Reporters

Real-time telemetry and execution results stream via NDJSON and custom formatters [src/commands/replay/index.ts:116-156]().

- **NDJSON Progress**: Transmits `RequestProgressEvent` envelopes covering `replay-test-suite`, `replay-test`, and underlying command progress.
- **Reporters**: Supports JUnit XML reports, JSON output, and terminal summaries containing pass/fail counts, durations, and artifact paths [src/commands/replay/index.ts:116-156]().

Sources: `[src/commands/replay/index.ts:116-156]()`

---

# Page: Maestro Compatibility Layer

# Maestro Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/fixtures/android-field-values.json](contracts/fixtures/android-field-values.json)
- [packages/contracts/src/facades/snapshot.ts](packages/contracts/src/facades/snapshot.ts)
- [packages/contracts/src/snapshot-text.test.ts](packages/contracts/src/snapshot-text.test.ts)
- [packages/contracts/src/snapshot-text.ts](packages/contracts/src/snapshot-text.ts)
- [packages/contracts/src/snapshot-visibility.ts](packages/contracts/src/snapshot-visibility.ts)
- [packages/maestro/src/internal/__tests__/export-navigation.test.ts](packages/maestro/src/internal/__tests__/export-navigation.test.ts)
- [packages/maestro/src/internal/export-flow.ts](packages/maestro/src/internal/export-flow.ts)
- [packages/maestro/src/internal/export-navigation.ts](packages/maestro/src/internal/export-navigation.ts)
- [packages/maestro/src/internal/export-types.ts](packages/maestro/src/internal/export-types.ts)
- [packages/maestro/src/internal/runtime-port-geometry.ts](packages/maestro/src/internal/runtime-port-geometry.ts)
- [packages/maestro/src/internal/snapshot-policy.ts](packages/maestro/src/internal/snapshot-policy.ts)
- [packages/platform-android/src/__tests__/ui-hierarchy-field-metadata.test.ts](packages/platform-android/src/__tests__/ui-hierarchy-field-metadata.test.ts)
- [packages/platform-android/src/__tests__/ui-hierarchy-placeholder.test.ts](packages/platform-android/src/__tests__/ui-hierarchy-placeholder.test.ts)
- [packages/provider-webdriver/src/webdriver-scroll-frame.ts](packages/provider-webdriver/src/webdriver-scroll-frame.ts)
- [packages/provider-webdriver/src/webdriver-source.test.ts](packages/provider-webdriver/src/webdriver-source.test.ts)
- [packages/provider-webdriver/src/webdriver-source.ts](packages/provider-webdriver/src/webdriver-source.ts)
- [src/cli/commands/__tests__/replay-maestro-export.test.ts](src/cli/commands/__tests__/replay-maestro-export.test.ts)
- [src/commands/replay/index.test.ts](src/commands/replay/index.test.ts)
- [src/commands/replay/index.ts](src/commands/replay/index.ts)
- [website/docs/docs/replay-e2e.md](website/docs/docs/replay-e2e.md)

</details>



The Maestro Compatibility Layer enables `agent-device` to parse, translate, execute, and export Maestro YAML flows. It acts as an integration and translation bridge, mapping Maestro-specific YAML constructs, selectors, and interaction models onto the `agent-device` replay engine, session infrastructure, and platform providers.

---

## 1. YAML Flow Parsing and Variable Scopes

The Maestro package processes YAML flow files into structured internal operations. 

### Parsing Pipeline
1.  **Flow Ingestion**: Files are read and parsed using YAML parsers into abstract syntax trees representing flow steps and configurations.
2.  **Environment Resolution**: Variable substitution via `${VAR}` syntax is evaluated using a precedence-ordered scope chain [website/docs/docs/replay-e2e.md:51-58]().
3.  **Command Mapping**: Flow declarations are mapped to executable runtime commands or compatibility handlers [src/commands/replay/index.ts:43-51]().

### Variable Precedence Rules
Variable resolution follows a strict priority cascade:
1.  **CLI Environment**: `-e KEY=VALUE` flags passed during execution [src/commands/replay/index.ts:55-55]().
2.  **Shell Environment**: Variables prefixed with `AD_VAR_` (e.g., `AD_VAR_API_URL` resolves to `${API_URL}`).
3.  **Flow Configuration**: The `env:` block defined at the root of the Maestro YAML file.
4.  **Built-ins**: Platform and runtime context variables.

### Diagram: YAML Parsing to Code Entities
Title: "Maestro YAML to Runtime Code Entity Bridge"
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Maestro YAML File"]
        N2["CLI Environment Flags"]
        N3["Shell Variables AD_VAR_"]
    end

    subgraph "Code Entity Space"
        C1["parseMaestroReplayFlow"]
        C2["collectReplayShellEnv"]
        C3["exportReplayActionsToMaestro"]
        C4["REPLAY_COMMAND_OUTPUT_SCHEMAS"]
    end

    N1 --> C1
    N2 --> C3
    N3 --> C2
    C2 --> C1
    C1 --> C4
```
Sources: [src/commands/replay/index.ts:31-35](), [src/commands/replay/index.ts:116-156](), [website/docs/docs/replay-e2e.md:51-58]()

---

## 2. Command Mapper and Runtime Interactions

Maestro interactions encompass complex target behaviors, retries, and gesture mechanics that map onto `agent-device` primitive commands.

### Interaction Implementations
*   **Tap Operations**: `tapOn` maps to `invokeMaestroTapOn`, which executes iterative retries and handles selectors, indices, and child relationships [packages/maestro/src/internal/runtime-port-geometry.ts:38-57]().
*   **Scroll Mechanics**: `scrollUntilVisible` is powered by `resolveMaestroScrollableGesture`, which identifies the nearest eligible scrollable ancestor or falls back to the largest visible container before generating swipe plans [packages/maestro/src/internal/runtime-port-geometry.ts:38-57]().
*   **Swipe Operations**: `resolveMaestroSwipeOperation` translates coordinate or directional swipes into point-to-point gesture inputs with configurable durations [packages/maestro/src/internal/runtime-port-geometry.ts:166-172]().

### Interaction Mapping Table
| Maestro Primitive | Runtime Handler Function | Core Behavior |
| :--- | :--- | :--- |
| `tapOn` | `invokeMaestroTapOn` | Multi-attempt target acquisition with fuzzy match support |
| `scrollUntilVisible` | `resolveMaestroScrollableGesture` | Viewport-aware incremental scrolling until target node appears |
| `swipe` | `resolveMaestroSwipeOperation` | Translates directional or coordinate swipes into pointer actions |
| `inputText` | `type` | Injects text strings into active focus states |

Sources: [packages/maestro/src/internal/runtime-port-geometry.ts:38-172]()

---

## 3. Assertions, Wait Logic, and Target Resolution

Validation steps in Maestro require robust stabilization and target observation.

### Target Resolution and Ranking
Target resolution (`resolveMaestroNodeFromSnapshot`) handles element lookup using:
*   **Fuzzy Text Matching**: Simultaneous evaluation of labels, text content, and accessibility identifiers.
*   **Overlay Detection**: Inspects view hierarchies for blocking UI states (such as loading spinners or error overlays) and aborts interaction if occluded.
*   **Hittability Ranking**: Prioritizes interactive node types (buttons, text fields) over static layout containers when multiple elements match a query.

Sources: [packages/maestro/src/internal/runtime-port-geometry.ts:67-101]()

---

## 4. Export Flow and Navigation

The compatibility layer supports bidirectional conversion, enabling `agent-device` replay sessions and recorded `.ad` scripts to be exported into valid Maestro YAML flows.

### Navigation Converters
Navigation actions are converted using dedicated handler mappings in `NAVIGATION_ACTION_CONVERTERS`:
*   **Open**: `convertOpenAction` translates application launches, relaunches, clear-state flags, and deep links into `launchApp` or `openLink` commands [packages/maestro/src/internal/export-navigation.ts:5-31]().
*   **Back/Home**: Mapped to standard navigation commands or keypress events (`pressKey: 'Home'`) [packages/maestro/src/internal/export-navigation.ts:10-11]().
*   **Keyboard**: Converts keyboard dismissal or enter/return actions into `hideKeyboard` or `pressKey: 'Enter'` [packages/maestro/src/internal/export-navigation.ts:48-55]().

### Diagram: Export Pipeline Code Entities
Title: "Replay Action to Maestro YAML Export Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1[".ad Script Actions"]
        NL2["Export CLI Flags"]
    end

    subgraph "Code Entity Space"
        CE1["exportReplayActionsToMaestro"]
        CE2["NAVIGATION_ACTION_CONVERTERS"]
        CE3["convertOpenAction"]
        CE4["stringifyMaestroYamlDocuments"]
    end

    NL1 --> CE1
    NL2 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    CE4 --> NL1
```
Sources: [packages/maestro/src/internal/export-navigation.ts:5-31](), [packages/maestro/src/internal/export-flow.ts:51-99]()

---

## 5. Maestro Conformance Corpus and Support Matrix

To ensure behavioral parity, the package maintains a conformance test suite evaluating YAML parsing, macro expansion, and runtime interactions against a standard test corpus.

### Feature Support Matrix
| Category | Supported Features | Unsupported / Partial Features |
| :--- | :--- | :--- |
| **App Lifecycle** | `launchApp`, `stopApp`, `clearState`, `openLink` | Advanced launch arguments on physical devices |
| **Interactions** | `tapOn`, `doubleTapOn`, `longPressOn`, `inputText`, `swipe`, `scroll` | Complex multi-pointer gesture chains |
| **Control Flow** | `runFlow`, `onFlowStart`, `onFlowComplete`, `repeat.times` | Advanced JavaScript expression evaluation predicates |
| **Scripting** | `runScript` (Node.js `vm` container sandbox) | Direct host process access |

Sources: [src/commands/replay/index.ts:43-83](), [packages/maestro/src/internal/export-flow.ts:51-128]()

---

# Page: Performance Profiling and Tracing

# Performance Profiling and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/smoke-macos/action.yml](.github/actions/smoke-macos/action.yml)
- [.github/actions/upload-agent-device-artifacts/action.yml](.github/actions/upload-agent-device-artifacts/action.yml)
- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/apple.yml](.github/workflows/apple.yml)
- [.github/workflows/conformance-differential.yml](.github/workflows/conformance-differential.yml)
- [.github/workflows/conformance-regenerate.yml](.github/workflows/conformance-regenerate.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/perf-nightly.yml](.github/workflows/perf-nightly.yml)
- [.github/workflows/replays-nightly.yml](.github/workflows/replays-nightly.yml)
- [.github/workflows/size.yml](.github/workflows/size.yml)
- [packages/capture-kit/src/recording/__tests__/overlay.test.ts](packages/capture-kit/src/recording/__tests__/overlay.test.ts)
- [packages/capture-kit/src/recording/overlay.ts](packages/capture-kit/src/recording/overlay.ts)
- [packages/capture-kit/src/recording/video.test.ts](packages/capture-kit/src/recording/video.test.ts)
- [packages/capture-kit/src/recording/video.ts](packages/capture-kit/src/recording/video.ts)
- [packages/command-registry/src/timeout-policy.ts](packages/command-registry/src/timeout-policy.ts)
- [packages/command-registry/src/types.ts](packages/command-registry/src/types.ts)
- [packages/contracts/src/screen-recording-runtime-host.ts](packages/contracts/src/screen-recording-runtime-host.ts)
- [packages/platform-android/src/recording/cleanup.ts](packages/platform-android/src/recording/cleanup.ts)
- [packages/platform-android/src/recording/finalize.ts](packages/platform-android/src/recording/finalize.ts)
- [packages/platform-android/src/recording/fixtures.ts](packages/platform-android/src/recording/fixtures.ts)
- [packages/platform-android/src/recording/launch-boundary.test.ts](packages/platform-android/src/recording/launch-boundary.test.ts)
- [packages/platform-android/src/recording/launch.test.ts](packages/platform-android/src/recording/launch.test.ts)
- [packages/platform-android/src/recording/launch.ts](packages/platform-android/src/recording/launch.ts)
- [packages/platform-android/src/recording/manifest-store.ts](packages/platform-android/src/recording/manifest-store.ts)
- [packages/platform-android/src/recording/recovery-cleanup.test.ts](packages/platform-android/src/recording/recovery-cleanup.test.ts)
- [packages/platform-android/src/recording/runtime.ts](packages/platform-android/src/recording/runtime.ts)
- [packages/platform-android/src/recording/start-reconciliation.test.ts](packages/platform-android/src/recording/start-reconciliation.test.ts)
- [scripts/ios-snapshot-benchmark/size-install.test.ts](scripts/ios-snapshot-benchmark/size-install.test.ts)
- [scripts/size-report-format.mjs](scripts/size-report-format.mjs)
- [scripts/size-report-install.mjs](scripts/size-report-install.mjs)
- [scripts/size-report.mjs](scripts/size-report.mjs)
- [src/__tests__/command-descriptor-timeout-policy.test.ts](src/__tests__/command-descriptor-timeout-policy.test.ts)
- [src/commands/recording/index.ts](src/commands/recording/index.ts)
- [src/platform-runtime-screen-recording-android-host.test.ts](src/platform-runtime-screen-recording-android-host.test.ts)
- [src/platform-runtime-screen-recording-android-host.ts](src/platform-runtime-screen-recording-android-host.ts)
- [src/platform-runtime-screen-recording-finalizer-host.test.ts](src/platform-runtime-screen-recording-finalizer-host.test.ts)
- [src/platform-runtime-screen-recording-finalizer-host.ts](src/platform-runtime-screen-recording-finalizer-host.ts)
- [test/ci/root-docs-paths-ignore.test.ts](test/ci/root-docs-paths-ignore.test.ts)
- [test/ci/size-workflow.test.ts](test/ci/size-workflow.test.ts)
- [test/ci/upload-agent-device-artifacts.test.ts](test/ci/upload-agent-device-artifacts.test.ts)
- [test/integration/provider-scenarios/android-recording.test.ts](test/integration/provider-scenarios/android-recording.test.ts)
- [test/integration/provider-scenarios/ios-fold.test.ts](test/integration/provider-scenarios/ios-fold.test.ts)

</details>



This page details the implementation of performance profiling, tracing, screen recording backends, touch overlay compositing, and performance benchmarking workflows within the `agent-device` platform. It covers the `perf` and `trace` commands, platform-specific tracing adapters (`xctrace`, `simpleperf`), recording finalization pipelines, and nightly benchmarking configurations.

---

## Architecture and Performance Profiling Pipeline

Performance and tracing operations bridge user-facing commands to platform-specific diagnostics tools. The architecture routes commands through daemon handlers to underlying platform runtimes.

```mermaid
graph TD
  subgraph "CLI / MCP Surface"
    A["recordCommandMetadata / traceCommandMetadata\nsrc/commands/recording/index.ts"]
  end

  subgraph "Daemon Request Routing"
    B["recordDaemonWriter / traceDaemonWriter\nsrc/commands/recording/index.ts"]
  end

  subgraph "Capture & Finalization Kit"
    C["createScreenRecordingFinalizer\nsrc/platform-runtime-screen-recording-finalizer-host.ts"]
    D["overlayRecordingTouches\npackages/capture-kit/src/recording/overlay.ts"]
  end

  subgraph "Platform Tools"
    E["xctrace / simctl (iOS)"]
    F["adb screenrecord / simpleperf (Android)"]
  end

  A --> B
  B --> C
  C --> D
  D --> E & F
```
Sources: [src/commands/recording/index.ts:38-60](), [src/platform-runtime-screen-recording-finalizer-host.ts:19-26](), [packages/capture-kit/src/recording/overlay.ts:163-173]()

---

## Trace and Screen Recording Commands

The `record` and `trace` commands share a common action-based grammar (`start`, `stop`, `contact-sheet`) parsed by `recordCliReader` and `traceCliReader` [src/commands/recording/index.ts:97-111]().

### Command Options and Metadata
*   **`record`**: Supports `start`, `stop`, and `contact-sheet` actions with flags including `recordingScope`, `fps`, `quality`, and `hideTouches` [src/commands/recording/index.ts:38-51]().
*   **`trace`**: Manages trace-log capture start and stop lifecycles [src/commands/recording/index.ts:53-60]().
*   **Timeout Policies**: As validated by command descriptor timeout policies, recording stop operations maintain daemon preservation to ensure active stream export persistence without dropping session states [src/__tests__/command-descriptor-timeout-policy.test.ts:57-96]().

Sources: [src/commands/recording/index.ts:38-111](), [src/__tests__/command-descriptor-timeout-policy.test.ts:57-96]()

---

## Screen Recording Finalization and Touch Overlay

Screen recordings undergo rigorous verification and post-processing before being published to callers. This is managed by `createScreenRecordingFinalizer` and `packages/capture-kit/src/recording/overlay.ts`.

### Finalization Data Flow

```mermaid
sequenceDiagram
    participant H as ScreenRecordingRuntimeHost
    participant V as waitForPlayableVideo / isPlayableVideo
    participant T as persistRecordingTelemetry
    participant O as overlayRecordingTouches

    H->>V: Verify file stability and container playability
    V-->>H: Video container confirmed
    H->>T: persistRecordingTelemetry()
    alt showTouches == true and gestureEvents > 0
        H->>O: overlayRecordingTouches()
        O->>O: Compile Swift tool and render touch overlay
        O->>V: Verify composited video playability
    end
    H-->>H: Return final artifact path & telemetry
```
Sources: [src/platform-runtime-screen-recording-finalizer-host.ts:32-45](), [packages/capture-kit/src/recording/overlay.ts:163-194]()

### Key Components:
*   **Playability Checks**: `waitForPlayableVideo` and `isPlayableVideo` ensure generated MP4 files contain valid video tracks before finalization [packages/capture-kit/src/recording/video.ts:1-25]().
*   **Overlay Budget**: Enforces an `OVERLAY_BUDGET_MS` limit of `70,000` ms to prevent hanging client connections during heavy Swift touch-compositing jobs [packages/capture-kit/src/recording/overlay.ts:36-41]().
*   **Fallback Handling**: If touch overlay compositing fails (e.g., due to unsupported host environments or rendering exceptions), the raw capture is preserved alongside gesture telemetry and reported via `overlayWarning` [src/platform-runtime-screen-recording-finalizer-host.ts:90]().

Sources: [src/platform-runtime-screen-recording-finalizer-host.ts:32-90](), [packages/capture-kit/src/recording/overlay.ts:36-155]()

---

## Performance Profiling and Nightly Workflows

Performance benchmarking workflows automate test iterations across simulators and physical devices. 

### Perf Nightly Workflows
The `Perf Nightly` workflow (`.github/workflows/perf-nightly.yml`) defines matrix jobs for iOS and Android command performance benchmarking:
*   **iOS Command Perf**: Boots a preferred iOS Simulator (e.g., iPhone 17 Pro), preflights the `agent-device` XCTest runner via `prepare ios-runner`, and executes `pnpm perf` with configured warmup rounds [./.github/workflows/perf-nightly.yml:29-82]().
*   **Android Command Perf**: Runs on an Android emulator (`api-level: 36`), disables window/transition animation scales via ADB shell commands to eliminate UI transition jitter, and invokes `pnpm perf` [./.github/workflows/perf-nightly.yml:83-121]().

Sources: [./.github/workflows/perf-nightly.yml:1-121]()

---

# Page: Observability: Logs, Network, and Screenshot Diff

# Observability: Logs, Network, and Screenshot Diff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [docs/agents/cli-flags.md](docs/agents/cli-flags.md)
- [docs/agents/device-foldable.md](docs/agents/device-foldable.md)
- [docs/agents/gates.md](docs/agents/gates.md)
- [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md)
- [docs/agents/pull-requests.md](docs/agents/pull-requests.md)
- [docs/agents/review.md](docs/agents/review.md)
- [docs/agents/test-audit.md](docs/agents/test-audit.md)
- [docs/agents/test-authoring.md](docs/agents/test-authoring.md)
- [docs/agents/testing.md](docs/agents/testing.md)
- [docs/agents/triage-labels.md](docs/agents/triage-labels.md)
- [packages/capture-kit/package.json](packages/capture-kit/package.json)
- [packages/capture-kit/src/screenshot-diff-components.ts](packages/capture-kit/src/screenshot-diff-components.ts)
- [packages/capture-kit/src/screenshot-diff-overlay-matches.ts](packages/capture-kit/src/screenshot-diff-overlay-matches.ts)
- [packages/capture-kit/src/screenshot-diff-region-overlay.ts](packages/capture-kit/src/screenshot-diff-region-overlay.ts)
- [packages/capture-kit/src/screenshot-diff-region-split.ts](packages/capture-kit/src/screenshot-diff-region-split.ts)
- [packages/capture-kit/src/screenshot-diff-region-types.ts](packages/capture-kit/src/screenshot-diff-region-types.ts)
- [packages/capture-kit/src/screenshot-diff-regions.ts](packages/capture-kit/src/screenshot-diff-regions.ts)
- [packages/capture-kit/src/screenshot-diff.test.ts](packages/capture-kit/src/screenshot-diff.test.ts)
- [packages/capture-kit/src/screenshot-diff.ts](packages/capture-kit/src/screenshot-diff.ts)
- [packages/platform-apple/package.json](packages/platform-apple/package.json)
- [packages/platform-apple/src/runner/__tests__/host-setup.ts](packages/platform-apple/src/runner/__tests__/host-setup.ts)
- [scripts/check-affected/checks.ts](scripts/check-affected/checks.ts)
- [scripts/check-affected/model.test.ts](scripts/check-affected/model.test.ts)
- [scripts/check-affected/model.ts](scripts/check-affected/model.ts)
- [scripts/check-affected/run.test.ts](scripts/check-affected/run.test.ts)
- [scripts/check-affected/run.ts](scripts/check-affected/run.ts)
- [scripts/layering/package-boundaries.test.ts](scripts/layering/package-boundaries.test.ts)
- [scripts/layering/platform-package-policy.test.ts](scripts/layering/platform-package-policy.test.ts)
- [scripts/layering/platform-package-policy.ts](scripts/layering/platform-package-policy.ts)
- [scripts/lib/vitest-concurrency.ts](scripts/lib/vitest-concurrency.ts)
- [src/__tests__/cli-diff.test.ts](src/__tests__/cli-diff.test.ts)
- [src/__tests__/cli-network.test.ts](src/__tests__/cli-network.test.ts)
- [src/__tests__/hermetic-env-setup.test.ts](src/__tests__/hermetic-env-setup.test.ts)
- [src/__tests__/hermetic-env-setup.ts](src/__tests__/hermetic-env-setup.ts)
- [src/commands/cli-grammar/flag-declaration-admission.test.ts](src/commands/cli-grammar/flag-declaration-admission.test.ts)
- [src/commands/schema/cli-help-workflows.test.ts](src/commands/schema/cli-help-workflows.test.ts)
- [src/commands/schema/cli-help-workflows.ts](src/commands/schema/cli-help-workflows.ts)
- [vitest.config.ts](vitest.config.ts)
- [website/docs/docs/debugging-profiling.md](website/docs/docs/debugging-profiling.md)

</details>



The `agent-device` observability subsystem provides deep visibility into app and device state beyond UI automation. It manages persistent log streaming, heuristic-based network traffic capture from app logs, and a sophisticated screenshot comparison engine backed by `capture-kit` for OCR, region splitting, and visual regression overlays.

Sources: [packages/capture-kit/package.json:1-173](), [src/__tests__/cli-network.test.ts:1-128]()

## App Log Streaming

Log streaming is handled by the core log management modules, which abstract platform-specific log backends (iOS `syslog`, Android `logcat`, macOS `unified log`).

### Implementation and Data Flow
The daemon starts a long-running background process for each session to capture logs into a file (`app.log`) within the session directory.

1. **Android**: Uses `adb logcat` filtered by PID [packages/capture-kit/src/provider-app-log.ts:1-50](). It includes a recovery mechanism that scans recent logcat history to find previous PIDs associated with the package name if the app crashed or restarted.
2. **iOS Simulator**: Uses `xcrun simctl spawn log stream` with a predicate filtered by the app's bundle ID.
3. **Process Management**: The daemon tracks log process PIDs to ensure they are terminated when sessions close or if the daemon restarts.

### Key Entities: Log Management
| Entity | Responsibility |
| :--- | :--- |
| `startAppLog` | Entry point to begin streaming for a session. |
| `AppLogProvider` | Interface for platform-specific log implementations. |
| `rotateAppLogIfNeeded` | Prevents log files from consuming excessive disk space (default 5MB). |
| `redactionPatterns` | Regex-based filtering to scrub sensitive data (e.g., tokens) from logs. |

Sources: [packages/capture-kit/package.json:25-36](), [packages/capture-kit/src/provider-app-log.ts:1-100]()

---

## Network Traffic Capture

The network inspection commands implement a capture system that reconstructs HTTP traffic by parsing app logs without requiring intrusive MITM proxies [src/__tests__/cli-network.test.ts:73-105]().

### Heuristic Parsing Pipeline
The network parser scans recent lines of the app log file to detect outbound and inbound HTTP events [src/__tests__/cli-network.test.ts:81-83]().

* **Pattern Matching**: It identifies network signals using regular expressions for HTTP methods (`GET`, `POST`, `PUT`, `DELETE`) and URLs [src/__tests__/cli-network.test.ts:84-102]().
* **JSON Extraction**: It attempts to parse embedded JSON objects in log lines containing structured network metadata, request headers, and response bodies [src/__tests__/cli-network.test.ts:90-93]().
* **Android Enrichment**: Because Android's `OkHttp` often splits network logging across multiple lines, the parser scans adjacent lines around a match to correlate request/response pairs and status codes.

### Log-to-Network Entity Mapping
Title: Network Log Entity Space
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["NetworkRequest"]
        B["HTTPHeaders"]
        C["ResponseStatus"]
    end

    subgraph "Code Entity Space"
        D["readRecentNetworkTraffic[\"readRecentNetworkTraffic()\"]"]
        E["NetworkEntry[\"NetworkEntry\"]"]
        F["parseNetworkLine[\"parseNetworkLine()\"]"]
        G["enrichFromAndroid[\"enrichFromAndroidAdjacentLines()\"]"]
    end

    A --> D
    D --> F
    F --> E
    B --> E
    C --> G
    G --> E
```
Sources: [src/__tests__/cli-network.test.ts:73-127]()

---

## Screenshot Diff Subsystem

The screenshot diff subsystem provides visual regression testing with OCR, region segmentation, and reference overlay mapping. It is implemented across multiple modules in `@agent-device/capture-kit` [packages/capture-kit/package.json:17-156]().

### The Diff Pipeline
1. **Capture**: Takes a live screenshot or resolves a file-based current image.
2. **Comparison**: Computes pixel-level deltas using `png-rgb-difference` [packages/capture-kit/package.json:145-148]().
3. **Region Analysis**: Uses component extraction via `screenshot-diff-region-split.ts` and `screenshot-diff-regions.ts` to group differing pixels into logical rectangular regions [packages/capture-kit/package.json:17-24]().
4. **Overlay and OCR**: Matches changed regions against known accessibility references (`@ref`) using `screenshot-diff-region-overlay.ts` to explain what changed [packages/capture-kit/package.json:17-24]().

### PNG Worker and Image Operations
Heavy image manipulations (cropping, resizing, difference computation) are offloaded or managed through dedicated utilities in `capture-kit`:
* `png.ts` [packages/capture-kit/package.json:133-136]()
* `png-crop.ts` [packages/capture-kit/package.json:137-140]()
* `png-resize.ts` [packages/capture-kit/package.json:141-144]()
* `png-worker-client.ts` [packages/capture-kit/package.json:153-156]()

### Screenshot Analysis Entities
Title: Screenshot Diff Logic Mapping
```mermaid
graph LR
    subgraph "Visual Space"
        IMG1["BaselinePNG[\"Baseline PNG\"]"]
        IMG2["CurrentPNG[\"Current PNG\"]"]
        DELTA["PixelDelta[\"Pixel Delta Mask\"]"]
    end

    subgraph "Code Entity Space"
        COMP["compareScreenshots[\"compareScreenshots()\"]"]
        SPLIT["findConnectedMaskComponents[\"findConnectedMaskComponents()\"]"]
        OCR["performOcrOnRegions[\"performOcrOnRegions()\"]"]
        MATCH["attachCurrentOverlayMatches[\"attachCurrentOverlayMatches()\"]"]
    end

    IMG1 & IMG2 --> COMP
    COMP --> DELTA
    DELTA --> SPLIT
    SPLIT --> OCR
    SPLIT --> MATCH
```
Sources: [packages/capture-kit/package.json:17-156](), [packages/capture-kit/src/screenshot-diff.ts:1-10]()

---

## Debugging and Profiling Documentation

The system provides specialized observability tools for deep diagnostics, exposed through CLI commands and documented in the guidance corpus [website/docs/docs/debugging-profiling.md:1-20]().

### Performance Profiling (`perf`)
The `perf` command routes to platform-specific native profilers:
* **iOS**: Integrates with `xctrace` for system-wide performance samples.
* **Android**: Uses `simpleperf` or `perfetto` backends.
* **Metrics**: Supports system-level metrics (`metrics`), frame rendering analysis (`frames`), and heap memory analysis (`memory`) [website/docs/docs/debugging-profiling.md:14-16]().

### React Native & CDP Integration
For React Native applications, `agent-device` acts as a debugging bridge:
* **React DevTools**: Passthrough for component tree inspection, prop/state analysis, and render profiling [website/docs/docs/debugging-profiling.md:18-43]().
* **CDP (Chrome DevTools Protocol)**: Used for JavaScript heap snapshots, allocation hotspots, and retained-object diffs on Hermes or V8 runtimes [website/docs/docs/debugging-profiling.md:96-113]().

### Observability Command Reference
| Command | Primary Use Case | Owning Module / File |
| :--- | :--- | :--- |
| `logs` | App stdout/stderr and system logs | `@agent-device/capture-kit` [packages/capture-kit/package.json:25-32]() |
| `network` | Inspecting HTTP requests from app logs | `network-log` |
| `perf` | CPU, frame rate, and native memory profiler | Session perf handlers |
| `cdp` | JavaScript heap analysis and memory leaks | CDP client bridge |
| `diff` | Visual regression and OCR region analysis | `@agent-device/capture-kit` [packages/capture-kit/package.json:17-24]() |

Sources: [website/docs/docs/debugging-profiling.md:1-113](), [packages/capture-kit/package.json:1-173]()

---

# Page: App Deployment and Install Sources

# App Deployment and Install Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/smoke-ios-run/action.yml](.github/actions/smoke-ios-run/action.yml)
- [docs/evidence/android-long-scroll-2026-10-19-results.json](docs/evidence/android-long-scroll-2026-10-19-results.json)
- [docs/evidence/android-long-scroll-2026-10-19.md](docs/evidence/android-long-scroll-2026-10-19.md)
- [packages/ad-script/src/internal/__tests__/script-utils.test.ts](packages/ad-script/src/internal/__tests__/script-utils.test.ts)
- [packages/ad-script/src/internal/__tests__/script.test.ts](packages/ad-script/src/internal/__tests__/script.test.ts)
- [packages/ad-script/src/internal/script-utils.ts](packages/ad-script/src/internal/script-utils.ts)
- [packages/ad-script/src/internal/script.ts](packages/ad-script/src/internal/script.ts)
- [packages/contracts/src/cli-flags.ts](packages/contracts/src/cli-flags.ts)
- [packages/contracts/src/client-app.ts](packages/contracts/src/client-app.ts)
- [packages/contracts/src/request-envelope.ts](packages/contracts/src/request-envelope.ts)
- [packages/daemon/src/core/context.ts](packages/daemon/src/core/context.ts)
- [packages/daemon/src/sessions/handlers/session-prepare.ts](packages/daemon/src/sessions/handlers/session-prepare.ts)
- [packages/host-kit/src/internal/diagnostics.test.ts](packages/host-kit/src/internal/diagnostics.test.ts)
- [packages/host-kit/src/internal/diagnostics.ts](packages/host-kit/src/internal/diagnostics.ts)
- [packages/host-kit/src/internal/exec-trace.test.ts](packages/host-kit/src/internal/exec-trace.test.ts)
- [packages/host-kit/src/internal/exec-trace.ts](packages/host-kit/src/internal/exec-trace.ts)
- [packages/host-kit/src/internal/exec.test.ts](packages/host-kit/src/internal/exec.test.ts)
- [packages/host-kit/src/internal/exec.ts](packages/host-kit/src/internal/exec.ts)
- [packages/maestro/package.json](packages/maestro/package.json)
- [packages/platform-android/src/deployment/native.ts](packages/platform-android/src/deployment/native.ts)
- [packages/platform-android/src/deployment/runtime.ts](packages/platform-android/src/deployment/runtime.ts)
- [packages/platform-apple/src/core/__tests__/simulator.test.ts](packages/platform-apple/src/core/__tests__/simulator.test.ts)
- [packages/platform-apple/src/core/simulator.ts](packages/platform-apple/src/core/simulator.ts)
- [packages/platform-apple/src/lifecycle-prepare-diagnostics.test.ts](packages/platform-apple/src/lifecycle-prepare-diagnostics.test.ts)
- [packages/platform-apple/src/lifecycle.ts](packages/platform-apple/src/lifecycle.ts)
- [packages/platform-apple/src/os/macos/helper-build.test.ts](packages/platform-apple/src/os/macos/helper-build.test.ts)
- [packages/platform-apple/src/readiness/runtime.test.ts](packages/platform-apple/src/readiness/runtime.test.ts)
- [packages/platform-apple/src/readiness/runtime.ts](packages/platform-apple/src/readiness/runtime.ts)
- [packages/platform-apple/src/shutdown/runtime.test.ts](packages/platform-apple/src/shutdown/runtime.test.ts)
- [packages/platform-apple/src/shutdown/runtime.ts](packages/platform-apple/src/shutdown/runtime.ts)
- [packages/platform-apple/src/simulator-state.ts](packages/platform-apple/src/simulator-state.ts)
- [packages/provider-limrun/package.json](packages/provider-limrun/package.json)
- [packages/provider-limrun/src/client-options.test.ts](packages/provider-limrun/src/client-options.test.ts)
- [packages/provision-kit/package.json](packages/provision-kit/package.json)
- [scripts/integration-progress-model.ts](scripts/integration-progress-model.ts)
- [src/client/client-normalizers.test.ts](src/client/client-normalizers.test.ts)
- [src/client/client-normalizers.ts](src/client/client-normalizers.ts)
- [src/commands/command-flags.ts](src/commands/command-flags.ts)
- [src/commands/management/app.ts](src/commands/management/app.ts)
- [src/commands/management/output.test.ts](src/commands/management/output.test.ts)
- [src/commands/management/output.ts](src/commands/management/output.ts)
- [src/commands/schema/cli-help-gestures.ts](src/commands/schema/cli-help-gestures.ts)

</details>



This page details the mechanisms for deploying applications to devices, covering local path resolution, remote artifact orchestration, and the materialization of installable binaries from various sources like URLs, local paths, and GitHub Actions artifacts.

## Overview

App deployment in `agent-device` is handled primarily through command interfaces such as `install` and `install_source` [src/commands/management/app.ts:1-24](). The system supports local filesystem paths, remote URLs, and cloud-hosted artifacts. When operating against a remote daemon, the client handles hashing, preflight checks, and artifact streaming.

### Data Flow: Local vs. Remote Deployment

The deployment pipeline adapts based on whether the client communicates with a local daemon or a remote daemon via network boundaries:

1. **Local Daemon**: The client sends the local file path directly. The daemon resolves the path and invokes platform-specific management tools (`simctl`, `adb`, etc.).
2. **Remote Daemon**:
   - **Preflight**: The client computes a hash of the local artifact and verifies cache presence.
   - **Upload**: If a cache miss occurs, the client streams the binary to the daemon upload endpoints.
   - **Execution**: The daemon tracks the uploaded asset via an artifact identifier, materializes it into a working directory, and proceeds with platform installation.

Sources: `[packages/contracts/src/cli-flags.ts:130-131]()`, `[src/commands/management/app.ts:1-24]()`

## Install Source Resolution

The installation source subsystem resolves high-level descriptors (`InstallSource`) into materialized paths (`MaterializedInstallable`) suitable for device ingestion.

### Supported Source Types
* **Path**: Local filesystem paths with home-directory expansion (`~`).
* **URL**: Downloads binaries from authorized HTTP/HTTPS endpoints.
* **GitHub Actions Artifact**: Integrates with GitHub API structures to fetch artifacts directly within CI/CD pipelines [packages/contracts/src/cli-flags.ts:130-131]().

### Security and Validation
To mitigate vulnerabilities such as Server-Side Request Forgery (SSRF), URL download validators enforce strict criteria:
* **Protocol Restrictions**: Only `http:` and `https:` schemes are permitted.
* **Network Blocking**: Rejects loopback addresses, `localhost`, and private IP blocks.
* **Trusted Services**: Specialized extraction features are restricted to vetted domains.

### Deployment Logic Flow

Title: Install Source Materialization Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSource[""https://github.com/.../app.zip""]
    end

    subgraph "Code Entity Space"
        H["handleInstallFromSourceCommand"] -- "calls" --> R["resolveInstallSource"]
        R -- "uses" --> M["materializeInstallablePath"]
        
        M -- "if URL" --> D["downloadToTempFile"]
        M -- "if Archive" --> E["resolveInstallableCandidate"]
        
        E -- "extracts" --> ZIP["unzip / ditto"]
        
        M -- "returns" --> MAT["MaterializedInstallable"]
        
        MAT -- "passed to" --> P["prepareIosInstallArtifact / prepareAndroidInstallArtifact"]
    end

    UserSource -.-> H
```
Sources: `[packages/contracts/src/cli-flags.ts:130-131]`, `[src/commands/management/app.ts:1-24]()`

## Platform-Specific Handling

Once a binary is materialized, platform modules execute the target installation sequence.

### iOS (.ipa / .app)
* **Materialization**: Zipped archives or `.ipa` files are decompressed, locating the nested `.app` bundle [packages/platform-apple/src/lifecycle.ts:1-15]()`.
* **Installation**: Deploys via `installIosApp`, leveraging `simctl` for simulators and `devicectl` for physical hardware [packages/platform-apple/src/lifecycle.ts:78-114]()`.

### Android (.apk / .aab)
* **Bundletool**: Android App Bundles (`.aab`) are processed via `bundletool` to generate device-targeted `.apks` sets.
* **Manifest Parsing**: Extracts package identifiers directly from `AndroidManifest.xml` inside the APK structure to maintain session state accuracy.
* **Installation**: Invokes `installAndroidApp`, wrapping standard `adb install` commands.

Sources: `[packages/platform-apple/src/lifecycle.ts:1-114]`, `[packages/host-kit/src/internal/exec.ts:1-40]()`

## Remote Artifact Orchestration

Client requests handling local files leverage remote artifact helpers to ensure dependencies are synchronized before command execution.

Title: Remote Artifact Upload Sequence
```mermaid
sequenceDiagram
    participant C as AgentDeviceClient
    participant DA as daemon-artifacts.ts
    participant UC as upload-client.ts
    participant RD as Remote Daemon

    C->>DA: prepareRemoteRequestArtifacts(req)
    DA->>DA: resolveLocalInstallPath()
    DA->>UC: uploadArtifact(localPath)
    
    UC->>RD: POST /upload/preflight (hash)
    alt Cache Hit
        RD-->>UC: { ok: true, cacheHit: true, uploadId: "..." }
    else Cache Miss
        RD-->>UC: { ok: true, cacheHit: false }
        UC->>RD: POST /upload (stream bytes)
        RD-->>UC: { ok: true, uploadId: "..." }
    end
    
    UC-->>DA: uploadId
    DA-->>C: req with meta.uploadedArtifactId
    C->>RD: POST /rpc (command with uploadId)
```

### Artifact Lifecycle in Daemon
1. **Tracking**: Transferred files occupy temporary directories managed by explicit artifact identifiers.
2. **Cleanup**: Post-execution hooks guarantee temporary deployment files are purged upon command completion or failure.
3. **Retention**: Callers can request path retention options for multi-step workflows.

Sources: `[packages/host-kit/src/internal/exec.ts:1-40]`, `[packages/contracts/src/cli-flags.ts:1-50]()`

## Summary of Key Components

| Component | Responsibility | File Reference |
| :--- | :--- | :--- |
| `runCmd` | Executes local subprocesses and toolchain commands. | `[packages/host-kit/src/internal/exec.ts:160-168]()` |
| `bindAppleApplicationLifecycle` | Coordinates Apple app launch and lifecycle hooks. | `[packages/platform-apple/src/lifecycle.ts:62-114]()` |
| `normalizeInstallFromSourceResult` | Normalizes install source payloads in the client SDK. | `[src/client/client-normalizers.ts:70-95]()` |
| `openCommandMetadata` | Defines open/install command schema properties. | `[src/commands/management/app.ts:36-83]()` |

Sources: `[packages/host-kit/src/internal/exec.ts:160-168]`, `[packages/platform-apple/src/lifecycle.ts:62-114]`, `[src/client/client-normalizers.ts:70-95]`, `[src/commands/management/app.ts:36-83]()`

---

# Page: Infrastructure and CI/CD

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.fallowrc.json](.fallowrc.json)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [fallow-baselines/health.json](fallow-baselines/health.json)
- [packages/host-kit/package.json](packages/host-kit/package.json)
- [packages/host-kit/src/archive.fixtures.ts](packages/host-kit/src/archive.fixtures.ts)
- [packages/host-kit/src/internal/archive-extraction-tar.test.ts](packages/host-kit/src/internal/archive-extraction-tar.test.ts)
- [packages/host-kit/src/internal/archive-extraction-zip.test.ts](packages/host-kit/src/internal/archive-extraction-zip.test.ts)
- [packages/host-kit/src/internal/archive-extraction.test.ts](packages/host-kit/src/internal/archive-extraction.test.ts)
- [packages/platform-android/src/__tests__/emulator-lifecycle.test.ts](packages/platform-android/src/__tests__/emulator-lifecycle.test.ts)
- [packages/platform-android/src/emulator-lifecycle.ts](packages/platform-android/src/emulator-lifecycle.ts)
- [packages/platform-apple/src/core/__tests__/install-artifact.test.ts](packages/platform-apple/src/core/__tests__/install-artifact.test.ts)
- [packages/platform-apple/src/core/__tests__/launch-diagnostics.test.ts](packages/platform-apple/src/core/__tests__/launch-diagnostics.test.ts)
- [packages/platform-apple/src/core/__tests__/physical-device-coredevice.test.ts](packages/platform-apple/src/core/__tests__/physical-device-coredevice.test.ts)
- [packages/platform-apple/src/core/__tests__/physical-device-files.test.ts](packages/platform-apple/src/core/__tests__/physical-device-files.test.ts)
- [packages/platform-apple/src/core/config.ts](packages/platform-apple/src/core/config.ts)
- [packages/platform-apple/src/core/physical-device-coredevice.ts](packages/platform-apple/src/core/physical-device-coredevice.ts)
- [packages/platform-apple/src/os/macos/host-provider.test.ts](packages/platform-apple/src/os/macos/host-provider.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-xctestrun-products.test.ts](packages/platform-apple/src/runner/__tests__/runner-xctestrun-products.test.ts)
- [packages/platform-linux/src/__tests__/snapshot.test.ts](packages/platform-linux/src/__tests__/snapshot.test.ts)
- [scripts/coverage-crap/model.test.ts](scripts/coverage-crap/model.test.ts)
- [scripts/coverage-crap/model.ts](scripts/coverage-crap/model.ts)
- [scripts/coverage-crap/run.test.ts](scripts/coverage-crap/run.test.ts)
- [scripts/coverage-crap/run.ts](scripts/coverage-crap/run.ts)
- [scripts/coverage-crap/stamp.test.ts](scripts/coverage-crap/stamp.test.ts)
- [scripts/coverage-crap/stamp.ts](scripts/coverage-crap/stamp.ts)
- [scripts/lib/repo-path.test.ts](scripts/lib/repo-path.test.ts)
- [scripts/lib/repo-path.ts](scripts/lib/repo-path.ts)
- [scripts/vitest-coverage-run-stamp-reporter.test.ts](scripts/vitest-coverage-run-stamp-reporter.test.ts)
- [scripts/vitest-coverage-run-stamp-reporter.ts](scripts/vitest-coverage-run-stamp-reporter.ts)
- [src/commands/schema/cli-help-overview.ts](src/commands/schema/cli-help-overview.ts)
- [tsdown.config.ts](tsdown.config.ts)

</details>



The `agent-device` infrastructure encompasses a multi-platform build system, a comprehensive GitHub Actions CI suite, architecture governance tooling, and specialized release pipelines. The system is designed to handle the complexity of cross-platform automation, involving TypeScript, Swift (iOS/macOS), and Java/Kotlin (Android) components.

For details, see [Build System and Tooling](#9.1), [Architecture Governance and Static Analysis](#9.2), [CI Workflows and Release Pipelines](#9.3), and [Testing Strategy and Integration Tests](#9.4).

---

## Build System and Tooling

The codebase utilizes `pnpm` workspaces for dependency management and `tsdown` for high-performance TypeScript compilation [CONTRIBUTING.md:17-19](). The build configuration defines multiple entry points for the CLI, Daemon, and various utility workers [tsdown.config.ts:94-117](). 

Native helpers and automated test bundles—such as XCTest runner components and Android helper APKs—are compiled using specialized shell scripts and package commands that interface with host native toolchains.

For details, see [Build System and Tooling](#9.1).

Sources: [CONTRIBUTING.md:17-19](), [tsdown.config.ts:94-117]()

---

## Architecture Governance and Static Analysis

To maintain architectural integrity and code quality, the infrastructure includes rigorous static analysis tools and governance ratchets:
- **Layering Guards**: Automated checks enforcing package boundaries, zone definitions, and ownership rules [.github/workflows/ci.yml:91-116]().
- **Fallow Audit**: Dead-code analysis configured via `.fallowrc.json` to track unused exports and maintain code hygiene [.fallowrc.json:3-48]().
- **Coverage-CRAP Gating**: Dynamic analysis scripts combining Istanbul coverage reports with Fallow complexity metrics to block PRs introducing untested, complex code [scripts/coverage-crap/run.ts:1-15](), [scripts/coverage-crap/stamp.ts:1-20]().

For details, see [Architecture Governance and Static Analysis](#9.2).

Sources: [.github/workflows/ci.yml:91-116](), [.fallowrc.json:3-48](), [scripts/coverage-crap/run.ts:1-15](), [scripts/coverage-crap/stamp.ts:1-20]()

---

## CI Workflows and Release Pipelines

The project employs a robust GitHub Actions strategy that shards testing across different operating systems, alongside release workflows that handle npm publishing and native binary packaging [CONTRIBUTING.md:86-112]().

### Infrastructure to Code Mapping: CI Execution

The following diagram shows how GitHub Action workflows map to underlying TypeScript entry points and build scripts.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    CIWorkflow["GitHub CI Workflow"]
    IosWorkflow["iOS Runner Pipeline"]
    AndroidWorkflow["Android Helper Pipeline"]
  end

  subgraph "CodeEntitySpace"
    CliBin["src/bin.ts (runCli)"]
    BuildScript["tsdown.config.ts"]
    XcuitestScript["scripts/package-ios-simulator-runner.sh"]
    AndroidPkg["pnpm package:android-snapshot-helper:npm"]
  end

  CIWorkflow -->|"executes"| CliBin
  IosWorkflow -->|"calls"| XcuitestScript
  AndroidWorkflow -->|"calls"| AndroidPkg
  CliBin -.->|"compiled by"| BuildScript
```
Sources: [.github/workflows/ci.yml:1-151](), [tsdown.config.ts:94-117]()

### Infrastructure to Code Mapping: Release Pipeline

This diagram illustrates the flow from a GitHub Release event to the packaging of native platform helpers.

```mermaid
graph LR
  subgraph "TriggerSpace"
    ReleaseEvent["GitHub Release Published"]
  end

  subgraph "AutomationSpace"
    Workflow["release-ios-runner.yml"]
    PackageScript["scripts/package-ios-simulator-runner.sh"]
  end

  subgraph "ArtifactSpace"
    RunnerZip["AgentDeviceRunner.zip"]
    ManifestJson["manifest.json"]
  end

  ReleaseEvent -->|"triggers"| Workflow
  Workflow -->|"invokes"| PackageScript
  PackageScript -->|"produces"| RunnerZip
  PackageScript -->|"produces"| ManifestJson
```
Sources: [CONTRIBUTING.md:86-112]()

For details, see [CI Workflows and Release Pipelines](#9.3).

---

## Testing Strategy and Integration Tests

The testing suite is structured around Vitest projects, hermetic environment setups, and provider-backed scenarios [fallow-baselines/health.json:1-123](). It includes `check:affected` dependency routing, live-device E2E harnesses, and mutation testing configurations.

For details, see [Testing Strategy and Integration Tests](#9.4).

Sources: [fallow-baselines/health.json:1-123]()

---

# Page: Build System and Tooling

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-fixture-app/action.yml](.github/actions/setup-fixture-app/action.yml)
- [.github/actions/setup-fixture-app/fetch-artifact.sh](.github/actions/setup-fixture-app/fetch-artifact.sh)
- [.github/actions/setup-fixture-app/locate-android-apk.sh](.github/actions/setup-fixture-app/locate-android-apk.sh)
- [.github/actions/setup-fixture-app/repack-android-apk.sh](.github/actions/setup-fixture-app/repack-android-apk.sh)
- [.github/actions/setup-fixture-app/resolve-artifact-name.sh](.github/actions/setup-fixture-app/resolve-artifact-name.sh)
- [.github/actions/setup-fixture-app/trusted-artifact.mjs](.github/actions/setup-fixture-app/trusted-artifact.mjs)
- [.github/actions/setup-test-app-dependencies/action.yml](.github/actions/setup-test-app-dependencies/action.yml)
- [.github/workflows/replays-manual.yml](.github/workflows/replays-manual.yml)
- [.github/workflows/test-app-build-cache.yml](.github/workflows/test-app-build-cache.yml)
- [examples/sdk/batch-orchestration.ts](examples/sdk/batch-orchestration.ts)
- [examples/sdk/contracts-result.ts](examples/sdk/contracts-result.ts)
- [examples/sdk/metro-runtime.ts](examples/sdk/metro-runtime.ts)
- [examples/sdk/tsconfig.json](examples/sdk/tsconfig.json)
- [examples/test-app/app.config.js](examples/test-app/app.config.js)
- [examples/test-app/package.json](examples/test-app/package.json)
- [examples/test-app/patches/image-size@1.2.1.patch](examples/test-app/patches/image-size@1.2.1.patch)
- [examples/test-app/pnpm-lock.yaml](examples/test-app/pnpm-lock.yaml)
- [examples/test-app/pnpm-workspace.yaml](examples/test-app/pnpm-workspace.yaml)
- [examples/test-app/security/image-size-security.test.mjs](examples/test-app/security/image-size-security.test.mjs)
- [examples/test-app/src/screens/AutomationLabScreen.tsx](examples/test-app/src/screens/AutomationLabScreen.tsx)
- [examples/test-app/src/theme.ts](examples/test-app/src/theme.ts)
- [packages/host-kit/package.json](packages/host-kit/package.json)
- [packages/host-kit/src/archive.fixtures.ts](packages/host-kit/src/archive.fixtures.ts)
- [packages/host-kit/src/internal/archive-extraction-tar.test.ts](packages/host-kit/src/internal/archive-extraction-tar.test.ts)
- [packages/host-kit/src/internal/archive-extraction-zip.test.ts](packages/host-kit/src/internal/archive-extraction-zip.test.ts)
- [packages/host-kit/src/internal/archive-extraction.test.ts](packages/host-kit/src/internal/archive-extraction.test.ts)
- [packages/platform-android/src/__tests__/app-lifecycle-parse.test.ts](packages/platform-android/src/__tests__/app-lifecycle-parse.test.ts)
- [packages/platform-android/src/__tests__/app-parsers.test.ts](packages/platform-android/src/__tests__/app-parsers.test.ts)
- [packages/platform-android/src/__tests__/doctor.test.ts](packages/platform-android/src/__tests__/doctor.test.ts)
- [packages/platform-android/src/__tests__/emulator-lifecycle.test.ts](packages/platform-android/src/__tests__/emulator-lifecycle.test.ts)
- [packages/platform-android/src/app-parsers.ts](packages/platform-android/src/app-parsers.ts)
- [packages/platform-android/src/doctor.ts](packages/platform-android/src/doctor.ts)
- [packages/platform-android/src/emulator-lifecycle.ts](packages/platform-android/src/emulator-lifecycle.ts)
- [packages/platform-apple/src/core/__tests__/install-artifact.test.ts](packages/platform-apple/src/core/__tests__/install-artifact.test.ts)
- [packages/platform-apple/src/core/__tests__/launch-diagnostics.test.ts](packages/platform-apple/src/core/__tests__/launch-diagnostics.test.ts)
- [packages/platform-apple/src/core/__tests__/physical-device-coredevice.test.ts](packages/platform-apple/src/core/__tests__/physical-device-coredevice.test.ts)
- [packages/platform-apple/src/core/__tests__/physical-device-files.test.ts](packages/platform-apple/src/core/__tests__/physical-device-files.test.ts)
- [packages/platform-apple/src/core/config.ts](packages/platform-apple/src/core/config.ts)
- [packages/platform-apple/src/core/physical-device-coredevice.ts](packages/platform-apple/src/core/physical-device-coredevice.ts)
- [packages/platform-apple/src/os/macos/host-provider.test.ts](packages/platform-apple/src/os/macos/host-provider.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-xctestrun-products.test.ts](packages/platform-apple/src/runner/__tests__/runner-xctestrun-products.test.ts)
- [packages/platform-harmonyos/src/__tests__/hdc.test.ts](packages/platform-harmonyos/src/__tests__/hdc.test.ts)
- [packages/platform-linux/src/__tests__/snapshot.test.ts](packages/platform-linux/src/__tests__/snapshot.test.ts)
- [packages/provision-kit/src/boot-diagnostics.test.ts](packages/provision-kit/src/boot-diagnostics.test.ts)
- [packages/provision-kit/src/boot-diagnostics.ts](packages/provision-kit/src/boot-diagnostics.ts)
- [packages/provision-kit/src/toolchain-probe.ts](packages/provision-kit/src/toolchain-probe.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/build-xcuitest-apple.sh](scripts/build-xcuitest-apple.sh)
- [scripts/coverage-crap/patches.test.ts](scripts/coverage-crap/patches.test.ts)
- [scripts/layering/project-references.test.ts](scripts/layering/project-references.test.ts)
- [scripts/lib/cli-args.ts](scripts/lib/cli-args.ts)
- [scripts/replays/android-manual.sh](scripts/replays/android-manual.sh)
- [scripts/replays/android-manual.test.ts](scripts/replays/android-manual.test.ts)
- [scripts/swift-toolchain-tmpdir.test.ts](scripts/swift-toolchain-tmpdir.test.ts)
- [scripts/swift-toolchain-tmpdir.ts](scripts/swift-toolchain-tmpdir.ts)
- [src/commands/schema/cli-help-overview.ts](src/commands/schema/cli-help-overview.ts)
- [src/platform-runtime-host-diagnostics.ts](src/platform-runtime-host-diagnostics.ts)
- [test/ci/trusted-fixture-artifact.test.mjs](test/ci/trusted-fixture-artifact.test.mjs)
- [test/scripts/setup-fixture-app-fallback-smoke.sh](test/scripts/setup-fixture-app-fallback-smoke.sh)
- [tsconfig.json](tsconfig.json)
- [tsconfig.typecheck.json](tsconfig.typecheck.json)
- [tsdown.config.ts](tsdown.config.ts)

</details>



The `agent-device` project utilizes a modern TypeScript build pipeline centered around **tsdown** (a bundle-focused build tool powered by Rolldown), alongside specialized shell and Node.js scripts for native platform helpers (XCTest and Android). The system is designed to manage a multi-platform workspace with strict TypeScript project references, package boundaries, and native binary artifacts.

## TypeScript Compilation and tsdown

The core TypeScript codebase is compiled using `tsdown`, which handles multi-entry library bundling, declaration generation, and version injection.

### Configuration
The primary configuration is defined in `tsdown.config.ts` [tsdown.config.ts:94-196](). It targets the `es2022` syntax, outputs **ESM** (ECMAScript Modules) for a Node.js target, and defines custom chunk grouping for public SDK exports [tsdown.config.ts:14-63,177-195]().

Key features of the build configuration include:
*   **Multi-entry Build**: The system produces multiple entry points for SDK components, binaries, internal daemons, and companions [tsdown.config.ts:95-117]().
*   **DTS Bundling & Ambient Declarations**: Bundles type declarations per entry while stripping or handling ambient workspace dependencies via custom plugins like `dropAmbientDeclarationImports` [tsdown.config.ts:65-92,150-153]().
*   **Version Injection**: The current package version from `package.json` is injected into the build via the `__AGENT_DEVICE_VERSION__` global definition [tsdown.config.ts:10-12,183]().
*   **Workspace Bundling**: Automatically inlines workspace packages matching `^@agent-device/` [tsdown.config.ts:119]().

### Build Entries
| Entry Name | Source Path | Purpose |
| :--- | :--- | :--- |
| `index` | `src/sdk/index.ts` | Main SDK entry point |
| `internal/daemon` | `src/daemon.ts` | Background daemon logic |
| `internal/bin` | `src/bin.ts` | CLI entry point |
| `metro` | `src/sdk/metro.ts` | Metro bundler integration |
| `android-adb` | `src/sdk/android-adb.ts` | Android ADB communication layer |

Sources: [tsdown.config.ts:94-117]()

## pnpm Workspace and TypeScript Project References

The project is structured as a pnpm workspace (`pnpm-workspace.yaml`) encompassing root configurations and multiple packages under `packages/*` [pnpm-workspace.yaml:1-3](). To keep the type system sound and prevent drift between package manifests and TypeScript compilation graphs, the repository enforces strict project reference checks [scripts/layering/project-references.test.ts:1-9]().

### Project Reference Invariants
The TypeScript project graph synchronizes three views:
1. Workspace package directories discovered via `readWorkspacePackages` [scripts/layering/project-references.test.ts:47-51]().
2 Root manifest workspace dependency declarations (`workspace:*`) [scripts/layering/project-references.test.ts:118-140]().
3 Per-package `references` lists in `tsconfig.json` and `tsconfig.typecheck.json` [scripts/layering/project-references.test.ts:40-59]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Workspace Manifests"
        "Package References"
        "Typecheck Build Node"
    end

    subgraph "Code Entity Space"
        PWM["pnpm-workspace.yaml: packages/*"]
        TPT["scripts/layering/project-references.test.ts"]
        TTJ["tsconfig.typecheck.json"]
        TSC["tsconfig.json"]
    end

    PWM --> TPT
    TTJ --> TPT
    TSC --> TPT
```

Sources: [pnpm-workspace.yaml:1-3](), [scripts/layering/project-references.test.ts:1-60]()

## iOS XCTest Build System

Building the iOS runner (`AgentDeviceRunner`) involves complex `xcodebuild` orchestrations to ensure the runner is correctly signed and optimized for test execution.

### Build Script: `build-xcuitest-apple.sh`
This shell script manages the lifecycle of the XCTest bundle build [scripts/build-xcuitest-apple.sh:1-185]().
1.  **Platform Resolution**: Determines if the target platform is `ios`, `macos`, `tvos`, or `visionos` from `AGENT_DEVICE_XCUITEST_PLATFORM` [scripts/build-xcuitest-apple.sh:4-11,25-43]().
2.  **Simulator Discovery**: Uses `simctl` via a Node.js helper snippet to find a suitable booted simulator if a specific destination isn't provided [scripts/build-xcuitest-apple.sh:45-77]().
3.  **Xcodebuild Execution**: Runs `xcodebuild build-for-testing` with dynamic build settings derived for the platform and destination [scripts/build-xcuitest-apple.sh:135-151]().
4.  **Isolation Scan & Post-processing**: Runs runner isolation diagnostics on build logs, patches icons, and writes cache metadata [scripts/build-xcuitest-apple.sh:156-185]().

### Cache Metadata and Fingerprinting
To avoid unnecessary rebuilds, the system tracks runner source files and toolchain states:
*   **Build Settings Generation**: Writes build settings to `$DERIVED_PATH/Logs/agent-device-build-settings.txt` [scripts/build-xcuitest-apple.sh:131-134]().
*   **Isolation Diagnostics**: Validates compilation output using `runner-isolation-diagnostics.ts` to enforce test bundle integrity [scripts/build-xcuitest-apple.sh:176-180]().

Sources: [scripts/build-xcuitest-apple.sh:1-185]()

## Native Helper Integration and Build Tooling

The build system bridges TypeScript daemon processes with native helper binaries and caching layers.

```mermaid
graph LR
    subgraph "Build Time"
        XCB["xcodebuild"]
        SHEL["build-xcuitest-apple.sh"]
    end

    subgraph "Runtime (Daemon)"
        TSD["tsdown.config.ts"]
        WDT["write-xcuitest-cache-metadata.ts"]
    end

    subgraph "Execution"
        RUN["AgentDeviceRunner.app"]
    end

    SHEL --> XCB
    XCB --> RUN
    XCB --> WDT
    WDT --> TSD
```

| Tool / Script | Role | Implementation |
| :--- | :--- | :--- |
| `tsdown` | Bundles TypeScript entries and handles DTS extraction | [tsdown.config.ts:94-196]() |
| `build-xcuitest-apple.sh` | Compiles and prepares Apple XCTest bundles | [scripts/build-xcuitest-apple.sh:1-185]() |
| `project-references.test.ts` | Asserts workspace and tsconfig reference graph integrity | [scripts/layering/project-references.test.ts:1-60]() |

Sources: [tsdown.config.ts:94-196](), [scripts/build-xcuitest-apple.sh:1-185](), [scripts/layering/project-references.test.ts:1-60]()

---

# Page: Architecture Governance and Static Analysis

# Architecture Governance and Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.fallowrc.json](.fallowrc.json)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [fallow-baselines/health.json](fallow-baselines/health.json)
- [packages/capture-kit/package.json](packages/capture-kit/package.json)
- [packages/capture-kit/src/screenshot-diff-components.ts](packages/capture-kit/src/screenshot-diff-components.ts)
- [packages/capture-kit/src/screenshot-diff-overlay-matches.ts](packages/capture-kit/src/screenshot-diff-overlay-matches.ts)
- [packages/capture-kit/src/screenshot-diff-region-overlay.ts](packages/capture-kit/src/screenshot-diff-region-overlay.ts)
- [packages/capture-kit/src/screenshot-diff-region-split.ts](packages/capture-kit/src/screenshot-diff-region-split.ts)
- [packages/capture-kit/src/screenshot-diff-region-types.ts](packages/capture-kit/src/screenshot-diff-region-types.ts)
- [packages/capture-kit/src/screenshot-diff-regions.ts](packages/capture-kit/src/screenshot-diff-regions.ts)
- [packages/capture-kit/src/screenshot-diff.test.ts](packages/capture-kit/src/screenshot-diff.test.ts)
- [packages/capture-kit/src/screenshot-diff.ts](packages/capture-kit/src/screenshot-diff.ts)
- [packages/contracts/src/request-progress.ts](packages/contracts/src/request-progress.ts)
- [packages/daemon/src/server/__tests__/daemon-runtime-app-log.test.ts](packages/daemon/src/server/__tests__/daemon-runtime-app-log.test.ts)
- [packages/daemon/src/server/http/daemon-runtime-bounded-close.test.ts](packages/daemon/src/server/http/daemon-runtime-bounded-close.test.ts)
- [packages/daemon/src/server/http/daemon-runtime-close.test.ts](packages/daemon/src/server/http/daemon-runtime-close.test.ts)
- [packages/daemon/src/server/http/http-authorization.ts](packages/daemon/src/server/http/http-authorization.ts)
- [packages/daemon/src/server/http/http-server.ts](packages/daemon/src/server/http/http-server.ts)
- [packages/daemon/src/server/http/server-shutdown.ts](packages/daemon/src/server/http/server-shutdown.ts)
- [packages/daemon/src/server/http/server-startup.ts](packages/daemon/src/server/http/server-startup.ts)
- [packages/platform-apple/package.json](packages/platform-apple/package.json)
- [packages/platform-apple/src/runner/__tests__/host-setup.ts](packages/platform-apple/src/runner/__tests__/host-setup.ts)
- [scripts/__tests__/closure-growth-rule.test.ts](scripts/__tests__/closure-growth-rule.test.ts)
- [scripts/__tests__/closure-growth-rule.ts](scripts/__tests__/closure-growth-rule.ts)
- [scripts/__tests__/committed-source-tree.ts](scripts/__tests__/committed-source-tree.ts)
- [scripts/__tests__/eager-closure-budgets.test.ts](scripts/__tests__/eager-closure-budgets.test.ts)
- [scripts/__tests__/eager-closure-budgets.ts](scripts/__tests__/eager-closure-budgets.ts)
- [scripts/coverage-crap/model.test.ts](scripts/coverage-crap/model.test.ts)
- [scripts/coverage-crap/model.ts](scripts/coverage-crap/model.ts)
- [scripts/coverage-crap/run.test.ts](scripts/coverage-crap/run.test.ts)
- [scripts/coverage-crap/run.ts](scripts/coverage-crap/run.ts)
- [scripts/coverage-crap/stamp.test.ts](scripts/coverage-crap/stamp.test.ts)
- [scripts/coverage-crap/stamp.ts](scripts/coverage-crap/stamp.ts)
- [scripts/depgraph/README.md](scripts/depgraph/README.md)
- [scripts/depgraph/affected-run.ts](scripts/depgraph/affected-run.ts)
- [scripts/depgraph/affected.test.ts](scripts/depgraph/affected.test.ts)
- [scripts/depgraph/affected.ts](scripts/depgraph/affected.ts)
- [scripts/depgraph/build.ts](scripts/depgraph/build.ts)
- [scripts/depgraph/import-graph.test.ts](scripts/depgraph/import-graph.test.ts)
- [scripts/depgraph/import-graph.ts](scripts/depgraph/import-graph.ts)
- [scripts/depgraph/load.ts](scripts/depgraph/load.ts)
- [scripts/depgraph/model.test.ts](scripts/depgraph/model.test.ts)
- [scripts/depgraph/model.ts](scripts/depgraph/model.ts)
- [scripts/fuzz/envelope.test.ts](scripts/fuzz/envelope.test.ts)
- [scripts/layering/architecture-ownership.test.ts](scripts/layering/architecture-ownership.test.ts)
- [scripts/layering/architecture-ownership.ts](scripts/layering/architecture-ownership.ts)
- [scripts/layering/check.ts](scripts/layering/check.ts)
- [scripts/layering/commands-schema-boundary.test.ts](scripts/layering/commands-schema-boundary.test.ts)
- [scripts/layering/daemon-client-entry.test.ts](scripts/layering/daemon-client-entry.test.ts)
- [scripts/layering/daemon-modularity.test.ts](scripts/layering/daemon-modularity.test.ts)
- [scripts/layering/daemon-modularity.ts](scripts/layering/daemon-modularity.ts)
- [scripts/layering/daemon-platform-boundary.test.ts](scripts/layering/daemon-platform-boundary.test.ts)
- [scripts/layering/daemon-platform-runtime-inventory.test.ts](scripts/layering/daemon-platform-runtime-inventory.test.ts)
- [scripts/layering/daemon-platform-runtime-inventory.ts](scripts/layering/daemon-platform-runtime-inventory.ts)
- [scripts/layering/layering-ast.ts](scripts/layering/layering-ast.ts)
- [scripts/layering/model.test.ts](scripts/layering/model.test.ts)
- [scripts/layering/model.ts](scripts/layering/model.ts)
- [scripts/layering/package-boundaries-facade.test.ts](scripts/layering/package-boundaries-facade.test.ts)
- [scripts/layering/package-boundaries.test.ts](scripts/layering/package-boundaries.test.ts)
- [scripts/layering/package-boundaries.ts](scripts/layering/package-boundaries.ts)
- [scripts/layering/package-entry-surface.test.ts](scripts/layering/package-entry-surface.test.ts)
- [scripts/layering/package-entry-surface.ts](scripts/layering/package-entry-surface.ts)
- [scripts/layering/package-export-surface.test.ts](scripts/layering/package-export-surface.test.ts)
- [scripts/layering/package-export-surface.ts](scripts/layering/package-export-surface.ts)
- [scripts/layering/platform-package-policy.test.ts](scripts/layering/platform-package-policy.test.ts)
- [scripts/layering/platform-package-policy.ts](scripts/layering/platform-package-policy.ts)
- [scripts/layering/provider-snapshot-presentation-policy.test.ts](scripts/layering/provider-snapshot-presentation-policy.test.ts)
- [scripts/layering/provider-snapshot-presentation-policy.ts](scripts/layering/provider-snapshot-presentation-policy.ts)
- [scripts/layering/ratchet-reference.test.ts](scripts/layering/ratchet-reference.test.ts)
- [scripts/layering/ratchet-reference.ts](scripts/layering/ratchet-reference.ts)
- [scripts/layering/root-module-zones.ts](scripts/layering/root-module-zones.ts)
- [scripts/layering/session-authority-overlay.test.ts](scripts/layering/session-authority-overlay.test.ts)
- [scripts/layering/session-state.ts](scripts/layering/session-state.ts)
- [scripts/layering/snapshot-presentation-boundary.test.ts](scripts/layering/snapshot-presentation-boundary.test.ts)
- [scripts/layering/test-colocation.test.ts](scripts/layering/test-colocation.test.ts)
- [scripts/layering/test-colocation.ts](scripts/layering/test-colocation.ts)
- [scripts/layering/tracked-sources.ts](scripts/layering/tracked-sources.ts)
- [scripts/layering/zone-policy.test.ts](scripts/layering/zone-policy.test.ts)
- [scripts/layering/zone-policy.ts](scripts/layering/zone-policy.ts)
- [scripts/lib/repo-path.test.ts](scripts/lib/repo-path.test.ts)
- [scripts/lib/repo-path.ts](scripts/lib/repo-path.ts)
- [scripts/print-daemon-state-dir.ts](scripts/print-daemon-state-dir.ts)
- [scripts/vitest-coverage-run-stamp-reporter.test.ts](scripts/vitest-coverage-run-stamp-reporter.test.ts)
- [scripts/vitest-coverage-run-stamp-reporter.ts](scripts/vitest-coverage-run-stamp-reporter.ts)

</details>



The architecture governance and static analysis engine of `agent-device` enforces strict modular boundaries, package isolation, dependency direction rules, eager-closure budgets, dead-code analysis, and test quality metrics (CRAP gating). These checks run as part of CI workflows (`.github/workflows/ci.yml:1-151`) to prevent architectural degradation, uncontrolled dependency cycles, and undocumented state ownership expansion.

---

## 1. The Layering Check Engine and Zone Boundaries

The custom layering check engine coordinates graph parsing and rule verification across the codebase [scripts/layering/check.ts:1-113](). It evaluates policies across global production files, a ranked target spine, the zone graph, and daemon-specific interior boundaries.

The ranked target spine (`TARGET_DAG_RANK`) establishes a strict hierarchical order where lower layers cannot import higher layers [scripts/layering/model.ts:57-86](). Unranked zones (`UNRANKED_ZONES`) such as workspace packages and platform implementations bypass the linear spine but remain subject to intra-zone value-cycle and package export rules [scripts/layering/model.ts:109-125]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["CLI Interface"] --> DaemonServer["Daemon Server Engine"]
        DaemonServer --> Contracts["Core Contracts & Kernel"]
    end
    subgraph "CodeEntitySpace"
        cliFile["src/cli.ts"] --> daemonServerModule["packages/daemon/src/server/http/http-server.ts"]
        daemonServerModule --> contractsModule["packages/contracts/src/"]
    end
```
*Figure 1: Bridging natural language layering concepts to code entity modules in the target spine.*

Sources: `scripts/layering/check.ts:1-113](), [scripts/layering/model.ts:57-125]()`

---

## 2. Package Boundaries and Workspace Export Enforcement

Rule R11 enforces strict workspace package isolation and export mapping [scripts/layering/package-boundaries.test.ts:1-26](). Every workspace package declared in the monorepo must explicitly expose its public surface via manifest `exports` fields, which are validated against tracked source targets [scripts/layering/package-boundaries.test.ts:71-101]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        WorkspaceManifest["Package Manifest (package.json)"] --> ExportResolver["Export Path Target Resolver"]
        ExportResolver --> TrackedSource["Tracked Source File"]
    end
    subgraph "CodeEntitySpace"
        manifestFile["packages/kernel/package.json"] --> resolverFunc["readWorkspacePackages()"]
        resolverFunc --> targetSource["packages/kernel/src/device.ts"]
    end
```
*Figure 2: Package boundary verification mapping workspace manifests to compiled source targets.*

Sources: `scripts/layering/package-boundaries.test.ts:1-101]()`

---

## 3. Session State Ownership and Modular Ratchets

The daemon enforces strict ownership boundaries over mutable state (`SessionState`). Rule R7 tracks writer-owned fields and owner file claims [scripts/layering/daemon-modularity.ts:18-58](). Any unapproved write or increase in owner file counts breaks the R10 daemon modularity ratchet against the merge-base. Rule R9 controls the maximum type-only cycle size across zones to prevent unbounded type-level coupling [scripts/layering/daemon-modularity.ts:155-162]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SessionState["Session State Record"] --> WriterValidation["Writer Field Ownership Check (R7)"]
        WriterValidation --> ModularityRatchet["Daemon Modularity Ratchet (R10)"]
    end
    subgraph "CodeEntitySpace"
        sessionStateFile["packages/daemon/src/core/session-state.ts"] --> checkerFunc["checkDaemonModularityRatchets()"]
        checkerFunc --> ratchetRef["ratchet-reference.ts"]
    end
```
*Figure 3: Session state tracking and modularity ratchet evaluation pipeline.*

Sources: `scripts/layering/daemon-modularity.ts:18-162]()`

---

## 4. Eager-Closure Budgets and ADR-0019 Compliance

ADR-0019 mandates that platform package façades remain implementation-lazy. The eager-closure budget check walks the AST to evaluate how many modules are loaded transitively when importing specific entry points [scripts/__tests__/eager-closure-budgets.ts:1-73]().

Entries are categorized into `platform-facade`, `vocabulary-facade`, `domain-facade`, and `mechanics-surface` [scripts/__tests__/eager-closure-budgets.ts:38-43](). Concrete platform implementations matching `PLATFORM_IMPLEMENTATION_PATTERNS` are strictly forbidden from appearing in the static closure of neutral façades prior to explicit dynamic binding [scripts/__tests__/eager-closure-budgets.ts:80-83]().

Sources: `scripts/__tests__/eager-closure-budgets.ts:1-83]()`

---

## 5. Dependency Graph and Import Analysis

The dependency graph engine (`scripts/depgraph/`) parses static value imports, type-only imports, and dynamic imports using `oxc-parser` AST visitors [scripts/layering/model.ts:5-20](). It constructs directed import graphs to identify circular dependencies, validate zone separation, and generate graph reports.

Sources: `scripts/layering/model.ts:5-20]()`

---

## 6. Fallow Dead-Code Analysis

Dead-code analysis is driven by `fallow` utilizing configuration defined in `.fallowrc.json` [.fallowrc.json:1-48](). The configuration defines primary entry points, framework integrations (`mutation-pilot`), ignore patterns for test fixtures and scripts, and explicit dependency/export exemptions for dynamic plugin loading architectures [.fallowrc.json:3-112]().

Sources: `.fallowrc.json:1-112]()`

---

## 7. Coverage-CRAP Rating Gating

Test suite quality is governed by combined coverage and CRAP (Change Risk Analyzer and Predictor) index gating (`scripts/coverage-crap/`) [scripts/coverage-crap/run.test.ts:40-54](). Functions exceeding complexity thresholds without adequate test coverage emit failures during CI verification runs, preventing untested high-complexity code from merging.

Sources: `scripts/coverage-crap/run.test.ts:40-54]()`

---

# Page: CI Workflows and Release Pipelines

# CI Workflows and Release Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/boot-ios-test-simulator/action.yml](.github/actions/boot-ios-test-simulator/action.yml)
- [.github/actions/setup-apple-runner-build/action.yml](.github/actions/setup-apple-runner-build/action.yml)
- [.github/actions/setup-node-pnpm/action.yml](.github/actions/setup-node-pnpm/action.yml)
- [.github/actions/smoke-macos/action.yml](.github/actions/smoke-macos/action.yml)
- [.github/actions/upload-agent-device-artifacts/action.yml](.github/actions/upload-agent-device-artifacts/action.yml)
- [.github/workflows/agent-guidance.yml](.github/workflows/agent-guidance.yml)
- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/apple.yml](.github/workflows/apple.yml)
- [.github/workflows/conformance-differential.yml](.github/workflows/conformance-differential.yml)
- [.github/workflows/conformance-regenerate.yml](.github/workflows/conformance-regenerate.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/perf-nightly.yml](.github/workflows/perf-nightly.yml)
- [.github/workflows/pr-cancel-on-close.yml](.github/workflows/pr-cancel-on-close.yml)
- [.github/workflows/pr-preview-cleanup.yml](.github/workflows/pr-preview-cleanup.yml)
- [.github/workflows/pr-preview.yml](.github/workflows/pr-preview.yml)
- [.github/workflows/publish-mcp-registry.yml](.github/workflows/publish-mcp-registry.yml)
- [.github/workflows/release-android-snapshot-helper.yml](.github/workflows/release-android-snapshot-helper.yml)
- [.github/workflows/release-ios-runner.yml](.github/workflows/release-ios-runner.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/replays-nightly.yml](.github/workflows/replays-nightly.yml)
- [.github/workflows/size.yml](.github/workflows/size.yml)
- [.github/workflows/xctest-nightly.yml](.github/workflows/xctest-nightly.yml)
- [android/ime-helper/AndroidManifest.xml](android/ime-helper/AndroidManifest.xml)
- [android/ime-helper/README.md](android/ime-helper/README.md)
- [android/snapshot-helper/AndroidManifest.xml](android/snapshot-helper/AndroidManifest.xml)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+BlockingSystemModalResolution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+BlockingSystemModalResolution.swift)
- [docs/adr/FORMAT.md](docs/adr/FORMAT.md)
- [docs/evidence/ios-boot-build-overlap-2026-10-19.md](docs/evidence/ios-boot-build-overlap-2026-10-19.md)
- [scripts/__tests__/agent-guidance-contract.test.ts](scripts/__tests__/agent-guidance-contract.test.ts)
- [scripts/__tests__/apple-ci-impact.test.ts](scripts/__tests__/apple-ci-impact.test.ts)
- [scripts/__tests__/check-doc-prose.test.ts](scripts/__tests__/check-doc-prose.test.ts)
- [scripts/__tests__/release-plan.test.ts](scripts/__tests__/release-plan.test.ts)
- [scripts/__tests__/release-version.test.ts](scripts/__tests__/release-version.test.ts)
- [scripts/__tests__/xctest-declarations.test.ts](scripts/__tests__/xctest-declarations.test.ts)
- [scripts/__tests__/xctest-selection.test.ts](scripts/__tests__/xctest-selection.test.ts)
- [scripts/check-affected/device-lanes.test.ts](scripts/check-affected/device-lanes.test.ts)
- [scripts/check-affected/device-lanes.ts](scripts/check-affected/device-lanes.ts)
- [scripts/check-doc-prose.ts](scripts/check-doc-prose.ts)
- [scripts/check-xctest-selection.ts](scripts/check-xctest-selection.ts)
- [scripts/gate/audit-coverage.test.ts](scripts/gate/audit-coverage.test.ts)
- [scripts/gate/audit.test.ts](scripts/gate/audit.test.ts)
- [scripts/gate/audit.ts](scripts/gate/audit.ts)
- [scripts/gate/check.ts](scripts/gate/check.ts)
- [scripts/gate/declarations.ts](scripts/gate/declarations.ts)
- [scripts/gate/model.test.ts](scripts/gate/model.test.ts)
- [scripts/gate/model.ts](scripts/gate/model.ts)
- [scripts/gate/workflows.test.ts](scripts/gate/workflows.test.ts)
- [scripts/gate/workflows.ts](scripts/gate/workflows.ts)
- [scripts/ios-snapshot-benchmark/size-install.test.ts](scripts/ios-snapshot-benchmark/size-install.test.ts)
- [scripts/package-ios-simulator-runner.sh](scripts/package-ios-simulator-runner.sh)
- [scripts/release-plan.mjs](scripts/release-plan.mjs)
- [scripts/release-publish.mjs](scripts/release-publish.mjs)
- [scripts/release-version.mjs](scripts/release-version.mjs)
- [scripts/size-report-format.mjs](scripts/size-report-format.mjs)
- [scripts/size-report-install.mjs](scripts/size-report-install.mjs)
- [scripts/size-report.mjs](scripts/size-report.mjs)
- [scripts/wait-for-ios-simulator.sh](scripts/wait-for-ios-simulator.sh)
- [scripts/xctest-declarations.ts](scripts/xctest-declarations.ts)
- [test/ci/release-workflow.test.ts](test/ci/release-workflow.test.ts)
- [test/ci/root-docs-paths-ignore.test.ts](test/ci/root-docs-paths-ignore.test.ts)
- [test/ci/size-workflow.test.ts](test/ci/size-workflow.test.ts)
- [test/ci/upload-agent-device-artifacts.test.ts](test/ci/upload-agent-device-artifacts.test.ts)
- [test/integration/cli-json.ts](test/integration/cli-json.ts)
- [test/integration/linux-e2e/command-evidence.ad](test/integration/linux-e2e/command-evidence.ad)
- [test/integration/linux-e2e/command-evidence.ts](test/integration/linux-e2e/command-evidence.ts)
- [test/integration/linux-e2e/live-runner.ts](test/integration/linux-e2e/live-runner.ts)
- [test/repo-guards/command-doc-coverage.test.ts](test/repo-guards/command-doc-coverage.test.ts)
- [test/repo-guards/interaction-guarantees.test.ts](test/repo-guards/interaction-guarantees.test.ts)
- [test/repo-guards/runner-source-assertions.ts](test/repo-guards/runner-source-assertions.ts)

</details>



This page details the GitHub Actions infrastructure used for continuous integration, automated testing across multiple platforms (iOS, Android, macOS, Linux, Web), automated gate declarations, architecture governance tooling, and release pipelines for native helpers and registry metadata.

## Overview of CI Architecture

The `agent-device` project utilizes a structured CI matrix to enforce cross-platform compatibility, static analysis guarantees, and device-bound execution. Because the codebase interacts with native accessibility APIs, device runtimes, and hardware simulators, workflows are divided into platform-specific lanes, nightly fuzzers, and performance analysis pipelines.

### Workflow Triggers, Concurrency, and Gate Declarations
Workflows typically trigger on `pull_request` (ignoring documentation paths) and `push` to the `main` branch [.github/workflows/android.yml:3-22](), [.github/workflows/linux.yml:3-22](). Concurrency groups are defined to cancel in-progress runs on the same branch using unique workflow and ref specifiers [.github/workflows/android.yml:27-30](), [.github/workflows/linux.yml:26-29](). 

The static verification engine utilizes a declarative gate system parsed via `scripts/gate/workflows.ts` to map GitHub Action workflow steps to registered check identifiers (`CheckId`) [scripts/gate/workflows.ts:1-32]().

**CI Pipeline Data Flow and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Source Space"
        SRC["TypeScript/Swift/Java Source Code"]
        REPLAYS[".ad Replay Scripts"]
    end

    subgraph "Gate and Lane Engine"
        WF["scripts/gate/workflows.ts (loadLanes)"]
        DL["scripts/check-affected/device-lanes.ts (selectChecks)"]
        RG[".github/actions/run-gate (runGate)"]
    end

    subgraph "Execution Surfaces"
        IOS_JOB[".github/workflows/apple.yml"]
        AND_JOB[".github/workflows/android.yml"]
        LIN_JOB[".github/workflows/linux.yml"]
        SIZE_JOB[".github/workflows/size.yml"]
    end

    subgraph "Output Space"
        JUNIT["JUnit Reports test/artifacts/*.junit.xml"]
        ART["Artifact Uploads upload-agent-device-artifacts"]
        REL["GitHub Release Assets"]
    end

    SRC --> WF
    REPLAYS --> IOS_JOB
    SRC --> DL
    
    WF --> RG
    DL --> RG
    
    RG --> IOS_JOB
    RG --> AND_JOB
    RG --> LIN_JOB
    RG --> SIZE_JOB

    IOS_JOB --> JUNIT
    AND_EMU["Android Emulator Run"] --> ART
    LIN_JOB --> ART
    IOS_JOB --> REL
```
Sources: [.github/workflows/android.yml:31-86](), [.github/workflows/linux.yml:30-156](), [scripts/gate/workflows.ts:1-171](), [scripts/check-affected/device-lanes.ts:1-40]()

---

## Core CI Workflows

### 1. Android Workflow
The Android workflow runs smoke checks and device integration tests inside a standard container equipped with an Android emulator [.github/workflows/android.yml:31-86]().
- **Toolchain & Helpers**: Sets up the Node/pnpm environment, initializes the Android replay host via `setup-android-replay-host`, and restores the fixture APK artifact via `setup-fixture-app` [.github/workflows/android.yml:41-60]().
- **Emulator Execution**: Uses `reactivecircus/android-emulator-runner` to run API 36 (`x86_64`, `pixel_7`) with headless graphics options (`-no-window -gpu swiftshader_indirect`) [.github/workflows/android.yml:64-71]().
- **Script Invocation**: Executes `test/integration/smoke-android-emulator.test.ts` with serialized environment variables and runs settings replays with JUnit reporting [.github/workflows/android.yml:78-79]().

Sources: [.github/workflows/android.yml:31-86]()

### 2. Linux Workflow
The Linux workflow provisions a virtual desktop stack to execute Linux desktop automation tests and accessibility checks [.github/workflows/linux.yml:30-156]().
- **Desktop Dependencies**: Installs `xvfb`, `xdotool`, `scrot`, `at-spi2-core`, and `dbus-x11` with strict apt timeout protections [.github/workflows/linux.yml:56-79]().
- **Runtime Environment**: Initializes `Xvfb` on display `:99`, launches a persistent session D-Bus daemon, and boots the `at-spi2-registryd` accessibility registry daemon [.github/workflows/linux.yml:83-112]().
- **Smoke and Evidence**: Executes the Linux replay smoke gate (`replay-linux`) and verifies command evidence outputs [.github/workflows/linux.yml:127-147]().

Sources: [.github/workflows/linux.yml:30-156]()

### 3. Apple and iOS Workflows
Apple workflows run on macOS runners (`macos-26`) to interface directly with `simctl`, `xcodebuild`, and macOS accessibility APIs.
- **Between-Phase Teardown**: Implements rigorous host isolation checks using `scripts/teardown-ios-smoke.sh` to purge stray simulator processes, clean daemon state, and verify focus restoration [scripts/__tests__/apple-ci-impact.test.ts:33-60]().
- **Artifact Isolation**: Enforces separated `AGENT_DEVICE_STATE_DIR` and DerivedData paths between concurrent phase executions [scripts/__tests__/apple-ci-impact.test.ts:44-48]().

Sources: [scripts/__tests__/apple-ci-impact.test.ts:1-167]()

### 4. Bundle Size & PR Preview Workflows
- **Bundle Size Reporting**: The `size.yml` workflow measures base vs. PR distribution sizes, runs performance startup runs (`--startup-runs 7`), posts markdown summaries to PR comments via `pnpm size --post-comment`, and uploads detailed reports [.github/workflows/size.yml:28-122]().
- **PR Previews**: The `pr-preview.yml` workflow checks command reference doc coverage (`command-docs`) and deploys Rspress documentation previews using `rossjrw/pr-preview-action` [.github/workflows/pr-preview.yml:21-66]().

Sources: [.github/workflows/size.yml:28-122](), [.github/workflows/pr-preview.yml:21-66]()

---

## Nightly and Differential Pipelines

### Parser Fuzz Lane (`replays-nightly.yml`)
The nightly replay schedule hosts a parser fuzzing lane (`nightly-parser-fuzz`) that bombards parsers with hostile inputs [.github/workflows/replays-nightly.yml:45-116]().
- **Targets**: Fuzzes `parseArgs`, selector parsing, `.ad` script lexing, batch `--steps` payloads, and the Maestro compatibility parser [.github/workflows/replays-nightly.yml:29-36]().
- **Envelopes**: Writes run envelopes (`run-envelope.json`) conforming to `scripts/lib/lane-envelope.ts` for automated freshness monitoring [.github/workflows/replays-nightly.yml:86-97]().

Sources: [.github/workflows/replays-nightly.yml:1-116]()

### Conformance Differential Oracle (`conformance-differential.yml`)
Layer 3 of the Maestro conformance oracle runs differential scenarios across both real Maestro and `agent-device` on live devices [.github/workflows/conformance-differential.yml:1-173]().
- **Oracle Pinning**: Pins the installed Maestro CLI version strictly to `scripts/maestro-conformance/pinned-upstream.json` [.github/workflows/conformance-differential.yml:106-127]().
- **Trace Analysis**: Uses `--trace-root` to inspect `replay-timing.ndjson` and verify engine-side timing invariants and settle-loop budgets [.github/workflows/conformance-differential.yml:129-159]().

Sources: [.github/workflows/conformance-differential.yml:1-173]()

---

## Release Pipelines

### iOS Runner Release (`release-ios-runner.yml`)
Triggered upon publishing a GitHub Release or via workflow dispatch [.github/workflows/release-ios-runner.yml:1-21]().
1. **Metadata Resolution**: Extracts the release tag version from input parameters [.github/workflows/release-ios-runner.yml:45-54]().
2. **Build and Package**: Builds the XCUITest bundle using `sh ./scripts/build-xcuitest-apple.sh` and packages archives, checksums, and manifests via `sh ./scripts/package-ios-simulator-runner.sh` [.github/workflows/release-ios-runner.yml:55-74]().
3. **Asset Upload**: Uses GitHub CLI (`gh release upload`) to attach simulator runner assets directly to the stable release [.github/workflows/release-ios-runner.yml:75-85]().

Sources: [.github/workflows/release-ios-runner.yml:1-85]()

---

## Workflow Governance and Gate Engine

The repository validates CI workflow configurations and affected file routing through specialized model loaders in `scripts/gate/workflows.ts` and `scripts/check-affected/device-lanes.ts`.

**Gate Analysis and Lane Resolution**
```mermaid
graph TD
    subgraph "Workflow Definition Files"
        WF_FILES[".github/workflows/*.yml"]
        AC_FILES[".github/actions/**/*.yml"]
    end

    subgraph "Parser and Model Layer"
        LOAD_LANES["scripts/gate/workflows.ts (loadLanes)"]
        DECL_GATES["scripts/gate/workflows.ts (declaredGates)"]
        LOCAL_ACT["scripts/gate/workflows.ts (localActionFiles)"]
    end

    subgraph "Affected Selection Layer"
        DEV_LANES["scripts/check-affected/device-lanes.ts (selectChecks)"]
        LEAF_RES["scripts/check-affected/device-lanes.ts (deviceLaneLeaf)"]
    end

    WF_FILES --> LOAD_LANES
    AC_FILES --> LOCAL_ACT
    LOAD_LANES --> DECL_GATES
    DECL_GATES --> DEV_LANES
    DEV_LANES --> LEAF_RES
```
Sources: [scripts/gate/workflows.ts:1-181](), [scripts/check-affected/device-lanes.ts:1-100]()

### Key Functions and Modules
- `loadLanes`: Parses GitHub workflow YAML files, iterates over defined jobs, and traverses composite action references to construct a flat list of `Lane` objects [scripts/gate/workflows.ts:142-171]().
- `declaredGates`: Recursively parses composite steps (`run-gate` action invocations) to extract registered check IDs while detecting cyclic action references [scripts/gate/workflows.ts:60-95]().
- `deviceLaneLeaf`: Resolves modified file paths to specific hardware device families (`apple`, `android`, `linux`, `shared`, `fixture-app`) to optimize CI matrix selection [scripts/check-affected/device-lanes.ts:1-92]().

Sources: [scripts/gate/workflows.ts:60-171](), [scripts/check-affected/device-lanes.ts:1-92]()

---

# Page: Testing Strategy and Integration Tests

# Testing Strategy and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mutation-affected.yml](.github/workflows/mutation-affected.yml)
- [.github/workflows/mutation-weekly.yml](.github/workflows/mutation-weekly.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [apple/macos-helper/Package.swift](apple/macos-helper/Package.swift)
- [apple/macos-helper/Tests/AgentDeviceMacOSHelperTests/PackStub.swift](apple/macos-helper/Tests/AgentDeviceMacOSHelperTests/PackStub.swift)
- [apple/macos-helper/Tests/AgentDeviceMacOSInputTests/PackStub.swift](apple/macos-helper/Tests/AgentDeviceMacOSInputTests/PackStub.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AppScreenCaptureTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AppScreenCaptureTests.swift)
- [contracts/fixtures/screen-capture-metadata.json](contracts/fixtures/screen-capture-metadata.json)
- [docs/agents/cli-flags.md](docs/agents/cli-flags.md)
- [docs/agents/device-foldable.md](docs/agents/device-foldable.md)
- [docs/agents/gates.md](docs/agents/gates.md)
- [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md)
- [docs/agents/pull-requests.md](docs/agents/pull-requests.md)
- [docs/agents/review.md](docs/agents/review.md)
- [docs/agents/test-audit.md](docs/agents/test-audit.md)
- [docs/agents/test-authoring.md](docs/agents/test-authoring.md)
- [docs/agents/testing.md](docs/agents/testing.md)
- [docs/agents/triage-labels.md](docs/agents/triage-labels.md)
- [docs/evidence/ios-smoke-contracts-2026-10-17.md](docs/evidence/ios-smoke-contracts-2026-10-17.md)
- [examples/test-app/.gitignore](examples/test-app/.gitignore)
- [examples/test-app/README.md](examples/test-app/README.md)
- [examples/test-app/app/(tabs)/settings.tsx](examples/test-app/app/(tabs)/settings.tsx)
- [examples/test-app/app/_layout.tsx](examples/test-app/app/_layout.tsx)
- [examples/test-app/app/inert.tsx](examples/test-app/app/inert.tsx)
- [examples/test-app/app/perf-lab.tsx](examples/test-app/app/perf-lab.tsx)
- [examples/test-app/foldable/duo-pose-semantic.mjs](examples/test-app/foldable/duo-pose-semantic.mjs)
- [examples/test-app/src/screens/InertScreen.tsx](examples/test-app/src/screens/InertScreen.tsx)
- [examples/test-app/src/screens/PerfLabScreen.tsx](examples/test-app/src/screens/PerfLabScreen.tsx)
- [examples/test-app/src/screens/SettingsScreen.tsx](examples/test-app/src/screens/SettingsScreen.tsx)
- [packages/contracts/src/screen-capture-contract.test.ts](packages/contracts/src/screen-capture-contract.test.ts)
- [packages/contracts/src/screen-capture-contract.ts](packages/contracts/src/screen-capture-contract.ts)
- [packages/kernel/src/errors-code-policy.test.ts](packages/kernel/src/errors-code-policy.test.ts)
- [packages/kernel/src/errors-message.test.ts](packages/kernel/src/errors-message.test.ts)
- [packages/kernel/src/errors-metadata.test.ts](packages/kernel/src/errors-metadata.test.ts)
- [packages/platform-android/src/__tests__/alert.test.ts](packages/platform-android/src/__tests__/alert.test.ts)
- [packages/platform-android/src/alert.ts](packages/platform-android/src/alert.ts)
- [packages/test-kit/package.json](packages/test-kit/package.json)
- [packages/test-kit/src/index.ts](packages/test-kit/src/index.ts)
- [packages/test-kit/src/property-arbitraries.ts](packages/test-kit/src/property-arbitraries.ts)
- [packages/test-kit/tsconfig.json](packages/test-kit/tsconfig.json)
- [scripts/__tests__/fixtures/size-report-npm-pack.json](scripts/__tests__/fixtures/size-report-npm-pack.json)
- [scripts/__tests__/size-report-package.test.ts](scripts/__tests__/size-report-package.test.ts)
- [scripts/check-affected/checks.ts](scripts/check-affected/checks.ts)
- [scripts/check-affected/model.test.ts](scripts/check-affected/model.test.ts)
- [scripts/check-affected/model.ts](scripts/check-affected/model.ts)
- [scripts/check-affected/run.test.ts](scripts/check-affected/run.test.ts)
- [scripts/check-affected/run.ts](scripts/check-affected/run.ts)
- [scripts/coverage-changed/model.test.ts](scripts/coverage-changed/model.test.ts)
- [scripts/coverage-changed/model.ts](scripts/coverage-changed/model.ts)
- [scripts/coverage-changed/run.test.ts](scripts/coverage-changed/run.test.ts)
- [scripts/coverage-changed/run.ts](scripts/coverage-changed/run.ts)
- [scripts/fuzz/arbitraries.ts](scripts/fuzz/arbitraries.ts)
- [scripts/fuzz/envelope.ts](scripts/fuzz/envelope.ts)
- [scripts/lib/repo-git.test.ts](scripts/lib/repo-git.test.ts)
- [scripts/lib/repo-git.ts](scripts/lib/repo-git.ts)
- [scripts/lib/vitest-concurrency.ts](scripts/lib/vitest-concurrency.ts)
- [scripts/mutation/modules.ts](scripts/mutation/modules.ts)
- [scripts/mutation/ownership.test.ts](scripts/mutation/ownership.test.ts)
- [scripts/mutation/ownership.ts](scripts/mutation/ownership.ts)
- [scripts/mutation/run.ts](scripts/mutation/run.ts)
- [scripts/mutation/selection.test.ts](scripts/mutation/selection.test.ts)
- [scripts/mutation/test-scope.ts](scripts/mutation/test-scope.ts)
- [scripts/mutation/workflow.test.ts](scripts/mutation/workflow.test.ts)
- [scripts/size-report-package.mjs](scripts/size-report-package.mjs)
- [src/__tests__/daemon-registration-owner.fixtures.ts](src/__tests__/daemon-registration-owner.fixtures.ts)
- [src/__tests__/daemon-registration-owner.test.ts](src/__tests__/daemon-registration-owner.test.ts)
- [src/__tests__/hermetic-env-setup.test.ts](src/__tests__/hermetic-env-setup.test.ts)
- [src/__tests__/hermetic-env-setup.ts](src/__tests__/hermetic-env-setup.ts)
- [src/__tests__/test-utils/fake-adb.ts](src/__tests__/test-utils/fake-adb.ts)
- [src/commands/cli-grammar/flag-declaration-admission.test.ts](src/commands/cli-grammar/flag-declaration-admission.test.ts)
- [src/commands/replay/ad-script-round-trip.test.ts](src/commands/replay/ad-script-round-trip.test.ts)
- [src/commands/replay/replay-script.fixtures.ts](src/commands/replay/replay-script.fixtures.ts)
- [src/commands/schema/cli-help-workflows.test.ts](src/commands/schema/cli-help-workflows.test.ts)
- [src/commands/schema/cli-help-workflows.ts](src/commands/schema/cli-help-workflows.ts)
- [stryker.config.json](stryker.config.json)
- [test/integration/android-emulator-coverage-report.test.ts](test/integration/android-emulator-coverage-report.test.ts)
- [test/integration/android-emulator-e2e/coverage.ts](test/integration/android-emulator-e2e/coverage.ts)
- [test/integration/android-emulator-e2e/device-evidence.test.ts](test/integration/android-emulator-e2e/device-evidence.test.ts)
- [test/integration/android-emulator-e2e/device-evidence.ts](test/integration/android-emulator-e2e/device-evidence.ts)
- [test/integration/android-emulator-e2e/live-assertions.ts](test/integration/android-emulator-e2e/live-assertions.ts)
- [test/integration/android-emulator-e2e/live-automation-scenario.ts](test/integration/android-emulator-e2e/live-automation-scenario.ts)
- [test/integration/android-emulator-e2e/live-coverage-report.ts](test/integration/android-emulator-e2e/live-coverage-report.ts)
- [test/integration/android-emulator-e2e/live-harness.ts](test/integration/android-emulator-e2e/live-harness.ts)
- [test/integration/android-emulator-e2e/live-snapshot-compaction.ts](test/integration/android-emulator-e2e/live-snapshot-compaction.ts)
- [test/integration/command-coverage/declarations.ts](test/integration/command-coverage/declarations.ts)
- [test/integration/command-coverage/entries.ts](test/integration/command-coverage/entries.ts)
- [test/integration/command-coverage/evidence.ts](test/integration/command-coverage/evidence.ts)
- [test/integration/interaction-contract/daemon-harness.ts](test/integration/interaction-contract/daemon-harness.ts)
- [test/integration/ios-simulator-e2e-cleanup.test.ts](test/integration/ios-simulator-e2e-cleanup.test.ts)
- [test/integration/ios-simulator-e2e-deep-link-destination.test.ts](test/integration/ios-simulator-e2e-deep-link-destination.test.ts)
- [test/integration/ios-simulator-e2e-snapshot-acquisition.test.ts](test/integration/ios-simulator-e2e-snapshot-acquisition.test.ts)
- [test/integration/ios-simulator-e2e-step-retry-policy.test.ts](test/integration/ios-simulator-e2e-step-retry-policy.test.ts)
- [test/integration/ios-simulator-e2e-visibility-scroll.test.ts](test/integration/ios-simulator-e2e-visibility-scroll.test.ts)
- [test/integration/ios-simulator-e2e/README.md](test/integration/ios-simulator-e2e/README.md)
- [test/integration/ios-simulator-e2e/behavior-coverage.ts](test/integration/ios-simulator-e2e/behavior-coverage.ts)
- [test/integration/ios-simulator-e2e/live-assertions.ts](test/integration/ios-simulator-e2e/live-assertions.ts)
- [test/integration/ios-simulator-e2e/live-automation-scenario.ts](test/integration/ios-simulator-e2e/live-automation-scenario.ts)
- [test/integration/ios-simulator-e2e/live-deep-link-destination.ts](test/integration/ios-simulator-e2e/live-deep-link-destination.ts)
- [test/integration/ios-simulator-e2e/live-device-lifecycle.ts](test/integration/ios-simulator-e2e/live-device-lifecycle.ts)
- [test/integration/ios-simulator-e2e/live-harness.ts](test/integration/ios-simulator-e2e/live-harness.ts)
- [test/integration/ios-simulator-e2e/live-runner.ts](test/integration/ios-simulator-e2e/live-runner.ts)
- [test/integration/ios-simulator-e2e/live-snapshot-depth-frontier.ts](test/integration/ios-simulator-e2e/live-snapshot-depth-frontier.ts)
- [test/integration/ios-simulator-e2e/live-step-retry-policy.ts](test/integration/ios-simulator-e2e/live-step-retry-policy.ts)
- [test/integration/ios-simulator-e2e/live-webview-remote-content.ts](test/integration/ios-simulator-e2e/live-webview-remote-content.ts)
- [test/integration/ios-simulator-e2e/scenarios.ts](test/integration/ios-simulator-e2e/scenarios.ts)
- [test/integration/linux-e2e/coverage.ts](test/integration/linux-e2e/coverage.ts)
- [test/integration/live-device-e2e-failed-step-evidence.test.ts](test/integration/live-device-e2e-failed-step-evidence.test.ts)
- [test/integration/live-device-e2e-runtime.test.ts](test/integration/live-device-e2e-runtime.test.ts)
- [test/integration/live-device-e2e/assertions.ts](test/integration/live-device-e2e/assertions.ts)
- [test/integration/live-device-e2e/failed-step-evidence.ts](test/integration/live-device-e2e/failed-step-evidence.ts)
- [test/integration/live-device-e2e/runtime.ts](test/integration/live-device-e2e/runtime.ts)
- [test/integration/provider-scenarios/android-lifecycle.test.ts](test/integration/provider-scenarios/android-lifecycle.test.ts)
- [test/integration/provider-scenarios/android-world.ts](test/integration/provider-scenarios/android-world.ts)
- [test/integration/provider-scenarios/interaction-direct-selector-fallback.test.ts](test/integration/provider-scenarios/interaction-direct-selector-fallback.test.ts)
- [test/integration/provider-scenarios/interaction-verify.test.ts](test/integration/provider-scenarios/interaction-verify.test.ts)
- [test/integration/provider-scenarios/ios-record-trace.test.ts](test/integration/provider-scenarios/ios-record-trace.test.ts)
- [test/integration/provider-scenarios/scroll-movement-observation.test.ts](test/integration/provider-scenarios/scroll-movement-observation.test.ts)
- [test/integration/provider-scenarios/settle-observation.test.ts](test/integration/provider-scenarios/settle-observation.test.ts)
- [test/integration/provider-scenarios/stale-ref-warning.test.ts](test/integration/provider-scenarios/stale-ref-warning.test.ts)
- [test/integration/provider-scenarios/versioned-refs.test.ts](test/integration/provider-scenarios/versioned-refs.test.ts)
- [test/integration/replays/android/emulator/04-text-input-keyboard.ad](test/integration/replays/android/emulator/04-text-input-keyboard.ad)
- [test/integration/replays/ios/simulator/03-scroll-discovery.ad](test/integration/replays/ios/simulator/03-scroll-discovery.ad)
- [test/integration/replays/ios/simulator/04-text-input-keyboard.ad](test/integration/replays/ios/simulator/04-text-input-keyboard.ad)
- [test/integration/smoke-android-emulator-coverage.test.ts](test/integration/smoke-android-emulator-coverage.test.ts)
- [test/integration/smoke-linux-coverage.test.ts](test/integration/smoke-linux-coverage.test.ts)
- [test/integration/smoke-macos-coverage.test.ts](test/integration/smoke-macos-coverage.test.ts)
- [test/integration/smoke-tvos-platform-coverage.test.ts](test/integration/smoke-tvos-platform-coverage.test.ts)
- [test/integration/smoke-web-platform-coverage.test.ts](test/integration/smoke-web-platform-coverage.test.ts)
- [test/integration/support/coverage-classification.ts](test/integration/support/coverage-classification.ts)
- [test/integration/web-e2e/coverage.ts](test/integration/web-e2e/coverage.ts)
- [vitest.config.ts](vitest.config.ts)
- [vitest.mutation.config.ts](vitest.mutation.config.ts)
- [website/docs/docs/debugging-profiling.md](website/docs/docs/debugging-profiling.md)

</details>



The `agent-device` testing strategy employs a multi-layered verification approach combining Vitest unit and project isolation layouts, hermetic environment setup, intelligent affected-check routing, provider-backed integration scenarios, live-device E2E harnesses, command coverage declarations, and mutation testing. This ensures high reliability across CLI, daemon, platform runtimes, and cloud provider layers.

Sources: [AGENTS.md:1-30](), [docs/agents/testing.md:1-28]()

---

## Vitest Project Layout and Concurrency Control

The test suite is structured around a centralized Vitest configuration (`vitest.config.ts`) that divides the codebase into isolated projects, controlling worker counts, concurrency, and environment isolation [vitest.config.ts:88-120]().

```mermaid
graph TD
    subgraph "Vitest Execution Space"
        VC["vitest.config.ts"]
        GS["globalSetup: scripts/vitest-tmpdir-global-setup.ts"]
        RC["resolveVitestMaxWorkers()"]
        PROJ["Projects: unit-core, fuzz-worker, etc."]
    end

    subgraph "Code Entity Space"
        SF["src/__tests__/hermetic-env-setup.ts"]
        SS["src/__tests__/hermetic-signal-setup.ts"]
        PM["src/__tests__/process-memo-setup.ts"]
    end

    VC --> GS
    VC --> RC
    VC --> PROJ
    PROJ -->|Setup Files| SF
    PROJ -->|Setup Files| SS
    PROJ -->|Setup Files| PM
```

- **Global Setup**: Redirects `TMPDIR` to a single per-run directory for the entire invocation, cleaning it up upon completion [vitest.config.ts:90-93]().
- **Concurrency & Workers**: Worker counts scale dynamically via `resolveVitestMaxWorkers()` [vitest.config.ts:105](), while `maxConcurrency: 1` enforces device claim teardown invariants without sacrificing file-level parallelism [vitest.config.ts:108-110]().
- **Mutation & Fuzz Exclusions**: Specific subprocess tests and fuzz worker tests are partitioned to prevent test runner hangs and V8 coverage instrumentation clashes [vitest.config.ts:12-74]().

Sources: [vitest.config.ts:1-120]()

---

## Hermetic Environment and Test Isolation Setup

Every test suite execution initializes hermetic setup files declared in `vitest.config.ts` [vitest.config.ts:82-86]() to prevent state leakage across test cases:

1. **`hermetic-env-setup.ts`**: Clears worker-scoped device claims and environment overrides after every test case.
2. **`hermetic-signal-setup.ts`**: Captures and isolates signal handlers during test runs.
3. **`process-memo-setup.ts`**: Resets memoized process states to guarantee test determinism.

Test isolation is strictly maintained (`test.isolation = true`), and environment stubs are automatically un-stubbed post-test (`unstubEnvs: true`) [vitest.config.ts:76-78]().

Sources: [vitest.config.ts:76-87](), [src/__tests__/hermetic-env-setup.ts]()

---

## Affected-Check Routing (`pnpm check:affected`)

To optimize local feedback and agent validation cycles, `scripts/check-affected/model.ts` maps changed file paths to a minimal set of required gates with stable, machine-readable reasoning [scripts/check-affected/model.ts:1-21]().

```mermaid
graph TD
    subgraph "Selection Pipeline"
        CF["Changed Files"]
        SC["selectChecks() [scripts/check-affected/model.ts]"]
        CAT["CHECK_CATALOG [scripts/check-affected/checks.ts]"]
        PLAN["CheckPlan (failOpen, checks, reasons)"]
    end

    subgraph "Gate Categories"
        ST["Static Gates (format, lint, typecheck)"]
        VT["Vitest Related Graph (vitest-related)"]
        PT["Platform Integration (provider-integration)"]
    end

    CF --> SC
    SC --> CAT
    CAT --> PLAN
    PLAN --> ST
    PLAN --> VT
    PLAN --> PT
```

- **Canonical Check Universe (`ALL_CHECKS`)**: Declares all available gates, including static analysis, build gates, daemon wire compatibility, and device runners [scripts/check-affected/model.ts:32-98]().
- **Fail-Open Safeguard**: Unrecognized paths, root tooling modifications, or ambiguous changes automatically fail open to the full check set to prevent silent test omissions [scripts/check-affected/model.ts:16-20]().
- **Catalog Execution (`CHECK_CATALOG`)**: Links each `CheckId` to its executable script or Vitest related-graph resolver [scripts/check-affected/checks.ts:12-66]().

Sources: [scripts/check-affected/model.ts:1-128](), [scripts/check-affected/checks.ts:1-128]()

---

## Provider Scenario Harness and Scenarios

Integration scenarios (such as `test/integration/provider-scenarios/android-lifecycle.test.ts`) test complex command sequences using mock providers and simulated device worlds without requiring physical hardware.

```mermaid
graph TD
    subgraph "Provider Scenario Harness"
        TC["Vitest Test Case [android-lifecycle.test.ts]"]
        WPR["withProviderScenarioResource() [harness.ts]"]
        WD["Android Settings World [android-world.ts]"]
    end

    subgraph "Daemon & Client"
        CLI["AgentDeviceClient"]
        DM["Daemon Engine"]
        PROV["Android Provider / ADB Stubs"]
    end

    TC --> WPR
    WPR --> WD
    WD --> CLI
    CLI --> DM
    DM --> PROV
```

- **Harness Lifecycles**: `withProviderScenarioResource()` initializes isolated daemon instances and world states for tests like Android app lifecycle control, text injection, and touch gesture synthesis [test/integration/provider-scenarios/android-lifecycle.test.ts:40-52]().
- **Contract Verification**: Asserts UI tree hierarchies, touch pointer counts, and native IME text inputs against expected telemetry outputs [test/integration/provider-scenarios/android-lifecycle.test.ts:102-191]().

Sources: [test/integration/provider-scenarios/android-lifecycle.test.ts:1-191]()

---

## Live-Device E2E Harnesses

For physical hardware and high-fidelity emulator/simulator validation, dedicated E2E harnesses execute live workflows:

- **iOS Simulator E2E (`test/integration/ios-simulator-e2e/`)**: Exercises `live-runner.ts`, `live-automation-scenario.ts`, and `live-snapshot-depth-frontier.ts` to verify XCTest runner integration, AX tree inspection, and system modal handling [test/integration/ios-simulator-e2e/live-harness.ts]().
- **Android Emulator E2E (`test/integration/android-emulator-e2e/`)**: Drives ADB transport, UI hierarchy parsing, and snapshot generation against running emulators [test/integration/android-emulator-e2e/live-harness.ts]().

Sources: [test/integration/ios-simulator-e2e/live-harness.ts](), [test/integration/android-emulator-e2e/live-harness.ts]()

---

## Command Coverage Declarations & Exhaustiveness

To guarantee that every public command in the command registry is tested, `test/integration/command-coverage/declarations.ts` mandates explicit coverage declarations across all target platforms [test/integration/command-coverage/declarations.ts:38-55]().

- **Exhaustive Typing**: `satisfies Record<PublicCommand, CommandCoverageDeclaration>` enforces compile-time exhaustiveness. Adding a command to `PUBLIC_COMMANDS` without a corresponding declaration row causes a TypeScript type error [test/integration/command-coverage/declarations.ts:51-54]().
- **Gap Management**: Unimplemented commands must be explicitly categorized as either `known-gap` (linked to a tracking issue) or `accepted-gap` (with an explanatory rationale) [test/integration/command-coverage/declarations.ts:46-50]().

Sources: [test/integration/command-coverage/declarations.ts:1-1514]()

---

## Mutation Testing and Stryker Sandboxes

Mutation testing (`vitest.mutation.config.ts`) evaluates test suite robustness by injecting artificial code mutations (bugs) into source files and verifying that tests catch them.

- **Exclusions**: Subprocess-heavy tests and fuzz worker corpus replays are excluded from mutation runs to prevent timeout noise and worker instability [vitest.config.ts:10-21]().
- **Sandbox Alignment**: Shares setup files (`SETUP_FILES`) with the main Vitest configuration to ensure consistent environment injection inside Stryker mutation sandboxes [vitest.config.ts:80-87]().

Sources: [vitest.config.ts:10-87](), [vitest.mutation.config.ts]()

---

## Test-Kit and Fixture App (`examples/test-app`)

The `examples/test-app` is a minimal Expo Router React Native application that serves as the deterministic test oracle and primary target for integration tests and Maestro compatibility flows [examples/test-app/README.md:1-24]().

- **Test Coverage Areas**: Covers app open/close, visible text verification, interactive snapshot discovery, `press`, `fill`, `type`, long list scrolling, modal flows, and accessibility tree assertions [examples/test-app/README.md:32-55]().
- **Build Caching**: Uses Expo build disk caching locally and GitHub Actions artifacts (`fingerprint.<hash>.<platform>`) in CI to cache compiled native binaries, allowing fast JavaScript-only repack flows during test execution [examples/test-app/README.md:65-88]().

Sources: [examples/test-app/README.md:1-131](), [packages/test-kit/src/index.ts]()

---

# Page: Architecture Decision Records (ADRs)

# Architecture Decision Records (ADRs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apple/runner/AgentDeviceRunner/AgentDeviceRunner.xcodeproj/project.pbxproj](apple/runner/AgentDeviceRunner/AgentDeviceRunner.xcodeproj/project.pbxproj)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunner/Info.plist](apple/runner/AgentDeviceRunner/AgentDeviceRunner/Info.plist)
- [docs/adr/0001-provider-first-integration-scenarios.md](docs/adr/0001-provider-first-integration-scenarios.md)
- [docs/adr/0002-persistent-platform-helper-sessions.md](docs/adr/0002-persistent-platform-helper-sessions.md)
- [docs/adr/0003-daemon-command-registry.md](docs/adr/0003-daemon-command-registry.md)
- [docs/adr/0005-ios-runner-interaction-lifecycle.md](docs/adr/0005-ios-runner-interaction-lifecycle.md)
- [docs/adr/0006-daemon-rpc-protocol-version.md](docs/adr/0006-daemon-rpc-protocol-version.md)
- [docs/adr/0007-remote-device-leases.md](docs/adr/0007-remote-device-leases.md)
- [docs/adr/0008-command-descriptor-registry.md](docs/adr/0008-command-descriptor-registry.md)
- [docs/adr/0009-apple-platform-consolidation.md](docs/adr/0009-apple-platform-consolidation.md)
- [docs/adr/0010-error-system.md](docs/adr/0010-error-system.md)
- [docs/adr/0011-interaction-guarantee-contract.md](docs/adr/0011-interaction-guarantee-contract.md)
- [docs/adr/0012-interactive-replay.md](docs/adr/0012-interactive-replay.md)
- [docs/adr/0014-session-ref-frame-lifetime.md](docs/adr/0014-session-ref-frame-lifetime.md)
- [docs/adr/0016-active-session-script-publication.md](docs/adr/0016-active-session-script-publication.md)
- [docs/adr/0017-parameterized-recorded-inputs.md](docs/adr/0017-parameterized-recorded-inputs.md)
- [docs/adr/0018-unified-event-journal.md](docs/adr/0018-unified-event-journal.md)
- [docs/adr/0019-request-bound-platform-runtime.md](docs/adr/0019-request-bound-platform-runtime.md)
- [docs/adr/0020-composable-recorded-fragments.md](docs/adr/0020-composable-recorded-fragments.md)
- [docs/adr/0021-simlock-leased-devices.md](docs/adr/0021-simlock-leased-devices.md)
- [docs/adr/0022-daemon-platform-runtime-coupling.md](docs/adr/0022-daemon-platform-runtime-coupling.md)
- [docs/adr/0023-end-state-hop-trace.md](docs/adr/0023-end-state-hop-trace.md)
- [docs/adr/0024-screen-recording-provable-signal.md](docs/adr/0024-screen-recording-provable-signal.md)
- [docs/adr/0025-foldable-apple-panels.md](docs/adr/0025-foldable-apple-panels.md)
- [docs/adr/0026-scroll-clip-authority.md](docs/adr/0026-scroll-clip-authority.md)
- [docs/adr/0027-descriptor-root-vs-eager-closure-budget.md](docs/adr/0027-descriptor-root-vs-eager-closure-budget.md)
- [docs/adr/0028-capability-family-cell-vocabulary.md](docs/adr/0028-capability-family-cell-vocabulary.md)
- [docs/adr/0029-daemon-policy.md](docs/adr/0029-daemon-policy.md)
- [docs/adr/0030-process-lock-exclusion.md](docs/adr/0030-process-lock-exclusion.md)
- [docs/adr/0031-macos-native-app-backend.md](docs/adr/0031-macos-native-app-backend.md)
- [docs/adr/0032-layering-graph-engine.md](docs/adr/0032-layering-graph-engine.md)
- [docs/adr/0033-collocation-decision-table.md](docs/adr/0033-collocation-decision-table.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/agents/device-verification.md](docs/agents/device-verification.md)
- [docs/dependency-graph-findings.md](docs/dependency-graph-findings.md)
- [packages/command-registry/src/batch-policy.ts](packages/command-registry/src/batch-policy.ts)
- [packages/command-registry/src/command-result.ts](packages/command-registry/src/command-result.ts)
- [packages/command-registry/src/owner-files.ts](packages/command-registry/src/owner-files.ts)
- [packages/command-registry/src/registry.ts](packages/command-registry/src/registry.ts)
- [test/integration/provider-scenarios/active-session-script-publication.test.ts](test/integration/provider-scenarios/active-session-script-publication.test.ts)

</details>



This page summarizes the core architectural decisions that govern the `agent-device` codebase, located under `docs/adr/`. These decisions ensure consistency across the daemon, CLI, client SDK, and multiple platform implementations (iOS, Android, Linux, Web, macOS, and foldables).

---

## 1. Provider-First Integration (ADR 0001)

The system prioritizes integration testing through a "Provider-First" approach. Instead of mocking individual internal functions, tests exercise the system by providing a mock `PlatformProvider`. This ensures that the HTTP contract, request routing, and session lifecycle are validated against real-world scenarios.

*   **Implementation**: Scenarios are defined in `src/daemon/__tests__/scenarios/` and use a transcript-based validation [docs/adr/README.md:5-5]().
*   **Data Flow**: `DaemonRequest` → `RequestRouter` → `PlatformProvider` (Mocked) → `Transcript`.

Sources: [docs/adr/README.md:5-5](), [docs/adr/0001-provider-first-integration-scenarios.md:1-5]()

---

## 2. Persistent Platform Helper Sessions (ADR 0002)

To minimize latency, platform helpers (like the iOS XCUITest runner or Android snapshot APK) are kept alive across multiple commands within a session.

*   **Key Class**: `RunnerSession` manages the lifecycle of the background test runner process [docs/adr/README.md:9-9]().
*   **Behavior**: The daemon checks if a helper is already "warm" before attempting a cold boot [docs/adr/README.md:9-9]().

Sources: [docs/adr/README.md:9-9](), [docs/adr/0002-persistent-platform-helper-sessions.md:1-5]()

---

## 3. Daemon Command Registry (ADR 0003)

ADR 0003 redirects to ADR 0008 for the daemon facet, predicates, and request-policy traits [docs/adr/README.md:7-7](). The daemon uses a centralized command registry to define how commands are routed and what policies apply.

Sources: [docs/adr/README.md:7-7](), [docs/adr/0003-daemon-command-registry.md:1-2]()

---

## 4. iOS Snapshot Backend Strategy (ADR 0004)

iOS snapshots use a multi-tiered fallback strategy to ensure reliability even when the accessibility (AX) server is slow or unresponsive [docs/adr/README.md:8-8]().

| Tier | Method | Implementation |
| :--- | :--- | :--- |
| 1 | Recursive Tree | Standard XCUITest `element.snapshot()` |
| 2 | Query Sweep | Iterative attribute collection for missing nodes |
| 3 | Private AX | Direct `AXUIElement` access via helper |

Sources: [docs/adr/README.md:8-8](), [docs/adr/0004-ios-snapshot-backend-strategy.md:1-5]()

---

## 5. iOS Runner Interaction Lifecycle (ADR 0005)

This ADR established the "Coordinate-First" activation model for iOS [docs/adr/README.md:9-9](). Instead of calling `XCUIElement.tap()`, which can fail if the element disappears during navigation, the runner resolves the element's frame and performs a coordinate-based tap at the center point.

*   **Preflight**: A short `uptime` probe is sent to the runner before commands to ensure it hasn't crashed [docs/adr/0005-ios-runner-interaction-lifecycle.md:45-48]().
*   **Optimization**: Preflights are skipped for "hot" interaction loops if a successful mutation occurred within the last 5 seconds [docs/adr/0005-ios-runner-interaction-lifecycle.md:50-61]().

Sources: [docs/adr/README.md:9-9](), [docs/adr/0005-ios-runner-interaction-lifecycle.md:40-65]()

---

## 6. Daemon RPC Protocol Version (ADR 0006)

The daemon communicates with clients via a versioned JSON-RPC protocol over HTTP. This ensures that remote daemon HTTP/JSON-RPC compatibility is preserved across CLI and server upgrades [docs/adr/README.md:10-10]().

Sources: [docs/adr/README.md:10-10](), [docs/adr/0006-daemon-rpc-protocol-version.md:1-5]()

---

## 7. Remote Device Leases (ADR 0007)

To support multi-tenant environments, the daemon implements a `LeaseRegistry` [docs/adr/README.md:11-11](). Devices must be allocated a lease before a session can be opened to enforce tenancy and provider-owned device isolation [docs/adr/README.md:11-11]().

Sources: [docs/adr/README.md:11-11](), [docs/adr/0007-remote-device-leases.md:1-5]()

---

## 8. Command Descriptor Registry (ADR 0008)

This ADR addresses command metadata consistency by consolidating declarations into a single source of truth (`packages/command-registry/src/registry.ts`) [docs/adr/README.md:12-12](), [packages/command-registry/src/registry.ts:1-29]().

### Command Metadata Derivation Bridge
```mermaid
graph TD
    Registry["\"packages/command-registry/src/registry.ts\""] -->|deriveDaemonCommandDescriptors| DCR["\"packages/daemon/src/core/daemon-command-registry.ts\""]
    Registry -->|deriveStructuredBatchCommandNames| BATCH["\"packages/command-registry/src/batch-policy.ts\""]
    Registry -->|readDeclaredPlatformExecution| EXEC["\"packages/command-registry/src/platform-execution-entry.ts\""]

    subgraph "Code Entity Space"
        Registry
        DCR
        BATCH
        EXEC
    end
```

Sources: [docs/adr/README.md:12-12](), [packages/command-registry/src/registry.ts:1-40](), [docs/adr/0008-command-descriptor-registry.md:23-32]()

---

## 9. Apple Platform Consolidation (ADR 0009)

This decision consolidated `ios` and `macos` platforms into a unified `apple` platform engine, utilizing an `AppleOS` discriminant (`ios | ipados | tvos | watchos | visionos | macos`) [docs/adr/0009-apple-platform-consolidation.md:52-55]().

### Apple Platform Hierarchy
```mermaid
graph TD
    subgraph "Apple Platform Engine"
        Core["\"packages/platform-apple/src/core\""]
        OS_iOS["\"packages/platform-apple/src/os/ios\""]
        OS_macOS["\"packages/platform-apple/src/os/macos\""]
        OS_tvOS["\"packages/platform-apple/src/os/tvos\""]
    end

    Core --> OS_iOS
    Core --> OS_macOS
    Core --> OS_tvOS
```

Sources: [docs/adr/0009-apple-platform-consolidation.md:50-60](), [docs/adr/README.md:13-13]()

---

## 10. Error System Conventions (ADR 0010)

Defines standard error codes, helpful context messages, `normalizeError`, and typed error signals across daemon and client responses [docs/adr/README.md:14-14]().

Sources: [docs/adr/README.md:14-14](), [docs/adr/0010-error-system.md:1-5]()

---

## 11. Interaction Guarantee Contract (ADR 0011)

Establishes the path × guarantee matrix (`packages/contracts/src/interaction-guarantees.ts`), enforcing completeness across dispatches like `runtime-selector`, `native-ref`, and `coordinate` taps [docs/adr/0011-interaction-guarantee-contract.md:71-75]().

Sources: [docs/adr/README.md:15-15](), [docs/adr/0011-interaction-guarantee-contract.md:1-15]()

---

## 12. Interactive Replay & Repair (ADR 0012)

Replaces silent `--update` rewriting with bounded ranked suggestions inside divergence reports [docs/adr/0012-interactive-replay.md:24-28](). Introduces target identity verification (`target-v1`), structured `REPLAY_DIVERGENCE` errors, and agent-supervised transaction repair (`replay --save-script`) [docs/adr/0012-interactive-replay.md:41-86]().

Sources: [docs/adr/README.md:16-16](), [docs/adr/0012-interactive-replay.md:18-86]()

---

## 13. Unified Gesture Plans (ADR 0013)

Defines contact topology, multi-touch geometry, native pointer injection, and two-finger pan mechanics under a unified gesture API routing system [docs/adr/README.md:17-17]().

Sources: [docs/adr/README.md:17-17](), [docs/adr/0013-unified-gesture-plans.md:1-5]()

---

## 14. Session Ref-Frame Lifetime (ADR 0014)

Separates operational observations (`session.snapshot`) from the authorized mutation ref frame (`refsGeneration`), establishing explicit ref-frame expiration at the side-effect seam [docs/adr/0014-session-ref-frame-lifetime.md:21-39]().

Sources: [docs/adr/README.md:18-18](), [docs/adr/0014-session-ref-frame-lifetime.md:15-50]()

---

## 15. Direct Maestro Compatibility Engine (ADR 0015)

Parses and executes Maestro YAML flows directly within `packages/maestro`, maintaining conformance gates and gesture integration [docs/adr/README.md:19-19]().

Sources: [docs/adr/README.md:19-19](), [docs/adr/0015-direct-maestro-engine.md:1-5]()

---

## 16. Request-Bound Platform Runtime (ADR 0019)

Decouples daemon device-execution code from concrete platform dependencies, utilizing request-bound runtime facts, `RequestExecutionScope.bindDevice()`, and private `@agent-device/platform-*` packages [docs/adr/0019-request-bound-platform-runtime.md:39-55]().

Sources: [docs/adr/README.md:23-23](), [docs/adr/0019-request-bound-platform-runtime.md:37-70]()

---

## 17. Foldable Apple Panels (ADR 0025)

Establishes CoreDevice display info as the sole screen authority for multi-panel Apple devices (such as iPhone Duo), distinguishing outer and inner panels, preventing black-panel default captures, and governing hinge pose control [docs/adr/0025-foldable-apple-panels.md:10-18]().

Sources: [docs/adr/README.md:29-29](), [docs/adr/0025-foldable-apple-panels.md:19-36]()

---

## 18. Scroll Clip Authority (ADR 0026)

Governs iOS scroll indicators and visible bands using parent-edge ownership instead of ancestor traversal, and defines permitted node removal from interactive snapshots [docs/adr/README.md:30-30]().

Sources: [docs/adr/README.md:30-30](), [docs/adr/0026-scroll-clip-authority.md:1-5]()

---

## 19. Layering Graph Engine (ADR 0032)

Replaces custom layering checks with graph rules and dependency-cruiser boundaries to enforce package isolation and prevent architectural regressions [docs/adr/README.md:36-36]().

Sources: [docs/adr/README.md:36-36](), [docs/adr/0032-layering-graph-engine.md:1-5]()

---

## 20. Provider Plugin Registry (ADR 0034)

Defines the `agent-device/plugins` contract for provider plugins, managing plugin manifests, credential fingerprinting, duplicate provider IDs, and daemon inventory integration via `daemon status` [docs/adr/README.md:38-38]().

Sources: [docs/adr/README.md:38-38](), [docs/adr/0034-provider-plugin-registry.md:1-5]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTEXT.md](CONTEXT.md)
- [README.md](README.md)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+AXSnapshotFallback.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+AXSnapshotFallback.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandDispatch.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandDispatch.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandExecution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandExecution.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandJournal.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandJournal.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Environment.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Environment.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Lifecycle.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Lifecycle.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Models.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Models.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+PrivateAXPresentation.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+PrivateAXPresentation.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Snapshot.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Snapshot.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotCapturePlan.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotCapturePlan.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Transport.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Transport.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertDispatchTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertDispatchTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+CommandDispatchTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+CommandDispatchTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+LifecycleCacheTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+LifecycleCacheTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+LifecycleTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+LifecycleTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+ModelsTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+ModelsTests.swift)
- [contracts/fixtures/alert-command-traits.json](contracts/fixtures/alert-command-traits.json)
- [contracts/fixtures/dispatch-disclosure.json](contracts/fixtures/dispatch-disclosure.json)
- [docs/adr/0001-provider-first-integration-scenarios.md](docs/adr/0001-provider-first-integration-scenarios.md)
- [docs/adr/0002-persistent-platform-helper-sessions.md](docs/adr/0002-persistent-platform-helper-sessions.md)
- [docs/adr/0003-daemon-command-registry.md](docs/adr/0003-daemon-command-registry.md)
- [docs/adr/0004-ios-snapshot-backend-strategy.md](docs/adr/0004-ios-snapshot-backend-strategy.md)
- [docs/adr/0005-ios-runner-interaction-lifecycle.md](docs/adr/0005-ios-runner-interaction-lifecycle.md)
- [docs/adr/0006-daemon-rpc-protocol-version.md](docs/adr/0006-daemon-rpc-protocol-version.md)
- [docs/adr/0007-remote-device-leases.md](docs/adr/0007-remote-device-leases.md)
- [docs/adr/0008-command-descriptor-registry.md](docs/adr/0008-command-descriptor-registry.md)
- [docs/adr/0009-apple-platform-consolidation.md](docs/adr/0009-apple-platform-consolidation.md)
- [docs/adr/0010-error-system.md](docs/adr/0010-error-system.md)
- [docs/adr/0011-interaction-guarantee-contract.md](docs/adr/0011-interaction-guarantee-contract.md)
- [docs/adr/0014-session-ref-frame-lifetime.md](docs/adr/0014-session-ref-frame-lifetime.md)
- [docs/adr/0019-request-bound-platform-runtime.md](docs/adr/0019-request-bound-platform-runtime.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/dependency-graph-findings.md](docs/dependency-graph-findings.md)
- [packages/command-registry/src/batch-policy.ts](packages/command-registry/src/batch-policy.ts)
- [packages/command-registry/src/command-result.ts](packages/command-registry/src/command-result.ts)
- [packages/command-registry/src/owner-files.ts](packages/command-registry/src/owner-files.ts)
- [packages/command-registry/src/registry.ts](packages/command-registry/src/registry.ts)
- [packages/platform-apple/src/runner/__tests__/index-dispatch-disclosure.test.ts](packages/platform-apple/src/runner/__tests__/index-dispatch-disclosure.test.ts)
- [packages/platform-apple/src/runner/runner-contract.ts](packages/platform-apple/src/runner/runner-contract.ts)
- [skills/agent-device/SKILL.md](skills/agent-device/SKILL.md)
- [src/cli.ts](src/cli.ts)
- [src/daemon.ts](src/daemon.ts)
- [website/docs/docs/commands.md](website/docs/docs/commands.md)
- [website/docs/docs/introduction.md](website/docs/docs/introduction.md)

</details>



This page provides definitions for core domain terms, technical jargon, and architectural concepts used within the `agent-device` codebase. It serves as a reference for onboarding engineers to understand how natural language requirements and system architecture map to specific code entities, referencing `CONTEXT.md` and architectural decision records (ADRs).

Sources: `CONTEXT.md:1-50`, `docs/adr/README.md:1-40`

## Core Concepts and Domain Vocabulary

### Platform Family & Leaf
*   **Platform Family**: An internal ownership group of related automation platforms: `apple`, `android`, `harmonyos`, `vega`, `linux`, and `web` [CONTEXT.md:9-11]().
*   **Platform Leaf**: A concrete OS and device shape within a platform family, classified independently (e.g., iOS simulator, physical iOS, tvOS, or macOS) [CONTEXT.md:14-16]().
*   **Platform Module**: A private package owning one platform family's device mechanics, metadata, and runtime bindings [CONTEXT.md:17-19]().

Sources: `CONTEXT.md:9-19`, `docs/adr/0019-request-bound-platform-runtime.md:38-42`

### Session & Device Claim
*   **Session**: Daemon-owned state for one selected target and its open app or surface [CONTEXT.md:55-56](). Managed by the session store [website/docs/docs/commands.md:81-82]().
*   **Device Claim**: Host-global exclusive ownership of one local device by an open session or a sessionless mutating command [CONTEXT.md:71-73]().
*   **Device Lease**: Logical remote ownership of a selected device for a tenant, run, or client [CONTEXT.md:61-63]().
*   **Runner Lease**: A mutual-exclusion guard for a platform helper process, distinct from remote client ownership [CONTEXT.md:67-69]().

Sources: `CONTEXT.md:55-70`, `website/docs/docs/commands.md:81-90`

### Interactor, Dispatch, and Guarantor
*   **Interactor**: The legacy monolithic interface between dispatch and platform behavior, kept only for unmigrated commands [CONTEXT.md:114-117]().
*   **Command Surface**: The catalog of public command identity, exposure, adapter policy, and metadata across entrypoints [CONTEXT.md:87-89]().
*   **Interaction Dispatch Path**: One route an interaction command takes from a resolved target to device execution [CONTEXT.md:119-121]().

Sources: `CONTEXT.md:114-121`, `docs/adr/0011-interaction-guarantee-contract.md:1-20`

### Snapshot and @ref
*   **Snapshot**: A structured representation of the current UI hierarchy, acquired through backend accessibility trees [docs/adr/0004-ios-snapshot-backend-strategy.md:31-37]().
*   **@ref**: Short for "Reference". Assigned stable identifiers like `@e1`, `@e2` to UI elements during a snapshot capture [README.md:59-60]().
*   **Ref Frame**: The session's authorization namespace for mutating `@ref` targets (frozen observation epoch and issuance scope) [CONTEXT.md:146-148]().

Sources: `README.md:58-78`, `docs/adr/0004-ios-snapshot-backend-strategy.md:31-40`, `docs/adr/0014-session-ref-frame-lifetime.md:1-20`

---

## Technical Mapping: Natural Language to Code

### Diagram 1: CLI Request Pipeline
This diagram illustrates the path from user CLI invocation to command routing and daemon transport execution.

```mermaid
graph TD
  User["User-Input-CLI"] --> runCli["runCli [src/cli.ts:135-144]"]
  runCli --> parseCliInputOrExit["parseCliInputOrExit [src/cli.ts:166-171]"]
  parseCliInputOrExit --> sendToDaemon["sendToDaemon [src/cli.ts:60-65]"]
  sendToDaemon --> createDaemonHttpServer["createDaemonHttpServer [src/daemon.ts:32-44]"]
```

Sources: `src/cli.ts:135-171`, `src/daemon.ts:32-44`, `docs/adr/0008-command-descriptor-registry.md:1-20`

### Diagram 2: iOS Automation Architecture
This diagram connects the daemon client transport to the iOS XCTest runner bundle.

```mermaid
graph LR
  subgraph "Node.js Daemon"
    RunnerClient["RunnerClient [src/platforms/ios/runner-client.ts]"]
    RunnerSession["RunnerSession [src/platforms/ios/runner-client.ts]"]
  end
  subgraph "iOS Simulator Device"
    AgentDeviceRunner["AgentDeviceRunner-XCTest-Bundle"]
    RunnerTests["RunnerTestsCommandExecution [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandExecution.swift:6-10]"]
  end
  RunnerClient --> AgentDeviceRunner
  RunnerSession --> AgentDeviceRunner
  AgentDeviceRunner --> RunnerTests
```

Sources: `apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+CommandExecution.swift:6-25`, `apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests.swift:1-40`, `docs/adr/0005-ios-runner-interaction-lifecycle.md:1-15`

---

## Abbreviations and Jargon

| Term | Full Name | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **AX** | Accessibility | The underlying platform API (iOS AX, Android UIAutomator) used to inspect the UI. | `apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Snapshot.swift:5-15` |
| **MCP** | Model Context Protocol | A protocol by Anthropic that allows AI agents to use `agent-device` as a tool. | `README.md:82-95` |
| **UDID** | Unique Device Identifier | The specific hardware or simulator ID used by Apple platforms. | `website/docs/docs/commands.md:80-83` |
| **ADB** | Android Debug Bridge | The command-line tool used to communicate with Android devices. | `README.md:20-25` |
| **CDP** | Chrome DevTools Protocol | Used for web automation and React Native debugging. | `src/cli.ts:36-38` |
| **NDJSON** | Newline Delimited JSON | The format used for streaming progress and logs from the daemon to the CLI. | `src/daemon.ts:33-45` |

Sources: `README.md:20-95`, `src/cli.ts:35-40`, `src/daemon.ts:30-48`, `apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Snapshot.swift:5-20`, `website/docs/docs/commands.md:80-85`

---

## Command Surface & Runtime Vocabulary

*   **Command Descriptor Registry**: The single source of truth for command declarations, timeouts, batch policies, and surface projections [docs/adr/0008-command-descriptor-registry.md:1-20].
*   **Request-Bound Platform Runtime**: The design pattern ensuring all device actions bind a proven platform runtime with validated fact cells [docs/adr/0019-request-bound-platform-runtime.md:37-55].
*   **Gesture Plan**: Typed, platform-neutral normalization of contact topology and multi-touch geometry into bounded pointer trajectories [docs/adr/0013-unified-gesture-plans.md:1-20].

Sources: `docs/adr/0008-command-descriptor-registry.md:1-20`, `docs/adr/0019-request-bound-platform-runtime.md:37-55`, `docs/adr/0013-unified-gesture-plans.md:1-20`