<!-- source: DeepWiki mcp.deepwiki.com · repo liguobao/ds-harness-remote · page 6 Desktop/Web Client Plugin (client mode) · fetched 2026-11-13 -->

# Desktop/Web Client Plugin (client mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugin/dist/client.github.js](packages/plugin/dist/client.github.js)
- [packages/plugin/src/client-runtime.ts](packages/plugin/src/client-runtime.ts)
- [packages/plugin/src/client.ts](packages/plugin/src/client.ts)
- [packages/plugin/tests/client-runtime.test.ts](packages/plugin/tests/client-runtime.test.ts)

</details>



This page provides an architectural overview of the browser-side client plugin mode within `ds-harness-remote`. The client plugin injects into the DeepSeek Harness web interface via dynamic module loading, offering UI slot injection, remote session management, mode switching, and secure control routing back to remote host servers.

For comprehensive details on specific subsystems, refer to the child pages:
- [ClientModeRuntime](#6.1) — Mode switching, host authorization, remote/codex/ACP workspace opening, status feed, and control routing.
- [Client UI Shell, Settings and Workspaces](#6.2) — Shell components, presentation helpers, settings configuration, and locale catalogs in `packages/plugin/src/client/`.
- [Client Core Library](#6.3) — The `@dsh-remote/client-core` package providing remote gateway logic, ACP clients, Codex clients, and harness alpha clients.

---

## High-Level Architecture and Component Interaction

The client plugin initializes inside the browser environment by registering with the host application's module loader (`__ModuleLoader__`). It overrides standard fetch behaviors to handle plugin route catalogs and injects custom UI widgets, headers, workspace selectors, and progress views into host slots.

```mermaid
graph TD
    ClientEntry["packages/plugin/src/client.ts"] -->|injects slots & headers| HostUI["DeepSeek Harness UI"]
    ClientEntry -->|instantiates| Runtime["ClientModeRuntime\npackages/plugin/src/client-runtime.ts"]
    Runtime -->|manages control & stream| Control["ClientControl / ClientConnection"]
    Runtime -->|uses core gateway| CoreClient["@dsh-remote/client-core"]
    
    subgraph "Natural Language Space: Browser Client Integration"
        HostUI -->|"UI Slot Injection"| Action["RemoteModeAction / RemoteWorkspaceAction"]
        Runtime -->|"State & Routing"| Remote["Remote Host Connection"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for the browser client plugin.*

Sources: `[packages/plugin/src/client.ts:1-155]()`, `[packages/plugin/src/client-runtime.ts:56-131]()`

---

## 6.1 ClientModeRuntime

The `ClientModeRuntime` class [packages/plugin/src/client-runtime.ts:56]() serves as the central orchestrator for client-side operations. It handles state transitions between local and remote modes, manages host authorization credentials, coordinates peer-to-peer or relay connections via `ClientConnection`, and handles control RPC dispatch through `ClientControl`.

For detailed information regarding mode switching flows, host registration, workspace discovery (including Codex and ACP virtual workspaces), and status feeds, see [ClientModeRuntime](#6.1).

Sources: `[packages/plugin/src/client-runtime.ts:56-125]()`

---

## 6.2 Client UI Shell, Settings and Workspaces

Located under `packages/plugin/src/client/`, the client UI layer provides React components, style installers, portals, header actions, and settings panels. It integrates deeply with the host's plugin architecture by consuming localization catalogs (`en`, `zh`) and rendering custom workspace pickers and progress indicators.

```mermaid
graph TD
    ClientTS["packages/plugin/src/client.ts"] --> Portal["portal.ts"]
    ClientTS --> Header["header.ts"]
    ClientTS --> Settings["settings.ts"]
    ClientTS --> Shell["shell.ts"]
    ClientTS --> Workspaces["workspaces.ts"]
    
    subgraph "UI Subsystem Components"
        Portal -->|renders body portal| HostDOM["DOM Root"]
        Header -->|session actions| Action["RemoteSessionHeaderAction"]
        Settings -->|plugin options| Options["RemotePluginOptions"]
        Shell -->|styles & notices| Style["installStyle"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: Component layout of the client UI shell and presentation helpers.*

For detailed documentation on UI layout rendering, settings configuration, workspace state management, and localization catalogs, see [Client UI Shell, Settings and Workspaces](#6.2).

Sources: `[packages/plugin/src/client.ts:1-39]()`

---

## 6.3 Client Core Library

The `@dsh-remote/client-core` package supplies shared client primitives utilized across all client implementations (browser extension, desktop client, and mobile application). It encapsulates the remote gateway protocol, ACP client bindings, Codex app-server clients, and harness alpha clients.

For deep dives into the underlying gateway protocols, client state machines, and transport interaction abstractions, see [Client Core Library](#6.3).

Sources: `[packages/plugin/src/client-runtime.ts:2-4]()`

---

