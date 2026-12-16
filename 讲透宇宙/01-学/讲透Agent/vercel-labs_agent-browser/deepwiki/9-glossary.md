<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-browser · page 9 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/src/native/actions.rs](cli/src/native/actions.rs)
- [cli/src/native/e2e_tests.rs](cli/src/native/e2e_tests.rs)
- [cli/src/output.rs](cli/src/output.rs)
- [skill-data/core/SKILL.md](skill-data/core/SKILL.md)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used within the `agent-browser` codebase. It provides a mapping between high-level concepts and the underlying Rust implementation.

## Core Domain Terms

### Session
A **Session** represents an isolated browser context. It manages its own cookies, localStorage, and browser metadata. Sessions can be ephemeral (default) or persistent.
*   **Implementation**: Managed within `DaemonState` [cli/src/native/actions.rs:18-20]().
*   **Persistent Sessions**: Triggered by the `--session` flag, which auto-saves/restores state to the local filesystem via `maybe_autosave_restore_state` [cli/src/native/e2e_tests.rs:20-21]().
*   **Data Flow**: When a command is received, the `DaemonState` identifies the active session and routes CDP commands to the appropriate `CdpClient` [cli/src/native/cdp/client.rs:19-25]().

Sources: [cli/src/native/actions.rs:18-20](), [cli/src/native/e2e_tests.rs:20-21](), [cli/src/native/cdp/client.rs:19-25]()

### Ref (Element Reference)
A **Ref** is a stable, short-form identifier (e.g., `@e1`, `@e2`) used by AI agents to interact with elements without needing complex CSS or XPath selectors.
*   **Lifecycle**: Generated during a `snapshot` command [cli/src/native/snapshot.rs:37]().
*   **Mapping**: Stored in a `RefMap` which maps the ID to a `RefEntry` containing the `backend_node_id`, role, and accessible name [cli/src/native/element.rs:28]().
*   **Stale Ref Fallback**: If a `backend_node_id` becomes stale (e.g., after a DOM mutation), the system attempts to re-resolve the element using its cached role and name via `resolve_element_object_id` [cli/src/native/actions.rs:18-37]().

Sources: [cli/src/native/snapshot.rs:37](), [cli/src/native/element.rs:28](), [cli/src/native/actions.rs:18-37]()

### Snapshot
A **Snapshot** is a serialized representation of the page's accessibility tree. It is the primary way AI agents "see" the page.
*   **Extraction**: Uses the CDP `Accessibility.getFullAXTree` command via `SnapshotOptions` [cli/src/native/snapshot.rs:37]().
*   **Filtering**: The system filters the raw tree to include only "interactive" or "content" roles to reduce LLM token usage [skill-data/core/SKILL.md:89-97]().
*   **Enhanced Metadata**: Can include bounding boxes or annotations using flags [cli/src/native/snapshot.rs:36-37]().

Sources: [cli/src/native/snapshot.rs:36-37](), [skill-data/core/SKILL.md:89-97]()

### Daemon
The **Daemon** is a long-running background process (implemented in Rust) that maintains the browser instance and manages IPC (Inter-Process Communication) via Unix sockets or TCP.
*   **Lifecycle**: Started automatically by `run_daemon` [cli/src/native/actions.rs:18-40](). It uses runtime state files in the socket directory to track liveness [cli/src/connection.rs:13-14]().
*   **State**: Held in `DaemonState`, which tracks the `BrowserManager`, `RefMap`, and active network/tracing states [cli/src/native/actions.rs:18-42]().

Sources: [cli/src/native/actions.rs:18-42](), [cli/src/connection.rs:13-14]()

### WebMCP (Experimental)
A system for discovering and invoking tools provided by the current web page directly from the agent.
*   **Implementation**: Managed via `webmcp.rs` and integrated into the `execute_command` pipeline [cli/src/native/actions.rs:47]().
*   **Discovery**: Discovers tools registered by page JavaScript, including frame-aware selection [cli/src/output.rs:161-175]().
*   **Invocation**: Commands like `webmcp_invoke` and `webmcp_result` handle the lifecycle of page-provided tools [cli/src/output.rs:176-191]().

Sources: [cli/src/native/actions.rs:47](), [cli/src/output.rs:161-191]()

---

## Technical Architecture Diagrams

### From Natural Language to Code Entities (Interaction Flow)
The following diagram bridges the gap between a user command and the internal Rust structures that handle it.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    CMD[""click @e1""]
  end

  subgraph "CLIClient"
    MAIN["main.rs"]
    PARSE["commands.rs"]
    SEND["connection.rs"]
    CLIENT_REQ["RequestStruct"]
  end

  subgraph "DaemonLayer"
    EXEC["execute_command()"]
    D_STATE["DaemonState"]
    REF_LOOKUP["RefMap"]
  end

  subgraph "BrowserControl"
    INT_DISPATCH["interaction.rs"]
    CDP_SEND["CdpClient::send_command_typed()"]
  end

  CMD --> MAIN
  MAIN --> PARSE
  PARSE --> SEND
  SEND --> CLIENT_REQ
  CLIENT_REQ -- "UnixSocket/TCP" --> EXEC
  EXEC --> D_STATE
  EXEC --> REF_LOOKUP
  REF_LOOKUP --> INT_DISPATCH
  INT_DISPATCH --> CDP_SEND
  CDP_SEND -- "WebSocket" --> BROWSER["ChromiumCDP"]
