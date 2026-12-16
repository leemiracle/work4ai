# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package.json](package.json)
- [src/commands/feedback.ts](src/commands/feedback.ts)

</details>



The `1688-cli` is a professional command-line interface designed for Alibaba's 1688.com wholesale platform [package.json:1-4](). It serves as a bridge between the complex, anti-bot-heavy 1688 web environment and programmatic consumers like AI agents (Claude Code, Codex) or shell-based workflows [README.md:10-13]().

Unlike traditional scrapers, `1688-cli` mirrors the authentic buyer journey: from product discovery and supplier research to cart management, real-time seller chat, and order logistics tracking [README.md:15-22]().

### Key Capabilities

*   **Sourcing & Research**: High-performance product and supplier discovery using keyword search, image search, and competitive research datasets with scoring engines [README.md:28-40]().
*   **Communication**: Real-time IM interception for pre-sale inquiries and post-sale chat, including decoding of proprietary card message formats [CHANGELOG.md:143-153]().
*   **Transactional**: Complete cart and checkout lifecycle, including SKU specification mapping and order status monitoring [README.md:47-53]().
*   **Agent-First Design**: Native JSON output support, stable data contracts, and safety protocols for "Write-Actions" to prevent unauthorized financial transactions [AGENTS.md:71-103]().

### System Architecture Overview

The system operates using a layered architecture that transitions from high-level CLI commands to low-level browser automation and network interception.

#### Logical Flow: Natural Language to Code Entities

The following diagram illustrates how a user intent (Natural Language Space) maps to specific code entities and subsystems (Code Entity Space).

**Intent Mapping Diagram**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["'Find a supplier for keyboards'"]
    B["'Check my order status'"]
  end

  subgraph "Code Entity Space"
    direction LR
    A --> C["src/commands/supplier/search.ts"]
    B --> D["src/commands/order/list.ts"]
    
    C --> E["src/session/mtop-capture.ts"]
    D --> E
    
    E --> F["src/session/browser.ts"]
    F --> G["Playwright / Chrome"]
  end
  
  subgraph "Persistence"
    G --> H["~/.1688/profile/state.json"]
  end
```
Sources: [AGENTS.md:19-31](), [README.md:97-134](), [src/session/paths.ts:15-15]()

#### Subsystem Integration

The CLI utilizes a profile-scoped daemon architecture to maintain warm browser contexts, significantly reducing latency for subsequent commands.

**System Component Interaction**
```mermaid
graph TD
  subgraph "CLI Layer"
    CLI["src/cli.ts (Commander)"]
    IO["src/io/output.ts (emit/info)"]
  end

  subgraph "Daemon Layer (Profile-Scoped)"
    D_SRV["src/daemon/server.ts"]
    D_CLI["src/daemon/client.ts"]
    LOCK["proper-lockfile"]
  end

  subgraph "Session Layer"
    B_MGR["src/session/browser.ts"]
    MTOP["src/session/mtop-capture.ts"]
    GUARD["src/session/navigation-guard.ts"]
  end

  CLI --> D_CLI
  D_CLI -- "Unix Socket / Named Pipe" --> D_SRV
  D_SRV --> B_MGR
  B_MGR --> MTOP
  MTOP --> GUARD
  D_SRV --> IO
```
Sources: [CHANGELOG.md:69-82](), [AGENTS.md:19-31](), [src/commands/feedback.ts:13-15]()

### Core Subsystems

*   **CLI Entrypoint**: Built on `commander`, handling global flags like `--json`, `--profile`, and `--headed` [package.json:75](), [CHANGELOG.md:77-79]().
*   **Daemon Architecture**: Manages background processes per profile to persist sessions and handle `opChain` concurrency [CHANGELOG.md:69-76]().
*   **Browser & MTOP Layer**: Uses Playwright with stealth evasions to intercept Mobile Taobao Open Platform (MTOP) API calls, providing clean data instead of brittle DOM scraping [package.json:77-80](), [CHANGELOG.md:143-153]().
*   **Observability**: A robust event system that logs `CommandEvent` cycles to JSONL files and captures diagnostic artifacts like screenshots on failure [src/commands/feedback.ts:35-49]().

### Child Pages

For deeper technical documentation, refer to the following sections:

*   **[Getting Started](#1.1)**: Prerequisites (Node 20+), installation, and the `1688 login` flow.
*   **[Agent Integration Guide](#1.2)**: Detailed specs for AI agents, including the `AGENTS.md` contract and output shaping.

Sources: [package.json:1-93](), [README.md:1-150](), [CHANGELOG.md:1-160](), [AGENTS.md:1-113]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [scripts/postinstall.mjs](scripts/postinstall.mjs)
- [src/commands/doctor.ts](src/commands/doctor.ts)
- [src/commands/login.ts](src/commands/login.ts)
- [src/commands/seller-inquire.ts](src/commands/seller-inquire.ts)
- [tests/doctor-live.test.ts](tests/doctor-live.test.ts)

</details>



This page covers the initial setup, environment configuration, and authentication flow for the `1688-cli`. The tool is designed to provide a high-fidelity interface to Alibaba's 1688.com platform by leveraging real browser automation and Mobile Taobao Open Platform (MTOP) interception.

## Prerequisites

The CLI requires the following environment to function correctly:

*   **Node.js 20+**: The codebase utilizes modern JavaScript features like top-level await and ES modules [package.json:56-58]().
*   **Browser**: 
    *   **Google Chrome (Recommended)**: The CLI prefers a system-installed Chrome (via `channel: 'chrome'`) to ensure session longevity and reduce anti-bot detection [README.md:63-64]().
    *   **Chromium**: If Chrome is not found, the `postinstall.mjs` script attempts to download Playwright's bundled Chromium (~150MB) [scripts/postinstall.mjs:137-141](). For users in China, it automatically selects the `npmmirror` to ensure accessibility [scripts/postinstall.mjs:120-126]().

## Installation

Install the package globally via npm:

```bash
npm i -g 1688-cli
```

Upon installation, a `postinstall` hook runs to detect your environment and stop any stale background daemons from previous versions [scripts/postinstall.mjs:23-40]().

### Environment Diagnostics
After installation, use the `doctor` command to verify your setup:

```bash
1688 doctor
```

The `doctor` command performs a suite of health checks including Node version validation, write permissions for the home directory, Chromium availability, and daemon status [src/commands/doctor.ts:106-117]().

## Environment Variables

The CLI behavior can be tuned using the following environment variables:

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `BB1688_HOME` | Root directory for profiles, logs, and session data [src/session/paths.ts:7-12](). | `~/.1688` |
| `BB1688_DEBUG` | Enables verbose logging and event capture for debugging. | `false` |
| `BB1688_JSON` | Forces all output to be JSON, even when a TTY is detected [src/io/output.ts:131-131](). | `false` |
| `BB1688_SKIP_POSTINSTALL` | Skips the automatic Chromium download during installation [scripts/postinstall.mjs:16-18](). | `false` |

## Login Flow

Authentication is handled via QR code scanning, mirroring the official 1688 mobile app login. This process establishes a persistent session stored in the user's profile.

### Implementation Details
The `login` command utilizes a `withSession` wrapper to launch a Playwright instance [src/commands/login.ts:72-74](). It navigates to the 1688 sign-in page and intercepts network responses to extract the QR code content [src/commands/login.ts:38-38](), [src/commands/login.ts:205-226]().

### Authentication Data Flow
The following diagram illustrates how the system transitions from an unauthenticated state to a persistent session.

**Title: Login and Session Persistence Flow**
```mermaid
graph TD
    subgraph "CLI Entry"
        START["1688 login"] --> RUN["run() in src/commands/login.ts"]
    end

    subgraph "Browser Automation"
        RUN --> SESSION["withSession()"]
        SESSION --> PAGE["ctx.newPage()"]
        PAGE --> GOTO["page.goto(LOGIN_URL)"]
        GOTO --> INTERCEPT["attachQrRenderer()"]
    end

    subgraph "Authentication Pipeline"
        INTERCEPT --> QR["qrcode.generate response"]
        QR --> TERM["renderQrToTerminal()"]
        TERM --> SCAN["User scans with 1688 App"]
        SCAN --> COOKIES["waitForLogin() polls ctx.cookies()"]
        COOKIES --> ID["parseIdentity() in src/auth/cookies.ts"]
    end

    subgraph "Persistence"
        ID --> WRITE["writeState()"]
        WRITE --> STATE_FILE["state.json in ~/.1688/"]
        WRITE --> DAEMON["ensureDaemonStarted()"]
    end
```
**Sources:** [src/commands/login.ts:42-124](), [src/commands/login.ts:204-226](), [src/auth/cookies.ts:4-4]()

### QR Code Authentication
When running in a headless environment (default), the CLI:
1.  Intercepts the `qrcode/generate` response from Alibaba's servers [src/commands/login.ts:208-208]().
2.  Extracts the `codeContent` field [src/commands/login.ts:220-220]().
3.  Renders a high-resolution QR code directly in the terminal using the `qrcode` library [src/commands/login.ts:224-224]().

If the QR code fails to render or the environment is restricted, you can use `1688 login --headed` to perform the login in a visible Chrome window [src/commands/login.ts:77-79]().

## First-Run Setup & Daemon

Once login is successful, the CLI automatically starts a **Profile-scoped Daemon** [src/commands/login.ts:20-36](). 

### Why the Daemon?
*   **Warm Browser Context**: Keeps a browser instance alive to avoid the overhead of cold starts [src/commands/login.ts:30-30]().
*   **Risk Control Mitigation**: Maintaining a long-lived session reduces the likelihood of triggering Alibaba's anti-bot "Slider" verification [src/commands/login.ts:30-30]().
*   **Shared State**: Allows multiple CLI commands to reuse the same authenticated context via IPC [README.md:67-68]().

### System Component Mapping
This diagram maps the logical setup steps to the specific code entities responsible for them.

**Title: Getting Started - Component Mapping**
```mermaid
graph LR
    subgraph "Logical Step"
        ENV["Environment Check"]
        AUTH["Authentication"]
        PERSIST["Session Storage"]
        BG["Background Service"]
    end

    subgraph "Code Entity Space"
        ENV --- DOCTOR["src/commands/doctor.ts:run()"]
        AUTH --- LOGIN["src/commands/login.ts:run()"]
        AUTH --- COOKIE_PARSER["src/auth/cookies.ts:parseIdentity()"]
        PERSIST --- PATHS["src/session/paths.ts"]
        PERSIST --- STATE["src/session/state.ts:writeState()"]
        BG --- MANAGER["src/daemon/manager.ts:start()"]
    end

    DOCTOR -.-> PATHS
    LOGIN -.-> COOKIE_PARSER
    LOGIN -.-> STATE
    LOGIN -.-> MANAGER
```
**Sources:** [src/commands/doctor.ts:103-134](), [src/commands/login.ts:42-124](), [src/session/state.ts:5-5](), [src/session/paths.ts:1-12]()

## Troubleshooting the Setup

If you encounter issues during the first run:

1.  **QR Code not appearing**: Ensure your terminal supports Unicode. If it doesn't, use `1688 login --headed` [src/commands/login.ts:198-199]().
2.  **Permissions**: If the CLI cannot write to `~/.1688`, the `doctor` command will provide a specific `chmod` or PowerShell fix command [src/commands/doctor.ts:150-168]().
3.  **Stuck Login**: The login flow has a default timeout of 300 seconds. You can extend this using `1688 login --timeout 600` [src/commands/login.ts:44-44]().

**Sources:** [src/commands/doctor.ts:1-184](), [src/commands/login.ts:1-124](), [README.md:83-93](), [scripts/postinstall.mjs:1-167]()

---

# Page: Agent Integration Guide

# Agent Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [docs/AGENT_MAPS_PLAN.md](docs/AGENT_MAPS_PLAN.md)
- [docs/AGENT_WORKING_PRINCIPLES.md](docs/AGENT_WORKING_PRINCIPLES.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/JSON_CONTRACTS.md](docs/JSON_CONTRACTS.md)
- [docs/QUALITY_SCORE.md](docs/QUALITY_SCORE.md)
- [docs/README.md](docs/README.md)
- [docs/RELIABILITY.md](docs/RELIABILITY.md)
- [docs/SAFETY.md](docs/SAFETY.md)
- [docs/playbooks/amazon-fba-sourcing.md](docs/playbooks/amazon-fba-sourcing.md)
- [scripts/check_agent_map.mjs](scripts/check_agent_map.mjs)
- [src/commands/feedback.ts](src/commands/feedback.ts)
- [src/io/output.ts](src/io/output.ts)
- [tests/output.test.ts](tests/output.test.ts)

</details>



This guide details the technical contract between the `1688-cli` and AI agents (such as Claude Code or Codex). It covers the communication protocols, output shaping mechanisms, safety boundaries, and the verification pipeline required for autonomous operation.

## The Agent Contract (`AGENTS.md`)

The `AGENTS.md` file serves as the primary entry point for AI agents. It acts as a high-level map to the codebase and documentation, rather than a full manual [AGENTS.md:1-5](). 

### Core Agent Principles
1.  **Doctor First**: Agents should run `1688 doctor --no-launch --json` at the start of a multi-command session to verify environment health [AGENTS.md:75-77]().
2.  **Exit Code Awareness**: Agents must interpret specific exit codes to handle state transitions (e.g., login or risk control) rather than retrying blindly [AGENTS.md:78-81]().
3.  **JSON Piping**: Agents are encouraged to pipe output to `jq` or other parsers, as the CLI automatically switches to JSON mode when stdout is not a TTY [AGENTS.md:73-74]().
4.  **Write-Action Safety**: Agents must follow the strict approval protocols defined in `docs/SAFETY.md` before executing state-changing commands [AGENTS.md:88-103]().

Sources: [AGENTS.md:1-113](), [docs/SAFETY.md:7-20]()

---

## Output Shaping and JSON Contracts

The CLI provides a sophisticated output system defined in `src/io/output.ts` that allows agents to shape data for programmatic consumption.

### Output Flags
Every command supports four global flags for data extraction:
*   `--json`: Forces JSON output even in a TTY [src/io/output.ts:12-13]().
*   `--pretty`: Indents JSON by 2 spaces [src/io/output.ts:14]().
*   `--get <path>`: Extracts a single field via dot-path (e.g., `skus[*].price`). Scalars are emitted as raw lines [src/io/output.ts:8-10]().
*   `--pick <paths>`: Emits a JSON object containing only the requested comma-separated paths [src/io/output.ts:11-12]().

### Command Envelope (v2)
The CLI supports an enhanced JSON envelope (`--json-v2` or `BB1688_JSON_V2=1`) to provide metadata alongside command results.

**Envelope Data Flow**
```mermaid
graph TD
    "Command::run()" -- "data object" --> "emit()"
    "emit()" -- "check _jsonV2" --> "makeEnvelope()"
    "makeEnvelope()" --> "CommandEnvelope"
    "CommandEnvelope" -- "JSON.stringify" --> "process.stdout"

    subgraph "CommandEnvelope [src/io/output.ts]"
        "ok[boolean]"
        "cmd[string]"
        "requestId[string]"
        "data[T]"
        "error[object]"
        "artifactDir[string]"
    end
```
Sources: [src/io/output.ts:29-43](), [src/io/output.ts:84-105](), [src/io/output.ts:107-137]()

---

## Safety Protocol: Write-Action Boundaries

To prevent unauthorized orders or communication, the CLI enforces a "Prepare-Preview-Approve" cycle for write actions.

### The Checkout Pipeline
Agents are forbidden from running `1688 checkout confirm ... --agent` without a prior `prepare` call.

```mermaid
sequenceDiagram
    participant A as AI Agent
    participant C as 1688-cli
    participant U as User

    A->>C: 1688 checkout prepare <cartIds>
    C-->>A: Return JSON (Total, Items, Address)
    A->>U: Display Preview & Ask for Approval
    U->>A: "Yes, place the order"
    A->>C: 1688 checkout confirm <cartIds> --agent
    C-->>A: Return Order ID & URL
```

### Write-Action Commands
The following commands are subject to the safety protocol:
*   `seller inquire` / `seller chat`: Contacting sellers [docs/SAFETY.md:41-50]().
*   `cart add` / `cart remove`: Mutating buyer state [docs/SAFETY.md:52-62]().
*   `checkout confirm`: Placing real orders [docs/SAFETY.md:64-79]().
*   `feedback --submit`: Publicly posting to GitHub [docs/SAFETY.md:81-88]().

Sources: [docs/SAFETY.md:41-88](), [AGENTS.md:88-103]()

---

## Exit Codes and Recovery

Agents must use exit codes to determine the recovery path.

| Code | Meaning | Agent Recovery Action |
| :--- | :--- | :--- |
| `3` | Not Logged In | Prompt user to run `1688 login`. Do not loop [docs/SAFETY.md:13](). |
| `4` | Risk Control | Prompt user to run with `--headed` to solve slider [docs/SAFETY.md:14](). |
| `5` | Lock Busy | Wait/Retry if task allows, else report busy [docs/SAFETY.md:15](). |
| `9` | Network Error | Bounded retry [docs/SAFETY.md:19](). |

Sources: [docs/SAFETY.md:7-20](), [AGENTS.md:78-81]()

---

## Agent Verification Pipeline

The repository includes a specific "green gate" for agents to verify their work before handoff.

### Verification Commands
*   `pnpm agent-verify`: The primary gate. Runs typechecks, unit tests, and documentation integrity checks [AGENTS.md:43-46]().
*   `pnpm agent-context`: Generates repository indexes (module maps, command indexes) used by agents for RAG/context [AGENTS.md:40]().
*   `pnpm docs-check`: Ensures documentation links and JSON contracts are consistent [AGENTS.md:41]().

### Verification Logic
The `agent-verify` pipeline (driven by `scripts/check_agent_map.mjs`) ensures that:
1.  All required agent-facing documentation exists [scripts/check_agent_map.mjs:21-46]().
2.  `AGENTS.md` remains concise (under 220 lines) [scripts/check_agent_map.mjs:63-64]().
3.  Critical safety and workflow files are cross-linked correctly [scripts/check_agent_map.mjs:71-80]().

Sources: [scripts/check_agent_map.mjs:1-88](), [AGENTS.md:33-46](), [docs/QUALITY_SCORE.md:38-51]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/cli.ts](src/cli.ts)
- [src/session/dispatch.ts](src/session/dispatch.ts)

</details>



The 1688-cli system is built as a layered automation framework designed to bridge high-level sourcing intent with low-level browser manipulation and network interception. It prioritizes speed via a background daemon and reliability through a sophisticated anti-bot handling layer.

### System Overview

The following diagram illustrates the flow from a user or agent command down to the 1688 infrastructure.

**System Data Flow and Entity Mapping**
```mermaid
graph TD
  subgraph "User/Agent Space"
    CLI["src/cli.ts (Commander)"]
  end

  subgraph "Dispatch Layer"
    DIS["dispatch() in src/session/dispatch.ts"]
    REG["REGISTRY (Lazy Loaders)"]
  end

  subgraph "Execution Layer"
    DAEMON["Daemon (src/daemon/server.ts)"]
    INLINE["Inline Execution (withSession)"]
    OPC["opChain (Concurrency Lock)"]
  end

  subgraph "Automation & Interception"
    PW["Playwright (BrowserContext)"]
    MTOP["MTOP Interceptor (src/session/mtop.ts)"]
    GUARD["Navigation Guard (src/session/navigation-guard.ts)"]
  end

  CLI --> DIS
  DIS --> REG
  DIS -- "IPC (Unix Socket/Named Pipe)" --> DAEMON
  DIS -- "Direct Call" --> INLINE
  DAEMON --> OPC
  OPC --> PW
  INLINE --> PW
  PW --> MTOP
  PW --> GUARD
  MTOP --> "1688 API (mtop.1688.com)"
  GUARD --> "1688 Web (www.1688.com)"
```
Sources: [src/cli.ts:26-160](), [src/session/dispatch.ts:31-100](), [src/session/dispatch.ts:110-195](), [src/daemon/server.ts:1-50]().

---

### Layered Components

#### 1. CLI Entrypoint and Routing
The entrypoint uses `commander` to define a rich set of sourcing, transactional, and system commands [src/cli.ts:26-250](). It utilizes a lazy-loading dispatch pattern to keep the startup time minimal, only importing heavy command logic or Playwright dependencies when an execution path is confirmed [src/session/dispatch.ts:31-100]().

For details, see [CLI Entrypoint and Command Routing](#2.1).

#### 2. Dispatch and Daemon Architecture
The system employs a "Daemon-First" execution model. If a profile-scoped daemon is running, the `dispatch` function routes the request over IPC (Unix sockets or Windows named pipes) [src/session/dispatch.ts:161-173](). This allows for a "warm" browser context that stays logged in and avoids the overhead of launching a new browser process for every command.

If no daemon is available, or if `--headed` mode is requested, the system falls back to **Inline Execution**, which manages its own lifecycle but respects profile-level locks [src/session/dispatch.ts:180-195]().

For details, see [Daemon Architecture](#2.2).

#### 3. Browser Session Management
All browser interactions are mediated through `withSession` or the daemon's shared context [src/session/context.ts:108-160](). This layer handles:
* **Stealth:** Evasion techniques to prevent detection by 1688's anti-bot systems.
* **Profile Isolation:** Keeping cookies, local storage, and indexedDB separate for different 1688 accounts [src/session/paths.ts:50-80]().
* **Concurrency:** The `opChain` ensures that only one command interacts with the browser at a time to prevent race conditions during navigation [src/daemon/server.ts:80-100]().

For details, see [Browser Session Management](#2.3).

#### 4. MTOP Interception and Data Acquisition
Instead of relying solely on fragile DOM scraping, the CLI intercepts Mobile Taobao Open Platform (MTOP) responses [src/session/mtop.ts:20-60](). This provides access to the raw JSON data used by the 1688 web application, ensuring higher data fidelity for product details, search results, and order statuses.

For details, see [MTOP Interception Layer](#2.4).

#### 5. Anti-Bot and Risk Control
The `navigation-guard` acts as a sentinel for every page load, detecting redirects to login pages or "punish" hosts (WAF/Slider challenges) [src/session/navigation-guard.ts:15-50](). It classifies the current state (e.g., `NEEDS_LOGIN`, `RISK_CONTROL`) and triggers appropriate recovery flows or informative error messages.

For details, see [Anti-Bot and Risk Control Handling](#2.5).

---

### Entity Mapping: Code to Logic

This table bridges high-level architectural concepts to the primary code entities that implement them.

| Architectural Layer | Code Entity | Primary Responsibility |
| :--- | :--- | :--- |
| **Command Definition** | `program` in `src/cli.ts` | CLI Argument/Option parsing [src/cli.ts:26-30]() |
| **Execution Router** | `dispatch()` in `src/session/dispatch.ts` | Routing between Daemon vs Inline [src/session/dispatch.ts:110-114]() |
| **IPC Protocol** | `daemonCall()` in `src/daemon/client.ts` | Serializing commands over sockets [src/daemon/client.ts:40-60]() |
| **Concurrency Guard** | `opChain` in `src/daemon/server.ts` | Serializing browser operations [src/daemon/server.ts:88-95]() |
| **Context Factory** | `withSession()` in `src/session/context.ts` | Playwright launch and stealth setup [src/session/context.ts:108-115]() |
| **Data Extraction** | `captureMtopRequest()` in `src/session/mtop.ts` | Network interception and JSONP parsing [src/session/mtop.ts:68-85]() |

Sources: [src/cli.ts:26-30](), [src/session/dispatch.ts:110-114](), [src/daemon/client.ts:40-60](), [src/daemon/server.ts:88-95](), [src/session/context.ts:108-115](), [src/session/mtop.ts:68-85]().

---

# Page: CLI Entrypoint and Command Routing

# CLI Entrypoint and Command Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/daemon/protocol.ts](src/daemon/protocol.ts)
- [src/io/errors.ts](src/io/errors.ts)
- [src/io/output.ts](src/io/output.ts)
- [src/session/dispatch.ts](src/session/dispatch.ts)
- [tests/output.test.ts](tests/output.test.ts)

</details>



The CLI entrypoint serves as the primary interface for both human users and automated agents (e.g., Claude Code, Codex). It manages command registration, handles global output shaping, and implements a dispatch logic that transparently routes commands to either a background daemon or an inline execution context.

## Command Registration and Architecture

The CLI is built using the `commander` library. The main entrypoint in `src/cli.ts` defines the command hierarchy, including top-level commands like `login` and `search`, and sub-command groups like `supplier`.

### Lazy-Loading Pattern
To maintain a fast startup time, command implementations are not imported at the top level. Instead, they are dynamically imported within the `.action()` handler of each command [src/cli.ts:39-42](). This ensures that heavy dependencies (like Playwright or complex parsers) are only loaded when a specific command is executed.

### Global Middleware and Hooks
The CLI utilizes `commander` hooks to implement global behaviors:
*   **Update Notifier**: Checks for new versions once per day and notifies the user [src/cli.ts:18-22]().
*   **Output Flag Injection**: A `preAction` hook (implemented via `setOutputFlags`) captures global flags like `--json`, `--json-v2`, `--get`, and `--pick` to configure the `emit()` pipeline [src/io/output.ts:54-66]().

### Natural Language to Code Entity Mapping: CLI Entry
The following diagram maps user-facing CLI concepts to their underlying code implementations.

| Natural Language Concept | Code Entity | File |
| :--- | :--- | :--- |
| **CLI App** | `program` (Command) | [src/cli.ts:24]() |
| **Command Implementation** | `run(...)` function | e.g., [src/commands/search.ts]() |
| **Output Shaper** | `emit(...)` | [src/io/output.ts:107]() |
| **Global Flags** | `OutputFlags` interface | [src/io/output.ts:45]() |
| **Error Wrapper** | `CliError` class | [src/io/errors.ts:11]() |

Sources: [src/cli.ts:1-140](), [src/io/output.ts:1-66](), [src/io/errors.ts:1-26]()

---

## Command Routing (Dispatch Layer)

The `dispatch` function in `src/session/dispatch.ts` is the central traffic controller. It decides whether a command should run via the **Daemon** (for speed and session persistence) or **Inline** (for headed mode or when the daemon is unavailable).

### Routing Logic Flow
1.  **Event Tracking**: Every dispatch generates a `requestId` and logs a `startEvent` to the profile's event log [src/session/dispatch.ts:115-120]().
2.  **Daemon Check**: Unless `--headed` or `--no-daemon` is specified, the system checks if a daemon for the current profile is reachable [src/session/dispatch.ts:133-142]().
3.  **Auto-Start/Refresh**: If the daemon is missing or outdated, the CLI attempts to start/restart it automatically [src/session/dispatch.ts:143-160]().
4.  **IPC Call**: If reachable, the command is sent via `daemonCall` using a Unix socket or Named Pipe [src/session/dispatch.ts:163]().
5.  **Inline Fallback**: If the daemon call fails or is bypassed, the CLI executes the command "inline." If a daemon was running, it is temporarily paused to release the profile lock [src/session/dispatch.ts:179-194]().

### Command Dispatch Lifecycle
This diagram illustrates the decision tree used by `src/session/dispatch.ts`.

```mermaid
graph TD
    A["CLI Command Invoked"] --> B{"headed OR no-daemon?"}
    B -- "Yes" --> C["Pause Daemon (if any)"]
    B -- "No" --> D{"Daemon Reachable?"}
    
    D -- "No" --> E["Try Auto-Start Daemon"]
    E --> F{"Success?"}
    F -- "Yes" --> G["daemonCall()"]
    F -- "No" --> C
    
    D -- "Yes" --> G
    
    G -- "Success" --> H["Emit Result"]
    G -- "Socket Error" --> C
    
    C --> I["loadExecutor()"]
    I --> J["withSession() (Inline)"]
    J --> K["Resume Daemon"]
    K --> H
