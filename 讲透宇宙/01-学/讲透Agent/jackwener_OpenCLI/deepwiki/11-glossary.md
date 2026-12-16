<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · page 11 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [docs/guide/plugins.md](docs/guide/plugins.md)
- [docs/zh/guide/plugins.md](docs/zh/guide/plugins.md)
- [extension/dist/background.js](extension/dist/background.js)
- [extension/src/background.test.ts](extension/src/background.test.ts)
- [extension/src/background.ts](extension/src/background.ts)
- [extension/src/cdp.test.ts](extension/src/cdp.test.ts)
- [extension/src/cdp.ts](extension/src/cdp.ts)
- [extension/src/protocol.ts](extension/src/protocol.ts)
- [src/browser/cdp.test.ts](src/browser/cdp.test.ts)
- [src/browser/cdp.ts](src/browser/cdp.ts)
- [src/browser/daemon-client.ts](src/browser/daemon-client.ts)
- [src/browser/page.test.ts](src/browser/page.test.ts)
- [src/browser/page.ts](src/browser/page.ts)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/commanderAdapter.test.ts](src/commanderAdapter.test.ts)
- [src/commanderAdapter.ts](src/commanderAdapter.ts)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/errors.ts](src/errors.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/output.test.ts](src/output.test.ts)
- [src/output.ts](src/output.ts)
- [src/plugin-path.test.ts](src/plugin-path.test.ts)
- [src/plugin-path.ts](src/plugin-path.ts)
- [src/plugin-runtime.test.ts](src/plugin-runtime.test.ts)
- [src/plugin-runtime.ts](src/plugin-runtime.ts)
- [src/plugin.test.ts](src/plugin.test.ts)
- [src/plugin.ts](src/plugin.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)
- [src/types.ts](src/types.ts)
- [tests/e2e/management.test.ts](tests/e2e/management.test.ts)

</details>



## Purpose and Scope
This wiki page provides formal technical definitions for codebase-specific terms, architectural concepts, and internal components across the OpenCLI repository. It includes explicit code pointers, implementation references, and architectural mappings for engineers contributing to or building upon OpenCLI.

Sources: [src/registry.ts:1-20](), [src/browser/page.ts:1-10]()

---

## Core Architectural Entities

### Adapter
The fundamental unit of extensibility in OpenCLI. An adapter maps a website or external API to one or more CLI commands.
*   **TypeScript/JS Adapter**: Programmatic definitions using the `cli()` builder function [src/registry.ts:71-93](). These support direct use of the `IPage` interface [src/types.ts:72-143]() and custom pipelines.
*   **Implementation**: Represented by the `CliCommand` interface [src/registry.ts:25-50]().
Sources: [src/registry.ts:25-50](), [src/registry.ts:71-93](), [src/types.ts:72-143]()

### cli() Registry
The central registry that stores and indexes all discovered CLI commands.
*   **Implementation**: Managed via `getRegistry()` and `registerCommand()` in [src/registry.ts:14-50]().
Sources: [src/registry.ts:14-50]()

### Strategy
The authentication approach used by an adapter. OpenCLI categorizes authentication requirements to drive capability routing and browser session requirements.
*   **Definitions**: `enum Strategy` (PUBLIC, COOKIE, HEADER/INTERCEPT, UI, LOCAL) [src/registry.ts:7-13]().
Sources: [src/registry.ts:7-13]()

### Access (read/write)
A security and execution attribute assigned to every command, declaring whether it mutates state (`write`) or purely reads data (`read`).
*   **Implementation**: Defined in `CliCommand` [src/registry.ts:35](), used by daemon write lease arbiters.
Sources: [src/registry.ts:35](), [src/browser/daemon-client.ts:46-50]()

### Pipeline
A sequence of declarative operations (steps) executed by the execution engine.
*   **Implementation**: Executed via `executePipeline()` in [src/execution.ts:144]().
*   **Step Registry**: Modular step definitions in `src/pipeline/steps/`.
Sources: [src/execution.ts:144]()

### Template Expression
Dynamic string interpolation using `${{ ... }}` syntax within YAML and pipeline adapters for data binding, path resolution, and argument evaluation.
Sources: [src/execution.ts:1-20]()

### BrowserBridge
The client-side abstraction used by the CLI to interface with the browser runtime.
*   **Implementation**: Implemented across `src/browser/page.ts` [src/browser/page.ts:43-58]() and `src/browser/cdp.ts` [src/browser/cdp.ts:52-104]().
Sources: [src/browser/page.ts:43-58](), [src/browser/cdp.ts:52-104]()

### Daemon
A background local HTTP/WebSocket proxy process running on port `19825` that coordinates between CLI runs and the Chrome Extension bridge.
*   **Implementation**: `src/daemon.ts` [src/daemon.ts:1-20]().
Sources: [src/daemon.ts:1-20]()

