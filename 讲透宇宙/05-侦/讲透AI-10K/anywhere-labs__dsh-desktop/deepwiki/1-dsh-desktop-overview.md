<!-- source: DeepWiki mcp.deepwiki.com · repo anywhere-labs/dsh-desktop · page 1 DSH Desktop Overview · fetched 2026-11-19 -->

# DSH Desktop Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.i18n.yaml](.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.md](.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.md)
- [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.zh.md](.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.zh.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [LICENSE](LICENSE)
- [README.en.md](README.en.md)
- [README.i18n.yaml](README.i18n.yaml)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/community-qq-group.jpg](assets/community-qq-group.jpg)
- [assets/community-wechat-group.png](assets/community-wechat-group.png)
- [docs/README.en.md](docs/README.en.md)
- [docs/README.md](docs/README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/faq.en.md](docs/faq.en.md)
- [docs/faq.md](docs/faq.md)
- [docs/why-desktop.en.md](docs/why-desktop.en.md)
- [docs/why-desktop.md](docs/why-desktop.md)
- [dsh-plugin-desktop/LICENSE](dsh-plugin-desktop/LICENSE)
- [package.json](package.json)
- [upstream.json](upstream.json)

</details>



DSH Desktop is an open-source desktop client for Windows and macOS built on [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) (DSH). It integrates the upstream local Web UI, Host services, and plugin system into a native shell, providing a one-click installation experience that includes all necessary runtimes (Node.js, pnpm, and DSH core) [README.en.md:28-29](), [docs/faq.en.md:19-21]().

The project follows a "Desktop as a Plugin" philosophy: the desktop shell—including windows, tray, and profile management—is implemented as a DSH plugin that composes with the unmodified upstream core [README.md:6-7](), [README.en.md:118-119]().

## Architecture Philosophy

DSH Desktop operates as a thin Electron host. It manages a local DSH Host process that communicates with a sandboxed Web renderer via a loopback HTTP/WebSocket carrier [docs/architecture.md:5-6]().

### High-Level System Flow
The following diagram illustrates the relationship between the native Electron shell, the Cordis-based Host, and the Web UI.

DSH Desktop Architecture
```mermaid
graph TD
    subgraph "Native Space (Electron)"
        A["Electron Main Process"] -- "manages" --> B["ElectronShellGeneration"]
        B -- "renders" --> C["BrowserWindow (Sandboxed)"]
        A -- "starts" --> D["Profile Launcher"]
    end

    subgraph "Host Space (Cordis)"
        D -- "boots" --> E["Host Cordis Root"]
        E -- "loads" --> F["dsh-plugin-desktop"]
        E -- "loads" --> G["Upstream DSH Services"]
        E -- "loads" --> H["Third-party Plugins"]
    end

    subgraph "Communication"
        E -- "serves" --> I["Loopback Carrier (127.0.0.1)"]
        I -- "HTTP/WS" --> C
    end

    subgraph "Storage"
        D -- "reads" --> J["Desktop Profiles"]
    end
```
Sources: [docs/architecture.md:7-19](), [docs/architecture.md:33-38]()

### Key Architecture Principles
*   **Host-Client Model**: The Host (Node.js/Cordis) owns the logic, while the Client (Web) owns the presentation. They are bridged by a `Loopback Web Carrier` [docs/architecture.md:12-13]().
*   **Generation Lifecycle**: Any profile or mode switch disposes of the current `ElectronShellGeneration` and starts a new one. Resources like window handles or subprocesses are never cached across generations [docs/architecture.md:31-32](), [docs/architecture.md:46-47]().
*   **Security Invariant**: The renderer is sandboxed and only communicates with the local Host via `127.0.0.1`. No Electron APIs are exposed directly to the Web UI [docs/architecture.md:5-6]().

