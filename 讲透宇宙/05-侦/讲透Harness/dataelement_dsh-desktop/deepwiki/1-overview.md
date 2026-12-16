<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/dsh-desktop · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/images/wechat-group-20260815.png](docs/images/wechat-group-20260815.png)
- [package.json](package.json)
- [src/main/index.ts](src/main/index.ts)

</details>



DSH Desktop is a local-first, cross-platform desktop shell for **DeepSeek Harness (DSH)**. It packages the DSH web experience into a production-ready application for macOS and Windows, handling the complexities of process management, local port orchestration, and persistent storage [README.md:3-9](), [README.md:25-26]().

The project aims to provide a seamless desktop experience that extends beyond the official DeepSeek models to support third-party providers, while ensuring user data like profiles, plugins, and sessions remain persistent across application updates [README.md:23-25](), [README.md:52-53]().

### Host-Guest Architecture

DSH Desktop operates on a **Host-Guest model**. The Electron Main process acts as the **Host**, managing the application lifecycle and security. The DeepSeek Harness instance runs as a **Guest** within a dedicated child process [README.md:115-133]().

#### High-Level System Map

This diagram illustrates how the Electron Main process coordinates the internal Harness runtime and the user-facing renderer.

```mermaid
graph TD
    subgraph "Host (Electron Main Process)"
        Main["src/main/index.ts"]
        Runtime["HarnessRuntime class"]
        Update["UpdateManager"]
        Bridge["LanMobileBridge"]
    end

    subgraph "Guest (Child Process)"
        Harness["harness-node-entry.mjs"]
        DSH["@deepseek-ai/dsh"]
    end

    subgraph "Renderer (BrowserWindow)"
        UI["DeepSeek Harness Web UI"]
        Preload["src/preload/index.cjs"]
    end

    Main -->|"spawns"| Runtime
    Runtime -->|"executes"| Harness
    Harness -->|"runs"| DSH
    Main -->|"manages"| UI
    UI <-->|"IPC Bridge"| Preload
    Preload <-->|"IPC"| Main
    Update -->|"notifies"| Preload
    Bridge -->|"serves mobile UI"| UI
```
**Sources:** [src/main/index.ts:15-31](), [src/main/index.ts:123-127](), [README.md:118-124]()

### Key Subsystems

The codebase is organized into several functional domains that handle the transition from a CLI-based harness to a desktop product:

| Subsystem | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Runtime Management** | Spawning the Harness process, health checks, and lifecycle coordination. | `HarnessRuntime`, `harnessNodeEntryPath` |
| **State & Storage** | Managing the `launch-root` directory and persisting user data. | `ensureLaunchRoot`, `app.setPath('userData', ...)` |
| **Security** | Hardening the `BrowserWindow` and restricting navigation. | `secureWindow`, `shouldLoadHarnessUrl`, `contextIsolation` |
| **Mobile Integration** | Bridging the desktop agent to mobile devices via LAN. | `LanMobileBridge`, `renderMobilePage` |
| **Auto-Update** | Handling background updates and UI notifications. | `UpdateManager`, `updates:status` |
| **UI Customization** | Applying branding and feature patches to upstream DSH. | `patch-package`, `install-brand-assets.mjs` |

**Sources:** [src/main/index.ts:15-26](), [src/main/index.ts:51-64](), [src/main/index.ts:172-179](), [package.json:26]()

### Data and Process Layout

The application ensures that user data is decoupled from the installation directory, facilitating safe updates.

```mermaid
graph LR
    subgraph "Electron UserData Directory"
        LR["launch-root/"]
        LOG["logs/harness.log"]
        subgraph "harness/"
            PROF["profiles/"]
            SESS["sessions/"]
            PLUG["plugins/"]
        end
    end

    subgraph "Process Space"
        HOST["DSH Desktop (Main)"]
        GUEST["Harness (Node Child)"]
    end

    HOST -->|"writes logs to"| LOG
    GUEST -->|"persists data in"| harness/
    HOST -->|"manages"| LR
```
**Sources:** [README.md:126-133](), [src/main/index.ts:63-64]()

### Wiki Navigation

This wiki is structured to guide you from high-level concepts to specific implementation details:

*   **[Getting Started](#1.1)**: Setup your environment, understand `npm` scripts, and the `postinstall` pipeline that applies UI patches [package.json:25-41]().
*   **[Architecture Overview](#1.2)**: A deeper look at the Host-Guest model and how the processes communicate.
*   **Electron Main Process (Section 2)**: Details on the `HarnessRuntime` [src/main/runtime/harness-runtime.ts](), security policies [src/main/security.ts](), and the auto-update system.
*   **Preload & Renderer (Section 3)**: How the `contextBridge` exposes secure APIs to the web frontend.
*   **LAN Mobile Integration (Section 4)**: The architecture of the `LanMobileBridge` and the server-side rendered mobile pages.
*   **Customization & Build (Sections 5 & 6)**: Information on the `patch-package` workflow and the CI/CD pipeline for multi-platform releases.

**Sources:** [README.md:137-146](), [package.json:78-157]()

---