```
Sources: [src/session/dispatch.ts:110-210](), [src/daemon/client.ts](), [src/daemon/manager.ts]()

---

## Error Handling Lifecycle

The CLI uses a structured error handling approach to ensure that failures are informative for humans and machine-readable for agents.

### The CliError Class
All known failure modes (login required, risk control, network timeout) are wrapped in the `CliError` class [src/io/errors.ts:11-25]().
*   **exitCode**: Numeric status code (e.g., 1 for generic, specific codes for risk control).
*   **code**: A stable string identifier (e.g., `RISK_CONTROL_HIT`).
*   **details**: An object containing context like `artifactDir` (where screenshots are stored) or `recoverHint` [src/io/errors.ts:1-9]().

### Cleanup and Observability
*   **Browser Closure**: The `withSession` wrapper ensures that Playwright browser contexts are closed even if a crash occurs.
*   **Event Logging**: The dispatch layer catches errors and records them using `eventFromError`, which persists the stack trace and metadata to `events.jsonl` [src/session/dispatch.ts:127-131]().
*   **JSON Envelopes**: In `--json-v2` mode, errors are serialized into a `CommandEnvelope` containing the `ok: false` status and the error details [src/io/output.ts:84-105]().

### Data Flow: Error Serialization
```mermaid
graph LR
    subgraph "Internal"
    E["Error / CliError"] --> D["dispatch.ts: finishError"]
    D --> L["events.jsonl"]
    end
    
    subgraph "Output"
    E --> M["makeEnvelope()"]
    M --> O["emit()"]
    O --> S["STDOUT (JSON)"]
    end
```
Sources: [src/io/errors.ts:1-26](), [src/session/dispatch.ts:127-131](), [src/io/output.ts:84-105]()

---

## Output Shaping (`emit`)

The `emit()` function in `src/io/output.ts` handles the final stage of the command lifecycle. It supports several modes based on the environment and user flags.

| Mode | Trigger | Behavior |
| :--- | :--- | :--- |
| **Human** | TTY & no flags | Executes the `human()` callback provided by the command [src/io/output.ts:135](). |
| **Raw JSON** | `--json` or Pipe | Prints the raw data object [src/io/output.ts:133](). |
| **JSON v2** | `--json-v2` | Wraps data in a `CommandEnvelope` with metadata (duration, requestId) [src/io/output.ts:131](). |
| **Path Get** | `--get <path>` | Resolves a dot-path (e.g., `offers[0].id`) and prints only that value [src/io/output.ts:111-120](). |
| **Path Pick** | `--pick <a,b>` | Creates a new object containing only the requested fields [src/io/output.ts:121-129](). |

Sources: [src/io/output.ts:107-141](), [tests/output.test.ts:28-85]()

---

# Page: Daemon Architecture

# Daemon Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/daemon/client.ts](src/daemon/client.ts)
- [src/daemon/manager.ts](src/daemon/manager.ts)
- [src/daemon/protocol.ts](src/daemon/protocol.ts)
- [src/daemon/server.ts](src/daemon/server.ts)
- [src/io/errors.ts](src/io/errors.ts)
- [src/session/context.ts](src/session/context.ts)
- [src/session/dispatch.ts](src/session/dispatch.ts)
- [src/session/lock.ts](src/session/lock.ts)
- [src/session/paths.ts](src/session/paths.ts)
- [src/session/shared.ts](src/session/shared.ts)
- [tests/state.test.ts](tests/state.test.ts)

</details>



The `1688-cli` utilizes a background daemon architecture to maintain a "warm" browser session, significantly reducing command latency by avoiding the overhead of cold-starting Chromium for every request. The daemon is profile-scoped, allowing multiple isolated user sessions to run concurrently on the same machine.

## Lifecycle Management

The daemon lifecycle is managed by the `src/daemon/manager.ts` module, which handles starting, stopping, and health monitoring.

### Start, Stop, and Reload
*   **Start**: When `daemon start` is invoked (or auto-started during a command dispatch), the CLI spawns a detached process using `node cli.js serve` [src/daemon/manager.ts:101-118](). The process redirects `stdout`/`stderr` to `daemon.log` and writes its PID to `daemon.pid` [src/daemon/manager.ts:108-117]().
*   **Stop**: The manager first attempts a graceful `shutdown` command via the IPC socket [src/daemon/manager.ts:167-172](). If unreachable or unresponsive, it falls back to `SIGTERM` and eventually `SIGKILL` [src/daemon/manager.ts:175-190]().
*   **Auto-Start/Restart**: The `dispatch` layer automatically ensures a daemon is running before routing commands. If the CLI version differs from the running daemon's version (tracked in `daemon.version`), the manager performs a rolling restart to ensure compatibility [src/daemon/manager.ts:136-155]().
*   **Idle Timeout**: To conserve resources, the daemon automatically shuts down after 30 minutes of inactivity [src/daemon/server.ts:80-126]().

### Version Compatibility
Version integrity is maintained by writing the current `package.json` version to a `daemon.version` file upon startup [src/daemon/server.ts:97-98](). The `ensureFreshDaemon` function compares this file against the executing CLI's version and triggers a restart if they do not match [src/daemon/manager.ts:148-152]().

**Daemon Lifecycle Data Flow**
```mermaid
graph TD
    subgraph "CLI Process"
        A["dispatch()"] --> B["ensureFreshDaemon()"]
        B --> C{"Version Match?"}
        C -- "No" --> D["stop() & start()"]
        C -- "Yes" --> E["isDaemonReachable()"]
    end

    subgraph "Daemon Process"
        F["server.ts: start()"] --> G["net.createServer()"]
        G --> H["getSharedContext()"]
        H --> I["Playwright Browser"]
        G --> J["handleRequest()"]
    end

    E -- "IPC" --> G
    D -- "spawn('serve')" --> F
```
Sources: [src/session/dispatch.ts:138-160](), [src/daemon/manager.ts:136-155](), [src/daemon/server.ts:78-115]()

## IPC and Protocol

Communication between the CLI client and the daemon occurs over a local socket.

*   **Unix Sockets**: On macOS and Linux, a standard Unix domain socket is created at `~/.1688/profiles/<name>/daemon.sock` [src/session/paths.ts:50-52]().
*   **Windows Named Pipes**: Because Windows handles filesystem-based sockets differently, the CLI uses named pipes following the pattern `\\.\pipe\1688-cli-daemon-<rootHash>-<profileHash>` [src/session/paths.ts:46-49]().
*   **Wire Protocol**: The protocol is Newline-Delimited JSON (NDJSON). Each request includes a `requestId`, a `cmd` (command name), and `args` [src/daemon/protocol.ts:4-8]().

### Communication Interface
The `daemonCall` function in `src/daemon/client.ts` manages the socket connection, writing the JSON request and buffering the response until a newline is encountered [src/daemon/client.ts:41-101]().

Sources: [src/session/paths.ts:32-53](), [src/daemon/protocol.ts:1-25](), [src/daemon/client.ts:73-95]()

## Shared Browser Context

The daemon maintains a singleton `BrowserContext` via `src/session/shared.ts`. This context is persisted across multiple CLI command invocations.

### Serialization and Concurrency
To prevent race conditions and detect anti-bot triggers accurately, the daemon enforces a strict **opChain concurrency model**. All browser operations are queued through a single promise chain (`opChain`) [src/session/shared.ts:32-87](). This ensures that only one Playwright command executes at a time, mimicking a single human user's behavior.

### Lock Management
Even within the daemon, the system uses `proper-lockfile` on a `.lock` file in the profile directory [src/session/shared.ts:56-57](). This prevents the daemon from conflicting with "inline" CLI runs (e.g., headed mode or login) that might attempt to use the same profile directory [src/session/lock.ts:11-48]().

**Shared Context Architecture**
```mermaid
graph LR
    subgraph "Daemon Process Space"
        S["server.ts"] -- "calls" --> R["runOnSharedCtx()"]
        R -- "queues" --> O["opChain (Promise)"]
        O -- "executes" --> EX["loadExecutor()"]
        EX -- "uses" --> BC["sharedCtx (BrowserContext)"]
        BC -- "owns" --> P["Playwright Pages"]
    end

    subgraph "Filesystem"
        L[".lock file"]
        BC -- "locks" --> L
    end
```
Sources: [src/session/shared.ts:1-33](), [src/session/shared.ts:74-101](), [src/session/lock.ts:11-48]()

## Concurrency and Health

The daemon tracks its own health and implements safety throttles to avoid account flagging.

### Health Monitoring
The `ServerStats` object tracks command counts, last errors, and `DaemonHealth` metrics like `consecutiveFailures` and `consecutiveRateLimits` [src/daemon/server.ts:40-69](). If the daemon detects repeated failures (e.g., persistent risk control), it enters a "Health Pause," rejecting new requests with a `DAEMON_PAUSED` error to allow the account to cool down [src/daemon/server.ts:241-256]().

### Command Throttling
The `throttle` utility is applied in `handleRequest` before executing any command [src/daemon/server.ts:209](). This injects artificial delays between actions, ensuring the request rate remains within safe parameters for the 1688 platform.

### Blocked Commands
Certain commands are explicitly prohibited from running via the daemon. For example, `checkout-confirm` is blocked because it requires a specific interactive confirmation path and safety protocol that must run inline [src/daemon/server.ts:71-207]().

**Request Handling Pipeline**
| Step | Component | Action |
| :--- | :--- | :--- |
| 1 | `handleClient` | Parses NDJSON from socket [src/daemon/server.ts:137-169]() |
| 2 | `handleRequest` | Validates command and checks `DAEMON_BLOCKED_COMMANDS` [src/daemon/server.ts:179-207]() |
| 3 | `enforceHealthPause` | Verifies daemon is not in a cooldown state [src/daemon/server.ts:241-256]() |
| 4 | `throttle` | Injects jitter/delay [src/daemon/server.ts:209]() |
| 5 | `runOnSharedCtx` | Appends command to `opChain` for serial execution [src/session/shared.ts:74-101]() |
| 6 | `loadExecutor` | Dynamically imports the command logic [src/session/dispatch.ts:102-108]() |

Sources: [src/daemon/server.ts:40-75](), [src/daemon/server.ts:179-239](), [src/session/shared.ts:74-101]()

---

# Page: Browser Session Management

# Browser Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/auth/cookies.ts](src/auth/cookies.ts)
- [src/auth/verify.ts](src/auth/verify.ts)
- [src/daemon/manager.ts](src/daemon/manager.ts)
- [src/session/artifacts.ts](src/session/artifacts.ts)
- [src/session/context.ts](src/session/context.ts)
- [src/session/lock.ts](src/session/lock.ts)
- [src/session/shared.ts](src/session/shared.ts)
- [src/session/state.ts](src/session/state.ts)
- [tests/artifacts.test.ts](tests/artifacts.test.ts)

</details>



The 1688-cli system manages Playwright browser sessions through a sophisticated layer designed to bypass anti-bot measures, maintain profile isolation, and provide high availability via a daemonized shared context. It balances the need for stealth with the operational requirement of serializing requests to mimic human behavior.

## Session Lifecycle and Isolation

Browser sessions are scoped to **Profiles**. Each profile has its own dedicated runtime directory, cookie storage, and lock file to ensure that multiple CLI instances do not corrupt the browser state.

### Implementation Logic
1.  **Lock Acquisition**: Before any browser activity, the system calls `acquireLock` [src/session/lock.ts:11-11](). This uses `proper-lockfile` to ensure mutual exclusion. If a lock is held by a stale process (verified via PID check), the system automatically cleans it up [src/session/lock.ts:29-37]().
2.  **Singleton Cleanup**: Chrome/Chromium creates "Singleton" files (e.g., `SingletonLock`) that can prevent startup after a crash. The system explicitly removes these via `clearStaleSingleton` before launch [src/session/context.ts:19-23]().
3.  **Context Creation**: The system prefers "Google Chrome" over "Chromium" to better match real-user fingerprints, falling back only if Chrome is missing [src/session/context.ts:83-104]().

### Context Initialization Flow
The following diagram illustrates the transition from a CLI command request to a ready-to-use `BrowserContext`.

**Browser Initialization Sequence**
```mermaid
sequenceDiagram
    participant CLI as "Command Execution"
    participant Lock as "src/session/lock.ts"
    participant Context as "src/session/context.ts"
    participant PW as "Playwright (Extra)"

    CLI->>Lock: acquireLock(profile)
    Lock-->>CLI: lockRelease callback
    CLI->>Context: withSession(opts, fn)
    Context->>Context: clearStaleSingleton(profileDir)
    Context->>PW: chromium.launchPersistentContext(dir, opts)
    Note over PW: Uses stealth() plugin<br/>Prefers channel: 'chrome'
    PW-->>Context: BrowserContext
    Context->>PW: addInitScript (Override languages)
    Context-->>CLI: yield BrowserContext
    CLI->>CLI: Execute Business Logic
    CLI->>PW: ctx.close()
    CLI->>Lock: lockRelease()
```
Sources: [src/session/lock.ts:11-48](), [src/session/context.ts:19-77](), [src/session/context.ts:83-122]()

## Stealth and Evasion

The system utilizes `playwright-extra` with the `stealth` plugin to mask automation signatures.

*   **Plugin Configuration**: Specific evasions like `iframe.contentWindow` and `media.codecs` are disabled to maintain compatibility with modern Chromium versions [src/session/context.ts:27-30]().
*   **Localization**: Even when the stealth plugin is active, it defaults to `en-US`. The system injects an initialization script to force `navigator.languages` to `['zh-CN', 'zh', 'en']`, ensuring the browser identifies as a mainland Chinese user [src/session/context.ts:58-66]().
*   **Regional Settings**: Contexts are hardcoded to `zh-CN` locale and `Asia/Shanghai` timezone to align with 1688's primary user base [src/session/context.ts:37-41]().

Sources: [src/session/context.ts:25-41](), [src/session/context.ts:58-66]()

## Execution Modes: Inline vs. Shared

The CLI supports two primary execution patterns for browser interactions.

| Feature | `withSession` (Inline) | `runOnSharedCtx` (Daemon) |
| :--- | :--- | :--- |
| **Lifecycle** | Browser opens and closes per command. | Browser stays open in the background. |
| **Performance** | High overhead (startup/shutdown). | Low overhead (reuses existing context). |
| **Concurrency** | Blocked by filesystem lock. | Serialized via an internal `opChain`. |
| **Persistence** | Persistent profile directory. | Persistent profile + Live memory state. |
| **Use Case** | One-off tasks, headed debugging. | AI Agent loops, high-frequency scraping. |

### The `opChain` Model
In the daemon, all operations are funneled through `runOnSharedCtx`. This function maintains a `opChain` (a `Promise<unknown>`) that ensures only one Playwright operation interacts with the browser at a time [src/session/shared.ts:32-32](). This prevents "race conditions" where multiple commands might try to navigate the same page simultaneously [src/session/shared.ts:74-101]().

Sources: [src/session/context.ts:43-77](), [src/session/shared.ts:74-101]()

## Failure Enrichment and Artifacts

When a session fails, the system does not just throw an error; it captures a "forensic" snapshot of the browser state to aid in debugging anti-bot triggers.

### Artifact Collection Logic
The `captureFailureArtifact` function performs the following steps:
1.  **Pathing**: Creates a unique directory in `~/.1688/runs/` based on the `requestId` [src/session/artifacts.ts:127-129]().
2.  **State Detection**: Invokes `detectPageState` to classify if the failure was due to a login wall, risk control (slider), or rate limiting [src/session/artifacts.ts:132-137]().
3.  **Visuals**: Saves a full-page `screenshot.png` and the raw `page.html` [src/session/artifacts.ts:181-187]().
4.  **Metadata**: Generates `meta.json` containing the command arguments and the enriched error details [src/session/artifacts.ts:197-206]().

**Error Enrichment Data Flow**
```mermaid
graph TD
    subgraph "Error Handling Space"
        E["Error / CliError"] --> AE["enrichErrorWithArtifact"]
    end

    subgraph "Code Entity Space: src/session/artifacts.ts"
        AE --> CFA["captureFailureArtifact"]
        CFA --> PS["detectPageState()"]
        CFA --> SS["page.screenshot()"]
        CFA --> HTML["page.content()"]
        CFA --> MJ["writeJson('meta.json')"]
    end

    subgraph "Filesystem Space: ~/.1688/runs/"
        SS --> P1["screenshot.png"]
        HTML --> P2["page.html"]
        MJ --> P3["meta.json"]
        PS --> P4["page-state.json"]
    end
```
Sources: [src/session/artifacts.ts:121-209](), [src/session/artifacts.ts:211-227]()

## Daemon Management

The daemon is managed by `src/daemon/manager.ts`. It handles the lifecycle of the background process that hosts the `sharedCtx`.

*   **Startup**: The `start` function spawns the CLI itself with the `serve` command, detaching the process and redirecting output to `daemon.log` [src/daemon/manager.ts:101-118]().
*   **Health Checks**: The `status` function checks if the PID is alive and attempts a `status` call over the Unix socket/Named Pipe to verify the daemon is responsive [src/daemon/manager.ts:31-80]().
*   **Version Management**: If the CLI version changes, `ensureFreshDaemon` will automatically stop the old daemon and start a new one to prevent protocol mismatches [src/daemon/manager.ts:136-155]().
*   **Cleanup**: Upon `stop`, the system kills the process (SIGTERM then SIGKILL) and removes the `socket`, `pid`, and `version` files [src/daemon/manager.ts:157-193]().

Sources: [src/daemon/manager.ts:31-80](), [src/daemon/manager.ts:82-134](), [src/daemon/manager.ts:157-193]()

---

# Page: MTOP Interception Layer

# MTOP Interception Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/playbooks/add-mtop-capture.md](docs/playbooks/add-mtop-capture.md)
- [src/session/mtop.ts](src/session/mtop.ts)
- [src/session/response-capture.ts](src/session/response-capture.ts)
- [src/session/search-capture.ts](src/session/search-capture.ts)
- [src/session/search-mtop.ts](src/session/search-mtop.ts)
- [tests/mtop.test.ts](tests/mtop.test.ts)
- [tests/response-capture.test.ts](tests/response-capture.test.ts)
- [tests/search-capture.test.ts](tests/search-capture.test.ts)
- [tests/search-mtop.test.ts](tests/search-mtop.test.ts)

</details>



The Mobile Taobao Open Platform (MTOP) interception layer is a specialized subsystem designed to capture, filter, and parse asynchronous network responses from 1688's internal APIs. Because 1688 heavily utilizes JSONP and obfuscated MTOP endpoints for its dynamic content (search results, cart updates, and logistics), the system relies on Playwright's network interception rather than standard DOM scraping for high-fidelity data acquisition.

## Data Acquisition Routes

The system employs three primary strategies for data acquisition, with the MTOP Hijack being the most robust for structured data:

1.  **DOM Scraping**: Used as a fallback or for static content where MTOP data is not available.
2.  **MTOP Hijack**: Intercepting `h5api.m.1688.com` requests. This captures the raw JSON/JSONP payloads before they are rendered by the browser's frontend framework [src/session/search-mtop.ts:3-4]().
3.  **WebSocket/LWP**: Specialized interception for the IM/Inbox system to capture live chat messages.

**Sources**: [docs/playbooks/add-mtop-capture.md:1-10](), [src/session/search-mtop.ts:1-5]()

---

## The Response Capture Lifecycle

The core of the interception layer is the `ResponseCapture` utility. it provides a managed lifecycle for listening to Playwright `response` events, matching specific URLs, and parsing their bodies.

### Implementation Details
The `startResponseCapture` function [src/session/response-capture.ts:64-66]() initializes a stateful listener on a Playwright `Page`. It tracks diagnostics such as `seenCount`, `matchedCount`, and `failureCount` to provide visibility into why a capture might have failed [src/session/response-capture.ts:22-39]().

### Sequence Diagram: Response Capture
This diagram illustrates the interaction between the CLI Command, the Capture Utility, and the Playwright Browser instance.

Title: "Response Capture Lifecycle"
```mermaid
sequenceDiagram
    participant C as "Command Module"
    participant R as "ResponseCapture (src/session/response-capture.ts)"
    participant P as "Playwright Page"
    participant N as "Network (1688 API)"

    C->>R: "startResponseCapture(opts)"
    R->>P: "page.on('response', onResponse)"
    C->>P: "page.click('.search-btn') / action()"
    P->>N: "XHR/Fetch Request"
    N-->>P: "MTOP Response (JSONP)"
    P->>R: "emit('response', resp)"
    
    rect "onResponse logic"
        R->>R: "matches(resp.url())"
        R->>R: "parse(resp.text())"
    end

    R-->>C: "resolveCaptured(data)"
    R->>P: "page.off('response', onResponse)"
    Note over R: "Automatic Disposal"
```
**Sources**: [src/session/response-capture.ts:126-157](), [src/session/response-capture.ts:181-195]()

---

## MTOP Parsing and JSONP Handling

1688 responses typically arrive wrapped in a JSONP callback (e.g., `mtopjsonp1(...)`). The `parseMtopJsonp` utility handles the extraction of the inner JSON object.

*   **Function**: `parseMtopJsonp<T>(text: string): T` [src/session/mtop.ts:1-5]()
*   **Regex Pattern**: `/^mtopjsonp\w+\(([\s\S]*)\)$/` [src/session/mtop.ts:3-3]()
*   **Resilience**: The parser trims surrounding whitespace and falls back to standard `JSON.parse` if the string is not a JSONP callback [src/session/mtop.ts:2-4]().

**Sources**: [src/session/mtop.ts:1-8](), [tests/mtop.test.ts:4-28]()

---

## Search Capture State Machine

The Search subsystem uses a specialized wrapper called `SearchOfferCapture` [src/session/search-capture.ts:79-79](). It is designed to handle the complexity of search results, which may involve multiple pages or different sort orders.

### Capture Configuration
The `SearchOfferCaptureOptions` allows for strict filtering:
*   `requireMethod`: Matches the MTOP method (e.g., `getOfferList`) [src/session/search-capture.ts:156-156]().
*   `requireSortType`: Ensures data matches the requested sort (e.g., `va_price_asc`) [src/session/search-capture.ts:157-157]().
*   `targetPage`: A function returning the expected page number, validated against the `beginPage` parameter in the MTOP request [src/session/search-capture.ts:158-159]().

### Wait Statuses
The capture state machine transitions through the following statuses defined in `SearchOfferCaptureWaitStatus` [src/session/search-capture.ts:43-48]():

| Status | Description |
| :--- | :--- |
| `captured` | At least one valid offer list was successfully parsed [src/session/search-capture.ts:201-201](). |
| `timeout` | The `timeoutMs` was reached without a matching response [src/session/search-capture.ts:208-208](). |
| `blocked` | The `isBlocked` predicate (usually risk control) returned true [src/session/search-capture.ts:202-202](). |
| `browser_closed` | The Playwright page or browser was closed during the wait [src/session/search-capture.ts:200-200](). |

### Entity Mapping: Search Capture
This diagram bridges the conceptual search capture with the specific code entities involved.

Title: "Search Capture Entity Map"
```mermaid
classDiagram
    class "startSearchOfferCapture" {
        +onResponse(resp)
        +wait(opts)
        +diagnostics()
    }
    class "SearchMtopRequestMeta" {
        +appId: string
        +method: string
        +beginPage: number
        +sortType: string
    }
    class "Offer" {
        +offerId: string
        +title: string
        +price: object
        +supplier: object
    }

    "startSearchOfferCapture" ..> "readSearchMtopRequestMeta" : "extracts meta from URL"
    "readSearchMtopRequestMeta" --|> "SearchMtopRequestMeta" : "returns"
    "startSearchOfferCapture" ..> "parseOfferItemsFromMtopText" : "invokes"
    "parseOfferItemsFromMtopText" ..> "mapOffer" : "transforms raw data"
    "mapOffer" --|> "Offer" : "produces"
