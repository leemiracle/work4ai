<!-- source: DeepWiki mcp.deepwiki.com · repo anywhere-labs/dsh-desktop · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [docs/architecture.md](docs/architecture.md)
- [dsh-plugin-desktop/README.i18n.yaml](dsh-plugin-desktop/README.i18n.yaml)
- [dsh-plugin-desktop/README.md](dsh-plugin-desktop/README.md)
- [dsh-plugin-desktop/README.zh.md](dsh-plugin-desktop/README.zh.md)
- [dsh-plugin-desktop/src/main.ts](dsh-plugin-desktop/src/main.ts)
- [dsh-plugin-desktop/src/profile.ts](dsh-plugin-desktop/src/profile.ts)
- [dsh-plugin-desktop/tests/profile.spec.ts](dsh-plugin-desktop/tests/profile.spec.ts)
- [package.json](package.json)

</details>



DSH Desktop is architected as a thin Electron host that wraps a standard **DeepSeek Harness (DSH) Host** instance. It follows a **Host-Client model** where the Electron main process manages the lifecycle of a Cordis-based plugin container, which in turn serves a sandboxed web renderer via a secure loopback carrier.

## Host-Client & Generation Model

The system operates on the concept of a **Generation**. A generation represents a single, complete lifecycle of the Cordis plugin tree and its associated native resources (windows, tray, and subprocesses). 

*   **Upstream Host**: Provides core DSH services (agents, models, tools, and the standard web server).
*   **Desktop Host**: Extends the upstream host with native capabilities like window management, profile switching, and system tray integration.
*   **Web Client**: The UI layer, which remains a sandboxed web environment. It communicates with the Host exclusively via HTTP/WebSocket over `127.0.0.1`.

Any change in profile or presentation mode triggers a disposal of the current generation and the creation of a new one. Service references and window handles are never cached across generations [docs/architecture.md:31-31]().

### Bridge: Natural Language to Code Entity Space

The following diagram maps high-level architectural concepts to their specific implementations in the codebase.

**Architecture Mapping**
```mermaid
flowchart TD
    subgraph "Native Process (Electron Main)"
        [ElectronDesktopRuntime] --> |"manages"| [DesktopStartupGeneration]
        [DesktopStartupGeneration] --> |"boots"| [Cordis_Context]
        [Cordis_Context] --> |"registers"| [DesktopProfileService]
        [Cordis_Context] --> |"registers"| [DesktopPnpmService]
    end

    subgraph "Web Renderer (Sandboxed)"
        [DSH_Web_App] --> |"HTTP/WS"| [Loopback_Carrier]
    end

    [Loopback_Carrier] -.-> |"127.0.0.1"| [Cordis_Context]
    [ElectronShellGeneration] --> |"owns"| [BrowserWindow]
    [DesktopStartupGeneration] --> |"creates"| [ElectronShellGeneration]

    style [ElectronDesktopRuntime] stroke-dasharray: 5 5
    style [Cordis_Context] stroke-dasharray: 5 5
```
**Sources:** [docs/architecture.md:7-19](), [dsh-plugin-desktop/src/main.ts:82-83](), [dsh-plugin-desktop/src/electron-runtime.ts:22-22]()

---

## Core Frameworks & Patterns

### Cordis Plugin Framework
DSH Desktop leverages the **Cordis** framework for its internal service architecture. Desktop-specific features are implemented as Cordis plugins (rows) that register services like `ctx.desktopProfiles` and `ctx.desktopPnpm` [dsh-plugin-desktop/README.md:19-19](), [dsh-plugin-desktop/README.md:29-29]().

### Loopback Web Carrier
The desktop environment does not use Electron IPC for its primary UI. Instead, it binds a web server to an ephemeral port on `127.0.0.1` [dsh-plugin-desktop/README.md:11-11](). The Electron `BrowserWindow` then loads this local URL, ensuring that the renderer remains sandboxed and decoupled from native Electron APIs.

### Generation Lifecycle
The `DesktopStartupGeneration` class manages the transition from a raw profile to a running application. This includes:
1.  **Environment Recovery**: Restoring `PATH` and shell variables on macOS/Linux [dsh-plugin-desktop/README.md:23-23]().
2.  **Profile Materialization**: Reconciling pnpm workspaces and resolving dependencies [dsh-plugin-desktop/src/profile-materializer.ts:90-90]().
3.  **Shell Boot**: Initializing the `ElectronShellGeneration` which owns the native window and tray [docs/architecture.md:44-47]().

---

## Subsystem Overviews

### Startup & Boot Sequence
The boot process is a multi-stage sequence that handles single-instance locking, profile resolution, and health monitoring. If a startup fails, the system routes the user to a dedicated recovery interface.
*   **For details, see [Startup Lifecycle & Boot Sequence](#2.1).**

### Native Shell & Platform Adapters
Native UI elements (windows, tray, menus) are managed through a platform strategy pattern. This allows the application to support platform-specific features like Windows Mica/Acrylic materials or macOS "traffic light" positioning while maintaining a unified lifecycle.
*   **For details, see [Native Shell Generation & Platform Adapters](#2.2).**

### Profile Management
Profiles are isolated DSH environments. The desktop launcher manages a special `desktop` profile layer that is injected into the DSH bundle list at runtime without permanently altering the user's configuration files.
*   **For details, see [Profile Management](#2.3).**

### Loopback Carrier & Webserver
The loopback carrier provides the network bridge between the host and renderer. It includes desktop-specific routes for reporting renderer health and handling native file system pickers.
*   **For details, see [Loopback Web Carrier & Webserver](#2.4).**

---

## Component Interaction

The following diagram illustrates the sequence of events during a successful generation startup.

**Startup Generation Sequence**
```mermaid
sequenceDiagram
    participant E as Electron Main
    participant G as DesktopStartupGeneration
    participant P as ProfileManager
    participant H as Cordis Host
    participant R as Web Renderer

    E->>G: beginDesktopRun()
    G->>P: prepareDesktopProfile()
    P-->>G: Materialized Profile Path
    G->>H: ctx.start() (Loader Entries)
    H->>H: Register desktopProfiles & desktopPnpm
    H->>E: Create BrowserWindow (ElectronShellGeneration)
    E->>R: Load http://127.0.0.1:[port]
    R->>H: renderer-boot-report (success)
    H->>G: commitHealth()
    G->>E: Create Tray / Set Last-Known-Good
```
**Sources:** [dsh-plugin-desktop/src/main.ts:31-31](), [dsh-plugin-desktop/src/main.ts:82-83](), [dsh-plugin-desktop/README.md:17-17](), [docs/architecture.md:21-29]()

---

