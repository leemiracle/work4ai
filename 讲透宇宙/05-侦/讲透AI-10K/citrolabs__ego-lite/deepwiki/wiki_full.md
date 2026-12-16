# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/assets/banner.png](docs/assets/banner.png)
- [docs/assets/ego-vs-agent-benchmark.png](docs/assets/ego-vs-agent-benchmark.png)

</details>



`ego-lite` is a Chromium-based browser designed for seamless parallel collaboration between human users and AI agents. While traditional automation frameworks (like Puppeteer or Playwright) drive isolated, "headless" instances that lack user context, `ego-lite` allows agents to work in dedicated **Spaces** that inherit the user's real-world logins, cookies, and extensions [README.md:20-22]().

The repository provides the **Node.js helper runtime** and the **agent skill package** that facilitate this interaction via the `ego-browser` CLI tool.

### Project Vision

The project exists to solve "login friction" and "tab fighting" between humans and agents. By providing a shared browser with isolated workspaces, agents can perform complex, multi-step tasks in the background while the user continues their own browsing in the foreground [README.md:79-85]().

**Key Concepts:**
*   **Code-based Automation:** Agents write and execute JavaScript snippets (heredocs) directly against the browser runtime, rather than issuing sequential CLI commands. This reduces token usage and latency [README.md:81]().
*   **Spaces:** Isolated parallel workspaces. Each agent or task gets its own Space, preventing collision with user tabs [README.md:82-83]().
*   **Chrome Data Migration:** On first launch, the browser can migrate existing Chrome profiles, allowing agents to inherit authenticated sessions [README.md:63]().