```
**Sources**: [src/session/search-capture.ts:147-180](), [src/session/search-mtop.ts:6-31](), [src/session/search-mtop.ts:63-68](), [src/session/search-mtop.ts:170-194]()

---

## Diagnostics and Failure Handling

The interception layer maintains a rolling buffer of diagnostics to aid in debugging anti-bot triggers or parsing regressions.

*   **Failure Tracking**: Captures the phase (`match` vs `parse`), the URL, and the error message [src/session/response-capture.ts:9-15]().
*   **Empty Results**: Tracks instances where a response matched the URL pattern but the `parse` function returned no data, often indicating a change in the 1688 API response shape [src/session/response-capture.ts:17-20]().
*   **Metadata Extraction**: The `readSearchMtopRequestMeta` function parses the `data` query parameter from 1688 URLs, which contains a nested JSON string with the `appId` and `params` [src/session/search-mtop.ts:170-194]().

**Sources**: [src/session/response-capture.ts:22-39](), [src/session/search-capture.ts:26-41](), [src/session/search-mtop.ts:170-194]()

---

# Page: Anti-Bot and Risk Control Handling

# Anti-Bot and Risk Control Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/playbooks/debug-risk-control.md](docs/playbooks/debug-risk-control.md)
- [src/commands/search.ts](src/commands/search.ts)
- [src/daemon/throttle.ts](src/daemon/throttle.ts)
- [src/session/locator.ts](src/session/locator.ts)
- [src/session/navigation-guard.ts](src/session/navigation-guard.ts)
- [src/session/page-state.ts](src/session/page-state.ts)
- [src/session/wait.ts](src/session/wait.ts)
- [tests/navigation-guard.test.ts](tests/navigation-guard.test.ts)
- [tests/wait.test.ts](tests/wait.test.ts)

</details>



This page details the multi-layered defense and detection mechanisms used by the `1688-cli` to navigate 1688's Web Application Firewall (WAF) and anti-bot measures. The system combines proactive evasion (jitter, warmups) with reactive detection (navigation guards, page-state classification) and recovery protocols.

## Overview of Defensive Layers

The system employs a defense-in-depth strategy to maintain session longevity and handle challenges gracefully:

1.  **Jitter and Timing Layer**: Prevents robotic timing signatures by injecting random delays between operations.
2.  **Navigation Guard**: A classification engine that monitors every URL change to detect redirects to risk-control or login hosts.
3.  **Page State Detection**: A heuristic-based engine that inspects DOM text and titles for "Slider" or "Rate Limit" indicators.
4.  **Warmup Navigations**: Mimics human entry patterns by visiting the homepage before performing deep searches or API calls.
5.  **Headed Mode Fallback**: Provides a manual escape hatch for users to solve complex visual challenges (like sliders) that automated scripts cannot bypass.

---

## Navigation Guard and Classification

The Navigation Guard acts as a firewall for browser transitions. It classifies URLs into specific buckets to prevent the automation from leaking sensitive data to external domains or getting stuck in infinite redirect loops on risk pages.

### Navigation Classification Logic
The function `classifyNavigation` [src/session/navigation-guard.ts:26-47]() categorizes every URL:

| Kind | Detection Logic | Description |
| :--- | :--- | :--- |
| `risk_control` | Matches `punish` or `x5secdata` | 1688's WAF/Anti-bot challenge page. |
| `login` | Matches `login.1688.com` or `login.taobao.com` | Session expiry or forced authentication. |
| `payment` | Matches `cashier`, `pay`, or `alipay` | Financial transactions (blocked for safety). |
| `1688` | Matches `*.1688.com` or `*.taobao.com` | Allowed operational domains. |
| `external` | Any other host | Unexpected navigation out of the 1688 ecosystem. |

### Safety Enforcement
The system uses `assertSafeNavigation` [src/session/navigation-guard.ts:59-73]() to throw `CliError` exceptions when a dangerous state is reached. For example, any navigation to a `payment` page results in a `PAYMENT_BLOCKED` (Exit 24) error to ensure no automated actions occur on checkout screens without explicit user presence [src/session/navigation-guard.ts:63-72]().

**Sources:**
- [src/session/navigation-guard.ts:26-47]()
- [src/session/navigation-guard.ts:59-73]()
- [tests/navigation-guard.test.ts:1-42]()

---

## Page State Detection Engine

While the Navigation Guard looks at URLs, the `detectPageState` [src/session/page-state.ts:61-86]() utility inspects the actual content of the page. This is critical because 1688 often serves anti-bot challenges on the original URL without a redirect.

### Detection Heuristics
The engine probes the page title and body text using a short-timeout `withTimeout` wrapper [src/session/page-state.ts:67-79]() to avoid hanging if the WAF is stalling the connection.

```mermaid
graph TD
    subgraph "Page State Detection Flow"
    A["detectPageState(page)"] --> B["Probe Title & Text"]
    B --> C["classifyPageState(snapshot)"]
    C --> D{"Matches?"}
    D -- "RISK_TEXT_RE" --> E["'risk_challenge'"]
    D -- "RATE_LIMIT_TEXT_RE" --> F["'rate_limited'"]
    D -- "LOGIN_RE" --> G["'not_logged_in'"]
    D -- "None" --> H["'normal_1688_page'"]
    end
```

**Sources:**
- [src/session/page-state.ts:24-29]()
- [src/session/page-state.ts:61-86]()

---

## Jitter and Timing Layer

To avoid detection by behavioral analysis, the daemon implements a `throttle` function [src/daemon/throttle.ts:10-20](). This ensures that even if a script sends multiple commands in rapid succession, the browser execution is spaced out.

*   **MIN_GAP_MS**: 1200ms (The absolute minimum time between commands) [src/daemon/throttle.ts:7]().
*   **JITTER_MS**: 1800ms (A random variable added to the gap) [src/daemon/throttle.ts:8]().

This creates a "human-like" pause of 1.2 to 3.0 seconds between distinct browser actions.

**Sources:**
- [src/daemon/throttle.ts:1-21]()

---

## Evasion and Recovery Strategies

### Warmup Navigations
Commands like `search` do not navigate directly to the result page. Instead, they perform a `warmup` [src/commands/search.ts:212-222]() by visiting the 1688 homepage first. This populates necessary cookies and helps the session appear as a standard user entry.

### Headed Mode Fallback
When a `risk_challenge` is detected, the system typically exits with a specific code (Exit 4) [docs/playbooks/debug-risk-control.md:5-7](). The CLI instructs the user to rerun the command with the `--headed` flag. 

In headed mode:
1.  The browser window becomes visible.
2.  The `withRecovery` wrapper [src/commands/search.ts:92-120]() allows the user to manually solve the slider.
3.  The script polls for the challenge to disappear before continuing.

### Diagnostic Mode (BB1688_PROBE)
When the environment variable `BB1688_DEBUG` is active, the system captures full page snapshots (HTML and Screenshots) into the `runs/` directory upon any risk detection [src/session/page-state.ts:88-101](). This allows developers to inspect the exact WAF challenge using the `debug` command suite.

**Sources:**
- [src/commands/search.ts:176-176]()
- [src/commands/search.ts:212-222]()
- [src/session/wait.ts:44-60]()
- [docs/playbooks/debug-risk-control.md:1-13]()

---

## Code Entity Map: Anti-Bot Subsystem

This diagram maps the conceptual anti-bot requirements to the specific implementation classes and functions.

```mermaid
graph LR
    subgraph "Natural Language Space"
        R1["'Detect Slider'"]
        R2["'Wait for User'"]
        R3["'Avoid Bot Timing'"]
        R4["'Block Payments'"]
    end

    subgraph "Code Entity Space"
        E1["detectPageState()"]
        E2["waitWithDeadline()"]
        E3["throttle()"]
        E4["assertSafeNavigation()"]
        E5["RISK_TEXT_RE"]
    end

    R1 --> E1
    E1 --> E5
    R2 --> E2
    R3 --> E3
    R4 --> E4

    style E1 font-weight:bold
    style E2 font-weight:bold
    style E3 font-weight:bold
    style E4 font-weight:bold
```

**Sources:**
- [src/session/page-state.ts:61-61]()
- [src/session/wait.ts:44-44]()
- [src/daemon/throttle.ts:10-10]()
- [src/session/navigation-guard.ts:59-59]()

---

# Page: Commands Reference

# Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/JSON_CONTRACTS.md](docs/JSON_CONTRACTS.md)
- [docs/generated/command-index.md](docs/generated/command-index.md)
- [src/cli.ts](src/cli.ts)

</details>



The `1688-cli` provides a comprehensive suite of commands designed to mirror the buyer's journey on the 1688 platform. Commands are exposed via a unified CLI entrypoint in `src/cli.ts` and are categorized into functional domains: Sourcing, Transactional, Communication, and System Management.

### Command Architecture Overview

All commands follow a lazy-loading pattern to minimize startup time. The CLI uses the `commander` library to route requests to specific command modules located in `src/commands/`.

#### Command Mapping to Code
The following diagram illustrates how natural language CLI commands map to their respective implementation files and primary logic entities.

**CLI Command to Code Entity Map**
```mermaid
graph TD
    subgraph "CLI Entrypoint (src/cli.ts)"
        CLI["1688 CLI"]
    end

    subgraph "Sourcing Domain"
        SEARCH["search / research"] --> S_IMP["src/commands/search.ts"]
        OFFER["offer / compare"] --> O_IMP["src/commands/offer.ts"]
        IMG["image-search"] --> I_IMP["src/commands/image-search.ts"]
    end

    subgraph "Transaction Domain"
        CART["cart list/add/remove"] --> C_IMP["src/commands/cart-*.ts"]
        ORDER["order list/get/logistics"] --> OR_IMP["src/commands/order-*.ts"]
        CHECK["checkout prepare/confirm"] --> CH_IMP["src/commands/checkout-*.ts"]
    end

    subgraph "Communication Domain"
        MSG["seller messages/chat/inquire"] --> M_IMP["src/commands/seller-*.ts"]
    end

    subgraph "System Domain"
        DAEMON["daemon start/stop/status"] --> D_IMP["src/session/daemon.ts"]
        DOCTOR["doctor"] --> DOC_IMP["src/commands/doctor.ts"]
    end
```
**Sources:** [src/cli.ts:24-171](), [docs/COMMANDS.md:1-171]()

---

### Sourcing and Research Commands

These commands focus on product discovery and supplier evaluation. They support advanced filtering, batch processing, and "DeepPro" enrichment which fetches full product details for every search result.

*   **Key Commands:** `search`, `research`, `offer`, `image-search`, `similar`, `compare`, `supplier inspect`.
*   **Capabilities:** Multi-keyword research with scoring [docs/COMMANDS.md:13](), image-based sourcing [docs/COMMANDS.md:15](), and detailed supplier trust signal inspection [docs/COMMANDS.md:19]().
*   **Advanced Mode:** The `--deeppro` flag triggers a sequential detail-collection pipeline that bypasses standard daemon health pauses for high-throughput sourcing [docs/COMMANDS.md:40-43]().

For implementation details on the scoring engine and enrichment pipeline, see **[Sourcing and Research Commands](#3.1)**.

**Sources:** [src/cli.ts:45-155](), [docs/COMMANDS.md:6-87]()

---

### Cart and Checkout Commands

This domain handles the transition from sourcing to purchasing. It utilizes MTOP hijacking and UI replay strategies to manage the shopping cart and execute the checkout flow.

*   **Key Commands:** `cart list`, `cart add`, `cart remove`, `checkout prepare`, `checkout confirm`.
*   **Safety:** `checkout confirm` is protected by a mandatory safety protocol and requires explicit approval flags for AI agent execution [docs/COMMANDS.md:118-119]().
*   **Data Integrity:** `cart add` returns specific identifiers like `cartId` and `skuId` to allow reliable programmatic removal or checkout [docs/COMMANDS.md:107-108]().

For details on `goodsParams` rewriting and the checkout safety protocol, see **[Cart and Checkout Commands](#3.2)**.

**Sources:** [src/cli.ts:245-288](), [docs/COMMANDS.md:99-120]()

---

### Order and Logistics Commands

Provides visibility into the fulfillment lifecycle, from payment to final delivery. These commands often involve scanning multiple pages of order history to find specific records.

*   **Key Commands:** `order list`, `order get`, `order logistics`, `shipped`, `stuck`, `fake-shipped`.
*   **Status Filtering:** Supports native 1688 statuses such as `waitsellersend` (Paid) and `waitbuyerreceive` (Shipped) [docs/COMMANDS.md:137-145]().
*   **Anomaly Detection:** The `fake-shipped` command identifies orders where logistics tracking is frozen at "Waiting for pickup" [docs/COMMANDS.md:131]().

For details on MTOP interception and logistics stability detection, see **[Order and Logistics Commands](#3.3)**.

**Sources:** [src/cli.ts:290-348](), [docs/COMMANDS.md:121-145]()

---

### Communication Commands

Handles real-time and asynchronous communication with sellers via the 1688 "Wangwang" IM system.

*   **Key Commands:** `inbox`, `seller messages`, `seller chat`, `seller inquire`.
*   **Watch Mode:** `seller messages --watch` provides a live stream of incoming JSON messages [docs/COMMANDS.md:96-97]().
*   **Contextual Chat:** `seller chat <orderId>` automatically attaches the relevant order card to the conversation [docs/COMMANDS.md:155-156]().

For details on LWP/WebSocket interception and card message decoding, see **[Communication Commands](#3.4)**.

**Sources:** [src/cli.ts:173-243](), [docs/COMMANDS.md:88-98](), [docs/COMMANDS.md:146-157]()

---

### System Management Commands

Commands for managing the CLI environment, daemon lifecycle, and user authentication.

*   **Key Commands:** `login`, `logout`, `whoami`, `doctor`, `daemon`, `profile`, `debug`.
*   **Daemon Lifecycle:** The `daemon` suite controls the background process that manages the shared browser context [docs/COMMANDS.md:167]().
*   **Diagnostics:** `doctor` performs health checks on Chromium, the local filesystem, and daemon connectivity [docs/COMMANDS.md:166]().

For details on profile-scoped state and IPC socket management, see **[System Management Commands](#3.5)**.

**Sources:** [src/cli.ts:31-42](), [src/cli.ts:350-410](), [docs/COMMANDS.md:158-176]()

---

### Global Output Controls

Every command in the CLI supports a set of global flags for shaping output, essential for both human readability and machine integration.

| Flag | Description | Code Reference |
| :--- | :--- | :--- |
| `--json` | Forces structured JSON output. | [src/io/output.ts:6]() |
| `--pretty` | Indents JSON for readability. | [docs/JSON_CONTRACTS.md:10]() |
| `--get <path>` | Extracts a specific field using dot-notation. | [docs/JSON_CONTRACTS.md:11]() |
| `--pick <csv>` | Returns a JSON object with only the selected fields. | [docs/JSON_CONTRACTS.md:13]() |

**Sources:** [docs/COMMANDS.md:177-186](), [docs/JSON_CONTRACTS.md:7-15]()

---

# Page: Sourcing and Research Commands

# Sourcing and Research Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/generated/module-map.md](docs/generated/module-map.md)
- [docs/specs/sourcing-research.md](docs/specs/sourcing-research.md)
- [docs/specs/supplier-inspect.md](docs/specs/supplier-inspect.md)
- [docs/specs/supplier-search.md](docs/specs/supplier-search.md)
- [src/commands/compare.ts](src/commands/compare.ts)
- [src/commands/image-search.ts](src/commands/image-search.ts)
- [src/commands/offer.ts](src/commands/offer.ts)
- [src/commands/research.ts](src/commands/research.ts)
- [src/commands/search.ts](src/commands/search.ts)
- [src/commands/similar.ts](src/commands/similar.ts)
- [src/commands/sourcing-utils.ts](src/commands/sourcing-utils.ts)
- [src/commands/supplier-inspect.ts](src/commands/supplier-inspect.ts)
- [src/commands/supplier-search.ts](src/commands/supplier-search.ts)
- [src/session/recovery.ts](src/session/recovery.ts)
- [src/session/supplier-search.ts](src/session/supplier-search.ts)
- [tests/offer-run.test.ts](tests/offer-run.test.ts)
- [tests/search-deeppro.test.ts](tests/search-deeppro.test.ts)
- [tests/search-options.test.ts](tests/search-options.test.ts)

</details>



The 1688-cli provides a robust suite of commands designed to transform raw 1688 marketplace data into actionable procurement intelligence. These commands are built for a technical audience (AI agents and developers) and prioritize stable JSON output, deterministic filtering, and human-like browsing behavior to minimize risk-control triggers.

## Command Overview

The sourcing subsystem is divided into offer-centric and supplier-centric discovery paths.

| Command | Focus | Primary Data Source |
| :--- | :--- | :--- |
| `search` | Product Discovery | `s.1688.com` keyword search (MTOP) |
| `research` | Market Analysis | Multi-keyword search + scoring + enrichment |
| `offer` | Product Detail | `detail.1688.com` (MTOP & DOM) |
| `image-search` | Visual Discovery | `s.1688.com/youyuan` (Image upload) |
| `similar` | Product Matching | Official "Find Similar" entry points |
| `compare` | Decision Support | Side-by-side offer attribute analysis |
| `supplier search` | Supplier Discovery | `search.1688.com` company search service |
| `supplier inspect` | Supplier Vetting | Factory card and shop metadata |

Sources: `docs/specs/sourcing-research.md:27-101`(), `docs/specs/supplier-search.md:1-13`()

## Search and Enrichment Pipeline

The `search` command implements a multi-stage pipeline that handles encoding, navigation, and data capture.

### GBK Encoding and Navigation
1688's search engine requires keywords to be **GBK percent-encoded**; UTF-8 encoding often results in irrelevant results or "mojibake" [src/commands/search.ts:5-5](). The system uses `encodeGbkPercent` to build the search URL [src/commands/search.ts:199-199]().

### Pagination and Heuristics
*   **Page Size**: 1688 returns 60 offers per page [src/commands/search.ts:183-183]().
*   **Auto-Pagination**: The CLI auto-paginates by clicking the "next" arrow to keep the `pageId` stable within the search context [src/commands/search.ts:177-182]().
*   **Max Pages**: Capped at 10 pages (600 results) to prevent excessive WAF exposure [src/commands/search.ts:184-184]().

### Data Flow: Natural Language to Code Entities

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["'keyword: 雨伞'"]
    B["'sort: best-selling'"]
    C["'max: 100'"]
  end

  subgraph "Code Entity Space (src/commands/search.ts)"
    D["execute()"]
    E["fetchSearch()"]
    F["buildSearchUrl()"]
    G["captureSearchOffersForAction()"]
  end

  subgraph "Network & Capture (src/session/)"
    H["encodeGbkPercent()"]
    I["search-capture.ts"]
    J["search-mtop.ts"]
  end

  A & B & C --> D
  D --> E
  E --> F
  F --> H
  E --> G
  G -.-> I
  I -.-> J
```
Sources: `src/commands/search.ts:88-121`(), `src/commands/search.ts:190-238`(), `src/util/encoding.js:1-10`()

## DeepPro Mode and Batching

The `--deeppro` flag (for `search`) and `--pro` flag (for `offer`) bypass the background daemon to perform **inline enrichment**. This is used when an agent needs full SKU details, attributes, and package information for a set of search results immediately.

### DeepPro Execution Logic
1.  **Initial Search**: Runs a standard search to get `offerId` list.
2.  **Sequential Collection**: Iterates through IDs with a jittered delay (`--deeppro-delay-min/max`) to avoid rate limits [src/commands/search.ts:154-163]().
3.  **Result Merging**: Injects an `OfferResult[]` array into the `deeppro` property of the `SearchResult` object [src/commands/search.ts:66-74]().

### Batching for `offer`
When multiple `offerIds` are provided to the `offer` command, it enters a batch mode that isolates failures. A single bad ID will not crash the entire run; instead, it is recorded in the `failures` array [src/commands/offer.ts:25-33]().

Sources: `src/commands/search.ts:149-164`(), `tests/offer-run.test.ts:62-93`(), `tests/search-deeppro.test.ts:45-93`()

## Sourcing Scoring Engine

The `research` and `supplier research` commands use a weighted scoring engine (0-100) to rank results. The score is a ranking aid, not a truth claim.

| Category | Max Points | Criteria |
| :--- | :--- | :--- |
| **Price** | 25 | Validity and competitiveness of low-end price tier. |
| **Demand** | 25 | Based on turnover and 3-month order counts. |
| **Tenure** | 15 | Years of shop operation (TP years). |
| **Verification** | 15 | Super Factory (+15), Factory (+10), Business (+5). |
| **Organic** | 10 | Points awarded if the result is NOT a P4P (advertisement). |
| **Service** | 10 | Presence of specific service tags/badges. |

Sources: `docs/specs/sourcing-research.md:156-168`(), `docs/specs/supplier-search.md:140-150`()

## Technical Implementation Details

### MTOP Interception and DOM Extraction
The system primarily relies on intercepting Mobile Taobao Open Platform (MTOP) JSONP responses.
*   **Search**: Intercepts `mtop.1688.search.pc.search` [src/session/search-mtop.ts:11-12]().
*   **Offer SKU**: Intercepts `wosc.queryofferskuselectormodel` [src/commands/offer.ts:124-124]().
*   **Fallback**: If MTOP capture fails or is empty, the system triggers DOM extraction heuristics (e.g., `extractOffers(page)`) to scrape visible data from the rendered HTML [src/commands/similar.ts:95-101]().

### Image Search Workflow
The `image-search` command implements a complex multi-page state machine:
1.  **Upload**: Navigates to `youyuan/index.htm` and triggers a `filechooser` event [src/commands/image-search.ts:73-85]().
2.  **ID Extraction**: Waits for the URL to contain an `imageId` parameter after the upload POST completes [src/commands/image-search.ts:101-116]().
3.  **Result Fetching**: Navigates to the result URL and uses `captureSearchOffersForAction` to grab the offer list [src/commands/image-search.ts:122-149]().

### System Recovery Logic
All sourcing commands are wrapped in `withRecovery`. This utility detects specific failure states and applies mitigation strategies:
*   **`risk_challenge`**: Triggers a 4 exit code, prompting the user to run with `--headed` [src/session/recovery.ts:248-250]().
*   **`not_logged_in`**: Detects session expiry and directs to `1688 login` [src/session/recovery.ts:245-247]().
*   **`navigation_timeout`**: Retries the action after a cooldown [src/session/recovery.ts:31-42]().

```mermaid
graph LR
  subgraph "Recovery Logic (src/session/recovery.ts)"
    A["classifyRecoveryFailure()"]
    B["RecoveryDecision"]
    C["withRecovery() Wrapper"]
  end

  subgraph "Page State (src/session/page-state.ts)"
    D["detectPageState()"]
  end

  C --> D
  D -- "PageState" --> A
  A -- "RecoveryFailureKind" --> B
  B -- "Action: retry/fail/pause" --> C
```
Sources: `src/session/recovery.ts:7-70`(), `src/session/recovery.ts:239-260`(), `src/commands/image-search.ts:49-54`()

## Supplier Discovery and Inspection

### Supplier Search
Unlike offer-based discovery, `supplier search` uses the `companySearchBusinessService` endpoint [docs/specs/supplier-search.md:17-22](). It captures the `companyWithOfferLists` payload which includes composite service scores and repeat purchase rates [docs/specs/supplier-search.md:109-113]().

### Supplier Inspect
This command aggregates data from multiple sources to provide a "Factory Card" view:
*   **Identity**: Extracted from `window.context` on the offer page [docs/specs/supplier-inspect.md:30-32]().
*   **Factory Details**: Fetched from `sale.1688.com/factory/card.html` [docs/specs/supplier-inspect.md:33-35]().
*   **Available Offers**: Extracted via DOM heuristics from factory card text (e.g., "共34个商品") [docs/specs/supplier-inspect.md:36-37]().

Sources: `docs/specs/supplier-inspect.md:28-42`(), `docs/specs/supplier-search.md:17-36`()

---

# Page: Cart and Checkout Commands

# Cart and Checkout Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/checkout-and-orders.md](docs/specs/checkout-and-orders.md)
- [src/commands/cart-add.ts](src/commands/cart-add.ts)
- [src/commands/cart-list.ts](src/commands/cart-list.ts)
- [src/commands/cart-remove.ts](src/commands/cart-remove.ts)
- [src/commands/checkout-confirm.ts](src/commands/checkout-confirm.ts)
- [src/commands/checkout-prepare.ts](src/commands/checkout-prepare.ts)
- [src/commands/seller-chat.ts](src/commands/seller-chat.ts)
- [src/session/cart-locators.ts](src/session/cart-locators.ts)
- [src/session/checkout-locators.ts](src/session/checkout-locators.ts)
- [src/session/im-locators.ts](src/session/im-locators.ts)
- [tests/fixtures/cart/addcargo-failed.jsonp](tests/fixtures/cart/addcargo-failed.jsonp)
- [tests/fixtures/cart/addcargo-success.jsonp](tests/fixtures/cart/addcargo-success.jsonp)
- [tests/fixtures/page-state/risk-control.html](tests/fixtures/page-state/risk-control.html)
- [tests/fixtures/search/mtop-offers.jsonp](tests/fixtures/search/mtop-offers.jsonp)
- [tests/locator.test.ts](tests/locator.test.ts)
- [tests/replay-fixtures.test.ts](tests/replay-fixtures.test.ts)