```
Sources: [cli/src/native/actions.rs:18-42](), [cli/src/connection.rs:13-14](), [cli/src/output.rs:1-35]()

### Snapshot and Ref Resolution System
This diagram shows how the system translates a visual element into a stable Reference.

```mermaid
graph TD
  subgraph "SnapshotGeneration"
    AX_TREE["AccessibilityGetFullAXTree"]
    SNAP_OPTS["SnapshotOptions"]
    GEN_REF["RefMap"]
  end

  subgraph "DataStorage"
    REF_ENTRY["RefEntry_backend_node_id_role_name"]
  end

  subgraph "ElementResolution"
    RESOLVE["resolve_element_object_id()"]
    FAST_PATH["TryBackendNodeIdViaDOMResolveNode"]
    FALLBACK["resolve_element_by_role_name()"]
  end

  AX_TREE --> SNAP_OPTS
  SNAP_OPTS --> GEN_REF
  GEN_REF --> REF_ENTRY
  REF_ENTRY --> RESOLVE
  RESOLVE --> FAST_PATH
  FAST_PATH -- "IfStaleOrError" --> FALLBACK
  FALLBACK -- "CDPQuery" --> BROWSER["Chromium"]
```
Sources: [cli/src/native/snapshot.rs:36-37](), [cli/src/native/element.rs:13-28](), [cli/src/native/actions.rs:18-42]()

---

## Glossary Table

| Term | Definition | Relevant Code |
| :--- | :--- | :--- |
| **CDP** | Chrome DevTools Protocol. The primary protocol used to control Chromium. | `cli/src/native/cdp/` [cli/src/native/actions.rs:18-25]() |
| **CdpClient** | The Rust struct responsible for managing the WebSocket connection to the browser and dispatching commands. | `CdpClient` [cli/src/native/cdp/client.rs:19-25]() |
| **RefMap** | A collection of element references generated during a snapshot. | `RefMap` [cli/src/native/element.rs:28]() |
| **BackendNodeId** | An identifier provided by Chromium for a DOM node that is stable across some mutations but can become stale. | [cli/src/native/element.rs:13-28]() |
| **DomainFilter** | A security mechanism that allows/blocks navigation based on an allowlist. | `DomainFilter` [cli/src/native/network.rs:31]() |
| **ActionPolicy** | A configuration-driven system that determines if a specific action (like `click`) is permitted or requires confirmation. | `ActionPolicy` [cli/src/native/policy.rs:32]() |
| **HarEntry** | Metadata for a single network request/response, used to export HAR 1.2 files. | `HarEntry` [cli/src/native/actions.rs:86-117]() |
| **StreamServer** | A WebSocket server within the daemon that streams screencasts and browser events to the dashboard. | `StreamServer` [cli/src/native/stream.rs:40-41]() |
| **Boundary Nonce** | A CSPRNG-generated token used to wrap untrusted page content in CLI output to prevent LLM prompt injection. | `get_boundary_nonce` [cli/src/output.rs:11-17]() |
| **ChromeProcess** | Wrapper for the spawned Chromium child process, managing its lifecycle and process group. | `ChromeProcess` [cli/src/native/cdp/chrome.rs:18-25]() |
| **WaitUntil** | Strategy for determining when a page navigation is complete (e.g., `Load`, `NetworkIdle`). | `WaitUntil` [cli/src/native/actions.rs:18-58]() |
| **TabRef** | A reference to a browser tab, either by stable ID (e.g., `t1`) or user-assigned label. | `tab_binding` [cli/src/native/tab_binding.rs:1]() |
| **LaunchOptions** | Configuration struct for browser startup parameters (headless, proxy, user-data-dir, etc.). | `LaunchOptions` [cli/src/native/cdp/chrome.rs:19]() |
| **Auth Vault** | AES-256-GCM encrypted storage for user credentials, used by `auth_login`. | `auth` [cli/src/native/auth.rs:16-20]() |
| **Skill** | A packaged set of instructions and metadata (YAML + Markdown) that teaches an AI agent how to perform specific tasks. | `SKILL.md` [skill-data/core/SKILL.md:1-5]() |

Sources: [cli/src/native/actions.rs:18-117](), [cli/src/native/element.rs:13-28](), [cli/src/output.rs:11-17](), [skill-data/core/SKILL.md:1-5]()

## Abbreviation Key
*   **AX**: Accessibility (as in AXTree).
*   **CDP**: Chrome DevTools Protocol.
*   **IPC**: Inter-Process Communication.
*   **SPA**: Single Page Application (relevant for navigation and wait strategies) [cli/src/native/actions.rs:49-58]().
*   **CSPRNG**: Cryptographically Secure Pseudo-Random Number Generator (used for output boundaries) [cli/src/output.rs:11-17]().
*   **HAR**: HTTP Archive format, used for network recording [cli/src/native/actions.rs:86-117]().

Sources: [cli/src/native/actions.rs:49-117](), [cli/src/output.rs:11-17]()