For a deeper dive into the philosophy, see **[Project Vision and Key Concepts](#1.1)**.

### System Architecture

The `ego-lite` system operates on a stateless-execution model. Every time an agent calls the `ego-browser` CLI, a fresh Node.js process is spawned to execute the provided script [CONTRIBUTING.md:30-32]().

#### High-Level Data Flow
The following diagram illustrates how an agent's natural language request translates into browser actions through the codebase.

**Natural Language to Code Execution Flow**
```mermaid
graph TD
    subgraph "Agent Interaction"
        A["'follow @ego_agent on x.com'"] -- "Agent generates JS heredoc" --> B["ego-browser nodejs <<'JS'"]
    end

    subgraph "Code Entity Space (package/ego-browser)"
        B -- "stdin" --> C["run.ts: runMain()"]
        C -- "wraps & injects" --> D["helpers.ts: helperContext()"]
        D -- "translates to CDP" --> E["browser-runtime.ts: sendCDPMessage"]
        E -- "JSON-RPC over globalThis.ego" --> F["ego-browser (Binary)"]
    end

    subgraph "Browser State"
        F -- "manages" --> G["Task Spaces"]
        F -- "drives" --> H["Chrome Tabs"]
    end
```
**Sources:** [CONTRIBUTING.md:141-173](), [AGENTS.md:9-15](), [README.md:70-73]()

### Repository Layout

The repository is organized as a monorepo with two primary pillars:
1.  **`package/ego-browser/`**: The core TypeScript runtime that handles CDP communication, element resolution, and the CLI entry point [CONTRIBUTING.md:40-65]().
2.  **`skills/ego-browser/`**: The agent-facing documentation, installation scripts, and "Learnings" (site-specific knowledge packs) [CONTRIBUTING.md:66-68]().

**Component Relationship**
```mermaid
graph LR
    subgraph "package/ego-browser (The Engine)"
        Runtime["browser-runtime.ts"]
        Resolver["element-resolver.ts"]
        Drivers["driver/ (nav, pointer, keyboard, etc)"]
    end

    subgraph "skills/ego-browser (The Brains)"
        SKILL["SKILL.md (Agent Runbook)"]
        Learnings["learnings/ (Site Skill Packs)"]
    end

    SKILL -- "instructs agent to call" --> Drivers
    Learnings -- "validated by" --> Runtime
    Runtime -- "uses" --> Resolver
```
**Sources:** [AGENTS.md:31-36](), [CONTRIBUTING.md:36-75]()

For details on the stack (Node 22, ESM, esbuild), see **[Repository Layout and Tech Stack](#1.2)**.

### Navigating the Wiki

This wiki is structured to guide you from high-level concepts down to specific implementation details of the driver layer and the learning system.

*   **Core Architecture (Section 2):** Understand the execution lifecycle and how `run.ts` maintains a "stateless" frontend for a stateful browser backend.
*   **Driver Layer (Section 3):** Deep dive into how the runtime interacts with the DOM, resolves elements via the `RefMap` in `element-resolver.ts`, and simulates human input.
*   **Site Learnings (Section 4):** Learn how the `learning/` subsystem extends the agent's capabilities for specific domains like GitHub or Google.
*   **Agent Skills (Section 5):** Documentation on the `SKILL.md` file which serves as the "prompt engineering" interface for the agent.
*   **CI/CD & Build (Section 6):** Information on the `build.mjs` pipeline and automated testing suites using Node's built-in test runner.
*   **HTTP Utilities & Environment (Section 7):** Details on `http.ts` and environment variable configuration via `env.ts`.

---
**Sources:**
* [README.md:1-105]()
* [AGENTS.md:1-60]()
* [CONTRIBUTING.md:1-180]()
* [.github/workflows/ci.yml:1-30]()

---

# Page: Project Vision and Key Concepts

# Project Vision and Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/assets/banner.png](docs/assets/banner.png)
- [docs/assets/ego-vs-agent-benchmark.png](docs/assets/ego-vs-agent-benchmark.png)
- [skills/ego-browser/SKILL.md](skills/ego-browser/SKILL.md)

</details>



The ego-lite project is a browser runtime and automation bridge designed for parallel collaboration between human users and AI agents. Unlike traditional automation frameworks that take over a user's browser or run in isolated, headless environments without shared state, ego-lite introduces the concept of **Spaces**—parallel, isolated workspaces that share the underlying browser profile, cookies, and authentication state while maintaining independent execution contexts.

## Core Philosophy: Parallel Agent Workspaces

The fundamental architectural shift in ego-lite is the move from "sequential takeover" to "parallel execution." In standard tools like Puppeteer or Playwright, an agent typically drives the main window, making it impossible for a human to use the browser simultaneously.

### Task Spaces
ego-lite implements **Task Spaces**, which are logically isolated environments within the same browser instance. Each agent or task operates within its own Space, ensuring that:
*   **No Tab Collision:** Agents do not close or manipulate tabs belonging to the user or other agents [skills/ego-browser/SKILL.md:61-63]().
*   **Shared Auth:** Agents inherit the user's logins, cookies, and extensions, eliminating "login friction" [README.md:99-103]().
*   **Visual Transparency:** Users can monitor agent activity in background Spaces and "Take Over" control if necessary [skills/ego-browser/SKILL.md:82-82]().

### Implementation of Spaces
The lifecycle of these workspaces is managed through specific functions that coordinate state between the CLI and the browser process.

| Function | Role |
| :--- | :--- |
| `useOrCreateTaskSpace` | Initializes or attaches to a named workspace for an agent task [skills/ego-browser/SKILL.md:23-23](). |
| `completeTaskSpace` | Signals the end of a task and cleans up the Space resources [skills/ego-browser/SKILL.md:36-36](). |
| `claimTaskSpace` | Transfers ownership of a user-owned space to the agent [skills/ego-browser/SKILL.md:73-73](). |
| `takeOverTaskSpace` | Allows an agent to resume control of a space previously handed to a user [skills/ego-browser/SKILL.md:65-65](). |
| `waitForAgentControl` | Blocks agent execution until the user hands back control of the Space [skills/ego-browser/SKILL.md:36-36](). |

**Sources:** [README.md:18-21](), [README.md:79-81](), [skills/ego-browser/SKILL.md:59-87]()

---

## Code-Based vs. CLI-Based Automation

A key performance driver for ego-lite is its **Code-Based** execution model. Traditional agents operate in a loop: "Run command -> Get output -> Think -> Run next command." This is slow and token-intensive.

ego-lite encourages agents to write and submit entire JavaScript blocks (heredocs) that call high-level helpers. This allows complex multi-step workflows to execute in a single pass within the browser runtime [README.md:81-81]().

### The "One-Pass" Execution Flow
The `ego-browser` CLI acts as a transport layer. It reads JavaScript from `stdin` via a heredoc pattern, wraps it in an `AsyncFunction`, and executes it against the browser's CDP (Chrome DevTools Protocol) bridge.

**Diagram: Agent to Browser Communication Flow**
```mermaid
graph TD
    subgraph "Agent_Process"
        [Agent_Logic] -- "ego-browser nodejs <<'EOF'..." --> [Bash_Tool]
    end

    subgraph "ego-lite_CLI_Runtime"
        [Bash_Tool] -- "stdin" --> [run.ts_Entry]
        [run.ts_Entry] -- "loadAgentHelpers" --> [AsyncFunction_Context]
        [AsyncFunction_Context] -- "sendCDPMessage" --> [browser-runtime.ts]
    end

    subgraph "Chromium_Instance"
        [browser-runtime.ts] -- "CDP Commands" --> [Target_Page]
        [Target_Page] -- "DOM Events/Snapshots" --> [browser-runtime.ts]
    end

    [browser-runtime.ts] -- "cliLog()" --> [run.ts_Entry]
    [run.ts_Entry] -- "Stdout" --> [Agent_Logic]
```

**Sources:** [README.md:79-81](), [skills/ego-browser/SKILL.md:15-15](), [skills/ego-browser/SKILL.md:21-30]()

---

## Chrome Data Migration

To solve the "cold start" problem where agents cannot access password-protected sites, ego-lite includes a migration path for existing Chrome data. During the first launch, the ego-lite app offers to migrate the user's default Chrome profile.

*   **Implementation:** The system imports the user's Chrome data, including logins, cookies, extensions, and bookmarks [README.md:63-63]().
*   **Result:** The agent immediately has access to existing authenticated sessions, allowing it to perform tasks like "follow @ego_agent on x.com" without requiring the user to re-login [README.md:70-73]().

**Sources:** [README.md:63-63](), [README.md:70-73]()

---

## ego-browser vs. Puppeteer/Playwright

While ego-lite uses CDP under the hood, it is not a general-purpose testing library. It is a **semantic runtime** for agents.

### Key Differences

| Feature | ego-lite (`ego-browser`) | Puppeteer / Playwright |
| :--- | :--- | :--- |
| **Target Audience** | LLM Agents [README.md:5-5]() | QA Engineers / Developers |
| **State Management** | Stateful (Shared with human user) [README.md:20-22]() | Stateless (Fresh profile per run) |
| **Input Model** | Compressed Semantic Snapshots (`snapshotText`) [README.md:84-84]() | Raw DOM / CSS Selectors |
| **Execution** | Single-pass JS Heredocs [skills/ego-browser/SKILL.md:15-15]() | Client-side Driver Loop |
| **Resilience** | Task Space Handoff Protocol [skills/ego-browser/SKILL.md:88-100]() | Manual error handling |

### Semantic Observation and Resolution
Instead of returning raw HTML, ego-lite generates a **Snapshot**. This snapshot includes "Action Marks" (e.g., `[@1]`, `[@2]`) which map to a `RefMap`. The agent can then call `click(1)` instead of finding a complex CSS selector [skills/ego-browser/SKILL.md:103-107]().

**Diagram: Semantic Ref Resolution**
```mermaid
sequenceDiagram
    participant Agent
    participant CLI as "ego-browser CLI (run.ts)"
    participant Obs as "observe.ts (captureSnapshot)"
    participant Res as "element-resolver.ts (resolveRef)"
    participant CDP as "Chromium CDP (Accessibility API)"

    Agent->>CLI: run `snapshotText()`
    CLI->>Obs: captureSnapshot()
    Obs->>CDP: Accessibility.getFullAXTree
    CDP-->>Obs: AXTree Data
    Obs->>Obs: Generate @N refs
    Obs-->>Agent: "Button [@12]"
    
    Agent->>CLI: run `click(12)`
    CLI->>Res: resolveRef(12)
    Res->>Res: Lookup backendNodeId in RefMap
    Res->>CDP: Input.dispatchMouseEvent
```

**Sources:** [README.md:84-85](), [skills/ego-browser/SKILL.md:103-110]()

---

# Page: Repository Layout and Tech Stack

# Repository Layout and Tech Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/quality-gates.yml](.github/workflows/quality-gates.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [lefthook.yml](lefthook.yml)
- [package/ego-browser/package-lock.json](package/ego-browser/package-lock.json)
- [package/ego-browser/package.json](package/ego-browser/package.json)
- [package/ego-browser/tsconfig.json](package/ego-browser/tsconfig.json)

</details>



This page describes the structural organization of the `ego-lite` monorepo, the specific technology choices that power the runtime, and the build-time relationship between the CLI package and the agent skill workspace.

## Repository Structure

The `ego-lite` repository is organized as a monorepo containing two primary directories: `package/ego-browser` (the executable logic) and `skills/ego-browser` (the agent-facing documentation and site-specific knowledge).

### Monorepo Overview

| Path | Purpose | Key Contents |
| :--- | :--- | :--- |
| `package/ego-browser/` | The runnable npm package and CLI core. | `src/`, `scripts/`, `test/`, `package.json` |
| `skills/ego-browser/` | The "Skill Workspace" containing agent instructions and site learnings. | `SKILL.md`, `learnings/`, `scripts/` |
| `spec/` | Technical specifications for the ego ecosystem. | Protocol and architecture specs |

Sources: [CONTRIBUTING.md:36-75](), [AGENTS.md:31-37]()

### The `package/ego-browser` Directory
This is the core TypeScript project. It contains the logic for CDP communication, element resolution, and the CLI entry point.
- **`src/`**: Contains the runtime implementation. [CONTRIBUTING.md:41-57]()
- **`src/driver/`**: Capability-scoped modules for browser interaction (pointer, keyboard, navigation, observe). [CONTRIBUTING.md:50-56](), [AGENTS.md:18-18]()
- **`scripts/`**: Build, validation, and mutation check utilities. [CONTRIBUTING.md:58-60](), [package/ego-browser/package.json:9-21]()
- **`test/`**: The `node --test` suite, with tests colocated as `*.test.mjs`. [CONTRIBUTING.md:61-61](), [AGENTS.md:33-33]()

### The `skills/ego-browser` Directory
This directory serves as the data source for "Learnings" and the canonical reference for AI agents.
- **`SKILL.md`**: The primary runbook for agents, documenting the heredoc execution pattern. [CONTRIBUTING.md:67-67](), [AGENTS.md:6-6]()
- **`learnings/`**: Subdirectories for specific domains (e.g., `google/`, `github/`, `x-com/`) containing `manifest.json` and tool definitions. [CONTRIBUTING.md:68-68](), [AGENTS.md:19-19]()

## Tech Stack

The project prioritizes a lightweight, dependency-minimal stack to ensure fast execution in ephemeral CLI environments.

| Layer | Technology | Rationale |
| :--- | :--- | :--- |
| **Runtime** | Node.js >= 22 | Native support for modern ESM, `node --test`, and high-performance streams. [package/ego-browser/package.json:22-24]() |
| **Language** | TypeScript | Type safety for complex CDP interactions; `tsc` is used for type-checking only (`noEmit: true`). [package/ego-browser/tsconfig.json:9-10]() |
| **Module System** | ESM (`"type": "module"`) | Standardized JavaScript modules. [package/ego-browser/package.json:5-5]() |
| **Bundling** | esbuild + rollup | `esbuild` for rapid transpilation; `rollup` for producing a single-file ESM artifact. [package/ego-browser/package.json:26-33]() |
| **CDP Transport** | Native JSON-RPC | Directly communicates with Chrome DevTools Protocol over `ego.sendCDPMessage`; **no Puppeteer or Playwright**. [CONTRIBUTING.md:89-89](), [AGENTS.md:14-14]() |
| **Dependencies** | `acorn` | Used for lightweight JavaScript parsing to power `help()`. [package/ego-browser/package.json:37-39](), [AGENTS.md:21-21]() |

Sources: [CONTRIBUTING.md:79-90](), [package/ego-browser/package.json:1-40]()

## Build Pipeline and Bundling

The build process is managed by `package/ego-browser/scripts/build.mjs`. It transforms the multi-file TypeScript source into a single-file executable artifact.

### Two-Phase Build Process
1.  **Transpilation**: `esbuild` converts all `.ts` files in `src/` and `scripts/` into a temporary `dist/` directory. [package/ego-browser/package.json:11-11](), [CONTRIBUTING.md:59-59]()
2.  **Bundling**: `rollup` processes the entry point (`src/index.ts`) and bundles all dependencies into a single ESM file at `dist/out/index.js`. [CONTRIBUTING.md:86-86](), [package/ego-browser/package.json:7-7]()

### Dependency Mapping: CLI to Skill Workspace
The CLI relies on the skill workspace for site-specific tools. By default, it looks for this workspace at `../../skills/ego-browser` relative to the build artifact. This can be overridden using the `EGO_BROWSER_AGENT_WORKSPACE` environment variable. [AGENTS.md:20-20](), [CONTRIBUTING.md:135-135]()

## System Data Flow

The following diagram bridges the "Natural Language" requests from an agent to the specific "Code Entities" that handle them.

### Request Execution Flow
"Natural Language Space" (Agent Input) to "Code Entity Space" (Implementation)

```mermaid
graph TD
    subgraph "Natural Language Space (Agent Input)"
        A["Agent sends JS Heredoc"]
        B["'click on the Login button'"]
    end

    subgraph "Code Entity Space (package/ego-browser)"
        direction TB
        Entry["run.ts: runMain()"]
        Exec["run.ts: AsyncFunction execution"]
        Helper["helpers.ts: helperContext() -> click()"]
        Resolver["element-resolver.ts: resolveRef()"]
        Driver["driver/pointer.ts: click()"]
        Transport["browser-runtime.ts: sendCDPMessage()"]
    end

    A --> Entry
    Entry --> Exec
    B -.-> Helper
    Exec --> Helper
    Helper --> Resolver
    Resolver --> Driver
    Driver --> Transport
```
Sources: [AGENTS.md:8-23](), [CONTRIBUTING.md:141-180]()

### Repository Layout and Relationships

This diagram shows how the build system connects the core package with the skills workspace.

```mermaid
graph LR
    subgraph "package/ego-browser (Source)"
        SRC["src/index.ts"]
        SCRIPTS["scripts/build.mjs"]
        DIST["dist/out/index.js"]
    end

    subgraph "skills/ego-browser (Workspace)"
        SKILL_MD["SKILL.md"]
        LEARNINGS["learnings/ (Site Skills)"]
        INSTALL["scripts/install.sh"]
    end

    subgraph "Runtime Environment"
        ENV["EGO_BROWSER_AGENT_WORKSPACE"]
    end

    SCRIPTS -- "Bundles" --> SRC
    SRC -- "Produces" --> DIST
    DIST -- "Reads Tools From" --> LEARNINGS
    ENV -- "Configures Path To" --> LEARNINGS
    SKILL_MD -- "Documents Usage Of" --> DIST
```
Sources: [CONTRIBUTING.md:36-75](), [AGENTS.md:31-37](), [package/ego-browser/package.json:6-8]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package/ego-browser/src/index.ts](package/ego-browser/src/index.ts)
- [package/ego-browser/src/state.ts](package/ego-browser/src/state.ts)

</details>



The `ego-lite` runtime is designed as a lightweight bridge between an LLM agent's JavaScript code and a stateful Chromium browser instance. It follows a stateless-execution model where every CLI invocation is a fresh process that re-attaches to a persistent browser session via the Chrome DevTools Protocol (CDP).

### System Flow Overview

The system operates by reading JavaScript from `stdin` (typically via a heredoc), injecting a suite of automation helpers into the global scope, and executing the code against a remote or local browser.

```mermaid
graph TD
    subgraph "CLI Space (Node.js)"
        [STDIN] --> [run.ts_runMain]
        [run.ts_runMain] --> [AsyncFunction_Wrapper]
        [AsyncFunction_Wrapper] --> [index.ts_installEgoSdk]
    end

    subgraph "Browser Runtime (ego-browser)"
        [globalThis.ego] --> [CDP_Transport]
        [CDP_Transport] --> [Browser_Targets]
        [globalThis.ego] --> [Task_Space_Management]
    end

    [index.ts_installEgoSdk] <==> |"sendCDPMessage / browserCdp"| [globalThis.ego]
    [index.ts_installEgoSdk] --> |"console.log / cliLog"| [STDOUT]

    Sources: [package/ego-browser/src/run.ts:56-108](), [package/ego-browser/src/browser-runtime.ts:1-20](), [package/ego-browser/CONTRIBUTING.md:143-173]()
```

### Key Architectural Pillars

#### 1. Execution Entry Point
The CLI entry point is `runMain` in `run.ts`. It is responsible for reading the `stdin` buffer, wrapping it in an `AsyncFunction`, and populating the execution context with both built-in helpers (like `click`, `typeText`) and dynamic site-specific "learnings".
*   **For details, see [Execution Entry Point and Helper Injection](#2.1).**
*   Sources: [package/ego-browser/src/run.ts:56-108](), [package/ego-browser/src/index.ts:144-217]()

#### 2. The `globalThis.ego` Bridge
The `ego-browser` Chromium distribution exposes a `globalThis.ego` object to the Node.js process. This object is the low-level interface for:
*   **CDP Transport:** Sending raw DevTools commands via `ego.sendCDPMessage`.
*   **Session Management:** Attaching to specific tabs or frames and caching sessions.
*   **Event Buffering:** Receiving console logs or network events from the page.
*   **For details, see [Browser Runtime and CDP Transport](#2.2).**
*   Sources: [package/ego-browser/src/browser-runtime.ts:1-20](), [AGENTS.md:14-15]()

#### 3. Task Space Model
Unlike traditional automation scripts that run linearly from start to finish, `ego-lite` assumes an interleaved execution model where a user and an agent might share control. The "Task Space" acts as a stateful anchor for these interactions, allowing the agent to "hand off" control to a human and "take over" later without losing browser state.
*   **For details, see [Task Space Management](#2.3).**
*   Sources: [package/ego-browser/src/index.ts:125-133](), [AGENTS.md:25-30]()

### Code Entity Mapping

The following diagram maps the logical architectural components to their specific implementations in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["User/Agent Script"]
        Execution["Script Execution"]
        Communication["Browser Bridge"]
        Persistence["State Management"]
    end

    subgraph "Code Entity Space"
        Input --> |"reads"| R1["run.ts: readAll()"]
        Execution --> |"creates"| R2["run.ts: AsyncFunction"]
        Execution --> |"injects"| H1["index.ts: installEgoSdk()"]
        Communication --> |"transports"| B1["browser-runtime.ts: browserCdp()"]
        Persistence --> |"tracks"| S1["state.ts: state object"]
        Persistence --> |"scopes"| T1["index.ts: useOrCreateTaskSpace()"]
    end

    Sources: [package/ego-browser/src/run.ts:100-108](), [package/ego-browser/src/index.ts:144-217](), [package/ego-browser/src/state.ts:24-40](), [package/ego-browser/src/browser-runtime.ts:16-20]()
```

### Component Interaction Table

| Component | Responsibility | Primary File |
| :--- | :--- | :--- |
| **CLI Runner** | Parses flags (`--doctor`, `--reload`), reads stdin, and triggers execution. | [package/ego-browser/src/run.ts:56-98]() |
| **SDK Installer** | Binds helpers to `globalThis` and wraps `ego` methods for session invalidation. | [package/ego-browser/src/index.ts:144-217]() |
| **State Registry** | Holds the current `sessionId`, `preferredTargetId`, and transport overrides. | [package/ego-browser/src/state.ts:24-40]() |
| **Driver Layer** | High-level commands (e.g., `click`) that resolve elements and dispatch CDP. | [package/ego-browser/src/index.ts:76-139]() |
| **Learning System** | Dynamically loads domain-specific tools and notes into the runtime. | [package/ego-browser/src/index.ts:197-200]() |

### Stateless vs. Stateful
The architecture strictly separates **execution logic** (stateless Node.js process) from **browser state** (persistent Chromium process). 

1.  **Stateless Node Process**: Every time an agent runs a heredoc, a new Node process starts. It has no memory of previous variables unless they are persisted to disk or stored in the browser's DOM/Session via `RefMap` entries.
2.  **Stateful Backend**: The browser maintains cookies, local storage, and open tabs. The `browser-runtime.ts` ensures that the new Node process re-attaches to the correct `sessionId` and `targetId` using the `Task Space` identifier.

Sources: [CONTRIBUTING.md:26-33](), [package/ego-browser/src/state.ts:24-40](), [package/ego-browser/src/index.ts:182-186]()

---

# Page: Execution Entry Point and Helper Injection

# Execution Entry Point and Helper Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/src/driver/observe.test.mjs](package/ego-browser/src/driver/observe.test.mjs)
- [package/ego-browser/src/driver/observe.ts](package/ego-browser/src/driver/observe.ts)
- [package/ego-browser/src/index.ts](package/ego-browser/src/index.ts)
- [package/ego-browser/src/output-sink.test.mjs](package/ego-browser/src/output-sink.test.mjs)
- [package/ego-browser/src/output-sink.ts](package/ego-browser/src/output-sink.ts)
- [package/ego-browser/src/run-output-sink.test.mjs](package/ego-browser/src/run-output-sink.test.mjs)
- [package/ego-browser/src/run.ts](package/ego-browser/src/run.ts)
- [package/ego-browser/src/state.ts](package/ego-browser/src/state.ts)
- [package/ego-browser/src/update-notice.test.mjs](package/ego-browser/src/update-notice.test.mjs)
- [package/ego-browser/src/update-notice.ts](package/ego-browser/src/update-notice.ts)

</details>



The `ego-lite` runtime is designed to execute arbitrary JavaScript provided via standard input (stdin). The entry point for this execution is `run.ts`, which orchestrates reading the input, preparing a sandbox-like environment with pre-injected helper functions, and managing the lifecycle of the execution process.

## The `runMain` Lifecycle

The `runMain` function serves as the primary entry point for the CLI. It handles argument parsing, service initialization, and input reading before delegating to the execution engine.

### CLI Flag Handling
`runMain` processes several specific flags that modify the runtime behavior or perform maintenance tasks:
*   `--help` / `-h`: Displays the usage help text [package/ego-browser/src/run.ts:73-76]().
*   `--doctor`: Invokes `services.runDoctor` to inspect the browser and connection state [package/ego-browser/src/run.ts:77-79]().
*   `--reload`: Calls `services.resetConnection` to force a browser connection reset on the next execution [package/ego-browser/src/run.ts:80-84]().
*   `--debug-clicks`: Sets the `EGO_BROWSER_DEBUG_CLICKS` environment variable to `"1"`, which enables visual debugging of pointer interactions [package/ego-browser/src/run.ts:85-88]().

### Data Flow: Stdin to Execution
If no flags are provided, `runMain` reads the entire content of `stdin` using `readAll` [package/ego-browser/src/run.ts:94-97](). This content is treated as a JavaScript block to be executed. If the input is empty, the process exits with a usage message and code 2 [package/ego-browser/src/run.ts:98-101]().

**CLI Entry Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["CLI Command: ego-browser <<'JS'"]
        ScriptInput["Agent Script (JavaScript)"]
    end

    subgraph "Code Entity Space"
        runMain["run.ts: runMain()"]
        readAll["run.ts: readAll()"]
        execute["run.ts: execute()"]
        executionContext["run.ts: executionContext()"]
        
        runMain -- "reads" --> readAll
        readAll -- "returns string" --> runMain
        runMain -- "calls" --> execute
        execute -- "prepares" --> executionContext
    end

    UserCmd --> runMain
    ScriptInput --> readAll
```
Sources: [package/ego-browser/src/run.ts:61-106]()

## Helper Injection and Context Preparation

The `executionContext` function creates the global scope available to the script. It aggregates standard helpers and dynamically loaded agent helpers into a single object [package/ego-browser/src/run.ts:133-147]().

### Injection Mechanism
The runtime uses an `AsyncFunction` constructor to wrap the input code. This allows the script to use `await` at the top level and provides access to injected variables without requiring `import` statements in the stdin script.

1.  **Context Aggregation**: It calls `helpers.loadAgentHelpers()` to retrieve domain-specific tools and combines them with the standard `helperContext` [package/ego-browser/src/run.ts:134-138]().
2.  **Output Sink Redirection**: The `console.log` global is overridden to pipe output through `bufferOutput` [package/ego-browser/src/run.ts:143-145](). Values are formatted using `formatCliLogValue` [package/ego-browser/src/format.ts:1-12]().
3.  **Global Assignment**: The prepared context is assigned to `globalThis` to ensure helpers are available even if the script references them via global scope [package/ego-browser/src/run.ts:111]().
4.  **Function Wrapping**: The code is wrapped in `new AsyncFunction(...names, code)`, where `names` are the keys of the context object [package/ego-browser/src/run.ts:112-115]().

### Output Sink and cliLog Mechanism
The `output-sink.ts` module manages how the agent sees output. Because agents often loop and swallow errors, a single user-control "hard stop" could result in repetitive guidance messages. 
*   **Buffering**: All `console.log` calls are buffered via `bufferOutput` [package/ego-browser/src/output-sink.ts:33-35]().
*   **Hard Stop Handling**: If a `markHardStop` is triggered (e.g., when a user takes control of the browser), the sink records the guidance message once [package/ego-browser/src/output-sink.ts:51-55]().
*   **Flushing**: Upon completion, `flushSink` either flushes the buffer or, if a hard stop occurred, discards the buffer and prints the guidance message once [package/ego-browser/src/output-sink.ts:66-90]().

**Entity Mapping: Helpers to Scope**
| Code Entity | Role | Source |
| :--- | :--- | :--- |
| `helpers.ts` | Re-exports core driver functions (click, typeText, etc.) | [package/ego-browser/src/helpers.js:4-36]() |
| `loadAgentHelpers` | Loads site-specific tools and learned context | [package/ego-browser/src/run.ts:134]() |
| `bufferOutput` | Buffers `console.log` to prevent noise during hard stops | [package/ego-browser/src/output-sink.ts:33-35]() |
| `AsyncFunction` | The wrapper that provides the execution scope | [package/ego-browser/src/run.ts:112-115]() |

Sources: [package/ego-browser/src/run.ts:108-131](), [package/ego-browser/src/output-sink.ts:1-90](), [package/ego-browser/src/format.ts:1-12]()

## Update Notice System

The runtime includes a "fire-and-forget" update check that surfaces a hint to the agent if a newer version of `ego-lite` is available.

*   **Mechanism**: `emitUpdateNotice` is called during SDK installation [package/ego-browser/src/index.ts:192-195](). It probes the browser bridge for version info via `getBrowserVersion()` [package/ego-browser/src/update-notice.ts:136-149]().
*   **Output Path**: The notice is registered as a "trailer" in the `output-sink` via `setNoticeTrailer` [package/ego-browser/src/output-sink.ts:42-44](). It is appended to the end of the command output during `flushSink`, ensuring it doesn't race ahead of business logs [package/ego-browser/src/output-sink.ts:84-88]().
*   **Suppression**: The check is suppressed if `EGO_BROWSER_NO_UPDATE_NOTIFIER` or `CI` environment variables are set [package/ego-browser/src/update-notice.ts:50-54]().

**Update Notice Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        emitUpdateNotice["update-notice.ts: emitUpdateNotice()"]
        updateNoticeLine["update-notice.ts: updateNoticeLine()"]
        getBrowserVersion["ego.getBrowserVersion() (Native Bridge)"]
        setNoticeTrailer["output-sink.ts: setNoticeTrailer()"]
        flushSink["output-sink.ts: flushSink()"]
        
        emitUpdateNotice -- "calls" --> updateNoticeLine
        updateNoticeLine -- "awaits" --> getBrowserVersion
        updateNoticeLine -- "if update found" --> setNoticeTrailer
        setNoticeTrailer -- "stores trailer" --> flushSink
    end

    subgraph "Output Channel"
        Stdout["process.stdout"]
        flushSink -- "appends trailer to" --> Stdout
    end
```
Sources: [package/ego-browser/src/update-notice.ts:1-149](), [package/ego-browser/src/output-sink.ts:42-44](), [package/ego-browser/src/index.ts:187-195]()

---

# Page: Browser Runtime and CDP Transport

# Browser Runtime and CDP Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/scripts/mutation-check.mjs](package/ego-browser/scripts/mutation-check.mjs)
- [package/ego-browser/src/browser-runtime.test.mjs](package/ego-browser/src/browser-runtime.test.mjs)
- [package/ego-browser/src/browser-runtime.ts](package/ego-browser/src/browser-runtime.ts)
- [package/ego-browser/src/cdp-eval.test.mjs](package/ego-browser/src/cdp-eval.test.mjs)
- [package/ego-browser/src/cdp-eval.ts](package/ego-browser/src/cdp-eval.ts)
- [package/ego-browser/src/ego-errors.test.mjs](package/ego-browser/src/ego-errors.test.mjs)
- [package/ego-browser/src/ego-errors.ts](package/ego-browser/src/ego-errors.ts)

</details>



The `browser-runtime.ts` module is the primary bridge between the Node.js execution environment and the Chrome DevTools Protocol (CDP) provided by the browser host. It implements a low-level transport layer that manages message serialization, session persistence, asynchronous request tracking, and error handling for the native ego bindings.

## Communication via globalThis.ego

When `ego-browser` runs within a compatible browser environment, the host injects a `globalThis.ego` object into the JavaScript context [package/ego-browser/src/browser-runtime.ts:25-29](). This object provides the foundational transport for all CDP commands.

### The Request-Response Cycle

The `rawCdp` function handles the lifecycle of a single CDP command [package/ego-browser/src/browser-runtime.ts:38-77]():
1. **Binding Setup**: It assigns `handleMessage` and `handleSendError` to the ego runtime callbacks [package/ego-browser/src/browser-runtime.ts:44-46]().
2. **Serialization**: It wraps the method, params, and optional `sessionId` into a JSON payload with a unique `nextMessageId` [package/ego-browser/src/browser-runtime.ts:47-53]().
3. **Pending Map**: The `id` is stored in a `pending` Map along with promise `resolve`/`reject` callbacks [package/ego-browser/src/browser-runtime.ts:19,59-68]().
4. **Timeout**: A timer (defaulting to 15 seconds) ensures that hung requests do not block the agent indefinitely [package/ego-browser/src/browser-runtime.ts:4,55-58]().
5. **Dispatch**: The payload is sent via `runtime.sendCDPMessage(payload)` [package/ego-browser/src/browser-runtime.ts:70]().

### Message Handling and Buffering

The `handleMessage` function processes all incoming data from the host [package/ego-browser/src/browser-runtime.ts:232-269]():
- **Command Responses**: If the message contains an `id`, it is matched against the `pending` map to resolve or reject the original promise based on the presence of a `result` or `error` [package/ego-browser/src/browser-runtime.ts:241-252]().
- **Events**: If no `id` is present, the message is treated as a browser event and pushed into an `events` buffer (capped at 10,000 entries) [package/ego-browser/src/browser-runtime.ts:8,20,256-259]().
- **Waiters and Subscribers**: Events are simultaneously dispatched to active `eventWaiters` (via `waitForBrowserEvent`) and `eventSubscribers` [package/ego-browser/src/browser-runtime.ts:21-22,260-267]().

**Sources:**
- [package/ego-browser/src/browser-runtime.ts:1-269]()

---

## Session Management and Attachment

To interact with specific tabs or iframes, `ego-browser` must attach to CDP targets to obtain a `sessionId`.

### Implementation of `ensureSession`

The `ensureSession` function manages the active connection to a browser tab [package/ego-browser/src/browser-runtime.ts:107-144]().

| Feature | Description |
| :--- | :--- |
| **Caching** | Sessions are cached in `state.sessionId` for 2 seconds (`SESSION_TTL_MS`) to reduce attachment overhead [package/ego-browser/src/browser-runtime.ts:5,108-110](). |
| **In-Flight Locking** | Concurrent calls return the same `state.sessionInflight` promise to prevent redundant attachment calls [package/ego-browser/src/browser-runtime.ts:111-113](). |
| **Target Selection** | It queries tabs via `listTabs()`. It prioritizes `state.preferredTargetId`, then the currently `active` tab, and finally the last tab in the list [package/ego-browser/src/browser-runtime.ts:116-125](). |
| **Attachment** | Uses `Target.attachToTarget` with `flatten: true`. It also calls `Page.enable` on the new session to support dialog tracking [package/ego-browser/src/browser-runtime.ts:128-136](). |

### Recovery from Session Loss

The `browserCdp` function wraps `rawCdp` with an automatic retry mechanism [package/ego-browser/src/browser-runtime.ts:79-105](). If a command fails with a "Session not found" or "Target closed" error, the runtime:
1. Calls `invalidateSession()` to clear the stale `state.sessionId` and related caches [package/ego-browser/src/browser-runtime.ts:99,146-154]().
2. Calls `ensureSession()` to re-attach to the current or a new tab [package/ego-browser/src/browser-runtime.ts:100]().
3. Retries the original command exactly once with the fresh session [package/ego-browser/src/browser-runtime.ts:101]().

**Sources:**
- [package/ego-browser/src/browser-runtime.ts:79-154]()
- [package/ego-browser/src/state.ts:1-48]()

---

## Ego Error Handling

Errors from the native bindings are normalized via `ego-errors.ts`.

### Error Classification and Hard Stops
The system distinguishes between routable obstacles and "Hard Stops" [package/ego-browser/src/ego-errors.ts:123-128]().
- **EgoErrorCode**: Stable codes like `EGO_TASK_SPACE_USER_IN_CONTROL` are used for logic branching instead of human-readable messages [package/ego-browser/src/ego-errors.ts:21-37,81-90]().
- **Owned Wording**: For critical signals, `ego-browser` overrides native messages with specific agent instructions (e.g., how to `takeOver()` a space) [package/ego-browser/src/ego-errors.ts:48-65]().
- **Binding Failures**: `handleSendError` in the runtime catches failures that happen during the `sendCDPMessage` call itself (e.g., host disconnected) and rejects all pending requests with a normalized `EgoError` [package/ego-browser/src/browser-runtime.ts:224-230]().

**Sources:**
- [package/ego-browser/src/ego-errors.ts:1-180]()
- [package/ego-browser/src/browser-runtime.ts:224-230]()

---

## Technical Data Flow

The following diagram illustrates how a high-level `evaluate()` call flows through the CDP transport layer to the browser host.

### Entity Mapping: Script to Transport
Title: "JS Evaluation to CDP Message Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserScript["'Evaluate script in page'"]
    end

    subgraph "Code Entity Space"
        EVAL_FN["evaluate(pageFunction)"]
        RT_EVAL["runtimeEvaluate()"]
        BCDP["browserCdp()"]
        RAW_CDP["rawCdp()"]
        STATE["state.sessionId"]
        EGO_HOST["globalThis.ego.sendCDPMessage"]
    end

    UserScript --> EVAL_FN
    EVAL_FN -- "wraps in IIFE" --> RT_EVAL [package/ego-browser/src/cdp-eval.ts:39-64]()
    RT_EVAL -- "Method: Runtime.evaluate" --> BCDP [package/ego-browser/src/cdp-eval.ts:73-81]()
    BCDP -- "calls ensureSession()" --> STATE [package/ego-browser/src/browser-runtime.ts:91-93]()
    BCDP -- "passes sessionId" --> RAW_CDP [package/ego-browser/src/browser-runtime.ts:95]()
    RAW_CDP -- "JSON.stringify" --> EGO_HOST [package/ego-browser/src/browser-runtime.ts:48-53,70]()
```
**Sources:**
- [package/ego-browser/src/cdp-eval.ts:36-82]()
- [package/ego-browser/src/browser-runtime.ts:38-105]()

---

## JavaScript Evaluation Details

The `cdp-eval.ts` module provides the `evaluate()` and `cdp()` helpers used by agent scripts.

### `evaluate(pageFunction, arg)`
This function is a high-level wrapper around `Runtime.evaluate` [package/ego-browser/src/cdp-eval.ts:36-65]().
- **Function Wrapping**: If a Function object is passed, it is converted to a string and serialized with its argument [package/ego-browser/src/cdp-eval.ts:39-40]().
- **Auto-IIFE**: The `hasReturnStatement` parser detects if a string expression needs wrapping in `(function(){ ... })()` to ensure values are returned correctly via CDP [package/ego-browser/src/cdp-eval.ts:61-63,157-220]().
- **Unserializable Values**: The `decodeUnserializableJsValue` utility handles `NaN`, `Infinity`, and `BigInt` (suffixed with 'n') which CDP cannot pass via standard JSON `value` fields [package/ego-browser/src/cdp-eval.ts:112-114,133-150]().

### Target Attachment Logic
Title: "CDP Session and Target Logic"
```mermaid
sequenceDiagram
    participant S as "state.ts"
    participant BR as "browser-runtime.ts"
    participant H as "globalThis.ego"

    Note over S,H: Session Attachment Sequence
    BR->>H: "listTabs()" [package/ego-browser/src/browser-runtime.ts:116]()
    H-->>BR: "{ tabs: [...] }"
    BR->>BR: "Select target (active or preferred)"
    BR->>BR: "rawCdp('Target.attachToTarget', {targetId})" [package/ego-browser/src/browser-runtime.ts:128]()
    H-->>BR: "{ sessionId: '...' }"
    BR->>S: "Update state.sessionId" [package/ego-browser/src/browser-runtime.ts:133-134]()
```

**Sources:**
- [package/ego-browser/src/cdp-eval.ts:1-150]()
- [package/ego-browser/src/browser-runtime.ts:107-144]()
- [package/ego-browser/src/state.ts:1-48]()

---

# Page: Task Space Management

# Task Space Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/src/helpers.test.mjs](package/ego-browser/src/helpers.test.mjs)
- [package/ego-browser/src/helpers.ts](package/ego-browser/src/helpers.ts)
- [package/ego-browser/src/taskspace-e2e.test.mjs](package/ego-browser/src/taskspace-e2e.test.mjs)
- [skills/ego-browser/SKILL.md](skills/ego-browser/SKILL.md)

</details>



Task Space Management defines the lifecycle and control protocol for isolated browsing contexts within `ego-lite`. A Task Space allows an AI agent to operate in a dedicated environment that inherits the user's login state (cookies/auth) without interfering with the user's primary browser windows [package/ego-browser/src/helpers.ts:61-63](), [package/ego-browser/src/helpers.ts:131-133]().

## The Task Space Lifecycle

Because the `ego-browser` Node.js runtime is stateless and exits after every heredoc execution, agents must explicitly manage their connection to a named Task Space to maintain continuity across multiple rounds of interaction [skills/ego-browser/SKILL.md:65-67]().

### Initialization and Attachment
Every heredoc script should begin by calling `useOrCreateTaskSpace(nameOrId)`. This function checks for an existing space matching the provided name or numeric ID [package/ego-browser/src/helpers.ts:193-195]().
- If the space is missing, it creates a new one via `newTaskSpace` [package/ego-browser/src/helpers.ts:200]().
- If the space is **agent-owned**, it selects it for the current invocation via the `ego.useTaskSpace` bridge [package/ego-browser/src/helpers.ts:202-204]().
- If the space is **user-owned**, it selects it but does not claim it, causing subsequent commands to surface a `EGO_TASK_SPACE_USER_IN_CONTROL` error until `claimTaskSpace` is called [package/ego-browser/src/helpers.ts:205-212]().

### Completion
When a task is finished, `completeTaskSpace(nameOrId, options)` is called to signal the end of the lifecycle [package/ego-browser/src/helpers.ts:243-247]().
- **`keep: true`**: Dismisses the agent overlay but leaves the tabs open for the user to review. The space ownership remains with the agent [package/ego-browser/src/helpers.ts:255-257]().
- **`keep: false`**: Closes the Task Space and all associated tabs entirely via `ego.closeTaskSpace` [package/ego-browser/src/helpers.ts:260-264]().

### Logic Flow: Task Space Lifecycle
The following diagram illustrates the transition from a stateless CLI execution to a stateful Task Space managed by the browser backend.

"Task Space Lifecycle and Backend Interaction"
```mermaid
graph TD
    subgraph "CLI (Stateless Node Process)"
        A["run.ts Entry"] --> B["useOrCreateTaskSpace('task-1')"]
        B --> C["Perform Actions (click, type, etc.)"]
        C --> D["cliLog(result)"]
        D --> E["Exit Process"]
    end

    subgraph "Browser Backend (Stateful)"
        B -- "ego.useTaskSpace(id)" --> F["Task Space Context"]
        F -- "Persists Tabs/Cookies" --> F
        C -- "CDP via sendCDPMessage" --> F
    end

    subgraph "Finalization"
        G["completeTaskSpace(..., {keep: true})"] -- "ego.useTaskSpace(id)" --> H["Overlay Hidden"]
        I["completeTaskSpace(..., {keep: false})"] -- "ego.closeTaskSpace(id)" --> J["Destroy Context"]
    end
```
**Sources:** [package/ego-browser/src/helpers.ts:167-215](), [package/ego-browser/src/helpers.ts:243-272](), [package/ego-browser/src/run.ts:60-93]()

---

## Agent/User Control Handoff

`ego-lite` enforces a strict mutual exclusion protocol based on three ownership states: `agent`, `agentDelegatedToUser`, and `user` [package/ego-browser/src/helpers.ts:118-133](), [package/ego-browser/src/helpers.ts:143-145]().

### Handoff Protocol
1.  **Agent to User**: The agent calls `handOffTaskSpace()`. This sets the state to `agentDelegatedToUser`, hides the agent overlay, and allows the user to interact with the page (e.g., solving a CAPTCHA) [package/ego-browser/src/helpers.ts:221-235]().
2.  **User to Agent**:
    *   **Manual**: The agent calls `takeOverTaskSpace()`, which re-asserts `agent` ownership [package/ego-browser/src/helpers.ts:280-291]().
    *   **Polling**: The agent calls `waitForAgentControl()`, which blocks and polls until the user returns control via the browser GUI [package/ego-browser/src/helpers.ts:340-363]().

### The "User is Controlling" State
If an agent attempts a browser operation while the user has control, the native bridge returns an error with code `EGO_TASK_SPACE_USER_IN_CONTROL`. The runtime detects this via `isEgoUserControlError` and provides a guided message to the agent [package/ego-browser/src/ego-errors.ts:22-31](), [package/ego-browser/src/taskspace-e2e.test.mjs:33-35]().

### Control Handoff Sequence
This diagram maps the natural language "handoff" concept to the specific functions in `helpers.ts` and the `globalThis.ego` native bridge.

"Control Handoff Protocol"
```mermaid
sequenceDiagram
    participant A as Agent Script
    participant H as helpers.ts
    participant E as globalThis.ego (Native Bridge)
    participant U as User (Browser GUI)

    A->>H: handOffTaskSpace("my-task")
    H->>E: ego.useTaskSpace(id)
    Note over E,U: Ownership: agentDelegatedToUser
    
    rect rgb(240, 240, 240)
    Note right of A: Agent polls for return
    A->>H: waitForAgentControl("my-task")
    loop Every 2s
        H->>E: ego.useTaskSpace(id) (Probe)
        E-->>H: Error: EGO_TASK_SPACE_USER_IN_CONTROL
    end
    U->>E: Clicks "Return control to Agent"
    H->>E: ego.useTaskSpace(id) (Probe)
    E-->>H: Success (id)
    end
    
    H-->>A: Control Returned
```
**Sources:** [package/ego-browser/src/helpers.ts:221-235](), [package/ego-browser/src/helpers.ts:340-363](), [package/ego-browser/src/taskspace-e2e.test.mjs:25-39]()

---

## Implementation Details

### Task Space Resolution and Normalization
The runtime uses `normalizeTaskSpace` to ensure consistent object shapes, converting raw native bridge responses into a standard format including `taskId`, `id`, `name`, and `ownership` [package/ego-browser/src/helpers.ts:384-406](). `findMatchingTaskSpace` allows looking up spaces by either their human-readable name or numeric ID [package/ego-browser/src/helpers.ts:413-419]().

### Polling Logic
`waitForAgentControl` implements a polling mechanism that uses `ego.useTaskSpace(id)` as a probe [package/ego-browser/src/helpers.ts:353-356](). The native bridge is designed to reject this call if the user is currently in control, allowing the helper to wait until the user clicks the "Return control" button in the browser UI [package/ego-browser/src/taskspace-e2e.test.mjs:31-36]().

### Summary of Key Functions
| Function | File | Purpose |
| :--- | :--- | :--- |
| `listTaskSpaces` | [package/ego-browser/src/helpers.ts:107-115]() | Returns all active spaces from the `ego` runtime. |
| `useOrCreateTaskSpace` | [package/ego-browser/src/helpers.ts:193-215]() | Attaches the current Node process to a stateful browser context. |
| `claimTaskSpace` | [package/ego-browser/src/helpers.ts:302-318]() | Transfers ownership of a user-created space to the agent. |
| `completeTaskSpace` | [package/ego-browser/src/helpers.ts:243-272]() | Finalizes the task; either destroys the context or hands it to the user. |
| `handOffTaskSpace` | [package/ego-browser/src/helpers.ts:221-235]() | Voluntarily yields control to the human user. |
| `takeOverTaskSpace` | [package/ego-browser/src/helpers.ts:280-291]() | Forcibly re-asserts agent control over the space. |
| `waitForAgentControl` | [package/ego-browser/src/helpers.ts:340-363]() | Blocks execution until the user manually returns control via the GUI. |

**Sources:** [package/ego-browser/src/helpers.ts:107-431](), [package/ego-browser/src/ego-errors.ts:1-35](), [package/ego-browser/src/taskspace-e2e.test.mjs:6-79]()

---

# Page: Driver Layer

# Driver Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package/ego-browser/src/driver/observe.test.mjs](package/ego-browser/src/driver/observe.test.mjs)
- [package/ego-browser/src/driver/observe.ts](package/ego-browser/src/driver/observe.ts)
- [package/ego-browser/src/run-output-sink.test.mjs](package/ego-browser/src/run-output-sink.test.mjs)
- [package/ego-browser/src/run.ts](package/ego-browser/src/run.ts)

</details>



The `driver/` subdirectory in `package/ego-browser/src/` contains capability-scoped modules responsible for translating high-level helper calls into Chrome DevTools Protocol (CDP) commands. These modules form the core of how `ego-lite` interacts with the browser, abstracting away the complexities of CDP for agent scripts. Each driver module focuses on a specific area of browser interaction, such as input, navigation, or observation.

This page provides a high-level overview of these driver modules and their roles. For detailed explanations of each driver's functionality, including specific helper functions and their underlying CDP interactions, refer to the linked child pages.

Sources:
- [package/ego-browser/src/helpers.ts:1-20]()
- [CONTRIBUTING.md:50-56]()

## Driver Module Overview

The `driver/` directory organizes browser interaction logic into distinct files, each handling a specific set of functionalities. This modular approach enhances maintainability and clarity, allowing developers to quickly locate and understand the code responsible for a particular browser action.

The main `helpers.ts` file re-exports functions from these driver modules, making them available to agent scripts. For example, `click` from `pointer.ts` and `snapshot` from `observe.ts` are directly exposed as top-level helpers via the `helperContext`.

The following diagram illustrates the relationship between the `helpers.ts` entry point and the individual driver modules:

### Driver Architecture
```mermaid
graph TD
    subgraph "Agent Script"
        A["Agent Heredoc (stdin)"]
    end

    subgraph "ego-browser Node.js Runtime"
        A -- "Calls Helper" --> H["src/helpers.ts (helperContext)"]
        H -- "Logic Delegate" --> P["driver/pointer.ts"]
        H -- "Logic Delegate" --> K["driver/keyboard.ts"]
        H -- "Logic Delegate" --> N["driver/nav.ts"]
        H -- "Logic Delegate" --> O["driver/observe.ts"]
        H -- "Logic Delegate" --> W["driver/waits.ts"]
        H -- "Logic Delegate" --> F["driver/files.ts"]
        H -- "Logic Delegate" --> S["driver/screencast.ts"]
    end

    subgraph "CDP Communication"
        P -- "cdp()" --> CDP_API["browser-runtime.ts (sendCDPMessage)"]
        K -- "cdp()" --> CDP_API
        N -- "cdp()" --> CDP_API
        O -- "cdp()" --> CDP_API
        W -- "cdp()" --> CDP_API
        F -- "cdp()" --> CDP_API
        S -- "cdp()" --> CDP_API
    end

    CDP_API -- "JSON-RPC" --> Browser["ego-browser (Chromium)"]
```
Sources:
- [package/ego-browser/src/helpers.ts:25-56]()
- [CONTRIBUTING.md:143-173]()
- [AGENTS.md:8-23]()

### Page Observation: Snapshots and Screenshots

The `observe.ts` module provides functionalities for capturing the state of the web page, including text snapshots, raw DOM snapshots, and screenshots. It also handles evaluating JavaScript expressions within the page context and draining browser events via `drainEvents`. This module is crucial for agents to perceive the current state of the UI and populates the `browserRefMap` used for element resolution.

For details on the `snapshot` workflow, how `browserSnapshotRefsToRefMap` is populated, `captureScreenshot` with DPR scaling, and `drainEvents`, see [Page Observation: Snapshots and Screenshots](#3.1).

Sources:
- [package/ego-browser/src/driver/observe.ts:45-80]()
- [package/ego-browser/src/driver/observe.ts:97-139]()
- [AGENTS.md:17-18]()

### Element Resolution and the RefMap

The `element-resolver.ts` module is responsible for locating elements on the page based on various input types, such as `@N` references, `loc=` locators, CSS selectors, and XPath expressions. It translates these high-level references into `backendNodeId` or `objectId` for CDP interactions. This module is fundamental for any helper that needs to interact with a specific element.

For a deep dive into how `@N` refs, `loc=` locators, CSS selectors, and XPath are resolved, the `RefMap` data structure, `parseRef`, stale-ref fallback via the Accessibility tree, and iframe session routing, see [Element Resolution and the RefMap](#3.2).

Sources:
- [package/ego-browser/src/element-resolver.ts:1-20]()
- [AGENTS.md:16-17]()

### Pointer and Keyboard Input

The `pointer.ts` and `keyboard.ts` modules manage all user input simulations. `pointer.ts` handles mouse-related actions like `click`, `doubleClick`, `hover`, `dragMouse`, and various scrolling operations. `keyboard.ts` manages keyboard interactions such as `pressKey`, `typeText`, `fillInput`, and `dispatchKey`. These modules utilize CDP's `Input.dispatchMouseEvent` and `Input.dispatchKeyEvent` to simulate user input.

For detailed information on CDP `Input` dispatching, key definition mapping, modifier bitfields, and the input event synchronization pattern for reactive frameworks, see [Pointer and Keyboard Input](#3.3).

Sources:
- [CONTRIBUTING.md:51-52]()
- [AGENTS.md:18-18]()

### Navigation, Waits, and File Uploads

This category encompasses several modules that manage page navigation, waiting conditions, and file interactions.
- `nav.ts` provides helpers for navigating to URLs (`gotoUrl`, `gotoAndWait`), managing tabs (`listTabs`, `currentTab`, `switchTab`, `newTab`, `openOrReuseTab`), and handling iframes (`iframeTarget`).
- `waits.ts` offers functions to pause execution until specific conditions are met, such as `waitForLoad`, `waitForElement`, and `waitForNetworkIdle`.
- `files.ts` handles file upload operations via `uploadFile`.
- `downloads.ts` handles monitoring and managing browser file downloads.

For comprehensive details on navigation, tab management, wait primitives, and file operations, see [Navigation, Waits, and File Uploads](#3.4).

Sources:
- [CONTRIBUTING.md:53-56]()
- [AGENTS.md:18-18]()

### Screencast and Video Recording

The `screencast.ts` driver provides the ability to record the browser viewport to a video file. It leverages CDP `Page.startScreencast` to receive frames and uses an internal `VideoRecorder` class (which typically wraps `ffmpeg`) to encode these frames into a WebM file.

For details on `startScreencast`, `stopScreencast`, the `VideoRecorder` implementation, and the `EGO_BROWSER_FFMPEG_PATH` configuration, see [Screencast and Video Recording](#3.5).

Sources:
- [package/ego-browser/src/helpers.ts:55-56]()
- [AGENTS.md:18-18]()

### Input Resolution Mapping
This diagram shows how natural language intent (like "click the button") flows through the code entities in the driver layer to resolve an element and dispatch an event.

```mermaid
graph LR
    subgraph "Input Logic"
        C["click(refOrSelector)"]
    end

    subgraph "Resolution Logic"
        ER["element-resolver.ts"]
        RM["RefMap (@N)"]
        AC["Accessibility Tree"]
    end

    subgraph "CDP Driver"
        P["driver/pointer.ts"]
        DIS["Input.dispatchMouseEvent"]
    end

    C --> ER
    ER -- "Lookup" --> RM
    ER -- "Fallback" --> AC
    ER -- "backendNodeId" --> P
    P --> DIS
```
Sources:
- [package/ego-browser/src/element-resolver.ts:1-17]()
- [package/ego-browser/src/driver/observe.ts:82-90]()
- [AGENTS.md:16-18]()

---

# Page: Page Observation: Snapshots and Screenshots

# Page Observation: Snapshots and Screenshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/scripts/real-browser-e2e/cases/observation.mjs](package/ego-browser/scripts/real-browser-e2e/cases/observation.mjs)
- [package/ego-browser/scripts/real-browser-e2e/cases/shared.mjs](package/ego-browser/scripts/real-browser-e2e/cases/shared.mjs)
- [package/ego-browser/scripts/real-browser-e2e/cases/workflows.mjs](package/ego-browser/scripts/real-browser-e2e/cases/workflows.mjs)
- [package/ego-browser/src/driver/observe.test.mjs](package/ego-browser/src/driver/observe.test.mjs)
- [package/ego-browser/src/driver/observe.ts](package/ego-browser/src/driver/observe.ts)
- [package/ego-browser/src/run-output-sink.test.mjs](package/ego-browser/src/run-output-sink.test.mjs)
- [package/ego-browser/src/run.ts](package/ego-browser/src/run.ts)

</details>



The observation layer in `ego-lite` is responsible for extracting the state of the browser page into formats suitable for both human inspection and agent consumption. This system centers on `package/ego-browser/src/driver/observe.ts`, which provides the high-level API for capturing accessibility-based snapshots, text representations, and visual screenshots.

## Snapshot Workflow and the RefMap

The core of the agent's "vision" is the snapshot system. Unlike a raw HTML dump, a snapshot in `ego-lite` captures a structured representation of the page, often focused on interactive elements and accessibility information.

### Data Flow: From CDP to RefMap
When `snapshotRaw()` is called, it interacts with the `browserEgo()` runtime to retrieve page data. A critical side effect of this process is the population of the `browserRefMap`, which enables the agent to refer to elements using short handles like `@1`, `@2`, etc.

1.  **Request**: `snapshotRaw()` calls `browserEgo().snapshot(options)` [package/ego-browser/src/driver/observe.ts:52-52]().
2.  **Mapping**: The returned `refs` (references to elements found in the snapshot) are passed to `browserSnapshotRefsToRefMap` to populate the `browserRefMap` [package/ego-browser/src/driver/observe.ts:61-61]().
3.  **Persistence**: The `browserRefMap` stores the association between the shorthand ID (e.g., "1"), the `backendNodeId`, the accessibility `role`, and the element `name` [package/ego-browser/src/ref-state.ts:19-19]().

### Automatic Ref Refresh
To prevent errors when an agent attempts to interact with a reference before a snapshot has been taken (or after a page clear), the system implements an "ensure" pattern. The `ensureRefMapForRef` function checks if a provided string is a reference (e.g., `@5`) and if the `browserRefMap` is currently empty. If so, it triggers an automatic `snapshotRaw()` to populate the map before the operation proceeds [package/ego-browser/src/ref-state.ts:24]().

### Hard Stop Handling
If the browser is under user control (e.g., the user is manually interacting with the page), `browserEgo().snapshot()` will reject with a specific error code like `EGO_TASK_SPACE_USER_IN_CONTROL` [package/ego-browser/src/run-output-sink.test.mjs:31-41](). The `snapshotRaw` function catches these rejections and routes them through `buildEgoError` [package/ego-browser/src/driver/observe.ts:51-60](). This ensures that the CLI output sink can suppress repeated "hard stop" messages and instead provide unified guidance to the agent [package/ego-browser/src/run.ts:129-130]().

### Snapshot Logic Entity Mapping
The following diagram illustrates how the high-level observation functions interact with the internal state management.

**Observation and Reference Mapping**
```mermaid
graph TD
    subgraph "Observation API (observe.ts)"
        A["snapshot()"] --> B["snapshotRaw()"]
        C["elementCenter()"]
    end

    subgraph "State Management (ref-state.ts)"
        D["browserRefMap"]
        E["ensureRefMapForRef()"]
        F["registerSnapshotForRefRefresh()"]
    end

    subgraph "Runtime (browser-runtime.ts)"
        G["browserEgo().snapshot()"]
        H["browserSnapshotRefsToRefMap()"]
    end

    B -- "1. Request Data" --> G
    G -- "2. Return Refs" --> H
    H -- "3. Populate" --> D
    C -- "Check Ref" --> E
    E -- "If Empty, Trigger" --> B
    F -- "Link Refresh Logic" --> B
```
Sources: [package/ego-browser/src/driver/observe.ts:49-63](), [package/ego-browser/src/ref-state.ts:24](), [package/ego-browser/src/driver/observe.ts:82-90](), [package/ego-browser/src/run-output-sink.test.mjs:140-171]()

## Snapshot Content (`snapshot`)

The `snapshot` function is the primary tool used by agents to "read" the page. It applies a set of opinionated defaults to `snapshotRaw` to maximize the agent's ability to navigate effectively.

| Option | Default | Description |
| :--- | :--- | :--- |
| `scope` | `"full_page"` | Determines if the snapshot covers only the current viewport or the entire scrollable area [package/ego-browser/src/driver/observe.ts:75-75](). |
| `includeActionMarks` | `true` | Includes markers that indicate where interactions (clicks, types) can occur [package/ego-browser/src/driver/observe.ts:76-76](). |
| `includeStableLocator` | `true` | Includes unique identifiers for elements to assist in robust re-selection [package/ego-browser/src/driver/observe.ts:77-77](). |

Sources: [package/ego-browser/src/driver/observe.ts:73-80](), [package/ego-browser/scripts/real-browser-e2e/cases/observation.mjs:6-22]()

## Screenshots and DPR Scaling

The `screenshot` function handles the complexity of physical vs. logical pixel scaling. Browsers on high-resolution displays (Retina) use a `devicePixelRatio` (DPR) greater than 1. If not accounted for, a clip defined in CSS pixels will capture the wrong area of the physical image.

### Scaling Logic
1.  **DPR Detection**: The function executes `window.devicePixelRatio` in the browser context via `evaluate` [package/ego-browser/src/driver/observe.ts:116-116]().
2.  **Scale Calculation**: A `cssScale` is calculated as `1 / dpr` [package/ego-browser/src/driver/observe.ts:117-117]().
3.  **Clip Adjustment**:
    *   If a specific `clip` is provided, the `scale` is applied to the CDP parameters [package/ego-browser/src/driver/observe.ts:119-119]().
    *   If no clip is provided, it uses `pageInfo()` to determine the page width (`pw`/`w`) and height (`ph`/`h`) and constructs a clip covering the entire page or viewport [package/ego-browser/src/driver/observe.ts:125-131]().
4.  **Capture**: The command `Page.captureScreenshot` is sent via CDP with the adjusted parameters [package/ego-browser/src/driver/observe.ts:135-135]().

### Native Dialog Handling
If a native JavaScript dialog (alert, confirm, prompt) is open, the browser blocks JavaScript execution. In this state, `screenshot` detects the dialog via `pendingDialog()` [package/ego-browser/src/browser-runtime.ts:14-14]() and falls back to a "raw" screenshot mode that skips DPR evaluation to avoid a hang [package/ego-browser/src/driver/observe.ts:115-124]().

### File Persistence
Screenshots are saved as PNG files. By default, they are written to the system `tmpdir()` with a filename incorporating the process PID and a sequence number (`screenshotSeq`) to avoid collisions between parallel agent tasks [package/ego-browser/src/driver/observe.ts:97-100](). The function ensures the parent directory exists before writing [package/ego-browser/src/driver/observe.ts:136-136]().

Sources: [package/ego-browser/src/driver/observe.ts:95-139](), [package/ego-browser/src/driver/observe.test.mjs:65-95](), [package/ego-browser/scripts/real-browser-e2e/cases/observation.mjs:85-106]()

## Element Evaluation and Events

### Element Center Resolution
`elementCenter(selectorOrRef)` is used to find the clickable coordinates of an element. It first ensures the `browserRefMap` is ready and then uses `resolveElementCenter` to calculate the viewport coordinates [package/ego-browser/src/driver/observe.ts:82-90](). This function supports CSS selectors, XPath, and `@N` references [package/ego-browser/scripts/real-browser-e2e/cases/observation.mjs:31-52]().

### Event Draining
The `drainEvents()` function flushes the buffer of asynchronous browser events collected by the runtime via `drainBrowserEvents()` [package/ego-browser/src/driver/observe.ts:45-47](). This allows agents to process network events or console logs that occurred during previous actions [package/ego-browser/scripts/real-browser-e2e/cases/observation.mjs:108-113]().

**Observation Logic Data Flow**
```mermaid
graph LR
    subgraph "Node.js (observe.ts)"
        A["screenshot()"] -- "1. evaluate DPR" --> B["CDP: Runtime.evaluate"]
        A -- "2. capture" --> C["CDP: Page.captureScreenshot"]
    end

    subgraph "Browser Process"
        B -- "Returns 2.0" --> A
        C -- "Returns Base64 Data" --> D["Buffer.from(data, 'base64')"]
    end

    subgraph "File System"
        D --> E["state.writeFile(path)"]
    end
```
Sources: [package/ego-browser/src/driver/observe.ts:116-137](), [package/ego-browser/src/state.js:5-5](), [package/ego-browser/src/driver/observe.test.mjs:115-117]()

---

# Page: Element Resolution and the RefMap

# Element Resolution and the RefMap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/scripts/real-browser-e2e/cases/playwright-locators.mjs](package/ego-browser/scripts/real-browser-e2e/cases/playwright-locators.mjs)
- [package/ego-browser/src/driver/locator.test.mjs](package/ego-browser/src/driver/locator.test.mjs)
- [package/ego-browser/src/driver/locator.ts](package/ego-browser/src/driver/locator.ts)
- [package/ego-browser/src/element-resolver.test.mjs](package/ego-browser/src/element-resolver.test.mjs)
- [package/ego-browser/src/element-resolver.ts](package/ego-browser/src/element-resolver.ts)
- [package/ego-browser/src/locator-query.ts](package/ego-browser/src/locator-query.ts)
- [package/ego-browser/src/ref-map.ts](package/ego-browser/src/ref-map.ts)
- [package/ego-browser/src/ref-state.ts](package/ego-browser/src/ref-state.ts)

</details>



The element resolution system in `ego-lite` is responsible for translating various string-based identifiers (refs, locators, CSS, XPath) into concrete Chrome DevTools Protocol (CDP) handles. It manages the mapping between the agent's natural language view (e.g., `@1`) and the browser's internal node identifiers.

## Overview of Element Resolution

Resolution is handled primarily by `element-resolver.ts`, which provides two main entry points:
1.  `resolveElementCenter`: Returns `{x, y}` coordinates and the relevant `sessionId` for pointer interactions [package/ego-browser/src/element-resolver.ts:63-147]().
2.  `resolveElementObjectId`: Returns a CDP `Runtime.RemoteObjectId` and `sessionId` for script execution or property inspection [package/ego-browser/src/element-resolver.ts:149-238]().

### Input Types and Parsing Logic
The resolver supports several input formats, evaluated in the following priority:

| Input Format | Example | Resolution Strategy |
| :--- | :--- | :--- |
| **Reference** | `@5`, `ref=5`, `5` | Look up in `RefMap`. Fall back to Accessibility Tree if `backendNodeId` is stale [package/ego-browser/src/element-resolver.ts:71-119](). |
| **Locator** | `loc=role:button`, `loc=css:.btn` | Parse via `parseLocator` and use CDP `Accessibility` or `DOM` APIs [package/ego-browser/src/element-resolver.ts:121-124](). |
| **Selector** | `div > span`, `//button` | Evaluate via `Runtime.evaluate` using `document.querySelector` or XPath [package/ego-browser/src/element-resolver.ts:126-146](). |

**Sources:** [package/ego-browser/src/element-resolver.ts:1-238](), [package/ego-browser/src/ref-map.ts:43-55]()

## The RefMap Data Structure

The `RefMap` class acts as a registry for elements discovered during a page snapshot. It stores metadata that allows the system to recover an element even if the DOM has changed slightly.

### RefMap Entry Schema
Each entry in the `RefMap` contains:
*   `backendNodeId`: A stable-ish CDP identifier for the node [package/ego-browser/src/ref-map.ts:21]().
*   `role` & `name`: Accessibility properties used for stale-ref recovery [package/ego-browser/src/ref-map.ts:22-23]().
*   `nth`: The occurrence index for the role/name combination [package/ego-browser/src/ref-map.ts:24]().
*   `frameId`: The ID of the iframe containing the element [package/ego-browser/src/ref-map.ts:26]().

**Sources:** [package/ego-browser/src/ref-map.ts:1-41]()

## Data Flow: From Ref to CDP Handle

The following diagram illustrates how a reference like `@1` is resolved to a `backendNodeId` or `objectId`, including the fallback mechanism for stale nodes.

### Ref Resolution and Fallback Logic
```mermaid
graph TD
    A["Input: '@1'"] --> B["parseRef(input)"]
    B --> C["refMap.get('1')"]
    C --> D{"Entry Found?"}
    D -- "No" --> E["Throw ElementResolutionError (transient)"]
    D -- "Yes" --> F{"backendNodeId exists?"}
    
    F -- "Yes" --> G["Try DOM.resolveNode"]
    G -- "Success" --> H["Return objectId"]
    G -- "Stale / Error" --> I["Fallback: findBackendNodeIdByRoleName"]
    
    F -- "No" --> I
    I --> J["Search AX Tree (role, name, nth)"]
    J -- "Found" --> K["DOM.resolveNode(newBackendNodeId)"]
    J -- "Not Found" --> L["Throw ElementResolutionError (permanent)"]
    K --> H
```
**Sources:** [package/ego-browser/src/element-resolver.ts:156-209](), [package/ego-browser/src/ref-map.ts:43-55]()

## Stale-Ref Fallback via Accessibility Tree

When a `backendNodeId` becomes invalid (e.g., due to a React re-render), the resolver attempts to re-locate the element using the Accessibility (AX) tree metadata stored in the `RefMap`.

1.  **Initial Attempt**: The resolver tries `DOM.resolveNode` (for `objectId`) or `DOM.getBoxModel` (for coordinates) using the cached `backendNodeId` [package/ego-browser/src/element-resolver.ts:168-181]().
2.  **Recovery**: If the node is gone or stale, `findBackendNodeIdByRoleName` is called [package/ego-browser/src/element-resolver.ts:186-194]().
3.  **AX Tree Search**: It queries the CDP for nodes matching the stored `role`, `name`, and `nth` index within the specific `frameId` [package/ego-browser/src/element-resolver.ts:26-31]().

**Sources:** [package/ego-browser/src/element-resolver.ts:149-209]()

## Iframe Session Routing

Elements residing in iframes require CDP commands to be sent to the specific session associated with that iframe.

*   The `RefMap` stores the `frameId` for every discovered element [package/ego-browser/src/ref-map.ts:26]().
*   `resolveFrameSession` maps the `frameId` to a `sessionId` using the `iframeSessions` map [package/ego-browser/src/element-resolver.ts:240-248]().
*   All CDP calls within the resolver (e.g., `DOM.getBoxModel`, `Runtime.evaluate`) use the `effectiveSessionId` [package/ego-browser/src/element-resolver.ts:87, 134]().

**Sources:** [package/ego-browser/src/element-resolver.ts:240-248](), [package/ego-browser/src/ref-map.ts:12-28]()

## Component Interaction Map

This diagram bridges the Natural Language space (Refs/Selectors) to the internal Code Entity space.

### System Mapping: Resolution to Code Entities
```mermaid
graph LR
    subgraph "Natural Language Space"
        REF["'@1' (Reference)"]
        LOC["'loc=role:button' (Locator)"]
        CSS["'.submit-btn' (Selector)"]
    end

    subgraph "Code Entity Space (element-resolver.ts)"
        RESOLVE["resolveElementObjectId()"]
        PARSE_REF["parseRef()"]
        PARSE_LOC["parseLocator()"]
        BUILD_JS["buildFindElementJs()"]
    end

    subgraph "State & CDP"
        REF_MAP["RefMap (ref-state.ts)"]
        CDP_DOM["DOM.resolveNode"]
        CDP_RUNTIME["Runtime.evaluate"]
    end

    REF --> PARSE_REF
    PARSE_REF --> REF_MAP
    REF_MAP --> RESOLVE
    
    LOC --> PARSE_LOC
    PARSE_LOC --> RESOLVE
    
    CSS --> BUILD_JS
    BUILD_JS --> RESOLVE

    RESOLVE --> CDP_DOM
    RESOLVE --> CDP_RUNTIME
```
**Sources:** [package/ego-browser/src/element-resolver.ts:1-238](), [package/ego-browser/src/ref-state.ts:3](), [package/ego-browser/src/ref-map.ts:43-55]()

## Chained Operations and Locators

The `locator.ts` driver provides a high-level API for element interaction and property inspection. It utilizes `locator-query.ts` to build complex JavaScript expressions for execution within the browser context.

*   **Chained Locators**: Supports scoping (descendant search) and filtering (by text, visibility, or sub-elements) via `internal:scope` and `internal:filter` markers [package/ego-browser/src/locator-query.ts:31-46]().
*   **Expression Building**: `queryAllExpression` translates locators (like `testid:`, `role:`, `alt:`) into `document.querySelectorAll` or AX tree searches [package/ego-browser/src/locator-query.ts:21-117]().
*   **Property Accessors**: Helpers like `textContent`, `inputValue`, and `isVisible` use `resolveAndCall` to execute specialized logic on the resolved element [package/ego-browser/src/driver/locator.ts:16-111]().

### Auto-Refresh and Strictness
*   **Auto-Refresh**: `ensureRefMapForRef` automatically triggers a page snapshot if an agent refers to a `@N` ref but the `RefMap` is currently empty [package/ego-browser/src/ref-state.ts:12-24]().
*   **Strictness**: Resolution enforces strictness for actions. If a selector matches multiple elements, it throws a "permanent" `ElementResolutionError` to prevent ambiguous interactions [package/ego-browser/src/element-resolver.ts:52-61]().

**Sources:** [package/ego-browser/src/driver/locator.ts:1-111](), [package/ego-browser/src/locator-query.ts:21-117](), [package/ego-browser/src/ref-state.ts:12-24]()

---

# Page: Pointer and Keyboard Input

# Pointer and Keyboard Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/scripts/real-browser-e2e/cases/keyboard.mjs](package/ego-browser/scripts/real-browser-e2e/cases/keyboard.mjs)
- [package/ego-browser/src/driver/keyboard.test.mjs](package/ego-browser/src/driver/keyboard.test.mjs)
- [package/ego-browser/src/driver/keyboard.ts](package/ego-browser/src/driver/keyboard.ts)
- [package/ego-browser/src/driver/load.ts](package/ego-browser/src/driver/load.ts)
- [package/ego-browser/src/driver/pointer.test.mjs](package/ego-browser/src/driver/pointer.test.mjs)
- [package/ego-browser/src/driver/pointer.ts](package/ego-browser/src/driver/pointer.ts)

</details>



The `ego-lite` driver layer provides high-level abstractions for simulating human-like interactions. These interactions are primarily implemented through the Chrome DevTools Protocol (CDP) `Input` domain, which allows for "trusted" input events that bypass certain security restrictions and more closely mimic OS-level events than synthetic DOM events.

## Pointer Interactions

The `pointer.ts` module manages mouse and wheel-like interactions. It handles coordinate resolution, button states, and complex movement sequences like dragging.

### Mouse Target Resolution
Input helpers accept a polymorphic `MouseTarget` type. This allows agents to specify targets using CSS selectors, `@ref` pointers from snapshots, or absolute/relative coordinates.

| Target Format | Description | Implementation |
| :--- | :--- | :--- |
| `string` | CSS selector or `@ref`. | Resolves to the center of the element. |
| `[number, number]` | Viewport coordinates `[x, y]`. | Used directly as CSS pixels. |
| `{x, y}` | Viewport coordinates object. | Used directly as CSS pixels. |
| `{selector}` | CSS selector or `@ref`. | Resolves to the center of the element. |
| `{selector, x, y}` | Element relative. | Top-left of element + offset `x`/`y`. |

Sources: [package/ego-browser/src/driver/pointer.ts:13-17](), [package/ego-browser/src/driver/pointer.ts:44-55](), [package/ego-browser/src/driver/pointer.ts:64-64]()

### Implementation Details
Pointer actions are dispatched via `Input.dispatchMouseEvent`. For actions like `click`, the driver handles the full lifecycle of `mouseMoved`, `mousePressed`, followed by `mouseReleased`.

*   **Clicking**: `click(target, options)` calculates the target point, installs a click probe to verify event delivery, and dispatches the CDP event sequence [package/ego-browser/src/driver/pointer.ts:63-95]().
*   **Dragging**: `drag(points, options)` requires at least two points. It dispatches `mousePressed` at the first point, a series of `mouseMoved` events for intermediate points with optional delays, and `mouseReleased` at the final destination [package/ego-browser/src/driver/pointer.ts:138-190]().
*   **Scrolling**:
    1.  `wheel()`: Uses `Input.dispatchMouseEvent` with `type: "mouseWheel"`. If the page is not visible or focused, it falls back to a synthetic `WheelEvent` in the page context [package/ego-browser/src/driver/pointer.ts:245-288]().
    2.  `scrollBy()` / `scrollToBottomUntil()`: Uses `window.scrollBy` or `window.scrollTo` via page JavaScript for DOM-based scrolling [package/ego-browser/src/driver/pointer.ts:302-313](), [package/ego-browser/src/driver/pointer.ts:324-353]().

### Pointer Data Flow
The following diagram illustrates how a high-level `click` command is translated into CDP commands and routed to the correct browser session.

**Title: Pointer Interaction Flow**
```mermaid
graph TD
    A["Agent Call: click('@1')"] --> B["resolveMouseTarget('@1')"]
    B --> C["elementCenter(objectId)"]
    C --> D["Point {x, y, sessionId}"]
    D --> E["installClickProbe(Point)"]
    E --> F["dispatchMouse('mouseMoved')"]
    F --> G["dispatchMouse('mousePressed')"]
    G --> H["dispatchMouse('mouseReleased')"]
    H --> I["finishClickProbe(Point)"]
    I --> J["Browser Action Completed"]

    subgraph "Element Resolution"
    B
    C
    end
```
Sources: [package/ego-browser/src/driver/pointer.ts:63-95](), [package/ego-browser/src/driver/pointer.ts:225-243]()

## Keyboard Interactions

The `keyboard.ts` module provides utilities for typing text and pressing specific keys. It maps human-readable key names to the specific virtual key codes (`vk`) and scan codes required by CDP.

### Key Mapping and Modifiers
The `KEYS` constant maps common non-printable keys (Enter, Tab, etc.) to their Windows Virtual Key Codes and CDP-compatible string identifiers [package/ego-browser/src/driver/keyboard.ts:22-41](). For printable characters, the `keyDefinition` function dynamically generates the `vk` using the character's code point and assigns standard `code` strings (e.g., "KeyA") [package/ego-browser/src/driver/keyboard.ts:49-62]().

**Modifier Bitfields:**
CDP uses a bitfield for modifier keys:
*   **Alt**: 1
*   **Control**: 2
*   **Meta/Cmd**: 4
*   **Shift**: 8

Sources: [package/ego-browser/src/driver/keyboard.ts:80-85](), [package/ego-browser/src/driver/keyboard.ts:104-130]()

### Core Keyboard Functions

| Function | Method | Description |
| :--- | :--- | :--- |
| `press` | `Input.dispatchKeyEvent` | Sends `keyDown` and `keyUp`. Automatically handles "selectAll" editing commands if `Ctrl+A` or `Cmd+A` is detected [package/ego-browser/src/driver/keyboard.ts:203-242](). |
| `typeText` | `Input.insertText` | Directly inserts a string into the currently focused element. Faster than individual key presses [package/ego-browser/src/driver/keyboard.ts:324-329](). |
| `fillInput` | Hybrid | Focuses an element, clears it (optional), inserts text, and dispatches `input` and `change` events [package/ego-browser/src/driver/keyboard.ts:271-309](). |
| `dispatchKey` | `KeyboardEvent` | Dispatches a synthetic DOM event via `dispatchEvent`. Useful for specific manual event triggers [package/ego-browser/src/driver/keyboard.ts:339-350](). |

Sources: [package/ego-browser/src/driver/keyboard.ts:203-242](), [package/ego-browser/src/driver/keyboard.ts:271-309](), [package/ego-browser/src/driver/keyboard.ts:324-329]()

## Reactive Framework Synchronization

A significant challenge in browser automation is ensuring that reactive frameworks (like React, Vue, or Svelte) register input changes. Standard CDP `insertText` does not always trigger the necessary DOM events that these frameworks use to sync state.

The `fillInput` function implements a specific synchronization pattern:
1.  **Resolve and Focus**: Locates the element and calls `.focus()` via `resolveAndCall` [package/ego-browser/src/driver/keyboard.ts:277-281]().
2.  **Clear**: (Optional) If `clearFirst` is true, it selects all text and presses `Backspace` [package/ego-browser/src/driver/keyboard.ts:285-289]().
3.  **Insert**: Uses `Input.insertText` for the actual data entry [package/ego-browser/src/driver/keyboard.ts:291-294]().
4.  **Sync**: Dispatches both `input` and `change` events to ensure the framework's internal state matches the DOM [package/ego-browser/src/driver/keyboard.ts:296-308]().

**Title: fillInput Synchronization Pattern**
```mermaid
sequenceDiagram
    participant A as Agent
    participant D as Driver (keyboard.ts)
    participant C as CDP (Input/Runtime)
    participant P as Page DOM

    A->>D: fillInput("#search", "ego-lite")
    D->>C: Runtime.callFunctionOn (focus)
    C->>P: element.focus()
    Note over D,C: Optional: selectAll + Backspace
    D->>C: Input.insertText ("ego-lite")
    C->>P: [Text Inserted]
    D->>C: Runtime.callFunctionOn (sync)
    C->>P: dispatchEvent('input'); dispatchEvent('change')
    P-->>A: Input Complete
```
Sources: [package/ego-browser/src/driver/keyboard.ts:271-309]()

## Input Probes and Fallbacks
To handle scenarios where CDP input dispatch is ignored or blocked (e.g., by the browser's focus state or specific security policies), `ego-lite` uses a "Probe" pattern. Before dispatching an event, it installs a probe in the page via `Runtime.evaluate`. After dispatching, it checks the probe to see if the event was actually received by the DOM. If not, it can trigger a synthetic fallback event by dispatching a standard `KeyboardEvent` or `MouseEvent` directly in the page context.

Sources: [package/ego-browser/src/driver/keyboard.ts:216-241](), [package/ego-browser/src/driver/pointer.ts:70-93](), [package/ego-browser/src/driver/keyboard.test.mjs:216-270]()

---

# Page: Navigation, Waits, and File Uploads

# Navigation, Waits, and File Uploads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/scripts/real-browser-e2e/cases/playwright-url-waits.mjs](package/ego-browser/scripts/real-browser-e2e/cases/playwright-url-waits.mjs)
- [package/ego-browser/src/driver/downloads.ts](package/ego-browser/src/driver/downloads.ts)
- [package/ego-browser/src/driver/element-ops.ts](package/ego-browser/src/driver/element-ops.ts)
- [package/ego-browser/src/driver/files.ts](package/ego-browser/src/driver/files.ts)
- [package/ego-browser/src/driver/nav.test.mjs](package/ego-browser/src/driver/nav.test.mjs)
- [package/ego-browser/src/driver/nav.ts](package/ego-browser/src/driver/nav.ts)
- [package/ego-browser/src/driver/waits.test.mjs](package/ego-browser/src/driver/waits.test.mjs)
- [package/ego-browser/src/driver/waits.ts](package/ego-browser/src/driver/waits.ts)

</details>



This page details the driver-layer modules responsible for controlling the browser's lifecycle, managing page state transitions, synchronizing with asynchronous network or DOM events, and handling file system interactions.

## Navigation Management

The `nav.ts` module provides high-level abstractions over Chrome DevTools Protocol (CDP) `Target` and `Page` domains. It manages tab lifecycle, URL navigation, and session attachment logic.

### Tab and Session Control
`ego-lite` maintains a preferred target session. When switching tabs via `switchTab`, the system invalidates the current session and updates the preferred target to ensure subsequent CDP commands route to the correct tab [package/ego-browser/src/driver/nav.ts:158-160]().

Key functions include:
*   **`listTabs`**: Retrieves all open targets from the browser runtime, optionally filtering out internal `chrome://` or `devtools://` pages [package/ego-browser/src/driver/nav.ts:112-133]().
*   **`switchTab`**: Activates a specific `targetId`, invalidates the local session cache, and sets the new preferred target [package/ego-browser/src/driver/nav.ts:153-161]().
*   **`newTab`**: Instructs the browser runtime to create a new tab and returns its `targetId` [package/ego-browser/src/driver/nav.ts:168-174]().
*   **`openOrReuseTab`**: Implements a "singleton" tab pattern. It searches existing tabs based on a `UrlMatchMode` (`exact`, `origin`, `origin+path`, or `includes`). If a match is found, it switches to it; otherwise, it creates a new one [package/ego-browser/src/driver/nav.ts:182-209]().

### Page Navigation
*   **`goto`**: A wrapper around `Page.navigate` that supports waiting for `load`, `domcontentloaded`, or `commit` (immediate return) [package/ego-browser/src/driver/nav.ts:60-77]().
*   **`pageInfo`**: Executes a JavaScript snippet in the page context to return a structured object containing the URL, title, viewport dimensions, and scroll positions. It also checks for `pendingDialog()` in the browser runtime [package/ego-browser/src/driver/nav.ts:83-105]().
*   **`ensureRealTab`**: Ensures the current session is attached to a standard browser tab rather than a background target or internal page [package/ego-browser/src/driver/nav.ts:251-260]().
*   **`iframeTarget`**: Locates a subframe by searching all available targets for a matching URL substring [package/ego-browser/src/driver/nav.ts:269-288]().

### Tab Management Logic Flow
This diagram illustrates how the system resolves which tab to use when `openOrReuseTab` is called.

**Tab Resolution Strategy**
```mermaid
graph TD
    A["openOrReuseTab(url, options)"] --> B["listTabs({includeChrome: false})"]
    B --> C{"Find matching tab?"}
    C -- "Yes" --> D["switchTab(targetId)"]
    D --> E["waitForDocumentLoad (if requested)"]
    C -- "No" --> F["newTab(url)"]
    F --> E
    E --> G["Return Tab Info"]
```
**Sources:** [package/ego-browser/src/driver/nav.ts:182-209]()

## Synchronization and Waits

The `waits.ts`, `load.ts`, and `downloads.ts` modules provide mechanisms to handle the asynchronous nature of modern web applications.

### Document Load State
The `waitForDocumentLoad` function (exported as `waitForLoad`) polls the browser until two conditions are met:
1.  **Commitment**: The URL is not empty or an internal blank page (checked via `Page.getFrameTree`) [package/ego-browser/src/driver/load.ts:12-19]().
2.  **ReadyState**: The `document.readyState` is `"complete"` (or `"interactive"` for `domcontentloaded`) [package/ego-browser/src/driver/load.ts:20-22]().

### Element and Visibility Waits
`waitForElement` polls for the existence of an element using the `resolveHandle` mechanism. If the `state: "visible"` option is set, it executes a `visibilityFn` inside the page context via `Runtime.callFunctionOn` [package/ego-browser/src/driver/waits.ts:237-271]().

### Network Synchronization
*   **`waitForNetworkIdle`**: Tracks in-flight network requests by consuming events from `drainEvents()`. It monitors `Network.requestWillBeSent`, `Network.loadingFinished`, and `Network.loadingFailed` [package/ego-browser/src/driver/waits.ts:390-418]().
*   **`waitForRequest` / `waitForResponse`**: Wait for a specific network event matching a URL or predicate. These functions return a Playwright-style facade for the request/response [package/ego-browser/src/driver/waits.ts:126-144]().

### Downloads
The `downloads.ts` module uses `Browser.setDownloadBehavior` (or `Page.setDownloadBehavior` as a fallback) to enable download events [package/ego-browser/src/driver/downloads.ts:93-113]().
*   **`waitForDownload`**: Orchestrates `Page.downloadWillBegin` and `Page.downloadProgress` CDP events to capture file metadata and track completion [package/ego-browser/src/driver/downloads.ts:49-91]().

### Wait System Interaction
This diagram bridges the natural language concept of "Waiting" to specific code entities.

**Wait Logic and CDP Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        W1["Wait for Page Load"]
        W2["Wait for Element"]
        W3["Wait for Network"]
        W4["Wait for Download"]
    end

    subgraph "Code Entity Space"
        W1 --> F1["waitForDocumentLoad"]
        F1 --> CDP1["Page.getFrameTree"]
        F1 --> JS1["js('document.readyState')"]

        W2 --> F2["waitForElement"]
        F2 --> ER["resolveHandle(selector)"]
        F2 --> CDP2["Runtime.callFunctionOn (visibilityFn)"]

        W3 --> F3["waitForNetworkIdle"]
        F3 --> DE["drainEvents()"]
        DE --> EV["Network.requestWillBeSent"]

        W4 --> F4["waitForDownload"]
        F4 --> CDP3["Page.downloadWillBegin"]
        F4 --> CDP4["Page.downloadProgress"]
    end
```
**Sources:** [package/ego-browser/src/driver/waits.ts:32-418](), [package/ego-browser/src/driver/load.ts:8-26](), [package/ego-browser/src/driver/downloads.ts:37-91]()

## File Uploads and Element Operations

The `files.ts` and `element-ops.ts` modules handle direct interactions with DOM nodes via CDP handles.

### Implementation Detail
`setInputFiles` (aliased as `uploadFile` in some contexts) uses the `DOM.setFileInputFiles` CDP command. This allows the agent to programmatically provide absolute file paths to a file input element without a system dialog [package/ego-browser/src/driver/files.ts:10-15]().

1.  **Resolution**: `resolveHandle` resolves the provided selector (CSS, `@ref`, locator) into a CDP `objectId` [package/ego-browser/src/driver/element-ops.ts:13-21]().
2.  **Execution**: `withHandle` ensures the handle is released via `Runtime.releaseObject` after the operation completes [package/ego-browser/src/driver/element-ops.ts:45-52]().

| Function | Parameters | Description |
| :--- | :--- | :--- |
| `setInputFiles` | `selector`, `path` | Sets the `files` property of a file input via CDP [package/ego-browser/src/driver/files.ts:10-15](). |
| `resolveAndCall` | `selector`, `fn`, `args` | Calls a JS function with the element as `this` [package/ego-browser/src/driver/element-ops.ts:63-85](). |
| `resolveHandle` | `selectorOrRef` | Returns a CDP `objectId` for an element [package/ego-browser/src/driver/element-ops.ts:13-21](). |

## Summary of Core Functions

| Module | Key Function | Role |
| :--- | :--- | :--- |
| `nav.ts` | `switchTab` | Updates `preferredTarget` and invalidates session [package/ego-browser/src/driver/nav.ts:153-161](). |
| `nav.ts` | `iframeTarget` | Locates subframes by URL substring using `Target.getTargets` [package/ego-browser/src/driver/nav.ts:269-288](). |
| `waits.ts` | `waitForFunction` | Polls a browser-side expression until truthy [package/ego-browser/src/driver/waits.ts:55-82](). |
| `waits.ts` | `waitForURL` | Polls `location.href` and matches against glob/RegExp/predicate [package/ego-browser/src/driver/waits.ts:91-118](). |
| `load.ts` | `waitForDocumentLoad` | Verifies frame URL commitment and `readyState` [package/ego-browser/src/driver/load.ts:8-26](). |
| `downloads.ts` | `waitForEvent` | High-level API for capturing browser downloads [package/ego-browser/src/driver/downloads.ts:37-47](). |

**Sources:** [package/ego-browser/src/driver/nav.ts:1-288](), [package/ego-browser/src/driver/waits.ts:1-450](), [package/ego-browser/src/driver/load.ts:1-27](), [package/ego-browser/src/driver/files.ts:1-15](), [package/ego-browser/src/driver/downloads.ts:1-113](), [package/ego-browser/src/driver/element-ops.ts:1-85]()

---

# Page: Screencast and Video Recording

# Screencast and Video Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/src/driver/screencast.test.mjs](package/ego-browser/src/driver/screencast.test.mjs)
- [package/ego-browser/src/driver/screencast.ts](package/ego-browser/src/driver/screencast.ts)
- [package/ego-browser/src/video-recorder.test.mjs](package/ego-browser/src/video-recorder.test.mjs)
- [package/ego-browser/src/video-recorder.ts](package/ego-browser/src/video-recorder.ts)
- [skills/ego-browser/references/video.md](skills/ego-browser/references/video.md)

</details>



The `ego-lite` system provides a high-level API for recording browser sessions into silent VP8 WebM files. This functionality is implemented via the `screencast.ts` driver, which coordinates Chrome DevTools Protocol (CDP) frame streams with an underlying `VideoRecorder` class that manages an `ffmpeg` lifecycle.

## Architecture and Data Flow

Recording operates by subscribing to the `Page.screencastFrame` event in CDP. As the browser produces frames, they are buffered and piped into an `ffmpeg` process. The system ensures frame synchronization by acknowledging frames to the browser only after the encoder has accepted them [package/ego-browser/src/driver/screencast.ts:81-96]().

### Code Entity Mapping: Screencast Lifecycle

The following diagram illustrates how natural language recording commands map to the underlying TypeScript implementation and CDP events.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Start Recording'"]
        B["'Capture Frame'"]
        C["'Stop Recording'"]
    end

    subgraph "Code Entity Space (package/ego-browser/src/)"
        direction TB
        A --> startScreencast["driver/screencast.ts: startScreencast()"]
        B --> writeFrame["video-recorder.ts: VideoRecorder.writeFrame()"]
        C --> stopScreencast["driver/screencast.ts: stopScreencast()"]
        
        startScreencast --> CDP_Start["CDP: Page.startScreencast"]
        CDP_Frame["CDP: Page.screencastFrame"] --> writeFrame
        writeFrame --> FFMPEG["ffmpeg Process (VP8/WebM)"]
        stopScreencast --> CDP_Stop["CDP: Page.stopScreencast"]
        CDP_Stop --> Finalize["video-recorder.ts: VideoRecorder.stop()"]
    end
```
**Sources:** [package/ego-browser/src/driver/screencast.ts:35-123](), [package/ego-browser/src/video-recorder.ts:121-137](), [package/ego-browser/src/video-recorder.ts:139-186]()

## The `screencast.ts` Driver

The `screencast.ts` module exposes the primary interface for agents. It manages the `activeRecording` singleton to ensure only one recording session is active per process [package/ego-browser/src/driver/screencast.ts:27-58]().

### Key Functions
*   **`startScreencast(options)`**: Validates options (path must end in `.webm`), ensures a CDP session, initializes the `VideoRecorder`, and begins the CDP frame stream via `Page.startScreencast` [package/ego-browser/src/driver/screencast.ts:35-112]().
*   **`stopScreencast()`**: Flushes the `frameChain` promise queue, stops the CDP stream, and finalizes the `VideoRecorder`. If no frames were received during the session, it captures a single fallback screenshot via `Page.captureScreenshot` to ensure a valid video file is produced [package/ego-browser/src/driver/screencast.ts:129-168]().
*   **`evenSize(size)`**: A utility that ensures dimensions are divisible by 2 (a requirement for VP8) by using a bitwise AND operator: `size.width & ~1` [package/ego-browser/src/driver/screencast.ts:179-181]().

### Default Behavior
If no `size` is provided, the driver calculates a default size by scaling the current viewport down to fit within an 800px bounding box while maintaining aspect ratio [package/ego-browser/src/driver/screencast.ts:170-177]().

**Sources:** [package/ego-browser/src/driver/screencast.ts:1-191]()

## The `VideoRecorder` Class

The `VideoRecorder` class handles the heavy lifting of process management and frame synchronization.

### FFmpeg Integration
The recorder spawns `ffmpeg` with specific flags for real-time VP8 encoding. It uses `image2pipe` to accept JPEG frames from CDP via `stdin` [package/ego-browser/src/video-recorder.ts:44-84]().

| Setting | Value | Purpose |
| :--- | :--- | :--- |
| **Codec** | `vp8` | WebM compatible video [package/ego-browser/src/video-recorder.ts:66]() |
| **Format** | `yuv420p` | Standard pixel format [package/ego-browser/src/video-recorder.ts:82]() |
| **Deadline** | `realtime` | Low-latency encoding [package/ego-browser/src/video-recorder.ts:73-74]() |
| **Filters** | `scale`, `pad` | Handles dynamic viewport resizing by letterboxing into the target size [package/ego-browser/src/video-recorder.ts:81-82]() |

### Frame Buffering and Synchronization
Because CDP events and `ffmpeg` processing are asynchronous, `VideoRecorder` maintains a `_writePromise` chain to ensure frames are written in order [package/ego-browser/src/video-recorder.ts:23](). 

It also performs **Frame Interpolation**: If the time between two frames exceeds the expected duration for the target 25 FPS, the recorder repeats the last frame buffer to preserve the visual elapsed time in the output video [package/ego-browser/src/video-recorder.ts:122-134](), [package/ego-browser/src/video-recorder.ts:188-198]().

### Atomicity and Cleanup
To prevent corrupted video files, `VideoRecorder` writes to a temporary file path containing the process ID and a random string [package/ego-browser/src/video-recorder.ts:41-43](). Only after `ffmpeg` exits successfully (code 0) is the file moved to the final destination via `rename` [package/ego-browser/src/video-recorder.ts:170-185](). If the process fails, the temporary file is unlinked [package/ego-browser/src/video-recorder.ts:204-209]().

**Sources:** [package/ego-browser/src/video-recorder.ts:1-210]()

## Configuration and Environment

Recording behavior is influenced by the following environment variables:

*   **`EGO_BROWSER_FFMPEG_PATH`**: Specifies the absolute path to the `ffmpeg` executable. If not set, the system defaults to searching the system `PATH` [package/ego-browser/src/video-recorder.ts:87-89]().

## Agent Usage (SKILL API)

Agents interact with recording through the `page.screencast` object. The recording must be started and stopped within the same execution block to ensure the file is finalized correctly.

```mermaid
sequenceDiagram
    participant Agent as "Agent Script"
    participant Driver as "screencast.ts"
    participant VR as "VideoRecorder"
    participant FF as "ffmpeg"

    Agent->>Driver: page.screencast.start({path: "out.webm"})
    Driver->>VR: new VideoRecorder()
    VR->>FF: spawn(ffmpeg)
    Driver->>Driver: subscribe(Page.screencastFrame)
    
    loop Every Frame
        Driver->>VR: writeFrame(buffer, timestamp)
        VR->>FF: stdin.write(buffer)
        VR-->>Driver: resolve(_writePromise)
        Driver->>Driver: Page.screencastFrameAck
    end
    
    Agent->>Driver: page.screencast.stop()
    Driver->>VR: stop()
    VR->>FF: stdin.end()
    FF-->>VR: exit(0)
    VR->>VR: rename(temp, final)
    VR-->>Driver: done
    Driver-->>Agent: resolve
```

**Sources:** [skills/ego-browser/references/video.md:1-17](), [package/ego-browser/src/driver/screencast.ts:76-102](), [package/ego-browser/src/video-recorder.ts:139-167]()

---

# Page: Site Learnings System

# Site Learnings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/src/learning/check-domain-learning.ts](package/ego-browser/src/learning/check-domain-learning.ts)
- [package/ego-browser/src/learning/index.test.mjs](package/ego-browser/src/learning/index.test.mjs)
- [package/ego-browser/src/learning/index.ts](package/ego-browser/src/learning/index.ts)

</details>



The Site Learnings System is a domain-aware knowledge layer that allows `ego-lite` to extend its core browser automation capabilities with site-specific "skills." By organizing knowledge into **Learning Packs**, the system provides agents with curated notes on site behavior, specialized DOM selectors, and custom tools (both Node-side and browser-side) tailored to specific domains like Google or X/Twitter.

## High-Level Architecture

The system operates by scanning a designated workspace for learning directories. When an agent navigates to a URL, the runtime identifies matching learning packs and injects their context into the execution environment.

### Site Learning Data Flow
This diagram illustrates how a URL triggers the loading of site-specific entities from the file system into the active agent context.

```mermaid
graph TD
    subgraph "Natural Language Space"
        URL["URL (e.g., google.com)"]
        Notes["Markdown Notes (Best Practices)"]
    end

    subgraph "Code Entity Space"
        DS["check-domain-learning.ts"]
        LM["LearningManifest (JSON)"]
        LRT["index.ts (Learning Runtime)"]
        BT["Browser Tools (.js)"]
        NT["Node Tools (.ts/.js)"]
        LC["LearnedContext Object"]
    end

    URL -->|urlHostname| DS
    DS -->|siteSkillsForUrl| LM
    LM -->|references| Notes
    LM -->|references| BT
    LM -->|references| NT
    LRT -->|loadLearnedContext| LC
    LC -->|includes| Notes
    LC -->|includes| NT
    LC -->|includes| BT
```
Sources: [package/ego-browser/src/learning/check-domain-learning.ts:42-65](), [package/ego-browser/src/learning/check-domain-learning.ts:106-132](), [package/ego-browser/src/learning/index.ts:46-118]()

### Tool Execution Flow
This diagram maps the transition from an agent's request to the execution of site-specific code.

```mermaid
graph LR
    subgraph "Code Entity Space"
        Agent["Agent Script"]
        RT["index.ts"]
        NT["Node Tool Function"]
        BT["Browser Tool Source"]
        Tab["Browser Tab (CDP)"]
    end

    Agent -->|runNodeSiteTool| RT
    RT -->|dynamic import| NT
    NT -->|returns| Agent

    Agent -->|runBrowserTool| RT
    RT -->|loadBrowserToolSource| BT
    BT -->|wrapBrowserTool| RT
    RT -->|evaluate| Tab
```
Sources: [package/ego-browser/src/learning/index.ts:145-176](), [package/ego-browser/src/learning/index.ts:178-196]()

## Core Components

### 1. Learning Packs
A Learning Pack is a directory containing a `manifest.json` and associated assets. These packs are stored in the `learnings/` subdirectory of the agent workspace [package/ego-browser/src/learning/check-domain-learning.ts:67-71]().
*   **Notes**: Markdown files in a `notes/` subdirectory providing domain-specific guidance and selector hints [package/ego-browser/src/learning/index.ts:120-129]().
*   **Tools**: Custom functions categorized as `nodeTools` (executed in the Node process) or `browserTools` (injected and executed in the browser tab) [package/ego-browser/src/learning/check-domain-learning.ts:28-29]().

### 2. Runtime Discovery and Loading
The system uses `siteSkillsForUrl` to find learning packs whose domain patterns match the current browser state [package/ego-browser/src/learning/check-domain-learning.ts:106-132](). The `loadLearnedContext` function aggregates these into a `LearnedContext` object containing all applicable notes and tool signatures, including their `returns` schema [package/ego-browser/src/learning/index.ts:46-118](), [package/ego-browser/src/learning/index.test.mjs:9-74]().

### 3. Tool Execution
Tools are dynamically loaded and executed based on their type:
*   **Node Tools**: Loaded via dynamic `import()` with a cache-busting timestamp and executed with access to the helper context `ctx` [package/ego-browser/src/learning/index.ts:160-175]().
*   **Browser Tools**: Read as source code strings, wrapped in an IIFE via `wrapBrowserTool` to pass arguments, and dispatched to the browser for evaluation [package/ego-browser/src/learning/index.ts:178-196]().

## System Integration

The Site Learnings System is integrated into the `ego-browser` execution loop, allowing agents to query what they "know" about a site before interacting with it.

| Feature | Description | Code Pointer |
| :--- | :--- | :--- |
| **Manifest Schema** | Defines domains, notes, and tool signatures (args/returns). | [package/ego-browser/src/learning/check-domain-learning.ts:23-30]() |
| **Domain Matching** | Supports exact matches and wildcard subdomains (e.g., `*.google.com`). | [package/ego-browser/src/learning/check-domain-learning.ts:202-211]() |
| **Validation** | Ensures manifests and tool paths follow the required schema and safety constraints. | [package/ego-browser/src/learning/index.ts:21-25]() |
| **Tool Signatures** | Provides agents with usage examples for both tool types. | [package/ego-browser/src/learning/index.ts:84-107]() |

## Sub-Pages

For detailed technical specifications and implementation details, refer to the following child pages:

### [Learning Pack Runtime: Discovery, Loading, and Validation](#4.1)
Covers the internal mechanics of `check-domain-learning.ts` and `index.ts`. Explains the `LearningManifest` schema, how domain matching is performed, the distinction between `nodeTools` and `browserTools`, and the validation logic used for CI/CD safety.

### [Bundled Site Learning Packs](#4.2)
Documents the reference implementations for Google and X/Twitter. Provides a guide on how to structure a new learning pack, including pattern matching for domains and organizing notes for maximum agent utility.

Sources: [package/ego-browser/src/learning/check-domain-learning.ts:1-227](), [package/ego-browser/src/learning/index.ts:1-216](), [package/ego-browser/src/learning/index.test.mjs:1-74]()

---

# Page: Learning Pack Runtime: Discovery, Loading, and Validation

# Learning Pack Runtime: Discovery, Loading, and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/scripts/validate-site-skills.ts](package/ego-browser/scripts/validate-site-skills.ts)
- [package/ego-browser/src/learning/check-domain-learning.ts](package/ego-browser/src/learning/check-domain-learning.ts)
- [package/ego-browser/src/learning/index.test.mjs](package/ego-browser/src/learning/index.test.mjs)
- [package/ego-browser/src/learning/index.ts](package/ego-browser/src/learning/index.ts)
- [package/ego-browser/src/learning/validate-learning-format.ts](package/ego-browser/src/learning/validate-learning-format.ts)

</details>



The Learning Pack system provides a mechanism for extending the `ego-lite` runtime with site-specific knowledge and tools. This system allows the agent to discover "learnings" (notes and specialized tools) based on the URL of the active browser tab. The runtime handles the discovery of these packs, validation of their manifests, and the execution of both Node-side and browser-side tools.

## Discovery and Manifest Loading

The runtime discovers learning packs by iterating through a designated `learnings` directory within the agent workspace [package/ego-browser/src/learning/check-domain-learning.ts:67-69](). Each subdirectory in this root represents a "site skill" or "learning pack" and must contain a `manifest.json` file [package/ego-browser/src/learning/check-domain-learning.ts:95-97]().

### Key Discovery Functions
*   `learningsRoot()`: Resolves the base directory for learning packs, typically `workspace/learnings` [package/ego-browser/src/learning/check-domain-learning.ts:67-69]().
*   `iterLearningDirs(root)`: Scans the root directory for non-hidden subdirectories, returning absolute paths to potential learning packs [package/ego-browser/src/learning/check-domain-learning.ts:134-145]().
*   `loadLearningManifest(siteDir)`: Reads and parses the `manifest.json` for a specific site, ensuring it is a valid JSON object [package/ego-browser/src/learning/check-domain-learning.ts:147-164]().

### Domain Matching
The system matches the current browser URL against the `domains` array defined in each manifest [package/ego-browser/src/learning/check-domain-learning.ts:121-130](). Matching supports both exact hostnames and wildcard patterns (e.g., `*.github.com`) [package/ego-browser/src/learning/check-domain-learning.ts:202-211]().

### Learning Discovery Data Flow
"This diagram maps the high-level domain matching logic to the internal discovery functions."

```mermaid
graph TD
    subgraph "Natural Language Space"
        URL["Current Browser URL"]
        Match["Domain Matching Pattern"]
    end

    subgraph "Code Entity Space"
        CSFU["siteSkillsForUrl()"]
        UH["urlHostname()"]
        ILD["iterLearningDirs()"]
        LLM["loadLearningManifest()"]
        DM["domainMatches()"]
        LM["LearningManifest"]
    end

    URL --> UH
    UH --> CSFU
    CSFU --> ILD
    ILD --> LLM
    LLM --> LM
    LM --> DM
    Match --> DM
    DM --> CSFU
```
Sources: [package/ego-browser/src/learning/check-domain-learning.ts:73-87](), [package/ego-browser/src/learning/check-domain-learning.ts:106-132](), [package/ego-browser/src/learning/check-domain-learning.ts:202-211]()

## Learned Context Loading

When an agent script interacts with a specific domain, the runtime calls `loadLearnedContext` to aggregate all applicable notes and tool signatures [package/ego-browser/src/learning/index.ts:46-49]().

### LearnedContext Structure
The `LearnedContext` object contains:
*   **Knowledge**: An array of `LearnedKnowledgeNote` objects containing the raw text from `.md` files located in the `notes/` subdirectory of the pack [package/ego-browser/src/learning/index.ts:68-80]().
*   **Tools**: An array of `LearnedToolSignature` objects describing the arguments and usage examples for available tools [package/ego-browser/src/learning/index.ts:83-107]().

### File Path Restrictions
To ensure security and consistency, notes must be located within a `notes/` subdirectory and have a `.md` extension [package/ego-browser/src/learning/index.ts:120-129]().

Sources: [package/ego-browser/src/learning/check-domain-learning.ts:42-65](), [package/ego-browser/src/learning/index.ts:46-118]()

## Tool Execution: Node vs. Browser

Learning packs distinguish between two types of tools: `nodeTools` and `browserTools`.

### Node Tools
Node tools are executed within the `ego-browser` process. They have access to the full Node.js environment and the agent context.
*   **Loading**: The runtime uses dynamic `import()` to load the JavaScript module specified in the manifest's `path` [package/ego-browser/src/learning/index.ts:160-162]().
*   **Execution**: The function specified by `callable` in the manifest is invoked with `(ctx, args)` [package/ego-browser/src/learning/index.ts:163-175]().

### Browser Tools
Browser tools are intended to run within the context of the web page.
*   **Loading**: The runtime reads the tool's source code as a string [package/ego-browser/src/learning/index.ts:178-192]().
*   **Wrapping**: The source is wrapped in an IIFE using `wrapBrowserTool` to inject arguments [package/ego-browser/src/learning/index.ts:194-196]().
*   **Execution**: The resulting string is typically passed to the browser driver for evaluation.

### Tool Runtime Execution Model
"This diagram illustrates the separation between Node-side execution and Browser-side code injection."

```mermaid
graph LR
    subgraph "Node.js Process"
        RST["runNodeSiteTool()"]
        LBT["loadBrowserToolSource()"]
        WB["wrapBrowserTool()"]
        MOD["Dynamic Module"]
    end

    subgraph "Learning Pack Folder"
        JS_N["tools/*.js"]
        JS_B["browser-tools/*.js"]
        MAN["manifest.json"]
    end

    subgraph "Browser Context"
        EVAL["In-page Execution"]
    end

    MAN -- "nodeTools path" --> RST
    RST -- "import()" --> JS_N
    JS_N --> MOD
    MOD -- "callable()" --> RST

    MAN -- "browserTools path" --> LBT
    LBT -- "readFile()" --> JS_B
    JS_B --> WB
    WB -- "stringified JS" --> EVAL
```
Sources: [package/ego-browser/src/learning/index.ts:145-176](), [package/ego-browser/src/learning/index.ts:178-196]()

## Validation and Integrity

The system includes a strict validation layer to ensure learning packs conform to the required schema and do not contain "stale" references.

### The `validate:site-skills` Script
The script `package/ego-browser/scripts/validate-site-skills.ts` serves as the entry point for validating the entire learnings library [package/ego-browser/scripts/validate-site-skills.ts:9-25](). It calls `validateSiteSkills`, which iterates through all directories and checks for common errors [package/ego-browser/src/learning/validate-learning-format.ts:87-95]().

### Validation Rules
The `validateLearning` function enforces several constraints [package/ego-browser/src/learning/validate-learning-format.ts:14-85]():
1.  **Manifest Integrity**: The `id` in `manifest.json` must match the directory name [package/ego-browser/src/learning/validate-learning-format.ts:28-30]().
2.  **Domain Validity**: Domains must be non-empty and follow valid hostname patterns [package/ego-browser/src/learning/validate-learning-format.ts:35-43]().
3.  **Path Safety**: Tool paths must be relative and stay within the learning pack directory [package/ego-browser/src/learning/index.ts:218-234]().
4.  **No Temporary Refs**: Notes and tools are scanned for "temporary references" like `@123` or `ref=123`. These are rejected because they are session-specific and should not be hardcoded into permanent learnings [package/ego-browser/src/learning/validate-learning-format.ts:12](), [package/ego-browser/src/learning/validate-learning-format.ts:51]().
5.  **Schema Completeness**: Tool arguments and return values must specify types (string, number, boolean, etc.) [package/ego-browser/src/learning/validate-learning-format.ts:160-174]().

### Tool Schema Types
The allowed types for tool arguments and return values are defined in `TOOL_VALUE_TYPES`: `string`, `number`, `integer`, `boolean`, `array`, and `object` [package/ego-browser/src/learning/validate-learning-format.ts:11]().

Sources: [package/ego-browser/scripts/validate-site-skills.ts:1-29](), [package/ego-browser/src/learning/validate-learning-format.ts:1-174]()

---

# Page: Bundled Site Learning Packs

# Bundled Site Learning Packs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ego-browser/learnings/google/browser-tools/autocomplete.js](skills/ego-browser/learnings/google/browser-tools/autocomplete.js)
- [skills/ego-browser/learnings/google/manifest.json](skills/ego-browser/learnings/google/manifest.json)
- [skills/ego-browser/learnings/google/notes/overview.md](skills/ego-browser/learnings/google/notes/overview.md)
- [skills/ego-browser/learnings/google/tools/search-extract.js](skills/ego-browser/learnings/google/tools/search-extract.js)
- [skills/ego-browser/learnings/x-com/browser-tools/extract-post.js](skills/ego-browser/learnings/x-com/browser-tools/extract-post.js)
- [skills/ego-browser/learnings/x-com/manifest.json](skills/ego-browser/learnings/x-com/manifest.json)
- [skills/ego-browser/learnings/x-com/notes/overview.md](skills/ego-browser/learnings/x-com/notes/overview.md)
- [skills/ego-browser/learnings/x-com/notes/timeline.md](skills/ego-browser/learnings/x-com/notes/timeline.md)
- [skills/ego-browser/learnings/x-com/tools/search-users.js](skills/ego-browser/learnings/x-com/tools/search-users.js)
- [skills/ego-browser/learnings/x-com/tools/timeline.js](skills/ego-browser/learnings/x-com/tools/timeline.js)

</details>



Bundled Site Learning Packs provide the `ego-lite` system with domain-specific knowledge and automation capabilities for popular web platforms. These packs extend the base agent runtime by providing structural notes, specialized Node-side automation tools, and in-page browser tools. By encapsulating site-specific selectors and workflows, learning packs allow agents to interact with complex web applications more reliably.

### Architecture Overview

A Learning Pack is a directory-based module containing a `manifest.json` file and supporting JavaScript and Markdown files. The system discovers these packs based on the domain of the active browser tab.

**Learning Pack Components:**
*   **Manifest (`manifest.json`):** Defines the pack identity, matching domains, and available tools [skills/ego-browser/learnings/google/manifest.json:1-40]().
*   **Notes (`notes/*.md`):** High-level architectural descriptions of the site for agent context [skills/ego-browser/learnings/google/notes/overview.md:1-23]().
*   **Node Tools (`tools/*.js`):** Complex orchestrations that run in the Node process, utilizing the `ctx` (Context) object [skills/ego-browser/learnings/google/tools/search-extract.js:7-35]().
*   **Browser Tools (`browser-tools/*.js`):** Lightweight functions injected directly into the browser page context [skills/ego-browser/learnings/google/manifest.json:29-39]().

#### Learning Pack Entity Relationship
The following diagram illustrates how the `LearningManifest` links file-system entities to the runtime execution environment.

**Learning Pack Structure to Code Entities**
```mermaid
graph TD
    subgraph "File System (skills/ego-browser/learnings/)"
        ["manifest.json"]
        ["notes/overview.md"]
        ["tools/search-extract.js"]
        ["browser-tools/autocomplete.js"]
    end

    subgraph "Code Entity Space"
        ["LearningManifest Object"]
        ["Node Context (ctx)"]
        ["Browser Page Context"]
    end

    ["manifest.json"] -- "defines" --> ["LearningManifest Object"]
    ["notes/overview.md"] -- "loaded into" --> ["LearningManifest Object"]
    ["tools/search-extract.js"] -- "callable via" --> ["Node Context (ctx)"]
    ["browser-tools/autocomplete.js"] -- "injected into" --> ["Browser Page Context"]
    ["LearningManifest Object"] -- "matches via" --> domains["domains: string[]"]
```
Sources: [skills/ego-browser/learnings/google/manifest.json:1-40](), [skills/ego-browser/learnings/x-com/manifest.json:1-51]()

---

### Google Search Learning Pack

The Google pack is optimized for information retrieval and search engine results page (SERP) parsing. It matches `google.com` and its subdomains [skills/ego-browser/learnings/google/manifest.json:4-4]().

**Key Tools:**
*   **`search_and_extract` (Node Tool):** Uses `ctx.browser.openOrReuseTab` to perform a query and extracts organic results (title, URL, and snippet) using `ctx.page.locator("div.g").evaluateAll(...)` [skills/ego-browser/learnings/google/tools/search-extract.js:7-35]().
*   **`get_autocomplete_suggestions` (Browser Tool):** Injected script that queries `span.gsqphr` or `.ssb-a` to return live search suggestions [skills/ego-browser/learnings/google/browser-tools/autocomplete.js:1-11]().

**Common Selectors and Patterns:**
*   **Search Input:** `textarea[name="q"]` or `input[name="q"]` [skills/ego-browser/learnings/google/notes/overview.md:5-5]().
*   **Results Container:** `div#search` [skills/ego-browser/learnings/google/notes/overview.md:6-6]().
*   **URL Pattern:** `https://www.google.com/search?q=...` [skills/ego-browser/learnings/google/notes/overview.md:14-14]().

Sources: [skills/ego-browser/learnings/google/manifest.json:1-40](), [skills/ego-browser/learnings/google/tools/search-extract.js:1-35](), [skills/ego-browser/learnings/google/notes/overview.md:1-23](), [skills/ego-browser/learnings/google/browser-tools/autocomplete.js:1-11]()

---

### X (Twitter) Learning Pack

The X pack handles the complex, highly dynamic timeline structure of X.com, including "anti-click-wrap" patterns where interactive elements are layered. It matches both `x.com` and `twitter.com` domains [skills/ego-browser/learnings/x-com/manifest.json:4-4]().

**Key Tools:**
*   **`get_timeline_posts` (Node Tool):** Traverses the timeline using `[data-testid="tweet"]` and extracts post content including text, author handle, and timestamps [skills/ego-browser/learnings/x-com/tools/timeline.js:7-32]().
*   **`search_users` (Node Tool):** Navigates to the user search tab and extracts profile metadata like handles and follower counts [skills/ego-browser/learnings/x-com/tools/search-users.js:1-33]().
*   **`post_from_active_element` (Browser Tool):** Extracts tweet data from the currently focused element in the timeline or the first visible tweet [skills/ego-browser/learnings/x-com/browser-tools/extract-post.js:1-9]().

**Page Structure Notes:**
*   **Timeline Column:** `[data-testid="primaryColumn"]` [skills/ego-browser/learnings/x-com/notes/overview.md:5-5]().
*   **Scrolling:** Timeline is a virtual list; load more using `page.mouse.wheel(0, 1000)` [skills/ego-browser/learnings/x-com/notes/timeline.md:6-7]().
*   **Anti-click-wrap:** Identifies that while `[data-testid="tweet"]` is the click target, content resides in `[data-testid="tweetText"]` [skills/ego-browser/learnings/x-com/notes/overview.md:10-10]().

Sources: [skills/ego-browser/learnings/x-com/manifest.json:1-51](), [skills/ego-browser/learnings/x-com/tools/timeline.js:1-32](), [skills/ego-browser/learnings/x-com/tools/search-users.js:1-33](), [skills/ego-browser/learnings/x-com/notes/overview.md:1-18](), [skills/ego-browser/learnings/x-com/notes/timeline.md:1-19]()

---

### Data Flow: Executing a Site Tool

When an agent script calls a tool defined in a learning pack, the system routes the request through the `ctx` (Context) object.

**Tool Execution Sequence**
```mermaid
sequenceDiagram
    participant A as Agent Script
    participant C as ["Context (ctx)"]
    participant LP as ["Learning Pack Runtime"]
    participant B as ["Browser Tab"]

    A->>C: ctx.runNodeSiteTool("search_and_extract", {query: "ego-lite"})
    C->>LP: lookup tool in google/manifest.json
    LP->>LP: load tools/search-extract.js
    LP->>C: execute searchAndExtract(ctx, args)
    C->>B: ctx.page.locator("div.g").evaluateAll(...)
    B-->>C: DOM Data (Array of results)
    C-->>A: [{title, url, snippet}, ...]
```
Sources: [skills/ego-browser/learnings/google/manifest.json:6-27](), [skills/ego-browser/learnings/google/tools/search-extract.js:7-35]()

---

### Adding a New Learning Pack

To add support for a new site, follow these conventions:

1.  **Create Directory:** Create `skills/ego-browser/learnings/<site-id>/`.
2.  **Define Manifest:** Create `manifest.json`.
    *   `domains`: Array of glob patterns (e.g., `["example.com", "*.example.com"]`) [skills/ego-browser/learnings/google/manifest.json:4-4]().
    *   `nodeTools`: Tools requiring navigation or multi-step logic. Must specify `path` and `callable` function name [skills/ego-browser/learnings/google/manifest.json:6-28]().
    *   `browserTools`: Pure DOM extraction or interaction logic injected into the page [skills/ego-browser/learnings/google/manifest.json:29-39]().
3.  **Implement Node Tools:**
    *   Export a named `async function` that accepts `(ctx, args)` [skills/ego-browser/learnings/google/tools/search-extract.js:7-7]().
    *   Use `ctx.browser.openOrReuseTab` and `ctx.page.locator` for interaction [skills/ego-browser/learnings/google/tools/search-extract.js:12-19]().
4.  **Implement Browser Tools:**
    *   Create a `.js` file containing an anonymous `async function(args) { ... }` to be executed in the browser context [skills/ego-browser/learnings/google/browser-tools/autocomplete.js:1-1]().
5.  **Add Notes:** Document selectors and URL patterns in `notes/overview.md` to guide the agent when it is not using specific tools [skills/ego-browser/learnings/google/notes/overview.md:1-23]().

#### Manifest Schema Reference

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier for the pack. |
| `domains` | `string[]` | Hostnames that trigger this pack. |
| `nodeTools` | `Object` | Map of tool names to definitions (path, callable, args, returns). |
| `browserTools` | `Object` | Map of tool names to browser-side script paths. |

Sources: [skills/ego-browser/learnings/google/manifest.json:1-40](), [skills/ego-browser/learnings/x-com/manifest.json:1-51]()

---

# Page: ego-browser Skill Package

# ego-browser Skill Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.md](install.md)
- [skills/ego-browser/SKILL.md](skills/ego-browser/SKILL.md)
- [skills/ego-browser/references/install.md](skills/ego-browser/references/install.md)
- [skills/ego-browser/scripts/install.sh](skills/ego-browser/scripts/install.sh)

</details>



The `skills/ego-browser` directory contains the agent-facing "skill" definition for the `ego-lite` project. This package serves as the bridge between an AI Agent (like Claude Code) and the browser automation CLI. It provides the canonical runbook for agents, installation scripts for macOS, and the necessary metadata to integrate with agentic workflows.

### System Overview

The skill package organizes the interaction model into a "Task Space" paradigm, where agents operate in isolated contexts that still inherit the user's authenticated state [skills/ego-browser/SKILL.md:61-62](). The core of this package is `SKILL.md`, which acts as the system prompt and API reference for the agent.

### Entity Relationship: Natural Language to Code

The following diagram illustrates how natural language commands issued by a user or agent map to specific code entities and scripts within the skill package.

**Command Mapping and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Scrape this page'"]
        InstallReq["'Install ego-browser'"]
    end

    subgraph "Code Entity Space (skills/ego-browser)"
        SkillMD["SKILL.md (Agent Runbook)"]
        InstallSH["scripts/install.sh (Installer)"]
        InstallMD["references/install.md (Guide)"]
    end

    subgraph "CLI Execution"
        Heredoc["'ego-browser nodejs <<EOF'"]
        CLI_Bin["ego-browser CLI"]
    end

    UserReq --> SkillMD
    SkillMD -- "Generates JS via" --> Heredoc
    Heredoc -- "Invokes" --> CLI_Bin
    
    InstallReq --> InstallMD
    InstallMD -- "Directs user to run" --> InstallSH
    InstallSH -- "Downloads/Mounts" --> DMGLite["ego lite.app"]
```
Sources: [skills/ego-browser/SKILL.md:15-29](), [skills/ego-browser/scripts/install.sh:7-13](), [skills/ego-browser/references/install.md:20-32]()

---

### Core Components

The package is structured to handle both the runtime usage of the browser and the initial setup of the environment.

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Agent Runbook** | `SKILL.md` | The primary reference for agents. Defines the `nodejs` heredoc pattern and available helper functions. |
| **Installation Script** | `scripts/install.sh` | A POSIX shell script that automates the download, mounting, and installation of the `ego lite` app bundle. |
| **Onboarding Guide** | `references/install.md` | Human-readable instructions for troubleshooting and manual installation steps. |

#### The Agent Runbook (`SKILL.md`)
This file is the "brain" of the skill. It instructs the agent to use the `Bash` tool to pipe JavaScript into the `ego-browser nodejs` command [skills/ego-browser/SKILL.md:15](). It documents high-level helpers for:
*   **Task Management**: `useOrCreateTaskSpace`, `handOffTaskSpace`, `claimTaskSpace` [skills/ego-browser/SKILL.md:36]().
*   **Navigation**: `openOrReuseTab`, `gotoAndWait`, `switchTab` [skills/ego-browser/SKILL.md:37]().
*   **Observation**: `snapshotText`, `captureScreenshot`, `drainEvents` [skills/ego-browser/SKILL.md:38]().

For a deep dive into the API and execution patterns, see **[SKILL.md: Agent Usage Guide](#5.1)**.

#### Installation and Setup
The skill includes a robust installation strategy for macOS. The `install.sh` script detects the system architecture (`arm64` vs `x64`), downloads the appropriate DMG, and handles the "Gatekeeper" quarantine attribute removal to ensure a smooth first-run experience [skills/ego-browser/scripts/install.sh:33-39](), [skills/ego-browser/scripts/install.sh:70-74]().

**Installation Lifecycle**
```mermaid
sequenceDiagram
    participant A as Agent/User
    participant S as install.sh
    participant OS as macOS (Darwin)
    participant B as ego-browser Binary

    A->>S: Run script
    S->>OS: uname -m (Detect Arch)
    S->>OS: curl (Download DMG)
    S->>OS: hdiutil attach (Mount)
    S->>OS: ditto (Install to /Applications)
    S->>OS: xattr -dr (Strip Quarantine)
    S->>B: exec open (Launch App)
    B-->>A: GUI Onboarding Flow
```
Sources: [skills/ego-browser/scripts/install.sh:33-39](), [skills/ego-browser/scripts/install.sh:157-167](), [skills/ego-browser/scripts/install.sh:179-188](), [skills/ego-browser/scripts/install.sh:231-232]()

For detailed installation procedures and troubleshooting, see **[Installation and Onboarding](#5.2)**.

---

### Child Pages

*   **[SKILL.md: Agent Usage Guide](#5.1)**: Detailed documentation of the agent-facing API, including the `Task Space` lifecycle, control handoff protocols, and element interaction strategies.
*   **[Installation and Onboarding](#5.2)**: Technical breakdown of the macOS installation script, privilege escalation strategies, and the post-install PATH registration process.

Sources: [skills/ego-browser/SKILL.md:1-88](), [skills/ego-browser/scripts/install.sh:1-234](), [skills/ego-browser/references/install.md:1-67]()

---

# Page: SKILL.md: Agent Usage Guide

# SKILL.md: Agent Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ego-browser/SKILL.md](skills/ego-browser/SKILL.md)

</details>



This page documents the canonical agent-facing runbook for `ego-browser`. It details the execution patterns, API surface, and interaction protocols that AI Agents use to drive the browser via the `ego-browser nodejs` CLI.

## Overview and Execution Pattern

Agents interact with `ego-browser` by emitting JavaScript code through a shell heredoc. The `ego-browser nodejs` command reads this code from `stdin`, wraps it in an `AsyncFunction` context, and executes it within a Node.js process that has a persistent connection to the browser via the Chrome DevTools Protocol (CDP).

### The Heredoc Pattern
The standard execution pattern uses a `Bash` tool to run operations. Agents should never write code to a `.js` file first; instead, they must pipe the script directly.

```bash
ego-browser nodejs <<'EOF'
const task = await useOrCreateTaskSpace('search github issues')
await openOrReuseTab('https://github.com/citrolabs/ego-lite/issues')
cliLog(await snapshotText())
EOF
```

### Key Execution Rules
*   **Output**: `cliLog(value)` is the primary mechanism for returning data to the agent. `console.log` is redirected to `cliLog` for convenience [packages/ego-browser/src/run.ts:101-103]().
*   **Statelessness**: The Node.js process exits after every heredoc. No local JS variables persist between rounds. State must be maintained by re-attaching to a **Task Space**.
*   **Helpers**: All helper functions (e.g., `click`, `snapshotText`) are injected into the global scope during the setup phase in `run.ts` [packages/ego-browser/src/run.ts:89-99]().

**Sources:** [skills/ego-browser/SKILL.md:15-32](), [packages/ego-browser/src/run.ts:80-110]()

---

## Task Space API

A Task Space is an isolated browsing context. While it shares the user's login state (cookies/profile), it maintains its own set of tabs, preventing agents from interfering with the user's active windows [skills/ego-browser/SKILL.md:61-63]().

### Lifecycle Functions

| Function | Description |
| :--- | :--- |
| `useOrCreateTaskSpace(nameOrId)` | Attaches to an existing space or creates a new one. This must be called at the start of every heredoc to maintain continuity [packages/ego-browser/src/driver/task-space.ts:31-31](). |
| `completeTaskSpace(nameOrId, { keep })` | Finalizes the task. If `keep: true`, the tabs remain open for the user. If `false`, the space and its tabs are destroyed [packages/ego-browser/src/driver/task-space.ts:114-114](). |
| `listTaskSpaces()` | Returns a list of all active agent spaces [skills/ego-browser/SKILL.md:36-36](). |
| `claimTaskSpace(id)` | Takes ownership of a user-owned space to perform automated actions [skills/ego-browser/SKILL.md:73-73](). |

### Control Handoff Protocol
Only one entity (Agent or User) can control a Task Space at a time. This prevents race conditions during sensitive actions like CAPTCHA solving.

1.  **Handoff**: Agent calls `handOffTaskSpace(name)`. Subsequent agent commands will fail with a "user is controlling" error [skills/ego-browser/SKILL.md:75-82]().
2.  **Recovery**:
    *   **Explicit**: Agent calls `takeOverTaskSpace(name)` after the user signals readiness in chat [skills/ego-browser/SKILL.md:65-66]().
    *   **Polling**: Agent calls `waitForAgentControl(name)` to block until the user clicks the "Return Control" button in the browser GUI [skills/ego-browser/SKILL.md:84-84]().

**Sources:** [skills/ego-browser/SKILL.md:59-87](), [packages/ego-browser/src/driver/task-space.ts:1-150]()

---

## Navigation and Tab Management

Agents manage tabs within their Task Space using high-level helpers that wrap CDP's `Target` domain.

*   **`openOrReuseTab(url, options)`**: The primary entry point. It attempts to find an existing tab matching the URL or creates a new one [packages/ego-browser/src/driver/nav.ts:133-133]().
*   **`ensureRealTab()`**: Used at the start of a new Task Space to ensure at least one tab exists, as new spaces may start empty [skills/ego-browser/SKILL.md:51-51]().
*   **`listTabs()`**: Returns metadata (ID, URL, Title) for all tabs in the current space [skills/ego-browser/SKILL.md:37-37]().
*   **`switchTab(targetId)`**: Focuses a specific tab for subsequent operations [packages/ego-browser/src/driver/nav.ts:241-241]().
*   **`gotoAndWait(url)`**: Navigates the current tab and waits for the `load` event [packages/ego-browser/src/driver/nav.ts:187-187]().

### Tab Navigation Flow
```mermaid
graph TD
    A["useOrCreateTaskSpace"] --> B{"Tab Exists?"}
    B -- "No" --> C["ensureRealTab()"]
    B -- "Yes" --> D["listTabs()"]
    C --> E["openOrReuseTab(url)"]
    D --> E
    E --> F["snapshotText()"]
```
**Sources:** [skills/ego-browser/SKILL.md:37-37](), [packages/ego-browser/src/driver/nav.ts:1-250]()

---

## Observation and the @N Ref Workflow

`ego-browser` uses a "Snapshot and Reference" model. Instead of agents parsing complex HTML, they receive a simplified text representation where interactable elements are labeled with `@N` references (e.g., `@1`, `@2`).

### `snapshotText` and `RefMap`
When `snapshotText()` is called, the system:
1.  Generates a text-based tree of the Accessibility (AX) tree [packages/ego-browser/src/driver/observe.ts:14-14]().
2.  Assigns unique IDs (`@N`) to clickable or input elements [skills/ego-browser/SKILL.md:118-120]().
3.  Stores the mapping between `@N` and the underlying CDP `backendNodeId` in a `RefMap` [packages/ego-browser/src/driver/element-resolver.ts:16-16]().

### Example Workflow
1.  **Agent**: `cliLog(await snapshotText())`
2.  **System**: Returns `[10] link "Login" @1`
3.  **Agent**: `await click('@1')`
4.  **System**: Resolves `@1` via `RefMap` to a coordinate and dispatches a CDP click.

**Sources:** [skills/ego-browser/SKILL.md:118-135](), [packages/ego-browser/src/driver/observe.ts:10-50](), [packages/ego-browser/src/driver/element-resolver.ts:10-40]()

---

## Interaction Helpers

The driver provides "human-like" interaction helpers that simulate OS-level events rather than just triggering JS listeners.

### Pointer and Keyboard
*   **`click(target)`**: Accepts `@N` refs, CSS selectors, or `{x, y}` coordinates. It triggers a visual highlight in the browser for debugging [packages/ego-browser/src/driver/pointer.ts:51-51]().
*   **`typeText(text)`**: Simulates individual key presses [packages/ego-browser/src/driver/keyboard.ts:66-66]().
*   **`fillInput(target, text)`**: A faster alternative that sets the value and dispatches input events, suitable for large forms [packages/ego-browser/src/driver/keyboard.ts:81-81]().
*   **`scrollBy(pixels)`**: Performs a smooth scroll [packages/ego-browser/src/driver/pointer.ts:251-251]().
*   **`scrollToBottomUntil(condition)`**: Useful for infinite-scroll pages [skills/ego-browser/SKILL.md:102-105]().

### Raw Access
For advanced use cases, agents can bypass helpers:
*   **`js(code)`**: Executes arbitrary JavaScript in the page context via `Runtime.evaluate` [packages/ego-browser/src/browser-runtime.ts:39-39]().
*   **`cdp(method, params)`**: Directly invokes any Chrome DevTools Protocol command [packages/ego-browser/src/browser-runtime.ts:53-53]().

**Sources:** [skills/ego-browser/SKILL.md:97-115](), [packages/ego-browser/src/driver/pointer.ts:1-300](), [packages/ego-browser/src/driver/keyboard.ts:1-100]()

---

## Data Extraction Strategies

Agents are encouraged to use a mix of observation and direct fetching.

| Strategy | Helper | Best For |
| :--- | :--- | :--- |
| **Visual/AX** | `snapshotText()` | Understanding page layout and finding interactable elements [skills/ego-browser/SKILL.md:38-38](). |
| **DOM Eval** | `js('document.querySelector(...)')` | Extracting specific data points or attributes not in the AX tree [skills/ego-browser/SKILL.md:44-44](). |
| **Network** | `browserFetch(url)` | Fetching JSON APIs using the browser's authenticated session [skills/ego-browser/SKILL.md:55-55](). |
| **External** | `serverFetch(url)` | Fetching public data or resources without involving the browser process [skills/ego-browser/SKILL.md:54-54](). |

### System Data Flow
This diagram illustrates how a command flows from the Agent's Natural Language intent to the Code entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Intent["'Click the login button'"]
    end

    subgraph "Code Entity Space (ego-browser)"
        CLI["run.ts (AsyncFunction)"]
        Resolver["element-resolver.ts (resolveElement)"]
        Pointer["pointer.ts (click)"]
        CDP["browser-runtime.ts (sendCDPMessage)"]
    end

    Intent --> CLI
    CLI --> Pointer
    Pointer --> Resolver
    Resolver -- "Lookup @N in RefMap" --> CDP
    CDP -- "Input.dispatchMouseEvent" --> Browser["Chromium Instance"]
```

### Element Resolution and Interaction
This diagram details how high-level interaction helpers resolve elements through the `RefMap` and `AX tree`.

```mermaid
graph TD
    subgraph "Element Resolution (element-resolver.ts)"
        Start["click('@1')"] --> Parse["parseRef('@1')"]
        Parse --> CheckMap{"In RefMap?"}
        CheckMap -- "Yes" --> GetID["Get backendNodeId"]
        CheckMap -- "No" --> AXSearch["Search AX Tree by Label/Role"]
        GetID --> Resolve["DOM.resolveNode"]
        AXSearch --> Resolve
        Resolve --> ObjID["CDP objectId"]
    end

    subgraph "Input Dispatch (pointer.ts / keyboard.ts)"
        ObjID --> Box["DOM.getBoxModel"]
        Box --> Center["Calculate Center {x, y}"]
        Center --> Dispatch["Input.dispatchMouseEvent"]
    end
```

**Sources:** [skills/ego-browser/SKILL.md:42-50](), [packages/ego-browser/src/run.ts:80-110](), [packages/ego-browser/src/driver/element-resolver.ts:54-54](), [packages/ego-browser/src/driver/pointer.ts:51-70]()

---

# Page: Installation and Onboarding

# Installation and Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.md](install.md)
- [skills/ego-browser/references/install.md](skills/ego-browser/references/install.md)
- [skills/ego-browser/scripts/install.sh](skills/ego-browser/scripts/install.sh)

</details>



This page details the automated and manual processes for setting up the `ego-lite` environment on macOS. The installation lifecycle is managed by a shell script that handles architecture detection, binary acquisition, and system-level integration, followed by a GUI-based onboarding flow that configures user data and system `PATH` registration.

## Installation Architecture

The installation process is primarily driven by `skills/ego-browser/scripts/install.sh`. It is designed to be idempotent: if the `ego lite.app` is already present and contains the `ego-browser` helper, the script skips the download phase and proceeds to launch the app [skills/ego-browser/scripts/install.sh:218-232]().

### Platform and Architecture Detection
The script is strictly limited to macOS (`Darwin`) [skills/ego-browser/scripts/install.sh:216](). It detects the CPU architecture using `uname -m` to select the appropriate DMG payload URL:
*   **ARM64 (Apple Silicon):** `https://cdn.ego.app/setup/macos/arm64/egolite-fHoqgZ74bOEM.dmg` [skills/ego-browser/scripts/install.sh:7]()
*   **x64 (Intel):** `https://cdn.ego.app/setup/macos/x64/egolite-fHoqgZ74bOEM.dmg` [skills/ego-browser/scripts/install.sh:8]()

### Logic Flow: Install and Onboard

The following diagram illustrates the transition from the "Natural Language Space" (user/agent intent) to the "Code Entity Space" (shell functions and system commands).

**Installation Sequence Diagram**
```mermaid
sequenceDiagram
    participant U as "User/Agent"
    participant S as "install.sh"
    participant C as "curl/hdiutil"
    participant G as "Gatekeeper (xattr)"
    participant B as "ego-browser (Binary)"

    U->>S: "Run install.sh"
    S->>S: "check uname -s == 'Darwin'"
    S->>S: "find_ego_lite_app()"
    alt "Not Installed"
        S->>C: "curl select_dmg_url()"
        S->>C: "hdiutil attach (mount)"
        S->>S: "ditto (copy app bundle)"
        S->>G: "strip_quarantine_attributes()"
    end
    S->>S: "find_ego_browser_in_app()"
    S->>B: "exec open 'ego lite.app'"
    B->>U: "Launch GUI Onboarding"
```
Sources: [skills/ego-browser/scripts/install.sh:33-39](), [skills/ego-browser/scripts/install.sh:147-213](), [skills/ego-browser/scripts/install.sh:215-234](), [skills/ego-browser/references/install.md:9-31]()

## Deployment Mechanics

### DMG Mounting and Extraction
The script creates a temporary directory using `mktemp` to isolate the installation artifacts [skills/ego-browser/scripts/install.sh:154](). It mounts the DMG as a read-only device using `hdiutil attach -nobrowse` [skills/ego-browser/scripts/install.sh:165](). 

The script supports two distribution formats within the DMG:
1.  **App Bundle:** It searches for `ego lite.app` using `find` and uses `ditto` to preserve metadata during the copy to `/Applications` [skills/ego-browser/scripts/install.sh:170-181]().
2.  **Package Installer:** If no bundle is found, it looks for a `.pkg` file and executes the macOS `installer` command via `run_with_sudo_if_needed` [skills/ego-browser/scripts/install.sh:199-210]().

### Privilege Escalation Strategy
The function `run_with_sudo_if_needed` manages permissions. It first attempts operations (like moving files to `/Applications` or running `xattr`) without elevation. If the command fails and the current user is not root, it invokes `sudo` [skills/ego-browser/scripts/install.sh:41-53]().

### Gatekeeper Bypass
To prevent macOS Gatekeeper from blocking the first launch of the downloaded binary, the script recursively removes the `com.apple.quarantine` extended attribute using `xattr -dr` [skills/ego-browser/scripts/install.sh:70-74](). This is performed both on the staged app bundle and the final installed path [skills/ego-browser/scripts/install.sh:187-188](), [skills/ego-browser/scripts/install.sh:227]().

## GUI Onboarding and PATH Registration

Once the binary is located and prepared, the script executes `open "$installed_app_path"` [skills/ego-browser/scripts/install.sh:231](). This triggers a GUI flow where the user:
1.  Imports data (bookmarks, history, login states) from Chrome or other browsers [skills/ego-browser/references/install.md:28]().
2.  Registers the `ego-browser` command on the system PATH.

### PATH Configuration
The onboarding process registers the `ego-browser` command, usually under `~/.local/bin` [skills/ego-browser/references/install.md:29](). Because this directory is often not in the default shell `PATH`, the installation documentation instructs users to manually export it if `command -v ego-browser` fails [skills/ego-browser/references/install.md:37-45]().

**Entity Mapping: Path and Command Resolution**
```mermaid
graph TD
    subgraph "Filesystem"
        A["/Applications/ego lite.app"] --> B["Contents/Frameworks/.../Helpers/ego-browser"]
        B -- "Onboarding Registration" --> C["~/.local/bin/ego-browser"]
    end

    subgraph "Code Entities"
        S["install.sh: main()"] --> F["find_ego_browser_in_app()"]
        F --> B
        B -- "exec open" --> G["GUI Onboarding"]
        G -- "Registers" --> C
    end

    subgraph "Environment"
        C --> P["$PATH"]
        P --> V["command -v ego-browser"]
    end
```
Sources: [skills/ego-browser/scripts/install.sh:78-108](), [skills/ego-browser/scripts/install.sh:230-232](), [skills/ego-browser/references/install.md:26-45]()

## Post-Install Verification

After the user completes onboarding, the installation is verified by checking the command availability and running a minimal Node.js script through the `ego-browser` CLI.

| Step | Command | Expected Result |
| :--- | :--- | :--- |
| **Command Check** | `command -v ego-browser` | Path to `ego-browser` (e.g., in `~/.local/bin`) |
| **Runtime Check** | `ego-browser nodejs <<'EOF'`<br>`console.log('ego-browser ready')`<br>`EOF` | Output: `ego-browser ready` |

Sources: [skills/ego-browser/references/install.md:35-56]()

## Cleanup and Error Handling
The script uses a `trap` on `EXIT`, `HUP`, `INT`, and `TERM` to ensure that the `cleanup` function is called [skills/ego-browser/scripts/install.sh:76](). This function:
1.  Detaches the DMG using `hdiutil detach` if it was attached [skills/ego-browser/scripts/install.sh:57-62]().
2.  Removes the temporary directory `TEMP_DIR` [skills/ego-browser/scripts/install.sh:64-67]().

Sources: [skills/ego-browser/scripts/install.sh:55-68]()

---

# Page: Build, Testing, and CI/CD

# Build, Testing, and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package/ego-browser/scripts/build.mjs](package/ego-browser/scripts/build.mjs)
- [package/ego-browser/scripts/extract-help-docs.mjs](package/ego-browser/scripts/extract-help-docs.mjs)
- [package/ego-browser/src/help-runtime.test.mjs](package/ego-browser/src/help-runtime.test.mjs)
- [package/ego-browser/src/help-runtime.ts](package/ego-browser/src/help-runtime.ts)

</details>



This page provides a high-level overview of the `ego-lite` build pipeline, the automated testing infrastructure, and the GitHub Actions workflows that manage continuous integration and releases. The project utilizes a modern Node.js 22 stack with a two-phase build process to produce a single-file ESM artifact and a packaged agent skill.

## Build Pipeline Overview

The build process is orchestrated by `package/ego-browser/scripts/build.mjs`. It is designed to be idempotent and safe for concurrent environments by using a lockfile mechanism `.build.lock` [package/ego-browser/scripts/build.mjs:32-42]().

The pipeline follows two distinct phases:
1.  **Transpilation**: `esbuild` is used to transpile all TypeScript source files in `src/` and `scripts/` into the `dist/` directory [package/ego-browser/scripts/build.mjs:58-66](). This phase does not bundle dependencies but prepares the individual modules for the test runner.
2.  **Bundling**: `rollup` takes the entry point at `src/index.ts` and bundles it along with its dependencies into a single, executable ESM file at `dist/out/index.js` [package/ego-browser/scripts/build.mjs:68-85]().

A critical post-processing step involves `extractHelpDocs` from `scripts/extract-help-docs.mjs`. This script uses `acorn` to parse the bundled source and extract JSDoc comments for all exported helpers [package/ego-browser/scripts/extract-help-docs.mjs:19-28](). These are then injected back into the bundle, replacing the `__EGO_EMBEDDED_HELP_DOCS__` placeholder [package/ego-browser/scripts/build.mjs:96-119](). This ensures the `help()` runtime can function without needing to read its own source code from disk, which is necessary for environments where the source is not accessible (e.g., loaded from a `.pak` resource) [package/ego-browser/src/help-runtime.ts:19-26]().

Additionally, the build script synchronizes the agent-facing assets by copying the contents of the `skills/ego-browser` directory into the final output package [package/ego-browser/scripts/build.mjs:89]().

### Build Artifacts and Code Mapping

The following diagram illustrates how the build script transforms source entities into the final distributable structure.

**Build Transformation Flow**
```mermaid
graph TD
    subgraph "Source_Space_(TypeScript)"
        SRC["src/index.ts"]
        DRV["src/driver/*.ts"]
        LRN["src/learning/*.ts"]
        SKILL_SRC["skills/ego-browser/"]
    end

    subgraph "Build_Script_(build.mjs)"
        LOCK[".build.lock"]
        ESB["esbuild_(Transpile)"]
        ROL["rollup_(Bundle)"]
        DOCS["extractHelpDocs()"]
    end

    subgraph "Output_Space_(Artifacts)"
        DIST_OUT["dist/out/index.js_(Executable_ESM)"]
        DIST_SKILL["dist/out/ego-browser/_(Skill_Assets)"]
    end

    SRC --> ESB
    DRV --> ESB
    LRN --> ESB
    SRC --> ROL
    ESB -.-> ROL
    ROL --> DOCS
    DOCS --> DIST_OUT
    SKILL_SRC --> DIST_SKILL
    LOCK -.-> ESB
```
Sources: [package/ego-browser/scripts/build.mjs:45-90](), [package/ego-browser/scripts/extract-help-docs.mjs:1-19]()

For a detailed breakdown of the build configuration and the help documentation extraction, see [Build System and Testing](#6.1).

## Testing Infrastructure

The `ego-lite` test suite focuses on validating the runtime logic and the integrity of site-specific learning packs.

*   **Unit and Integration Tests**: Managed via the native Node.js test runner (`node --test`). Tests are colocated with source files as `*.test.mjs` [AGENTS.md:32-33](). These tests often use `__testing.setOverrides` to inject stubs for browser communication or use a `FakeEgo` double [AGENTS.md:59]().
*   **Help Runtime Verification**: Specific tests in `package/ego-browser/src/help-runtime.test.mjs` ensure that embedded documentation is correctly parsed and accessible to agents, even when the bundle is executed as an eval module [package/ego-browser/src/help-runtime.test.mjs:45-72]().
*   **Skill Validation**: A specialized script, `validate:site-skills` (aliased as `validate:learnings`), ensures that all site learning manifests and tools in `skills/ego-browser/learnings/` adhere to the required schema [CONTRIBUTING.md:111-112]().

For details on writing and running tests, see [Build System and Testing](#6.1).

## CI/CD Workflows

The project uses GitHub Actions to automate quality gates and the release process.

1.  **CI (ci.yml)**: Triggered on pushes to `dev`/`main` and pull requests. It runs `npm test` and `npm run validate:site-skills` [ .github/workflows/ci.yml:4-27](). 
2.  **Release Logic**: On tagged releases (`v*.*.*`), the CI workflow performs a safety check to ensure stable releases point to commits reachable from `main` [ .github/workflows/ci.yml:110-113](). It then packages the build into a ZIP archive [ .github/workflows/ci.yml:89-90]() and uses the GitHub API to generate release notes and upload the artifact [ .github/workflows/ci.yml:129-148]().

### CI/CD Pipeline Logic

The diagram below maps the GitHub Actions jobs to the internal scripts they execute.

**Workflow to Code Mapping**
```mermaid
graph LR
    subgraph "GitHub_Actions_(ci.yml)"
        TEST_JOB["job:_test"]
        REL_JOB["job:_release"]
    end

    subgraph "NPM_Scripts_(package.json)"
        NPM_TEST["npm_test"]
        NPM_VAL["npm_run_validate:site-skills"]
        NPM_BUILD["npm_run_build"]
    end

    subgraph "Filesystem_/_External"
        B_MJS["scripts/build.mjs"]
        ZIP["ego-browser-v*.zip"]
        GHR["GitHub_Release"]
    end

    TEST_JOB --> NPM_TEST
    TEST_JOB --> NPM_VAL
    REL_JOB --> NPM_BUILD
    NPM_BUILD --> B_MJS
    REL_JOB --> ZIP
    ZIP --> GHR
```
Sources: [.github/workflows/ci.yml:25-27](), [.github/workflows/ci.yml:49-50](), [.github/workflows/ci.yml:89-90](), [.github/workflows/ci.yml:140-147]()

For configuration details and release safety checks, see [GitHub Actions Workflows](#6.2).

---

# Page: Build System and Testing

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/scripts/build.mjs](package/ego-browser/scripts/build.mjs)
- [package/ego-browser/scripts/extract-help-docs.mjs](package/ego-browser/scripts/extract-help-docs.mjs)
- [package/ego-browser/scripts/mutation-check.mjs](package/ego-browser/scripts/mutation-check.mjs)
- [package/ego-browser/scripts/real-browser-e2e/cases/index.mjs](package/ego-browser/scripts/real-browser-e2e/cases/index.mjs)
- [package/ego-browser/scripts/real-browser-e2e/cases/keyboard-regression.mjs](package/ego-browser/scripts/real-browser-e2e/cases/keyboard-regression.mjs)
- [package/ego-browser/scripts/real-browser-e2e/cases/macos-input-regression.mjs](package/ego-browser/scripts/real-browser-e2e/cases/macos-input-regression.mjs)
- [package/ego-browser/scripts/real-browser-e2e/cases/pointer.mjs](package/ego-browser/scripts/real-browser-e2e/cases/pointer.mjs)
- [package/ego-browser/scripts/real-browser-e2e/cases/runtime-regression.mjs](package/ego-browser/scripts/real-browser-e2e/cases/runtime-regression.mjs)
- [package/ego-browser/scripts/real-browser-e2e/fixture.mjs](package/ego-browser/scripts/real-browser-e2e/fixture.mjs)
- [package/ego-browser/scripts/real-browser-e2e/runner.mjs](package/ego-browser/scripts/real-browser-e2e/runner.mjs)
- [package/ego-browser/scripts/validate-agent-style.mjs](package/ego-browser/scripts/validate-agent-style.mjs)
- [package/ego-browser/src/cdp-eval.test.mjs](package/ego-browser/src/cdp-eval.test.mjs)
- [package/ego-browser/src/cdp-eval.ts](package/ego-browser/src/cdp-eval.ts)
- [package/ego-browser/src/help-runtime.test.mjs](package/ego-browser/src/help-runtime.test.mjs)
- [package/ego-browser/src/help-runtime.ts](package/ego-browser/src/help-runtime.ts)

</details>



The `ego-browser` build system is a specialized two-phase pipeline designed to produce a single-file ESM artifact for the CLI while maintaining a structured `dist/` directory for internal scripts and validations. The testing infrastructure leverages the native Node.js test runner and includes specialized validation for site-specific learning packs and agent-facing documentation style.

## Build Pipeline Architecture

The build process is orchestrated by `package/ego-browser/scripts/build.mjs`. It ensures concurrency safety and performs transpilation, bundling, and build-time documentation extraction.

### Concurrency Guard
To prevent race conditions during parallel CI jobs or local development, the script uses a lockfile mechanism. It attempts to open `.build.lock` with the `wx` flag (exclusive create). If the file exists, the build aborts with an error [package/ego-browser/scripts/build.mjs:32-42]().

### Phase 1: esbuild Transpilation
The first phase uses `esbuild` to transpile all TypeScript files in `src/` and `scripts/` into the `dist/` directory.
- **Goal**: Create a mirror of the source tree in JavaScript to allow internal scripts to run using standard Node.js resolution [package/ego-browser/scripts/build.mjs:58-66]().
- **Configuration**: Targets `node22` and outputs `esm` format without bundling [package/ego-browser/scripts/build.mjs:51-56]().

### Phase 2: Rollup Bundling
The second phase uses `rollup` to create the final distribution artifact.
- **Goal**: Produce a self-contained `index.js` file containing all dependencies (excluding Node.js built-ins) [package/ego-browser/scripts/build.mjs:68-85]().
- **Entry Point**: `src/index.ts` [package/ego-browser/scripts/build.mjs:69-69]().
- **Output**: `dist/out/index.js` [package/ego-browser/scripts/build.mjs:29-29]().

### Help Documentation Embedding
The build system includes a specialized step to embed JSDoc comments into the runtime.
1. **Extraction**: `extractHelpDocs` uses the `acorn` parser to walk the AST of the bundled source, identifying function declarations and their associated JSDoc blocks [package/ego-browser/scripts/extract-help-docs.mjs:19-65]().
2. **Injection**: The `embedHelpDocs` function replaces the `__EGO_EMBEDDED_HELP_DOCS__` placeholder in `dist/out/index.js` and `dist/src/help-runtime.js` with a JSON-serialized array of documentation objects [package/ego-browser/scripts/build.mjs:96-119]().
3. **Rationale**: This allows the `help()` runtime to provide documentation without reading its own source code, which is necessary when the SDK is loaded from non-file resources like Chrome `.pak` files [package/ego-browser/src/help-runtime.ts:19-26]().

### Build Data Flow

Title: "Build System Transformation Flow"
```mermaid
graph TD
    subgraph "Source Space"
        SRC["src/*.ts"]
        SCR["scripts/*.ts"]
        SKL["../../skills/ego-browser/"]
    end

    subgraph "Phase 1: esbuild (Transpilation)"
        E1["esbuild.build()"]
        D_SRC["dist/src/*.js"]
        D_SCR["dist/scripts/*.js"]
    end

    subgraph "Phase 2: Rollup (Bundling)"
        R1["rollup.rollup()"]
        OUT["dist/out/index.js"]
    end

    subgraph "Documentation Step"
        EXT["extractHelpDocs()"]
        EMB["embedHelpDocs()"]
    end

    SRC --> E1
    SCR --> E1
    E1 --> D_SRC
    E1 --> D_SCR

    SRC -- "Entry: src/index.ts" --> R1
    R1 --> OUT
    OUT -- "AST Parse" --> EXT
    EXT -- "JSON Inject" --> EMB
    EMB --> OUT
    
    SKL -- "cp -r" --> B_SKL["dist/out/ego-browser/"]

    style OUT stroke-width:4px
```
Sources: [package/ego-browser/scripts/build.mjs:44-119](), [package/ego-browser/scripts/extract-help-docs.mjs:1-75]()

---

## Testing and Validation

The project utilizes the native Node.js test runner and specialized linting for agent-facing content.

### Real Browser E2E Suite
The most comprehensive tests are the "Real Browser E2E" cases located in `package/ego-browser/scripts/real-browser-e2e/`.
- **Runner**: `runRealBrowserE2e` in `runner.mjs` orchestrates the execution, starting a local fixture server and invoking the built `ego-browser` CLI [package/ego-browser/scripts/real-browser-e2e/runner.mjs:26-117]().
- **Fixture Server**: `startFixtureServer` provides various HTTP endpoints (redirects, slow loads, file downloads, JSON/Text APIs) to simulate real-world web scenarios [package/ego-browser/scripts/real-browser-e2e/fixture.mjs:18-215]().
- **Test Cases**: `e2eCases` covers environment initialization, task spaces, navigation, pointer/keyboard interactions, and regressions [package/ego-browser/scripts/real-browser-e2e/cases/index.mjs:36-73]().

### Specialized Guards and Linters
- **Mutation Check**: `mutation-check.mjs` ensures that helper functions do not accidentally mutate shared state or arguments in ways that could break the stateless execution model.
- **Agent Style Linter**: `validate-agent-style.mjs` enforces best practices for code snippets intended for LLM agents. It checks for `page.getByText` over `page.locator("text=...")` [package/ego-browser/scripts/validate-agent-style.mjs:42-46]() and flags fixed coordinate clicks or long timeouts [package/ego-browser/scripts/validate-agent-style.mjs:27-40]().
- **Learning Pack Validation**: `validate:site-skills` (triggered via `validate-learning-format.ts`) ensures that site-specific learning packs follow the required manifest schema and domain matching patterns.

### Help Runtime Regression
The `help-runtime.test.mjs` verifies that documentation is correctly embedded. It specifically tests that `help()` works even when the bundle is executed as an `eval` module, simulating the environment of the shipped browser [package/ego-browser/src/help-runtime.test.mjs:45-72]().

### Testing and Validation Components

Title: "Test and Validation Entity Mapping"
```mermaid
graph LR
    subgraph "Command Interface"
        T_CMD["npm test"]
        V_STYLE["npm run validate:agent-style"]
        E2E_CMD["scripts/run-real-browser-e2e.sh"]
    end

    subgraph "Execution Logic"
        NODE_T["node --test"]
        STYLE_L["validate-agent-style.mjs"]
        E2E_RUN["runRealBrowserE2e()"]
    end

    subgraph "Code Entities"
        CASES["e2eCases"]
        FIX_S["startFixtureServer()"]
        H_TEST["help-runtime.test.mjs"]
    end

    T_CMD --> NODE_T
    NODE_T --> H_TEST
    V_STYLE --> STYLE_L
    E2E_CMD --> E2E_RUN
    E2E_RUN --> FIX_S
    E2E_RUN --> CASES
```
Sources: [package/ego-browser/scripts/real-browser-e2e/runner.mjs:1-17](), [package/ego-browser/scripts/validate-agent-style.mjs:8-13](), [package/ego-browser/src/help-runtime.test.mjs:1-14]()

---

## Key Build & Test Files

| File | Purpose |
| :--- | :--- |
| `scripts/build.mjs` | Orchestrates the two-phase build and help-doc embedding [package/ego-browser/scripts/build.mjs:1-94](). |
| `scripts/extract-help-docs.mjs` | Uses `acorn` to parse JSDoc from the generated bundle [package/ego-browser/scripts/extract-help-docs.mjs:1-28](). |
| `src/help-runtime.ts` | Consumes embedded JSON docs to provide `help()` at runtime [package/ego-browser/src/help-runtime.ts:26-55](). |
| `scripts/real-browser-e2e/fixture.mjs` | HTTP server providing regression test endpoints [package/ego-browser/scripts/real-browser-e2e/fixture.mjs:18-215](). |
| `scripts/validate-agent-style.mjs` | Linter for agent-facing documentation and code snippets [package/ego-browser/scripts/validate-agent-style.mjs:1-58](). |
| `scripts/mutation-check.mjs` | Guard against accidental state mutation in helpers. |

Sources: [package/ego-browser/scripts/build.mjs:1-120](), [package/ego-browser/scripts/extract-help-docs.mjs:1-75](), [package/ego-browser/src/help-runtime.ts:1-97](), [package/ego-browser/scripts/real-browser-e2e/fixture.mjs:1-226](), [package/ego-browser/scripts/validate-agent-style.mjs:1-80]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/main-pr-source.yml](.github/workflows/main-pr-source.yml)
- [.github/workflows/publish-ego-browser-skill.yml](.github/workflows/publish-ego-browser-skill.yml)
- [.github/workflows/purge-camo-cache.yml](.github/workflows/purge-camo-cache.yml)
- [.github/workflows/quality-gates.yml](.github/workflows/quality-gates.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [lefthook.yml](lefthook.yml)
- [package/ego-browser/package-lock.json](package/ego-browser/package-lock.json)
- [package/ego-browser/package.json](package/ego-browser/package.json)
- [package/ego-browser/src/env.ts](package/ego-browser/src/env.ts)
- [package/ego-browser/test/skill-publish-workflow.test.js](package/ego-browser/test/skill-publish-workflow.test.js)

</details>



This page documents the automated workflows used for continuous integration, deployment, quality assurance, and repository maintenance within the `ego-lite` project. These workflows ensure code quality, enforce branching policies, and automate the distribution of the `ego-browser` package and agent skills.

## CI Workflow (ci.yml)

The `ci.yml` workflow is the primary pipeline for the repository, handling testing and automated releases.

### Test Job
The `test` job executes on every push to `dev` or `main`, as well as on all pull requests [`.github/workflows/ci.yml`:4-11](). It ensures that the `ego-browser` package remains functional by running:
1.  **Environment Setup**: Configures Node.js 22 and caches dependencies based on `package/ego-browser/package-lock.json` [`.github/workflows/ci.yml`:21-25]().
2.  **Installation**: Runs `npm ci` within the `package/ego-browser` directory [`.github/workflows/ci.yml`:26]().
3.  **Execution**:
    *   `npm test`: Executes the core test suite, which includes building the project and running `node --test` [`.github/workflows/ci.yml`:27](), [`package/ego-browser/package.json`:16]().
    *   `npm run validate:site-skills`: Validates the integrity and schema of site-specific learning packs [`.github/workflows/ci.yml`:28](), [`package/ego-browser/package.json`:20]().

### Release Job
The `release` job is triggered when a tag matching `v*.*.*` is pushed [`.github/workflows/ci.yml`:30](). It depends on the `test` job [`.github/workflows/ci.yml`:31]().

#### Safety Mechanisms and Packaging
*   **Release Channel Resolution**: A bash script determines if the release is a stable version or a beta/prerelease based on the tag regex [`.github/workflows/ci.yml`:57-74]().
*   **Main-Branch Safety Check**: For stable (non-prerelease) tags, the workflow verifies that the commit is reachable from `origin/main` [`.github/workflows/ci.yml`:110-113]().
*   **Artifact Creation**: The project is built via `npm run build`, and the `dist/out` directory is zipped into `ego-browser-${version_tag}.zip` [`.github/workflows/ci.yml`:87-90]().
*   **GitHub Release Management**: Uses `gh api` to generate release notes and `gh release` to create or edit the release, uploading the ZIP artifact [`.github/workflows/ci.yml`:129-148]().

**Sources:** [`.github/workflows/ci.yml`:1-149](), [`package/ego-browser/package.json`:9-21]()

## Quality Gates (quality-gates.yml)

This workflow provides granular feedback on code style, security, and type safety for PRs and pushes to `dev`/`main` [`.github/workflows/quality-gates.yml`:3-18]().

### Implementation Steps
1.  **Style Check**: Uses `prettier --check` on files changed relative to the base branch [`.github/workflows/quality-gates.yml`:44-58]().
2.  **Vulnerability Audit**: Runs `npm audit` with a `moderate` level threshold [`.github/workflows/quality-gates.yml`:60-62]().
3.  **Typecheck**: Runs `tsc --noEmit` via `npm run typecheck` [`.github/workflows/quality-gates.yml`:64-66]().
4.  **Smoke Tests & Skill Validation**: Runs `npm test` and `npm run validate:site-skills` [`.github/workflows/quality-gates.yml`:68-74]().

**Sources:** [`.github/workflows/quality-gates.yml`:1-76]()

## Skill Publishing (publish-ego-browser-skill.yml)

This workflow automates the publication of the `ego-browser` agent skill to external marketplaces (ClawHub and SkillHub) when a version tag is pushed [`.github/workflows/publish-ego-browser-skill.yml`:3-6]().

### Publication Logic
1.  **Validation**: Runs `npm test` and `validate:site-skills` before proceeding [`.github/workflows/publish-ego-browser-skill.yml`:31-34]().
2.  **Archive Preparation**: Copies `skills/ego-browser` to a temporary directory, updates the `version` field in `SKILL.md` using an inline Node.js script, and creates a `.tgz` archive [`.github/workflows/publish-ego-browser-skill.yml`:48-72]().
3.  **ClawHub**: Uses `clawhub skill publish` to upload the skill [`.github/workflows/publish-ego-browser-skill.yml`:111-117]().
4.  **SkillHub**: Installs the `skillhub` CLI (verified via `SKILLHUB_CLI_SHA256`), updates `SKILL.md` metadata (slug/displayName), and performs a `skillhub publish` [`.github/workflows/publish-ego-browser-skill.yml`:129-190]().

**Sources:** [`.github/workflows/publish-ego-browser-skill.yml`:1-194](), [`package/ego-browser/test/skill-publish-workflow.test.js`:11-38]()

## Branch Policy (main-pr-source.yml)

The `main-pr-source.yml` workflow enforces a strict branching strategy: pull requests aimed at `main` must originate from the `dev` branch [`.github/workflows/main-pr-source.yml`:4-17]().

**Sources:** [`.github/workflows/main-pr-source.yml`:1-18]()

## Camo Cache Purge (purge-camo-cache.yml)

Automates the invalidation of GitHub's Camo image cache for dynamic images in `README.md`.
*   **Schedule**: Runs daily at 00:00 UTC [`.github/workflows/purge-camo-cache.yml`:5]().
*   **Mechanism**: Scrapes `README.md` for `camo.githubusercontent.com` URLs and sends a `PURGE` request to each [`.github/workflows/purge-camo-cache.yml`:14-17]().

**Sources:** [`.github/workflows/purge-camo-cache.yml`:1-18]()

## Workflow Architecture Diagrams

The following diagrams bridge the GitHub Action YAML definitions to the specific scripts and tools they invoke within the codebase.

### Build and Release Data Flow
```mermaid
graph TD
    subgraph "GitHub Actions Space"
        tag["Git Tag (v*.*.*)"]
        ci_yml[".github/workflows/ci.yml"]
        publish_yml[".github/workflows/publish-ego-browser-skill.yml"]
    end

    subgraph "Code Entity Space (package/ego-browser)"
        build_mjs["scripts/build.mjs"]
        pkg_json["package.json"]
        validate_script["scripts/validate-site-skills.ts"]
    end

    subgraph "Code Entity Space (skills/ego-browser)"
        skill_md["SKILL.md"]
        learnings["learnings/"]
    end

    tag --> ci_yml
    tag --> publish_yml

    ci_yml -- "npm run build" --> build_mjs
    ci_yml -- "npm run validate:site-skills" --> validate_script
    
    publish_yml -- "updates version" --> skill_md
    publish_yml -- "validates" --> learnings
    
    build_mjs -- "outputs" --> dist_out["dist/out/index.js"]
    dist_out -- "zipped as" --> artifact["ego-browser-v*.zip"]
```
**Sources:** [`.github/workflows/ci.yml`:49-54](), [`.github/workflows/publish-ego-browser-skill.yml`:54-65](), [`package/ego-browser/package.json`:11-20]()

### Quality Gate and Local Hook Alignment
The repository uses `lefthook` to ensure that local commits pass the same checks as the remote Quality Gates.

```mermaid
graph LR
    subgraph "Local (lefthook.yml)"
        pre_commit["pre-commit hook"]
    end

    subgraph "Remote (.github/workflows/quality-gates.yml)"
        q_gates["quality-gates job"]
    end

    subgraph "Command Execution (package/ego-browser)"
        check_style["prettier --check"]
        typecheck["npm run typecheck"]
        test["npm test"]
        validate["npm run validate:site-skills"]
    end

    pre_commit --> check_style
    pre_commit --> typecheck
    pre_commit --> test
    pre_commit --> validate

    q_gates --> check_style
    q_gates --> typecheck
    q_gates --> test
    q_gates --> validate
```
**Sources:** [`lefthook.yml`:12-48](), [`.github/workflows/quality-gates.yml`:44-74]()

## Workflow Summary Table

| Workflow File | Purpose | Trigger | Primary Actions |
| :--- | :--- | :--- | :--- |
| `ci.yml` | CI/CD pipeline | Push/PR | `npm test`, `npm run build`, `gh release` |
| `quality-gates.yml` | Code health checks | Push/PR | `prettier`, `npm audit`, `typecheck` |
| `publish-ego-browser-skill.yml` | Marketplace distribution | Version Tags | `clawhub publish`, `skillhub publish` |
| `main-pr-source.yml` | Branching policy | PR to `main` | Head branch validation |
| `purge-camo-cache.yml` | README image refresh | Daily Cron | `curl -X PURGE` |

**Sources:** [`.github/workflows/ci.yml`:1-11](), [`.github/workflows/quality-gates.yml`:1-18](), [`.github/workflows/publish-ego-browser-skill.yml`:1-6](), [`.github/workflows/main-pr-source.yml`:1-7](), [`.github/workflows/purge-camo-cache.yml`:1-7]()

---

# Page: HTTP Utilities and Miscellaneous Helpers

# HTTP Utilities and Miscellaneous Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.github/workflows/main-pr-source.yml](.github/workflows/main-pr-source.yml)
- [LICENSE](LICENSE)
- [package/ego-browser/.gitignore](package/ego-browser/.gitignore)
- [package/ego-browser/README.md](package/ego-browser/README.md)
- [package/ego-browser/scripts/real-browser-e2e/cases/helper-surface.mjs](package/ego-browser/scripts/real-browser-e2e/cases/helper-surface.mjs)
- [package/ego-browser/src/env.ts](package/ego-browser/src/env.ts)
- [package/ego-browser/src/format.test.mjs](package/ego-browser/src/format.test.mjs)
- [package/ego-browser/src/format.ts](package/ego-browser/src/format.ts)
- [package/ego-browser/src/http.ts](package/ego-browser/src/http.ts)
- [package/ego-browser/src/index.test.mjs](package/ego-browser/src/index.test.mjs)

</details>



This section covers the auxiliary modules that support the `ego-lite` runtime, including fetch strategies for different environments, environment variable management, and output formatting. It also touches on the integration with the Claude and Codex plugin marketplaces.

## High-Level Overview

The `ego-lite` system provides specialized helpers to handle data fetching and environment configuration. These are designed to bridge the gap between the Node.js process and the browser instance.

### Execution Context Bridge
```mermaid
graph TD
    subgraph "Node_Process [Node.js Runtime]"
        SF["serverFetch()"]
        Format["formatCliLogValue()"]
        Env["env.ts (Environment Logic)"]
    end

    subgraph "Browser_Context [Chromium Page]"
        BF["browserFetch()"]
        PageEval["evaluate() / js()"]
    end

    SF -- "native fetch()" --> Internet["External API"]
    BF -- "page.fetch()" --> AuthenticatedAPI["Auth'd Endpoint"]
    PageEval -- "Injects" --> BF
    Format -- "Serializes" --> Stdout["CLI Output"]
```
Sources: [package/ego-browser/src/http.ts:1-52](), [package/ego-browser/src/format.ts:1-300]()

## HTTP and Fetch Helpers

The `http.ts` module exposes two primary functions for fetching data. The choice between them depends on whether the request requires the browser's authentication state (cookies, local storage) or if it should be a standalone request from the Node process.

| Helper | Execution Environment | Use Case |
| :--- | :--- | :--- |
| `serverFetch` | Node.js | Fast API calls or fetching resources that don't require page-specific auth. Uses a `Mozilla/5.0` User-Agent by default [package/ego-browser/src/http.ts:11-27](). |
| `browserFetch` | Browser (via `evaluate`) | Accessing authenticated APIs, resolving relative URLs against the current page, and inheriting browser cookies [package/ego-browser/src/http.ts:35-52](). |

For details on implementation patterns and timeout handling, see [HTTP and Fetch Helpers](#7.1).

Sources: [package/ego-browser/src/http.ts:1-52]()

## Environment and Workspace Management

The `env.ts` module (and related manifests) manages how the CLI locates its skills and configuration. It uses a hierarchy of environment variables to resolve the `agentWorkspace`, which is critical for loading site-specific learnings.

Key environment variables handled:
* `EGO_BROWSER_AGENT_WORKSPACE`: Overrides the default skill search path [package/ego-browser/src/env.ts:9-11](), [package/ego-browser/README.md:45-51]().
* `EGO_BROWSER_FFMPEG_PATH`: Locates the `ffmpeg` binary for video recording.
* `EGO_BROWSER_DEBUG_CLICKS`: Enables visual debugging of pointer events.
* `EGO_BROWSER_NAME`: Customizes the browser instance name.

For details on variable resolution and the Claude/Codex plugin manifests, see [Environment Configuration and Plugin Integration](#7.2).

Sources: [package/ego-browser/src/env.ts:1-49](), [package/ego-browser/README.md:37-57](), [.codex-plugin/plugin.json:1-36]()

## Output Formatting

The `format.ts` module provides `formatCliLogValue`, a utility used to ensure that data logged to the CLI is human-readable. It includes a comprehensive dictionary of `FUNCTION_DOCS` to provide signatures and examples for all agent-facing helpers [package/ego-browser/src/format.ts:16-300](). It also handles edge cases like `BigInt` serialization and circular references [package/ego-browser/src/format.test.mjs:90-99]().

### Formatting Logic Map
```mermaid
graph LR
    Input["Raw JS Object"] --> F["formatCliLogValue()"]
    F --> DocLookup{"In FUNCTION_DOCS?"}
    DocLookup -- "Yes" --> RichOut["Append Signature/Example"]
    DocLookup -- "No" --> StandardOut["JSON Stringify"]
    RichOut --> Final["JSON String (stdout)"]
    StandardOut --> Final
```
Sources: [package/ego-browser/src/format.ts:16-100](), [package/ego-browser/src/format.test.mjs:6-42]()

## Plugin Marketplace Integration

The repository includes manifests for major AI agent platforms to facilitate seamless integration:

* **Claude Code**: Located at `.claude-plugin/marketplace.json`, defining the `browser-skills` plugin version `1.2.5` [/.claude-plugin/marketplace.json:1-24]().
* **Codex**: Located at `.codex-plugin/plugin.json`, providing metadata for the `ego-lite` interface and capabilities like "Authenticated sessions" and "Parallel task spaces" [/.codex-plugin/plugin.json:1-36]().

---

### Child Pages
* [HTTP and Fetch Helpers](#7.1) — Details on `serverFetch` vs `browserFetch` usage and implementation.
* [Environment Configuration and Plugin Integration](#7.2) — Documentation for `env.ts`, `agentWorkspace()` resolution logic, and plugin manifests.

---

# Page: HTTP and Fetch Helpers

# HTTP and Fetch Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package/ego-browser/README.md](package/ego-browser/README.md)
- [package/ego-browser/scripts/real-browser-e2e/cases/helper-surface.mjs](package/ego-browser/scripts/real-browser-e2e/cases/helper-surface.mjs)
- [package/ego-browser/src/format.test.mjs](package/ego-browser/src/format.test.mjs)
- [package/ego-browser/src/format.ts](package/ego-browser/src/format.ts)
- [package/ego-browser/src/http.ts](package/ego-browser/src/http.ts)
- [package/ego-browser/src/index.test.mjs](package/ego-browser/src/index.test.mjs)

</details>



The `ego-lite` system provides two distinct mechanisms for making HTTP requests: `serverFetch` and `browserFetch`. These helpers allow agent scripts to interact with external APIs or retrieve page resources while navigating the trade-offs between Node.js execution and browser-context execution.

### Overview of Fetch Strategies

| Feature | `serverFetch` | `browserFetch` |
| :--- | :--- | :--- |
| **Execution Environment** | Node.js process [package/ego-browser/src/http.ts:11-27]() | Browser Page Context (via `evaluate`) [package/ego-browser/src/http.ts:35-52]() |
| **Authentication** | Manual (must provide headers/tokens) | Automatic (uses browser cookies/session) |
| **CORS Restrictions** | None (Node.js bypasses browser CORS) | Enforced by the browser's security model |
| **Network Identity** | Static "Mozilla/5.0" User-Agent [package/ego-browser/src/http.ts:18-18]() | Matches the current browser session |
| **URL Resolution** | Absolute URLs required | Supports relative URLs (resolves to page origin) [package/ego-browser/src/http.ts:31-31]() |
| **Exposed Facade** | `fetch.server` [package/ego-browser/scripts/real-browser-e2e/cases/helper-surface.mjs:46-46]() | `fetch.browser` [package/ego-browser/scripts/real-browser-e2e/cases/helper-surface.mjs:47-47]() |

---

### Implementation and Data Flow

The `http.ts` module acts as the primary interface for these utilities. While `serverFetch` leverages the native Node.js `fetch` API, `browserFetch` acts as a bridge, serializing options and injecting them into the browser via the `evaluate` helper from `cdp-eval.js` [package/ego-browser/src/http.ts:1-1]().

#### Fetch Execution Flow
This diagram illustrates how a request initiated in an agent script flows through either the Node process or the Browser runtime.

"Fetch Execution Flow"
```mermaid
graph TD
    subgraph "Agent Script (Node Process)"
        "AgentCode[Agent Script]" --> "serverFetch[serverFetch()]"
        "AgentCode[Agent Script]" --> "browserFetch[browserFetch()]"
    end

    subgraph "Node Runtime"
        "serverFetch[serverFetch()]" --> "NodeFetch[nativeFetch]"
        "NodeFetch[nativeFetch]" --> "Internet1((Public Internet))"
    end

    subgraph "Browser Runtime (CDP)"
        "browserFetch[browserFetch()]" --> "eval_helper[evaluate() helper]"
        "eval_helper[evaluate() helper]" -- "Runtime.evaluate" --> "PageContext[Browser Page Context]"
        "PageContext[Browser Page Context]" --> "BrowserFetch[window.fetch()]"
        "BrowserFetch[window.fetch()]" --> "Internet2((Authenticated Site))"
    end

    "Internet1((Public Internet))" -.-> "serverFetch[serverFetch()]"
    "Internet2((Authenticated Site))" -.-> "browserFetch[browserFetch()]"
```
**Sources:**
- `serverFetch` implementation: [package/ego-browser/src/http.ts:11-27]()
- `browserFetch` implementation: [package/ego-browser/src/http.ts:35-52]()
- Use of `evaluate`: [package/ego-browser/src/http.ts:38-51]()

---

### Detailed Helper Specifications

#### serverFetch
`serverFetch` is intended for general-purpose API calls where the agent does not need to leverage the user's active browser session (e.g., fetching public documentation or calling an API with an explicit `Authorization` header).

*   **User-Agent:** It explicitly sets a `User-Agent` of `Mozilla/5.0` to avoid being blocked by basic bot detection [package/ego-browser/src/http.ts:18-18]().
*   **Timeout:** Defaults to 20 seconds, implemented via `AbortSignal.timeout` [package/ego-browser/src/http.ts:15-19]().
*   **Error Handling:** Throws an error if the response status is not `ok` (2xx) [package/ego-browser/src/http.ts:21-25]().

#### browserFetch
`browserFetch` is the preferred tool for interacting with the site currently loaded in the browser. It executes a `fetch` command within the page's execution context using `evaluate()` [package/ego-browser/src/http.ts:38-51]().

*   **Session Inheritance:** Because it runs inside the page, it automatically includes the cookies, localStorage, and CSRF tokens associated with the current site.
*   **Relative URLs:** It allows the agent to fetch paths like `/api/v1/user` without knowing the full domain, as the browser resolves these against the current page origin [package/ego-browser/src/http.ts:31-31]().
*   **Serialization:** The function stringifies the `url`, `options`, and `timeout` into a JSON payload which is then interpolated into the browser-side async function [package/ego-browser/src/http.ts:37-39]().
*   **Timeout Management:** Uses an `AbortController` and `setTimeout` inside the browser context to enforce the request deadline [package/ego-browser/src/http.ts:40-41]().

---

### Entity Mapping: Code to Logic

This diagram maps the high-level concepts to the specific functions and variables defined in the `http.ts` source.

"HTTP Helper Entity Map"
```mermaid
classDiagram
    class "http.ts" {
        +serverFetch(url, options)
        +browserFetch(url, options)
        -nativeFetch
    }

    class "Node Fetch Logic" {
        +AbortSignal.timeout()
        +headers: User-Agent
        +nativeFetch: globalThis.fetch
    }

    class "Browser Fetch Logic" {
        +AbortController
        +window.fetch()
        +JSON.stringify(payload)
        +evaluate()
    }

    "http.ts" --|> "Node Fetch Logic" : implements serverFetch
    "http.ts" --|> "Browser Fetch Logic" : implements browserFetch
    "Browser Fetch Logic" ..> "cdp-eval.ts" : calls evaluate()
```

**Sources:**
- `serverFetch` options and native fetch binding: [package/ego-browser/src/http.ts:3-20]()
- `browserFetch` implementation and payload: [package/ego-browser/src/http.ts:35-41]()
- Import of `evaluate`: [package/ego-browser/src/http.ts:1-1]()

### SDK Installation and Log Formatting

The fetch helpers are exposed to the agent via `installEgoSdk`, which attaches them to the `fetch` property of the target object [package/ego-browser/src/index.test.mjs:45-47](). 

The `formatCliLogValue` utility provides documentation for these helpers when the agent inspects the `helpers` or `ego` object [package/ego-browser/src/format.ts:16-16]().

| Code Entity | Log Representation | Example Usage |
| :--- | :--- | :--- |
| `serverFetch` | `fetch.server(url, options?) => Promise<string>` | `await fetch.server('https://api.example.com/data')` |
| `browserFetch` | `fetch.browser(url, options?) => Promise<string>` | `await fetch.browser('/api/current-user')` |

**Sources:**
- `installEgoSdk` logic: [package/ego-browser/src/index.test.mjs:45-47]()
- Helper surface testing: [package/ego-browser/scripts/real-browser-e2e/cases/helper-surface.mjs:45-47]()
- CLI log formatting tests: [package/ego-browser/src/format.test.mjs:6-20]()

### Usage Guidelines

1.  **Use `browserFetch` when:**
    *   You need to perform an action on a website where the user is already logged in (e.g., posting a comment, fetching private profile data).
    *   The target endpoint has strict CORS or CSRF protections that require a valid browser session.
    *   You are working with relative URLs [package/ego-browser/src/http.ts:31-31]().

2.  **Use `serverFetch` when:**
    *   You are fetching data from a third-party API (e.g., GitHub API, OpenAI) that requires its own API keys.
    *   The browser page is currently navigating or unstable.
    *   You want to bypass browser-enforced CORS restrictions for public data [package/ego-browser/src/http.ts:7-9]().

**Sources:**
- `serverFetch` documentation: [package/ego-browser/src/http.ts:5-10]()
- `browserFetch` documentation: [package/ego-browser/src/http.ts:29-34]()
- Surface testing of fetch helpers: [package/ego-browser/scripts/real-browser-e2e/cases/helper-surface.mjs:45-47]()

---

# Page: Environment Configuration and Plugin Integration

# Environment Configuration and Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.github/workflows/main-pr-source.yml](.github/workflows/main-pr-source.yml)
- [LICENSE](LICENSE)
- [package/ego-browser/.gitignore](package/ego-browser/.gitignore)
- [package/ego-browser/src/env.ts](package/ego-browser/src/env.ts)
- [spec/agent-skills-spec.md](spec/agent-skills-spec.md)

</details>



This page documents the configuration layer of `ego-lite`, focusing on how environment variables influence the runtime behavior and how the system integrates with external platforms like Claude Code and Codex via plugin manifests.

## Environment Variables and Configuration

The `ego-lite` runtime relies on specific environment variables to locate its skill definitions, configure browser behavior, and manage workspace paths. The primary logic for environment handling is contained within `package/ego-browser/src/env.ts`.

### Key Environment Variables

| Variable | Description |
| :--- | :--- |
| `EGO_BROWSER_AGENT_WORKSPACE` | Overrides the default search path for the `ego-browser` skill directory [[package/ego-browser/src/env.ts:9-11]](). |
| `EGO_BROWSER_NAME` | Specifies the target browser instance name (e.g., "Google Chrome", "Arc"). |
| `EGO_BROWSER_DEBUG_CLICKS` | When set, the driver provides visual feedback or extended logging for click interactions. |
| `EGO_BROWSER_DOMAIN_SKILLS` | Controls the loading of site-specific learning packs and domain-aware tools. |
| `EGO_BROWSER_FFMPEG_PATH` | Path to the `ffmpeg` binary for video recording features. |
| `EGO_BROWSER_NO_UPDATE_NOTIFIER` | Disables checks for newer versions of the CLI. |

### Workspace Resolution Logic

The `agentWorkspace()` function determines the root directory for agent skills. This is critical for locating the `SKILL.md` runbook and bundled site learnings.

The resolution follows this priority order:
1.  **Explicit Override**: If `EGO_BROWSER_AGENT_WORKSPACE` is set, it resolves that path (supporting `~` expansion via `resolvePath`) [[package/ego-browser/src/env.ts:9-11]]().
2.  **Bundled Path**: It checks for a directory named `ego-browser` relative to the source directory [[package/ego-browser/src/env.ts:13-16]]().
3.  **Monorepo Default**: It falls back to the standard monorepo structure: `../../skills/ego-browser` [[package/ego-browser/src/env.ts:18]]().

### Environment Loading Flow

The `loadEnv()` function orchestrates the loading of `.env` files. It performs a two-stage load to ensure that both the core repository and the specific agent workspace can provide configuration [[package/ego-browser/src/env.ts:46-49]]().

**Environment Loading Sequence**
```mermaid
graph TD
    subgraph "env.ts Implementation"
        [Start] --> ["loadEnv()"]
        ["loadEnv()"] --> ["loadEnvFile(REPO_ROOT/.env)"]
        ["loadEnvFile(REPO_ROOT/.env)"] --> ["agentWorkspace()"]
        ["agentWorkspace()"] --> ["loadEnvFile(WS/.env)"]
    end

    subgraph "File Processing (loadEnvFile)"
        ["readFileSync()"] --> ["Split by Line"]
        ["Split by Line"] --> ["Filter Comments/Empty"]
        ["Filter Comments/Empty"] --> ["Parse Key=Value"]
        ["Parse Key=Value"] --> ["Assign to process.env"]
    end

    ["loadEnvFile(REPO_ROOT/.env)"] -.-> ["readFileSync()"]
    ["loadEnvFile(WS/.env)"] -.-> ["readFileSync()"]
```
**Sources:** `[package/ego-browser/src/env.ts:8-19, 28-44, 46-49]()`

---

## Workspace and Path Utilities

The system includes helper functions to normalize paths across different environments, particularly handling home directory shortcuts.

### Path Resolution
The `resolvePath(path)` function handles the `~` character, expanding it to the user's home directory using `process.env.HOME` or `process.env.USERPROFILE` [[package/ego-browser/src/env.ts:21-26]]().

### Directory Constants
The module exports two primary constants used for internal pathing:
*   `SRC_DIR`: The directory containing the current module, resolved via `import.meta.url` [[package/ego-browser/src/env.ts:5]]().
*   `REPO_ROOT`: The parent directory of the source, used to anchor relative file lookups [[package/ego-browser/src/env.ts:6]]().

**Sources:** `[package/ego-browser/src/env.ts:5-6, 21-26]()`

---

## Plugin Integration

`ego-lite` provides manifests for integration with AI agent marketplaces, specifically for Claude Code and Codex.

### Claude Code Plugin Manifest
The file `.claude-plugin/marketplace.json` defines the `ego-agent-skills` plugin [[.claude-plugin/marketplace.json:3]](). It specifies the `browser-skills` plugin (version 1.2.5) and points to the `./skills/ego-browser` directory for skill definitions [[.claude-plugin/marketplace.json:13-21]]().

### Codex Plugin Manifest
The file `.codex-plugin/plugin.json` provides metadata for the Codex platform, including display names, descriptions, and capabilities like "Authenticated sessions" and "Parallel task spaces" [[.codex-plugin/plugin.json:1-36]](). It explicitly references the `./skills/` directory for its tool definitions [[.codex-plugin/plugin.json:14]]().

### Agent Skills Specification
The project adheres to the external **Agent Skills Specification**, which defines how tools and documentation should be structured for consumption by LLMs. The local documentation points to the canonical specification at `https://agentskills.io/specification` [[spec/agent-skills-spec.md:1-3]()].

---

## Data Flow: Configuration to Runtime

The following diagram illustrates how environment variables and plugin manifests bridge the gap between the local filesystem and the agent execution space.

**Configuration Mapping**
```mermaid
graph LR
    subgraph "Natural Language / Manifest Space"
        ["marketplace.json"]
        ["plugin.json"]
        ["Agent Skills Spec"]
    end

    subgraph "Code Entity Space (env.ts)"
        ["agentWorkspace()"]
        ["loadEnv()"]
        ["process.env"]
    end

    subgraph "Filesystem / Runtime"
        ["SKILL.md"]
        ["site-learning packs"]
        ["CDP Drivers"]
    end

    ["marketplace.json"] -- "points to" --> ["SKILL.md"]
    ["plugin.json"] -- "defines capabilities" --> ["CDP Drivers"]
    ["Agent Skills Spec"] -- "standardizes" --> ["SKILL.md"]
    
    ["loadEnv()"] -- "populates" --> ["process.env"]
    ["process.env"] -- "EGO_BROWSER_AGENT_WORKSPACE" --> ["agentWorkspace()"]
    ["agentWorkspace()"] -- "locates" --> ["SKILL.md"]
    ["agentWorkspace()"] -- "locates" --> ["site-learning packs"]
```

**Sources:** `[package/ego-browser/src/env.ts:8-19, 46-49](), [.claude-plugin/marketplace.json:13-21](), [.codex-plugin/plugin.json:14-26](), [spec/agent-skills-spec.md:1-3]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/assets/banner.png](docs/assets/banner.png)
- [docs/assets/ego-vs-agent-benchmark.png](docs/assets/ego-vs-agent-benchmark.png)
- [package/ego-browser/src/browser-runtime.test.mjs](package/ego-browser/src/browser-runtime.test.mjs)
- [package/ego-browser/src/ego-errors.test.mjs](package/ego-browser/src/ego-errors.test.mjs)
- [package/ego-browser/src/ego-errors.ts](package/ego-browser/src/ego-errors.ts)
- [package/ego-browser/src/helpers.ts](package/ego-browser/src/helpers.ts)
- [skills/ego-browser/SKILL.md](skills/ego-browser/SKILL.md)

</details>



This glossary defines the core technical terms, domain concepts, and code entities used in the `ego-lite` project. It serves as a reference for onboarding engineers to understand the specialized vocabulary used in the codebase and documentation.

## Core Concepts

### Task Space
A **Task Space** is an isolated browsing context provided by the ego-browser. Unlike standard browser profiles, Task Spaces share the user's primary login state (cookies, sessions) but maintain independent tab sets and window states [skills/ego-browser/SKILL.md:61-63](). This allows an agent to work in a "background" workspace without interfering with the user's active tabs [README.md:20-23]().

### Space Control Protocol
A coordination mechanism ensuring that only one actor (the AI agent or the human user) interacts with a Task Space at a time [skills/ego-browser/SKILL.md:75-76]().
*   **Handoff**: The agent relinquishes control to the user (e.g., for solving a CAPTCHA) using `handOffTaskSpace` [skills/ego-browser/SKILL.md:36-36]().
*   **Takeover**: The agent regains control after user intervention using `takeOverTaskSpace` [skills/ego-browser/SKILL.md:36-36]().
*   **Hard Stop**: A state where the user has taken control, resulting in an `EGO_TASK_SPACE_USER_IN_CONTROL` error. The agent must not retry until explicitly asked to continue [package/ego-browser/src/ego-errors.ts:57-64]().

### Heredoc Execution
The primary interface for agents to interact with the browser. Agents emit a Bash "heredoc" containing JavaScript, which is piped into the `ego-browser` CLI. Each heredoc runs in a fresh Node.js process where all helper functions are pre-injected into the global scope [skills/ego-browser/SKILL.md:15-15]().

### Site Learning (Skill)
A domain-specific knowledge pack. It contains `notes` (markdown files with site-specific tips) and `tools` (reusable JavaScript functions for specific site actions). These are discovered and loaded via the `learning` module [package/ego-browser/src/helpers.ts:19-25]().

**Sources:** [README.md:20-23](), [skills/ego-browser/SKILL.md:15-79](), [package/ego-browser/src/ego-errors.ts:57-64](), [package/ego-browser/src/helpers.ts:19-25]()

---

## Technical Terms & Code Entities

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **`globalThis.ego`** | The bridge object exposed by the Chromium runtime to the Node.js process, providing CDP transport and task space management. | [package/ego-browser/src/helpers.ts:108-109]() |
| **`RefMap`** | A data structure mapping short numeric IDs (e.g., `@1`) to backend browser nodes, roles, and names. | [AGENTS.md:17-17]() |
| **`backendNodeId`** | A unique identifier for a DOM node used by the Chrome DevTools Protocol (CDP) that persists across some DOM mutations. | [AGENTS.md:17-17]() |
| **`snapshotText`** | A high-level helper that generates a semantic, text-based representation of the page for LLM consumption. | [skills/ego-browser/SKILL.md:38-38]() |
| **`cliLog`** | The canonical output function used inside agent scripts to return data to the terminal. | [skills/ego-browser/SKILL.md:48-48]() |
| **`browserFetch`** | An HTTP request helper that executes *inside* the browser page context, inheriting the user's cookies and auth headers. | [package/ego-browser/src/helpers.ts:101-101]() |
| **`serverFetch`** | An HTTP request helper that executes from the Node.js process, bypassing browser-side cookies. | [package/ego-browser/src/helpers.ts:101-101]() |
| **`EgoErrorCode`** | Stable error codes emitted by native bindings (e.g., `EGO_TASK_SPACE_NOT_FOUND`) used for programmatic branching. | [package/ego-browser/src/ego-errors.ts:21-37]() |
| **`drainEvents`** | Consumes and returns the async event queue produced by the page (navigation, network, etc.). | [skills/ego-browser/SKILL.md:53-53]() |

**Sources:** [package/ego-browser/src/helpers.ts:101-109](), [AGENTS.md:17-17](), [skills/ego-browser/SKILL.md:38-53](), [package/ego-browser/src/ego-errors.ts:21-37]()

---

## System Architecture Diagrams

### From Natural Language to Code Execution
This diagram illustrates how an agent's intent (Natural Language) is transformed into browser actions through specific code entities.

"Agent Script to Browser Action Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Click the Login button'"]
    end

    subgraph "Code Entity Space (Node.js Runtime)"
        B["Heredoc Stdin"] --> C["runMain() in run.ts"]
        C --> D["click() helper in helpers.ts"]
        D --> E["pointer.click() in driver/pointer.ts"]
        E --> F["browserCdp() in browser-runtime.ts"]
    end

    subgraph "Browser Space (Chromium)"
        F --> G["globalThis.ego.sendCDPMessage"]
        G --> H["Input.dispatchMouseEvent"]
    end

    A -.->|Transpiled by Agent| B
```
**Sources:** [package/ego-browser/src/helpers.ts:30-30](), [package/ego-browser/src/browser-runtime.test.mjs:32-47](), [CONTRIBUTING.md:141-173]()

### Element Resolution & The RefMap
This diagram shows how the system resolves a semantic reference (like `@5`) back to a physical element in the browser.

"Semantic Ref to Physical Node Resolution"
```mermaid
graph LR
    subgraph "Agent Context"
        Ref["'@5'"]
    end

    subgraph "RefMap Logic"
        Ref --> Parse["parseRef() in element-resolver.ts"]
        Parse --> Lookup["RefMap lookup in ref-state.ts"]
    end

    subgraph "Resolution Strategy"
        Lookup -->|Backend ID| StrategyA["DOM.getBoxModel via backendNodeId"]
        Lookup -->|Stale Fallback| StrategyB["AX Tree Search via Role/Name"]
    end

    subgraph "CDP Transport"
        StrategyA --> Transport["browserCdp() in browser-runtime.ts"]
        StrategyB --> Transport
    end

    Transport --> Result["Physical X,Y Coordinates"]
```
**Sources:** [AGENTS.md:16-17](), [CONTRIBUTING.md:46-46](), [package/ego-browser/src/browser-runtime.test.mjs:13-15]()

---

## Error Handling Contracts

The system distinguishes between **routable obstacles** and **hard stops**. The `resolveEgoError` function ensures that agents receive consistent messaging regardless of the underlying binding error shape [package/ego-browser/src/ego-errors.ts:93-112]().

| Code | Type | Meaning | Agent Action |
| :--- | :--- | :--- | :--- |
| `EGO_TASK_SPACE_USER_IN_CONTROL` | Hard Stop | User clicked a tab or took control. | Pause; wait for `takeOverTaskSpace()`. |
| `EGO_TASK_SPACE_INACTIVE` | Hard Stop | User ended the task space. | Pause; wait for `claimTaskSpace()`. |
| `EGO_OPERATION_FAILED` | Obstacle | Generic CDP or DOM failure. | Retry or report error. |
| `EGO_INVALID_ARGUMENT` | Obstacle | Script passed bad data to a helper. | Fix script and retry. |
| `EGO_SNAPSHOT_FAILED` | Obstacle | Kernel-level snapshot failure. | Retry or check page state. |

**Sources:** [package/ego-browser/src/ego-errors.ts:48-65](), [package/ego-browser/src/ego-errors.ts:123-128](), [package/ego-browser/src/ego-errors.ts:21-37]()