</details>



The Cart and Checkout subsystem provides programmatic access to 1688's transactional flow. It employs a hybrid strategy: **MTOP Hijacking** for precise cart additions, **API Interception** for performant listing, and **UI Replay** for secure checkout and removal.

## Cart Management

### Cart Add (MTOP Hijack Strategy)

The `cart-add` command bypasses complex SKU selection UI by injecting a script that intercepts and rewrites the underlying Mobile Taobao Open Platform (MTOP) request.

1.  **SKU Mapping**: The system first navigates to the offer page and captures the `wosc.queryofferskuselectormodel` API response using `startResponseCapture` [src/commands/cart-add.ts:78-82](). This maps user-provided `skuId` to the internal `specId` required by the purchase service [src/commands/cart-add.ts:101-114]().
2.  **MTOP Hijack**: Before navigation, an init script is installed via `page.addInitScript` [src/commands/cart-add.ts:161-177](). This script wraps `window.lib.mtop.request`.
3.  **Payload Rewriting**: When the user clicks a generic "Add to Cart" button [src/commands/cart-add.ts:243-246](), the hijacked `request` function identifies the `addCargo` or `MtopPurchaseService` call and overwrites the `goodsParams` with the target `specId`, `offerId`, and `quantity` [src/commands/cart-add.ts:192-207]().
4.  **Verification**: The system snapshots the cart before and after the operation to verify the change, handling cases where the server merges quantities into existing rows [src/commands/cart-add.ts:151-156]().

### Cart List (Render API Parsing)

The `cart-list` command uses `startResponseCapture` to intercept the `mtop.1688.buycenter.mtoppurchaseastoreservice.render` API [src/commands/cart-list.ts:46-47]().

*   **Data Source**: The response contains a `model` string which is a JSON-encoded representation of the cart state [src/commands/cart-list.ts:67-71]().
*   **Parsing Logic**: The `parseCart` function processes this model, mapping flat components (e.g., `item_123`, `shop_top_456`) into a structured `CartItem` array [src/commands/cart-list.ts:158-233]().
*   **Precision**: The parser prioritizes `unitPriceCent` and `amountCent` fields for financial accuracy, falling back to string parsing only if necessary [src/commands/cart-list.ts:203-210]().

### Cart Remove (UI Replay)

Unlike `cart-add`, `cart-remove` uses a UI-driven replay strategy. This is because the removal API uses a compressed linkage protocol (Gzip + Base64) within `queryParams`, making hijacking technically prohibitive [src/commands/cart-remove.ts:67-71]().

The flow involves:
1.  Locating the item via `cart-list` [src/commands/cart-remove.ts:56-57]().
2.  Navigating to `cart.1688.com` and clicking the specific row checkbox [src/commands/cart-remove.ts:89-89]().
3.  Triggering the bulk-delete button and confirming the browser dialog [src/commands/cart-remove.ts:94-97]().

**Sources:** [src/commands/cart-add.ts:1-218](), [src/commands/cart-list.ts:1-233](), [src/commands/cart-remove.ts:1-114]()

### Code Entity Space: Cart Logic
| Code Entity | System Name | Role |
| :--- | :--- | :--- |
| `executeCartAdd` | Cart Adder | Manages the MTOP hijack and verification lifecycle. |
| `captureSkuMap` | SKU Resolver | Extracts `specId` from `queryofferskuselectormodel`. |
| `parseCart` | Cart Parser | Transforms raw MTOP model components into `CartItem` objects. |
| `executeCartRemove` | Cart Remover | Replays UI actions to delete items from the cart. |

## Checkout Pipeline

The checkout process is split into two phases to ensure data integrity and user safety.

### Phase 1: Checkout Prepare

The `checkout-prepare` command simulates the transition from cart to the order confirmation page.

*   **Selection**: It opens the cart, unchecks all items, and checks only the requested `cartIds` [src/commands/checkout-prepare.ts:123-130]().
*   **Navigation**: It triggers the "Settlement" (结算) button and waits for the URL to transition to `order.1688.com` [src/commands/checkout-prepare.ts:135-152]().
*   **Data Extraction**: The order preview data is extracted from the `data-source` attribute in the page HTML [src/commands/checkout-prepare.ts:205-208](). This provides final pricing, shipping fees, and address information [src/commands/checkout-prepare.ts:232-260]().

### Phase 2: Checkout Confirm

The `checkout-confirm` command handles the final submission of the order.

*   **Safety Protocol**: Because checkout involves sensitive financial state, the command automatically pauses the background daemon to prevent concurrent browser sessions from interfering with the checkout session [src/commands/checkout-confirm.ts:203-210]().
*   **Agent Mode**: If `--agent` is passed, the command skips the interactive TTY confirmation, assuming the calling AI agent has already secured user authorization [src/commands/checkout-confirm.ts:105-125]().
*   **Interactive Mode**: In standard TTY mode, the CLI renders a preview and requires a `y/N` confirmation before calling `clickSubmitOrderButton` [src/commands/checkout-confirm.ts:162-177]().

### Checkout Data Flow

```mermaid
graph TD
    subgraph "Cart Page"
        A["cartIds Input"] --> B["uncheckAllCartRows()"]
        B --> C["clickCartRowCheckbox(id)"]
        C --> D["clickCartCheckoutButton()"]
    end

    subgraph "Preview Page"
        D --> E["Extract data-source JSON"]
        E --> F["parsePreview()"]
        F --> G{"User/Agent Confirm?"}
    end

    subgraph "Submission"
        G -- "Yes" --> H["clickSubmitOrderButton()"]
        H --> I["Order Success / Order ID"]
    end
```

**Sources:** [src/commands/checkout-prepare.ts:86-260](), [src/commands/checkout-confirm.ts:68-210](), [src/session/checkout-locators.ts:4-18]()

### System Mapping: Checkout Entities
| Logic Space | Code Entity | File |
| :--- | :--- | :--- |
| **Data Parsing** | `parsePreview` | [src/commands/checkout-prepare.ts:204]() |
| **Daemon Locking** | `withDaemonPaused` | [src/commands/checkout-confirm.ts:203]() |
| **UI Interaction** | `clickSubmitOrderButton` | [src/session/checkout-locators.ts:4]() |
| **Verification** | `cartListExecute` | [src/commands/checkout-confirm.ts:73]() |

## Agent Integration and Safety

Checkout commands implement specific protocols for AI agents:
*   **Write-Action Safety**: Commands that result in financial commitment (like `checkout-confirm`) require explicit `--agent` or `--yes` flags [src/commands/checkout-confirm.ts:105-118]().
*   **Exit Codes**: If a requested `cartId` is missing, the system throws a `CliError` with code `12` (`CART_ITEM_NOT_FOUND`) [src/commands/checkout-confirm.ts:78-82]().
*   **Recovery**: Both Cart and Checkout commands are wrapped in `withRecovery` to handle transient browser crashes or network timeouts [src/commands/cart-add.ts:136-141](), [src/commands/checkout-confirm.ts:60-65]().

**Sources:** [src/commands/checkout-confirm.ts:78-141](), [src/commands/cart-add.ts:136-141]()

---

# Page: Order and Logistics Commands

# Order and Logistics Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/order-get.ts](src/commands/order-get.ts)
- [src/commands/order-list.ts](src/commands/order-list.ts)
- [src/commands/order-logistics.ts](src/commands/order-logistics.ts)

</details>



The Order and Logistics subsystem provides high-fidelity access to buyer-side transaction data. It bypasses the limitations of standard DOM scraping by intercepting the Mobile Taobao Open Platform (MTOP) API responses directly from the browser network layer, allowing for precise extraction of order statuses, financial breakdowns, and granular logistics tracking.

## Order List and Retrieval

The `order-list` and `order-get` commands provide the primary interface for viewing transaction history. Because 1688 uses a complex single-page application (SPA) for order management, the CLI navigates to the buyer order page and monitors network traffic for specific MTOP service calls.

### MTOP Interception Logic

The system targets the `mtop.1688.trading.dataline.service` API [src/commands/order-list.ts:109-109](). This API returns a JSON structure containing a nested, stringified JSON result that includes the full order array [src/commands/order-list.ts:133-141]().

**Key Features:**
*   **Status Filtering:** Supports standard 1688 trade statuses: `all`, `waitbuyerpay`, `waitsellersend`, `waitbuyerreceive`, `success`, and `cancel` [src/commands/order-list.ts:97-104]().
*   **Deep Scanning:** Since orders are paginated, `order-get` implements an iterative scanner that traverses multiple pages until the specific `orderId` is found [src/commands/order-get.ts:58-71]().
*   **Data Enrichment:** Extracted `Order` objects include detailed financial fields such as `adjustment` (manual price changes by the seller), `discountAmount`, and `originalAmount` [src/commands/order-list.ts:45-47]().

### Order Data Flow

The following diagram illustrates how a request for order data moves from the CLI to the MTOP interceptor.

**Order Retrieval Flow**
```mermaid
sequenceDiagram
    participant CLI as "order-get (cli.ts)"
    participant CMD as "order-get.ts:executeRaw"
    participant LIST as "order-list.ts:executeRaw"
    participant CAP as "startResponseCapture"
    participant PW as "Playwright Page"

    CLI->>CMD: "orderId, maxScanPages"
    loop "Until orderId found or maxScanPages reached"
        CMD->>LIST: "Fetch Page N"
        LIST->>CAP: "Register MTOP_API_RE matcher"
        LIST->>PW: "goto(ORDER_LIST_URL)"
        PW-->>CAP: "Intercept mtop.1688.trading.dataline.service"
        CAP-->>LIST: "Return parsed RawList"
        LIST-->>CMD: "Return Order[]"
    end
    CMD-->>CLI: "Return single Order object"
```

**Sources:** [src/commands/order-list.ts:106-158](), [src/commands/order-get.ts:54-71]()

---

## Logistics Tracking

The `order-logistics` command retrieves real-time shipping information. Unlike the order list, logistics data often arrives in multiple asynchronous waves as the page lazy-loads tracking information for different items.

### Iterative Scanning and Stability Detection

To find logistics for a specific order, the system performs a "Logistics Scan":
1.  **Iterative Page Loading:** It navigates through the order list pages [src/commands/order-logistics.ts:69-76]().
2.  **Dual Interception:** It listens for both the order list API (to verify the order exists on the page) and the `mtoplgttraceservice.querytrace` API (which contains the actual tracking numbers) [src/commands/order-logistics.ts:44-45]().
3.  **Stability Detection:** Because 1688 may issue multiple `querytrace` calls in batches, the system implements a "quiet period" check. It waits for at least one response and then ensures no new responses have arrived for 1.5 seconds before concluding the data is complete [src/commands/order-logistics.ts:184-206]().

### Carrier and MailNo Extraction

The raw MTOP response often contains the carrier name buried within a `remark` string. The CLI uses a regex pattern `| \s*([^|]+?)承运` to extract the specific carrier (e.g., "中通快递") from the remark field [src/commands/order-logistics.ts:221-224]().

**Logistics System Entities**
```mermaid
graph TD
    subgraph "Code Entity Space"
        OLC["order-logistics.ts"]
        FPL["fetchPageLogistics()"]
        PTR["parseTrace()"]
        MTC["parseMtop()"]
    end

    subgraph "Natural Language / 1688 Concepts"
        TR["Logistics Trace"]
        MN["mailNo (Tracking Number)"]
        CR["Carrier (承运商)"]
        ST["Stability Window"]
    end

    OLC --> FPL
    FPL --> MTC
    FPL -- "Wait 1.5s idle" --> ST
    MTC --> PTR
    PTR -- "Regex Match" --> CR
    PTR --> MN
    PTR --> TR
```

**Sources:** [src/commands/order-logistics.ts:112-213](), [src/commands/order-logistics.ts:221-224]()

---

## Technical Details: Order and Logistics Models

### Data Structures

| Interface | Purpose | Key Fields |
| :--- | :--- | :--- |
| `Order` | Comprehensive record of a transaction | `orderId`, `statusLabel`, `totalAmount`, `adjustment`, `items` |
| `OrderItem` | Individual SKU within an order | `entryId`, `spec`, `quantity`, `unitPrice`, `productNumber` |
| `LogisticsTrace` | Shipping information | `mailNo`, `carrier`, `currentStatus`, `remark` |
| `OrderAction` | Available UI interactions | `name` (e.g., "申请退款"), `url`, `highlight` |

**Sources:** [src/commands/order-list.ts:33-88](), [src/commands/order-logistics.ts:27-33]()

### Specialized Views (Stuck and Fake-Shipped)

The CLI enables detection of common fulfillment issues by analyzing the `Order` and `LogisticsTrace` data:
*   **Stuck Orders:** Orders where `status` is `waitsellersend` beyond the promised shipping window.
*   **Fake-Shipped:** Orders where a `mailNo` exists but the `LogisticsTrace` has no updates or shows "waiting for courier to pick up" for an extended period. These can be identified by inspecting the `remark` and `currentStatus` fields returned by `order-logistics` [src/commands/order-logistics.ts:27-33]().

### Error Handling

The subsystem implements specific exit codes for common order-related failures:
*   **Code 11 (NO_ORDER_DATA):** The order list page loaded, but the MTOP interceptor failed to capture the expected JSON response, often due to a change in the 1688 API or a silent risk-control block [src/commands/order-list.ts:186-196]().
*   **Code 12 (ORDER_NOT_FOUND):** The scanner reached the `maxScanPages` limit without finding the requested `orderId` [src/commands/order-get.ts:72-78]().

**Sources:** [src/commands/order-list.ts:185-196](), [src/commands/order-get.ts:72-78]()

---

# Page: Communication Commands

# Communication Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/seller-im.md](docs/specs/seller-im.md)
- [src/commands/cart-remove.ts](src/commands/cart-remove.ts)
- [src/commands/checkout-confirm.ts](src/commands/checkout-confirm.ts)
- [src/commands/checkout-prepare.ts](src/commands/checkout-prepare.ts)
- [src/commands/inbox.ts](src/commands/inbox.ts)
- [src/commands/login.ts](src/commands/login.ts)
- [src/commands/seller-chat.ts](src/commands/seller-chat.ts)
- [src/commands/seller-inquire.ts](src/commands/seller-inquire.ts)
- [src/commands/seller-messages.ts](src/commands/seller-messages.ts)
- [src/session/im-cards.ts](src/session/im-cards.ts)
- [src/session/im-ws.ts](src/session/im-ws.ts)
- [tests/im-cards.test.ts](tests/im-cards.test.ts)
- [tests/inbox.test.ts](tests/inbox.test.ts)

</details>



This section covers commands and subsystems related to 1688's instant messaging (IM) platform, AliWangWang (旺旺). The CLI facilitates reading the inbox, watching for live messages, and sending scoped inquiries to sellers by combining WebSocket (LWP) interception with DOM automation.

## Overview of Communication Subsystems

The communication layer is built on three pillars:
1.  **WebSocket/LWP Interception**: Captures raw frames from the AliWangWang web client to extract structured message data [src/session/im-ws.ts:17-44]().
2.  **Card Decoding**: A heuristic-based parser that translates complex base64-encoded JSON "cards" (orders, refunds, product recommendations) into human-readable summaries [src/session/im-cards.ts:111-131]().
3.  **Scoped Navigation**: Generates specialized URLs that force 1688 to create server-side conversation contexts for specific orders or offers [src/commands/seller-chat.ts:89-101]().

### Code Entity Mapping: IM Subsystem

The following diagram maps the logical communication flows to the specific code entities responsible for them.

Title: IM Subsystem Code Mapping
```mermaid
graph TD
    subgraph "Capture Layer"
        WS["collectWsFrames (im-ws.ts)"]
        LWP["findLwpResponses (im-ws.ts)"]
    end

    subgraph "Processing Layer"
        DEC["decodeLastMessage (im-cards.ts)"]
        PARSE["parseConversations (inbox.ts)"]
        WS_MSG["parseFromWsFrames (seller-messages.ts)"]
    end

    subgraph "Execution Layer"
        INBOX["inbox.ts"]
        CHAT["seller-chat.ts"]
        WATCH["seller-messages.ts --watch"]
    end

    WS --> LWP
    LWP --> PARSE
    LWP --> WS_MSG
    PARSE --> DEC
    WS_MSG --> DEC
    INBOX --> PARSE
    CHAT --> INBOX
    WATCH --> WS_MSG
```
Sources: [src/session/im-ws.ts:17-73](), [src/session/im-cards.ts:111-131](), [src/commands/inbox.ts:108-166](), [src/commands/seller-messages.ts:181-238]()

---

## Inbox Management (`inbox`)

The `inbox` command retrieves the list of recent conversations. Unlike DOM scraping, it relies on intercepting the `listNewestPagination` LWP (Lightweight Web Protocol) response sent over the WebSocket.

### Pagination Strategy
The IM client returns approximately 20 conversations per page [src/commands/inbox.ts:28-30](). To fetch deeper history, the CLI implements a `scrollImSidebar` strategy:
1.  Locates the `def_cbu_web_im_core` iframe [src/commands/inbox.ts:189-192]().
2.  Dispatches a scroll event to the sidebar container [src/commands/inbox.ts:227-236]().
3.  Waits for the WebSocket frame count to increase for the method `/r/Conversation/listNewestPagination` [src/commands/inbox.ts:212-217]().

### Message Decoding (`im-cards.ts`)
1688 IM uses `contentType` to distinguish message types:
*   `1`: Plain text [src/session/im-cards.ts:115-118]().
*   `101`: Custom cards (Orders, Offers, Refunds) [src/session/im-cards.ts:127-129]().
*   `null`: Archived messages (content stripped by server for messages >12 months old) [src/session/im-cards.ts:122-126]().

For cards, the system decodes `content.custom.data` (Base64 JSON) and `extension.dynamic_msg_content` to extract `orderId`, `offerId`, and `amount` [src/session/im-cards.ts:133-156]().

Sources: [src/commands/inbox.ts:184-224](), [src/session/im-cards.ts:87-109]()

---

## Seller Messaging (`seller-messages`)

The `seller-messages` command provides both historical view and a live "watch" mode for a specific conversation.

### Watch Mode Implementation
When `--watch` is enabled, the command enters a long-polling loop:
1.  It attaches a WebSocket listener to the page [src/session/im-ws.ts:17-44]().
2.  It filters incoming `recv` frames for the method `/r/MessageManager/listUserMessages` [src/commands/seller-messages.ts:211-218]().
3.  New messages are deduped using the server-provided `messageId` and emitted as a live JSON stream [src/commands/seller-messages.ts:228-233]().

### Data Flow: Live Message Interception

Title: WebSocket Message Interception Flow
```mermaid
sequenceDiagram
    participant P as Playwright Page
    participant WS as WebSocket (LWP)
    participant CL as collectWsFrames
    participant SM as seller-messages.ts
    participant DEC as im-cards.ts

    P->>WS: Request /r/MessageManager/listUserMessages
    WS-->>P: Response (Frame with payload)
    CL->>CL: JSON.parse(payload)
    CL->>SM: Push WsFrame to collection
    SM->>SM: findLwpResponses(frames, method)
    SM->>DEC: decodeLastMessage(msg)
    DEC-->>SM: DecodedMessage (kind, preview, extras)
    SM->>STDOUT: emit(Message)
```
Sources: [src/session/im-ws.ts:17-44](), [src/commands/seller-messages.ts:181-238](), [src/session/im-cards.ts:111-131]()

---

## Seller Chat & Inquire (`seller-chat`, `seller-inquire`)

These commands handle outbound communication. The primary challenge is ensuring the conversation is correctly "scoped" so the seller receives context (like which order is being discussed).

### Scoped IM URLs
The CLI bypasses the generic sidebar by constructing URLs with specific parameters that the 1688 IM backend uses to initialize a conversation [src/commands/seller-chat.ts:80-88]():
*   `touid`: The seller's ID with the `cnalichn` prefix.
*   `orderId`: Scopes the chat to a specific transaction; 1688 will automatically render an order card for the seller [src/commands/seller-chat.ts:98-100]().
*   `offerId`: Scopes the chat to a specific product [src/commands/seller-chat.ts:98]().

### Seller Resolution Logic (`seller-inquire`)
The `seller-inquire` command automates the "Pre-sales" flow. It must first resolve a `sellerLoginId` from an `offerId`. It uses a tiered strategy:
1.  **FE_GLOBALS Scrape**: Navigates to the product detail page and extracts `window.FE_GLOBALS.offerLoginId` [src/commands/seller-inquire.ts:147-168]().
2.  **Cart Fallback**: Checks the user's cart to see if the item is already present, which contains the seller's metadata [src/commands/seller-inquire.ts:125-142]().

Once resolved, it dispatches two messages via `seller-chat`: the product URL (to trigger card rendering) followed by the user's question [src/commands/seller-inquire.ts:71-86]().

### Summary of Communication Commands

| Command | Strategy | Key Data Source |
| :--- | :--- | :--- |
| `inbox` | LWP Interception | `/r/Conversation/listNewestPagination` |
| `seller-messages` | LWP + Watch Loop | `/r/MessageManager/listUserMessages` |
| `seller-chat` | Scoped Navigation | `touid`, `orderId`, `offerId` URL params |
| `seller-inquire` | Metadata Scrape + Chat | `window.FE_GLOBALS` on detail page |

Sources: [src/commands/seller-chat.ts:89-101](), [src/commands/seller-inquire.ts:100-144](), [src/commands/inbox.ts:25-26]()

---

# Page: System Management Commands

# System Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [src/commands/debug.ts](src/commands/debug.ts)
- [src/commands/doctor.ts](src/commands/doctor.ts)
- [src/commands/feedback.ts](src/commands/feedback.ts)
- [src/commands/logout.ts](src/commands/logout.ts)
- [src/commands/profile.ts](src/commands/profile.ts)
- [src/commands/whoami.ts](src/commands/whoami.ts)
- [src/session/config.ts](src/session/config.ts)
- [src/session/events.ts](src/session/events.ts)
- [tests/config.test.ts](tests/config.test.ts)
- [tests/debug.test.ts](tests/debug.test.ts)
- [tests/doctor-live.test.ts](tests/doctor-live.test.ts)
- [tests/doctor.test.ts](tests/doctor.test.ts)
- [tests/events.test.ts](tests/events.test.ts)
- [tests/profile.test.ts](tests/profile.test.ts)

</details>



This section details the commands responsible for the operational health, authentication lifecycle, and diagnostic visibility of the 1688-cli. These utilities manage the background daemon, user profiles, session state, and troubleshooting workflows.

## Authentication and Session

The CLI manages user sessions through profile-scoped state files and browser cookies. Authentication is typically initiated via a QR code flow in `1688 login` and cleared via `1688 logout`.

### Login, Logout, and Identity
*   **`whoami`**: Reads the `state.json` file for the active profile to display the `memberId` and `nick` of the currently authenticated user [src/commands/whoami.ts]().
*   **`logout`**: Clears the local session state. If `--yes` is provided, it bypasses the confirmation prompt [src/commands/logout.ts](). This is classified as a "Write-Action" [AGENTS.md:99-99]().
*   **`login`**: Triggers an interactive Playwright session to handle QR code authentication. It is recommended only when a command returns exit code `3` (Login Required) [AGENTS.md:78-83]().

### Session State Data Flow
The system uses a `State` interface to track authentication across restarts.

| Field | Description | Source |
| :--- | :--- | :--- |
| `memberId` | The unique 1688 user ID | [src/session/state.ts]() |
| `nick` | The user's display name/nickname | [src/session/state.ts]() |
| `cookies` | Serialized browser cookies for MTOP requests | [src/session/state.ts]() |

**Sources:** [src/commands/whoami.ts](), [src/commands/logout.ts](), [src/session/state.ts](), [AGENTS.md:78-83]()

---

## Daemon Management

The daemon provides a persistent background process that maintains a shared browser context, significantly reducing command latency by avoiding cold-start Chromium launches.

### Lifecycle Commands
*   **`daemon start`**: Spawns a background process scoped to the current profile. It creates a Unix socket (or named pipe on Windows) for IPC [src/daemon/manager.ts]().
*   **`daemon stop`**: Sends a shutdown signal to the daemon and cleans up the PID file [src/daemon/manager.ts]().
*   **`daemon reload`**: Restarts the daemon to apply configuration changes or clear a hung browser state.
*   **`daemon status`**: Checks if the daemon is reachable via IPC and verifies version compatibility between the CLI and the running background process [src/commands/profile.ts:92-100]().

**Sources:** [src/daemon/manager.ts](), [src/commands/profile.ts:92-100](), [AGENTS.md:75-77]()

---

## Health and Diagnostics (`doctor`)

The `doctor` command performs a multi-point health check to ensure the environment is capable of running the CLI and browser automation.