### Browser Bridge Extension
A Manifest V3 Chrome Extension that receives commands from the daemon via WebSocket and executes them against Chrome tabs using `chrome.tabs`, `chrome.cookies`, and `chrome.debugger` (CDP).
*   **Implementation**: `extension/src/background.ts` [extension/src/background.ts:1-16]().
Sources: [extension/src/background.ts:1-16]()

### CDP (Chrome DevTools Protocol)
The low-level protocol used to inspect and control Chromium browser instances.
*   **Extension Bridge CDP**: `extension/src/cdp.ts` [extension/src/cdp.ts:82-108]().
*   **Direct CDP Bridge**: `src/browser/cdp.ts` [src/browser/cdp.ts:52-104]().
Sources: [extension/src/cdp.ts:82-108](), [src/browser/cdp.ts:52-104]()

---

## Session and State Management

### Context ID / Profile
An isolation key (`contextId`) that partitions browser sessions, cookies, and storage to separate concurrent user profiles.
*   **Implementation**: Resolved via profile helpers in [src/browser/profile.ts:1-40]() and extension storage [extension/src/background.ts:38-59]().
Sources: [src/browser/profile.ts:1-40](), [extension/src/background.ts:38-59]()

### Session
A logical session name used to group browser tabs and automation state across CLI invocations.
Sources: [src/browser/page.ts:46-55]()

### Tab Lease
A mechanism where the browser extension leases a specific tab to a CLI session, ensuring other commands do not interfere with it.
Sources: [extension/src/background.test.ts:26-30]()

### Owned Tab
A tab explicitly created and owned by OpenCLI automation, subject to automated cleanup policies.
Sources: [src/main.ts:1-20]()

### Automation Window
A dedicated Chrome browser window managed by the extension for OpenCLI operations, separate from the user's primary browsing windows.
Sources: [extension/src/background.ts:179-195]()

### siteSession (ephemeral/persistent)
The persistence mode for site-bound sessions. `ephemeral` sessions are torn down after command completion, while `persistent` sessions retain cookies and local storage across CLI runs.
*   **Implementation**: `Page` constructor options [src/browser/page.ts:52]() and daemon session leases.
Sources: [src/browser/page.ts:52]()

### Site Slots
A concurrency scheduling mechanism that pools access to sites with strict rate limits or single-session requirements.
*   **Implementation**: `src/site-slots.ts` [src/site-slots.ts:1-45]().
Sources: [src/site-slots.ts:1-45]()

### Session Write Lease
An exclusive lease granted to a running `write` command to prevent concurrent mutations from colliding on the same site session.
*   **Implementation**: `DaemonRunContext` and lease arbitration in [src/browser/daemon-client.ts:46-66]().
Sources: [src/browser/daemon-client.ts:46-66]()

### Command Result Unknown
An error state indicating that a command execution result could not be definitively verified (e.g., due to connection drop mid-mutation), preventing unsafe automatic retries.
*   **Implementation**: `UNKNOWN_OUTCOME_CODES` in [src/browser/daemon-client.ts:168-169]().
Sources: [src/browser/daemon-client.ts:168-169]()

---

## Discovery and Build Artifacts

### Manifest / Fast Path
An optimization where OpenCLI loads pre-compiled command metadata from `cli-manifest.json` at startup, bypassing full recursive filesystem scans.
*   **Compiler**: `src/build-manifest.ts` [src/build-manifest.ts:1-10]().
*   **Loader**: `loadFromManifest()` in [src/discovery.ts:122-161]().
Sources: [src/build-manifest.ts:1-10](), [src/discovery.ts:122-161]()

### Discovery
The subsystem responsible for scanning built-in directories, user override folders (`~/.opencli/clis/`), and plugins to register available commands.
*   **Implementation**: `discoverClis()` in [src/discovery.ts:100-116]().
Sources: [src/discovery.ts:100-116]()

### Adapter Shadow / Eject
Mechanisms for overriding built-in adapters with custom user definitions or extracting built-in adapters into `~/.opencli/clis/`.
Sources: [src/discovery.ts:92-94]()

---

## Browser Automation Primitives

### IPage
The core TypeScript interface providing type-safe browser automation operations (navigation, script evaluation, element interaction).
*   **Interface**: `IPage` [src/types.ts:72-143]().
Sources: [src/types.ts:72-143]()

### BasePage
A base abstract class providing common state handling (`_lastUrl`) for browser implementations.
*   **Class**: `BasePage` [src/browser/base-page.ts:1-25]().
Sources: [src/browser/base-page.ts:1-25]()

### BrowserRef
A reference identifier assigned to interactive elements in the DOM snapshot tree, used by actions like `click` and `fillText`.
Sources: [src/types.ts:88-105]()

### AX Tree & DOM Snapshot
Structured representations of the browser page's element hierarchy used by AI agents and command handlers to inspect page state.
*   **Options**: `SnapshotOptions` [src/types.ts:18-27]().
Sources: [src/types.ts:18-27]()

### Stale-Ref Recovery
The mechanism by which the browser bridge detects when a cached target element or page identity has become invalid (e.g., due to DOM re-rendering or tab closure) and re-resolves it.
*   **Implementation**: `isStalePageIdentityError()` in [src/browser/page.ts:35-38]().
Sources: [src/browser/page.ts:35-38]()

