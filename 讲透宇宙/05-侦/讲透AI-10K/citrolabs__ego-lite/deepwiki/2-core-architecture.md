<!-- source: DeepWiki mcp.deepwiki.com · repo citrolabs/ego-lite · page 2 Core Architecture · fetched 2026-11-19 -->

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