### Check Categories
1.  **Environment**: Node.js version (>=20), writable `BB1688_HOME` directory [src/commands/doctor.ts:136-184]().
2.  **Dependencies**: Playwright Chromium cache presence [src/commands/doctor.ts:217-235]().
3.  **Profile Integrity**: Checks for stale lock files and valid `state.json` [src/commands/doctor.ts:108-111]().
4.  **Connectivity**: Validates the daemon socket and checks for recent "Risk Control" (slider) events in the log [src/commands/doctor.ts:116-120]().
5.  **Version**: Compares the local version against the latest on NPM via the `checkUpdate` function [src/commands/doctor.ts:44-86]().

### Live Probes
When run with `--live`, the doctor attempts real-time verification of the event log and artifact directory writability [tests/doctor-live.test.ts:37-48]().

**Sources:** [src/commands/doctor.ts:103-134](), [tests/doctor-live.test.ts:37-48](), [src/commands/doctor.ts:44-86]()

---

## Debugging and Event Logs

The CLI implements an observability layer that records every command execution into a `events.jsonl` file.

### Event Lifecycle Implementation
The `src/session/events.ts` module handles the serialization of command execution.

| Entity | Role | Code Pointer |
| :--- | :--- | :--- |
| `CommandEvent` | Interface for a single log entry (ts, requestId, cmd, phase, status) | [src/session/events.ts:9-23]() |
| `startEvent()` | Generates the 'start' phase event | [src/session/events.ts:72-85]() |
| `endEvent()` | Generates the 'end' phase event with `durationMs` | [src/session/events.ts:87-102]() |
| `eventFromError()` | Captures `CliError` details including `pageState` and `artifactDir` | [src/session/events.ts:47-70]() |
| `sanitizeForEvent()` | Redacts sensitive keys like `cookie`, `token`, and `password` | [src/session/events.ts:32-45]() |

### Debug Commands
*   **`debug list`**: Shows a summary of recent requests. Can be filtered with `--failed` [src/commands/debug.ts:26-36]().
*   **`debug last`**: Displays the most recent command summary [src/commands/debug.ts:38-53]().
*   **`debug show <requestId>`**: Detailed view of a specific request, including all its sub-events and the path to its artifact directory (containing screenshots/HTML if the command failed) [src/commands/debug.ts:55-81]().

**Sources:** [src/session/events.ts](), [src/commands/debug.ts](), [tests/debug.test.ts]()

---

## Profile Management

Profiles allow multiple 1688 accounts to be managed on the same machine with complete isolation of cookies, daemon processes, and event logs.

### Inventory and Status
*   **`profile list`**: Scans the `~/.1688/profiles` directory and lists all discovered profiles along with their lock status [src/commands/profile.ts:22-38]().
*   **`profile status <name>`**: Provides a deep-dive into a specific profile, including its filesystem path, login state (`memberId`), and daemon health [src/commands/profile.ts:40-60]().

### Profile Structure Diagram
This diagram bridges the conceptual "Profile" with the physical entities in the `src/session/paths.js` and `src/commands/profile.ts` modules.

```mermaid
graph TD
    subgraph "Profile Entity (src/commands/profile.ts)"
        P["ProfileSummary"]
    end

    subgraph "Filesystem Space (src/session/paths.js)"
        DIR["profilePath() /profiles/{name}"]
        STATE["stateFile() state.json"]
        LOCK["lockFile() .lock"]
        EVENTS["eventsFile() events.jsonl"]
    end

    subgraph "Daemon Space (src/daemon/manager.ts)"
        D["daemonStatus()"]
        SOCK["socketPath()"]
    end

    P -->|reads| DIR
    P -->|checks| LOCK
    P -->|invokes| D
    D -->|probes| SOCK
    DIR --> STATE
    DIR --> EVENTS
```
**Sources:** [src/commands/profile.ts:75-102](), [src/session/paths.js](), [src/daemon/manager.ts]()

---

## Feedback and Bug Reporting

The `feedback` command facilitates issue submission to GitHub while automatically attaching anonymized diagnostic data.

### Feedback Pipeline
1.  **Input Validation**: Ensures the message is at least 5 characters and strips macOS "smart quotes" [src/commands/feedback.ts:54-72]().
2.  **Diagnostics**: Collects OS type, Node version, CLI version, and the last error line from `daemon.log` [src/commands/feedback.ts:35-49]().
3.  **Submission**:
    *   **Browser Flow**: Opens a pre-filled GitHub Issue URL [src/commands/feedback.ts:121-126]().
    *   **Direct Flow (`--submit`)**: Uses the `gh` CLI (`gh issue create`) to post the issue directly if authenticated [src/commands/feedback.ts:160-223]().

### Diagnostics Data Flow
The association between system metadata and the `FeedbackResult`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        MSG["User Message"]
        BUG["Bug Flag"]
    end

    subgraph "Code Entity Space (src/commands/feedback.ts)"
        RUN["run()"]
        LDE["readLastDaemonError()"]
        GH["submitViaGh()"]
    end

    subgraph "System Entities"
        PKG["package.json (version)"]
        OS["node:os (platform/arch)"]
        LOG["daemonLogFile()"]
    end

    MSG --> RUN
    BUG --> RUN
    PKG --> RUN
    OS --> RUN
    LOG --> LDE
    LDE --> RUN
    RUN --> GH
    GH -->|POST| GITHUB["GitHub API / Issues"]
```
**Sources:** [src/commands/feedback.ts](), [src/session/paths.js:15-15]()

---

# Page: Session Subsystems

# Session Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/daemon/client.ts](src/daemon/client.ts)
- [src/session/dispatch.ts](src/session/dispatch.ts)
- [src/session/paths.ts](src/session/paths.ts)

</details>



The `src/session` layer serves as the foundational infrastructure for the `1688-cli`. It provides shared utilities that underpin all commands, including filesystem management, profile-scoped execution routing, event logging, and browser interaction abstractions.

By centralizing these concerns, the session layer ensures that whether a command is executed via the background daemon or as a standalone process, it adheres to the same configuration, security, and observability standards.

### Command Dispatch and Execution

The primary entry point for executing business logic is the `dispatch` function [src/session/dispatch.ts:110-114](). It acts as a router that decides whether to execute a command through a running daemon for speed or "inline" for self-contained or headed operations.

The `dispatch` logic follows this lifecycle:
1.  **Event Initialization**: Generates a `requestId` and logs a `startEvent` to the persistent log [src/session/dispatch.ts:116-120]().
2.  **Daemon Routing**: If not explicitly disabled (via `--headed`, `--no-daemon`, or environment variables), it attempts to contact the profile's daemon [src/session/dispatch.ts:133-161]().
3.  **Automatic Daemon Management**: If the daemon is unreachable or out of date, `dispatch` attempts a one-time start or restart [src/session/dispatch.ts:142-160]().
4.  **Inline Fallback**: If the daemon is unavailable, it pauses any existing daemon to avoid lock contention and executes the command in the current process using `withSession` [src/session/dispatch.ts:179-188]().
5.  **Finalization**: Records the success or failure event [src/session/dispatch.ts:122-131]().

#### Entity Mapping: Dispatcher to Code
The following diagram maps the logical dispatch flow to the internal code entities responsible for session routing.

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["User Command"]
    B["Execution Strategy"]
    C["Shared Profile"]
  end

  subgraph "Code Entity Space"
    A --> D["dispatch()"]
    D --> E["isDaemonReachable()"]
    E -- "Yes" --> F["daemonCall()"]
    E -- "No" --> G["withSession()"]
    G --> H["loadExecutor()"]
    H --> I["REGISTRY"]
  end

  D["src/session/dispatch.ts:110"]
  E["src/daemon/client.ts:10"]
  F["src/daemon/client.ts:41"]
  G["src/session/context.ts:5"]
  I["src/session/dispatch.ts:31"]
```
Sources: [src/session/dispatch.ts:31-195](), [src/daemon/client.ts:10-41]()

---

### Filesystem Layout and Configuration
The CLI operates within a structured home directory (defaulting to `~/.1688`). This directory houses profile-specific runtimes, persistent state, and global configuration.

Key components include:
*   **Profile Isolation**: Each profile (e.g., `default`, `work`) has its own subdirectory containing a `state.json` for cookies and a `.lock` file to prevent concurrent browser access [src/session/paths.ts:24-30]().
*   **Cross-Platform IPC**: On Linux/macOS, the daemon communicates via Unix sockets. On Windows, it uses named pipes with stable hashes to prevent collisions [src/session/paths.ts:36-53]().

