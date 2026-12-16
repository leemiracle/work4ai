<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · page 10 Glossary · fetched 2026-12-14 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [SECURITY.md](SECURITY.md)
- [docs/MiniMax_Code_Technical_Report_ZH.pdf](docs/MiniMax_Code_Technical_Report_ZH.pdf)
- [docs/installation.md](docs/installation.md)
- [docs/open-source-status.md](docs/open-source-status.md)
- [docs/release-audit.md](docs/release-audit.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/telemetry.md](docs/telemetry.md)
- [docs/tui-capabilities.md](docs/tui-capabilities.md)
- [docs/verification.md](docs/verification.md)
- [package.json](package.json)
- [packages/agent-runtime/package.json](packages/agent-runtime/package.json)
- [packages/local-runtime-v2/package.json](packages/local-runtime-v2/package.json)
- [packages/tui/package.json](packages/tui/package.json)
- [packages/tui/src/tui/app.ts](packages/tui/src/tui/app.ts)
- [packages/tui/test/unit/tui-app.test.ts](packages/tui/test/unit/tui-app.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [release/public-source.json](release/public-source.json)
- [scripts/source-inventory.mjs](scripts/source-inventory.mjs)
- [test/vitest-suites.json](test/vitest-suites.json)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions and explanations of key terms, architectural concepts, and domain-specific vocabulary used across the `minimax-code` (`mcode`) codebase. Each entry details the core implementation context, data flows, and cites primary code entities and files to assist developers navigating the monorepo. This is a LEAF page with no child pages.

---

## mcode

**Definition:**  
The primary project codename and command-line entry point for the MiniMax coding agent. It encapsulates a multi-package monorepo shipping an interactive terminal UI (TUI), headless automation runners, software development kits, and plugin systems [README.md:1-40](), [package.json:1-15]().

**Implementation Insight:**  
- The core binaries and entry points are bundled in `@minimax-ai/code` and resolved via workspace packages under `@mavis/*` [packages/tui/package.json:1-45]().
- Monorepo packages are segregated into pure agent logic (`agent-core`), runtime hosts (`local-runtime-v2`), protocol definitions (`protocol`), and client interfaces (`tui`, `code-sdk`) [package.json:1-36]().

**Key files:**  
- `packages/agent-core`: Pure TypeScript agent evaluation logic [packages/agent-core/src/index.ts:1-34]()
- `packages/local-runtime-v2`: Modern session management and turn execution service [test/vitest-suites.json:8-10]()
- `packages/tui`: Terminal user interface client and application shell [packages/tui/package.json:1-61]()

Sources: [README.md:1-40](), [packages/agent-core/src/index.ts:1-34](), [packages/tui/package.json:1-61]()

---

## ACP (Agent Client Protocol)

**Definition:**  
An adapter protocol enabling external clients, IDEs, and editors to drive the MiniMax agent execution environment remotely via structured RPC communication.

**Context and Usage:**  
- Implemented via `@agentclientprotocol/sdk` bindings inside the TUI and headless packages [packages/tui/package.json:23]().
- Maps editor tool requests and session coordination messages directly onto canonical runtime events.

Sources: [docs/tui-capabilities.md:82-90](), [packages/tui/package.json:23-25]()

---

## TUI (Terminal User Interface)

**Definition:**  
The primary interactive terminal application interface (`mcode`), providing split-pane rendering, differential screen updates, chat management, model pickers, and interactive permission prompts [docs/tui-capabilities.md:1-35]().

**Implementation:**  
- Hosted entirely inside `packages/tui` [packages/tui/package.json:1-61]() using custom reactive terminal engines, virtual screens, and chat controllers.

Sources: [docs/tui-capabilities.md:1-35](), [packages/tui/package.json:1-61]()

---

## Headless

**Definition:**  
An automated, non-interactive execution mode (`mcode exec`) designed for CI pipelines, shell scripting, code review automation, and structured output formatting without screen rendering.

**Details:**  
- Runs turn execution loops directly through the runtime coordinator while bypassing terminal view allocation and rendering buffers.

Sources: [test/vitest-suites.json:82-90](), [docs/tui-capabilities.md:31-32]()

---

## PTC (Programmatic Tool Calling)

**Definition:**  
A default-on tool optimization strategy where the agent writes and executes sandboxed JavaScript code inside an embedded QuickJS WebAssembly worker (`run_code`) to batch multiple file and search queries into a single evaluation step.

**Implementation:**  
- Orchestrated via `ptc-tool-executor.ts` and tool binding modules [packages/agent-core/src/pi-turn-runner/ptc-tool-executor.ts:1-30](), [packages/agent-core/src/tools/ptc.ts:1-25]().

Sources: [packages/agent-core/src/pi-turn-runner/ptc-tool-executor.ts:1-30](), [packages/agent-core/src/tools/ptc.ts:1-25]()

---

## Pi Turn Runner

**Definition:**  
The central agent execution engine responsible for orchestrating a single LLM "turn," managing history cursors, tool dispatching, retry backoffs, and stream completion handlers [packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts:1-50]().

**Implementation Details:**  
- Encapsulated within the `PiTurnRunner` class [packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts:1-50]().
- Manages turn assembly, preemption checking, reply loop guards, and outbound message normalization [packages/agent-core/src/pi-turn-runner/turn.ts:1-40]().

**Key Functions/Classes:**  
- `PiTurnRunner.runTurn(input)` - Main entry point for executing individual conversation turns [packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts:1-50]()
- `newTurn()` - Constructs isolated per-turn state contexts [packages/agent-core/src/pi-turn-runner/turn.ts:1-40]()

Sources: [packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts:1-50](), [packages/agent-core/src/pi-turn-runner/turn.ts:1-40]()

---

## @mavis/*

**Definition:**  
Workspace-scoped private npm packages representing internal modules within the monorepo [packages/tui/package.json:25-29]().

**Usage:**  
- Used for internal modular boundaries (`@mavis/agent-tools`, `@mavis/config`, `@mavis/local-runtime-v2`, `@mavis/shared`) to enforce dependency direction rules [packages/tui/package.json:25-29]().

Sources: [packages/tui/package.json:25-29](), [package.json:1-36]()

---

## local-runtime vs local-runtime-v2

**Definition and Differences:**  
- `local-runtime`: The legacy host runtime layer supporting older background tasks, persistence schemas, and SQLite state access.
- `local-runtime-v2`: The modern in-process application service layer containing session management, queue coordination, model system catalogs, and advanced compaction strategies [test/vitest-suites.json:8-10]().

Sources: [test/vitest-suites.json:8-10](), [packages/tui/package.json:28]()

---

## Event Bridge

**Definition:**  
A translation subsystem that converts low-level internal runtime events (`AgentEvent`) into standardized, UI-consumable external event streams (`RuntimeEvent[]`) [packages/agent-core/src/event-bridge/bridge.ts:1-40]().

**Implementation:**  
- Implemented in `packages/agent-core/src/event-bridge/bridge.ts` and companion converter modules [packages/agent-core/src/event-bridge/bridge.ts:1-40](), [packages/agent-core/src/event-bridge/converters.ts:1-30]().

Sources: [packages/agent-core/src/event-bridge/bridge.ts:1-40](), [packages/agent-core/src/event-bridge/converters.ts:1-30]()

---

## Compaction & tool_archive

**Definition:**  
- **Compaction:** Automatic token window reduction mechanisms (`AutomaticContextCompactor`) that summarize older conversation history.
- **tool_archive:** A specific compaction strategy that compresses verbose tool output payloads into persistent archive references to save context tokens [packages/local-runtime-v2/package.json:1-20]().

Sources: [test/vitest-suites.json:8](), [packages/local-runtime-v2/package.json:1-20]()

---

## MCP (Model Context Protocol / Managed Connector Protocol)

**Definition:**  
An open integration framework providing connection pools, server name registries, and authentication management for third-party tools and data sources [test/vitest-suites.json:47-62]().

**Implementation:**  
- Implemented across `packages/agent-modules/mcp` and local-runtime-v2 service layers [test/vitest-suites.json:47-62]().

Sources: [test/vitest-suites.json:47-62]()

---

## Plugin Hooks

**Definition:**  
Lifecycle interception points allowing external extensions or plugins to hook into turn assembly, permission checks, and event processing [docs/hooks.md:1-30]().

**Implementation:**  
- Managed via `packages/agent-modules/plugin-hooks` with capability attribution tracking [packages/agent-core/src/event-bridge/plugin-capability-attribution.ts:1-20]().

Sources: [docs/hooks.md:1-30](), [packages/agent-core/src/event-bridge/plugin-capability-attribution.ts:1-20]()

---

## Runaway Guard

**Definition:**  
A safety module that tracks and terminates runaway command execution loops or infinite reasoning recursion [test/vitest-suites.json:63]().

**Implementation:**  
- Tested and executed via `packages/agent-modules/runaway-guard` [test/vitest-suites.json:63]().

Sources: [test/vitest-suites.json:63]()

---

## System Reminder

**Definition:**  
An agent module that injects contextual policy reminders, time updates, or operating instructions into prompt sequences during turn assembly.

Sources: [test/vitest-suites.json:80]()

---

## Lease Broker

**Definition:**  
A local coordination service that issues and manages short-lived OAuth token leases for isolated tool subprocesses [packages/mcode-tools-host/test/unit/lease-broker.test.ts:1-20]().

**Implementation:**  
- Built on top of `oauth-lease-protocol` in `packages/mcode-tools-host` [test/vitest-suites.json:42]().

Sources: [test/vitest-suites.json:42](), [packages/tui/package.json:42-44]()

---

## Public-Source Inventory

**Definition:**  
A strict JSON whitelist file (`release/public-source.json`) defining all source files permitted for public distribution and open-source sync [release/public-source.json:1-30](), [scripts/source-inventory.mjs:1-40]().

Sources: [release/public-source.json:1-30](), [scripts/source-inventory.mjs:1-40]()

---

## Standalone Boundary

**Definition:**  
A build-time verification rule enforcing that distribution packages compile and execute without importing undeclared host dependencies, validated via `check:standalone` [package.json:20]().

Sources: [package.json:20]()

---

## Skills

**Definition:**  
Modular capability scripts and guidelines stored in `.agents/skills/` that provide domain-specific workflows for the agent [release/public-source.json:4-8]().

Sources: [release/public-source.json:4-8]()

---

## BYOK (Bring Your Own Key)

**Definition:**  
A configuration mode enabling users to provide their own custom API keys for OpenAI, Anthropic, or Gemini endpoints instead of utilizing managed MiniMax accounts [docs/tui-capabilities.md:84-85]().

Sources: [docs/tui-capabilities.md:84-85](), [package.json:6](), [test/vitest-suites.json:77]()

---

## stream-json

**Definition:**  
A structured newline-delimited JSON output protocol (`--output-format=stream-json`) emitted by headless execution modes and consumed by programmatic SDKs like `minimax-code-sdk` [packages/code-sdk-python/README.md:5-10]().

Sources: [packages/code-sdk-python/README.md:5-10]()

---

## Thread / Turn

**Definition:**  
- **Thread:** A persistent session container bound to a working directory (`cwd`) and conversation history.  
- **Turn:** A discrete execution cycle where user inputs are evaluated by the model and tools are invoked.

Sources: [packages/code-sdk-python/README.md:30-50](), [packages/agent-core/src/pi-turn-runner/turn.ts:1-30]()

---

## OSC 7501

**Definition:**  
A terminal program status escape sequence (`app=mcode`) emitted by the TUI to report working, idle, error, or input-blocked states to supporting terminal emulators [docs/tui-capabilities.md:20-35]().

Sources: [docs/tui-capabilities.md:20-35]()

---

## Bridging Natural Language Space to Code Entity Space

### Core Architecture Entity Mapping Diagram

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    NL1["Pi Turn Runner"]
    NL2["Event Bridge"]
    NL3["Local Runtime V2"]
    NL4["Lease Broker"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    CE1["PiTurnRunner (packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts)"]
    CE2["EventBridge (packages/agent-core/src/event-bridge/bridge.ts)"]
    CE3["LocalRuntime (packages/local-runtime-v2/src/service/)"]
    CE4["LeaseBroker (packages/mcode-tools-host/src/lease-broker.ts)"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```

Sources: [packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts:1-50](), [packages/agent-core/src/event-bridge/bridge.ts:1-40](), [test/vitest-suites.json:8-10](), [test/vitest-suites.json:42]()

### Runtime and Tooling Entity Mapping Diagram

```mermaid
graph TD
    subgraph NaturalLanguageSpace2["Natural Language Space"]
    NL5["Programmatic Tool Calling"]
    NL6["Plugin Hooks"]
    NL7["Public-Source Inventory"]
    end

    subgraph CodeEntitySpace2["Code Entity Space"]
    CE5["PtcToolExecutor (packages/agent-core/src/pi-turn-runner/ptc-tool-executor.ts)"]
    CE6["PluginHooksModule (packages/agent-modules/plugin-hooks/)"]
    CE7["SourceInventory (scripts/source-inventory.mjs)"]
    end

    NL5 --> CE5
    NL6 --> CE6
    NL7 --> CE7
```

Sources: [packages/agent-core/src/pi-turn-runner/ptc-tool-executor.ts:1-30](), [scripts/source-inventory.mjs:1-40](), [test/vitest-suites.json:63]()

---

## Glossary Summary Table

| Term | Description | Key Code / File Location |
| :--- | :--- | :--- |
| `mcode` | Shorthand for MiniMax coding agent codebase | [package.json:1-36]() |
| `ACP` | Agent Client Protocol adapter | [packages/tui/package.json:23]() |
| `TUI` | Terminal User Interface interactive app | [docs/tui-capabilities.md:1-35]() |
| `headless` | Non-interactive execution mode | [docs/tui-capabilities.md:31-32]() |
| `PTC` | Programmatic Tool Calling mechanism | [packages/agent-core/src/tools/ptc.ts:1-25]() |
| `Pi Turn Runner` | Core turn execution engine | [packages/agent-core/src/pi-turn-runner/pi-turn-runner.ts:1-50]() |
| `@mavis/*` | Workspace-scoped internal packages | [packages/tui/package.json:25-29]() |
| `local-runtime-v2` | Modern in-process session and turn host | [test/vitest-suites.json:8-10]() |
| `event bridge` | Converts internal events to RuntimeEvents | [packages/agent-core/src/event-bridge/bridge.ts:1-40]() |
| `compaction` | Automatic context window management | [test/vitest-suites.json:8]() |
| `tool_archive` | Compaction strategy for old tools | [packages/local-runtime-v2/package.json:1-20]() |
| `MCP` | Model Context Protocol service integration | [test/vitest-suites.json:47-62]() |
| `plugin hooks` | Extension points for runtime behavior | [docs/hooks.md:1-30]() |
| `runaway guard` | Execution loop prevention guard | [test/vitest-suites.json:63]() |
| `system reminder` | System prompt injection mechanism | [test/vitest-suites.json:80]() |
| `lease broker` | Short-lived token leasing service | [test/vitest-suites.json:42]() |
| `public-source inventory` | Whitelist of distributed source files | [release/public-source.json:1-30]() |
| `standalone boundary` | Build dependency boundary verification | [package.json:20]() |
| `skills` | Domain-specific agent modules / guides | [release/public-source.json:4-8]() |
| `BYOK` | Bring Your Own Key model provider config | [docs/tui-capabilities.md:84-85]() |
| `stream-json` | Structured CLI event output protocol | [packages/code-sdk-python/README.md:5-10]() |
| `Thread / Turn` | Conversation session & execution cycle | [packages/agent-core/src/pi-turn-runner/turn.ts:1-30]() |
| `OSC 7501` | Terminal program status escape sequence | [docs/tui-capabilities.md:20-35]() |

Sources: [package.json:1-36](), [packages/tui/package.json:23-29](), [docs/tui-capabilities.md:1-85]()