### Intercept & Tap
*   **Intercept**: Capturing network requests and responses via CDP or extension listeners.
*   **Tap**: Extracting data directly from global JavaScript state variables in the page context (e.g., `window.__INITIAL_STATE__`).
Sources: [src/types.ts:121-122]()

---

## Error Handling and Observation

### Error Envelope
A standardized JSON structure wrapping command output and error details (`{ok: true, data} / {ok: false, error}`).
Sources: [src/command-output.ts:1-20]()

### Exit Codes
System exit codes returned by the CLI process mapped to specific failure domains.
*   **Implementation**: `EXIT_CODES` in [src/errors.ts:1-35]().
Sources: [src/errors.ts:1-35]()

### Observation Stream & Trace Receipt
Continuous streams of events (network, console, actions) captured during execution, summarized into a trace receipt when errors occur or tracing is enabled.
*   **Implementation**: `src/observation/` subsystem.
Sources: [src/observation/index.ts:1-7]()

---

## Plugins, Extensibility, and Advanced Engines

### Skill
Installable agent capabilities or workflows that guide LLMs in using OpenCLI primitives.
Sources: [README.md:1-20]()

### Plugin & Monorepo Plugin
External packages that register custom commands or adapters into OpenCLI. Monorepo plugins contain multiple adapters under a single repository structure.
*   **Implementation**: `src/plugin.ts` [src/plugin.ts:1-68]().
Sources: [src/plugin.ts:1-68]()

### LockEntry
A record within `plugins.lock.json` capturing the exact source, commit hash, and installation metadata for a plugin.
Sources: [src/plugin.ts:50-60]()

### AutoResearch
An autonomous self-improvement engine that runs evaluation tasks to iteratively optimize adapter reliability and success rates.
Sources: [src/main.ts:1-20]()

### Convention Audit
A repository tooling check that enforces internal coding standards, error lint baselines, and documentation coverage across adapters.
Sources: [src/main.ts:113]()

### Stealth & Human Delay
Anti-detection measures that inject evasion scripts (e.g., modifying `navigator.webdriver`) and add randomized delays to mimic human interaction patterns.
*   **Implementation**: `generateStealthJs()` in [src/browser/base-page.ts:1-15]() and [src/browser/stealth.ts:1-20]().
Sources: [src/browser/base-page.ts:1-15](), [src/browser/stealth.ts:1-20]()

---

## Architectural Mapping Diagrams

### Command Execution Context Map
The following diagram maps user CLI invocation to internal registry resolution, execution pipelines, and browser communication layers.

**Code Entity Mapping: Command Execution**

```mermaid
graph TD
    User["User Input"] --> Main["src/main.ts"]
    Main --> Discovery["Discovery src/discovery.ts"]
    Discovery --> Registry["Registry src/registry.ts"]
    Registry --> Execution["Execution src/execution.ts"]
    
    subgraph "Execution_Domain"
        Execution --> Pipeline["Pipeline Engine src/pipeline/"]
        Execution --> Page["IPage / Page src/browser/page.ts"]
    end
    
    Page --> DaemonClient["DaemonClient src/browser/daemon-client.ts"]
    DaemonClient --> Daemon["Daemon src/daemon.ts"]
    Daemon --> Extension["Extension background.ts"]
    Extension --> CDP["CDP extension/src/cdp.ts"]
```
Sources: [src/main.ts:1-120](), [src/discovery.ts:100-116](), [src/registry.ts:14-50](), [src/execution.ts:100-150](), [src/browser/page.ts:43-58](), [src/browser/daemon-client.ts:1-30](), [src/daemon.ts:1-20](), [extension/src/background.ts:1-16]()

### Browser Bridge Entity Map
The following diagram illustrates the concrete classes and protocols used during browser command execution.

**Code Entity Mapping: Browser Bridge Transport**

```mermaid
sequenceDiagram
    participant CLI as "CLI execution.ts"
    participant Page as "Page src/browser/page.ts"
    participant DC as "daemon-client.ts"
    participant Daemon as "daemon.ts"
    participant Ext as "background.ts"
    participant CDP as "extension/src/cdp.ts"

    CLI->>Page: evaluate(js)
    Page->>DC: sendCommand('exec', {code})
    DC->>Daemon: HTTP POST /command
    Daemon->>Ext: WebSocket.send(command)
    Ext->>CDP: sendDebuggerCommand('Runtime.evaluate')
    CDP-->>Ext: result
    Ext-->>Daemon: WebSocket message
    Daemon-->>DC: HTTP Response
    DC-->>Page: data
    Page-->>CLI: return result
```
Sources: [src/execution.ts:100-150](), [src/browser/page.ts:120-150](), [src/browser/daemon-client.ts:70-110](), [src/daemon.ts:1-50](), [extension/src/background.ts:1-50](), [extension/src/cdp.ts:80-110]()