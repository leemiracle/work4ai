<!-- source: DeepWiki mcp.deepwiki.com · repo superjack2050/1688-cli · page 4 Session Subsystems · fetched 2026-11-17 -->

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