For details on the startup sequence and native adapters, see [Startup Lifecycle & Boot Sequence](#2.1).

---

## Monorepo & Repository Layout

The project is organized as a **Yarn 4 monorepo** containing three primary workspaces, while maintaining a strict boundary with the upstream DSH core via a Git submodule [AGENTS.md:20-25](), [package.json:11-15]().

### Repository Structure
| Component | Path | Description |
| :--- | :--- | :--- |
| **Upstream Submodule** | `deepseek-harness/` | Pinned official DSH checkout. Uses `pnpm`. Never edited directly [AGENTS.md:20-25](). |
| **Desktop Plugin** | `dsh-plugin-desktop/` | The core Electron wrapper, native services, and desktop UI [AGENTS.md:21-21](). |
| **Community Fabric** | `dsh-community-fabric/` | Documentation and RFCs for plugin interoperability [AGENTS.md:22-22](). |
| **Community Market** | `dsh-community-market/` | Marketplace shell for plugin discovery and installation [AGENTS.md:23-23](). |

### Workspace & Upstream Mapping
The following diagram maps the monorepo workspaces to their runtime roles and identifies the boundary with the `deepseek-harness` submodule.

Monorepo Workspace Mapping
```mermaid
graph LR
    subgraph "anywhere-labs/dsh-desktop (Yarn 4)"
        DPD["dsh-plugin-desktop"]
        DCM["dsh-community-market"]
        DCF["dsh-community-fabric"]
        
        subgraph "Submodule Boundary"
            DSH["deepseek-harness (pnpm)"]
        end
    end

    DPD -- "provides" --> "Host Services (desktopProfiles, desktopPnpm)"
    DPD -- "wraps" --> DSH
    DCM -- "integrates with" --> DPD
    DCF -- "defines RFCs for" --> DSH
```
Sources: [AGENTS.md:20-25](), [package.json:11-15](), [docs/architecture.md:60-63]()

For details on the monorepo configuration and the layout enforcement scripts, see [Repository Layout & Workspace Structure](#1.2).

---

## Key Components

### 1. Profile & Runtime Management
The `desktopProfiles` service manages isolated user environments, each with its own plugin composition and settings. The `desktopPnpm` service provides a bundled, atomic way to manage these environments without requiring a system-wide Node.js installation [docs/architecture.md:51-55]().
*   **Public Services**: `desktopProfiles` and `desktopPnpm` [docs/architecture.md:56-57]().
*   **Recovery**: A dedicated `DesktopInstallRecoveryStore` (WAL-based) ensures startup reliability [Wiki TOC 6.3]().

For details on profile composition and the pnpm runtime, see [Profile Management](#2.3) and [Bundled pnpm Runtime & Desktop CLI](#3.5).

### 2. Native UI & Presentation Modes
DSH Desktop supports three presentation modes that determine how the native shell integrates with the DSH Web UI [docs/architecture.md:40-41]():
*   **Compatibility**: Standard Web UI with a 36px native overlay frame.
*   **Extended**: Custom Desktop layout and sidebar surfaces.
*   **Advanced**: Full native material integration (Mica/Acrylic) with compact captions.

For details on window modes and CSS injection, see [Client-Side UI & Presentation Modes](#3.1).

### 3. CI/CD & Release
The project uses GitHub Actions for cross-platform validation and packaging [ .github/workflows/ci.yml:1-154]().
*   **Windows**: NSIS installers and portable archives [ .github/workflows/ci.yml:118-122]().
*   **macOS**: Universal DMG (Intel + Apple Silicon) [ .github/workflows/ci.yml:151-154]().

For details on the build pipeline, see [CI/CD Pipeline & Release Process](#1.3).

---

## Next Steps
*   **Developers**: Read [Getting Started & User Guide](#1.1) to set up the local environment.
*   **Maintainers**: Review the [Core Architecture](#2) and [Repository Layout & Workspace Structure](#1.2) for deep technical details.
*   **Plugin Authors**: See the [Plugin Development Guide](#5) for public service contracts.

---

