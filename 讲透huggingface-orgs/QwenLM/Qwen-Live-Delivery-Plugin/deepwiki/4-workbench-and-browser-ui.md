<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Live-Delivery-Plugin · page 4 Workbench and Browser UI · fetched 2026-11-18 -->

# Workbench and Browser UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/workbench.png](docs/assets/workbench.png)
- [live-delivery/src/workbench.ts](live-delivery/src/workbench.ts)

</details>



The Workbench and Browser UI module provides a local HTTP control plane and browser-based graphical user interface for managing long-horizon Codex delivery tasks, monitoring live execution states, inspecting task artifacts, and configuring execution environments. It acts as the central orchestration hub outside the direct agent CLI loop [live-delivery/src/workbench.ts:1-50]().

For details on individual child components, refer to the respective child pages:
- [Workbench Host and HTTP Layer](#4.1)
- [Task Process Management](#4.2)
- [Frontend Assets (ui/)](#4.3)

---

## 4.1 Workbench Host and HTTP Layer

The workbench HTTP layer initializes a standalone server that manages incoming client connections, parses CLI options (such as workspace roots, ports, bind hosts, and sandbox modes), and enforces access control tokens [live-delivery/src/workbench.ts:9-46](). It validates incoming parameters to ensure loopback or explicit `0.0.0.0` binding policies before launching [live-delivery/src/workbench.ts:27-30]().

For deep technical details on route handlers, request body parsing, access token verification, and host binding policies, see [Workbench Host and HTTP Layer](#4.1).

```mermaid
graph TD
    CLI["CLI Arguments live-delivery/src/workbench.ts:9-20"] --> Parse["parseArgs live-delivery/src/workbench.ts:9"]
    Parse --> Validate["Validation live-delivery/src/workbench.ts:21-30"]
    Validate --> HostInit["WorkbenchHost live-delivery/src/workbench.ts:31-39"]
    HostInit --> Listen["server.listen live-delivery/src/workbench.ts:40-46"]

    style CLI fill:none,stroke:#000,stroke-width:2px
    style Parse fill:none,stroke:#000,stroke-width:2px
    style Validate fill:none,stroke:#000,stroke-width:2px
    style HostInit fill:none,stroke:#000,stroke-width:2px
    style Listen fill:none,stroke:#000,stroke-width:2px
```
*Figure 4.1: Workbench Initialization and CLI Parameter Mapping*

Sources: `[live-delivery/src/workbench.ts:9-46]()`

---

## 4.2 Task Process Management

Task process management handles the lifecycle of native Codex processes spawned directly from the control plane. It supports configurable isolation boundaries, such as `workspace-write` and `danger-full-access` sandbox options [live-delivery/src/workbench.ts:18-38](), and coordinates process supervision, stdout/stderr streams, and native RPC communication.

For complete coverage of process spawning, sandbox configurations, native RPC protocols, and process supervision, see [Task Process Management](#4.2).

```mermaid
graph TD
    UserReq["Browser Request"] --> Workbench["WorkbenchHost HTTP API"]
    Workbench --> Spawn["Task Process Manager"]
    Spawn --> CodexBin["Native Codex Binary live-delivery/src/workbench.ts:36"]
    CodexBin --> Sandbox["Sandbox Policy live-delivery/src/workbench.ts:18"]

    style UserReq fill:none,stroke:#000,stroke-width:2px
    style Workbench fill:none,stroke:#000,stroke-width:2px
    style Spawn fill:none,stroke:#000,stroke-width:2px
    style CodexBin fill:none,stroke:#000,stroke-width:2px
    style Sandbox fill:none,stroke:#000,stroke-width:2px
```
*Figure 4.2: Component Interaction for Task Spawning and Supervision*

Sources: `[live-delivery/src/workbench.ts:18-38]()`

---

## 4.3 Frontend Assets (ui/)

The frontend browser UI presents an interactive operator console built using embedded assets, modular scripts (`ui/app.js`), stylesheets (`styles.css`), and localization dictionaries (`locales.js`). It communicates with the workbench host to render live session telemetry, budget consumption graphs, and review artifact previews.

For details on the frontend architecture, static asset bundling, and localization logic, see [Frontend Assets (ui/)](#4.3).

Sources: `[live-delivery/src/workbench.ts:1-50]()`

---