For details, see [Filesystem Layout and Configuration](#4.1).

Sources: [src/session/paths.ts:6-100]()

---

### Observability: Events and Artifacts
The session layer maintains a high-fidelity audit trail of every command executed. This is primarily managed through the `events.jsonl` file and command-specific artifact directories.

*   **Event Lifecycle**: Every command generates a `startEvent` and an `endEvent`. Errors are captured as `eventFromError`, which includes stack traces and exit codes [src/session/dispatch.ts:118-131]().
*   **Artifacts**: When a command fails or requires debugging, the system captures page state, including screenshots and raw HTML, stored in the `runs/` directory [src/session/paths.ts:83-85]().

For details, see [Observability: Events, Artifacts, and Debug](#4.2).

Sources: [src/session/dispatch.ts:11-15](), [src/session/paths.ts:83-89]()

---

### Page State and Locators
To handle the complexity of the 1688 web interface, the session layer provides a robust set of Playwright abstractions. These utilities allow commands to interact with the page without worrying about timing issues or anti-bot triggers.

*   **State Detection**: Utilities to classify the current page (e.g., "Login Required", "Risk Control/Slider", "Search Results") [src/session/dispatch.ts:182-186]().
*   **Resilient Interaction**: Deadline-aware waiting and jittered sleeps to mimic human behavior and bypass basic heuristic detection.

For details, see [Page State, Locators, and Wait Utilities](#4.3).

#### Entity Mapping: Page Interaction
This diagram bridges the concept of "interacting with 1688" to the underlying session utilities.

```mermaid
graph LR
  subgraph "Natural Language Space"
    User["Find Product"]
    Verify["Handle Slider"]
  end

  subgraph "Code Entity Space"
    User --> Search["execute()"]
    Search --> Detect["detectPageState()"]
    Detect --> Guard["navigation-guard"]
    Guard --> Wait["waitWithDeadline()"]
  end

  Search["src/commands/search.ts"]
  Wait["src/session/wait.ts"]
```
Sources: [src/session/dispatch.ts:31-100](), [src/session/dispatch.ts:182-188]()

---

# Page: Filesystem Layout and Configuration

# Filesystem Layout and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/profile.ts](src/commands/profile.ts)
- [src/daemon/client.ts](src/daemon/client.ts)
- [src/session/config.ts](src/session/config.ts)
- [src/session/paths.ts](src/session/paths.ts)
- [src/session/state.ts](src/session/state.ts)
- [tests/config.test.ts](tests/config.test.ts)
- [tests/paths.test.ts](tests/paths.test.ts)
- [tests/profile.test.ts](tests/profile.test.ts)

</details>



The `1688-cli` utilizes a structured filesystem layout centered around a home directory (defaulting to `~/.1688/`) to manage multi-profile isolation, daemon lifecycle artifacts, and persistent configuration. This layout is designed for cross-platform compatibility, using specific strategies for Unix sockets and Windows named pipes to facilitate Inter-Process Communication (IPC).

## The Root Directory Structure

The root directory is determined by the `BB1688_HOME` environment variable, falling back to `~/.1688/` [src/session/paths.ts:6-8]().

### Profile Isolation
The system supports multiple isolated sessions via "profiles".
*   **Default Profile**: Operates directly in the root directory [src/session/paths.ts:19-22]().
*   **Named Profiles**: Stored in the `profiles/` subdirectory (e.g., `~/.1688/profiles/work/`) [src/session/paths.ts:10-12]().

### Runtime Artifacts
Each profile maintains its own set of runtime files to manage state and concurrency:

| File | Purpose | Function |
| :--- | :--- | :--- |
| `state.json` | Persistent session data (memberId, nick, login timestamps). | `stateFile()` [src/session/paths.ts:24-26]() |
| `.lock` | A file-based lock to prevent concurrent browser access to the same profile. | `lockFile()` [src/session/paths.ts:28-30]() |
| `daemon.pid` | Stores the Process ID of the background daemon. | `pidFile()` [src/session/paths.ts:71-73]() |
| `daemon.sock` | Unix domain socket for IPC (non-Windows). | `socketPath()` [src/session/paths.ts:32-34]() |
| `daemon.log` | Captured stdout/stderr from the background daemon process. | `daemonLogFile()` [src/session/paths.ts:79-81]() |
| `daemon.version` | Tracks the version of the running daemon to detect stale processes. | `daemonVersionFile()` [src/session/paths.ts:75-77]() |

### Global Artifacts
Certain directories and files are shared across all profiles within a single `BB1688_HOME`:
*   **`runs/`**: Directory for command-specific artifacts like screenshots and HTML dumps [src/session/paths.ts:83-85]().
*   **`events.jsonl`**: A newline-delimited JSON log of all command executions [src/session/paths.ts:87-89]().
*   **`config.json`**: The global application configuration [src/session/paths.ts:91-93]().

**Sources:** `src/session/paths.ts`, `src/session/state.ts`

## Cross-Platform IPC Path Hashing

On Windows, Node.js cannot bind Unix-style filesystem paths for IPC. The CLI uses Named Pipes (`\\.\pipe\...`) instead. To prevent collisions between different users or different `BB1688_HOME` locations, the system implements a stable hashing strategy [src/session/paths.ts:42-49]().

### Implementation Logic
1.  **Root Hash**: A SHA-1 hash of the absolute, lower-cased `BB1688_HOME` path (first 12 chars) [src/session/paths.ts:55-61]().
2.  **Profile Hash**: A SHA-1 hash of the profile name (first 12 chars) [src/session/paths.ts:63-69]().
3.  **Pipe Construction**:
    *   Default: `\\.\pipe\1688-cli-daemon-{rootHash}`
    *   Named Profile: `\\.\pipe\1688-cli-daemon-{rootHash}-{profileHash}`

### Path Resolution Logic
The following diagram illustrates how `socketPathForPlatform` resolves IPC addresses based on the OS and profile name.

**IPC Path Resolution Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["platform: win32 | darwin | linux"]
        B["rootPath (BB1688_HOME)"]
        C["profileName"]
    end

    subgraph "Logic: socketPathForPlatform"
        D{"is win32?"}
        E["rootHash(rootPath)"]
        F["profileHash(profileName)"]
        G{"is default?"}
        H["Unix: path.join(dir, 'daemon.sock')"]
    end

    subgraph "Code Entities"
        I["\\\\.\\pipe\\1688-cli-daemon-{rootHash}"]
        J["\\\\.\\pipe\\1688-cli-daemon-{rootHash}-{profileHash}"]
        K["{rootPath}/daemon.sock"]
        L["{rootPath}/profiles/{name}/daemon.sock"]
    end

    A --> D
    B --> E
    C --> F
    C --> G
    D -- "Yes" --> E
    E --> G
    G -- "Yes" --> I
    G -- "No" --> J
    D -- "No" --> K
    K -- "If profile" --> L
    L -- "Else" --> K
```
**Sources:** `src/session/paths.ts`, `tests/paths.test.ts`

## Configuration Schema (AppConfig)

The `config.json` file allows users to override default behaviors. The schema is defined by the `AppConfig` interface [src/session/config.ts:5-21]().

### Schema Details
*   **`defaultProfile`**: String. The profile to use if `--profile` is omitted.
*   **`timeouts`**: Object containing `searchMtopMs`, `headedVerificationMs`, and `navigationMs` (all non-negative numbers).
*   **`artifacts`**: Object containing `retentionDays`.
*   **`daemon`**: Object containing `headed` (boolean) to force the daemon to run with a visible browser.
*   **`writeActions`**: Object containing `confirmBeforeCheckout` (boolean).

### Validation Pipeline
The configuration undergoes a strict validation process using `validateConfig` [src/session/config.ts:48-70]().
1.  **Type Check**: Ensures the root is a JSON object.
2.  **Key Whitelisting**: Rejects any keys not defined in `OBJECT_KEYS` [src/session/config.ts:23-29]().
3.  **Sub-object Validation**: Uses `validateNumberObject` and `validateBooleanObject` to enforce value types [src/session/config.ts:72-100]().

**Sources:** `src/session/config.ts`, `tests/config.test.ts`

## Profile State and Inventory

The CLI provides commands to inspect the filesystem state of profiles. The `summarizeProfile` function aggregates data from the filesystem, state files, and the active daemon [src/commands/profile.ts:75-102]().

### Profile Summary Lifecycle
The `ProfileSummary` interface bridges filesystem existence with runtime status [src/commands/profile.ts:10-20]().

**Profile Status Aggregation**
```mermaid
graph LR
    subgraph "Filesystem"
        P["profilePath()"]
        L[".lock.lock"]
        S["state.json"]
    end

    subgraph "Daemon Process"
        D["isDaemonReachable()"]
        V["daemon.version"]
    end

    subgraph "Event Log"
        E["events.jsonl"]
    end

    subgraph "Code Entity: summarizeProfile"
        agg["ProfileSummary Object"]
    end

    P -->|exists| agg
    L -->|locked| agg
    S -->|loggedIn| agg
    D -->|running/reachable| agg
    V -->|versionMatches| agg
    E -->|recentRequestId| agg
```

### Key Functions
*   **`list()`**: Scans the `profiles/` directory and emits a list of all discovered profiles and their basic status [src/commands/profile.ts:22-38]().
*   **`status(name)`**: Provides a detailed breakdown of a specific profile, including the `memberId` from `state.json` and PID from the daemon [src/commands/profile.ts:40-60]().
*   **`readState(profile)`**: Reads and parses `state.json`, defaulting to an empty `version: 1` object if the file is missing or invalid [src/session/state.ts:15-25]().

**Sources:** `src/commands/profile.ts`, `src/session/state.ts`, `tests/profile.test.ts`

---

# Page: Observability: Events, Artifacts, and Debug

# Observability: Events, Artifacts, and Debug

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/debug.ts](src/commands/debug.ts)
- [src/session/artifacts.ts](src/session/artifacts.ts)
- [src/session/events.ts](src/session/events.ts)
- [tests/artifacts.test.ts](tests/artifacts.test.ts)
- [tests/debug.test.ts](tests/debug.test.ts)
- [tests/events.test.ts](tests/events.test.ts)

</details>



The 1688-cli provides a robust observability layer designed for both automated AI agents and human developers. It tracks every command execution through a structured event lifecycle, captures rich diagnostic artifacts (screenshots, HTML, network traces) upon failure, and provides a specialized `debug` command suite for inspecting historical execution data.

## CommandEvent Lifecycle

Every CLI command execution is wrapped in an event lifecycle that tracks its progression from initiation to completion or failure. These events are persisted as a stream of JSON objects to a central log file.

### Event Phases and Statuses
- **`start`**: Emitted when a command begins execution [src/session/events.ts:72-85]().
- **`end`**: Emitted upon successful completion [src/session/events.ts:87-102]().
- **`error`**: Emitted when a command fails, capturing the error code and diagnostic metadata [src/session/events.ts:47-70]().

### The Event Structure
The `CommandEvent` interface contains critical fields for observability:
- `requestId`: A unique identifier for the specific execution [src/session/events.ts:11]().
- `durationMs`: The execution time, calculated at the `end` or `error` phase [src/session/events.ts:15]().
- `verification`: A structured object describing states like `login_required` or `risk_control` [src/session/events.ts:20]().
- `artifactDir`: The path to the directory containing failure diagnostics [src/session/events.ts:17]().

### Data Flow: Event Persistence
The following diagram illustrates how events flow from command execution to the filesystem.

**Event Lifecycle and Persistence Flow**
```mermaid
graph TD
    subgraph "Execution Space"
        A["Command Invocation"] --> B["startEvent()"]
        B --> C["Command Logic"]
        C -- "Success" --> D["endEvent()"]
        C -- "Failure" --> E["eventFromError()"]
    end

    subgraph "Storage Layer"
        B & D & E --> F["sanitizeForEvent()"]
        F --> G["appendEvent()"]
        G --> H[("events.jsonl")]
    end

    H --> I["readRecentEvents()"]
    I --> J["summarizeEvents()"]
    J --> K["debug list/show"]
```
Sources: [src/session/events.ts:47-108](), [src/session/events.ts:154-181]()

## JSONL Persistence and Sanitization

Events are stored in `~/.1688/events.jsonl` (or the path defined by `BB1688_HOME`). Each line is a standalone JSON object, allowing for efficient appending and tailing [src/session/events.ts:104-108]().

### Sensitive Data Sanitization
To prevent leaking credentials in logs, the `sanitizeForEvent` function recursively redacts values associated with sensitive keys such as `cookie`, `token`, `password`, `secret`, and `authorization` [src/session/events.ts:30-45](). This is applied automatically before any event is written to disk [src/session/events.ts:107]().

### Event Aggregation
Because a single request produces multiple events (start + end/error), the `summarizeEvents` function groups raw events by `requestId`. It collapses them into a `CommandEventSummary`, which provides a high-level view of the command's final state and total duration [src/session/events.ts:138-181]().

Sources: [src/session/events.ts:30-45](), [src/session/events.ts:104-108](), [src/session/events.ts:154-181]()

## Artifacts and Verification States

When a command fails, the system captures a "Failure Artifact" to enable offline debugging. This process is managed by `captureFailureArtifact` [src/session/artifacts.ts:121-209]().

### Artifact Directory Structure
Artifacts are stored in `~/.1688/runs/<requestId>/`. A typical directory contains:
- `screenshot.png`: A full-page screenshot of the browser at the moment of failure [src/session/artifacts.ts:182-184]().
- `page.html`: The full DOM source [src/session/artifacts.ts:186]().
- `meta.json`: Metadata including the command arguments, error stack, and page state [src/session/artifacts.ts:197-206]().
- `network.json`: (Optional) Captured network requests and HTTP errors [src/session/artifacts.ts:170-178]().
- `response-capture.json`: (Optional) Diagnostics from the MTOP interception layer [src/session/artifacts.ts:190-195]().

### Verification States
The system maps `pageState` detections to high-level `verification` states to help AI agents understand why a command was blocked [src/session/events.ts:188-213]():
- **`login_required`**: Triggered when the `not_logged_in` page state is detected [src/session/events.ts:192-197]().
- **`risk_control`**: Triggered by WAF punishment pages or rate limiting [src/session/events.ts:198-204]().

**Code Entity Mapping: Page State to Verification**
```mermaid
graph LR
    subgraph "Code Entity Space: PageState"
        PS1["'not_logged_in'"]
        PS2["'rate_limited'"]
        PS3["'risk_challenge'"]
    end

    subgraph "Natural Language / Event Space"
        V1["verification: login_required"]
        V2["verification: risk_control"]
    end

    PS1 --> V1
    PS2 --> V2
    PS3 --> V2
    
    subgraph "Implementation: events.ts"
        F1["verificationFromDetails()"]
    end
    
    PS1 & PS2 & PS3 -.-> F1 -.-> V1 & V2
```
Sources: [src/session/artifacts.ts:121-209](), [src/session/events.ts:188-213]()

## Debug Command Suite

The CLI provides a `debug` namespace to interact with the observability data.

### Commands Reference
| Command | Function | Description |
| :--- | :--- | :--- |
| `debug list` | `list()` | Lists recent request summaries. Supports `--failed` and `--limit` [src/commands/debug.ts:26-36](). |
| `debug last` | `last()` | Shows the summary for the most recent request (or last failure) [src/commands/debug.ts:38-53](). |
| `debug show` | `show()` | Detailed view of a specific `requestId`, including event logs and artifact existence [src/commands/debug.ts:55-81](). |

### Implementation Details
The debug commands rely on `readAllEvents` and `summarizeEvents` to process the JSONL log [src/commands/debug.ts:7-11](). When using `debug show`, the system checks for the existence of the artifact directory using `fs.access` to confirm if diagnostics are available for inspection [src/commands/debug.ts:61-62]().

**Debug Entity Relationship**
```mermaid
graph TD
    subgraph "src/commands/debug.ts"
        DL["list()"]
        DA["last()"]
        DS["show()"]
    end

    subgraph "src/session/events.ts"
        RAE["readAllEvents()"]
        SE["summarizeEvents()"]
    end

    DL & DA & DS --> SE
    SE --> RAE
    RAE --> FL[("events.jsonl")]

    DS -- "path.join" --> RD["runsDir()"]
    RD --> AD[("/runs/<requestId>/")]
```
Sources: [src/commands/debug.ts:26-81](), [src/session/events.ts:119-136](), [src/session/paths.ts:5]()

---

# Page: Page State, Locators, and Wait Utilities

# Page State, Locators, and Wait Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/daemon/throttle.ts](src/daemon/throttle.ts)
- [src/session/cart-locators.ts](src/session/cart-locators.ts)
- [src/session/checkout-locators.ts](src/session/checkout-locators.ts)
- [src/session/im-locators.ts](src/session/im-locators.ts)
- [src/session/image-search-locators.ts](src/session/image-search-locators.ts)
- [src/session/locator.ts](src/session/locator.ts)
- [src/session/navigation-guard.ts](src/session/navigation-guard.ts)
- [src/session/offer-locators.ts](src/session/offer-locators.ts)
- [src/session/page-state.ts](src/session/page-state.ts)
- [src/session/search-locators.ts](src/session/search-locators.ts)
- [src/session/wait.ts](src/session/wait.ts)
- [tests/locator.test.ts](tests/locator.test.ts)
- [tests/navigation-guard.test.ts](tests/navigation-guard.test.ts)
- [tests/page-state.test.ts](tests/page-state.test.ts)
- [tests/wait.test.ts](tests/wait.test.ts)

</details>



This section covers the robust interaction layer of `1688-cli`. To handle the dynamic and often hostile DOM environment of 1688.com, the system employs a multi-layered approach to identifying page states, abstracting Playwright locators for resilience, and providing deadline-aware waiting utilities that include anti-bot measures like jitter.

## Page State Classification

The system continuously monitors the state of the browser to detect when a command has encountered a blocker. The `detectPageState` function probes the active page for specific indicators to classify it into one of several functional states.

### Classification Logic
The `classifyPageState` function [src/session/page-state.ts:31-59]() uses URL patterns and DOM text analysis (regex-based) to identify:
*   **`not_logged_in`**: Triggered by login URLs (e.g., `login.1688.com`).
*   **`risk_challenge`**: Triggered by keywords like "滑块" (slider), "验证码" (captcha), or "环境异常" (environment anomaly).
*   **`rate_limited`**: Triggered by keywords like "访问频繁" (frequent access) or "系统繁忙" (system busy).
*   **`normal_1688_page`**: Validated by the presence of the `.1688.com` domain.

### Recovery Hints
When a state other than `normal_1688_page` is detected, the system provides actionable `recoverHint` strings [src/session/page-state.ts:88-101]() to the user or agent, such as suggesting a `login` command or a `--headed` retry for manual slider completion.

**Sources:** [src/session/page-state.ts:1-102](), [tests/page-state.test.ts]()

---

## Stable Locator Abstractions

Directly using Playwright locators on 1688 is brittle due to frequent A/B testing and class name obfuscation. The `locator.ts` module provides a "Stable Locator" pattern that attempts multiple strategies (Role, Text, CSS) in sequence until a usable element is found.

### Locator Flow
The system prefers `getByRole` for accessibility-standard elements, falling back to CSS selectors for legacy components.

| Function | Requirement | Logic |
| :--- | :--- | :--- |
| `findVisible` | Visible | Polls until a candidate is visible in the DOM. |
| `findClickable` | Visible + Enabled | Polls until a candidate is both visible and not disabled. |
| `clickStable` | Actionable | Finds a clickable element and executes `click()`, wrapping errors in `CliError`. |

### Implementation Detail: `findUsable`
The core logic in `findUsable` [src/session/locator.ts:80-119]() iterates through `LocatorCandidate` arrays. For each candidate, it checks `isVisible()` and `isEnabled()` [src/session/locator.ts:45-58](). If found, it automatically calls `scrollIntoViewIfNeeded()` to ensure the element is within the viewport before returning.

### Domain-Specific Locators
The CLI organizes locators by functional domain to keep command logic clean:

*   **Search**: Handles pagination via `.fui-next` [src/session/search-locators.ts:4-26]().
*   **Offer**: Targets SKU quantity inputs (supporting multiple CSS variations) and "Add to Cart" buttons [src/session/offer-locators.ts:5-60]().
*   **Cart**: Uses complex `page.evaluate` scripts to find checkboxes by matching product titles/SKUs within sibling DOM hierarchies [src/session/cart-locators.ts:30-88]().
*   **Checkout**: Targets the "Submit Order" button [src/session/checkout-locators.ts:4-18]().
*   **Image Search**: Handles the file upload and submit buttons [src/session/image-search-locators.ts:4-45]().

**Sources:** [src/session/locator.ts:1-147](), [src/session/cart-locators.ts:1-167](), [src/session/offer-locators.ts:1-61](), [src/session/search-locators.ts:1-27]()

---

## Wait Utilities and Timing

The `src/session/wait.ts` module provides a set of primitives that are "deadline-aware," ensuring that operations do not hang indefinitely and providing remaining time context to polling functions.

### Deadline-Aware Polling
`waitWithDeadline` [src/session/wait.ts:44-60]() is the primary engine for all waiting logic. It calculates a fixed `deadline` and passes the `remainingMs` to the polling function, allowing the probe to adjust its own internal timeouts.

### Jitter and Throttling
To avoid detection as a bot, the daemon utilizes a `throttle` utility [src/daemon/throttle.ts:10-20]() which enforces a `MIN_GAP_MS` (1200ms) between operations of the same type, supplemented by a random `JITTER_MS` (up to 1800ms).

### Code Entity Mapping: Wait Logic
Title: Wait Utility Hierarchy
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Wait for condition"]
        B["Timeout protection"]
        C["Human-like delay"]
    end

    subgraph "Code Entity Space"
        A --> A1["waitWithDeadline()"]
        A1 --> A2["waitUntil()"]
        A1 --> A3["waitForTruthy()"]
        
        B --> B1["withTimeout()"]
        
        C --> C1["sleep()"]
        C --> C2["throttle()"]
    end
    
    A1 -.- D["src/session/wait.ts"]
    C2 -.- E["src/daemon/throttle.ts"]
```
**Sources:** [src/session/wait.ts:1-83](), [src/daemon/throttle.ts:1-21](), [tests/wait.test.ts:1-152]()

---

## Navigation Guard Enforcement

The `navigation-guard.ts` module acts as a security and safety layer, classifying every URL the browser navigates to and blocking prohibited transitions.

### Classification Categories
*   **`1688`**: Allowed domains including `*.1688.com`, `taobao.com`, `alibaba.com`, etc. [src/session/navigation-guard.ts:23-24]().
*   **`risk_control`**: Detection of `punish` hosts or `x5secdata` parameters [src/session/navigation-guard.ts:34-36]().
*   **`payment`**: Detection of `cashier` or `alipay` paths [src/session/navigation-guard.ts:40-42]().
*   **`external`**: Any domain not explicitly allowed.

### Enforcement Layer
The `assertSafeNavigation` function [src/session/navigation-guard.ts:59-73]() is called before critical actions:
1.  **Read Operations**: Allows warnings for external domains but throws `PAYMENT_BLOCKED` (Code 24) if a payment page is reached.
2.  **Write Operations**: Throws `UNEXPECTED_NAVIGATION` (Code 23) for any non-1688 or external domain to prevent automated actions (like clicking) on unintended pages.

### Code Entity Mapping: Navigation Security
Title: Navigation Guard Flow
```mermaid
graph TD
    subgraph "Navigation Logic"
        URL["Target URL"] --> CL["classifyNavigation()"]
        CL --> K["NavigationKind"]
    end

    subgraph "Enforcement (assertSafeNavigation)"
        K --> |"kind: payment"| E1["Throw CliError 24"]
        K --> |"kind: external & write: true"| E2["Throw CliError 23"]
        K --> |"kind: 1688"| OK["Allow Navigation"]
    end

    CL -.- F["src/session/navigation-guard.ts:26"]
    K -.- G["src/session/navigation-guard.ts:3"]
```
**Sources:** [src/session/navigation-guard.ts:1-91](), [tests/navigation-guard.test.ts:1-42]()

---

# Page: JSON Output Contracts

# JSON Output Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/JSON_CONTRACTS.md](docs/JSON_CONTRACTS.md)
- [docs/generated/json-shapes.md](docs/generated/json-shapes.md)
- [src/io/output.ts](src/io/output.ts)
- [tests/output.test.ts](tests/output.test.ts)

</details>



The `1688-cli` provides stable, machine-readable JSON outputs designed for programmatic consumption by scripts, CI/CD pipelines, and AI agents. The system automatically switches to JSON output when `stdout` is not a TTY or when specific environment variables and flags are present.

### Overview of Output Mechanisms

The CLI utilizes a centralized `emit()` pipeline to ensure consistency across all commands. This pipeline handles TTY detection, dot-path filtering via `--get` and `--pick`, and envelope wrapping for robust error handling.

#### Logic Flow: Natural Language to Code Entity Space

The following diagram maps how user intent (flags and environment) translates into the internal state of the `src/io/output.ts` module.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I want JSON in my terminal'"]
        B["'I only need the price field'"]
        C["'I need a standard envelope'"]
        D["'I want indented output'"]
    end

    subgraph "Code Entity Space (src/io/output.ts)"
        A --> |"--json"| E["_forceJson = true"]
        B --> |"--get price"| F["_getPath = 'price'"]
        C --> |"--json-v2"| G["_jsonV2 = true"]
        D --> |"--pretty"| H["_pretty = true"]
        
        E --> I["isJson()"]
        G --> J["isJsonV2()"]
        F --> K["resolve()"]
        H --> L["stringify()"]
    end
```
**Sources:** [src/io/output.ts:19-27](), [src/io/output.ts:54-66](), [src/io/output.ts:68-74]()

---

### Global Output Flags

Every command in the CLI supports a standard set of output flags defined in the `OutputFlags` interface [src/io/output.ts:45-52]().

| Flag | Effect | Code Reference |
| :--- | :--- | :--- |
| `--json` | Forces JSON output even in a TTY. | [src/io/output.ts:132-133]() |
| `--pretty` | Indents JSON by 2 spaces for readability. | [src/io/output.ts:80-82]() |
| `--get <path>` | Prints a single field by dot-path (e.g., `offers[0].price`). | [src/io/output.ts:111-120]() |
| `--pick <paths>` | Returns a JSON object containing only requested comma-separated paths. | [src/io/output.ts:121-129]() |
| `--json-v2` | Wraps the result in a `CommandEnvelope` containing metadata. | [src/io/output.ts:130-131]() |

**Sources:** [docs/COMMANDS.md:179-186](), [src/io/output.ts:107-137]()

---

### The Command Envelope (v2)

For integration with AI agents (e.g., Claude Code), the `--json-v2` flag or `BB1688_JSON_V2=1` environment variable wraps all responses in a `CommandEnvelope<T>`. This ensures that even in failure states, the output is valid JSON with actionable error codes.

```mermaid
classDiagram
    class CommandEnvelope {
        +boolean ok
        +string cmd
        +string requestId
        +number durationMs
        +T data
        +ErrorObject error
        +string artifactDir
    }
    class ErrorObject {
        +string code
        +string message
        +Record details
    }
    CommandEnvelope --> ErrorObject : contains
```

**Sources:** [src/io/output.ts:29-43](), [src/io/output.ts:93-105](), [tests/output.test.ts:52-76]()

---

### Data Contracts by Domain

The CLI exposes complex data structures for sourcing, logistics, and account management. These are defined as TypeScript interfaces and summarized in the generated documentation.

*   **Sourcing:** `OfferResult` includes `priceTiers`, `skus`, and `attributes` [docs/generated/json-shapes.md:46-51]().
*   **Transactions:** `CartItem` [docs/generated/json-shapes.md:12]() and `CheckoutPrepareResult` [docs/generated/json-shapes.md:24]() provide granular pricing and shipping breakdowns.
*   **System:** `DaemonStatus` provides health metrics, browser state, and version matching information [docs/JSON_CONTRACTS.md:28-58]().

For a full list of shapes, see [Data Shapes by Command](#5.2).

---

### Detailed Documentation

For deeper technical implementation details and specific object schemas, refer to the child pages:

#### [Output System Internals](#5.1)
Covers the `emit()` pipeline, the dot-path `resolve()` logic with wildcard support, and how `process.stderr` is used for `info()` logs to keep `stdout` clean for JSON parsing.
*   **Key Files:** `src/io/output.ts`, `tests/output.test.ts`.

#### [Data Shapes by Command](#5.2)
A comprehensive reference of canonical JSON shapes for every command family, including `OfferResult`, `SupplierInspectResult`, `LogisticsTrace`, and `Conversation`.
*   **Key Files:** `docs/JSON_CONTRACTS.md`, `docs/generated/json-shapes.md`.

**Sources:** [docs/JSON_CONTRACTS.md:1-15](), [src/io/output.ts:139-141](), [src/io/output.ts:188-212]()

---

# Page: Output System Internals

# Output System Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/daemon/protocol.ts](src/daemon/protocol.ts)
- [src/io/errors.ts](src/io/errors.ts)
- [src/io/output.ts](src/io/output.ts)
- [src/io/prompt.ts](src/io/prompt.ts)
- [tests/output.test.ts](tests/output.test.ts)

</details>



The 1688-cli features a unified output pipeline designed to serve both human users and automated agents. Every command's `run()` method terminates in a call to `emit()`, which handles data shaping, TTY detection, and dot-path resolution based on global flags and environment variables.

## The `emit()` Pipeline

The core of the output system is the `emit()` function defined in `src/io/output.ts`. It acts as a dispatcher that decides whether to render a human-readable view or a structured data format.

### Data Flow and Decision Logic

The output mode is determined by a combination of TTY detection and global flags. The system prioritizes machine-readable formats when a TTY is not present or when specific flags are invoked.

1.  **TTY Detection**: By default, `jsonModeFromEnv` is set to `true` if `process.stdout.isTTY` is false `[src/io/output.ts:26-27]()`.
2.  **Environment Variables**: `BB1688_JSON=1` forces standard JSON output `[src/io/output.ts:27]()`, while `BB1688_JSON_V2=1` enables the enveloped output format `[src/io/output.ts:56]()`.
3.  **Global Flags**:
    *   `--json`: Forces JSON output even on a TTY `[src/io/output.ts:55]()`.
    *   `--pretty`: Indents JSON output for readability `[src/io/output.ts:81]()`.
    *   `--get <path>`: Extracts a specific value using a dot-path `[src/io/output.ts:111-120]()`.
    *   `--pick <paths>`: Creates a new object containing only the specified paths `[src/io/output.ts:121-129]()`.
    *   `--json-v2`: Wraps the result in a `CommandEnvelope` `[src/io/output.ts:130-131]()`.

### Logic Flow Diagram

This diagram maps the logical branches within `emit()` to the internal state variables and functions.

"emit() Logic Flow"
```mermaid
graph TD
    subgraph "Output Selection Logic"
        START["emit(opts)"] --> GET_CHECK{"_getPath != null?"}
        GET_CHECK -- "Yes" --> RESOLVE["resolve(opts.data, tokens)"]
        RESOLVE --> EMIT_ONE["emitOne(result.value)"]
        
        GET_CHECK -- "No" --> PICK_CHECK{"_pickPaths != null?"}
        PICK_CHECK -- "Yes" --> PICK_LOOP["Loop _pickPaths"]
        PICK_LOOP --> STDOUT_PICK["process.stdout.write(picked)"]
        
        PICK_CHECK -- "No" --> V2_CHECK{"_jsonV2 == true?"}
        V2_CHECK -- "Yes" --> ENVELOPE["makeEnvelope(opts.data)"]
        ENVELOPE --> STDOUT_V2["process.stdout.write(envelope)"]
        
        V2_CHECK -- "No" --> JSON_CHECK{"isJson()?"}
        JSON_CHECK -- "Yes" --> STDOUT_RAW["process.stdout.write(opts.data)"]
        JSON_CHECK -- "No" --> HUMAN["opts.human()"]
    end

    subgraph "Code Entities"
        resolve["src/io/output.ts: resolve()"]
        makeEnvelope["src/io/output.ts: makeEnvelope()"]
        isJson["src/io/output.ts: isJson()"]
    end
```
Sources: `[src/io/output.ts:107-137]()`

## Command Envelope (JSON v2)

For programmatic integrations, particularly AI agents, the CLI provides an enveloped format called `CommandEnvelope`. This ensures that metadata like request IDs, execution duration, and artifact locations are always available alongside the data.

### Envelope Structure

The `CommandEnvelope<T>` interface defines the following fields:

| Field | Type | Description |
| :--- | :--- | :--- |
| `ok` | `boolean` | `true` if the command succeeded, `false` otherwise `[src/io/output.ts:30]()`. |
| `cmd` | `string` | The name of the command executed `[src/io/output.ts:31]()`. |
| `requestId` | `string` | A unique ID for the execution, often generated by the daemon `[src/io/output.ts:32]()`. |
| `durationMs` | `number` | Execution time in milliseconds `[src/io/output.ts:33]()`. |
| `data` | `T` | The actual command result (only present if `ok` is `true`) `[src/io/output.ts:34]()`. |
| `error` | `object` | Error details including `code` and `message` (only if `ok` is `false`) `[src/io/output.ts:35-39]()`. |
| `artifactDir` | `string` | Path to the directory containing screenshots or HTML dumps `[src/io/output.ts:42]()`. |

Sources: `[src/io/output.ts:29-43]()`, `[src/io/output.ts:93-105]()`

## Dot-Path Resolver

The CLI includes a custom internal path resolver that supports nested objects, array indexing, and wildcards.

### Syntax Support
*   **Field Access**: `a.b.c` resolves to `data['a']['b']['c']`.
*   **Index Access**: `arr[0]` resolves to the first element of an array `[src/io/output.ts:147]()`.
*   **Wildcards**: `arr[*].id` resolves to an array containing the `id` field of every element in `arr` `[src/io/output.ts:148]()`.

### Implementation Details
The resolver uses a two-stage process:
1.  **`parsePath(p: string)`**: Tokenizes the string into `PathToken` objects (`field`, `index`, or `wildcard`) `[src/io/output.ts:150-181]()`.
2.  **`resolve(data, tokens)`**: Recursively traverses the data structure. If a `wildcard` is encountered, it maps the remaining tokens over the current array `[src/io/output.ts:188-212]()`.

"Path Resolution Internal Mapping"
```mermaid
classDiagram
    class PathToken {
        <<interface>>
        +type: "field" | "index" | "wildcard"
        +name: string
        +idx: number
    }
    class ResolveResult {
        <<interface>>
        +wildcard: boolean
        +value: unknown
    }
    class PathResolver {
        +parsePath(p: string) PathToken[]
        +resolve(data: unknown, tokens: PathToken[]) ResolveResult
    }
    PathResolver ..> PathToken : produces
    PathResolver ..> ResolveResult : returns
```
Sources: `[src/io/output.ts:145-212]()`

## Stderr Suppression via `info()`

To keep `stdout` clean for JSON parsing, all diagnostic messages, progress updates, and warnings must be routed through the `info()` function.

*   **Behavior**: `info()` writes to `process.stderr` only if the current mode is **not** JSON `[src/io/output.ts:139-141]()`.
*   **Usage**: Used for logging browser status, navigation updates, and human-centric prompts.
*   **Interaction with `confirm()`**: Prompts are always sent to `stderr` to avoid polluting piped data streams `[src/io/prompt.ts:7]()`.

Sources: `[src/io/output.ts:139-141]()`, `[src/io/prompt.ts:3-15]()`

## Error Handling and Exit Codes

When a command fails, the system throws a `CliError`. This error is captured and converted into an error envelope if JSON mode is active.

*   **`CliError`**: Extends `Error` to include an `exitCode`, a stable error `code`, and a `details` object `[src/io/errors.ts:11-19]()`.
*   **Details**: Often includes `artifactDir`, `currentUrl`, and `recoverHint` `[src/io/errors.ts:1-9]()`.
*   **Daemon Protocol**: Errors are serialized into an `ErrResponse` containing the `exitCode` and `message` for IPC communication `[src/daemon/protocol.ts:16-23]()`.

Sources: `[src/io/errors.ts:1-25]()`, `[src/daemon/protocol.ts:16-23]()`

---

# Page: Data Shapes by Command

# Data Shapes by Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/JSON_CONTRACTS.md](docs/JSON_CONTRACTS.md)
- [docs/generated/json-shapes.md](docs/generated/json-shapes.md)
- [docs/generated/module-map.md](docs/generated/module-map.md)
- [src/commands/cart-add.ts](src/commands/cart-add.ts)
- [src/commands/cart-list.ts](src/commands/cart-list.ts)
- [src/commands/inbox.ts](src/commands/inbox.ts)
- [src/commands/offer.ts](src/commands/offer.ts)
- [src/commands/order-list.ts](src/commands/order-list.ts)
- [src/commands/order-logistics.ts](src/commands/order-logistics.ts)
- [src/session/im-cards.ts](src/session/im-cards.ts)
- [src/session/im-ws.ts](src/session/im-ws.ts)
- [tests/im-cards.test.ts](tests/im-cards.test.ts)
- [tests/inbox.test.ts](tests/inbox.test.ts)

</details>



This page defines the canonical JSON structures for the `1688-cli` command suite. These shapes are used for both the standard `--json` output and the advanced `--envelope v2` wrapper used by AI agents.

The system relies on a combination of **MTOP Interception** (capturing internal Mobile Taobao Open Platform API responses) and **DOM Scraping** to populate these models.

## The CommandEnvelope (v2) Wrapper

When using `--envelope v2`, every command response is wrapped in a standard envelope. This provides consistent metadata regardless of the specific command executed.

```json
{
  "ok": true,
  "cmd": "offer",
  "requestId": "1715764561234_abc123",
  "durationMs": 1450,
  "data": { ... },
  "error": null,
  "artifactDir": "/path/to/.1688/runs/..."
}
```

*   **`ok`**: Boolean indicating success.
*   **`cmd`**: The command name executed.
*   **`requestId`**: Unique ID for the execution, matching the directory name in the `runs` folder.
*   **`data`**: The command-specific result (detailed below).
*   **`artifactDir`**: Path to screenshots and raw HTML if the command failed or debug was enabled.

**Sources:** [src/io/output.ts:1-50](), [docs/JSON_CONTRACTS.md:1-15]()

---

## Sourcing and Research

### OfferResult
The `offer` command returns a comprehensive view of a product, including tiered pricing and SKU variants.

| Field | Type | Description |
| :--- | :--- | :--- |
| `offerId` | `string` | The numeric ID of the product. |
| `priceTiers` | `PriceTier[]` | Bulk discount levels (e.g., 1-99 pcs: ¥10, 100+ pcs: ¥8). |
| `skus` | `SkuVariant[]` | Specific variations (color, size) with price and stock. |
| `attributes` | `ProductAttribute[]` | Technical specs (Material, Origin, Brand). |
| `packageInfo` | `SkuPackage[]` | Dimensions (length, width, height) and weight. |

**Mermaid: Offer Data Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Product Title"]
        B["Wholesale Prices"]
        C["Color/Size Options"]
    end

    subgraph "Code Entity Space (src/commands/offer.ts)"
        A --> D["OfferResult.title"]
        B --> E["OfferResult.priceTiers"]
        C --> F["OfferResult.skus"]
        
        E --> E1["PriceTier { minQty, price }"]
        F --> F1["SkuVariant { skuId, specs, price, stock }"]
    end
```

**Sources:** [src/commands/offer.ts:40-122](), [docs/generated/json-shapes.md:46-51]()

### SupplierInspectResult
The `supplier inspect` command provides trust signals and factory verification data.

*   **`tpYears`**: Number of years as a "TrustPass" member.
*   **`medalLevel`**: The supplier's transaction level (e.g., "3A", "5A").
*   **`factoryInspection`**: Boolean indicating if a 3rd party verified the factory premises.

**Sources:** [docs/JSON_CONTRACTS.md:247-283](), [src/commands/supplier-inspect.ts:1-100]()

---

## Cart and Transactions

### CartItem
Used by `cart list`, `cart add`, and `cart remove`.

```ts
export interface CartItem {
  cartId: string;
  offerId: string;
  skuId: string | null;
  productTitle: string;
  skuTitle: string | null;
  quantity: number;
  unitPrice: number;
  amount: number;
  checked: boolean;
  effective: boolean;
  seller: { sellerId: string; name: string | null };
}
```

**Sources:** [src/commands/cart-list.ts:20-37](), [src/commands/cart-add.ts:47-57]()

### Order
The `order list` and `order get` commands return the `Order` shape, which includes complex status labels and tracking IDs.

| Field | Type | Description |
| :--- | :--- | :--- |
| `orderId` | `string` | Unique 1688 order ID. |
| `statusLabel` | `string` | Human-readable status (e.g., "待发货" - Awaiting Shipment). |
| `totalAmount` | `number` | Total price paid including shipping. |
| `items` | `OrderItem[]` | Products within the order. |
| `actions` | `OrderAction[]` | Available UI buttons (e.g., "Apply Refund"). |

**Sources:** [src/commands/order-list.ts:33-62](), [src/commands/order-get.ts:1-50]()

---

## Communication and Logistics

### Conversation
The `inbox` command decodes the WebSocket/LWP stream from the 1688 IM client.

**Mermaid: IM Message Decoding**
```mermaid
graph LR
    subgraph "Network Layer (src/session/im-ws.ts)"
        WS["WebSocket Frame"] --> LWP["LWP Payload"]
    end

    subgraph "Logic Layer (src/session/im-cards.ts)"
        LWP --> DEC["decodeLastMessage()"]
        DEC --> KIND{"MessageKind"}
    end

    subgraph "Output (src/commands/inbox.ts)"
        KIND --> |"101"| CARD["kind: 'card'"]
        KIND --> |"1"| TEXT["kind: 'text'"]
        CARD --> EX["extras: { orderId, imgUrl }"]
    end
```

**Sources:** [src/commands/inbox.ts:51-71](), [src/session/im-ws.ts:9-15](), [src/session/im-cards.ts:1-100]()

### LogisticsTrace
The `order logistics` command scans the order list and intercepts the `querytrace` MTOP API.

*   **`mailNo`**: The tracking number.
*   **`carrier`**: The shipping company (extracted from the `remark` field using regex).
*   **`currentStatus`**: The latest status from the carrier.

**Sources:** [src/commands/order-logistics.ts:27-39](), [src/commands/order-logistics.ts:215-225]()

---

## System Management

### DaemonStatus
Returned by `daemon status` and `doctor`.

```ts
{
  "profile": "default",
  "running": true,
  "pid": 1234,
  "stats": {
    "uptimeMs": 500000,
    "commandCount": 12,
    "browser": {
      "browserAlive": true,
      "pageCount": 2,
      "loggedIn": true
    }
  }
}
```

**Sources:** [docs/JSON_CONTRACTS.md:23-58](), [src/commands/daemon.ts:1-50]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/generated/test-index.md](docs/generated/test-index.md)
- [package.json](package.json)

</details>



The `1688-cli` testing infrastructure is designed to ensure the reliability of browser automation, MTOP (Mobile Taobao Open Platform) response parsing, and CLI output consistency. Given the volatile nature of e-commerce web interfaces, the suite combines fast unit tests, fixture-based replay tests for complex parsers, and live diagnostic tests.

The infrastructure is orchestrated primarily through `vitest` [package.json:62-64](), with a strict "agent-verify" pipeline used to gate releases.

### Test Suite Architecture

The test suite is categorized by its interaction with the environment and the browser.

| Test Category | Tooling | Focus |
|---|---|---|
| **Unit Tests** | `Vitest` | Logic, configuration, path resolution, and CLI output formatting. |
| **Fixture/Replay** | `Vitest` + Local JSON/HTML | Validation of MTOP parsers and DOM scrapers using static snapshots. |
| **Live Diagnostics** | `doctor` command | Real-time health checks of the browser environment and network connectivity. |
| **Verification Pipeline** | `pnpm agent-verify` | Integrated check including types, unit tests, and documentation sync. |

### Component Interaction Map

The following diagram illustrates how the testing infrastructure interacts with the various layers of the codebase, from filesystem sandboxing to parser validation.

**Testing Entity Space Map**
```mermaid
graph TD
    subgraph "Testing Infrastructure"
        AVP["agent-verify pipeline"]
        VT["Vitest Runner"]
        FIX["tests/fixtures/"]
    end

    subgraph "Code Entities"
        DOC["doctor-live.test.ts"]
        REP["replay-fixtures.test.ts"]
        OUT["output.test.ts"]
        CAP["search-capture.test.ts"]
    end

    subgraph "System Targets"
        MTOP["MTOP Parsers"]
        DOM["DOM Locators"]
        CLI["CLI Output (emit)"]
        ENV["BB1688_HOME"]
    end

    AVP --> VT
    VT --> DOC
    VT --> REP
    VT --> OUT
    VT --> CAP

    REP --> FIX
    REP --> MTOP
    CAP --> DOM
    OUT --> CLI
    DOC --> ENV
```
Sources: [package.json:70](), [docs/generated/test-index.md:1-36]()

### Core Testing Pillars

#### 1. Unit Test Patterns
Most tests utilize a sandboxed environment by creating a temporary directory for `BB1688_HOME` using `mkdtemp`. This prevents tests from interfering with the user's actual configuration or session data. Key areas covered include:
*   **CLI Output:** Validating that `--json` and `--get` flags produce the expected schema [docs/generated/test-index.md:21]().
*   **State Management:** Testing recovery logic and session persistence [docs/generated/test-index.md:25,33]().
*   **Navigation Guards:** Ensuring the system correctly identifies risk-control or login redirects [docs/generated/test-index.md:19]().

For details, see [Unit Test Patterns](#6.1).

#### 2. Fixture and Replay System
Because live 1688 pages are dynamic and often gated by anti-bot measures, the system relies heavily on a fixture-based approach for parser development. 
*   **MTOP Fixtures:** JSONP responses from 1688's internal APIs (cart, search, order) are stored as fixtures.
*   **Replay Tests:** The `replay-fixtures.test.ts` file feeds these static files into the system's parsers to ensure data extraction remains accurate without requiring a live browser [docs/generated/test-index.md:26]().

For details, see [Fixture and Replay Tests](#6.2).

#### 3. The Agent-Verify Pipeline
The `agent-verify` script is the primary quality gate for the project. It ensures that the CLI remains compatible with AI agent consumers (like Claude Code) by running a comprehensive battery of checks [package.json:70]():
1.  **Typecheck:** `tsc --noEmit` to ensure type safety.
2.  **Unit Tests:** Execution of all non-live tests.
3.  **Docs Check:** Ensures generated documentation (like the Test Index) is up to date.
4.  **Release Check:** Validates versioning and changelog consistency.

**Pipeline Flow**
```mermaid
graph LR
    "pnpm agent-verify" --> "typecheck"
    "typecheck" --> "test:unit"
    "test:unit" --> "docs-check"
    "docs-check" --> "agent-map-check"
    "agent-map-check" --> "release-check"
```
Sources: [package.json:70]()

### Test Index Reference
The project maintains a generated index of all test files and their focus areas in `docs/generated/test-index.md`. This allows developers to quickly identify which tests cover specific subsystems like `mtop`, `page-state`, or `artifacts` [docs/generated/test-index.md:5-36]().

Sources: [docs/generated/test-index.md:1-36](), [package.json:59-73]()

---

# Page: Unit Test Patterns

# Unit Test Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/debug.ts](src/commands/debug.ts)
- [src/commands/doctor.ts](src/commands/doctor.ts)
- [src/commands/profile.ts](src/commands/profile.ts)
- [src/io/output.ts](src/io/output.ts)
- [src/session/config.ts](src/session/config.ts)
- [src/session/events.ts](src/session/events.ts)
- [src/session/navigation-guard.ts](src/session/navigation-guard.ts)
- [src/session/search-capture.ts](src/session/search-capture.ts)
- [src/session/wait.ts](src/session/wait.ts)
- [tests/config.test.ts](tests/config.test.ts)
- [tests/cookies.test.ts](tests/cookies.test.ts)
- [tests/debug.test.ts](tests/debug.test.ts)
- [tests/doctor-live.test.ts](tests/doctor-live.test.ts)
- [tests/events.test.ts](tests/events.test.ts)
- [tests/navigation-guard.test.ts](tests/navigation-guard.test.ts)
- [tests/output.test.ts](tests/output.test.ts)
- [tests/profile.test.ts](tests/profile.test.ts)
- [tests/recovery.test.ts](tests/recovery.test.ts)
- [tests/search-capture.test.ts](tests/search-capture.test.ts)
- [tests/sourcing-utils.test.ts](tests/sourcing-utils.test.ts)
- [tests/supplier-inspect.test.ts](tests/supplier-inspect.test.ts)
- [tests/supplier-search.test.ts](tests/supplier-search.test.ts)
- [tests/wait.test.ts](tests/wait.test.ts)

</details>



The `1688-cli` test suite utilizes [Vitest](https://vitest.dev/) to ensure the reliability of browser automation, network interception, and data parsing. The infrastructure focuses on sandboxing filesystem operations and mocking Playwright components to achieve high coverage without requiring live browser sessions for every test.

## Test Infrastructure and Sandboxing

To ensure tests do not interfere with the user's actual `BB1688_HOME` directory, all tests involving filesystem operations utilize a sandbox pattern.

### BB1688_HOME Sandbox
Tests use `fs.mkdtemp` within the OS temporary directory to create an isolated environment. This environment is injected via `process.env.BB1688_HOME` before each test and cleaned up afterward.

*   **Implementation**: The `beforeEach` hook creates a unique directory (e.g., `bb1688-debug-`), and `afterEach` recursively removes it [tests/debug.test.ts:15-35]().
*   **Path Resolution**: All session utilities, such as `eventsFile()` and `runsDir()`, respect the `BB1688_HOME` environment variable via the `paths.js` module [src/session/paths.ts:3-12]().

### Standard Output Mocking
Because the CLI relies heavily on `process.stdout.write` for JSON output and human-readable logs, tests spy on and mock `stdout` to verify emitted data.

*   **Spying**: `vi.spyOn(process.stdout, 'write')` captures chunks into a local string variable for assertion [tests/debug.test.ts:21-26]().
*   **JSON Validation**: Captured output is typically parsed with `JSON.parse(stdout)` to validate the `CommandEnvelope` or raw data shapes [tests/debug.test.ts:52-57]().

### Mocking Playwright Entities
For unit tests in `src/session`, full browser launches are avoided by using mock implementations of Playwright's `Page` and `Response` objects.

*   **MockPage**: An `EventEmitter` that simulates Playwright's event-driven architecture, specifically for `response` and `close` events [tests/search-capture.test.ts:10-30]().
*   **MockResponse**: A simple object implementing `url()` and `text()` methods to simulate MTOP network responses [tests/search-capture.test.ts:36-41]().

**Data Flow: Unit Test Sandbox**

```mermaid
graph TD
    subgraph "Vitest Runner"
        A["beforeEach()"] --> B["fs.mkdtemp()"]
        B --> C["Set process.env.BB1688_HOME"]
        C --> D["vi.spyOn(process.stdout)"]
        
        D --> E["Test Execution"]
        
        E --> F["afterEach()"]
        F --> G["fs.rm(tmpHome)"]
        G --> H["Restore stdout spy"]
    end
    
    subgraph "Code Entities"
        E -- "calls" --> I["emit()"]
        I -- "writes to" --> D
        E -- "calls" --> J["appendEvent()"]
        J -- "writes to" --> B
    end
```
*Sources: [tests/debug.test.ts:10-35](), [src/io/output.ts:107-137](), [src/session/events.ts:104-108]()*

## Key Test Patterns by Module

### Search Capture and Interception
Tests for `src/session/search-capture.ts` validate the state machine used to intercept MTOP search results.

*   **Filtering Logic**: Tests verify that `startSearchOfferCapture` correctly ignores responses with mismatched `appId`, `method`, or `targetPage` [tests/search-capture.test.ts:76-103]().
*   **Strategy Validation**: Validates the `keep: 'largest'` strategy by emitting multiple responses and ensuring only the one with the most items is retained [tests/search-capture.test.ts:154-171]().
*   **Wait States**: Ensures the `wait` function correctly returns statuses like `captured`, `timeout`, `blocked`, or `browser_closed` [tests/search-capture.test.ts:173-214]().

### Output and Envelopes
The output system is tested to ensure stability of the JSON contracts consumed by AI agents.

*   **Envelope Wrapping**: Tests verify that `setOutputFlags({ jsonV2: true })` correctly wraps data in a `CommandEnvelope` containing `ok`, `cmd`, and `data` [tests/output.test.ts:37-50]().
*   **Path Resolution**: Validates the internal dot-path resolver used by `--get` and `--pick` flags, including wildcard `[*]` support [src/io/output.ts:145-212]().
*   **Error Shaping**: Ensures `makeEnvelope` correctly transforms `CliError` details into the `error` field of the JSON output [tests/output.test.ts:52-76]().

### Navigation Guard
The `navigation-guard` tests ensure the safety protocol correctly identifies and blocks risky navigations.

*   **Classification**: Tests check that URLs are correctly categorized into `1688`, `login`, `risk_control`, `payment`, or `external` [tests/navigation-guard.test.ts:10-23]().
*   **Write Safety**: Verifies that `assertSafeNavigation` throws a `CliError` when a "write" action (like adding to cart) is attempted on an external or payment domain [tests/navigation-guard.test.ts:37-41]().

### Event Logging and Debug
Tests for `src/session/events.ts` and `src/commands/debug.ts` focus on the observability pipeline.

*   **Sanitization**: Ensures sensitive keys (e.g., `cookie`, `token`) are redacted before being written to the `events.jsonl` file [src/session/events.ts:30-45]().
*   **Summarization**: Validates `summarizeEvents`, which aggregates multiple `CommandEvent` entries (start, end, error) into a single request summary [src/session/events.ts:154-181]().

**Code Entity Mapping: Observability Pipeline**

```mermaid
graph LR
    subgraph "session/events.ts"
        A["startEvent()"] -- "CommandEvent" --> B["appendEvent()"]
        C["endEvent()"] -- "CommandEvent" --> B
        D["eventFromError()"] -- "CommandEvent" --> B
        B -- "JSONL" --> E[("events.jsonl")]
    end
    
    subgraph "commands/debug.ts"
        F["list()"] -- "calls" --> G["readRecentEventSummaries()"]
        H["show()"] -- "calls" --> I["summarizeEvents()"]
        G -- "reads" --> E
        I -- "processes" --> E
    end
```
*Sources: [src/session/events.ts:72-108](), [src/session/events.ts:154-181](), [src/commands/debug.ts:26-81]()*

## Specialized Tests

### Wait Utilities
The `tests/wait.test.ts` file covers the deadline-aware polling logic used throughout the CLI.
*   **withTimeout**: Validates that promises are raced against a timer and return a fallback on timeout [tests/wait.test.ts:19-46]().
*   **waitWithDeadline**: Ensures that the `poll` function receives the `remainingMs` and `attempt` count correctly [tests/wait.test.ts:48-71]().

### Doctor Live Test
The `doctor --live` command is tested in `tests/doctor-live.test.ts` to verify health checks that require environmental state.
*   **Risk Detection**: Tests that `doctor` correctly identifies recent `RISK_CONTROL` events in the log and reports them as a `warn` status [tests/doctor-live.test.ts:49-69]().
*   **Socket Health**: Verifies the logic for checking the availability of the daemon IPC socket [src/commands/doctor.ts:116-120]().

### Recovery and Cookies
*   **Recovery**: Tests the `recovery.ts` logic for handling interrupted browser sessions.
*   **Cookies**: Validates the serialization and deserialization of Playwright cookie sets to the profile's state file.

**Sources:**
*   [src/session/search-capture.ts:70-245]()
*   [tests/search-capture.test.ts:1-226]()
*   [src/io/output.ts:1-137]()
*   [tests/output.test.ts:1-85]()
*   [src/session/events.ts:9-45]()
*   [src/session/events.ts:154-181]()
*   [src/commands/debug.ts:26-81]()
*   [tests/debug.test.ts:1-131]()
*   [src/session/wait.ts:27-60]()
*   [tests/wait.test.ts:19-82]()
*   [src/commands/doctor.ts:103-134]()
*   [tests/doctor-live.test.ts:37-70]()
*   [tests/navigation-guard.test.ts:9-42]()

---

# Page: Fixture and Replay Tests

# Fixture and Replay Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/session/search-mtop.ts](src/session/search-mtop.ts)
- [tests/fixtures/cart/addcargo-failed.jsonp](tests/fixtures/cart/addcargo-failed.jsonp)
- [tests/fixtures/cart/addcargo-success.jsonp](tests/fixtures/cart/addcargo-success.jsonp)
- [tests/fixtures/page-state/risk-control.html](tests/fixtures/page-state/risk-control.html)
- [tests/fixtures/search/mtop-offers.jsonp](tests/fixtures/search/mtop-offers.jsonp)
- [tests/offer-run.test.ts](tests/offer-run.test.ts)
- [tests/replay-fixtures.test.ts](tests/replay-fixtures.test.ts)
- [tests/search-deeppro.test.ts](tests/search-deeppro.test.ts)
- [tests/search-mtop.test.ts](tests/search-mtop.test.ts)
- [tests/search-options.test.ts](tests/search-options.test.ts)

</details>



The `1688-cli` testing infrastructure relies heavily on a "replay" strategy to ensure parser stability without incurring the latency or risk of live network calls to 1688.com. By capturing real MTOP (Mobile Taobao Open Platform) responses and HTML page states as static files in the `tests/fixtures/` directory, the system can validate data extraction logic against known edge cases and anti-bot responses.

## Fixture Directory Structure

The `tests/fixtures/` directory serves as the source of truth for offline testing. It contains three primary categories of data:

| Category | Path | Description |
| :--- | :--- | :--- |
| **Cart** | `tests/fixtures/cart/` | JSONP responses for `addCargo` operations, covering both success and failure (e.g., validation requirements) [tests/fixtures/cart/addcargo-success.jsonp:1-1](), [tests/fixtures/cart/addcargo-failed.jsonp:1-1](). |
| **Search** | `tests/fixtures/search/` | Complex JSONP payloads from the recommendation API used in search commands [tests/fixtures/search/mtop-offers.jsonp:1-1](). |
| **Page State** | `tests/fixtures/page-state/` | HTML snapshots of security challenges, such as WAF/Punish pages [tests/fixtures/page-state/risk-control.html:1-1](). |

### Fixture Entities to Code Entities

The following diagram illustrates how specific fixture files map to the internal parsing functions and interfaces they validate.

**Parser Validation Mapping**
```mermaid
graph TD
    subgraph "Fixture Files (Natural Language Space)"
        A["addcargo-success.jsonp"]
        B["mtop-offers.jsonp"]
        C["risk-control.html"]
    end

    subgraph "Code Entities (Code Space)"
        D["parseMtopJsonp()"]
        E["parseOfferItemsFromMtopText()"]
        F["classifyNavigation()"]
        G["Offer Interface"]
    end

    A --> D
    B --> E
    E --> G
    C --> F
```
**Sources:** [src/session/mtop.ts:1-4](), [src/session/search-mtop.ts:6-31](), [src/session/navigation-guard.ts:6-6](), [tests/replay-fixtures.test.ts:15-54]().

## Replay Test Implementation

The primary entry point for fixture-based validation is `tests/replay-fixtures.test.ts`. This test suite utilizes the `fixture()` helper function to asynchronously load files from the disk and pass them into the CLI's parsing pipeline [tests/replay-fixtures.test.ts:10-12]().

### Data Flow: Fixture to Parser

The data flow ensures that the parsers handle real-world formatting, such as GBK-encoded characters, HTML tags inside JSON strings, and unit suffixes (e.g., "100+").

1.  **File Loading**: `fs.readFile` retrieves the raw string from `tests/fixtures/` [tests/replay-fixtures.test.ts:11-11]().
2.  **JSONP Stripping**: `parseMtopJsonp` removes the `mtopjsonp1(...)` wrapper to extract the raw JSON object [src/session/mtop.ts:4-4](), [tests/replay-fixtures.test.ts:30-35]().
3.  **Mapping**: `mapOffer` transforms the raw `OFFER` items into the internal `Offer` interface, handling sanitization like removing `<font>` tags from titles [src/session/search-mtop.ts:108-168]().
4.  **Assertion**: Vitest's `expect(...).toMatchObject()` verifies that the parsed output matches the expected data contract [tests/replay-fixtures.test.ts:19-26]().

**Fixture Replay Lifecycle**
```mermaid
sequenceDiagram
    participant FS as "tests/fixtures/"
    participant T as "replay-fixtures.test.ts"
    participant P as "search-mtop.ts (Parser)"
    participant V as "Vitest Expect"

    T->>FS: fixture('search', 'mtop-offers.jsonp')
    FS-->>T: Raw JSONP String
    T->>P: parseOfferItemsFromMtopText(text)
    P->>P: parseMtopJsonp()
    P->>P: mapOffer()
    P-->>T: Offer[] Array
    T->>V: toMatchObject(expected)
```
**Sources:** [src/session/search-mtop.ts:196-202](), [tests/replay-fixtures.test.ts:15-27]().

## Key Test Scenarios

### 1. Search Result Normalization
The `mtop-offers.jsonp` fixture contains a complex object with nested data. The test ensures that:
*   HTML tags in titles are stripped [src/session/search-mtop.ts:111-111]().
*   Price strings are converted to numbers [src/session/search-mtop.ts:113-113]().
*   Supplier years and verified statuses (factory, business, superFactory) are correctly boolean-mapped [src/session/search-mtop.ts:146-150]().

### 2. Cart Operation Feedback
The cart fixtures (`addcargo-success.jsonp` and `addcargo-failed.jsonp`) validate that the system can distinguish between a successful addition and a "Risk Control" interception that requires user validation (`FAIL_SYS_USER_VALIDATE`) [tests/fixtures/cart/addcargo-failed.jsonp:1-1](), [tests/replay-fixtures.test.ts:29-39]().

### 3. Navigation Guard Stability
The `risk-control.html` fixture is used to verify that the `classifyNavigation` utility correctly identifies 1688's punish host (`punish.1688.com`). This is critical for the `navigation-guard` layer to pause execution and trigger a slider challenge for the user [tests/replay-fixtures.test.ts:41-46](), [tests/fixtures/page-state/risk-control.html:1-1]().

## Maintenance and Sanitization
Fixtures are manually updated when 1688 changes its MTOP API response structure. To ensure security, all fixtures are sanitized before being committed to the repository:
*   **Cookies/Tokens**: All sensitive headers and session identifiers are removed [tests/replay-fixtures.test.ts:52-52]().
*   **Personal Info**: Member IDs and real names are replaced with "Sample" or "Test" placeholders [tests/fixtures/search/mtop-offers.jsonp:1-1]().

**Sources:**
- `src/session/search-mtop.ts` [1-202]()
- `src/session/mtop.ts` [1-4]()
- `src/session/navigation-guard.ts` [1-10]()
- `tests/replay-fixtures.test.ts` [1-55]()
- `tests/fixtures/search/mtop-offers.jsonp` [1-1]()
- `tests/fixtures/cart/addcargo-success.jsonp` [1-1]()
- `tests/fixtures/cart/addcargo-failed.jsonp` [1-1]()
- `tests/fixtures/page-state/risk-control.html` [1-1]()

---

# Page: Developer Workflows and Tooling

# Developer Workflows and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_zh-CN.md](README_zh-CN.md)
- [docs/WORKFLOW.md](docs/WORKFLOW.md)
- [docs/playbooks/update-cli-release.md](docs/playbooks/update-cli-release.md)
- [docs/records/release-omissions.md](docs/records/release-omissions.md)
- [package.json](package.json)
- [scripts/check_release.mjs](scripts/check_release.mjs)

</details>



This page provides a high-level overview of the development lifecycle for the `1688-cli` project. It covers the build pipeline, release automation, and the standardized workflows used by both humans and AI agents to maintain the codebase.

## Development Lifecycle Overview

The project utilizes a TypeScript-based build system with `pnpm` as the primary package manager. The workflow is designed to ensure high reliability for AI agents (like Claude Code or Codex) while maintaining strict human oversight for sensitive operations like npm publishing and financial transactions.

### Build and Verification Pipeline
The build process transforms TypeScript source code in `src/` into executable JavaScript in `dist/`. A critical part of the pipeline is the "Agent Verification" suite, which ensures that changes do not break the JSON contracts or documentation relied upon by AI integrations.

*   **TypeScript Compilation**: Uses `tsc` to target ES Modules [package.json:61-61]().
*   **Bin Mode Fix**: A custom script `scripts/fix_bin_mode.mjs` ensures the generated `dist/cli.js` has correct execution permissions [package.json:61-61]().
*   **Verification Ladder**: A tiered testing approach starting from unit tests up to full agent context validation [docs/WORKFLOW.md:55-62]().

For detailed script documentation and build internals, see **[Build, Release, and Scripts](#7.1)**.

### Release Process
Releases are governed by a strict checklist to prevent common metadata errors, such as incorrect README selection by npm or missing CHANGELOG entries.

*   **Automated Gates**: `scripts/check_release.mjs` validates that the `package.json` version matches the latest `CHANGELOG.md` entry and prevents "README collision" where translated files might override the primary English README [scripts/check_release.mjs:24-49]().
*   **Human-in-the-loop**: While agents can prepare releases and tags, the actual `npm publish` command must be executed by a human [docs/playbooks/update-cli-release.md:37-39]().

For the full release checklist and versioning rules, see **[Build, Release, and Scripts](#7.1)**.

## Tooling and Automation Map

The following diagram illustrates how development scripts interact with the codebase entities to produce build artifacts and release candidates.

### Build and Release Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language / Intent"
        A["'pnpm build'"]
        B["'pnpm release-check'"]
        C["'pnpm agent-verify'"]
    end

    subgraph "Code Entity Space (Scripts & Logic)"
        S1["scripts/fix_bin_mode.mjs"]
        S2["scripts/check_release.mjs"]
        S3["scripts/generate_agent_context.mjs"]
        P1["package.json scripts"]
    end

    subgraph "Code Entity Space (Sources)"
        SRC["src/cli.ts"]
        META["CHANGELOG.md"]
        DOCS["docs/"]
    end

    subgraph "Artifacts"
        DIST["dist/cli.js"]
        AC["AGENTS.md (Context)"]
    end

    A --> P1
    P1 --> S1
    S1 --> DIST
    
    B --> S2
    S2 -- "validates" --> META
    S2 -- "validates" --> SRC

    C --> S3
    S3 -- "aggregates" --> DOCS
    S3 --> AC
```
**Sources:** [package.json:59-72](), [scripts/check_release.mjs:20-25](), [docs/WORKFLOW.md:55-62]()

## Standard Operating Procedures (SOPs)

The project maintains "Playbooks" and "Exec Plans" to standardize complex tasks. This ensures consistency regardless of whether a human or an agent is performing the work.

### Playbooks
Playbooks are step-by-step guides for recurring technical tasks. They include:
*   **New Command Addition**: Standardizes the registration in `src/cli.ts` and the use of the `emit()` pipeline.
*   **Risk Control Debugging**: Procedures for analyzing `BB1688_PROBE` logs and browser artifacts.
*   **Release Management**: The `update-cli-release.md` playbook used to sync tags and npm versions.

### Exec Plans
For long-running architectural changes, the project uses `docs/exec-plans/`. These documents track:
*   **Active Plans**: Ongoing migrations (e.g., moving to a new MTOP interception strategy).
*   **Completed Plans**: Historical context for major design decisions.
*   **Tech Debt**: A dedicated tracker for deferred maintenance.

For the full list of procedures, see **[Playbooks and Exec Plans](#7.2)**.

## Verification and Safety Gates

Before any code is merged or released, it must pass the `agent-verify` ladder. This prevents regressions in the specialized AI-agent interface.

### The Verification Ladder
| Level | Command | Purpose |
| :--- | :--- | :--- |
| **1. Unit** | `pnpm test:unit` | Validates parsers, utilities, and logic without a browser. |
| **2. Context** | `pnpm docs-check` | Ensures `AGENTS.md` and generated docs are in sync with code. |
| **3. Release** | `pnpm release-check` | Validates versioning, changelogs, and npm metadata. |
| **4. Integration** | `pnpm agent-verify` | The "Master Gate" combining all checks above. |

### Workflow State Machine
```mermaid
graph TD
    START["Start Task"] --> PLAN["Create/Update ExecPlan"]
    PLAN --> CODE["Implement Slice"]
    CODE --> TEST["pnpm test:unit"]
    TEST --> DOCS["pnpm agent-context"]
    DOCS --> VERIFY["pnpm agent-verify"]
    VERIFY --> RELEASE["Release Playbook"]
    
    subgraph "Safety Boundaries"
        SB1["Human Approval: Orders"]
        SB2["Human Approval: npm publish"]
    end
    
    RELEASE -.-> SB2
```
**Sources:** [docs/WORKFLOW.md:9-14](), [docs/WORKFLOW.md:55-62](), [docs/WORKFLOW.md:97-108]()

## Child Pages
*   **[Build, Release, and Scripts](#7.1)**: Deep dive into the TypeScript build process, `check_release.mjs` logic, and documentation generation.
*   **[Playbooks and Exec Plans](#7.2)**: Collection of developer guides for adding commands, debugging, and managing the project roadmap.

---

# Page: Build, Release, and Scripts

# Build, Release, and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.nvmrc](.nvmrc)
- [LICENSE](LICENSE)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/records/release-omissions.md](docs/records/release-omissions.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/check_release.mjs](scripts/check_release.mjs)
- [scripts/fix_bin_mode.mjs](scripts/fix_bin_mode.mjs)
- [scripts/generate_agent_context.mjs](scripts/generate_agent_context.mjs)
- [scripts/probe2.mjs](scripts/probe2.mjs)
- [scripts/probe3.mjs](scripts/probe3.mjs)
- [tsconfig.json](tsconfig.json)

</details>



This section details the development lifecycle, build pipeline, and release validation gates for the `1688-cli`. The project utilizes a strict verification pipeline to ensure that both human users and AI agents (like Claude Code or Codex) receive stable, versioned, and well-documented outputs.

## Build Pipeline

The build process transforms TypeScript source code into a distributed Node.js package. It consists of standard compilation followed by a platform-specific permission fix.

### TypeScript Compilation
The project uses `tsc` to compile files from `src/` into the `dist/` directory as ES modules. The configuration is managed via `tsconfig.json` [package.json:61]().

### Bin Mode Fix (`fix_bin_mode.mjs`)
Because the CLI is intended to be installed globally and executed via the `1688` command, the entry point `dist/cli.js` must have the correct execution permissions on Unix-like systems. The `scripts/fix_bin_mode.mjs` script handles this post-compilation [package.json:61]().

- **Function**: `fixBinMode()` [scripts/fix_bin_mode.mjs:5-14]()
- **Logic**: If the platform is not `win32`, it applies `chmod 0o755` to the target binary [scripts/fix_bin_mode.mjs:9-13]().

### Build and Release Entity Map
The following diagram maps the build and release scripts to their primary functions within the codebase.

Title: Build and Release Script Mapping
```mermaid
graph TD
    subgraph "Scripts Space"
        S1["fix_bin_mode.mjs"]
        S2["check_release.mjs"]
        S3["generate_agent_context.mjs"]
        S4["check_agent_map.mjs"]
    end

    subgraph "Code & Process Space"
        C1["dist/cli.js (Executable)"]
        C2["CHANGELOG.md & package.json"]
        C3["docs/generated/ (Agent Docs)"]
        C4["NPM Publish Gate"]
    end

    S1 -- "sets chmod 755" --> C1
    S2 -- "validates version sync" --> C2
    S2 -- "prevents README collision" --> C4
    S3 -- "extracts interfaces/commands" --> C3
    S4 -- "verifies AGENTS.md sync" --> C3
```
**Sources:** [scripts/fix_bin_mode.mjs:5-14](), [scripts/check_release.mjs:24-54](), [scripts/generate_agent_context.mjs:59-105](), [package.json:61-71]()

---

## PNPM Scripts Reference

The `package.json` defines several scripts for development and verification [package.json:59-73]().

| Script | Command | Purpose |
|---|---|---|
| `dev` | `tsx src/cli.ts` | Run the CLI directly from source for rapid development. |
| `build` | `tsc && node fix_bin_mode.mjs` | Compile and set executable permissions. |
| `agent-context` | `node generate_agent_context.mjs` | Generates technical documentation for AI agents. |
| `agent-verify` | `pnpm typecheck && pnpm test:unit && ...` | Full CI-style suite for verifying agent readiness. |
| `release-check` | `node check_release.mjs` | Validation gates for versioning and metadata. |
| `docs-check` | `node generate_agent_context.mjs --check` | Fails if generated docs are out of sync with source. |

**Sources:** [package.json:59-73]()

---

## Agent Context Pipeline

The `generate_agent_context.mjs` script is a core utility that bridges the gap between the TypeScript source code and the documentation consumed by AI agents.

### Data Flow
The script performs a heuristic analysis of the `src/` directory to generate Markdown files in `docs/generated/` [scripts/generate_agent_context.mjs:6-7]().

1.  **Command Indexing**: Scans `src/cli.ts` using Regex to identify all registered commands, their arguments, options, and descriptions [scripts/generate_agent_context.mjs:59-94]().
2.  **Module Mapping**: Walks the `src/` and `tests/` directories to create a map of source files to their corresponding test coverage [scripts/generate_agent_context.mjs:107-147]().
3.  **Interface Extraction**: Parses `.ts` files to extract `export interface` definitions related to `Result`, `Offer`, or `Order` to document JSON shapes [scripts/generate_agent_context.mjs:168-198]().

Title: generate_agent_context.mjs Data Flow
```mermaid
flowchart LR
    SRC["src/cli.ts"] -- "Regex Parse" --> CMD["Command Index"]
    DIR["src/ & tests/"] -- "File Walk" --> MAP["Module Map"]
    TS["src/**/*.ts"] -- "Interface Extract" --> JSON["JSON Shapes"]
    
    CMD --> DOCS["docs/generated/*.md"]
    MAP --> DOCS
    JSON --> DOCS
```
**Sources:** [scripts/generate_agent_context.mjs:59-206]()

---

## Release Validation Gates

The `check_release.mjs` script acts as a hard gate to prevent common release errors, such as missing changelog entries or incorrect README selection by npm [scripts/check_release.mjs:24-54]().

### Validation Checks
- **Version Sync**: Ensures that `CHANGELOG.md` contains a heading matching the current `version` in `package.json` [scripts/check_release.mjs:24-30]().
- **File Inclusion**: Verifies that `CHANGELOG.md` is included in the `files` array of `package.json` [scripts/check_release.mjs:32-34]().
- **README Collision Prevention**: Checks for root files matching `README.*` (e.g., `README.zh-CN.md`). If found, it forces a rename to `README_zh-CN.md` to prevent npm from accidentally selecting a non-English README as the primary package page [scripts/check_release.mjs:40-49]().

### Historical Context
These gates were implemented following specific release omissions [docs/records/release-omissions.md:1-4]():
- **0.1.46**: npm displayed the Chinese README because `README.zh-CN.md` matched npm's default selector [docs/records/release-omissions.md:5-17]().
- **0.1.42**: The package was published without an updated `CHANGELOG.md` entry [docs/records/release-omissions.md:32-42]().

**Sources:** [scripts/check_release.mjs:1-57](), [docs/records/release-omissions.md:1-62](), [package.json:69-71]()

---

# Page: Playbooks and Exec Plans

# Playbooks and Exec Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/WORKFLOW.md](docs/WORKFLOW.md)
- [docs/exec-plans/tech-debt-tracker.md](docs/exec-plans/tech-debt-tracker.md)
- [docs/playbooks/add-command.md](docs/playbooks/add-command.md)
- [docs/playbooks/add-mtop-capture.md](docs/playbooks/add-mtop-capture.md)
- [docs/playbooks/amazon-fba-sourcing.md](docs/playbooks/amazon-fba-sourcing.md)
- [docs/playbooks/change-json-output.md](docs/playbooks/change-json-output.md)
- [docs/playbooks/debug-risk-control.md](docs/playbooks/debug-risk-control.md)
- [docs/playbooks/update-cli-release.md](docs/playbooks/update-cli-release.md)
- [docs/specs/index.md](docs/specs/index.md)
- [scripts/check_agent_map.mjs](scripts/check_agent_map.mjs)

</details>



This page provides technical playbooks for developers and AI agents to perform common tasks within the `1688-cli` codebase. It also outlines the execution planning system used to track long-running work and technical debt.

## Developer Playbooks

These playbooks define the standard operating procedures for modifying the system. They ensure that changes remain consistent with the architecture, safety protocols, and JSON contracts.

### Adding a New Command
To add a new command to the CLI, follow the routing and dispatch lifecycle:

1.  **Commander Surface**: Register the command, its flags, and description in `src/cli.ts` [src/cli.ts:1-30]().
2.  **Module Creation**: Create or update the owning module in `src/commands/`.
3.  **Separation of Concerns**: Keep CLI argument parsing in the `run(opts)` function and browser/session logic in `execute(ctx, args)` [docs/playbooks/add-command.md:5-6]().
4.  **Daemon Dispatch**: If the command requires shared session state, wire the dispatch logic in `src/session/dispatch.ts` [docs/playbooks/add-command.md:7-8]().
5.  **Output Consistency**: Use the `emit({ human, data })` pipeline to maintain compatibility with `--json` and TTY modes [docs/playbooks/add-command.md:9-9]().
6.  **Verification**: Add deterministic tests and update `docs/COMMANDS.md` and `docs/JSON_CONTRACTS.md` [docs/playbooks/add-command.md:10-13]().

### Adding an MTOP Capture
MTOP (Mobile Taobao Open Platform) interception is the primary method for obtaining structured data.

1.  **Signal Identification**: Identify the stable endpoint, method, or `appId` via browser inspection [docs/playbooks/add-mtop-capture.md:1-2]().
2.  **Parsing Logic**: Implement parsing in `src/session/` for shared utilities or within the specific command module [docs/playbooks/add-mtop-capture.md:3-3]().
3.  **Fixtures**: Save sanitized JSONP payloads as fixtures in `tests/fixtures/` to enable offline testing [docs/playbooks/add-mtop-capture.md:4-4]().
4.  **Error Handling**: Return `CliError` for specific failure modes like login redirects or risk control [docs/playbooks/add-mtop-capture.md:5-5]().

### Changing JSON Output
The CLI guarantees stable JSON contracts for agent consumption.

1.  **Interface Stability**: Identify the result interface in `src/commands/*`. Always prefer additive changes [docs/playbooks/change-json-output.md:1-2]().
2.  **Machine First**: Update the human-readable text rendering only after ensuring the `data` object in `emit()` is correct [docs/playbooks/change-json-output.md:3-3]().
3.  **Documentation**: Update `docs/JSON_CONTRACTS.md` and run `pnpm agent-context` to refresh the AI agent's knowledge base [docs/playbooks/change-json-output.md:5-6]().

### Debugging Risk Control
When 1688 triggers anti-bot measures (sliders, login redirects):

1.  **Classification**: Determine if the failure is a `login_required` (Exit 3) or `risk_control` (Exit 4) state [docs/playbooks/debug-risk-control.md:1-2]().
2.  **Headed Fallback**: Use `--headed` mode to allow manual intervention for slider solving [docs/playbooks/debug-risk-control.md:3-3]().
3.  **Logic Inspection**: Verify state detection in `src/session/page-state.ts` and `src/session/recovery.ts` [docs/playbooks/debug-risk-control.md:4-4]().
4.  **Safety**: Never implement silent retry loops around risk-control blocks to avoid account flags [docs/playbooks/debug-risk-control.md:6-6]().

### Amazon FBA Sourcing Workflow
This playbook guides the use of the CLI for sourcing decisions:

1.  **Constraint Capture**: Define Amazon marketplace, target landed cost, and FBA size/weight [docs/playbooks/amazon-fba-sourcing.md:7-16]().
2.  **Dataset Building**: Use `1688 research` and `1688 search --enrich` to gather price tiers, MOQ, and supplier signals [docs/playbooks/amazon-fba-sourcing.md:20-38]().
3.  **Inquiry**: Use `1688 seller inquire` to ask about neutral packaging, FNSKU support, and carton dimensions [docs/playbooks/amazon-fba-sourcing.md:60-78]().
4.  **Decision Mapping**: Convert signals into `Sample`, `Ask More`, `Negotiate`, or `Reject` statuses [docs/playbooks/amazon-fba-sourcing.md:79-94]().

---

## Code Entity Mapping

The following diagrams bridge the gap between high-level playbook tasks and the specific code entities that handle them.

### Command Execution and Dispatch
This diagram shows how a command flows from the CLI entry point through the dispatch layer to the browser session.

```mermaid
graph TD
    subgraph "CLI Entry Space"
        CLI["src/cli.ts"] -- "1. parse args" --> CMD_MOD["src/commands/*.ts"]
    end

    subgraph "Session & Dispatch Space"
        CMD_MOD -- "2. execute(ctx)" --> DISPATCH["src/session/dispatch.ts"]
        DISPATCH -- "3. IPC / Inline" --> SESSION["src/session/index.ts"]
    end

    subgraph "Browser Space"
        SESSION -- "4. runOnSharedCtx" --> PW["Playwright / Chromium"]
        PW -- "5. MTOP Intercept" --> CAPTURE["src/session/search-capture.ts"]
    end

    subgraph "Output Space"
        CAPTURE -- "6. parse" --> EMIT["emit() in src/commands/"]
        EMIT -- "7. JSON/TTY" --> STDOUT["process.stdout"]
    end
```
**Sources:** [src/cli.ts:1-30](), [docs/playbooks/add-command.md:1-12](), [docs/playbooks/add-mtop-capture.md:1-7]().

### Risk Control and Recovery Flow
This diagram maps the natural language "Risk Control" concepts to the code responsible for detection and recovery.

```mermaid
graph TD
    subgraph "Detection Layer"
        PAGE_STATE["src/session/page-state.ts"] -- "detectPageState()" --> STATE{"State Type"}
        STATE -- "punish_host" --> RC["Risk Control"]
        STATE -- "login_redirect" --> LR["Login Required"]
    end

    subgraph "Recovery Layer"
        RC -- "exit(4)" --> USER_HEADED["Manual --headed solve"]
        LR -- "exit(3)" --> USER_LOGIN["1688 login command"]
        RECOVERY["src/session/recovery.ts"] -- "handleRecovery()" --> PAGE_STATE
    end

    subgraph "Observability"
        EVENTS["src/session/events.ts"] -- "eventFromError()" --> LOGS["events.jsonl"]
    end
```
**Sources:** [docs/playbooks/debug-risk-control.md:1-6](), [docs/WORKFLOW.md:44-53]().

---

## Exec-Plan Tracking

ExecPlans are used to maintain state for long-running tasks that span multiple sessions or require complex coordination.

### Active Plans
Active plans are stored in `docs/exec-plans/active/`. These files track:
*   **Goal**: The desired end state.
*   **Context**: Why the work is being done.
*   **Status**: A checklist of completed vs. pending tasks.
*   **Blockers**: Any external or technical issues preventing progress.

### Tech-Debt Tracker
Non-blocking follow-up work that is identified during a feature implementation but not required for the "Definition of Done" is recorded in the Tech Debt Tracker [docs/exec-plans/tech-debt-tracker.md:1-6]().

| Area | Debt Description | Severity | File Reference |
| :--- | :--- | :--- | :--- |
| Daemon | Improve IPC socket cleanup on Windows | Medium | `src/session/dispatch.ts` |
| Parser | Refactor `parseMtopJsonp` for better type safety | Low | `src/session/search-capture.ts` |
| Docs | Consolidate duplicate safety warnings | Low | `docs/SAFETY.md` |

---

## Verification Ladder
Before completing any task from a playbook, the following verification ladder must be climbed:

1.  **Focused Checks**: Run a single Vitest file or typecheck [docs/WORKFLOW.md:57-57]().
2.  **Deterministic Gate**: Run `pnpm test:unit` [docs/WORKFLOW.md:58-58]().
3.  **Agent Gate**: Run `pnpm agent-context` followed by `pnpm agent-verify` [docs/WORKFLOW.md:59-59]().
4.  **Live Checks**: Manual or probe-based verification (e.g., `BB1688_PROBE=1`) [docs/WORKFLOW.md:60-62]().

**Sources:**
- `docs/playbooks/add-command.md`
- `docs/playbooks/add-mtop-capture.md`
- `docs/playbooks/change-json-output.md`
- `docs/playbooks/debug-risk-control.md`
- `docs/playbooks/amazon-fba-sourcing.md`
- `docs/playbooks/update-cli-release.md`
- `docs/WORKFLOW.md`
- `docs/exec-plans/tech-debt-tracker.md`
- `scripts/check_agent_map.mjs`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/JSON_CONTRACTS.md](docs/JSON_CONTRACTS.md)
- [package.json](package.json)
- [src/commands/cart-add.ts](src/commands/cart-add.ts)
- [src/commands/cart-list.ts](src/commands/cart-list.ts)
- [src/commands/debug.ts](src/commands/debug.ts)
- [src/commands/feedback.ts](src/commands/feedback.ts)
- [src/commands/inbox.ts](src/commands/inbox.ts)
- [src/commands/search.ts](src/commands/search.ts)
- [src/daemon/client.ts](src/daemon/client.ts)
- [src/session/dispatch.ts](src/session/dispatch.ts)
- [src/session/events.ts](src/session/events.ts)
- [src/session/im-cards.ts](src/session/im-cards.ts)
- [src/session/im-ws.ts](src/session/im-ws.ts)
- [src/session/navigation-guard.ts](src/session/navigation-guard.ts)
- [src/session/paths.ts](src/session/paths.ts)
- [tests/debug.test.ts](tests/debug.test.ts)
- [tests/events.test.ts](tests/events.test.ts)
- [tests/im-cards.test.ts](tests/im-cards.test.ts)
- [tests/inbox.test.ts](tests/inbox.test.ts)
- [tests/navigation-guard.test.ts](tests/navigation-guard.test.ts)

</details>



This page defines the technical terms, abbreviations, and domain-specific concepts used throughout the `1688-cli` codebase. It serves as a reference for onboarding engineers to understand how 1688.com's internal mechanisms are abstracted into the CLI's architecture.

## Core System Concepts

### Profile
A **Profile** is an isolated runtime environment containing its own browser cookies, local storage, and daemon process. By default, the CLI uses the `default` profile, but users can create multiple isolated buyer identities using the `--profile <name>` flag [src/session/paths.ts:14-17]().

### Daemon
A background process scoped to a specific **Profile**. It maintains a "warm" Playwright browser context to eliminate the overhead of launching Chromium for every command.
*   **IPC:** Communication occurs via Unix sockets (macOS/Linux) or Named Pipes (Windows) [src/session/paths.ts:32-53]().
*   **Concurrency:** The daemon uses an `opChain` to ensure commands are executed sequentially to avoid session conflicts [src/daemon/protocol.ts]().

### MTOP (Mobile Taobao Open Platform)
The primary API gateway used by 1688.com (and the broader Alibaba ecosystem). The CLI captures and parses MTOP responses to obtain structured data that is otherwise difficult to scrape from the DOM.
*   **JSONP Parsing:** MTOP responses are typically wrapped in JSONP callbacks, which are handled by `parseMtopJsonp` [src/session/mtop.ts]().

### Dispatch Layer
 The routing logic that decides whether a command should run inside the **Daemon** (fast) or **Inline** (slow, standalone process).
*   **Lazy Loading:** Command executors are loaded only when needed to keep the CLI entrypoint fast [src/session/dispatch.ts:31-100]().
*   **Pause/Resume:** If an inline command (like `--headed` mode) needs the profile lock, it will automatically pause the running daemon [src/session/dispatch.ts:197-210]().

---

## Domain Specific Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Offer** | A product listing on 1688. Often referred to by an `offerId`. | [src/session/search-mtop.ts:16]() |
| **SKU / Spec** | A specific variation of an offer (e.g., "Red, Size Large"). | [src/commands/cart-add.ts:61-67]() |
| **specId** | A 1688-internal unique identifier for a SKU variation, used in cart and checkout operations. | [src/commands/cart-add.ts:193-206]() |
| **Member ID** | The unique identifier for a user or supplier (e.g., `b2b-12345`). | [src/commands/inbox.ts:44]() |
| **LWP** | Lightweight Web Protocol. A WebSocket-based protocol used by the 1688 IM (WangWang) client for real-time messaging. | [src/session/im-ws.ts]() |
| **DeepPro** | A sourcing mode that performs a keyword search and then immediately fetches full `OfferResult` details for every result. | [src/commands/search.ts:149-164]() |

---

## Data Flow: Sourcing and Capture
The following diagram illustrates how a natural language request for a "search" is transformed into structured JSON through the MTOP interception layer.

**Search Data Flow: Natural Language to Code Entity**
```mermaid
graph TD
    User["User: '1688 search 键盘'"] -- "1. CLI Entry" --> CliTs["src/cli.ts"]
    CliTs -- "2. Dispatch" --> Dispatch["src/session/dispatch.ts"]
    Dispatch -- "3. Execute" --> SearchTs["src/commands/search.ts"]
    
    subgraph "Browser Space (Playwright)"
        SearchTs -- "4. navigateTo" --> Page["playwright.Page"]
        Page -- "5. Network Request" --> MtopAPI["mtop.1688.search.searchOffer"]
    end
    
    subgraph "Interception Layer"
        Capture["src/session/search-capture.ts"] -- "6. Intercept" --> MtopAPI
        Capture -- "7. Parse JSONP" --> MtopUtils["src/session/mtop.ts"]
    end
    
    MtopUtils -- "8. Map to Entity" --> OfferEntity["src/session/search-mtop.ts: Offer Interface"]
    OfferEntity -- "9. Emit JSON" --> Output["src/io/output.ts"]
    Output -- "10. Result" --> FinalJSON["{ 'offers': [...] }"]
```
**Sources:** [src/commands/search.ts:88-121](), [src/session/dispatch.ts:110-195](), [src/session/search-capture.ts](), [src/session/mtop.ts]()

---

## Technical Infrastructure

### Response Capture
A mechanism to "wait" for a specific network response during a page action. This is used when the data is loaded asynchronously via MTOP after the initial page load.
*   **Matcher:** A regex or function that identifies the target URL [src/session/response-capture.ts]().
*   **Parser:** A function that extracts and transforms the raw response text into a typed object.

### Navigation Guard
A safety layer that monitors page transitions to detect 1688's anti-bot measures, such as:
*   **Risk Control (Slider):** Detected when the URL contains `punish` or `sec.1688.com` [src/session/navigation-guard.ts]().
*   **Login Redirect:** Detected when the browser is kicked to `login.1688.com`.

### Event Lifecycle
Every command execution generates a `CommandEvent` which is persisted to `~/.1688/events.jsonl`. This provides a searchable audit log of all CLI activity, including request IDs and duration [src/session/events.ts:110-131]().

---

## Implementation Mapping
This diagram bridges the conceptual "Buyer Journey" to the specific implementation classes and files within the codebase.

**Buyer Journey to Code Mapping**
```mermaid
graph LR
    subgraph "Discovery (Sourcing)"
        Search["1688 search"] --> SearchExec["src/commands/search.ts"]
        Offer["1688 offer"] --> OfferExec["src/commands/offer.ts"]
        Inspect["1688 supplier inspect"] --> InspectExec["src/commands/supplier-inspect.ts"]
    end

    subgraph "Transaction (Cart/Checkout)"
        CartAdd["1688 cart add"] --> Hijack["src/commands/cart-add.ts: window.lib.mtop.request hijack"]
        Confirm["1688 checkout confirm"] --> Safety["docs/SAFETY.md: Write-Action Safety"]
    end

    subgraph "Communication (IM)"
        Inbox["1688 inbox"] --> WsCapture["src/session/im-ws.ts: collectWsFrames"]
        Chat["1688 seller chat"] --> CardDecoder["src/session/im-cards.ts: decodeLastMessage"]
    end

    subgraph "Session & Auth"
        Login["1688 login"] --> AuthDir["src/auth/"]
        State["Profile State"] --> StateFile["src/session/state.ts: state.json"]
    end
```
**Sources:** [src/commands/cart-add.ts:161-218](), [src/session/im-ws.ts:16-20](), [src/session/im-cards.ts:11-12](), [src/session/state.ts](), [src/commands/offer.ts]()

---

## Directory & File Glossary

| Path | Purpose |
| :--- | :--- |
| `~/.1688/` | The `BB1688_HOME` directory. Root for all profiles [src/session/paths.ts:6-8](). |
| `daemon.sock` | The Unix socket used for IPC between CLI and Daemon [src/session/paths.ts:52](). |
| `state.json` | Persisted session metadata (nick, memberId, login time) [src/session/paths.ts:24-26](). |
| `runs/` | Directory containing artifacts (screenshots, HTML) from failed or debugged runs [src/session/paths.ts:83-85](). |
| `events.jsonl` | The global log of all command executions [src/session/paths.ts:87-89](). |
| `src/io/errors.ts` | Definition of `CliError` and standard exit codes (e.g., `3` for NOT_LOGGED_IN) [src/io/errors.ts](). |

**Sources:** [src/session/paths.ts](), [src/io/errors.ts](), [package.json]()