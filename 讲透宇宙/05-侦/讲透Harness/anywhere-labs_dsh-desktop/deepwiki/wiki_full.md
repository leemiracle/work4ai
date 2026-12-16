# Page: DSH Desktop Overview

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

# Page: Getting Started & User Guide

# Getting Started & User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.i18n.yaml](README.i18n.yaml)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/community-qq-group.jpg](assets/community-qq-group.jpg)
- [assets/community-wechat-group.png](assets/community-wechat-group.png)
- [docs/README.en.md](docs/README.en.md)
- [docs/README.md](docs/README.md)
- [docs/architecture.en.md](docs/architecture.en.md)
- [docs/faq.en.md](docs/faq.en.md)
- [docs/faq.md](docs/faq.md)
- [docs/user-guide.en.md](docs/user-guide.en.md)
- [docs/user-guide.md](docs/user-guide.md)
- [docs/why-desktop.en.md](docs/why-desktop.en.md)
- [docs/why-desktop.md](docs/why-desktop.md)

</details>



This guide provides the technical and operational foundation for installing, configuring, and using **DSH Desktop**. It bridges the gap between the high-level product experience and the underlying code entities that manage the application lifecycle, profiles, and windowing system.

## Installation & First Launch

DSH Desktop is distributed as a standalone package for Windows (NSIS/Portable) and macOS (Universal DMG). It bundles a private runtime including Electron, Node.js, and pnpm, ensuring no external dependencies are required [docs/user-guide.md:3-5]().

### Data Flow: First Launch
When the application starts for the first time, it enters a multi-stage boot sequence managed by the `DesktopStartupGeneration`.

1.  **Environment Check**: The app verifies the bundled runtime and ASAR integrity [docs/architecture.en.md:59-60]().
2.  **Profile Preparation**: It prepares the default `desktop` profile by composing DSH bundles and patches [docs/user-guide.md:9-11]().
3.  **Host Initialization**: The `ElectronRuntime` starts the official DSH Host within the Electron main process [docs/architecture.en.md:5-6]().
4.  **Loopback Binding**: The Host binds to a random local port on `127.0.0.1` [docs/user-guide.md:25-27]().

**Sources:** [docs/user-guide.md:3-11](), [docs/architecture.en.md:5-60]()

---

## Profile Management

A **Profile** in DSH Desktop is a discrete composition of DSH bundles, dependencies, and configuration patches [docs/user-guide.md:10-11](). Profiles allow users to maintain isolated environments for different workflows or plugin sets.

### Technical Implementation
Profile operations are exposed via the `desktopProfiles` service [docs/architecture.en.md:51-52]().

| Code Entity | Description |
| :--- | :--- |
| `desktopProfiles.current` | Returns the active profile name and absolute directory path [docs/architecture.en.md:51-52](). |
| `desktopProfiles.list()` | Discovers available profiles without modifying them [docs/architecture.en.md:52-52](). |
| `desktopProfiles.select()` | Records a pending target and triggers an orderly restart [docs/architecture.en.md:52-52](). |

### Profile Switching Lifecycle
Switching a profile is not a hot-reload; it involves a full disposal of the current `ElectronShellGeneration` and a restart of the Host [docs/architecture.en.md:30-31]().

**Sources:** [docs/user-guide.md:9-15](), [docs/architecture.en.md:30-52]()

---

## Window Modes & Materials

DSH Desktop offers three distinct presentation modes that determine how the Desktop-specific UI interacts with the upstream DeepSeek Harness Web client.

### Presentation Mode Comparison

| Mode | Layout Strategy | Material Support |
| :--- | :--- | :--- |
| **Compatibility** | Renders an independent 36px `DesktopFrame` above the upstream layout [docs/user-guide.md:19-19](). | Basic transparency [docs/user-guide.md:23-23](). |
| **Extended** | Installs a Desktop-owned layout/sidebar; official occupants live inside an "inverted-L" frame [docs/user-guide.md:20-20](). | Acrylic / Mica [docs/user-guide.md:23-23](). |
| **Advanced** | Uses a dedicated root registration with compact captions (32px on Windows, 20px inset on macOS) [docs/user-guide.md:21-21](). | Full native materials [docs/user-guide.md:23-23](). |

### Code Mapping: Presentation Space
The following diagram maps user-facing window modes to the internal `ElectronShellGeneration` and `ElectronPlatformStrategy` entities.

**Diagram: Window Mode to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMode["User Window Mode Selection"]
    end

    subgraph "Code Entity Space"
        ESG["ElectronShellGeneration"]
        EPS["ElectronPlatformStrategy"]
        DOW["DesktopOwnedFrame"]
        
        UserMode -- "Configures" --> ESG
        ESG -- "Delegates to" --> EPS
        EPS -- "Applies Material" --> WinAdapter["Windows/macOS Adapter"]
        ESG -- "Mounts" --> DOW
    end

    ESG -- "release()" --> Cleanup["Idempotent Disposal"]
```
**Sources:** [docs/user-guide.md:17-24](), [docs/architecture.en.md:40-49]()

---

## Local Web Port Configuration

By default, DSH Desktop uses a random port (`dsh-desktop.port: 0`) to avoid collisions [docs/user-guide.md:27-27](). However, plugins relying on `localStorage` require a fixed origin to persist data across restarts.

### Configuration Example
To fix the port, edit the profile configuration:
```yaml
dsh-desktop:
  port: 43189
```
*Note: The service remains bound strictly to `127.0.0.1` for security [docs/user-guide.md:34-34]().*

**Sources:** [docs/user-guide.md:25-35]()

---

## Tray Usage & Native Shell

The system tray is the primary control point for the native shell. It is managed by `ElectronShellGeneration` and is only initialized after the Web surface reports a successful boot [docs/architecture.en.md:29-29]().

### Key Tray Actions
*   **Profile Menu**: Dynamically populated via `desktopProfiles.list()` [docs/user-guide.md:11-11]().
*   **Open DSH Terminal**: Launches a platform-specific terminal (Windows Terminal/PowerShell or macOS Terminal) with private shims for `dsh`, `node`, and `pnpm` [docs/user-guide.md:60-62]().
*   **Check for Updates**: Manually triggers a background check against `dshdesktop.cn` [docs/user-guide.md:67-68]().

### Native Shell Architecture
The `ElectronRuntime` coordinates the interaction between the Host and the native OS, using platform-specific adapters.

**Diagram: Native Shell Data Flow**
```mermaid
flowchart TD
    subgraph "Host Process"
        Host["DSH Host (Cordis)"]
        DPnpm["desktopPnpm Service"]
        DProf["desktopProfiles Service"]
    end

    subgraph "Native Shell (Electron)"
        ESG["ElectronShellGeneration"]
        Tray["System Tray"]
        Win["BrowserWindow"]
    end

    Host -- "Events" --> ESG
    ESG -- "Manages" --> Tray
    ESG -- "Owns" --> Win
    Tray -- "Triggers" --> DProf
    Win -- "Reports Boot" --> Host
```
**Sources:** [docs/user-guide.md:58-70](), [docs/architecture.en.md:44-49]()

---

## Troubleshooting & Recovery

DSH Desktop includes a dedicated **Recovery Mode** for handling startup failures or plugin conflicts.

### Diagnostic Tools
*   **Export Diagnostics**: Right-click the tray or run with `--export-diagnostics`. This creates a `diagnostics-*.zip` containing logs, `system-info.txt`, and Crashpad `.dmp` files [docs/user-guide.md:76-84]().
*   **Recovery Window**: A `shadcn`-backed native window providing four tabs: **Plugin Management**, **Rollback**, **Switch Profile**, and **Diagnostics** [docs/user-guide.md:74-74]().

**Sources:** [docs/user-guide.md:72-88]()

---

# Page: Repository Layout & Workspace Structure

# Repository Layout & Workspace Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-15-windows-local-nsis-installer.i18n.yaml](.agents/notes/implemented/architecture/2026-08-15-windows-local-nsis-installer.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-15-windows-local-nsis-installer.md](.agents/notes/implemented/architecture/2026-08-15-windows-local-nsis-installer.md)
- [.agents/notes/implemented/architecture/2026-08-15-windows-local-nsis-installer.zh.md](.agents/notes/implemented/architecture/2026-08-15-windows-local-nsis-installer.zh.md)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.zh.md](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.zh.md)
- [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.i18n.yaml](.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.md](.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.md)
- [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.zh.md](.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.zh.md)
- [.gitattributes](.gitattributes)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [docs/architecture.md](docs/architecture.md)
- [package.json](package.json)
- [scripts/bilingual-docs.mjs](scripts/bilingual-docs.mjs)
- [scripts/bilingual-docs.test.mjs](scripts/bilingual-docs.test.mjs)
- [scripts/market-dependency-direction.mjs](scripts/market-dependency-direction.mjs)
- [scripts/market-dependency-direction.test.mjs](scripts/market-dependency-direction.test.mjs)
- [scripts/verify-bilingual-docs.mjs](scripts/verify-bilingual-docs.mjs)
- [scripts/verify-layout.mjs](scripts/verify-layout.mjs)
- [scripts/verify-market-dependency-direction.mjs](scripts/verify-market-dependency-direction.mjs)
- [upstream.json](upstream.json)

</details>



DSH Desktop is organized as a Yarn 4 monorepo that maintains a strict separation between the desktop product code and the official DeepSeek Harness (DSH) upstream source. This structure ensures that the desktop application can evolve independently while preserving a verifiable, unmodified reference to the upstream repository.

## Monorepo Architecture

The repository uses a **dual-package-manager** strategy to isolate environments. The outer repository manages the desktop product using **Yarn 4**, while the upstream submodule retains its native **pnpm** environment to ensure build reproducibility for official components.

### Workspace Definitions
The root `package.json` defines three primary workspaces under the Yarn managed tree:
1.  **`dsh-plugin-desktop`**: The core product workspace. It contains the Electron bootstrap, Cordis Host/Client implementations, native shell adapters, and packaging configurations.
2.  **`dsh-community-fabric`**: A documentation-led workspace for community interoperability RFCs. It currently serves as a private scaffold and does not export loadable DSH bundles.
3.  **`dsh-community-market`**: A documentation-led workspace for the plugin marketplace shell. Like Fabric, it is currently restricted from declaring DSH entry points until the runtime implementation is finalized.

### Dependency Management & Pinning
Upstream DSH packages (e.g., `@deepseek-ai/dsh-app-boot`) are consumed via the npm registry rather than being linked directly from the submodule source. This ensures that the desktop build reflects the experience of end-users installing published packages. The versions are strictly pinned in the root `resolutions` block.

#### Workspace Relationship Diagram
```mermaid
graph TD
    subgraph "Yarn 4 Workspace (Root)"
        ROOT["Root package.json"]
        DPD["dsh-plugin-desktop"]
        DCF["dsh-community-fabric"]
        DCM["dsh-community-market"]
    end

    subgraph "Git Submodule"
        DSH_SUB["deepseek-harness (pnpm)"]
    end

    ROOT --> DPD
    ROOT --> DCF
    ROOT --> DCM
    ROOT -. "Upstream Reference" .-> DSH_SUB
    
    DPD -- "resolves @deepseek-ai/*" --> NPM["NPM Registry"]
    NPM -. "Matches commit in" .-> DSH_SUB
```
**Sources:** [package.json:11-37](), [AGENTS.md:20-25](), [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.md:11-20]()

---

## Upstream Pinning & Submodule

The official DeepSeek Harness source is tracked as a Git submodule in the `deepseek-harness/` directory. This checkout is treated as **read-only** content from the perspective of desktop feature branches.

### `upstream.json`
Metadata regarding the upstream state is stored in `upstream.json`. This file acts as the source of truth for layout verification.

| Field | Description |
| :--- | :--- |
| `repository` | The official DSH Git URL. |
| `commit` | The specific SHA-1 hash the submodule is pinned to. |
| `sourceVersion` | The version string found in the submodule's `package.json`. |
| `runtimePackageVersion` | The version family (e.g., `0.1.1-rc.2`) used for `@deepseek-ai/dsh-*` resolutions. |

**Sources:** [upstream.json:1-6](), [scripts/verify-layout.mjs:89-105]()

---

## Layout Enforcement (`verify-layout.mjs`)

To prevent architectural drift, the repository employs a verification script, `scripts/verify-layout.mjs`. This script is executed during CI and via the `yarn check:layout` command.

### Enforcement Rules
The script enforces the following invariants:
1.  **Package Manager Pinning**: The root must use `yarn@4.18.0`.
2.  **Submodule Consistency**: The `deepseek-harness` submodule must match the SHA and URL defined in `upstream.json`.
3.  **No Source Leaks**: Workspaces are forbidden from using `workspace:`, `link:`, or `portal:` protocols to point into the `deepseek-harness` directory, ensuring they only depend on published artifacts.
4.  **Version Alignment**: All `@deepseek-ai/dsh-*` dependencies in `dsh-plugin-desktop` must match the `runtimePackageVersion` in `upstream.json`.
5.  **Legacy Cleanup**: Prevents the accidental creation of `pnpm-lock.yaml` or `pnpm-workspace.yaml` within the Yarn-managed workspaces.

### Verification Data Flow
```mermaid
flowchart TD
    subgraph "verify-layout.mjs Logic"
        V_JSON["Read package.json & upstream.json"]
        V_GIT["git ls-files --stage deepseek-harness"]
        V_FS["Check for legacy pnpm files"]
    end

    V_JSON --> C1{"Match packageManager?"}
    V_GIT --> C2{"Match upstream.commit?"}
    V_JSON --> C3{"Check DSH dependency versions"}
    
    C1 -- "Fail" --> EXIT["Throw Error"]
    C2 -- "Fail" --> EXIT
    C3 -- "Fail" --> EXIT
    
    C1 & C2 & C3 -- "Pass" --> SUCCESS["Layout Verified"]
```
**Sources:** [scripts/verify-layout.mjs:21-39](), [scripts/verify-layout.mjs:78-87](), [scripts/verify-layout.mjs:89-110]()

---

## Build & CI Integration

The monorepo structure is reflected in the GitHub Actions CI pipeline. The pipeline uses a custom classifier to determine if a change requires a full product build or just documentation validation.

### Key Scripts
*   **`yarn check`**: Runs the complete headless gate, including layout verification, bilingual documentation checks, and workspace-specific tests.
*   **`yarn upstream:build`**: A portable-shell command that enters the `deepseek-harness` submodule and invokes the pinned `pnpm` version to build upstream components.
*   **`yarn build`**: Orchestrates the build of `dsh-community-market` followed by `dsh-plugin-desktop`.

### CI Workflow Architecture
```mermaid
sequenceDiagram
    participant PR as Pull Request
    participant C as changes (Classifier)
    participant G as check (Linux Gate)
    participant W as desktop-windows (NSIS/Portable)
    participant M as desktop-macos (Universal DMG)

    PR->>C: Trigger
    C->>C: node scripts/classify-ci-changes.mjs
    C-->>G: product=true
    par Product Build
        G->>G: yarn install --immutable
        G->>G: yarn check
    and Windows Smoke
        W->>W: dist:win / dist:win-portable
    and macOS Smoke
        M->>M: dist:mac-smoke
    end
```
**Sources:** [.github/workflows/ci.yml:23-55](), [.github/workflows/ci.yml:58-89](), [package.json:64-84](), [AGENTS.md:11-18]()

---

# Page: CI/CD Pipeline & Release Process

# CI/CD Pipeline & Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.en.md](CODE_OF_CONDUCT.en.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.en.md](CONTRIBUTING.en.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/architecture.md](docs/architecture.md)
- [dsh-plugin-desktop/scripts/package-mac.ts](dsh-plugin-desktop/scripts/package-mac.ts)
- [dsh-plugin-desktop/scripts/package-win.ts](dsh-plugin-desktop/scripts/package-win.ts)
- [dsh-plugin-desktop/scripts/release-mac.ts](dsh-plugin-desktop/scripts/release-mac.ts)
- [dsh-plugin-desktop/scripts/release-preflight.ts](dsh-plugin-desktop/scripts/release-preflight.ts)
- [dsh-plugin-desktop/scripts/verify-mac-release.ts](dsh-plugin-desktop/scripts/verify-mac-release.ts)
- [dsh-plugin-desktop/tests/mac-universal.spec.ts](dsh-plugin-desktop/tests/mac-universal.spec.ts)
- [dsh-plugin-desktop/tests/package-mac.spec.ts](dsh-plugin-desktop/tests/package-mac.spec.ts)
- [dsh-plugin-desktop/tests/package-win.spec.ts](dsh-plugin-desktop/tests/package-win.spec.ts)
- [dsh-plugin-desktop/tests/release-mac.spec.ts](dsh-plugin-desktop/tests/release-mac.spec.ts)
- [dsh-plugin-desktop/tests/release-preflight.spec.ts](dsh-plugin-desktop/tests/release-preflight.spec.ts)
- [dsh-plugin-desktop/tests/verify-mac-release.spec.ts](dsh-plugin-desktop/tests/verify-mac-release.spec.ts)
- [dsh-plugin-desktop/tests/verify-mac-smoke.spec.ts](dsh-plugin-desktop/tests/verify-mac-smoke.spec.ts)
- [package.json](package.json)

</details>



The DSH Desktop CI/CD pipeline is designed to ensure the integrity of the Electron host, its integration with the pinned `deepseek-harness` upstream, and the validity of platform-specific distribution artifacts. The process prioritizes **headless-safe** verification in CI while maintaining separate, secure workflows for signed production releases.

## CI Workflow Architecture

The GitHub Actions workflow is defined in [.github/workflows/ci.yml:1-172](). It utilizes a multi-stage approach to balance execution speed with comprehensive coverage across Windows, macOS, and Linux (via the Ubuntu runner).

### 1. Changes Classifier
The `changes` job acts as an intelligent gate. It determines if a full product build is required or if the changes are limited to documentation and metadata.

*   **Bilingual Validation**: Runs `scripts/verify-bilingual-docs.mjs` to ensure English and Chinese documentation remain synchronized [.github/workflows/ci.yml:45-45]().
*   **Dependency Enforcement**: Runs `scripts/verify-market-dependency-direction.mjs` to prevent the `dsh-community-market` workspace from incorrectly depending on desktop-specific internals [.github/workflows/ci.yml:47-47]().
*   **Path Classification**: Uses `scripts/classify-ci-changes.mjs` to set the `product` output variable. If only documentation is changed, subsequent heavy build jobs are skipped [.github/workflows/ci.yml:52-54]().

### 2. Linux Check Gate
The `check` job runs on `ubuntu-latest` and serves as the primary headless validation for the TypeScript codebase [.github/workflows/ci.yml:58-88]().
*   **Immutable Install**: Enforces `yarn install --immutable` to ensure the `yarn.lock` is up-to-date [.github/workflows/ci.yml:86-86]().
*   **Full Suite**: Executes `yarn check`, which aggregates layout verification, type checking across all workspaces, and unit tests [.package.json:73-73]().

### CI Pipeline Data Flow
Title: CI Job Dependencies and Execution Flow
```mermaid
graph TD
  Start["GitHub Event (Push/PR)"] --> Changes["Job: changes"]
  Changes --> DocsCheck["scripts/verify-bilingual-docs.mjs"]
  Changes --> MarketCheck["scripts/verify-market-dependency-direction.mjs"]
  
  DocsCheck --> Classify{"classify-ci-changes.mjs"}
  MarketCheck --> Classify
  
  Classify -- "product=false" --> Skip["End (Docs Only)"]
  Classify -- "product=true" --> Check["Job: check (Ubuntu)"]
  
  Check --> Win["Job: desktop-windows"]
  Check --> Mac["Job: desktop-macos"]
  Check --> Upstream["Job: upstream-command-windows"]

  subgraph "Platform Smoke Tests"
    Win --> WinNSIS["dist:win (Unsigned)"]
    Win --> WinPort["dist:win-portable"]
    Mac --> MacDMG["dist:mac-smoke (Universal)"]
  end
```
Sources: [.github/workflows/ci.yml:20-172](), [package.json:64-84]()

---

## Platform-Specific Packaging Smokes

Because DSH Desktop relies on native modules (e.g., `node-pty`, `koffi`) and platform-specific logic (Windows ACLs, macOS Universal binaries), CI executes "smoke" builds on native runners to catch packaging regressions.

### Windows (NSIS & Portable)
The `desktop-windows` job runs on `windows-latest` [.github/workflows/ci.yml:93-123]().
*   **Unsigned Packaging**: Uses `packageWindowsArtifact` to generate artifacts without requiring code-signing certificates [.dsh-plugin-desktop/scripts/package-win.ts:122-126]().
*   **Secret Scrubbing**: The `withoutWindowsSigningSecrets` function strips sensitive environment variables (like `CSC_LINK` or `WIN_CSC_KEY_PASSWORD`) before the build starts to ensure a "clean" unsigned state [.dsh-plugin-desktop/scripts/package-win.ts:55-64]().
*   **Verification**: After building, it runs `verify-win-installer.ts` or `verify-win-portable.ts` to ensure the resulting `.exe` or `.zip` contains the expected ASAR structure and unpacked native binaries [.dsh-plugin-desktop/scripts/package-win.ts:164-169]().

### macOS (Universal DMG)
The `desktop-macos` job runs on `macos-latest` [.github/workflows/ci.yml:128-154]().
*   **Universal Target**: Builds a single DMG containing both `x64` and `arm64` slices using `prepareInstalledMacUniversalRuntime` [.dsh-plugin-desktop/scripts/package-mac.ts:89-90]().
*   **Smoke Logic**: Similar to Windows, `packageMacSmoke` disables notarization and signing (`--config.mac.notarize=false`) to allow CI to validate the build pipeline without Apple Developer credentials [.dsh-plugin-desktop/scripts/package-mac.ts:110-134]().

### Packaging Entity Mapping
Title: Packaging Script and Entity Association
```mermaid
graph TD
  subgraph "Code Entity Space"
    PW["packageWindowsArtifact()"]
    PM["packageMacSmoke()"]
    WSS["withoutWindowsSigningSecrets()"]
    MUR["prepareInstalledMacUniversalRuntime()"]
    VWI["verify-win-installer.ts"]
    VMS["verify-mac-smoke.ts"]
  end

  subgraph "Natural Language / CI Space"
    WinSmoke["Windows Smoke Build"]
    MacSmoke["macOS Smoke Build"]
    Sanitize["Secret Sanitization"]
    Universal["Universal Binary Preparation"]
    Verify["Artifact Verification"]
  end

  WinSmoke --> PW
  MacSmoke --> PM
  Sanitize --> WSS
  Universal --> MUR
  Verify --> VWI
  Verify --> VMS
```
Sources: [.dsh-plugin-desktop/scripts/package-win.ts:55-170](), [.dsh-plugin-desktop/scripts/package-mac.ts:93-148]()

---

## Release Process & Scripts

Production releases are handled through dedicated scripts in the `dsh-plugin-desktop/scripts/` directory. These scripts extend the smoke build logic but require active signing credentials.

### Release Preflight
The `release-preflight.ts` script (and its associated `withoutMacReleaseSecrets` utility) ensures the environment is correctly configured before a production build begins [.dsh-plugin-desktop/scripts/package-mac.ts:8-8]().

### Release Commands
Developers trigger releases via Yarn workspace scripts:
*   `dist:win`: Builds the signed NSIS installer [package.json:79-79]().
*   `dist:win-portable`: Builds the signed portable ZIP [package.json:80-80]().
*   `dist:mac`: Builds the signed and notarized Universal DMG [package.json:77-77]().

### Upstream Synchronization
The release process is strictly tied to the pinned `deepseek-harness` submodule. CI validates that the submodule's internal toolchain (pnpm) is resolvable and functional on Windows via the `upstream-command-windows` job [.github/workflows/ci.yml:158-172]().

| Script / Command | Purpose | Environment Requirement |
| :--- | :--- | :--- |
| `yarn check:layout` | Verifies monorepo structure and bilingual docs | Headless (Any) |
| `packageWindowsInstaller` | Builds unsigned `.exe` for CI validation | Windows Host |
| `packageMacSmoke` | Builds unsigned Universal `.dmg` for CI | macOS Host |
| `dist:mac` | Production signed release | macOS + Apple Certs |
| `upstream:version` | Validates submodule pnpm version | Any |

Sources: [package.json:64-84](), [.github/workflows/ci.yml:158-172](), [.dsh-plugin-desktop/scripts/package-win.ts:173-177](), [.dsh-plugin-desktop/scripts/package-mac.ts:93-93]()

---

# Page: Core Architecture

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

# Page: Startup Lifecycle & Boot Sequence

# Startup Lifecycle & Boot Sequence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-19-desktop-renderer-health-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-renderer-health-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-renderer-health-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-renderer-health-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-renderer-health-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-renderer-health-ownership.zh.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-startup-resource-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-startup-resource-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-startup-resource-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-startup-resource-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-startup-resource-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-startup-resource-ownership.zh.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-startup-state-commit-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-startup-state-commit-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-startup-state-commit-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-startup-state-commit-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-startup-state-commit-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-startup-state-commit-ownership.zh.md)
- [dsh-plugin-desktop/docs/operation-reliability-matrix.yaml](dsh-plugin-desktop/docs/operation-reliability-matrix.yaml)
- [dsh-plugin-desktop/package.json](dsh-plugin-desktop/package.json)
- [dsh-plugin-desktop/scripts/operation-reliability.mjs](dsh-plugin-desktop/scripts/operation-reliability.mjs)
- [dsh-plugin-desktop/scripts/operation-reliability.spec.mjs](dsh-plugin-desktop/scripts/operation-reliability.spec.mjs)
- [dsh-plugin-desktop/scripts/verify-operation-reliability.mjs](dsh-plugin-desktop/scripts/verify-operation-reliability.mjs)
- [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts](dsh-plugin-desktop/scripts/verify-packaged-runtime.ts)
- [dsh-plugin-desktop/src/desktop-boot-recovery.ts](dsh-plugin-desktop/src/desktop-boot-recovery.ts)
- [dsh-plugin-desktop/src/install-recovery.ts](dsh-plugin-desktop/src/install-recovery.ts)
- [dsh-plugin-desktop/src/main.ts](dsh-plugin-desktop/src/main.ts)
- [dsh-plugin-desktop/src/profile.ts](dsh-plugin-desktop/src/profile.ts)
- [dsh-plugin-desktop/src/startup-generation.ts](dsh-plugin-desktop/src/startup-generation.ts)
- [dsh-plugin-desktop/src/startup-state-commit.ts](dsh-plugin-desktop/src/startup-state-commit.ts)
- [dsh-plugin-desktop/tests/desktop-boot-recovery.spec.ts](dsh-plugin-desktop/tests/desktop-boot-recovery.spec.ts)
- [dsh-plugin-desktop/tests/install-recovery.spec.ts](dsh-plugin-desktop/tests/install-recovery.spec.ts)
- [dsh-plugin-desktop/tests/package.spec.ts](dsh-plugin-desktop/tests/package.spec.ts)
- [dsh-plugin-desktop/tests/profile.spec.ts](dsh-plugin-desktop/tests/profile.spec.ts)
- [dsh-plugin-desktop/tests/startup-generation.spec.ts](dsh-plugin-desktop/tests/startup-generation.spec.ts)
- [dsh-plugin-desktop/tests/startup-state-commit.spec.ts](dsh-plugin-desktop/tests/startup-state-commit.spec.ts)
- [dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts](dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts)
- [dsh-plugin-desktop/tsdown.config.ts](dsh-plugin-desktop/tsdown.config.ts)

</details>



The DSH Desktop startup sequence is a multi-stage process designed to transition from a native Electron environment to a fully functional Cordis-based plugin host, while maintaining high reliability through a **Last-Known-Good (LKG)** commit mechanism.

## 1. The Nine-Stage Startup Sequence

DSH Desktop orchestrates startup through the `DesktopStartupGeneration` class [dsh-plugin-desktop/src/startup-generation.ts](), which tracks the lifecycle across nine distinct phases. This sequence ensures that native resources are ready before the plugin host attempts to load, and that the renderer is healthy before the configuration is "committed" as stable.

### Boot Sequence Flow

The following diagram maps the logical stages to the internal implementation in `main.ts` and `startup-generation.ts`.

**Diagram: Desktop Boot Lifecycle**
```mermaid
graph TD
    Stage0["Stage 0: electron-ready"] --> Stage1["Stage 1: environment-ready"]
    Stage1 --> Stage2["Stage 2: profile-ready"]
    Stage2 --> Stage3["Stage 3: host-ready"]
    Stage3 --> Stage4["Stage 4: webserver-ready"]
    Stage4 --> Stage5["Stage 5: shell-ready"]
    Stage5 --> Stage6["Stage 6: renderer-booting"]
    Stage6 --> Stage7["Stage 7: renderer-ready"]
    Stage7 --> Stage8["Stage 8: health-commit"]

    subgraph "Native Bootstrap (main.ts)"
        Stage0
        Stage1
        Stage2
    end

    subgraph "Plugin Host (Cordis)"
        Stage3
        Stage4
        Stage5
    end

    subgraph "Verification"
        Stage6
        Stage7
        Stage8
    end
```
*Sources: [dsh-plugin-desktop/src/main.ts:1-200](), [dsh-plugin-desktop/src/startup-generation.ts:1-50]()*

### Stage Descriptions

| Stage | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **electron-ready** | `app.whenReady()` | Electron native modules and `crashReporter` are initialized [dsh-plugin-desktop/src/main.ts:3-34](). |
| **environment-ready** | `loadLayeredEnv` | Resolution of `DSH_HOME`, log sinks, and bundled `pnpm`/`node` paths [dsh-plugin-desktop/src/main.ts:10-21](). |
| **profile-ready** | `prepareDesktopProfile` | Composition of `package.json` from base templates, desktop layers, and user plugins [dsh-plugin-desktop/src/profile.ts:86-88](). |
| **host-ready** | `boot()` | The Cordis root starts and the `desktopProfiles` service is registered [dsh-plugin-desktop/src/main.ts:8-14](). |
| **webserver-ready** | `DesktopWebCarrier` | The loopback HTTP/WS server starts listening on the configured port [dsh-plugin-desktop/package.json:34-37](). |
| **shell-ready** | `ElectronShellGeneration` | The native `BrowserWindow` is created and the `index.html` is loaded. |
| **renderer-booting** | `renderer-boot-report` | The renderer sends an initial heartbeat indicating script execution has begun. |
| **renderer-ready** | `status: 'success'` | The renderer reports that all plugins have successfully initialized [dsh-plugin-desktop/src/main.ts:114-122](). |
| **health-commit** | `DesktopStartupStateCommit` | The current configuration is saved as the Last-Known-Good (LKG) checkpoint [dsh-plugin-desktop/src/startup-state-commit.ts](). |

## 2. Profile Composition & Recovery Routing

Before the Cordis host boots, the system must resolve the "Desktop Profile." This is not a static directory but a composed environment.

### Composition Logic
The `prepareDesktopProfile` function [dsh-plugin-desktop/src/profile.ts:86]() performs several critical tasks:
1.  **Template Injection**: Merges the official Web client bundles (`@deepseek-ai/dsh-web-app`) with the Desktop wrapper (`dsh-plugin-desktop`).
2.  **Market Provider Selection**: Injects the active marketplace provider (e.g., `dsh-community-market`) based on user settings [dsh-plugin-desktop/src/profile.ts:48-51]().
3.  **Dependency Migration**: If a profile was created with an older "isolated" pnpm layout, it is automatically migrated to the "hoisted" layout required by the Desktop runtime [dsh-plugin-desktop/tests/profile.spec.ts:180-205]().

### Failure Routing
If any stage fails before the renderer is ready, the `routeDesktopStartupFailure` logic [dsh-plugin-desktop/src/main.ts:81]() intercepts the error.
*   **Early Failures**: If Electron or the Host cannot start, a native `DesktopStartupRecoveryWindow` is shown [dsh-plugin-desktop/src/startup-recovery-window.ts]().
*   **Renderer Failures**: If the web view fails to load or plugins crash, the system injects `DESKTOP_BOOT_RECOVERY_SCRIPT` [dsh-plugin-desktop/src/desktop-boot-recovery.ts:153]() into the boot page to provide "Run Rollback" and "Open Terminal" buttons.

*Sources: [dsh-plugin-desktop/src/profile.ts:1-100](), [dsh-plugin-desktop/src/main.ts:114-145](), [dsh-plugin-desktop/src/desktop-boot-recovery.ts:1-30]()*

## 3. Last-Known-Good (LKG) Mechanism

To prevent "brick" scenarios caused by incompatible plugins, DSH Desktop uses a Write-Ahead Log (WAL) and a Checkpoint system.

### The Install Recovery WAL
When a plugin is installed via the UI, the `DesktopInstallRecoveryStore` [dsh-plugin-desktop/src/install-recovery.ts]() creates a transaction:
1.  **Prepare**: Backs up `package.json`, `pnpm-lock.yaml`, and `pnpm-workspace.yaml` to a private `backups/` directory [dsh-plugin-desktop/src/install-recovery.ts:37-41]().
2.  **Awaiting-Restart**: Marks the transaction as pending a health check.
3.  **Verify**: On the next boot, the new generation "claims" the transaction.
4.  **Commit**: If `health-commit` is reached, the backup is deleted. If the system crashes before commit, the recovery window offers a one-click rollback to the "before" state.

### Implementation Entities

**Diagram: Recovery & Commit Entities**
```mermaid
classDiagram
    class DesktopStartupGeneration {
        +stage: StartupStage
        +generationId: string
        +incrementStage()
    }
    class DesktopInstallRecoveryStore {
        +statePath: string
        +begin(input)
        +claim()
        +seal(transactionId)
    }
    class DesktopStartupStateCommit {
        +commit(generation)
        +rollback(generation)
    }
    DesktopStartupGeneration --> DesktopInstallRecoveryStore : "verifies via"
    DesktopStartupGeneration --> DesktopStartupStateCommit : "finalizes via"
```
*Sources: [dsh-plugin-desktop/src/install-recovery.ts:90-112](), [dsh-plugin-desktop/src/startup-generation.ts:1-40](), [dsh-plugin-desktop/src/startup-state-commit.ts:1-30]()*

## 4. Renderer Boot Monitoring

The Host does not assume the Renderer is healthy just because the window loaded. It waits for a `RendererBootReport` [dsh-plugin-desktop/src/main.ts:103]() via the loopback carrier.

1.  **Timeout**: If no report is received within the `renderer-timeout` period, the `RendererStartupFailure` is triggered [dsh-plugin-desktop/src/main.ts:114-122]().
2.  **Partial Success**: If the report contains `status: 'failed'`, the specific plugin errors are logged, and the `DesktopStartupRecoveryController` [dsh-plugin-desktop/src/main.ts:74]() determines if a rollback is necessary.
3.  **Successful Handshake**: Only a `status: 'success'` report allows the generation to proceed to the `health-commit` stage, effectively marking the current `node_modules` and configuration as valid.

*Sources: [dsh-plugin-desktop/src/main.ts:114-137](), [dsh-plugin-desktop/src/install-recovery.ts:61-68]()*

---

# Page: Native Shell Generation & Platform Adapters

# Native Shell Generation & Platform Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-19-native-shell-generation-and-platform-adapters.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-native-shell-generation-and-platform-adapters.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-native-shell-generation-and-platform-adapters.md](.agents/notes/implemented/architecture/2026-08-19-native-shell-generation-and-platform-adapters.md)
- [.agents/notes/implemented/architecture/2026-08-19-native-shell-generation-and-platform-adapters.zh.md](.agents/notes/implemented/architecture/2026-08-19-native-shell-generation-and-platform-adapters.zh.md)
- [dsh-plugin-desktop/docs/plugin-services.i18n.yaml](dsh-plugin-desktop/docs/plugin-services.i18n.yaml)
- [dsh-plugin-desktop/docs/plugin-services.md](dsh-plugin-desktop/docs/plugin-services.md)
- [dsh-plugin-desktop/docs/plugin-services.zh.md](dsh-plugin-desktop/docs/plugin-services.zh.md)
- [dsh-plugin-desktop/src/client/desktop-settings-locales.ts](dsh-plugin-desktop/src/client/desktop-settings-locales.ts)
- [dsh-plugin-desktop/src/electron-platform.ts](dsh-plugin-desktop/src/electron-platform.ts)
- [dsh-plugin-desktop/src/electron-runtime.ts](dsh-plugin-desktop/src/electron-runtime.ts)
- [dsh-plugin-desktop/src/electron-shell-generation.ts](dsh-plugin-desktop/src/electron-shell-generation.ts)
- [dsh-plugin-desktop/src/index.ts](dsh-plugin-desktop/src/index.ts)
- [dsh-plugin-desktop/src/native-menu.ts](dsh-plugin-desktop/src/native-menu.ts)
- [dsh-plugin-desktop/src/notifications.ts](dsh-plugin-desktop/src/notifications.ts)
- [dsh-plugin-desktop/src/profile-manager.ts](dsh-plugin-desktop/src/profile-manager.ts)
- [dsh-plugin-desktop/src/profile-service.ts](dsh-plugin-desktop/src/profile-service.ts)
- [dsh-plugin-desktop/src/profiles.ts](dsh-plugin-desktop/src/profiles.ts)
- [dsh-plugin-desktop/src/runtime.ts](dsh-plugin-desktop/src/runtime.ts)
- [dsh-plugin-desktop/src/tray-locale.ts](dsh-plugin-desktop/src/tray-locale.ts)
- [dsh-plugin-desktop/src/window-chrome.ts](dsh-plugin-desktop/src/window-chrome.ts)
- [dsh-plugin-desktop/src/window-options.ts](dsh-plugin-desktop/src/window-options.ts)
- [dsh-plugin-desktop/tests/electron-platform.spec.ts](dsh-plugin-desktop/tests/electron-platform.spec.ts)
- [dsh-plugin-desktop/tests/electron-runtime.spec.ts](dsh-plugin-desktop/tests/electron-runtime.spec.ts)
- [dsh-plugin-desktop/tests/native-menu.spec.ts](dsh-plugin-desktop/tests/native-menu.spec.ts)
- [dsh-plugin-desktop/tests/notifications.spec.ts](dsh-plugin-desktop/tests/notifications.spec.ts)
- [dsh-plugin-desktop/tests/plugin.spec.ts](dsh-plugin-desktop/tests/plugin.spec.ts)
- [dsh-plugin-desktop/tests/profile-manager.spec.ts](dsh-plugin-desktop/tests/profile-manager.spec.ts)
- [dsh-plugin-desktop/tests/profile-service.spec.ts](dsh-plugin-desktop/tests/profile-service.spec.ts)
- [dsh-plugin-desktop/tests/profiles.spec.ts](dsh-plugin-desktop/tests/profiles.spec.ts)
- [dsh-plugin-desktop/tests/theme-presenter.spec.ts](dsh-plugin-desktop/tests/theme-presenter.spec.ts)
- [dsh-plugin-desktop/tests/window-options.spec.ts](dsh-plugin-desktop/tests/window-options.spec.ts)
- [dsh-plugin-desktop/tsconfig.tests.client.json](dsh-plugin-desktop/tsconfig.tests.client.json)
- [dsh-plugin-desktop/tsconfig.tests.json](dsh-plugin-desktop/tsconfig.tests.json)

</details>



The Native Shell Generation system manages the lifecycle of the Electron `BrowserWindow` and the system `Tray` menu. It abstracts platform-specific behaviors (macOS, Windows, Linux) into a unified strategy, allowing the DSH Host to interact with native UI components without direct dependency on Electron's Main Process APIs.

## ElectronShellGeneration

The `ElectronShellGeneration` class is the primary owner of the native window and tray lifecycle for a single application "generation" [dsh-plugin-desktop/src/electron-shell-generation.ts:50-60](). A new generation is created whenever the user switches profiles or changes presentation modes [dsh-plugin-desktop/src/electron-runtime.ts:43-45]().

### Window Management
- **Mounting**: The `mount()` method initializes the `BrowserWindow` using `desktopWindowOptions` [dsh-plugin-desktop/src/electron-shell-generation.ts:62-77]().
- **Zoom Control**: Implements manual zoom level clamping between -4 and 4 [dsh-plugin-desktop/src/electron-shell-generation.ts:21-26]() and listens for standard keyboard shortcuts (`Cmd/Ctrl` + `+/-/0`) [dsh-plugin-desktop/src/electron-shell-generation.ts:28-34]().
- **Navigation Security**: Intercepts `will-frame-navigate` events to ensure only the authorized loopback origin can navigate the main frame [dsh-plugin-desktop/src/electron-shell-generation.ts:173-186]().

### Data Flow: Shell Generation Lifecycle

The following diagram illustrates how the `ElectronDesktopRuntime` coordinates with `ElectronShellGeneration` to transition between states.

**Native Shell Lifecycle**
```mermaid
sequenceDiagram
    participant R as ElectronDesktopRuntime
    participant G as ElectronShellGeneration
    participant B as BrowserWindow
    participant T as Tray

    R->>G: new ElectronShellGeneration(options)
    R->>G: mount()
    G->>B: new BrowserWindow(options)
    G->>T: new Tray(icon)
    G->>B: on("close", handleClose)
    G->>B: on("system-context-menu", preventDefault)
    
    Note over G,B: Renderer Boot Monitoring
    
    R->>G: release()
    G->>B: destroy()
    G->>T: destroy()
    G-->>R: Released
```
**Sources:** [dsh-plugin-desktop/src/electron-shell-generation.ts:50-60](), [dsh-plugin-desktop/src/electron-runtime.ts:103-122]()

## Platform Strategies & Adapters

Platform-specific logic is encapsulated in the `ElectronPlatformStrategy` interface, implemented for `darwin` (macOS), `win32` (Windows), and `linux` [dsh-plugin-desktop/src/electron-platform.ts:20-20]().

| Feature | macOS (Darwin) | Windows (Win32) | Linux |
| :--- | :--- | :--- | :--- |
| **Window Controls** | Hidden (`titleBarStyle: 'hidden'`) | Hidden (`frame: false`) | Standard Native Frame |
| **Materials** | Transparent / Vibrancy | Mica / Acrylic / Off | None (Opaque) |
| **Tray Icon** | Template Image (Black/White) | Blue Brand Icon | Blue Brand Icon |
| **Traffic Lights** | Custom Insets (20px/16px) | N/A | N/A |

### Window Materials (Mica & Acrylic)
On Windows, the shell supports advanced backdrop materials:
- **Mica**: Supported on Windows 11 (Build 22000+) [dsh-plugin-desktop/src/window-material.ts:61]().
- **Acrylic**: Applied via `setWindowsAcrylic` which utilizes native calls to the Windows composition engine [dsh-plugin-desktop/src/electron-shell-generation.ts:79-87]().
- **macOS**: Uses `transparent` material with native vibrancy settings [dsh-plugin-desktop/src/runtime.ts:28-28]().

**Sources:** [dsh-plugin-desktop/src/electron-platform.ts:20-20](), [dsh-plugin-desktop/src/window-material.ts:61](), [dsh-plugin-desktop/src/electron-shell-generation.ts:78-92]()

## Tray & Menu System

The tray system provides a persistent entry point in the OS taskbar/menu bar. It supports dynamic menu items contributed by Host plugins via the `desktopRuntime` service [dsh-plugin-desktop/src/runtime.ts:171-172]().

### Menu Structure
The tray menu is divided into three stable groups [dsh-plugin-desktop/src/runtime.ts:50-50]():
1. `status`: Application state and update notifications.
2. `profiles`: Profile switching and management.
3. `tools`: Diagnostic tools, terminal, and settings.

### Code Entity Mapping: Tray Implementation

This diagram maps the natural language concept of "Tray Management" to the specific classes and functions in the codebase.

**Tray Management Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language"
        A["Tray Icon"]
        B["Tray Menu"]
        C["Profile Switcher"]
    end

    subgraph "Code Entity Space"
        A1["prepareTrayIcon()"]
        B1["ElectronShellGeneration.tray"]
        B2["DesktopTrayItem"]
        C1["ElectronDesktopRuntime.trayItems"]
        C2["DesktopTrayItemGroup"]
    end

    A --- A1
    B --- B1
    B --- B2
    C --- C1
    C --- C2
```
**Sources:** [dsh-plugin-desktop/src/runtime.ts:49-80](), [dsh-plugin-desktop/src/electron-shell-generation.ts:52-52](), [dsh-plugin-desktop/src/tray-icons.ts:17-17]()

## Presentation Modes

The shell supports three distinct presentation modes, which determine the window chrome and CSS safe areas reported to the renderer [dsh-plugin-desktop/src/runtime.ts:15-15]().

| Mode | Description | Chrome Geometry |
| :--- | :--- | :--- |
| **Compatibility** | Standard DSH frame below a native strip. | 36px top inset [dsh-plugin-desktop/src/window-chrome.ts:19-20](). |
| **Extended** | Inverted-L glass frame with rounded corners. | 36px top inset, 10px inner radius [dsh-plugin-desktop/src/window-chrome.ts:26-26](). |
| **Advanced** | Compact layout with integrated titlebar. | 20px (macOS) / 32px (Win) inset [dsh-plugin-desktop/src/window-chrome.ts:2-14](). |

### Mode Transition Logic
Modes are cycled via `nextDesktopShellMode` [dsh-plugin-desktop/src/electron-runtime.ts:66-70]() and labels are resolved through `modeToggleLabel` [dsh-plugin-desktop/src/electron-runtime.ts:73-77](). Changing the mode triggers a `requestRestart` to dispose of the current `ElectronShellGeneration` and mount a new one with the updated `DesktopShellSpec` [dsh-plugin-desktop/src/runtime.ts:131-154]().

**Sources:** [dsh-plugin-desktop/src/runtime.ts:15-15](), [dsh-plugin-desktop/src/window-chrome.ts:1-26](), [dsh-plugin-desktop/src/electron-runtime.ts:66-77]()

---

# Page: Profile Management

# Profile Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.i18n.yaml](.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.md](.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.md)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.zh.md](.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.zh.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.zh.md)
- [dsh-plugin-desktop/cordis.patch.yml](dsh-plugin-desktop/cordis.patch.yml)
- [dsh-plugin-desktop/scripts/verify-profile-boot.mjs](dsh-plugin-desktop/scripts/verify-profile-boot.mjs)
- [dsh-plugin-desktop/src/main.ts](dsh-plugin-desktop/src/main.ts)
- [dsh-plugin-desktop/src/profile-checkpoint.ts](dsh-plugin-desktop/src/profile-checkpoint.ts)
- [dsh-plugin-desktop/src/profile-manager.ts](dsh-plugin-desktop/src/profile-manager.ts)
- [dsh-plugin-desktop/src/profile-materializer.ts](dsh-plugin-desktop/src/profile-materializer.ts)
- [dsh-plugin-desktop/src/profile-service.ts](dsh-plugin-desktop/src/profile-service.ts)
- [dsh-plugin-desktop/src/profile.ts](dsh-plugin-desktop/src/profile.ts)
- [dsh-plugin-desktop/src/profiles.ts](dsh-plugin-desktop/src/profiles.ts)
- [dsh-plugin-desktop/src/tray-locale.ts](dsh-plugin-desktop/src/tray-locale.ts)
- [dsh-plugin-desktop/tests/fixtures/desktop-host-services-smoke-plugin/index.js](dsh-plugin-desktop/tests/fixtures/desktop-host-services-smoke-plugin/index.js)
- [dsh-plugin-desktop/tests/fixtures/desktop-host-services-smoke-plugin/package.json](dsh-plugin-desktop/tests/fixtures/desktop-host-services-smoke-plugin/package.json)
- [dsh-plugin-desktop/tests/profile-checkpoint.spec.ts](dsh-plugin-desktop/tests/profile-checkpoint.spec.ts)
- [dsh-plugin-desktop/tests/profile-manager.spec.ts](dsh-plugin-desktop/tests/profile-manager.spec.ts)
- [dsh-plugin-desktop/tests/profile-materializer.spec.ts](dsh-plugin-desktop/tests/profile-materializer.spec.ts)
- [dsh-plugin-desktop/tests/profile-service.spec.ts](dsh-plugin-desktop/tests/profile-service.spec.ts)
- [dsh-plugin-desktop/tests/profile.spec.ts](dsh-plugin-desktop/tests/profile.spec.ts)
- [dsh-plugin-desktop/tests/profiles.spec.ts](dsh-plugin-desktop/tests/profiles.spec.ts)

</details>



DSH Desktop utilizes a sophisticated profile composition system that extends the standard DeepSeek Harness (DSH) profile model. It introduces a layered architecture where base bundles, desktop-specific enhancements, third-party plugins, and user-defined patches are reconciled into a functional `pnpm` workspace. This system ensures that even complex plugin environments remain stable, recoverable, and isolated.

## Profile Directory Structure

Each profile is a standalone `pnpm` workspace located within the `$DSH_HOME/profiles/` directory. The structure is designed to support atomic updates and consistent module resolution.

| File/Folder | Purpose |
| :--- | :--- |
| `package.json` | The workspace root manifest defining bundles and dependencies. |
| `pnpm-workspace.yaml` | Configures the workspace to use `hoisted` node-linker for Electron compatibility. |
| `pnpm-lock.yaml` | Ensures deterministic dependency versions across restarts. |
| `cordis.patch.yml` | User-defined patches applied to the Cordis plugin graph. |
| `node_modules/` | Physical location of installed plugins and their dependencies. |
| `.dsh-market/state.json` | (Optional) Persisted state for community marketplace providers. |

Sources: [dsh-plugin-desktop/src/profile-checkpoint.ts:41-47](), [dsh-plugin-desktop/src/profile-manager.ts:138-155]()

## Profile Composition Lifecycle

The `prepareDesktopProfile` function manages the composition of a profile by layering multiple configurations. This process ensures the Desktop environment is correctly injected into standard DSH profiles.

### The Layering Logic
1.  **Base Bundles**: Starts with `@deepseek-ai/dsh-base` and `@deepseek-ai/dsh-web-app`.
2.  **Desktop Layer**: Injects `dsh-plugin-desktop` specific subsystems (e.g., `webserver`, `windows-pwsh-sandbox`).
3.  **Third-Party Bundles**: Loads user-installed plugins from the profile manifest.
4.  **Market Provider**: Applies patches from the active market (e.g., `community` or `dsh-market`).
5.  **User Patches**: Final overrides from the local `cordis.patch.yml`.

### prepareDesktopProfile Flow
The following diagram illustrates how `prepareDesktopProfile` assembles the final configuration.

**Diagram: Profile Composition Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Profile"]
        Market["Market Provider"]
        Sys["Desktop System"]
    end

    subgraph "Code Entity Space"
        P["prepareDesktopProfile"]
        M["readProfileManifest"]
        L["activeDesktopProfileLayers"]
        MS["desktopMarketSnapshotWithEffective"]
        C["composeEntries"]
    end

    User --> M
    M --> P
    Sys --> L
    L --> P
    Market --> MS
    MS --> P
    P --> C
    C --> FinalConfig["Final Cordis Configuration"]
```
Sources: [dsh-plugin-desktop/src/profile.ts:86-127](), [dsh-plugin-desktop/src/profile.ts:412-450]()

## Workspace Reconciliation & Migration

Desktop profiles enforce a `hoisted` dependency layout to satisfy Electron's module resolution requirements. The system automatically detects and migrates legacy "isolated" layouts.

*   **Dependency Migration**: If a profile is found using `nodeLinker: isolated`, the system rewrites `pnpm-workspace.yaml` to `hoisted` and triggers a full `pnpm install`.
*   **Materialization**: The `materializeProfile` function invokes the bundled `pnpm` binary within a sanitized environment (`ELECTRON_RUN_AS_NODE=1`) to reconcile the `node_modules` tree.

**Diagram: Profile Materialization (pnpm reconciliation)**
```mermaid
graph LR
    subgraph "Code Entities"
        MP["materializeProfile"]
        PM["ProfileMaterializerOptions"]
        BC["DesktopPnpmBootstrap"]
    end

    subgraph "Execution"
        Pnpm["Bundled pnpm.mjs"]
        Env["Sanitized Env (PATH, NODE, CI)"]
    end

    BC --> MP
    PM --> MP
    MP -- "spawn" --> Pnpm
    MP -- "inject" --> Env
    Pnpm -- "cwd: profileDir" --> Workspace["node_modules Reconciled"]
```
Sources: [dsh-plugin-desktop/src/profile-materializer.ts:46-89](), [dsh-plugin-desktop/src/profile.ts:180-210]()

## The DesktopProfiles Service

The `DesktopProfileService` is a Cordis service that provides a public API for managing profiles. It ensures that profile switches are "restart-safe" by serializing selection operations.

### Service Contract
The service is registered under `ctx.desktopProfiles` and implements the following interface:

| Method | Description |
| :--- | :--- |
| `current` | Returns the `name` and `dir` of the active profile. |
| `list()` | Discovers available profiles on disk. |
| `create(name)` | Initializes a new profile from the `web` template. |
| `select(name)` | Persists the new selection and triggers `requestRestart()`. |
| `delete(name)` | Safely removes an inactive profile. |

### Selection Serialization
To prevent race conditions during a restart, `select(name)` uses an exclusive lock (`runExclusive`). Once a profile is committed for the next boot, subsequent calls to select a different profile will be rejected until the restart completes.

Sources: [dsh-plugin-desktop/src/profile-service.ts:15-28](), [dsh-plugin-desktop/src/profile-service.ts:69-88](), [dsh-plugin-desktop/src/profile-service.ts:116-150]()

## Health Checkpoints

The system maintains a "Last Known Good" (LKG) checkpoint for each profile. This is a minimal snapshot of declarative files used to recover from failed plugin installations.

*   **Files Tracked**: `package.json`, `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `cordis.patch.yml`, and `.dsh-market/state.json`.
*   **Trigger**: A checkpoint is captured via `DesktopStartupStateCommit` only after the native shell and renderer have reported a healthy boot.
*   **Restoration**: If startup fails, the `DesktopInstallRecoveryStore` can roll back these files to the LKG state before the next attempt.

Sources: [dsh-plugin-desktop/src/profile-checkpoint.ts:41-47](), [dsh-plugin-desktop/src/main.ts:83-89]()

---

# Page: Loopback Web Carrier & Webserver

# Loopback Web Carrier & Webserver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsh-plugin-desktop/src/client/desktop-settings-api.ts](dsh-plugin-desktop/src/client/desktop-settings-api.ts)
- [dsh-plugin-desktop/src/client/directory-picker.ts](dsh-plugin-desktop/src/client/directory-picker.ts)
- [dsh-plugin-desktop/src/desktop-port.ts](dsh-plugin-desktop/src/desktop-port.ts)
- [dsh-plugin-desktop/src/desktop-settings-contract.ts](dsh-plugin-desktop/src/desktop-settings-contract.ts)
- [dsh-plugin-desktop/src/desktop-settings-controller.ts](dsh-plugin-desktop/src/desktop-settings-controller.ts)
- [dsh-plugin-desktop/src/desktop-settings-route.ts](dsh-plugin-desktop/src/desktop-settings-route.ts)
- [dsh-plugin-desktop/src/directory-picker-contract.ts](dsh-plugin-desktop/src/directory-picker-contract.ts)
- [dsh-plugin-desktop/src/directory-picker-route.ts](dsh-plugin-desktop/src/directory-picker-route.ts)
- [dsh-plugin-desktop/src/electron-runtime.ts](dsh-plugin-desktop/src/electron-runtime.ts)
- [dsh-plugin-desktop/src/electron-shell-generation.ts](dsh-plugin-desktop/src/electron-shell-generation.ts)
- [dsh-plugin-desktop/src/index.ts](dsh-plugin-desktop/src/index.ts)
- [dsh-plugin-desktop/src/runtime.ts](dsh-plugin-desktop/src/runtime.ts)
- [dsh-plugin-desktop/src/webserver.ts](dsh-plugin-desktop/src/webserver.ts)
- [dsh-plugin-desktop/tests/client-directory-picker.spec.ts](dsh-plugin-desktop/tests/client-directory-picker.spec.ts)
- [dsh-plugin-desktop/tests/desktop-settings-api.spec.ts](dsh-plugin-desktop/tests/desktop-settings-api.spec.ts)
- [dsh-plugin-desktop/tests/directory-picker-route.spec.ts](dsh-plugin-desktop/tests/directory-picker-route.spec.ts)
- [dsh-plugin-desktop/tests/electron-runtime.spec.ts](dsh-plugin-desktop/tests/electron-runtime.spec.ts)
- [dsh-plugin-desktop/tests/plugin.spec.ts](dsh-plugin-desktop/tests/plugin.spec.ts)
- [dsh-plugin-desktop/tests/webserver.spec.ts](dsh-plugin-desktop/tests/webserver.spec.ts)

</details>



The Loopback Web Carrier serves as the secure communication bridge between the sandboxed Electron renderer (the Client) and the Node.js Host process. Because the DSH Desktop renderer operates under strict sandbox constraints, it cannot access native filesystem APIs or Electron IPC directly for general operations. Instead, it communicates with the Host via a loopback HTTP/WebSocket server bound exclusively to `127.0.0.1`.

## Security Invariant & Port Configuration

The webserver is designed with a "Loopback-Only" security invariant. It strictly enforces that all traffic originates from and is destined for the local machine to prevent remote exploitation.

*   **Interface Binding**: The server binds only to `127.0.0.1` (IPv4) or `[::1]` (IPv6) [dsh-plugin-desktop/src/desktop-settings-route.ts:38-40]().
*   **Origin Validation**: Mutating requests (POST) must carry an exact `Origin` header matching the expected loopback URL [dsh-plugin-desktop/src/desktop-settings-route.ts:97-100]().
*   **Port Selection**: The default port is `43120` [dsh-plugin-desktop/src/desktop-port.ts:4-4](), but it is configurable via `DesktopSettings`. Setting the port to `0` allows the OS to assign a random available port [dsh-plugin-desktop/src/index.ts:95-96]().

### Webserver Request Validation Flow

```mermaid
sequenceDiagram
    participant R as Sandboxed Renderer
    participant S as Loopback Webserver
    participant C as DesktopSettingsController

    R->>S: POST /api/desktop/profiles/select { name: "work" }
    S->>S: check isLoopbackAddress(remoteAddress)
    S->>S: check exactHeaderOrigin(headers.origin)
    alt Security Check Fails
        S-->>R: 403 Forbidden / 405 Method Not Allowed
    else Security Check Passes
        S->>C: selectProfile("work")
        C-->>S: { accepted: true, restartRequired: true }
        S-->>R: 200 OK (JSON)
        S->>S: setImmediate(afterResponse: scheduleRestart)
    end
```
**Sources:** [dsh-plugin-desktop/src/desktop-settings-route.ts:89-103](), [dsh-plugin-desktop/src/desktop-settings-controller.ts:131-146](), [dsh-plugin-desktop/src/desktop-settings-route.ts:181-191]()

## Desktop-Specific Routes

The webserver exposes several private API endpoints under the `/api/desktop/` and `/_dsh/desktop/` namespaces. These routes allow the renderer to trigger native Host actions without having native privileges.

### Core Settings & Lifecycle Routes
Managed by the `DesktopSettingsController` [dsh-plugin-desktop/src/desktop-settings-controller.ts:94-94](), these routes handle profile switching and application state.

| Route | Method | Description |
| :--- | :--- | :--- |
| `/api/desktop/settings` | GET | Returns a renderer-safe projection of profiles and market state [dsh-plugin-desktop/src/desktop-settings-contract.ts:6-6](). |
| `/api/desktop/profiles/select` | POST | Persists a profile selection and triggers an orderly restart [dsh-plugin-desktop/src/desktop-settings-contract.ts:12-12](). |
| `/api/desktop/restart` | POST | Queues a standard application relaunch [dsh-plugin-desktop/src/desktop-settings-contract.ts:24-24](). |
| `/api/desktop/restart/recovery` | POST | Restarts the app into the Startup Recovery assistant [dsh-plugin-desktop/src/desktop-settings-contract.ts:27-27](). |
| `/api/desktop/terminal/open` | POST | Invokes `openDesktopTerminal` to launch the native shell [dsh-plugin-desktop/src/desktop-settings-contract.ts:21-21](). |

### Utility & Native Picker Routes
These routes bridge specific UI needs to native Electron dialogs.

*   **`renderer-boot-report`**: Used by the client-side loader to signal that the React tree has successfully mounted. If this isn't called within `RENDERER_BOOT_TIMEOUT_MS` (30s), the Host triggers a health failure [dsh-plugin-desktop/src/electron-runtime.ts:99-100](), [dsh-plugin-desktop/src/renderer-boot.ts:18-20]().
*   **`directory-picker`**: Triggers `dialog.showOpenDialog` in the Host to let users select workspaces, returning only the resulting path to the sandboxed renderer [dsh-plugin-desktop/src/directory-picker-contract.ts:2-2](), [dsh-plugin-desktop/src/directory-picker-route.ts:14-16]().
*   **`validate-directory`**: Allows the renderer to check if a path is valid/accessible without needing direct FS access [dsh-plugin-desktop/src/directory-picker-contract.ts:5-5]().

## Implementation & Data Flow

The `ElectronDesktopRuntime` coordinates the webserver's interaction with the Electron process. It uses `net.fetch` for update checks and `dialog` for native prompts [dsh-plugin-desktop/src/electron-runtime.ts:137-140]().

### Component Association

```mermaid
classDiagram
    class ElectronDesktopRuntime {
        +platform: DesktopPlatform
        +workspaceAdmission: ElectronWorkspaceAdmission
        +mountScheduled()
    }
    class DesktopSettingsController {
        +read() DesktopSettingsResponse
        +selectProfile(name)
        +restart()
    }
    class DesktopSettingsRoute {
        +handleDesktopSettingsRequest()
        +handleDesktopRestartRequest()
    }
    class WebServer {
        +register(route)
    }

    ElectronDesktopRuntime --> DesktopSettingsController : bootstraps
    DesktopSettingsRoute --> DesktopSettingsController : invokes logic
    WebServer --> DesktopSettingsRoute : dispatches to
```
**Sources:** [dsh-plugin-desktop/src/electron-runtime.ts:103-128](), [dsh-plugin-desktop/src/desktop-settings-controller.ts:94-99](), [dsh-plugin-desktop/src/desktop-settings-route.ts:194-200]()

### The "After-Response" Pattern
To ensure the renderer receives a clean HTTP 200 OK before the Host process terminates or reloads for a restart, the `DesktopSettingsPostResponse` interface includes an `afterResponse` callback [dsh-plugin-desktop/src/desktop-settings-controller.ts:57-60](). The route handler executes this callback using `setImmediate` only after the response stream has been closed [dsh-plugin-desktop/src/desktop-settings-route.ts:184-191]().

**Sources:**
- `dsh-plugin-desktop/src/electron-runtime.ts`
- `dsh-plugin-desktop/src/desktop-settings-route.ts`
- `dsh-plugin-desktop/src/desktop-settings-controller.ts`
- `dsh-plugin-desktop/src/desktop-settings-contract.ts`
- `dsh-plugin-desktop/src/directory-picker-contract.ts`
- `dsh-plugin-desktop/src/desktop-port.ts`

---

# Page: Desktop Plugin (dsh-plugin-desktop)

# Desktop Plugin (dsh-plugin-desktop)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsh-plugin-desktop/README.i18n.yaml](dsh-plugin-desktop/README.i18n.yaml)
- [dsh-plugin-desktop/README.md](dsh-plugin-desktop/README.md)
- [dsh-plugin-desktop/README.zh.md](dsh-plugin-desktop/README.zh.md)
- [dsh-plugin-desktop/package.json](dsh-plugin-desktop/package.json)
- [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts](dsh-plugin-desktop/scripts/verify-packaged-runtime.ts)
- [dsh-plugin-desktop/src/bin.ts](dsh-plugin-desktop/src/bin.ts)
- [dsh-plugin-desktop/tests/bin.spec.ts](dsh-plugin-desktop/tests/bin.spec.ts)
- [dsh-plugin-desktop/tests/package.spec.ts](dsh-plugin-desktop/tests/package.spec.ts)
- [dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts](dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts)
- [dsh-plugin-desktop/tsdown.config.ts](dsh-plugin-desktop/tsdown.config.ts)

</details>



The `dsh-plugin-desktop` workspace serves as the Electron-based wrapper for the DeepSeek Harness (DSH). It transforms the DSH Host into a native application while maintaining compatibility with the standard Cordis plugin framework [dsh-plugin-desktop/package.json:4-4](). The package provides both the `dsh-plugin-desktop` executable and the `dsh-desktop` alias for CLI usage [dsh-plugin-desktop/package.json:17-20]().

## Architecture Overview

DSH Desktop uses a minimal Electron bootstrap that acquires a single-instance lock and boots a Host Cordis root within the Electron main process [dsh-plugin-desktop/README.md:9-9](). It leverages a loopback Web carrier to bridge the sandboxed renderer to the Host via an ephemeral port on `127.0.0.1` [dsh-plugin-desktop/README.md:11-11]().

### Component Relationship
The following diagram illustrates how the Desktop workspace entities map to the DSH Host and Client spaces.

```mermaid
graph TD
    subgraph "Host Space (Electron Main)"
        A["main.ts"] -- "boots" --> B["Cordis Context"]
        B -- "provides" --> C["desktopProfiles"]
        B -- "provides" --> D["desktopPnpm"]
        B -- "manages" --> E["ElectronShellGeneration"]
    end

    subgraph "Client Space (Renderer)"
        F["client/index.ts"] -- "registers" --> G["DesktopOwnedFrame"]
        G -- "contains" --> H["Official Web UI"]
        F -- "consumes" --> I["desktopWindow service"]
    end

    subgraph "Native Surface"
        J["Tray Menu"]
        K["Native UI Windows"]
    end

    E -- "controls" --> K
    E -- "updates" --> J
    B -- "serves via Loopback" --> H
```
Sources: [dsh-plugin-desktop/src/main.ts:33-33](), [dsh-plugin-desktop/README.md:9-13](), [dsh-plugin-desktop/tsdown.config.ts:60-89]()

## Build System & Entrypoints

The workspace utilizes a multi-entrypoint build system powered by `tsdown` for Node/Electron main process code and `vite` for the native UI surfaces [dsh-plugin-desktop/package.json:117-117]().

| Entrypoint | Format | Platform | Purpose |
| :--- | :--- | :--- | :--- |
| `index.ts` | ESM | Node | Primary Host plugin entry [dsh-plugin-desktop/tsdown.config.ts:9-9]() |
| `bin.ts` | ESM | Node | NPM launcher for the Electron executable [dsh-plugin-desktop/src/bin.ts:1-1]() |
| `client/index.ts` | CJS | Browser | Web client face with `__ModuleLoader__` factory [dsh-plugin-desktop/tsdown.config.ts:61-88]() |
| `preload.ts` | CJS | Node | Electron preload script for safe API bridging [dsh-plugin-desktop/tsdown.config.ts:92-105]() |
| `diagnostic-export-worker.ts` | ESM | Node | Off-main-thread diagnostic ZIP packaging [dsh-plugin-desktop/tsdown.config.ts:20-20]() |

Sources: [dsh-plugin-desktop/tsdown.config.ts:5-106](), [dsh-plugin-desktop/package.json:117-117]()

## Major Subsystems

### Client-Side UI & Presentation
The desktop client validates Host-supplied modes (Compatibility, Extended, Advanced) and platform markers to adjust the layout [dsh-plugin-desktop/README.md:13-13](). It manages safe area insets, window materials (Mica/Acrylic), and the `DesktopOwnedFrame` grid.
For details, see [Client-Side UI & Presentation Modes](#3.1).

### Desktop Settings UI
Integrated into the standard DSH settings, this subsystem handles desktop-specific configurations like window transparency and startup behavior [dsh-plugin-desktop/README.md:37-41]().
For details, see [Desktop Settings UI](#3.2).

### Native UI Windows
Separate from the main Web UI, these are lightweight `BrowserWindow` instances used for critical lifecycle events, such as the **Startup Recovery Window** and **Profile Creation** [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:36-37]().
For details, see [Native UI Windows (Recovery, Profile Create, Dialog)](#3.3).

### Packaged Runtime & Module Resolution
To support ASAR packaging while allowing third-party plugins to resolve dependencies, DSH Desktop implements a custom ESM/CJS resolution hook and an `app.asar.unpacked` mirror policy [dsh-plugin-desktop/README.md:21-21]().
For details, see [Packaged Runtime & Module Resolution](#3.4).

### Bundled pnpm & Desktop CLI
The application bundles a private `pnpm` binary to manage plugin installations without requiring a system-wide Node.js installation [dsh-plugin-desktop/README.md:27-27](). The `desktop-cli` handles `ELECTRON_RUN_AS_NODE` sanitization for subprocesses [dsh-plugin-desktop/README.md:31-31]().
For details, see [Bundled pnpm Runtime & Desktop CLI](#3.5).

### Windows-Specific Features
Includes specialized handling for the Windows environment, such as the PowerShell sandbox, ACL runner for security confinement, and NSIS installer logic [dsh-plugin-desktop/README.md:64-64]().
For details, see [Windows-Specific Features](#3.6).

## Runtime Verification
The build process includes a "fail-loud" verification script, `verify-packaged-runtime.ts`, which ensures all required entries are present in the final `app.asar` and its unpacked mirror [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:1-1]().

```mermaid
graph LR
    subgraph "Verification Flow"
        V1["verifyPackagedRuntime"] --> V2["resolvePackagedAsarPath"]
        V2 --> V3["ArchiveLister (ASAR)"]
        V3 --> V4["REQUIRED_PACKAGED_RUNTIME_ENTRIES"]
        V1 --> V5["FileProbe (Physical)"]
        V5 --> V6["REQUIRED_UNPACKED_RUNTIME_ENTRIES"]
    end
```
Sources: [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:32-93](), [dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts:125-145]()

---

# Page: Client-Side UI & Presentation Modes

# Client-Side UI & Presentation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-15-desktop-advanced-shell.i18n.yaml](.agents/notes/implemented/architecture/2026-08-15-desktop-advanced-shell.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-advanced-shell.md](.agents/notes/implemented/architecture/2026-08-15-desktop-advanced-shell.md)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-advanced-shell.zh.md](.agents/notes/implemented/architecture/2026-08-15-desktop-advanced-shell.zh.md)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-compatibility-mode.i18n.yaml](.agents/notes/implemented/architecture/2026-08-15-desktop-compatibility-mode.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-compatibility-mode.md](.agents/notes/implemented/architecture/2026-08-15-desktop-compatibility-mode.md)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-compatibility-mode.zh.md](.agents/notes/implemented/architecture/2026-08-15-desktop-compatibility-mode.zh.md)
- [dsh-plugin-desktop/src/client/AdvancedFrame.tsx](dsh-plugin-desktop/src/client/AdvancedFrame.tsx)
- [dsh-plugin-desktop/src/client/advanced-shell.ts](dsh-plugin-desktop/src/client/advanced-shell.ts)
- [dsh-plugin-desktop/src/client/contracts.ts](dsh-plugin-desktop/src/client/contracts.ts)
- [dsh-plugin-desktop/src/client/environment.ts](dsh-plugin-desktop/src/client/environment.ts)
- [dsh-plugin-desktop/src/client/extended-shell.ts](dsh-plugin-desktop/src/client/extended-shell.ts)
- [dsh-plugin-desktop/src/client/extended-styles.ts](dsh-plugin-desktop/src/client/extended-styles.ts)
- [dsh-plugin-desktop/src/client/index.ts](dsh-plugin-desktop/src/client/index.ts)
- [dsh-plugin-desktop/src/client/styles.ts](dsh-plugin-desktop/src/client/styles.ts)
- [dsh-plugin-desktop/src/client/window-service.ts](dsh-plugin-desktop/src/client/window-service.ts)
- [dsh-plugin-desktop/tests/client-environment.spec.ts](dsh-plugin-desktop/tests/client-environment.spec.ts)

</details>



The DSH Desktop client-side UI is a specialized layer that wraps the official DeepSeek Harness web application. It introduces three distinct presentation modes—**Compatibility**, **Extended**, and **Advanced**—to provide varying levels of native OS integration (vibrancy, Mica, and custom title bars) without modifying the upstream core code [dsh-plugin-desktop/src/client/index.ts:82-115]().

## Presentation Modes Overview

The active mode is determined during the startup lifecycle and passed to the renderer via URL query parameters, which are parsed by `parseDesktopClientEnvironment` [dsh-plugin-desktop/src/client/environment.ts:31-60]().

| Mode | Description | Platform Support |
| :--- | :--- | :--- |
| **Compatibility** | Uses the unmodified upstream `ui-layout`. The window has a standard OS title bar. | All (Windows, macOS, Linux) |
| **Extended** | Replaces `ui-layout` with a desktop-owned grid. Adds a custom title bar while keeping standard web-like padding. | Windows, macOS |
| **Advanced** | Full native integration. Uses `hiddenInset` on macOS (vibrancy) and Mica on Windows. Custom grid layout with transparent surfaces. | Windows, macOS |

### Mode Detection & Environment
The `DesktopClientEnvironment` interface defines the capabilities of the current renderer session.

```mermaid
classDiagram
    class DesktopClientEnvironment {
        +DesktopClientMode mode
        +DesktopClientPlatform platform
        +DesktopClientMaterial material
        +boolean micaSupported
    }
    class DesktopWindowService {
        +DesktopWindowInsets safeAreaInsets
        +DesktopWindowDragRegion dragRegion
        +DesktopClientMaterial[] availableMaterials
    }
    DesktopClientEnvironment <|-- DesktopWindowService : "Extends with Geometry"
```
**Sources:** [dsh-plugin-desktop/src/client/environment.ts:7-21](), [dsh-plugin-desktop/src/client/contracts.ts:38-51]()

## DesktopOwnedFrame Grid Layout

Both **Extended** and **Advanced** modes utilize the `DesktopOwnedFrame` component [dsh-plugin-desktop/src/client/AdvancedFrame.tsx:29-31](). This component implements a three-column CSS Grid layout that manages the `sidebar`, `conversation`, and `details` slots.

### Grid Dimensions & Logic
The layout uses `useSyncExternalStore` to subscribe to `DesktopLayoutState` [dsh-plugin-desktop/src/client/AdvancedFrame.tsx:32-34]().
- **Sidebar:** Collapses to 56px (rail) or expands to a user-defined width (default 280px) [dsh-plugin-desktop/src/client/layout-state.ts:6-8]().
- **Conversation:** Flex-grow column (`minmax(0, 1fr)`) [dsh-plugin-desktop/src/client/styles.ts:14]().
- **Details:** Appears only when a session is active and the details panel is toggled open [dsh-plugin-desktop/src/client/AdvancedFrame.tsx:77-79]().

### Visual Representation of Advanced Layout
```mermaid
graph TD
    subgraph "DesktopOwnedFrame (CSS Grid)"
        TitleBar["Custom Caption Row (Drag Region)"]
        Sidebar["Sidebar Slot (Aside)"]
        Conv["Conversation Slot (Main)"]
        Details["Details Slot (Aside)"]
        Handle1["Sidebar Resize Handle"]
        Handle2["Details Resize Handle"]
    end

    TitleBar --> |"grid-row: 1"| Conv
    Sidebar --> |"grid-row: 1 / -1"| Sidebar
    Conv --> |"grid-row: 2"| Conv
    Details --> |"grid-row: 2"| Details
```
**Sources:** [dsh-plugin-desktop/src/client/AdvancedFrame.tsx:106-146](), [dsh-plugin-desktop/src/client/styles.ts:20-32]()

## Native Chrome & Drag Regions

To support frameless windows, the desktop plugin injects CSS to define `-webkit-app-region: drag` zones and `no-drag` exclusions for interactive elements.

### Platform-Specific Geometry
The system defines constants for safe areas to prevent UI overlap with native controls (macOS Traffic Lights or Windows Caption Buttons).

| Constant | Value | Description |
| :--- | :--- | :--- |
| `ADVANCED_MACOS_DRAG_REGION_HEIGHT` | 32px | Height of the drag strip on macOS [dsh-plugin-desktop/src/window-chrome.ts:11]() |
| `ADVANCED_WINDOWS_TITLEBAR_HEIGHT` | 32px | Height of the drag strip on Windows [dsh-plugin-desktop/src/window-chrome.ts:12]() |
| `MACOS_TRAFFIC_LIGHT_SAFE_WIDTH` | 80px | Width reserved for macOS close/min/max buttons [dsh-plugin-desktop/src/window-chrome.ts:8]() |
| `WINDOWS_CAPTION_CONTROLS_WIDTH` | 138px | Width reserved for Windows caption buttons [dsh-plugin-desktop/src/window-chrome.ts:9]() |

### Drag Region Implementation
- **macOS:** A `::before` pseudo-element on the sidebar surface creates a drag region starting after the traffic lights [dsh-plugin-desktop/src/client/styles.ts:24]().
- **Windows:** The `dshDesktopWindowsCaptionRow` uses a `::before` element that covers the top 32px, excluding the right-side native control area [dsh-plugin-desktop/src/client/styles.ts:33-34]().
- **Exclusions:** All buttons, inputs, and roles like `dialog` or `menuitem` are forced to `no-drag` [dsh-plugin-desktop/src/client/styles.ts:40-41]().

## CSS Injection & Window Materials

The `installDesktopOwnedStyles` function injects a global stylesheet into the `document.head` [dsh-plugin-desktop/src/client/styles.ts:50-57]().

### Window Materials (Vibrancy & Mica)
Materials are requested during `BrowserWindow` construction in the Host, but the Client must ensure surfaces are transparent to reveal them.
- **Advanced Mode:** The body background is set to `transparent !important` [dsh-plugin-desktop/src/client/styles.ts:13]().
- **Sidebar Transparency:** The CSS variable `--dsw-specific-sidebar-fill` is scoped to `transparent` to prevent the upstream sidebar from painting an opaque background over the native material [dsh-plugin-desktop/src/client/styles.ts:15-16]().

## Service & Slot Integration

The desktop plugin utilizes the Cordis `ctx.effect` pattern to provide services to the renderer graph.

### Key Services
- **`desktopWindow`**: Provides the current geometry, platform, and material status to other plugins [dsh-plugin-desktop/src/client/window-service.ts:23-39]().
- **`layout`**: Replaces the official layout service in Extended/Advanced modes to control sidebar and details visibility [dsh-plugin-desktop/src/client/contracts.ts:53-60]().

### Slot Mapping
The plugin populates several standard slots defined in `SlotMap`:
- `sidebar`: Occupied by the official `ui-sidebar` but wrapped in the desktop grid [dsh-plugin-desktop/src/client/contracts.ts:64-65]().
- `desktop.titlebar.action`: A list slot for adding buttons to the custom title bar (e.g., in Extended mode) [dsh-plugin-desktop/src/client/contracts.ts:72-73]().

### Data Flow: Startup to UI
```mermaid
sequenceDiagram
    participant H as Host (Electron)
    participant R as Renderer (Browser)
    participant E as environment.ts
    participant S as styles.ts
    participant F as AdvancedFrame.tsx

    H->>R: Load URL with ?dsh-desktop-mode=advanced
    R->>E: parseDesktopClientEnvironment()
    E-->>R: Returns environment object
    R->>S: installDesktopOwnedStyles()
    R->>F: Mount DesktopOwnedFrame
    F->>F: Calculate grid-template-columns
    F-->>R: Render Slots (sidebar, conversation, details)
```
**Sources:** [dsh-plugin-desktop/src/client/index.ts:82-115](), [dsh-plugin-desktop/src/client/environment.ts:31-60](), [dsh-plugin-desktop/src/client/AdvancedFrame.tsx:106-115]()

## Implementation Details

### ExtendedFrame vs AdvancedFrame
- **ExtendedFrame**: Provides a "framed" look with a visible top title bar area (`dshDesktopFrameTitlebar`) even on platforms that don't support full transparency [dsh-plugin-desktop/src/client/extended-shell.ts:21-26]().
- **AdvancedFrame**: Focuses on "edge-to-edge" content where the sidebar often spans the full window height, and the title bar is an overlay or integrated strip [dsh-plugin-desktop/src/client/AdvancedFrame.tsx:24-26]().

### CSS Injection Logic
The plugin uses a raw string `DESKTOP_OWNED_STYLES` to ensure the client bundle remains self-contained and does not rely on external CSS loaders during the early boot phase [dsh-plugin-desktop/src/client/styles.ts:10-11]().

**Sources:**
- [dsh-plugin-desktop/src/client/index.ts:82-115]() (Apply logic)
- [dsh-plugin-desktop/src/client/styles.ts:1-57]() (CSS Injection)
- [dsh-plugin-desktop/src/client/AdvancedFrame.tsx:29-148]() (Grid implementation)
- [dsh-plugin-desktop/src/client/environment.ts:7-60]() (Environment parsing)
- [dsh-plugin-desktop/src/client/contracts.ts:1-75]() (Type definitions)
- [dsh-plugin-desktop/src/window-chrome.ts:1-23]() (Geometry constants)

---

# Page: Desktop Settings UI

# Desktop Settings UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsh-plugin-desktop/docs/plugin-services.i18n.yaml](dsh-plugin-desktop/docs/plugin-services.i18n.yaml)
- [dsh-plugin-desktop/docs/plugin-services.md](dsh-plugin-desktop/docs/plugin-services.md)
- [dsh-plugin-desktop/docs/plugin-services.zh.md](dsh-plugin-desktop/docs/plugin-services.zh.md)
- [dsh-plugin-desktop/src/client/DesktopNativeActions.tsx](dsh-plugin-desktop/src/client/DesktopNativeActions.tsx)
- [dsh-plugin-desktop/src/client/DesktopSettingsSection.tsx](dsh-plugin-desktop/src/client/DesktopSettingsSection.tsx)
- [dsh-plugin-desktop/src/client/DesktopTerminalSettingsAction.tsx](dsh-plugin-desktop/src/client/DesktopTerminalSettingsAction.tsx)
- [dsh-plugin-desktop/src/client/desktop-settings-api.ts](dsh-plugin-desktop/src/client/desktop-settings-api.ts)
- [dsh-plugin-desktop/src/client/desktop-settings-locales.ts](dsh-plugin-desktop/src/client/desktop-settings-locales.ts)
- [dsh-plugin-desktop/src/client/desktop-settings-styles.ts](dsh-plugin-desktop/src/client/desktop-settings-styles.ts)
- [dsh-plugin-desktop/src/desktop-settings-contract.ts](dsh-plugin-desktop/src/desktop-settings-contract.ts)
- [dsh-plugin-desktop/src/desktop-settings-controller.ts](dsh-plugin-desktop/src/desktop-settings-controller.ts)
- [dsh-plugin-desktop/src/desktop-settings-route.ts](dsh-plugin-desktop/src/desktop-settings-route.ts)
- [dsh-plugin-desktop/src/window-chrome.ts](dsh-plugin-desktop/src/window-chrome.ts)
- [dsh-plugin-desktop/tests/client-desktop-settings.spec.ts](dsh-plugin-desktop/tests/client-desktop-settings.spec.ts)
- [dsh-plugin-desktop/tests/desktop-settings-api.spec.ts](dsh-plugin-desktop/tests/desktop-settings-api.spec.ts)

</details>



The Desktop Settings UI provides a sandboxed interface for managing the Electron-specific lifecycle, profiles, and plugin marketplace. It bridges the gap between the web-based renderer and the native Host process through a strict, same-origin loopback API that prevents exposing sensitive Electron or filesystem capabilities directly to the client.

## Settings Architecture

The settings system follows a Host-Controller-Client pattern. The Host exposes a private loopback route that is only accessible to the local renderer. This route communicates with a controller that interacts with launcher-level services.

### Data Flow and Security
The settings API is protected by strict loopback origin checks. Every request is validated to ensure it originates from `127.0.0.1` and matches the expected origin header [dsh-plugin-desktop/src/desktop-settings-route.ts:89-103](). Mutating requests (POST) require an exact `Origin` header, while read-only requests (GET) are validated via `sec-fetch-site: same-origin` [dsh-plugin-desktop/src/desktop-settings-route.ts:97-101]().

### Component Interaction Diagram

Title: Desktop Settings Request Lifecycle
```mermaid
sequenceDiagram
    participant C as "DesktopSettingsSection (React)"
    participant API as "desktop-settings-api.ts"
    participant R as "desktop-settings-route.ts"
    participant Ctrl as "DesktopSettingsController"
    participant S as "Host Services (Profiles/Pnpm)"

    C->>API: call read() / selectProfile()
    API->>R: HTTP POST /api/desktop/profiles/select
    R->>R: Validate Same-Origin Loopback
    R->>Ctrl: selectProfile(name)
    Ctrl->>S: persistProfileSelection(name)
    Ctrl-->>R: DesktopSettingsPostResponse
    R-->>API: JSON { accepted: true, restartRequired: true }
    API-->>C: Update UI State
    Note over R,S: afterResponse() hook triggers scheduleRestart()
```
Sources: [dsh-plugin-desktop/src/desktop-settings-route.ts:194-203](), [dsh-plugin-desktop/src/desktop-settings-controller.ts:131-146](), [dsh-plugin-desktop/src/client/desktop-settings-api.ts:77-83]()

## Backend API (Route & Controller)

The backend is split into a **Route Handler** (HTTP plumbing) and a **Controller** (Business logic).

### DesktopSettingsController
The `DesktopSettingsController` is "generation-scoped," meaning it is instantiated for the lifetime of a single Cordis generation [dsh-plugin-desktop/src/desktop-settings-controller.ts:94-98](). It projects internal system states into "renderer-safe" views by stripping filesystem paths and internal bundle IDs [dsh-plugin-desktop/src/desktop-settings-controller.ts:63-74]().

Key Responsibilities:
- **Profile Projection**: Converts `DesktopProfileSummary` into `DesktopSettingsProfileView` [dsh-plugin-desktop/src/desktop-settings-controller.ts:63-74]().
- **Safe Mutation**: Handles profile creation and deletion without exposing the `profile-manager` directly [dsh-plugin-desktop/src/desktop-settings-controller.ts:116-128]().
- **Restart Orchestration**: Uses an `afterResponse` hook to ensure the HTTP response is delivered to the client before the Electron process restarts [dsh-plugin-desktop/src/desktop-settings-controller.ts:57-60]().

### API Contracts
The API uses a set of fixed constants for routing [dsh-plugin-desktop/src/desktop-settings-contract.ts:6-42]().

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/api/desktop/settings` | GET | Returns current profile, market, and available profiles. |
| `/api/desktop/profiles/select` | POST | Persists a profile selection and queues a restart. |
| `/api/desktop/market/select` | POST | Switches the active plugin marketplace provider. |
| `/api/desktop/terminal/open` | POST | Opens the profile-specific DSH Terminal. |
| `/api/desktop/restart/recovery` | POST | Relaunches into the Startup Recovery UI. |

Sources: [dsh-plugin-desktop/src/desktop-settings-contract.ts:6-42](), [dsh-plugin-desktop/src/desktop-settings-controller.ts:102-113]()

## Client-Side Components

The UI is built using React and styled with a dedicated CSS injection system to ensure consistency across different presentation modes (Compatibility, Extended, Advanced).

### Key Components

1.  **DesktopSettingsSection**: The main container for the settings page. It handles the initial fetch of settings data and manages the local state for profile creation and marketplace selection [dsh-plugin-desktop/src/client/DesktopSettingsSection.tsx]().
2.  **DesktopNativeActions**: A utility component that renders action buttons (Terminal, Restart, DevTools). It supports two placements: `settings` (with text labels) and `titlebar` (icon-only for the Extended frame) [dsh-plugin-desktop/src/client/DesktopNativeActions.tsx]().
3.  **DesktopTerminalSettingsAction**: A Cordis-injected slot component that provides access to native actions from the settings header [dsh-plugin-desktop/src/client/DesktopTerminalSettingsAction.tsx:22-24]().

### Presentation Logic Diagram

Title: Code Entity Mapping for Settings UI
```mermaid
flowchart TD
    subgraph ClientSpace["Web Client (React)"]
        UI["DesktopSettingsSection"]
        API["createDesktopSettingsApi()"]
        Style["installDesktopSettingsStyles()"]
    end

    subgraph HostSpace["Host Process (Node.js)"]
        Router["handleDesktopSettingsRequest"]
        Ctrl["DesktopSettingsController"]
        Boot["DesktopSettingsControllerBootstrap"]
    end

    subgraph ServiceSpace["System Services"]
        PM["ProfileManager"]
        MS["MarketService"]
    end

    UI -- calls --> API
    API -- "HTTP (Loopback)" --> Router
    Router -- delegates --> Ctrl
    Ctrl -- "Bootstrap Interface" --> Boot
    Boot -- implements via --> PM
    Boot -- implements via --> MS
    Style -- injects --> UI
```
Sources: [dsh-plugin-desktop/src/client/desktop-settings.ts:21-27](), [dsh-plugin-desktop/src/desktop-settings-controller.ts:28-54](), [dsh-plugin-desktop/src/client/desktop-settings-styles.ts:1-5]()

## Settings Locales and Styling

### Internationalization (i18n)
Settings copy is managed in `desktop-settings-locales.ts`, supporting English (`en`) and Chinese (`zh`) [dsh-plugin-desktop/src/client/desktop-settings-locales.ts:3-80](). The keys cover everything from profile statuses ("Available", "Current") to warning messages for profile deletion [dsh-plugin-desktop/src/client/desktop-settings-locales.ts:105-119]().

### Styling System
Styles are defined in `desktop-settings-styles.ts` as a raw CSS string and injected into the document head via `installDesktopSettingsStyles()` [dsh-plugin-desktop/src/client/desktop-settings-styles.ts:5-220](). 
- **Layout**: Uses a flex-column layout with a maximum width of 880px [dsh-plugin-desktop/src/client/desktop-settings-styles.ts:6-13]().
- **Theming**: Relies on CSS variables (e.g., `--dsw-alias-brand-primary`, `--dsw-alias-bg-layer-1`) to match the parent DSH application theme [dsh-plugin-desktop/src/client/desktop-settings-styles.ts:60-66]().
- **Native Interaction**: Specifically sets `-webkit-app-region: no-drag` on interactive elements like menus to ensure they remain clickable within draggable titlebar regions [dsh-plugin-desktop/src/client/desktop-settings-styles.ts:180-181]().

Sources: [dsh-plugin-desktop/src/client/desktop-settings-locales.ts:1-155](), [dsh-plugin-desktop/src/client/desktop-settings-styles.ts:1-220]()

---

# Page: Native UI Windows (Recovery, Profile Create, Dialog)

# Native UI Windows (Recovery, Profile Create, Dialog)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsh-plugin-desktop/src/desktop-dialog-window.ts](dsh-plugin-desktop/src/desktop-dialog-window.ts)
- [dsh-plugin-desktop/src/native-ui/desktop-dialog/App.tsx](dsh-plugin-desktop/src/native-ui/desktop-dialog/App.tsx)
- [dsh-plugin-desktop/src/native-ui/profile-create/App.tsx](dsh-plugin-desktop/src/native-ui/profile-create/App.tsx)
- [dsh-plugin-desktop/src/native-ui/recovery/App.tsx](dsh-plugin-desktop/src/native-ui/recovery/App.tsx)
- [dsh-plugin-desktop/src/native-ui/shared/DesktopFrame.tsx](dsh-plugin-desktop/src/native-ui/shared/DesktopFrame.tsx)
- [dsh-plugin-desktop/src/native-ui/shared/theme.css](dsh-plugin-desktop/src/native-ui/shared/theme.css)
- [dsh-plugin-desktop/src/profile-create-window.ts](dsh-plugin-desktop/src/profile-create-window.ts)
- [dsh-plugin-desktop/src/startup-recovery-window.ts](dsh-plugin-desktop/src/startup-recovery-window.ts)
- [dsh-plugin-desktop/tests/desktop-dialog-window.spec.ts](dsh-plugin-desktop/tests/desktop-dialog-window.spec.ts)
- [dsh-plugin-desktop/tests/profile-create-window.spec.ts](dsh-plugin-desktop/tests/profile-create-window.spec.ts)
- [dsh-plugin-desktop/tests/startup-recovery-window.spec.ts](dsh-plugin-desktop/tests/startup-recovery-window.spec.ts)

</details>



The DSH Desktop application utilizes three specialized, native `BrowserWindow` surfaces to handle critical lifecycle events that occur outside the main React renderer's scope. These windows provide a robust UI for startup failures, profile creation, and system-level modal interactions, all while maintaining a consistent visual language using a shared **shadcn/ui** theme.

## 1. Startup Recovery Window

The `DesktopStartupRecoveryWindow` is a host-independent Electron window designed to intercept and explain startup failures [dsh-plugin-desktop/src/startup-recovery-window.ts:1-1](). It serves as a diagnostic and repair interface when the standard plugin host or renderer fails to boot.

### 1.1 Failure Routing and Stages
The recovery window tracks the specific stage where the boot sequence was interrupted, allowing for targeted recovery workflows [dsh-plugin-desktop/src/startup-recovery-window.ts:35-45]():

| Stage | Description |
| :--- | :--- |
| `electron-ready` | Electron initialization failure. |
| `install-recovery` | Failure during protected installation WAL recovery. |
| `profile-composition` | Error while merging bundles and user patches. |
| `host-boot` | The Cordis plugin host failed to start. |
| `health-commit` | Startup succeeded but failed health checks. |

### 1.2 Recovery Workflows (Tabs)
The UI is organized into four functional tabs [dsh-plugin-desktop/src/startup-recovery-window.ts:52-52]():
*   **Plugins**: Allows users to disable problematic plugins for the next boot attempt [dsh-plugin-desktop/src/native-ui/recovery/App.tsx:60-60]().
*   **Rollback**: Provides options to restore the last known healthy profile or retry a failed installation [dsh-plugin-desktop/src/native-ui/recovery/App.tsx:60-60]().
*   **Profiles**: Enables switching to a different profile or launching the Profile Creator [dsh-plugin-desktop/src/startup-recovery-window.ts:83-90]().
*   **Diagnostics**: Handles the export of logs and crash dumps into a ZIP archive [dsh-plugin-desktop/src/startup-recovery-window.ts:68-68]().

### 1.3 Implementation and Bounds
The window dynamically calculates its size based on the user's current display work area, ensuring it fits comfortably even on low-resolution screens [dsh-plugin-desktop/src/startup-recovery-window.ts:146-162]().

**Sources:** [dsh-plugin-desktop/src/startup-recovery-window.ts:35-90](), [dsh-plugin-desktop/src/native-ui/recovery/App.tsx:56-61]()

## 2. Profile Creation Window

The `ProfileCreateWindow` provides an isolated interface for creating and immediately selecting a new Desktop Profile [dsh-plugin-desktop/src/profile-create-window.ts:1-1]().

### 2.1 Communication Protocol
Communication between the native UI and the main process uses a custom protocol `dsh-profile-create:` [dsh-plugin-desktop/src/profile-create-window.ts:12-12]().
*   **Submit**: `dsh-profile-create://submit?name=...` [dsh-plugin-desktop/src/profile-create-window.ts:67-67]().
*   **Cancel**: `dsh-profile-create://cancel` [dsh-plugin-desktop/src/profile-create-window.ts:68-68]().

### 2.2 Singleton Pattern
The class ensures that repeated calls to `open()` do not create multiple windows; instead, it focuses the existing instance using `revealApplication` [dsh-plugin-desktop/src/profile-create-window.ts:84-89]().

**Data Flow: Profile Creation**
```mermaid
graph TD
    subgraph "Native UI (Renderer)"
        A["User Inputs Name"] --> B["Click 'Create and Start'"]
        B --> C["window.location.assign('dsh-profile-create://submit?name=...')"]
    end

    subgraph "Main Process (Host)"
        C --> D["will-navigate Listener"]
        D --> E["parseProfileCreateAction()"]
        E --> F["onSubmit(name) Callback"]
        F --> G["Close Window"]
    end
    
    subgraph "Error Handling"
        F -- "Throws Error" --> H["executeJavaScript(dsh-profile-create-error)"]
        H --> I["Display Alert in UI"]
    end
```
**Sources:** [dsh-plugin-desktop/src/profile-create-window.ts:77-126](), [dsh-plugin-desktop/src/native-ui/profile-create/App.tsx:49-53]()

## 3. Desktop Dialog Window

The `DesktopDialogWindow` is a modal replacement for Electron's native `dialog.showMessageBox`. It renders a shadcn-based UI to ensure visual consistency with the rest of the application [dsh-plugin-desktop/src/desktop-dialog-window.ts:1-1]().

### 3.1 Dynamic Layout Measurement
Unlike standard windows, the Dialog window auto-sizes itself to its content. The renderer uses a `ResizeObserver` to measure the DOM and reports the height back to the main process via the `dsh-desktop-dialog://layout` protocol [dsh-plugin-desktop/src/native-ui/desktop-dialog/App.tsx:79-82](). The main process then updates the window bounds using `setContentSize` [dsh-plugin-desktop/src/desktop-dialog-window.ts:162-162]().

### 3.2 Security and Isolation
The dialog is highly restricted:
*   **Sandbox**: Enabled via `webPreferences` [dsh-plugin-desktop/src/desktop-dialog-window.ts:117-117]().
*   **Navigation**: Denies all window openings and restricts navigation to the internal `dsh-desktop-dialog:` scheme [dsh-plugin-desktop/src/desktop-dialog-window.ts:126-127]().
*   **State**: Data is passed via a base64url-encoded `state` query parameter to avoid IPC overhead for simple UI rendering [dsh-plugin-desktop/src/desktop-dialog-window.ts:83-91]().

**Sources:** [dsh-plugin-desktop/src/desktop-dialog-window.ts:71-123](), [dsh-plugin-desktop/src/native-ui/desktop-dialog/App.tsx:67-88]()

## 4. Shared Native UI Architecture

All three windows share a common infrastructure for styling and window chrome.

### 4.1 Custom Window Frame
The `DesktopFrame` component provides a 36px draggable region at the top of windows when native controls are hidden [dsh-plugin-desktop/src/native-ui/shared/DesktopFrame.tsx:14-17](). It uses `-webkit-app-region: drag` and adjusts padding based on the platform (`darwin` vs `win32`) to accommodate system traffic lights or caption buttons [dsh-plugin-desktop/src/native-ui/shared/theme.css:85-89]().

### 4.2 Shared Theme
The UI is built on **Tailwind CSS** and **shadcn/ui**, using a theme that respects system light/dark modes via `oklch` color variables [dsh-plugin-desktop/src/native-ui/shared/theme.css:24-59]().

**Entity Mapping: Native UI Components**
```mermaid
classDiagram
    class DesktopStartupRecoveryWindow {
        +failureStage: FailureStage
        +handleAction(action)
        +exportDiagnostics()
    }
    class ProfileCreateWindow {
        +open()
        +handleAction(action)
    }
    class DesktopDialogWindow {
        +run() Promise
        +finish(response)
    }
    class DesktopFrame {
        <<React Component>>
        +isVisible(search)
    }
    
    DesktopStartupRecoveryWindow ..> DesktopFrame : uses
    ProfileCreateWindow ..> DesktopFrame : uses
    DesktopDialogWindow ..> DesktopFrame : uses
```

**Sources:** [dsh-plugin-desktop/src/native-ui/shared/theme.css:71-95](), [dsh-plugin-desktop/src/native-ui/shared/DesktopFrame.tsx:9-17]()

---

# Page: Packaged Runtime & Module Resolution

# Packaged Runtime & Module Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-15-desktop-bundled-pnpm-runtime.i18n.yaml](.agents/notes/implemented/architecture/2026-08-15-desktop-bundled-pnpm-runtime.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-bundled-pnpm-runtime.md](.agents/notes/implemented/architecture/2026-08-15-desktop-bundled-pnpm-runtime.md)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-bundled-pnpm-runtime.zh.md](.agents/notes/implemented/architecture/2026-08-15-desktop-bundled-pnpm-runtime.zh.md)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.i18n.yaml](.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.md](.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.md)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.zh.md](.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.zh.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.zh.md)
- [dsh-plugin-desktop/package.json](dsh-plugin-desktop/package.json)
- [dsh-plugin-desktop/scripts/verify-cli-runtime.mjs](dsh-plugin-desktop/scripts/verify-cli-runtime.mjs)
- [dsh-plugin-desktop/scripts/verify-loader-boot.mjs](dsh-plugin-desktop/scripts/verify-loader-boot.mjs)
- [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts](dsh-plugin-desktop/scripts/verify-packaged-runtime.ts)
- [dsh-plugin-desktop/src/module-resolution.ts](dsh-plugin-desktop/src/module-resolution.ts)
- [dsh-plugin-desktop/src/package-overlay.ts](dsh-plugin-desktop/src/package-overlay.ts)
- [dsh-plugin-desktop/src/packaged-runtime-path.ts](dsh-plugin-desktop/src/packaged-runtime-path.ts)
- [dsh-plugin-desktop/src/shell-environment.ts](dsh-plugin-desktop/src/shell-environment.ts)
- [dsh-plugin-desktop/tests/desktop-cli.spec.ts](dsh-plugin-desktop/tests/desktop-cli.spec.ts)
- [dsh-plugin-desktop/tests/module-resolution.spec.ts](dsh-plugin-desktop/tests/module-resolution.spec.ts)
- [dsh-plugin-desktop/tests/package-overlay.spec.ts](dsh-plugin-desktop/tests/package-overlay.spec.ts)
- [dsh-plugin-desktop/tests/package.spec.ts](dsh-plugin-desktop/tests/package.spec.ts)
- [dsh-plugin-desktop/tests/shell-environment.spec.ts](dsh-plugin-desktop/tests/shell-environment.spec.ts)
- [dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts](dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts)
- [dsh-plugin-desktop/tsdown.config.ts](dsh-plugin-desktop/tsdown.config.ts)

</details>



This page documents the specialized runtime environment of DSH Desktop, focusing on how the application is packaged via Electron ASAR, the mechanisms for resolving modules across the Host/Profile boundary, and the verification hooks that ensure the integrity of the distributed binary.

## ASAR Packaging & Mirror Policy

DSH Desktop uses the Electron ASAR format to package its source code. However, because the system relies on physical symlinks for profile composition and native module execution (e.g., `node-pty`), a subset of the runtime must exist outside the ASAR archive in a sibling `app.asar.unpacked` directory [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:60-61]().

### Unpacked Mirror Policy
The build system enforces a strict mirror policy. Key files like `package.json`, `cordis.patch.yml`, and the `lib/` directory are duplicated into the unpacked tree to allow the `desktopProfiles` service to create valid symlinks for profile-local `node_modules` [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:61-93]().

| Entry Type | Target Location | Purpose |
| :--- | :--- | :--- |
| **Sealed** | `app.asar` | Protected application logic and renderer assets [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:32-58](). |
| **Unpacked** | `app.asar.unpacked` | Native binaries (`.node`), icons, and profile symlink targets [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:61-93](). |
| **Native** | `node-pty`, `sharp` | Platform-specific binaries required for terminal and image processing [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:96-101](). |

**Sources:** [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:32-127](), [dsh-plugin-desktop/src/packaged-runtime-path.ts:41-43]()

---

## Packaged Runtime Verification

To prevent "broken" releases where essential files are missing from the ASAR or unpacked directories, the project implements a fail-loud `afterPack` hook.

### `verifyPackagedRuntime` Logic
During the packaging process, `verifyPackagedRuntime` performs the following checks:
1.  **Archive Integrity**: Ensures all `REQUIRED_PACKAGED_RUNTIME_ENTRIES` exist within the generated `app.asar` [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:32-58]().
2.  **Physical Mirror**: Validates that `REQUIRED_UNPACKED_RUNTIME_ENTRIES` are present in the physical filesystem [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:61-93]().
3.  **Platform Specifics**: On Windows, it verifies the presence of ConPTY binaries [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:96-101](). On macOS Universal builds, it ensures both x64 and arm64 native assets coexist [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:104-106]().
4.  **Diagnostic Smoke**: Launches a physical `Worker` from the unpacked tree to verify that the diagnostic export subsystem can function in the final environment [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:163-205]().

### Runtime Verification Flow
```mermaid
graph TD
    A["electron-builder: afterPack"] --> B["verifyPackagedRuntime"]
    B --> C["ArchiveLister: Inspect app.asar"]
    B --> D["FileProbe: Inspect app.asar.unpacked"]
    C --> E{"Entries Match?"}
    D --> F{"Physical Files Exist?"}
    E -- No --> G["Throw Error & Fail Build"]
    F -- No --> G
    E -- Yes --> H["smokePackagedDiagnosticWorker"]
    H --> I["Launch Worker from Unpacked Root"]
    I --> J{"Worker Success?"}
    J -- No --> G
    J -- Yes --> K["Release Verified"]
```
**Sources:** [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:16-29](), [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:163-205](), [dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts:98-105]()

---

## Custom Module Resolution

DSH Desktop operates in a "Hybrid Resolution" mode. The Host application lives in the read-only installation directory, while plugins and user configurations live in a writable Profile directory.

### `installProfilePackageResolver`
This function installs custom hooks into Node's ESM and CJS resolution pipelines to bridge these two locations [dsh-plugin-desktop/src/module-resolution.ts:47-58]().

*   **ESM Hook**: Uses `registerHooks` to intercept `import` statements. If a package is requested by the Cordis Loader, the resolver decides whether to load it from the **Desktop core** or the **Profile's node_modules** [dsh-plugin-desktop/src/module-resolution.ts:91-131]().
*   **CJS Hook**: Patches `Module._resolveFilename` to handle `require` calls, specifically for manifest lookups (`package.json`) used by the `ClientModuleRegistry` [dsh-plugin-desktop/src/module-resolution.ts:58-87]().

### Package Overlay Logic
The resolution decision is driven by `findOverlayPackage` and `resolveOverlayPackage`.
1.  **Desktop Priority**: If a package is part of the core Desktop runtime (e.g., `dsh-plugin-desktop`), the resolver forces it to resolve to the installation directory [dsh-plugin-desktop/src/module-resolution.ts:78-83]().
2.  **Profile Fallback**: If a package is not found in the Desktop core, or if a Desktop-owned package requires a dependency that only exists in the Profile (e.g., a peer dependency for a plugin), the resolver redirects the request to the Profile directory [dsh-plugin-desktop/src/module-resolution.ts:124-129]().

### Resolution Entity Mapping
```mermaid
graph LR
    subgraph "Code Entities"
        H["installProfilePackageResolver"]
        O["resolveOverlayPackage"]
        M["Module._resolveFilename"]
        R["registerHooks (ESM)"]
    end

    subgraph "Logic Space"
        H --> M
        H --> R
        M --> O
        R --> O
        O -- "Source: 'install'" --> P1["/Applications/DSH/Contents/Resources/app.asar/..."]
        O -- "Source: 'profile'" --> P2["~/Documents/DSH/profiles/default/node_modules/..."]
    end
```
**Sources:** [dsh-plugin-desktop/src/module-resolution.ts:47-131](), [dsh-plugin-desktop/tests/module-resolution.spec.ts:74-100]()

---

## Path Translation Utilities

Since Electron cannot execute binaries or load certain assets directly from within the ASAR, the `packaged-runtime-path.ts` module provides utilities to translate logical paths into physical ones.

### `unpackedAsarPath`
Simple regex-based translation that replaces `app.asar` with `app.asar.unpacked` in a file path [dsh-plugin-desktop/src/packaged-runtime-path.ts:41-43]().

### `packagedDependencyPath`
Resolves the physical path of a dependency by:
1.  Locating the package root using `createRequire(moduleUrl).resolve` [dsh-plugin-desktop/src/packaged-runtime-path.ts:7-34]().
2.  Joining the package root with the requested subpath.
3.  Applying `unpackedAsarPath` to ensure the final path points to the physical filesystem [dsh-plugin-desktop/src/packaged-runtime-path.ts:62-66]().

**Sources:** [dsh-plugin-desktop/src/packaged-runtime-path.ts:7-67](), [dsh-plugin-desktop/tests/desktop-cli.spec.ts:15]()

---

## Shell Environment Recovery

On Unix systems (macOS/Linux), Electron apps launched from the GUI often lack the `PATH` and environment variables defined in the user's shell profile (e.g., `.zshrc`). DSH Desktop performs a "Shell Capture" during startup to recover these.

### `captureLoginShellEnvironment`
This function spawns a login shell (bash, zsh, or fish) and executes a command to print the environment [dsh-plugin-desktop/src/shell-environment.ts:137-156]().
*   **Nonce Security**: Uses a random `nonce` to wrap the environment output in start/end markers, preventing stdout noise from startup scripts from corrupting the data [dsh-plugin-desktop/src/shell-environment.ts:147-150]().
*   **Key Filtering**: Only a specific allowlist of variables (e.g., `JAVA_HOME`, `PNPM_HOME`, `ANDROID_SDK_ROOT`) is merged into the application process to avoid polluting the Host with unnecessary shell state [dsh-plugin-desktop/src/shell-environment.ts:29-69]().

**Sources:** [dsh-plugin-desktop/src/shell-environment.ts:29-69](), [dsh-plugin-desktop/src/shell-environment.ts:137-170]()

---

# Page: Bundled pnpm Runtime & Desktop CLI

# Bundled pnpm Runtime & Desktop CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-15-desktop-bundled-pnpm-runtime.i18n.yaml](.agents/notes/implemented/architecture/2026-08-15-desktop-bundled-pnpm-runtime.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-bundled-pnpm-runtime.md](.agents/notes/implemented/architecture/2026-08-15-desktop-bundled-pnpm-runtime.md)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-bundled-pnpm-runtime.zh.md](.agents/notes/implemented/architecture/2026-08-15-desktop-bundled-pnpm-runtime.zh.md)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.i18n.yaml](.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.md](.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.md)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.zh.md](.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.zh.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.zh.md)
- [dsh-community-market/src/install/service.ts](dsh-community-market/src/install/service.ts)
- [dsh-community-market/tests/market-install.spec.ts](dsh-community-market/tests/market-install.spec.ts)
- [dsh-plugin-desktop/scripts/verify-cli-runtime.mjs](dsh-plugin-desktop/scripts/verify-cli-runtime.mjs)
- [dsh-plugin-desktop/src/desktop-cli.ts](dsh-plugin-desktop/src/desktop-cli.ts)
- [dsh-plugin-desktop/src/desktop-terminal.ts](dsh-plugin-desktop/src/desktop-terminal.ts)
- [dsh-plugin-desktop/src/module-resolution.ts](dsh-plugin-desktop/src/module-resolution.ts)
- [dsh-plugin-desktop/src/packaged-runtime-path.ts](dsh-plugin-desktop/src/packaged-runtime-path.ts)
- [dsh-plugin-desktop/src/pnpm.ts](dsh-plugin-desktop/src/pnpm.ts)
- [dsh-plugin-desktop/src/shell-environment.ts](dsh-plugin-desktop/src/shell-environment.ts)
- [dsh-plugin-desktop/tests/desktop-cli.spec.ts](dsh-plugin-desktop/tests/desktop-cli.spec.ts)
- [dsh-plugin-desktop/tests/desktop-terminal.spec.ts](dsh-plugin-desktop/tests/desktop-terminal.spec.ts)
- [dsh-plugin-desktop/tests/module-resolution.spec.ts](dsh-plugin-desktop/tests/module-resolution.spec.ts)
- [dsh-plugin-desktop/tests/pnpm.spec.ts](dsh-plugin-desktop/tests/pnpm.spec.ts)
- [dsh-plugin-desktop/tests/shell-environment.spec.ts](dsh-plugin-desktop/tests/shell-environment.spec.ts)

</details>



DSH Desktop bundles a complete, isolated `pnpm` runtime and a specialized `desktop-cli` to manage plugin lifecycles without requiring a global Node.js installation. This subsystem ensures that plugin operations (install, update, remove) are atomic, recoverable, and correctly configured for Electron's native dependency requirements.

## Bundled pnpm Runtime (`desktopPnpm`)

The `desktopPnpm` service provides a managed interface for executing the bundled `pnpm` binary. It ensures that every package manager invocation uses the correct Electron headers for compiling native C++ modules and operates within the isolated environment of a specific DSH profile.

### Service Configuration & Bootstrap

The service is initialized via `DesktopPnpmBootstrap`, which contains the physical paths to the Electron executable and the bundled `pnpm` entry point.

| Property | Role | Source |
| :--- | :--- | :--- |
| `appExecutable` | The Electron binary used as the Node runtime. | [dsh-plugin-desktop/src/pnpm.ts:32-32]() |
| `pnpmBinPath` | Physical JS entry for the bundled `pnpm`. | [dsh-plugin-desktop/src/pnpm.ts:34-34]() |
| `electronVersion` | Target version for `npm_config_target`. | [dsh-plugin-desktop/src/pnpm.ts:36-36]() |
| `nodeShimPath` | Electron-backed Node shim for lifecycle scripts. | [dsh-plugin-desktop/src/pnpm.ts:40-40]() |
| `clearEnvironmentPath` | Preload script to sanitize `ELECTRON_RUN_AS_NODE`. | [dsh-plugin-desktop/src/pnpm.ts:42-42]() |

### Key Functions

*   **`run(args, signal)`**: Executes a raw `pnpm` command in the profile directory [dsh-plugin-desktop/src/pnpm.ts:93-93](). It injects environment variables like `npm_config_runtime=electron` and `npm_config_disturl=https://electronjs.org/headers` to ensure compatibility [dsh-plugin-desktop/tests/pnpm.spec.ts:150-152]().
*   **`installPlugin(request)`**: A high-level wrapper for `pnpm add`. It generates an atomic recovery `receiptId` and records the intent in the Write-Ahead Log (WAL) before execution [dsh-plugin-desktop/src/pnpm.ts:111-111]().
*   **`rollbackPluginInstall(receiptId)`**: Reverts a failed or partial installation using the recovery store [dsh-plugin-desktop/src/pnpm.ts:114-114]().

**Sources:** [dsh-plugin-desktop/src/pnpm.ts:24-115](), [dsh-plugin-desktop/tests/pnpm.spec.ts:122-154]()

## Desktop CLI & Bootstrap Logic

The `desktop-cli` serves as a bridge between the Electron-packaged environment and the standard DSH CLI (`@deepseek-ai/dsh`). It handles the sanitization of the environment and the injection of profile-specific defaults.

### Sanitization and Injection
When Electron is used as a Node runner (`ELECTRON_RUN_AS_NODE=1`), it often inherits environment variables that can interfere with child processes. The `runDesktopDshCli` function performs three critical tasks:
1.  **Environment Sanitization**: Removes all casing variants of `ELECTRON_RUN_AS_NODE` to prevent child processes from accidentally starting in Electron mode [dsh-plugin-desktop/tests/desktop-cli.spec.ts:18-28]().
2.  **Profile Injection**: If no `--profile` is provided, it injects the `DSH_DESKTOP_DEFAULT_PROFILE` [dsh-plugin-desktop/tests/desktop-cli.spec.ts:30-52]().
3.  **Atomic Snapshots**: If the command is `plugin add`, it records a recovery state in the `DesktopInstallRecoveryStore` so the Host can detect and repair interrupted installs on the next boot [dsh-plugin-desktop/tests/desktop-cli.spec.ts:82-116]().

### CLI Data Flow Diagram
This diagram illustrates how the `runDesktopDshCli` entry point transforms a raw Electron invocation into a standard DSH command.

"CLI Transformation Flow"
```mermaid
graph TD
    A["Electron Process"] -- "ELECTRON_RUN_AS_NODE=1" --> B["desktop-cli.js"]
    subgraph "Sanitization & Injection"
        B --> C["clearElectronRunAsNode()"]
        C --> D["withDefaultDesktopProfile()"]
    end
    D -- "Injected --profile" --> E["Load @deepseek-ai/dsh/bin.js"]
    E --> F{ "Command Type?" }
    F -- "plugin add" --> G["Record WAL State"]
    F -- "other" --> H["Execute Standard DSH"]
    G --> I["desktopInstallRecoveryStatePath"]
```
**Sources:** [dsh-plugin-desktop/src/desktop-cli.ts](), [dsh-plugin-desktop/tests/desktop-cli.spec.ts:17-116]()

## Shell Environment Recovery

On macOS and Linux, GUI applications launched from the desktop environment do not inherit the user's login shell `PATH` (e.g., from `.zshrc` or `.bash_profile`). DSH Desktop implements a recovery mechanism to capture these variables.

### Capture Process
The `captureLoginShellEnvironment` function spawns a short-lived interactive login shell to print its environment:
1.  It identifies the shell (bash, zsh, or fish) [dsh-plugin-desktop/src/shell-environment.ts:16-20]().
2.  It spawns the shell with `-ilc` (interactive login command) [dsh-plugin-desktop/src/shell-environment.ts:151-156]().
3.  It uses random nonces as `startMarker` and `endMarker` to reliably extract the environment from potential shell startup noise (stdout) [dsh-plugin-desktop/src/shell-environment.ts:147-150]().
4.  It filters for a narrow set of "safe" variables like `ANDROID_HOME`, `JAVA_HOME`, and `PNPM_HOME` [dsh-plugin-desktop/src/shell-environment.ts:29-69]().

**Sources:** [dsh-plugin-desktop/src/shell-environment.ts:1-180]()

## DSH Terminal Integration

The "Open DSH Terminal" feature in the tray creates a specialized shell environment where `node`, `pnpm`, and `dsh` are pre-configured to point to the bundled desktop runtimes.

### Shim Generation
For each profile, DSH generates a unique set of shims in a private `stateDir` [dsh-plugin-desktop/src/desktop-terminal.ts:141-146]():
*   **`node` shim**: Re-executes the Electron binary with `ELECTRON_RUN_AS_NODE=1` [dsh-plugin-desktop/tests/desktop-terminal.spec.ts:153-157]().
*   **`pnpm` shim**: Configures `npm_config_runtime=electron` and points to the bundled `pnpm.mjs` [dsh-plugin-desktop/tests/desktop-terminal.spec.ts:148-152]().
*   **`dsh` shim**: Automatically includes the `--profile` flag for the active profile [dsh-plugin-desktop/tests/desktop-terminal.spec.ts:141-147]().

### System Architecture Diagram
This diagram bridges the natural language concepts of "Shims" and "Environment" to the specific code entities responsible for them.

"Terminal Environment Architecture"
```mermaid
graph TD
    subgraph "Host Process (Electron)"
        A["openDesktopTerminal()"] --> B["desktopTerminalStateDirectory()"]
        A --> C["writeShimFiles()"]
    end

    subgraph "Shim Directory (FS)"
        C --> D["node shim"]
        C --> E["pnpm shim"]
        C --> F["dsh shim"]
        C --> G["welcome.command / welcome.ps1"]
    end

    subgraph "Terminal Process (External)"
        H["Shell (zsh/pwsh)"] -- "PATH includes shimDir" --> D
        H -- "Auto-exec" --> G
    end

    D -- "calls" --> I["appExecutable"]
    F -- "calls" --> J["dshBootstrapPath"]
    E -- "calls" --> K["pnpmBinPath"]
```
**Sources:** [dsh-plugin-desktop/src/desktop-terminal.ts:118-133](), [dsh-plugin-desktop/tests/desktop-terminal.spec.ts:106-167]()

## Module Resolution & Package Overlays

Because the Desktop application and the user profiles share dependencies, the `installProfilePackageResolver` ensures that the `Cordis` loader resolves the correct version of a package, prioritizing the Desktop-bundled version when necessary (e.g., for the `dsh-plugin-desktop` itself).

*   **`findOverlayPackage`**: Determines if a package should be loaded from the `app.asar` (install) or the user's `profile` [dsh-plugin-desktop/src/module-resolution.ts:79-82]().
*   **ESM Hooks**: Uses `node:module.registerHooks` to intercept `import` calls and redirect them to the physical `unpackedAsarPath` when appropriate [dsh-plugin-desktop/src/module-resolution.ts:91-131]().
*   **CJS Bridge**: Patches `Module._resolveFilename` to handle CommonJS requirements from the profile anchor [dsh-plugin-desktop/src/module-resolution.ts:60-87]().

**Sources:** [dsh-plugin-desktop/src/module-resolution.ts:1-141](), [dsh-plugin-desktop/src/packaged-runtime-path.ts:41-67]()

---

# Page: Windows-Specific Features

# Windows-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-15-windows-electron-acl-runner.i18n.yaml](.agents/notes/implemented/architecture/2026-08-15-windows-electron-acl-runner.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-15-windows-electron-acl-runner.md](.agents/notes/implemented/architecture/2026-08-15-windows-electron-acl-runner.md)
- [.agents/notes/implemented/architecture/2026-08-15-windows-electron-acl-runner.zh.md](.agents/notes/implemented/architecture/2026-08-15-windows-electron-acl-runner.zh.md)
- [.agents/notes/implemented/architecture/2026-08-15-windows-local-nsis-installer.i18n.yaml](.agents/notes/implemented/architecture/2026-08-15-windows-local-nsis-installer.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-15-windows-local-nsis-installer.md](.agents/notes/implemented/architecture/2026-08-15-windows-local-nsis-installer.md)
- [.agents/notes/implemented/architecture/2026-08-15-windows-local-nsis-installer.zh.md](.agents/notes/implemented/architecture/2026-08-15-windows-local-nsis-installer.zh.md)
- [.gitattributes](.gitattributes)
- [dsh-plugin-desktop/scripts/package-mac.ts](dsh-plugin-desktop/scripts/package-mac.ts)
- [dsh-plugin-desktop/scripts/package-win-portable.ts](dsh-plugin-desktop/scripts/package-win-portable.ts)
- [dsh-plugin-desktop/scripts/package-win.ts](dsh-plugin-desktop/scripts/package-win.ts)
- [dsh-plugin-desktop/scripts/verify-win-installer.ts](dsh-plugin-desktop/scripts/verify-win-installer.ts)
- [dsh-plugin-desktop/scripts/verify-win-portable.ts](dsh-plugin-desktop/scripts/verify-win-portable.ts)
- [dsh-plugin-desktop/src/update-download.ts](dsh-plugin-desktop/src/update-download.ts)
- [dsh-plugin-desktop/src/windows-acl-runner.ts](dsh-plugin-desktop/src/windows-acl-runner.ts)
- [dsh-plugin-desktop/src/windows-agent-presets.ts](dsh-plugin-desktop/src/windows-agent-presets.ts)
- [dsh-plugin-desktop/src/windows-pwsh-sandbox.ts](dsh-plugin-desktop/src/windows-pwsh-sandbox.ts)
- [dsh-plugin-desktop/src/windows-volume-diagnostics.ts](dsh-plugin-desktop/src/windows-volume-diagnostics.ts)
- [dsh-plugin-desktop/tests/package-mac.spec.ts](dsh-plugin-desktop/tests/package-mac.spec.ts)
- [dsh-plugin-desktop/tests/package-win.spec.ts](dsh-plugin-desktop/tests/package-win.spec.ts)
- [dsh-plugin-desktop/tests/update-download.spec.ts](dsh-plugin-desktop/tests/update-download.spec.ts)
- [dsh-plugin-desktop/tests/verify-win-portable.spec.ts](dsh-plugin-desktop/tests/verify-win-portable.spec.ts)
- [dsh-plugin-desktop/tests/windows-agent-presets.spec.ts](dsh-plugin-desktop/tests/windows-agent-presets.spec.ts)
- [dsh-plugin-desktop/tests/windows-pwsh-sandbox.spec.ts](dsh-plugin-desktop/tests/windows-pwsh-sandbox.spec.ts)
- [dsh-plugin-desktop/tests/windows-volume-diagnostics.spec.ts](dsh-plugin-desktop/tests/windows-volume-diagnostics.spec.ts)

</details>



DSH Desktop includes specialized subsystems to handle Windows-specific security models (ACLs), shell environments (PowerShell), and hardware constraints. This page documents the implementation of the Windows PowerShell sandbox, the ACL runner adaptation for Electron, volume diagnostics, and the Windows-native packaging pipeline.

## PowerShell Sandbox & ACL Runner

Windows execution requires specific handling for Access Control Lists (ACLs) and PowerShell path resolution. The `dsh-plugin-desktop` workspace provides an adapter for the upstream `@deepseek-ai/dsh-pwsh-sandbox`.

### DesktopWindowsPwshSandbox
The `DesktopWindowsPwshSandbox` class extends the standard sandbox to ensure that stable system PowerShell locations are preferred over potentially unstable portable runtimes found in the user's `PATH` [dsh-plugin-desktop/src/windows-pwsh-sandbox.ts:96-99]().

*   **Path Selection**: It searches for `pwsh.exe` (PowerShell 7) in `Program Files` first, falling back to the legacy `powershell.exe` in `System32` [dsh-plugin-desktop/src/windows-pwsh-sandbox.ts:37-50]().
*   **Electron Adaptation**: When running inside Electron, the sandbox must bridge the gap between Electron's main process and the Node.js-based ACL runner.

### Windows ACL Runner & Trampoline
The ACL runner (`@deepseek-ai/dsh-sandbox-windows-acl/runner`) requires a Node.js environment to execute. Since the DSH Desktop executable is an Electron binary, it uses the `ELECTRON_RUN_AS_NODE` environment variable to switch modes [dsh-plugin-desktop/src/windows-pwsh-sandbox.ts:88-92]().

1.  **Adaptation**: The `adaptWindowsAclExecution` function rewrites the `argv` to insert a desktop-owned trampoline (`windows-acl-runner.js`) [dsh-plugin-desktop/src/windows-pwsh-sandbox.ts:71-93]().
2.  **Trampoline**: The trampoline ensures the runner is invoked correctly under Electron's Node mode, isolating the runner's environment from the Host's environment [dsh-plugin-desktop/src/windows-pwsh-sandbox.ts:24-25]().

#### Data Flow: Windows ACL Execution
Title: Windows ACL Execution Flow
```mermaid
graph TD
    subgraph "Host Space (Electron)"
        A["DesktopWindowsPwshSandbox"] --> B["adaptWindowsAclExecution"]
    end

    subgraph "Process Execution"
        B --> C["process.execPath (Electron.exe)"]
        C --> D["ELECTRON_RUN_AS_NODE=1"]
        D --> E["windows-acl-runner.js (Trampoline)"]
        E --> F["@deepseek-ai/dsh-sandbox-windows-acl/runner"]
    end

    subgraph "Sandbox Space"
        F --> G["pwsh.exe (Confined)"]
    end
```
**Sources:** [dsh-plugin-desktop/src/windows-pwsh-sandbox.ts:71-120]()

---

## Windows Volume Diagnostics

To ensure plugin stability and security, DSH Desktop inspects the filesystem characteristics of the workspace and home directories.

*   **Requirements**: The system strongly prefers **NTFS** or **ReFS** volumes because they support the mandatory ACL-based sandbox [dsh-plugin-desktop/tests/windows-volume-diagnostics.spec.ts:31-41]().
*   **Warnings**: The `diagnoseWindowsVolumes` function flags volumes using **exFAT** or **FAT32** as concerns because they lack NTFS-style ACL support [dsh-plugin-desktop/tests/windows-volume-diagnostics.spec.ts:44-54]().
*   **Removable Drives**: Fixed drives (Drive Type 3) are allowed, while removable drives (Drive Type 2) trigger a confirmation requirement to prevent data loss or sandbox escapes if the drive is disconnected [dsh-plugin-desktop/tests/windows-volume-diagnostics.spec.ts:56-65]().

| Action | Condition | Reason |
| :--- | :--- | :--- |
| `allow` | NTFS/ReFS + Fixed Drive | Full sandbox support. |
| `confirm` | NTFS + Removable Drive | ACLs supported but drive stability is low. |
| `block` | exFAT/FAT32 | No ACL support; sandbox cannot be enforced. |
| `block` | Unknown/Error | Cannot verify security invariants. |

**Sources:** [dsh-plugin-desktop/tests/windows-volume-diagnostics.spec.ts:68-113]()

---

## Windows Agent Presets

The `WindowsAgentPresets` class acts as a guard for agent configurations that rely on POSIX-specific features like PTY inspection or Bash scripts.

*   **Unsupported Presets**: The `minimal` preset, which utilizes a persistent Bash terminal, is hidden from discovery on Windows [dsh-plugin-desktop/src/windows-agent-presets.ts:11-25]().
*   **Safe Fallback**: If a session is initialized with an unsupported preset, the system automatically falls back to the `standard` preset, which uses the PowerShell toolchain [dsh-plugin-desktop/src/windows-agent-presets.ts:14-21]().

**Sources:** [dsh-plugin-desktop/src/windows-agent-presets.ts:17-45]()

---

## Packaging and Distribution

DSH Desktop provides two primary Windows distribution formats: an **NSIS Installer** and a **Portable ZIP Archive**.

### NSIS Installer Packaging
The packaging process is managed by `package-win.ts` and uses `electron-builder`.

1.  **Preflight**: The `assertWindowsPackageHost` function enforces that builds occur on a native Windows x64 host using Node 22.19+ or 24.x [dsh-plugin-desktop/scripts/package-win.ts:104-119]().
2.  **Sanitization**: All Windows signing secrets (e.g., `CSC_LINK`, `WIN_CSC_KEY_PASSWORD`) are stripped from the environment for unsigned CI builds to prevent accidental credential leakage [dsh-plugin-desktop/scripts/package-win.ts:55-64]().
3.  **Build**: Invokes `electron-builder` with the `--win nsis` target and `--config.win.signExecutable=false` [dsh-plugin-desktop/scripts/package-win.ts:146-163]().
4.  **Verification**: Runs `verify-win-installer.ts` to ensure the generated `.exe` is valid [dsh-plugin-desktop/scripts/package-win.ts:164-169]().

### Portable Archive
The portable build follows a similar pipeline but targets `zip` instead of `nsis` [dsh-plugin-desktop/tests/package-win.spec.ts:90-116](). It is verified by `verify-win-portable.ts`.

#### Installer Verification Logic
Title: Windows Artifact Packaging & Verification
```mermaid
graph LR
    subgraph "Scripts Space"
        PWS["package-win.ts"]
        VWI["verify-win-installer.ts"]
        VWP["verify-win-portable.ts"]
    end

    subgraph "External Tools"
        EB["electron-builder CLI"]
        NSIS["NSIS Compiler"]
    end

    PWS -- "calls" --> EB
    EB -- "generates" --> NSIS
    NSIS -- "produces" --> EXE[".exe Installer"]
    EB -- "produces" --> ZIP[".zip Portable"]
    
    EXE -- "input to" --> VWI
    ZIP -- "input to" --> VWP
```
**Sources:** [dsh-plugin-desktop/scripts/package-win.ts:122-170](), [dsh-plugin-desktop/tests/package-win.spec.ts:41-88]()

---

## Update System Integration

Windows updates are delivered via the `https://www.dshdesktop.cn/api/downloads/windows` endpoint [dsh-plugin-desktop/src/update-download.ts:15]().

*   **Validation**: Downloaded Windows executables are validated for `MZ` and `PE` headers to ensure they are valid Windows binaries before being moved to the final destination [dsh-plugin-desktop/src/update-download.ts:78-80](), [dsh-plugin-desktop/tests/update-download.spec.ts:104-120]().
*   **Atomic Write**: The system uses `writeFileAtomic` to prevent corrupted installer files if the download is interrupted [dsh-plugin-desktop/src/update-download.ts:6]().
*   **NSIS Flag**: When the installer is launched by the update system, it typically includes the `--updated` flag to signal a background update completion.

**Sources:** [dsh-plugin-desktop/src/update-download.ts:104-156](), [dsh-plugin-desktop/tests/update-download.spec.ts:36-42]()

---

# Page: Community Market (dsh-community-market)

# Community Market (dsh-community-market)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsh-community-market/README.i18n.yaml](dsh-community-market/README.i18n.yaml)
- [dsh-community-market/README.md](dsh-community-market/README.md)
- [dsh-community-market/README.zh.md](dsh-community-market/README.zh.md)
- [dsh-community-market/SECURITY.i18n.yaml](dsh-community-market/SECURITY.i18n.yaml)
- [dsh-community-market/SECURITY.md](dsh-community-market/SECURITY.md)
- [dsh-community-market/SECURITY.zh.md](dsh-community-market/SECURITY.zh.md)
- [dsh-community-market/docs/market-shell.i18n.yaml](dsh-community-market/docs/market-shell.i18n.yaml)
- [dsh-community-market/docs/market-shell.md](dsh-community-market/docs/market-shell.md)
- [dsh-community-market/docs/market-shell.zh.md](dsh-community-market/docs/market-shell.zh.md)
- [dsh-community-market/package.json](dsh-community-market/package.json)
- [dsh-community-market/scripts/verify-client-loader.mjs](dsh-community-market/scripts/verify-client-loader.mjs)
- [patches/app-builder-lib@26.15.7.patch](patches/app-builder-lib@26.15.7.patch)
- [yarn.lock](yarn.lock)

</details>



The **Community Market** is the built-in plugin discovery and management subsystem for DSH Desktop. It provides a sandboxed environment for users to discover community-contributed plugins and perform managed installations into the active desktop profile [dsh-community-market/README.md:5-7]().

## Purpose and Scope
The market acts as a "product shell" around existing DSH capabilities. It does not define new plugin formats or package managers; instead, it orchestrates standard npm operations through a secure, recoverable boundary [dsh-community-market/docs/market-shell.md:7-8]().

Key architectural invariants include:
*   **Read-Only Discovery**: Browsing a catalog never triggers an installation or executes remote code [dsh-community-market/README.md:40-41]().
*   **Source Isolation**: Users can save multiple sources but browse exactly one at a time. Every source is isolated behind a reviewed or standard adapter [dsh-community-market/README.md:20-22]().
*   **Managed Operations**: Installations are limited to exact, stable npm versions and are protected by a Write-Ahead Log (WAL) for startup recovery [dsh-community-market/SECURITY.md:13-19]().

## Architecture Layers

The marketplace is divided into three primary layers that bridge the sandboxed Renderer to the privileged Host environment.

### 1. Market Client (UI)
The client-side implementation provides the user interface within the Desktop's settings and sidebar. It consumes normalized data from the Host and manages the user's "browsing session" (search, filtering, and pagination).
*   **Entry Points**: Injected into `dsh-client-ui-settings` and `dsh-client-ui-sidebar` [dsh-community-market/package.json:39-49]().
*   **Key Views**: Discover, Installable, Installed, and Sources [dsh-community-market/README.md:11-17]().
*   **For details, see [Market Client UI](#4.1)**.

### 2. Market Host (Routes & Services)
The Host layer manages catalog I/O, source persistence, and the normalization of remote data. It acts as a gatekeeper, ensuring that no raw HTML, scripts, or provider-supplied commands reach the UI.
*   **Catalog Service**: Orchestrates fetching and indexing from providers like **1024Store** and **dshfind** [dsh-community-market/README.md:30-34]().
*   **Adapters**: Convert heterogeneous provider APIs into a unified internal schema [dsh-community-market/docs/market-shell.md:56-61]().
*   **For details, see [Market Host Routes & Catalog Service](#4.2)**.

### 3. Install Lifecycle & Contracts
This layer handles the "Two-Step Handshake" (Preview → Execute) for plugin modifications. It integrates with `desktopPnpm` to perform atomic workspace updates and `desktopProfiles` to ensure changes only affect the active profile.
*   **Contracts**: Strict JSON schemas (validated via `ajv`) define the boundary between Host and Client [dsh-community-market/package.json:74-75]().
*   **Recovery**: Uses a configuration-level snapshot of `package.json` and lockfiles to recover from failed plugin starts [dsh-community-market/docs/market-shell.md:128-130]().
*   **For details, see [Plugin Install Lifecycle & Contracts](#4.3)**.

## System Interaction Diagram

This diagram illustrates how the Market subsystem bridges the "Natural Language" user intent to the "Code Entity" operations.

### Market Operation Flow
```mermaid
graph TD
    subgraph "Renderer (Client Space)"
        UI["MarketSettingsTab"] -- "User Clicks Card" --> UI_Preview["previewMarketOperation"]
        UI_Preview -- "User Confirms" --> UI_Exec["executeMarketOperation"]
    end

    subgraph "Host (Privileged Space)"
        Routes["/api/community-market/*"]
        Catalog["CatalogService"]
        Adapter["SourceAdapter (e.g., 1024Store)"]
        Pnpm["desktopPnpm.installPlugin"]
        Snapshot["InstallRecoveryStore"]
    end

    UI -- "GET /api/community-market/catalog" --> Routes
    Routes --> Catalog
    Catalog --> Adapter
    
    UI_Preview -- "POST /preview" --> Routes
    Routes -- "Verify npm Registry" --> Pnpm
    
    UI_Exec -- "POST /execute" --> Routes
    Routes -- "1. Snapshot" --> Snapshot
    Routes -- "2. Atomic Add" --> Pnpm
    Pnpm -- "Update" --> Profile["active-profile/package.json"]
```
**Sources:** [dsh-community-market/docs/market-shell.md:33-44](), [dsh-community-market/README.md:18-18](), [dsh-community-market/docs/market-shell.md:117-124]()

## Data Normalization Boundary

The Market Host ensures that remote, untrusted provider data is transformed into a safe, internal representation before reaching the UI.

| Entity in Code | Role | Constraint |
| :--- | :--- | :--- |
| `CatalogSource` | Persisted user source config | HTTPS only, no credentials allowed [dsh-community-market/SECURITY.md:37-39]() |
| `CatalogProviderPage` | Raw data from remote API | Must pass AJV schema validation [dsh-community-market/package.json:74-75]() |
| `MarketInstallReceipt` | Local proof of Market ownership | Used to identify which bundles can be uninstalled [dsh-community-market/README.md:15-15]() |
| `DesktopInstallRecoveryStore` | WAL for plugin operations | Stores snapshots of `package.json`, `pnpm-lock.yaml` [dsh-community-market/docs/market-shell.md:128-130]() |

### Code Entity Mapping
```mermaid
classDiagram
    class CatalogService {
        +readMarketCatalog()
        +readMarketState()
        +mutateMarketSource()
    }
    class SourceAdapter {
        <<interface>>
        +normalize(raw)
    }
    class InstallService {
        +previewMarketOperation()
        +executeMarketOperation()
    }
    class desktopPnpm {
        +installPlugin()
        +rollback()
    }

    CatalogService --> SourceAdapter : "Uses"
    InstallService --> desktopPnpm : "Orchestrates"
    InstallService --> CatalogService : "Validates against"
```
**Sources:** [dsh-community-market/package.json:23-37](), [dsh-community-market/docs/market-shell.md:46-48](), [dsh-community-market/docs/market-shell.md:117-122]()

---

# Page: Market Client UI

# Market Client UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsh-community-market/src/api-types.ts](dsh-community-market/src/api-types.ts)
- [dsh-community-market/src/client/MarketOverlay.tsx](dsh-community-market/src/client/MarketOverlay.tsx)
- [dsh-community-market/src/client/MarketSettingsTab.tsx](dsh-community-market/src/client/MarketSettingsTab.tsx)
- [dsh-community-market/src/client/locales.ts](dsh-community-market/src/client/locales.ts)
- [dsh-community-market/src/client/styles.ts](dsh-community-market/src/client/styles.ts)
- [dsh-community-market/tests/browser-plugin.spec.ts](dsh-community-market/tests/browser-plugin.spec.ts)
- [dsh-community-market/tests/client-api.spec.ts](dsh-community-market/tests/client-api.spec.ts)
- [dsh-community-market/tests/client-launcher.spec.tsx](dsh-community-market/tests/client-launcher.spec.tsx)
- [dsh-community-market/tests/client-overlay.spec.tsx](dsh-community-market/tests/client-overlay.spec.tsx)
- [dsh-community-market/tests/market-settings-tab.spec.tsx](dsh-community-market/tests/market-settings-tab.spec.tsx)
- [dsh-community-market/tests/standard-http.spec.ts](dsh-community-market/tests/standard-http.spec.ts)
- [dsh-community-market/tests/style-modules.d.ts](dsh-community-market/tests/style-modules.d.ts)

</details>



The **Market Client UI** provides the user interface for discovering, installing, and managing community plugins within DSH Desktop. It is implemented as a set of React components that interface with the Host's Market API to perform operations on the local profile's plugin inventory.

## Architecture Overview

The UI is divided into two primary entry points: a settings tab for deep management and an overlay for quick discovery. Both utilize the `MarketSurface` core logic to maintain state and handle data fetching.

### Key Components

| Component | Role | Source |
| :--- | :--- | :--- |
| `MarketSettingsTab` | The primary management interface registered in the "Plugins" section of settings. | [dsh-community-market/src/client/MarketSettingsTab.tsx:165-171]() |
| `MarketOverlay` | A modal-based discovery surface accessible via the sidebar launcher. | [dsh-community-market/src/client/MarketOverlay.tsx:16-63]() |
| `MarketLauncher` | The sidebar icon that controls the visibility of the `MarketOverlay`. | [dsh-community-market/tests/client-launcher.spec.tsx:8-9]() |
| `MarketSurface` | Shared internal component containing the view switching and catalog rendering logic. | [dsh-community-market/src/client/MarketSettingsTab.tsx:172-177]() |

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how user actions in the UI map to specific API calls and state transitions.

**Market Operation Handshake**
```mermaid
sequenceDiagram
    participant U as User (UI)
    participant C as MarketSurface (Client)
    participant A as client/api.ts
    participant H as Market Host (API)

    U->>C: Clicks "Install"
    C->>A: previewMarketOperation(req)
    A->>H: POST /api/community-market/operations/preview
    H-->>A: MarketOperationPreviewResponse
    A-->>C: Show Confirmation Modal
    U->>C: Clicks "Confirm Install"
    C->>A: executeMarketOperation(previewId)
    A->>H: POST /api/community-market/operations/execute
    H-->>A: MarketOperationExecuteResponse (restartToken)
    A-->>C: Show Restart Prompt
```
Sources: [dsh-community-market/src/client/MarketSettingsTab.tsx:41-51](), [dsh-community-market/src/api-types.ts:159-213](), [dsh-community-market/tests/client-api.spec.ts:103-117]()

## Navigation Views

The Market Client supports four distinct views, defined by the `MarketView` type: `discover`, `installable`, `installed`, and `sources` [dsh-community-market/src/client/MarketSettingsTab.tsx:54]().

### 1. Discover View
The landing page for the market. It fetches the catalog from the currently selected source using `readMarketCatalog` [dsh-community-market/src/client/api.js:45]().
- **Pagination**: Uses an opaque cursor returned by the Host to load more items via `readMoreMarketCatalog` [dsh-community-market/src/client/api.js:49]().
- **Filtering**: Supports keyword search (`q`) and category filtering [dsh-community-market/tests/client-api.spec.ts:30-41]().

### 2. Installable View
Filters the current source for items that DSH Desktop has verified as automatically installable.
- Calls `readMarketInstallable` [dsh-community-market/src/client/api.js:46]().
- Displays metadata such as `scannedAt` and `cacheStatus` (fresh vs. cached) [dsh-community-market/src/api-types.ts:78-83]().

### 3. Installed View
Displays the current profile's inventory reconciliation.
- Calls `readMarketInstallations` [dsh-community-market/src/client/api.js:47]().
- **Inventory Kinds**:
    - `managed`: Installed via Market; supports `uninstall` [dsh-community-market/src/api-types.ts:113-121]().
    - `external`: Manually added; supports `disable`/`enable` via opaque `bundleId` [dsh-community-market/src/api-types.ts:122-137]().
    - `immutable`: Core components; read-only [dsh-community-market/src/api-types.ts:138-143]().

### 4. Sources View
Allows users to manage catalog providers.
- Supports `add-builtin`, `add-standard` (via URL), `select`, `move` (ordering), and `remove` [dsh-community-market/src/api-types.ts:89-94]().
- Mutates state via `mutateMarketSource` [dsh-community-market/src/client/api.js:42]().

Sources: [dsh-community-market/src/client/MarketSettingsTab.tsx:54-55](), [dsh-community-market/src/api-types.ts:111-143](), [dsh-community-market/tests/client-api.spec.ts:23-72]()

## Install Lifecycle: Preview → Execute

To ensure safety and idempotency, plugin mutations follow a two-step handshake.

1.  **Preview Phase**: The client sends a `MarketOperationPreviewRequest`. The Host verifies the package availability and returns a `MarketOperationPreviewResponse` containing a `previewId` and an expiration timestamp [dsh-community-market/src/api-types.ts:181-189]().
2.  **Confirmation UI**: The client displays a modal showing the exact package name, version, and profile target [dsh-community-market/src/client/locales.ts:82-89]().
3.  **Execution Phase**: The client sends the `previewId` to the `execute` endpoint. On success, the Host returns a `restartToken` [dsh-community-market/src/api-types.ts:191-213]().

Sources: [dsh-community-market/src/api-types.ts:159-213](), [dsh-community-market/src/client/locales.ts:82-97]()

## Error Handling & Resilience

The UI implements specific handlers for various failure modes:

*   **503 Service Unavailable**: Detected via `isDesktopUnavailable`. Occurs if the Host process is restarting or unreachable [dsh-community-market/src/client/MarketSettingsTab.tsx:117-122]().
*   **Catalog Failures**: Mapped to `MarketCatalogErrorCode` (timeout, invalid response, unavailable). The UI provides source-specific error messages [dsh-community-market/src/client/MarketSettingsTab.tsx:130-144]().
*   **Partial Failures**: If a source refresh fails, the UI may show "Stale" results from the last successful load [dsh-community-market/src/client/locales.ts:26-27]().
*   **Inventory Reconciliation**: If multiple installations of the same package exist, the UI uses `matchingInstallation` logic to determine which record (managed vs external) takes precedence for UI actions [dsh-community-market/src/client/MarketSettingsTab.tsx:95-115]().

Sources: [dsh-community-market/src/client/MarketSettingsTab.tsx:95-144](), [dsh-community-market/src/api-types.ts:73-77]()

## CSS Modal Size Contracts

The Market UI enforces a set of CSS size contracts for its various modal states to ensure consistent presentation across presentation modes.

| CSS Class | Target Width | Usage |
| :--- | :--- | :--- |
| `.dshMarketWideModal` | `min(800px, calc(100vw - 48px))` | Main discovery and detail views. |
| `.dshMarketConfirmModal` | `min(600px, calc(100vw - 48px))` | Install/Uninstall confirmation. |
| `.dshMarketSourceModal` | `min(600px, calc(100vw - 48px))` | Adding/Editing catalog sources. |
| `.dshMarketStatusModal` | `min(480px, calc(100vw - 48px))` | Success/Restart required prompts. |

**CSS Structure**
```mermaid
graph TD
    subgraph "Styles (styles.ts)"
        ROOT[".dshMarketRoot"] --> GRID[".dshMarketGrid"]
        GRID --> CARD[".dshMarketCard"]
        ROOT --> OVERLAY[".dshMarketOverlayPanel"]
    end
    
    subgraph "Modal Contracts"
        OVERLAY -- "Large" --> WIDE[".dshMarketWideModal"]
        WIDE -- "Small" --> CONFIRM[".dshMarketConfirmModal"]
        CONFIRM -- "Tiny" --> STATUS[".dshMarketStatusModal"]
    end
```
Sources: [dsh-community-market/src/client/styles.ts:4-134](), [dsh-community-market/tests/browser-plugin.spec.ts:119-124]()

---

# Page: Market Host Routes & Catalog Service

# Market Host Routes & Catalog Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsh-community-market/docs/catalog-provider-contract.i18n.yaml](dsh-community-market/docs/catalog-provider-contract.i18n.yaml)
- [dsh-community-market/docs/catalog-provider-contract.md](dsh-community-market/docs/catalog-provider-contract.md)
- [dsh-community-market/docs/catalog-provider-contract.zh.md](dsh-community-market/docs/catalog-provider-contract.zh.md)
- [dsh-community-market/src/adapters/dsh-1024store.ts](dsh-community-market/src/adapters/dsh-1024store.ts)
- [dsh-community-market/src/adapters/dshfind.ts](dsh-community-market/src/adapters/dshfind.ts)
- [dsh-community-market/src/catalog/service.ts](dsh-community-market/src/catalog/service.ts)
- [dsh-community-market/src/catalog/source-store.ts](dsh-community-market/src/catalog/source-store.ts)
- [dsh-community-market/src/contracts/types.ts](dsh-community-market/src/contracts/types.ts)
- [dsh-community-market/src/host/routes.ts](dsh-community-market/src/host/routes.ts)
- [dsh-community-market/src/network/restricted-http.ts](dsh-community-market/src/network/restricted-http.ts)
- [dsh-community-market/tests/dshfind-adapter.spec.ts](dsh-community-market/tests/dshfind-adapter.spec.ts)
- [dsh-community-market/tests/host-routes.spec.ts](dsh-community-market/tests/host-routes.spec.ts)
- [dsh-community-market/tests/install-target-adapter.spec.ts](dsh-community-market/tests/install-target-adapter.spec.ts)
- [dsh-community-market/tests/market-runtime.spec.ts](dsh-community-market/tests/market-runtime.spec.ts)
- [dsh-community-market/tests/media-service.spec.ts](dsh-community-market/tests/media-service.spec.ts)

</details>



The Community Market subsystem provides a secure, sandboxed environment for discovering and installing plugins. The Host-side architecture is centered around the `CatalogService`, which aggregates plugin metadata from multiple sources (built-in or user-added) while maintaining strict network and data-safety boundaries.

## 1. Market Host Routes

The Market Host exposes a set of HTTP routes via the `registerMarketRoutes` function [dsh-community-market/src/host/routes.ts:140-140](). These routes bridge the sandboxed Renderer to the `CatalogService` and `MarketInstallService`.

### Route Definitions
| Route | Method | Description |
| :--- | :--- | :--- |
| `/api/community-market/state` | `GET` | Returns current source registrations and built-in provider metadata [dsh-community-market/src/host/routes.ts:82-82](). |
| `/api/community-market/sources` | `POST` | Mutates the source list (add, remove, enable/disable, reorder) [dsh-community-market/src/host/routes.ts:83-83](). |
| `/api/community-market/catalog` | `GET` | Fetches and searches plugin entries from the selected source [dsh-community-market/src/host/routes.ts:84-84](). |
| `/api/community-market/assets` | `GET` | Resolves opaque asset references to normalized images [dsh-community-market/src/host/routes.ts:86-86](). |
| `/api/community-market/operations/preview` | `POST` | Previews a plugin operation (install/uninstall) [dsh-community-market/src/host/routes.ts:90-90](). |
| `/api/community-market/operations/execute` | `POST` | Executes a confirmed plugin operation [dsh-community-market/src/host/routes.ts:91-91](). |

### Security & Validation
All incoming requests are subject to strict validation:
*   **Origin Control**: Mutation and execution routes are restricted to the local web server origin [dsh-community-market/tests/host-routes.spec.ts:53-62]().
*   **Body Limits**: Request bodies are capped at 16 KiB to prevent DoS [dsh-community-market/src/host/routes.ts:92-92]().
*   **Schema Enforcement**: Data is validated using `schemastery` [dsh-community-market/src/host/routes.ts:43-80]().

**Sources:** [dsh-community-market/src/host/routes.ts:82-92](), [dsh-community-market/tests/host-routes.spec.ts:156-188]()

---

## 2. Catalog Service & Source Store

The `DefaultCatalogService` [dsh-community-market/src/catalog/service.ts:8-8]() is the core engine for fetching, caching, and searching plugin metadata.

### Data Flow: Catalog Request
The diagram below illustrates how a catalog request is processed from the UI to the network.

**Catalog Data Flow**
```mermaid
sequenceDiagram
    participant UI as "MarketClientUI"
    participant Route as "marketRoutes.catalog"
    participant Service as "DefaultCatalogService"
    participant Adapter as "CatalogAdapter (e.g., standardHttpAdapter)"
    participant Network as "RestrictedHttpClient"

    UI->>Route: GET /catalog?sourceRecordId=...&q=...
    Route->>Service: fetch(query, context)
    Service->>Adapter: fetch(query, context)
    Adapter->>Network: getJson(url)
    Network-->>Adapter: Raw JSON (Untrusted)
    Adapter->>Adapter: normalizeRepositoryIdentity()
    Adapter-->>Service: CatalogSnapshot (Normalized)
    Service->>Service: sortCatalogItems()
    Service-->>Route: MarketCatalogResponse
    Route-->>UI: JSON Response
```
**Sources:** [dsh-community-market/src/catalog/service.ts:106-142](), [dsh-community-market/src/host/routes.ts:208-250]()

### Source Persistence
The `SettingsCatalogSourceStore` [dsh-community-market/src/catalog/source-store.ts:9-9]() manages the persistence of `LocalSourceRecord` objects within the DSH settings system.
*   **Source Record ID**: A unique UUID generated by the Host for every registration [dsh-community-market/src/host/routes.ts:44-44]().
*   **Provenance**: Every item returned to the UI is tagged with a `sourceRecordId` to ensure the installation boundary can verify the data's origin [dsh-community-market/src/contracts/types.ts:99]().

---

## 3. Built-in Providers & Adapters

DSH Desktop includes specialized adapters for cooperating providers to handle non-standard API shapes and ensure security.

### Provider Comparison
| Provider | Adapter ID | Endpoint | Features |
| :--- | :--- | :--- | :--- |
| **DSH 1024Store** | `market.dsh-1024store-v1` | `deepseek1024.com` | Full catalog scan, reviewed npm targets [dsh-community-market/src/adapters/dsh-1024store.ts:7-11](). |
| **dshfind** | `market.dshfind-v1` | `api.dshfind.com` | Paged REST API, risk filtering, browse-only [dsh-community-market/src/adapters/dshfind.ts:7-11](). |
| **Standard HTTP** | `market.standard-http-v1` | User-defined | Implements the standard v1 contract [dsh-community-market/src/catalog/service.ts:58-58](). |

### Security Invariants in Adapters
1.  **Command Stripping**: Adapters like `dsh1024StoreAdapter` explicitly strip `installMethods` containing shell commands, projecting only reviewed npm package identities [dsh-community-market/src/adapters/dsh-1024store.ts:97-116]().
2.  **Origin Pining**: The `dshfindAdapter` rejects any redirect or response that deviates from the reviewed `DSHFIND_ORIGIN` [dsh-community-market/src/adapters/dshfind.ts:83-94]().
3.  **Item Limits**: To prevent memory exhaustion, adapters enforce a maximum of 10,000 items per catalog [dsh-community-market/src/adapters/dshfind.ts:15-16]().

**Sources:** [dsh-community-market/src/adapters/dsh-1024store.ts:97-116](), [dsh-community-market/src/adapters/dshfind.ts:83-112](), [dsh-community-market/tests/market-runtime.spec.ts:148-183]()

---

## 4. Restricted HTTP & Media Service

The market operates under a "Restricted HTTP" model to prevent data exfiltration and SSRF.

### Restricted HTTP Client
The `createRestrictedHttpClient` [dsh-community-market/src/network/restricted-http.ts:29-29]() provides:
*   **Hostname Allow-listing**: Only hostnames defined in the adapter or manifest are accessible.
*   **No Credentials**: Requests never include ambient cookies or authorization headers.
*   **Synthetic Proxy**: For built-in providers, a local synthetic proxy hostname is used to isolate traffic [dsh-community-market/src/host/routes.ts:98-111]().

### Media Service & Asset References
To prevent the Renderer from making arbitrary network requests for icons, the `MarketMediaService` [dsh-community-market/src/media/service.ts:38-38]() uses opaque references.

**Media Resolution Logic**
```mermaid
graph TD
    subgraph "Host Space"
        A["Adapter.fetch()"] --> B["MediaRegistry.register(remoteUrl)"]
        B --> C["Generate mktimg_UUID"]
        C --> D["Store in MarketMediaService"]
    end
    
    subgraph "Renderer Space"
        E["img src='/api/.../assets?ref=mktimg_UUID'"]
    end
    
    subgraph "Network & Processing"
        D --> F["RestrictedImageFetcher"]
        F --> G["Sharp Image Processing"]
        G --> H["128px Metadata-free PNG"]
    end
    
    E -- "Request" --> D
    H -- "Binary Stream" --> E
```

1.  **Registration**: Adapters register remote URLs and receive an `assetRef` (e.g., `mktimg_...`) [dsh-community-market/tests/media-service.spec.ts:28-32]().
2.  **Normalization**: Images are fetched and normalized using `sharp` to metadata-free 128x128 PNGs to prevent tracking and exploits [dsh-community-market/tests/media-service.spec.ts:38-69]().
3.  **Isolation**: The Renderer only sees the opaque reference and the local `/assets` route [dsh-community-market/src/host/routes.ts:86-86]().

**Sources:** [dsh-community-market/src/media/service.ts:38-38](), [dsh-community-market/tests/media-service.spec.ts:24-69](), [dsh-community-market/src/host/routes.ts:98-111]()

---

# Page: Plugin Install Lifecycle & Contracts

# Plugin Install Lifecycle & Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.yarn/patches/dshmarket-npm-1.17.1-d9fe6da08c.patch](.yarn/patches/dshmarket-npm-1.17.1-d9fe6da08c.patch)
- [dsh-community-market/docs/install-and-uninstall.i18n.yaml](dsh-community-market/docs/install-and-uninstall.i18n.yaml)
- [dsh-community-market/docs/install-and-uninstall.md](dsh-community-market/docs/install-and-uninstall.md)
- [dsh-community-market/docs/install-and-uninstall.zh.md](dsh-community-market/docs/install-and-uninstall.zh.md)
- [dsh-community-market/package.json](dsh-community-market/package.json)
- [dsh-community-market/scripts/verify-client-loader.mjs](dsh-community-market/scripts/verify-client-loader.mjs)
- [dsh-community-market/src/install/service.ts](dsh-community-market/src/install/service.ts)
- [dsh-community-market/tests/contracts.spec.ts](dsh-community-market/tests/contracts.spec.ts)
- [dsh-community-market/tests/market-install.spec.ts](dsh-community-market/tests/market-install.spec.ts)
- [dsh-plugin-desktop/src/desktop-market.ts](dsh-plugin-desktop/src/desktop-market.ts)
- [dsh-plugin-desktop/src/desktop-plugins.ts](dsh-plugin-desktop/src/desktop-plugins.ts)
- [dsh-plugin-desktop/src/pnpm.ts](dsh-plugin-desktop/src/pnpm.ts)
- [dsh-plugin-desktop/tests/desktop-market.spec.ts](dsh-plugin-desktop/tests/desktop-market.spec.ts)
- [dsh-plugin-desktop/tests/desktop-plugins.spec.ts](dsh-plugin-desktop/tests/desktop-plugins.spec.ts)
- [dsh-plugin-desktop/tests/dshmarket-compat.spec.ts](dsh-plugin-desktop/tests/dshmarket-compat.spec.ts)
- [dsh-plugin-desktop/tests/market-pnpm-integration.spec.ts](dsh-plugin-desktop/tests/market-pnpm-integration.spec.ts)
- [dsh-plugin-desktop/tests/pnpm.spec.ts](dsh-plugin-desktop/tests/pnpm.spec.ts)
- [patches/app-builder-lib@26.15.7.patch](patches/app-builder-lib@26.15.7.patch)
- [yarn.lock](yarn.lock)

</details>



The Plugin Install Lifecycle documents the multi-stage process for discovering, verifying, and installing third-party plugins within DSH Desktop. This system enforces a strict security boundary between the untrusted Community Market catalog and the local profile filesystem by using a two-step "Preview & Execute" handshake, a Write-Ahead Log (WAL) for startup recovery, and automated contract verification.

## 1. Managed Install Handshake

The installation process is split into two distinct phases to ensure that no network I/O or package manager execution occurs without explicit user consent based on verified data.

### 1.1. The Preview/Execute Flow
1.  **Preview Phase**: When a user selects a plugin in the `MarketClientUI`, the Host service (`MarketInstallService`) performs authoritative checks against the official npm registry. It verifies package identity, repository backlinks, and absence of lifecycle scripts [dsh-community-market/src/install/service.ts:156-161](). If successful, it returns a short-lived `MarketInstallPreview` [dsh-community-market/src/install/service.ts:72-80]().
2.  **Execute Phase**: The user confirms the installation. The client submits the `intent` token. The Host re-validates all mutable states (integrity, profile compatibility) and begins the physical installation via the `desktopPnpm` service [dsh-community-market/src/install/service.ts:92-94]().

### 1.2. Install Handshake Sequence
**Sequence: Handshake & Code Entity Mapping**
```mermaid
sequenceDiagram
    participant UI as "MarketClientUI (React)"
    participant Routes as "/api/community-market/previewMarketOperation"
    participant Service as "MarketInstallService"
    participant Registry as "npm Registry"
    participant Pnpm as "desktopPnpm Service"

    UI->>Routes: POST (sourceRecordId, itemId)
    Routes->>Service: previewMarketOperation()
    Service->>Registry: fetch package metadata
    Service-->>UI: MarketInstallPreview (intent, displayName, expiresAt)
    
    Note over UI: User clicks "Confirm"
    
    UI->>Routes: POST /executeMarketOperation (intent)
    Routes->>Service: executeMarketOperation()
    Service->>Pnpm: installPlugin(request)
    Pnpm-->>Service: MarketDesktopPnpmHandle
    Service-->>UI: MarketOperationResult (receipt, restartToken)
```
**Sources:** [dsh-community-market/src/install/service.ts:72-104](), [dsh-community-market/src/host/routes.js:22-22]().

## 2. Install Contracts & Schema Verification

DSH Desktop uses JSON Schema to define the contract between the Host and the Renderer. These types are generated at build time to ensure the client-side UI and host-side services remain in sync.

### 2.1. MarketInstallReceipt
Every successful managed installation generates a `MarketInstallReceipt`. This record is the source of truth for "Installed" status and is required for the "Uninstall" operation [dsh-community-market/src/install/service.ts:92-94]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `receiptId` | `string` | Opaque unique identifier for the transaction. |
| `packageName` | `string` | The exact npm package name. |
| `packageVersion`| `string` | The exact SemVer version installed. |
| `integrity` | `string` | SHA-512 hash of the tarball verified during install. |
| `installedAt` | `string` | ISO timestamp of the operation. |

**Sources:** [dsh-community-market/src/install/service.ts:8-8](), [dsh-community-market/src/install/service.ts:92-94]().

### 2.2. Build-Time Enforcement
*   **`generate-contract-types.mjs`**: Generates TypeScript interfaces from JSON schemas using `ajv` to ensure runtime validation matches static types [dsh-community-market/package.json:66-66]().
*   **`verify-client-loader.mjs`**: A build gate that ensures the client-side entry points are correctly configured to receive the Market injection [dsh-community-market/package.json:70-70]().

## 3. The DesktopPnpm Boundary

The `MarketInstallService` does not call `pnpm` directly. Instead, it uses the `desktopPnpm` service, which manages the bundled `pnpm` runtime and enforces the recovery boundary.

### 3.1. Implementation Details
*   **Recovery Snapshots**: Before modifying the profile, the system snapshots `package.json`, `pnpm-lock.yaml`, and `pnpm-workspace.yaml` [dsh-plugin-desktop/src/pnpm.ts:13-14]().
*   **WAL (Write-Ahead Log)**: An `install-recovery` record is written to a private state file before the operation begins [dsh-plugin-desktop/src/pnpm.ts:45-46]().
*   **Execution**: The service spawns the bundled Electron-backed Node process with `ELECTRON_RUN_AS_NODE=1` and `npm_config_runtime=electron` to ensure native modules are compiled against the correct headers [dsh-plugin-desktop/src/pnpm.ts:31-36]().

**Entity Map: Pnpm Service Interaction**
```mermaid
graph TD
    subgraph Host_Process ["Host Process (Electron Main)"]
        MIS["MarketInstallService"]
        DP["desktopPnpm Service"]
        IRS["DesktopInstallRecoveryStore (WAL)"]
    end

    subgraph Child_Process ["Child Process (pnpm)"]
        CLI["dsh-cli / pnpm.mjs"]
    end

    MIS -- "1. Request Install" --> DP
    DP -- "2. Write WAL" --> IRS
    DP -- "3. Spawn (RunAsNode)" --> CLI
    CLI -- "4. Modify" --> Profile[("Profile Directory")]
    IRS -- "5. Reconcile on Startup" --> Profile
```
**Sources:** [dsh-plugin-desktop/src/pnpm.ts:92-115](), [dsh-plugin-desktop/src/pnpm.ts:24-51]().

## 4. Host Acceptance Criteria

The Host enforces a "Fail-Closed" policy. A plugin is only eligible for managed installation if it meets the following authoritative criteria:

1.  **Identity Match**: The registry must return a package name and version matching the catalog's normalized identity [dsh-community-market/src/install/service.ts:38-42]().
2.  **No Lifecycle Scripts**: The manifest must not contain `preinstall`, `install`, `postinstall`, or `prepare` scripts to prevent arbitrary code execution during the `pnpm add` phase [dsh-community-market/src/install/service.ts:26-26](), [dsh-community-market/src/install/service.ts:44-44]().
3.  **Runtime Compatibility**: Declared `engines` and `dependencies` must be compatible with the DSH Desktop runtime (Node.js 24.18.1, Cordis 4.0.1) [dsh-community-market/src/install/service.ts:28-30]().
4.  **Integrity**: The package must provide a valid SHA-512 integrity string [dsh-community-market/src/install/service.ts:205-210]().

**Sources:** [dsh-community-market/src/install/service.ts:26-30](), [dsh-community-market/src/install/service.ts:205-210]().

## 5. Manual Install Hints

If a plugin fails the managed installation criteria (e.g., it requires a custom build step or is not on npm), the UI provides a "Manual Install Hint" [dsh-community-market/src/install/manual.js:1-24]().
*   This hint is a reconstructed, display-only command based on the plugin's normalized identity [dsh-community-market/tests/market-install.spec.ts:23-23]().
*   It does **not** grant a `MarketInstallReceipt` and is not covered by the automatic startup recovery boundary [dsh-community-market/docs/install-and-uninstall.md:32-32]().

**Sources:** [dsh-community-market/src/install/manual.js:1-24](), [dsh-community-market/docs/install-and-uninstall.md:32-32]().

---

# Page: Plugin Development Guide

# Plugin Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plugin-development.en.md](docs/plugin-development.en.md)
- [docs/plugin-development.md](docs/plugin-development.md)
- [dsh-plugin-desktop/docs/plugin-services.i18n.yaml](dsh-plugin-desktop/docs/plugin-services.i18n.yaml)
- [dsh-plugin-desktop/docs/plugin-services.md](dsh-plugin-desktop/docs/plugin-services.md)
- [dsh-plugin-desktop/docs/plugin-services.zh.md](dsh-plugin-desktop/docs/plugin-services.zh.md)
- [dsh-plugin-desktop/src/client/desktop-settings-locales.ts](dsh-plugin-desktop/src/client/desktop-settings-locales.ts)
- [dsh-plugin-desktop/src/client/directory-picker.ts](dsh-plugin-desktop/src/client/directory-picker.ts)
- [dsh-plugin-desktop/src/client/workspace-folder-drop.ts](dsh-plugin-desktop/src/client/workspace-folder-drop.ts)
- [dsh-plugin-desktop/src/directory-picker-contract.ts](dsh-plugin-desktop/src/directory-picker-contract.ts)
- [dsh-plugin-desktop/src/directory-picker-route.ts](dsh-plugin-desktop/src/directory-picker-route.ts)
- [dsh-plugin-desktop/src/file-path-bridge-contract.ts](dsh-plugin-desktop/src/file-path-bridge-contract.ts)
- [dsh-plugin-desktop/src/preload.ts](dsh-plugin-desktop/src/preload.ts)
- [dsh-plugin-desktop/src/window-chrome.ts](dsh-plugin-desktop/src/window-chrome.ts)
- [dsh-plugin-desktop/src/workspace-admission.ts](dsh-plugin-desktop/src/workspace-admission.ts)
- [dsh-plugin-desktop/tests/client-directory-picker.spec.ts](dsh-plugin-desktop/tests/client-directory-picker.spec.ts)
- [dsh-plugin-desktop/tests/client-workspace-folder-drop.spec.ts](dsh-plugin-desktop/tests/client-workspace-folder-drop.spec.ts)
- [dsh-plugin-desktop/tests/directory-picker-route.spec.ts](dsh-plugin-desktop/tests/directory-picker-route.spec.ts)
- [dsh-plugin-desktop/tests/workspace-admission.spec.ts](dsh-plugin-desktop/tests/workspace-admission.spec.ts)

</details>



This guide describes the supported integration contracts for third-party plugin authors targeting DSH Desktop. DSH Desktop follows a "composition-first" philosophy where the desktop shell itself is an ordinary Cordis plugin, and third-party extensions should interact via stable service contracts rather than internal Electron APIs [docs/plugin-development.en.md:128-133]().

## Two-Layer Architecture

Plugins in DSH Desktop operate across two distinct layers: the **Host** (Electron main process) and the **Client** (Sandboxed Web renderer).

### Data Flow Overview

The following diagram illustrates how services are injected and how data flows between the native shell and the plugin environment.

**System Data Flow and Service Injection**
```mermaid
flowchart LR
  subgraph Electron["Electron Main Process (Native)"]
    Launcher["Launcher (Private)"]
    Native["Native Shell (Window/Tray/Terminal)"]
  end

  subgraph Host["Host Cordis Generation"]
    Profiles["desktopProfiles Service"]
    Pnpm["desktopPnpm Service"]
    ThirdPartyHost["Third-party Host Plugin"]
  end

  subgraph Renderer["Sandboxed Web Renderer"]
    Window["desktopWindow Service"]
    ThirdPartyClient["Third-party Client Module"]
  end

  Launcher -->|"Initializes"| Profiles
  Launcher -->|"Initializes"| Pnpm
  Native -.->|"Geometry Insets"| Window
  ThirdPartyHost -->|"Consumes"| Profiles
  ThirdPartyHost -->|"Consumes"| Pnpm
  ThirdPartyClient -->|"Consumes"| Window
  Host <-->|"Loopback HTTP/WS"| Renderer
```
Sources: [dsh-plugin-desktop/docs/plugin-services.md:9-41](), [docs/plugin-development.en.md:5-14]()

## Public Host Services

Host-side plugins can inject two primary services to interact with the Desktop environment. These services are available in the main process Cordis context.

### 1. `desktopProfiles`
Used to manage the DSH profile lifecycle. It provides the `current` profile name and directory, and allows requesting a restart into a different profile [dsh-plugin-desktop/docs/plugin-services.md:117-128]().
*   **Key Property**: `current` (contains `name` and `dir`) [dsh-plugin-desktop/docs/plugin-services.md:121-124]().
*   **Key Method**: `select(name: string)` triggers an Electron relaunch [dsh-plugin-desktop/docs/plugin-services.md:126-132]().

### 2. `desktopPnpm`
Provides a managed interface for `pnpm` operations within the active profile. It is the only supported way to perform plugin installations or updates programmatically [dsh-plugin-desktop/docs/plugin-services.md:136-170]().
*   **`runPlugin()`**: Executes `dsh plugin` commands [dsh-plugin-desktop/docs/plugin-services.md:141-145]().
*   **`installPlugin()`**: A recoverable installation path using a WAL-based receipt system [dsh-plugin-desktop/docs/plugin-services.md:157-166]().

For detailed method signatures and concurrency rules, see [Public Host Services (desktopProfiles & desktopPnpm)](#5.1).

## Public Client Service & UI Integration

Client-side plugins (Web modules) interact with the desktop environment via the `desktopWindow` service.

### `desktopWindow` Service
This service provides immutable facts about the native window's state, such as its platform, presentation mode, and safe area insets [dsh-plugin-desktop/docs/plugin-services.md:66-87]().

| Property | Description |
| :--- | :--- |
| `mode` | `compatibility`, `extended`, or `advanced` |
| `platform` | `darwin`, `win32`, or `linux` |
| `material` | The active backdrop (e.g., `mica`, `acrylic`, `transparent`) |
| `safeAreaInsets` | CSS pixel offsets for content positioning |

### UI Slots and Markers
*   **`desktop.titlebar.action`**: A list slot for adding buttons to the titlebar in compatibility/extended modes [dsh-plugin-desktop/docs/plugin-services.md:95]().
*   **Data Attributes**: Desktop marks the UI with `data-dsh-desktop-frame="titlebar"` and `data-dsh-desktop-content-viewport` to assist with CSS targeting [dsh-plugin-desktop/docs/plugin-services.md:96-97]().

For safe patterns and layout constants, see [Public Client Service (desktopWindow) & Slot API](#5.2).

## Injection Patterns

### Desktop-Only Plugins
Declare Desktop services as required in the `inject` array. The plugin will only load when these services are present [docs/plugin-development.en.md:20-29]().

### Cross-Environment Plugins
To support both DSH Desktop and the standard `dsh web` (CLI/Browser), use dynamic injection. Inject standard services (like `webServer`) first, then check for `desktopProfiles` at runtime [docs/plugin-development.en.md:67-89]().

**Dynamic Detection Pattern**
```ts
export const inject = ['loader']
export function apply(ctx: Context) {
  const profiles = ctx.get('desktopProfiles')
  if (profiles) {
    // Desktop-specific logic
    ctx.inject(['desktopPnpm'], (pnpm) => { /* ... */ })
  } else {
    // Standard DSH fallback
  }
}
```
Sources: [docs/plugin-development.en.md:71-89]()

## Stability Boundary

To ensure ecosystem stability, authors must adhere to the following boundaries:
*   **Do Not Use**: Raw Electron `BrowserWindow` APIs, `desktopRuntime` (internal adapter), or `desktopPnpmBootstrap` [docs/plugin-development.en.md:113-115]().
*   **Do Not Infer**: Never infer the profile directory from `process.argv` or `$DSH_HOME`; always use `desktopProfiles.current` [docs/plugin-development.en.md:91]().
*   **Interoperability**: Refer to the [DSH Community Fabric (Plugin Interoperability RFC)](#5.3) for the evolving standard on manifests and capabilities.

Sources: [docs/plugin-development.en.md:113-115](), [dsh-plugin-desktop/docs/plugin-services.md:5]()

---

# Page: Public Host Services (desktopProfiles & desktopPnpm)

# Public Host Services (desktopProfiles & desktopPnpm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.i18n.yaml](.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.md](.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.md)
- [.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.zh.md](.agents/notes/implemented/architecture/2026-08-15-desktop-profile-and-pnpm-services.zh.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-plugin-install-lifecycle-ownership.zh.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-workspace-admission-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-workspace-admission-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-workspace-admission-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-workspace-admission-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-workspace-admission-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-workspace-admission-ownership.zh.md)
- [dsh-plugin-desktop/docs/operation-reliability-matrix.yaml](dsh-plugin-desktop/docs/operation-reliability-matrix.yaml)
- [dsh-plugin-desktop/scripts/operation-reliability.mjs](dsh-plugin-desktop/scripts/operation-reliability.mjs)
- [dsh-plugin-desktop/scripts/operation-reliability.spec.mjs](dsh-plugin-desktop/scripts/operation-reliability.spec.mjs)
- [dsh-plugin-desktop/scripts/verify-operation-reliability.mjs](dsh-plugin-desktop/scripts/verify-operation-reliability.mjs)
- [dsh-plugin-desktop/src/install-recovery.ts](dsh-plugin-desktop/src/install-recovery.ts)
- [dsh-plugin-desktop/src/main.ts](dsh-plugin-desktop/src/main.ts)
- [dsh-plugin-desktop/src/profile-manager.ts](dsh-plugin-desktop/src/profile-manager.ts)
- [dsh-plugin-desktop/src/profile-service.ts](dsh-plugin-desktop/src/profile-service.ts)
- [dsh-plugin-desktop/src/profile.ts](dsh-plugin-desktop/src/profile.ts)
- [dsh-plugin-desktop/src/profiles.ts](dsh-plugin-desktop/src/profiles.ts)
- [dsh-plugin-desktop/src/tray-locale.ts](dsh-plugin-desktop/src/tray-locale.ts)
- [dsh-plugin-desktop/tests/install-recovery.spec.ts](dsh-plugin-desktop/tests/install-recovery.spec.ts)
- [dsh-plugin-desktop/tests/profile-manager.spec.ts](dsh-plugin-desktop/tests/profile-manager.spec.ts)
- [dsh-plugin-desktop/tests/profile-service.spec.ts](dsh-plugin-desktop/tests/profile-service.spec.ts)
- [dsh-plugin-desktop/tests/profile.spec.ts](dsh-plugin-desktop/tests/profile.spec.ts)
- [dsh-plugin-desktop/tests/profiles.spec.ts](dsh-plugin-desktop/tests/profiles.spec.ts)

</details>



The `desktopProfiles` and `desktopPnpm` services constitute the primary public API for Host-side plugins to interact with the DSH Desktop runtime environment. These services manage the lifecycle of user profiles, plugin installations, and the underlying pnpm-based workspace reconciliation.

## Desktop Profile Service (`desktopProfiles`)

The `DesktopProfileService` manages the discovery, creation, deletion, and selection of DSH profiles. In the desktop environment, a profile is considered "Web Capable" if it contains the necessary base and web-app bundles in the correct order `[dsh-plugin-desktop/src/profile-manager.ts:152-154]()`.

### Implementation & Data Flow
The service acts as a generation-scoped proxy to the launcher's profile management logic. Profile selection is an exclusive operation: once a selection is committed, it cannot be overwritten by a different concurrent request until the application restarts `[dsh-plugin-desktop/src/profile-service.ts:63-68]()`.

### Service Contract
The service is registered in the Cordis context as `ctx.desktopProfiles` `[dsh-plugin-desktop/src/profile-service.ts:31-34]()`.

| Method | Description | Constraints |
| :--- | :--- | :--- |
| `current` | Returns the `name` and `dir` of the active profile. | Immutable for the service lifetime `[dsh-plugin-desktop/src/profile-service.ts:83-83]()`. |
| `list()` | Returns a list of `DesktopProfileSummary` objects. | Scans `$DSH_HOME/profiles` `[dsh-plugin-desktop/src/profile-manager.ts:169-181]()`. |
| `create(name)` | Initializes a new profile from the `web` template. | Uses atomic rename to prevent partial initialization `[dsh-plugin-desktop/src/profile-manager.ts:190-210]()`. |
| `select(name)` | Persists the selection and requests a restart. | Serialized via `runExclusive` `[dsh-plugin-desktop/src/profile-service.ts:116-150]()`. |
| `delete(name)` | Removes an inactive profile directory. | Forbidden for the `active`, `pending`, or `lastKnownGood` profiles `[dsh-plugin-desktop/src/profile-manager.ts:229-239]()`. |

### Profile Selection Sequence
This diagram illustrates the transition between Natural Language Space (User Intent) and Code Entity Space (Service Methods).

```mermaid
sequenceDiagram
    participant U as User (UI/Terminal)
    participant S as DesktopProfileService
    participant M as profile-manager.ts
    participant R as DesktopRuntime (Electron)

    U->>S: select("work")
    S->>S: runExclusive("work")
    S->>M: persistSelection("work")
    Note over M: Updates profiles.json (pending: "work")
    M-->>S: OK
    S->>R: requestRestart()
    Note over R: Triggers Electron Relaunch
```
**Sources:** `[dsh-plugin-desktop/src/profile-service.ts:116-150]()`, `[dsh-plugin-desktop/src/profile-manager.ts:241-255]()`.

---

## Desktop Pnpm Service (`desktopPnpm`)

The `desktopPnpm` service provides a controlled interface for plugin installation and workspace management. It leverages a bundled `pnpm` binary and a Write-Ahead Log (WAL) to ensure that plugin operations do not leave the profile in a broken state.

### WAL-Based Install Recovery
Every plugin installation managed by the desktop is wrapped in a transaction managed by `DesktopInstallRecoveryStore`. This store maintains a `state.json` file in a private `plugin-install-recovery` directory `[dsh-plugin-desktop/src/install-recovery.ts:20-22]()`.

#### The Recovery Lifecycle
1.  **Prepared**: Pre-install hashes of `package.json`, `pnpm-lock.yaml`, and `pnpm-workspace.yaml` are recorded, and backups are created `[dsh-plugin-desktop/src/install-recovery.ts:52-52]()`.
2.  **Awaiting Restart**: The installation is complete, but the new configuration hasn't been verified by a successful boot `[dsh-plugin-desktop/src/install-recovery.ts:53-53]()`.
3.  **Verifying**: The next generation attempts to boot the profile.
4.  **Verified/Rolled-back**: Depending on the health check, the transaction is either cleared or the backups are restored `[dsh-plugin-desktop/src/install-recovery.ts:57-58]()`.

### Implementation Entities

```mermaid
classDiagram
    class DesktopPnpmService {
        +run(args)
        +installPlugin(pkg)
        +rollback()
    }
    class DesktopInstallRecoveryStore {
        +begin(input)
        +seal(transactionId)
        +claim()
        +restore()
    }
    class DesktopInstallRecoveryTransaction {
        +transactionId: string
        +phase: DesktopInstallRecoveryPhase
        +files: FileRecord[]
    }
    DesktopPnpmService --> DesktopInstallRecoveryStore : uses
    DesktopInstallRecoveryStore --> DesktopInstallRecoveryTransaction : persists
```
**Sources:** `[dsh-plugin-desktop/src/install-recovery.ts:49-112]()`.

### Concurrency and Reliability Rules
*   **Single Transaction**: Only one install recovery transaction can be active at a time. Attempts to `begin()` a second transaction will fail `[dsh-plugin-desktop/src/install-recovery.ts:146-146]()`.
*   **Atomic Restoration**: The `restore()` method uses atomic writes to replace the three critical workspace files from the `.before` backups `[dsh-plugin-desktop/src/install-recovery.ts:37-41]()`.
*   **Health Commitment**: A transaction is only "Verified" once the `DesktopStartupStateCommit` records a successful health check `[dsh-plugin-desktop/src/main.ts:83-83]()`.

### Recovery Status Mapping
If a startup fails, `routeDesktopStartupFailure` uses the WAL state to determine the recovery path `[dsh-plugin-desktop/src/main.ts:81-81]()`.

| Failure Reason | Recovery Action |
| :--- | :--- |
| `interrupted-install` | Prompt user to restore or retry in the Recovery Window `[dsh-plugin-desktop/src/install-recovery.ts:63-63]()`. |
| `startup-failed` | Trigger automatic rollback if a transaction is pending `[dsh-plugin-desktop/src/install-recovery.ts:64-64]()`. |
| `renderer-timeout` | Flag as a potential plugin conflict requiring manual intervention `[dsh-plugin-desktop/src/install-recovery.ts:67-67]()`. |

**Sources:** `[dsh-plugin-desktop/src/install-recovery.ts:61-69]()`, `[dsh-plugin-desktop/src/main.ts:114-122]()`.

---

# Page: Public Client Service (desktopWindow) & Slot API

# Public Client Service (desktopWindow) & Slot API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsh-plugin-desktop/src/client/AdvancedFrame.tsx](dsh-plugin-desktop/src/client/AdvancedFrame.tsx)
- [dsh-plugin-desktop/src/client/contracts.ts](dsh-plugin-desktop/src/client/contracts.ts)
- [dsh-plugin-desktop/src/client/environment.ts](dsh-plugin-desktop/src/client/environment.ts)
- [dsh-plugin-desktop/src/client/extended-styles.ts](dsh-plugin-desktop/src/client/extended-styles.ts)
- [dsh-plugin-desktop/src/client/index.ts](dsh-plugin-desktop/src/client/index.ts)
- [dsh-plugin-desktop/src/client/styles.ts](dsh-plugin-desktop/src/client/styles.ts)
- [dsh-plugin-desktop/src/client/window-service.ts](dsh-plugin-desktop/src/client/window-service.ts)
- [dsh-plugin-desktop/tests/client-environment.spec.ts](dsh-plugin-desktop/tests/client-environment.spec.ts)

</details>



The `dsh-plugin-desktop` client-side implementation provides a specialized environment for plugins running within the DSH Desktop Electron shell. This page documents the `desktopWindow` Cordis service, which exposes native window geometry and platform metadata, the custom Slot API for titlebar extensions, and the CSS/DOM integration patterns used to handle native window chrome across different presentation modes.

## 1. Desktop Window Service (`desktopWindow`)

The `desktopWindow` service is a generation-stable Cordis service provided to the client context [dsh-plugin-desktop/src/client/window-service.ts:97-103](). It allows plugins to adapt their UI to the specific constraints of the native shell, such as reserved areas for traffic lights (macOS) or caption buttons (Windows).

### Service Contract
The service implements the `DesktopWindowService` interface, providing immutable details about the current renderer's environment [dsh-plugin-desktop/src/client/contracts.ts:38-51]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `mode` | `compatibility` \| `extended` \| `advanced` | The active shell layout mode [dsh-plugin-desktop/src/client/environment.ts:2](). |
| `platform` | `darwin` \| `win32` \| `linux` | The host operating system [dsh-plugin-desktop/src/client/environment.ts:5](). |
| `material` | `off` \| `transparent` \| `acrylic` \| `mica` | The active native backdrop material [dsh-plugin-desktop/src/client/environment.ts:8](). |
| `micaSupported` | `boolean` | Whether the Windows host supports Mica backdrop [dsh-plugin-desktop/src/client/environment.ts:19](). |
| `safeAreaInsets` | `DesktopWindowInsets` | Reserved top/bottom/left/right space in CSS pixels [dsh-plugin-desktop/src/client/contracts.ts:20-25](). |
| `dragRegion` | `DesktopWindowDragRegion` | Dimensions of the top caption hit-region [dsh-plugin-desktop/src/client/contracts.ts:28-35](). |

### Environment Data Flow
The environment is initialized by parsing Electron-injected query parameters from the window URL [dsh-plugin-desktop/src/client/environment.ts:31-65]().

**Data Flow: Host to Client Service**
```mermaid
graph TD
    subgraph "Electron Host (Main Process)"
        A["ElectronShellGeneration"] -- "URL Query Params" --> B["?dsh-desktop-mode=advanced&..."]
    end
    subgraph "Renderer (Client Runtime)"
        B --> C["parseDesktopClientEnvironment()"]
        C --> D["desktopWindowService(environment)"]
        D --> E["ctx.desktopWindow (Cordis Service)"]
    end
```
**Sources:** [dsh-plugin-desktop/src/client/index.ts:83-88](), [dsh-plugin-desktop/src/client/environment.ts:31-65](), [dsh-plugin-desktop/src/client/window-service.ts:24-94]()

## 2. Desktop Slot API Extensions

The desktop plugin extends the upstream `SlotMap` to provide injection points specific to the desktop shell. These slots allow third-party plugins to contribute UI elements to the native titlebar or the specialized desktop frame [dsh-plugin-desktop/src/client/contracts.ts:62-75]().

### Available Slots

| Slot Name | Kind | Scope | Description |
| :--- | :--- | :--- | :--- |
| `sidebar` | `single` | `root` | Replaces the upstream sidebar; receives `DesktopSidebarOwnerProps` [dsh-plugin-desktop/src/client/contracts.ts:65](). |
| `shell.overlay` | `list` | `root` | Additive overlays rendered above the entire frame [dsh-plugin-desktop/src/client/contracts.ts:71](). |
| `desktop.titlebar.action` | `list` | `root` | Renders buttons/actions in the `compatibility` or `extended` mode titlebar [dsh-plugin-desktop/src/client/contracts.ts:73](). |

**Code Entity Mapping: Slot Registration**
```mermaid
classDiagram
    class SlotMap {
        <<interface>>
        +sidebar
        +conversation
        +details
        +shell.overlay
        +desktop.titlebar.action
    }
    class DesktopSidebarOwnerProps {
        +collapsed: boolean
        +width: number
    }
    SlotMap -- DesktopSidebarOwnerProps : owner
```
**Sources:** [dsh-plugin-desktop/src/client/contracts.ts:1-7](), [dsh-plugin-desktop/src/client/contracts.ts:62-75]()

## 3. Native Window Chrome & CSS Integration

To ensure a seamless native feel, the desktop plugin injects specific data attributes into `document.body` and applies global styles that manage `-webkit-app-region`.

### Data Attributes
The `apply` function and frame components decorate the DOM to allow CSS targeting of desktop-specific states:
- `data-dsh-desktop-mode`: `compatibility`, `extended`, or `advanced` [dsh-plugin-desktop/src/client/styles.ts:13]().
- `data-dsh-desktop-platform`: `darwin`, `win32`, or `linux` [dsh-plugin-desktop/src/client/AdvancedFrame.tsx:110]().
- `data-dsh-desktop-material`: The active backdrop material [dsh-plugin-desktop/src/client/styles.ts:16]().
- `data-sidebar-collapsed`: Present when the sidebar is in rail mode [dsh-plugin-desktop/src/client/AdvancedFrame.tsx:111]().

### Drag Regions and Interactive Elements
Native window dragging is controlled via the `-webkit-app-region: drag` CSS property. The desktop plugin implements a "drag-by-default" strategy for the titlebar area, while explicitly opting out interactive elements [dsh-plugin-desktop/src/client/styles.ts:40-42]().

**Common Drag Region Opt-outs:**
- Buttons, inputs, and textareas.
- Elements with `role="button"`, `role="switch"`, etc.
- Any element with the `.dshDesktopNoDrag` utility class.
- The entire caption area when an `aria-modal="true"` dialog is present [dsh-plugin-desktop/src/client/styles.ts:42]().

**Sources:** [dsh-plugin-desktop/src/client/styles.ts:11-47](), [dsh-plugin-desktop/src/client/AdvancedFrame.tsx:106-117]()

## 4. Cross-Environment Plugin Patterns

When developing plugins intended to work in both standard browsers and DSH Desktop, authors should use the `desktopWindow` service for feature detection.

### Safe Service Access
Plugins should check for the existence of `ctx.desktopWindow` before accessing desktop-only features:

```typescript
// Example: Conditional layout adjustment
ctx.on('ready', () => {
  const desktop = ctx.desktopWindow;
  if (desktop) {
    console.log(`Running on ${desktop.platform} in ${desktop.mode} mode`);
    // Use desktop.safeAreaInsets.top to offset UI
  }
});
```

### Layout Service (`ctx.layout`)
In `extended` and `advanced` modes, the desktop plugin provides a `layout` service to control the specialized multi-pane frame [dsh-plugin-desktop/src/client/contracts.ts:10-17]().

| Method | Description |
| :--- | :--- |
| `toggleSidebar()` | Toggles between the wide sidebar and the 56px compact rail [dsh-plugin-desktop/src/client/contracts.ts:12](). |
| `openDetails()` | Expands the right-hand details panel [dsh-plugin-desktop/src/client/contracts.ts:14](). |
| `closeDetails()` | Collapses the right-hand details panel [dsh-plugin-desktop/src/client/contracts.ts:16](). |

**Sources:** [dsh-plugin-desktop/src/client/contracts.ts:9-17](), [dsh-plugin-desktop/src/client/contracts.ts:53-60]()

---

# Page: DSH Community Fabric (Plugin Interoperability RFC)

# DSH Community Fabric (Plugin Interoperability RFC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsh-community-fabric/README.i18n.yaml](dsh-community-fabric/README.i18n.yaml)
- [dsh-community-fabric/README.md](dsh-community-fabric/README.md)
- [dsh-community-fabric/README.zh.md](dsh-community-fabric/README.zh.md)
- [dsh-community-fabric/docs/architecture/compatibility-layer.i18n.yaml](dsh-community-fabric/docs/architecture/compatibility-layer.i18n.yaml)
- [dsh-community-fabric/docs/architecture/compatibility-layer.md](dsh-community-fabric/docs/architecture/compatibility-layer.md)
- [dsh-community-fabric/docs/architecture/compatibility-layer.zh.md](dsh-community-fabric/docs/architecture/compatibility-layer.zh.md)
- [dsh-community-fabric/docs/research/mature-plugin-frameworks.i18n.yaml](dsh-community-fabric/docs/research/mature-plugin-frameworks.i18n.yaml)
- [dsh-community-fabric/docs/research/mature-plugin-frameworks.md](dsh-community-fabric/docs/research/mature-plugin-frameworks.md)
- [dsh-community-fabric/docs/research/mature-plugin-frameworks.zh.md](dsh-community-fabric/docs/research/mature-plugin-frameworks.zh.md)
- [dsh-community-fabric/scripts/verify-docs.mjs](dsh-community-fabric/scripts/verify-docs.mjs)

</details>



The **DSH Community Fabric** is a proposed community interoperability standard for DSH plugins and hosts. It aims to provide a unified way for plugins to declare their identity and requirements so that diverse environments—including Desktop, Web UI, TUI, and launchers—can interpret and execute them consistently [dsh-community-fabric/README.md:1-5]().

> **Current Status: Draft Only.** The `dsh-community-fabric` workspace currently contains documentation and RFCs only. There is no active Fabric runtime, SDK, or schema release. Existing plugins in the repository continue to use standard DSH and Cordis APIs [dsh-community-fabric/README.md:7-8]().

## 1. Core Building Blocks

The Fabric proposal is built upon four architectural pillars designed to ensure interoperability without replacing the internal architecture of individual hosts [dsh-community-fabric/README.md:13-20]().

| Building Block | Description |
| :--- | :--- |
| **Static Manifest** | A JSON declaration that tools can inspect to determine plugin metadata without executing code [dsh-community-fabric/README.md:15](). |
| **Versioned Capabilities** | A negotiation mechanism where plugins request specific features and hosts declare supported capabilities [dsh-community-fabric/README.md:16](). |
| **Lifecycle Contracts** | Predictable activation, deactivation, and event hooks that ensure clean resource management [dsh-community-fabric/README.md:17](). |
| **Conformance Tests** | Machine-readable results and fixtures to verify that a host or plugin adheres to the standard [dsh-community-fabric/README.md:18](). |

**Sources:** [dsh-community-fabric/README.md:13-20]()

## 2. Compatibility Layer Architecture

The architecture defines a stable middle layer that prevents plugins from depending on internal DSH source code. This decoupling ensures that upstream DSH updates do not break the entire plugin ecosystem [dsh-community-fabric/docs/architecture/compatibility-layer.md:7-11]().

### Layered Data Flow
The following diagram illustrates how the Fabric SDK and Broker bridge the gap between plugin code and the official DSH runtime.

**Fabric Interoperability Flow**
```mermaid
flowchart TB
  subgraph PluginSpace ["Plugin Space"]
    Plugin["Fabric Plugin\n(Manifest + Code)"]
    SDK["Fabric SDK\n(definePlugin, Context)"]
  end

  subgraph FabricCore ["Fabric Core"]
    Broker["Capability Broker\n(Negotiation & Lifecycle)"]
    Services["Capability Contracts\n(Storage, UI, Events)"]
  end

  subgraph HostSpace ["Host Space"]
    Adapter["DSH Adapter\n(Version Mapping)"]
    Official["Official DSH/Cordis\n(Services & Slots)"]
  end

  Plugin --> SDK
  SDK --> Broker
  Broker --> Services
  Services --> Adapter
  Adapter --> Official

  %% Verification
  TestKit["Conformance Test Kit"]
  TestKit -. "Validates" .-> Plugin
  TestKit -. "Verifies" .-> Broker
  TestKit -. "Verifies" .-> Adapter
```
**Sources:** [dsh-community-fabric/docs/architecture/compatibility-layer.md:13-21](), [dsh-community-fabric/docs/architecture/compatibility-layer.md:37-51]()

### Architectural Invariants
1.  **Entrypoint Isolation**: Fabric plugins must not import DSH, Cordis, or Desktop packages directly [dsh-community-fabric/docs/architecture/compatibility-layer.md:27]().
2.  **Stable DTOs**: Public boundaries use versioned Data Transfer Objects (DTOs) rather than internal class instances or database rows [dsh-community-fabric/docs/architecture/compatibility-layer.md:28]().
3.  **Activation Scoping**: Every resource (timers, listeners, streams) is owned by an activation scope and released upon deactivation [dsh-community-fabric/docs/architecture/compatibility-layer.md:29]().
4.  **Fail-Closed Adapters**: If a host lacks an equivalent upstream behavior, the capability is reported as `unsupported` rather than using an approximation [dsh-community-fabric/docs/architecture/compatibility-layer.md:30]().

**Sources:** [dsh-community-fabric/docs/architecture/compatibility-layer.md:25-31]()

## 3. RFC Summary

The standard is divided into four primary Request for Comments (RFCs) that address different aspects of the plugin system [dsh-community-fabric/README.md:45-49]().

| RFC | Title | Scope |
| :--- | :--- | :--- |
| **0001** | Plugin Manifest, Capabilities, and Events | Defines the static JSON schema, capability negotiation, and basic event models [dsh-community-fabric/README.md:46](). |
| **0002** | Runtime, Presentation, Control, Transport | Covers execution environments (Faces), UI presentation modes, and IPC transport [dsh-community-fabric/README.md:47](). |
| **0003** | Service Providers and Composition | Documents how plugins provide services to each other and deterministic composition rules [dsh-community-fabric/README.md:48](). |
| **0004** | Provenance, Validation, and Diagnostics | Focuses on the "Effect Ledger," auditing plugin changes, and diagnostic traceability [dsh-community-fabric/README.md:49](). |

**Sources:** [dsh-community-fabric/README.md:45-50]()

## 4. Capability Negotiation

Fabric uses a capability-based system where the Host publishes a **Host Descriptor** and the plugin requests `required` or `optional` capabilities [dsh-community-fabric/docs/architecture/compatibility-layer.md:65-66]().

### Portable Core (v0.1 Proposed)
These capabilities are intended to be supported by every conforming Host:
*   `host.info`: Read-only access to Host ID, version, and platform [dsh-community-fabric/docs/architecture/compatibility-layer.md:106]().
*   `log`: Structured logging with automatic Plugin ID attachment [dsh-community-fabric/docs/architecture/compatibility-layer.md:107]().
*   `storage.local`: Isolated KV storage with quota management [dsh-community-fabric/docs/architecture/compatibility-layer.md:109]().
*   `commands`: Binding handlers to IDs declared in the manifest [dsh-community-fabric/docs/architecture/compatibility-layer.md:111]().

**Sources:** [dsh-community-fabric/docs/architecture/compatibility-layer.md:102-111]()

## 5. Security and Safety Boundaries

The standard explicitly distinguishes between **Capability Declaration** and **Security Sandboxing** [dsh-community-fabric/README.md:22-27]().

*   **Declaration**: Useful for compatibility checks, user consent, and auditing [dsh-community-fabric/README.md:23]().
*   **Sandbox**: Technical enforcement (e.g., preventing access to Node.js `fs` or `net` modules) is only possible if the host implements real isolation, such as separate processes or mediated IPC [dsh-community-fabric/README.md:24-26]().
*   **Effect Ledger**: Proposed in RFC 0004 to track what a plugin changed and whether it cleaned up after deactivation [dsh-community-fabric/README.md:41]().

**Sources:** [dsh-community-fabric/README.md:22-27](), [dsh-community-fabric/README.md:41]()

## 6. Documentation Integrity

The workspace includes a verification script, `verify-docs.mjs`, which ensures that the bilingual documentation (English and Chinese) remains synchronized and that all internal links are valid [dsh-community-fabric/scripts/verify-docs.mjs:1-7]().

**Documentation Verification Logic**
```mermaid
graph TD
  Start["verify-docs.mjs"] --> ManifestCheck["Check package.json\n(private: true, name: fabric)"]
  ManifestCheck --> Inventory["Scan docs/ directory"]
  Inventory --> HashCheck["Compare Git hashes against\n.i18n.yaml records"]
  HashCheck --> LinkCheck["Validate all Markdown\nrelative links"]
  LinkCheck --> Success["Exit 0"]
  
  subgraph Records ["Bilingual Records"]
    R1["README.i18n.yaml"]
    R2["compatibility-layer.i18n.yaml"]
  end
  
  HashCheck --- Records
```
**Sources:** [dsh-community-fabric/scripts/verify-docs.mjs:7-15](), [dsh-community-fabric/scripts/verify-docs.mjs:79-141]()

---

# Page: Observability, Diagnostics & Recovery

# Observability, Diagnostics & Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.zh.md](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.zh.md)
- [dsh-plugin-desktop/src/crash-evidence.ts](dsh-plugin-desktop/src/crash-evidence.ts)
- [dsh-plugin-desktop/src/desktop-logger.ts](dsh-plugin-desktop/src/desktop-logger.ts)
- [dsh-plugin-desktop/src/diagnostic-export-worker.ts](dsh-plugin-desktop/src/diagnostic-export-worker.ts)
- [dsh-plugin-desktop/src/diagnostic-export.ts](dsh-plugin-desktop/src/diagnostic-export.ts)
- [dsh-plugin-desktop/src/lifecycle-events.ts](dsh-plugin-desktop/src/lifecycle-events.ts)
- [dsh-plugin-desktop/src/log-files.ts](dsh-plugin-desktop/src/log-files.ts)
- [dsh-plugin-desktop/tests/crash-evidence.spec.ts](dsh-plugin-desktop/tests/crash-evidence.spec.ts)
- [dsh-plugin-desktop/tests/desktop-logger.spec.ts](dsh-plugin-desktop/tests/desktop-logger.spec.ts)
- [dsh-plugin-desktop/tests/diagnostic-export.spec.ts](dsh-plugin-desktop/tests/diagnostic-export.spec.ts)
- [dsh-plugin-desktop/tests/lifecycle-events.spec.ts](dsh-plugin-desktop/tests/lifecycle-events.spec.ts)
- [dsh-plugin-desktop/tests/log-files.spec.ts](dsh-plugin-desktop/tests/log-files.spec.ts)
- [scripts/bilingual-docs.mjs](scripts/bilingual-docs.mjs)
- [scripts/bilingual-docs.test.mjs](scripts/bilingual-docs.test.mjs)
- [scripts/verify-bilingual-docs.mjs](scripts/verify-bilingual-docs.mjs)
- [scripts/verify-layout.mjs](scripts/verify-layout.mjs)

</details>



DSH Desktop implements a multi-layered observability and recovery system designed to handle the unique challenges of a packaged Electron application. Because standard process output is often invisible to end-users, the system provides persistent file-based logging, automated crash evidence collection, and a robust startup recovery mechanism to handle plugin or profile corruption.

## System Overview

The observability stack bridges the Cordis plugin environment with native Electron lifecycle events. It ensures that even if the application fails to boot, diagnostic data is preserved and a recovery interface is presented to the user.

### Observability Flow & Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        L[Logging System]
        CE[Crash Evidence]
        DE[Diagnostic Export]
        SR[Startup Recovery]
    end

    subgraph "Code Entity Space"
        L --> LFS["LogFileSink (log-files.ts)"]
        L --> FE["FileExporter (file-exporter.ts)"]
        L --> DL["DesktopLogger (desktop-logger.ts)"]
        
        CE --> BDR["beginDesktopRun (crash-evidence.ts)"]
        CE --> SCR["startDesktopCrashReporting (crash-evidence.ts)"]
        
        DE --> DXW["diagnostic-export-worker.ts"]
        DE --> DXS["exportDiagnosticsZip (diagnostic-export.ts)"]
        
        SR --> DRS["DesktopInstallRecoveryStore"]
        SR --> RWF["routeDesktopStartupFailure"]
    end

    FE -- "writes to" --> LFS
    DL -- "mirrors to" --> LFS
    DXW -- "packages" --> LFS
    DXW -- "packages" --> BDR
```

**Sources:** [dsh-plugin-desktop/src/log-files.ts:60-60](), [dsh-plugin-desktop/src/crash-evidence.ts:148-148](), [dsh-plugin-desktop/src/diagnostic-export.ts:93-93](), [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md:15-19]()

---

## 6.1 Logging System
The logging subsystem provides persistent, rotated, and privacy-aware logs. It captures output from the Cordis `ctx.logger` via a custom `Exporter` and bridges native Electron main-process events that occur outside the plugin lifecycle.

*   **LogFileSink**: A synchronous, append-only sink that manages file rotation (10MB per segment) and directory caps (200MB total). It routes logs into `dsh-YYYY-MM-DD.log` and `dsh-YYYY-MM-DD.error.log` [dsh-plugin-desktop/src/log-files.ts:60-97]().
*   **DesktopLogger**: Handles "fail-loud" diagnostics for uncaught exceptions and native child process exits (e.g., GPU or utility process crashes) [dsh-plugin-desktop/src/desktop-logger.ts:5-50]().
*   **Security**: All log lines pass through `maskSecrets` to redact tokens, cookies, and sensitive environment patterns before hitting the disk [dsh-plugin-desktop/src/log-files.ts:93-95]().

For details, see [Logging System](#6.1).

**Sources:** [dsh-plugin-desktop/src/log-files.ts:60-77](), [dsh-plugin-desktop/src/desktop-logger.ts:75-98](), [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md:15-21]()

---

## 6.2 Crash Evidence & Diagnostic Export
Since JavaScript handlers cannot execute after a native main-process crash, DSH Desktop uses a "breadcrumb" strategy to identify unclean shutdowns and a background worker to package diagnostics.

*   **Crash Evidence**: The system writes an `active-run.json` marker at startup via `beginDesktopRun`. If a subsequent launch finds this marker, it indicates the prior process did not shut down cleanly [dsh-plugin-desktop/src/crash-evidence.ts:148-173]().
*   **Diagnostic Export**: To avoid blocking the UI thread, a dedicated Node.js `Worker` handles ZIP compression of logs and minidumps. It enforces a 50MB evidence cap and a 256MB worker memory limit [dsh-plugin-desktop/src/diagnostic-export.ts:9-13](), [dsh-plugin-desktop/src/diagnostic-export.ts:106-120]().
*   **CLI Support**: Diagnostics can be exported without booting the full Host environment using the `--export-diagnostics` flag [dsh-plugin-desktop/src/diagnostic-export.ts:123-137]().

For details, see [Crash Evidence & Diagnostic Export](#6.2).

**Sources:** [dsh-plugin-desktop/src/crash-evidence.ts:52-68](), [dsh-plugin-desktop/src/diagnostic-export.ts:93-120](), [dsh-plugin-desktop/src/diagnostic-export-worker.ts:1-19]()

---

## 6.3 Startup Recovery & Install Rollback
The startup recovery subsystem is the "safety net" for the application. If the nine-stage boot sequence fails (e.g., due to a corrupt plugin or incompatible profile update), the user is routed to a native Recovery UI.

*   **Recovery Store**: A Write-Ahead Log (WAL) tracks ongoing plugin operations. If a crash occurs during an install, the system can identify and rollback the partial operation [dsh-plugin-desktop/src/desktop-pnpm.ts:1-20]().
*   **Startup Routing**: `routeDesktopStartupFailure` detects renderer boot timeouts or host-side exceptions and launches the `DesktopRecoveryWindow` instead of the main application [dsh-plugin-desktop/src/startup.ts:100-150]().
*   **Recovery UI**: A native window providing four specialized tabs for troubleshooting:
    1.  **Plugins**: Disable or remove recently updated plugins.
    2.  **Rollback**: Revert to a "Last Known Good" profile checkpoint.
    3.  **Profiles**: Switch to a clean profile or reset the current one.
    4.  **Diagnostics**: Access logs and export diagnostic archives.

For details, see [Startup Recovery & Install Rollback](#6.3).

**Sources:** [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md:37-39](), [dsh-plugin-desktop/src/lifecycle-events.ts:20-50]()

---

### Diagnostic Data Lifecycle

```mermaid
sequenceDiagram
    participant H as Host (Main Process)
    participant W as Diagnostic Worker
    participant FS as File System
    
    H->>FS: beginDesktopRun (write active-run.json)
    Note over H,FS: Normal Application Execution
    H->>FS: markClean (delete active-run.json)
    
    Note over H: If Crash Occurs:
    FS-->>H: detect active-run.json on next boot
    H->>W: spawn(diagnostic-export-worker.ts)
    W->>FS: Read logs/ & crash-evidence/
    W->>W: Apply 50MB MAX_DIAGNOSTIC_EVIDENCE_BYTES
    W->>FS: Write diagnostics-*.zip
    W-->>H: return zip path
```

**Sources:** [dsh-plugin-desktop/src/diagnostic-export.ts:9-13](), [dsh-plugin-desktop/src/crash-evidence.ts:148-173](), [dsh-plugin-desktop/src/diagnostic-export-worker.ts:167-200]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.zh.md](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.zh.md)
- [dsh-plugin-desktop/src/crash-evidence.ts](dsh-plugin-desktop/src/crash-evidence.ts)
- [dsh-plugin-desktop/src/desktop-logger.ts](dsh-plugin-desktop/src/desktop-logger.ts)
- [dsh-plugin-desktop/src/file-exporter.ts](dsh-plugin-desktop/src/file-exporter.ts)
- [dsh-plugin-desktop/src/log-files.ts](dsh-plugin-desktop/src/log-files.ts)
- [dsh-plugin-desktop/src/log-level.ts](dsh-plugin-desktop/src/log-level.ts)
- [dsh-plugin-desktop/src/mask-secrets.ts](dsh-plugin-desktop/src/mask-secrets.ts)
- [dsh-plugin-desktop/tests/crash-evidence.spec.ts](dsh-plugin-desktop/tests/crash-evidence.spec.ts)
- [dsh-plugin-desktop/tests/desktop-logger.spec.ts](dsh-plugin-desktop/tests/desktop-logger.spec.ts)
- [dsh-plugin-desktop/tests/file-exporter.spec.ts](dsh-plugin-desktop/tests/file-exporter.spec.ts)
- [dsh-plugin-desktop/tests/log-files.spec.ts](dsh-plugin-desktop/tests/log-files.spec.ts)
- [dsh-plugin-desktop/tests/log-level.spec.ts](dsh-plugin-desktop/tests/log-level.spec.ts)
- [dsh-plugin-desktop/tests/logging-integration.spec.ts](dsh-plugin-desktop/tests/logging-integration.spec.ts)
- [dsh-plugin-desktop/tests/mask-secrets.spec.ts](dsh-plugin-desktop/tests/mask-secrets.spec.ts)
- [scripts/bilingual-docs.mjs](scripts/bilingual-docs.mjs)
- [scripts/bilingual-docs.test.mjs](scripts/bilingual-docs.test.mjs)
- [scripts/verify-bilingual-docs.mjs](scripts/verify-bilingual-docs.mjs)
- [scripts/verify-layout.mjs](scripts/verify-layout.mjs)

</details>



The DSH Desktop logging system provides persistent, rotatable, and privacy-aware observability for the Electron main process and the Cordis root. Because the application runs as a packaged GUI, standard `stdout` and `stderr` are typically invisible to users; this system ensures that logs are captured in the `userData` directory for diagnostics and debugging [dsh-plugin-desktop/src/log-files.ts:9-14]().

## System Architecture

The logging pipeline consists of three primary layers: the **Cordis Exporter** (which captures structured messages), the **LogFileSink** (which manages file I/O and rotation), and the **Secret Masker** (which scrubs sensitive data before it hits the disk).

### Data Flow Diagram

"Logging Pipeline and Data Flow"
```mermaid
graph TD
    subgraph "Log Sources"
        A["ctx.logger (Cordis)"]
        B["ElectronStderrLogger"]
        C["Uncaught Exceptions"]
    end

    subgraph "Processing Layer"
        D["FileExporter"]
        E["maskSecrets()"]
        F["shouldEmit() Filter"]
    end

    subgraph "Storage Layer (LogFileSink)"
        G["dsh-YYYY-MM-DD.log"]
        H["dsh-YYYY-MM-DD.error.log"]
    end

    A --> D
    B --> E
    C --> B
    D --> F
    F --> E
    E --> G
    E --> H
```
**Sources:** [dsh-plugin-desktop/src/file-exporter.ts:29-32](), [dsh-plugin-desktop/src/desktop-logger.ts:75-92](), [dsh-plugin-desktop/src/log-files.ts:90-97]()

## LogFileSink & Rotation

The `LogFileSink` class is a synchronous, append-only sink that manages the physical log files located in the user's data directory [dsh-plugin-desktop/src/log-files.ts:60-71]().

### Rotation Policies
- **File Size:** When a log file exceeds the `maxFileBytes` limit (default 10MB), it rotates to a new segment (e.g., `.1.log`, `.2.log`) [dsh-plugin-desktop/src/log-files.ts:54-57]().
- **Date-Based:** Files are named with a `YYYY-MM-DD` suffix. A new file is created automatically when the local date changes [dsh-plugin-desktop/src/log-files.ts:46-51]().
- **Directory Cap:** The system enforces a total directory size cap (default 200MB). When exceeded, the oldest log files are deleted until the size is within limits [dsh-plugin-desktop/src/log-files.ts:140-158]().
- **Retention:** Files older than 7 days are purged during the startup sequence [dsh-plugin-desktop/src/log-files.ts:108-119]().

### Implementation Details
| Function/Method | Description |
| :--- | :--- |
| `write(type, line)` | Routes a log line to the "all" log and, if the level is `warn` or `error`, to the "error" log [dsh-plugin-desktop/src/log-files.ts:90-97](). |
| `writeHeader(line)` | Injects a startup header (version, platform, timestamp) at the beginning of a new log session [dsh-plugin-desktop/src/log-files.ts:100-105](). |
| `truncateUtf8()` | Ensures log lines are truncated at Unicode code-point boundaries if they exceed the file cap [dsh-plugin-desktop/src/log-files.ts:27-38](). |

**Sources:** [dsh-plugin-desktop/src/log-files.ts:23-57](), [dsh-plugin-desktop/src/log-files.ts:60-158]()

## Desktop Logger & Native Failures

For events that occur outside the Cordis lifecycle (such as Electron native crashes or early bootstrap errors), the system uses the `DesktopLogger` interface [dsh-plugin-desktop/src/desktop-logger.ts:5-10]().

### Key Entities
- **`ElectronStderrLogger`**: A concrete implementation that writes to the `LogFileSink` while mirroring output to `process.stderr` for developer visibility [dsh-plugin-desktop/src/desktop-logger.ts:75-98]().
- **`installDesktopChildProcessLogging`**: Subscribes to Electron `child-process-gone` events to log GPU, utility, or renderer process crashes, including signed exit codes and hex NTSTATUS patterns [dsh-plugin-desktop/src/desktop-logger.ts:38-54]().
- **`installDesktopUncaughtExceptionLogging`**: Captures the first fatal uncaught exception, logs the stack trace, and triggers a controlled application exit [dsh-plugin-desktop/src/desktop-logger.ts:57-72]().

"Native Error Handling"
```mermaid
graph LR
    subgraph "Electron Main Process"
        UP["process"] -- "uncaughtException" --> IEL["installDesktopUncaughtExceptionLogging"]
        APP["app"] -- "child-process-gone" --> ICL["installDesktopChildProcessLogging"]
    end

    IEL --> SL["ElectronStderrLogger"]
    ICL --> SL
    SL --> SINK["LogFileSink"]
```
**Sources:** [dsh-plugin-desktop/src/desktop-logger.ts:38-72](), [dsh-plugin-desktop/src/desktop-logger.ts:75-98]()

## Privacy & Secret Masking

Before any log line is written to disk, it passes through `maskSecrets` [dsh-plugin-desktop/src/mask-secrets.ts:43-62](). This utility uses a series of regex patterns to identify and redact sensitive information.

### Redacted Patterns
- **API Keys:** OpenAI/DeepSeek style `sk-` keys and long hex/base64 tokens [dsh-plugin-desktop/src/mask-secrets.ts:20-21]().
- **HTTP Headers:** `Authorization` (Bearer/Basic) and `Cookie` headers [dsh-plugin-desktop/src/mask-secrets.ts:4-5]().
- **URLs:** Usernames, passwords, and sensitive query parameters (e.g., `token`, `password`, `secret`) [dsh-plugin-desktop/src/mask-secrets.ts:26-40]().
- **JSON Fields:** Named fields like `access_token`, `client_secret`, and `private_key` are masked even if embedded in rendered JSON strings [dsh-plugin-desktop/src/mask-secrets.ts:8-16]().

**Sources:** [dsh-plugin-desktop/src/mask-secrets.ts:1-62]()

## Crash Evidence

The `crash-evidence.ts` module manages the lifecycle of native crash reports and run markers.

- **Crashpad:** Electron's Crashpad is started with `uploadToServer: false` to ensure minidumps remain local [dsh-plugin-desktop/src/crash-evidence.ts:37-50]().
- **Run Markers:** At startup, `beginDesktopRun` creates an `active-run.json` marker containing the PID and version [dsh-plugin-desktop/src/crash-evidence.ts:148-158]().
- **Clean Shutdown:** During a controlled exit, `markClean()` deletes the marker. If a new instance finds an existing marker, it records it as evidence of a prior unclean exit (crash or power loss) [dsh-plugin-desktop/src/crash-evidence.ts:162-172]().

**Sources:** [dsh-plugin-desktop/src/crash-evidence.ts:37-173]()

## Diagnostic Export

The system includes a diagnostic export utility (often triggered via the tray menu) that collects logs and crash evidence into a ZIP archive for user reporting.

- **Worker-based:** Collection and compression are performed in a short-lived Node worker to avoid blocking the Electron main thread.
- **Evidence Cap:** The exporter prioritizes `.dmp` files and recent logs, adhering to a 50MB cap for the total archive content.
- **Privacy Warning:** Users are presented with a localized confirmation explaining that logs may contain local paths or workspace identifiers before the export begins.

**Sources:** [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md:43-44]()

---

# Page: Crash Evidence & Diagnostic Export

# Crash Evidence & Diagnostic Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-19-desktop-crash-evidence-lifecycle-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-crash-evidence-lifecycle-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-crash-evidence-lifecycle-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-crash-evidence-lifecycle-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-crash-evidence-lifecycle-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-crash-evidence-lifecycle-ownership.zh.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-lifecycle-evidence-generation-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-lifecycle-evidence-generation-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-lifecycle-evidence-generation-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-lifecycle-evidence-generation-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-lifecycle-evidence-generation-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-lifecycle-evidence-generation-ownership.zh.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.zh.md)
- [dsh-plugin-desktop/src/diagnostic-export-worker.ts](dsh-plugin-desktop/src/diagnostic-export-worker.ts)
- [dsh-plugin-desktop/src/diagnostic-export.ts](dsh-plugin-desktop/src/diagnostic-export.ts)
- [dsh-plugin-desktop/src/diagnostics.ts](dsh-plugin-desktop/src/diagnostics.ts)
- [dsh-plugin-desktop/src/lifecycle-events.ts](dsh-plugin-desktop/src/lifecycle-events.ts)
- [dsh-plugin-desktop/tests/diagnostic-export.spec.ts](dsh-plugin-desktop/tests/diagnostic-export.spec.ts)
- [dsh-plugin-desktop/tests/diagnostics.spec.ts](dsh-plugin-desktop/tests/diagnostics.spec.ts)
- [dsh-plugin-desktop/tests/lifecycle-events.spec.ts](dsh-plugin-desktop/tests/lifecycle-events.spec.ts)

</details>



This page documents the subsystems responsible for capturing, recording, and packaging diagnostic data in DSH Desktop. The system ensures that startup failures, renderer crashes, and runtime logs are preserved for troubleshooting through a dedicated evidence lifecycle and an isolated diagnostic-export worker.

## 1. Crash Evidence Lifecycle

The system tracks the health of each application run using two primary mechanisms: the `active-run.json` marker and the `lifecycle-events` log.

### 1.1 Active Run Marker
The `active-run.json` file serves as a sentinel for identifying launches that did not shut down cleanly [dsh-plugin-desktop/src/diagnostic-export.ts:22-23](). If this file persists across boots, the system treats the previous session as a potential crash [dsh-plugin-desktop/src/diagnostic-export.ts:132-132]().

### 1.2 Lifecycle Evidence Generation
The `DesktopLifecycleRecorder` manages a bounded JSON Lines (`.jsonl`) file containing structured events for a single application generation [dsh-plugin-desktop/src/lifecycle-events.ts:129-131](). 

**Generation Ownership Invariants:**
*   **Identity:** Each recorder generation is identified by the exact bytes of its first line, which is the `startup.run.started` event [.agents/notes/implemented/architecture/2026-08-19-desktop-lifecycle-evidence-generation-ownership.md:17-18]().
*   **Verification:** Every write, append, or truncation verifies the file descriptor against this identity to prevent race conditions where a delayed older recorder might overwrite a newer generation's evidence [.agents/notes/implemented/architecture/2026-08-19-desktop-lifecycle-evidence-generation-ownership.md:19-21]().
*   **Capacity:** The evidence file is capped at 256 KB [dsh-plugin-desktop/src/lifecycle-events.ts:25-25](). When the limit is reached, the system trims complete event lines while preserving the generation header [.agents/notes/implemented/architecture/2026-08-19-desktop-lifecycle-evidence-generation-ownership.md:69-69]().

**Lifecycle Event Flow**
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        LR["DesktopLifecycleRecorder"]
        LEP["desktopLifecycleEvidencePath"]
        SLE["summarizeDesktopLifecycleEvidence"]
    end

    Start["startup.run.started"] --> LR
    Stage["startup.stage.started / completed"] --> LR
    LR -- "Atomic Append (with ID check)" --> LEP
    LEP -- "Buffer Read" --> SLE
    SLE -- "JSON Summary" --> Zip["Diagnostic ZIP"]

    style LR stroke-dasharray: 5 5
```
**Sources:** [dsh-plugin-desktop/src/lifecycle-events.ts:125-175](), [.agents/notes/implemented/architecture/2026-08-19-desktop-lifecycle-evidence-generation-ownership.md:53-60]()

---

## 2. Diagnostic Export System

The diagnostic export system bundles logs, crash dumps, and lifecycle evidence into a ZIP archive. To prevent blocking the Electron main thread and to enforce strict memory limits, the export logic is offloaded to a Node.js Worker thread.

### 2.1 Diagnostic Export Worker
The worker is responsible for the heavy lifting of file I/O and compression.

*   **Memory Limit:** The worker is constrained to a 256MB heap limit (`maxOldGenerationSizeMb: 256`) [dsh-plugin-desktop/src/diagnostic-export.ts:117-117]().
*   **Evidence Cap:** Total exported evidence (logs + lifecycle) is capped at 50MB by default to prevent oversized archives and protect potentially sensitive history [dsh-plugin-desktop/src/diagnostic-export.ts:10-10]().
*   **Timeout:** Workers are automatically terminated if they do not respond within 60 seconds [dsh-plugin-desktop/src/diagnostic-export.ts:13-13]().

### 2.2 Export Implementation Details
The `exportDiagnosticsZip` function initializes the `dsh-diagnostic-export` worker [dsh-plugin-desktop/src/diagnostic-export.ts:93-120](). The worker performs the following steps:
1.  Scans `logsDir` for files matching `isDesktopLogFileName` [dsh-plugin-desktop/src/diagnostic-export-worker.ts:59-59]().
2.  Collects `.dmp` files from the Electron Crashpad directory [dsh-plugin-desktop/src/diagnostic-export-worker.ts:127-128]().
3.  Includes the `active-run.json` marker if present [dsh-plugin-desktop/src/diagnostic-export-worker.ts:184-186]().
4.  Generates a `system-info.txt` containing platform details and app version [dsh-plugin-desktop/tests/diagnostic-export.spec.ts:97-98]().
5.  Produces a correlated `summary.json` from the lifecycle events [dsh-plugin-desktop/src/lifecycle-events.ts:24-24]().

**Diagnostic Data Flow**
```mermaid
sequenceDiagram
    participant Host as Electron Main Thread
    participant Worker as diagnostic-export-worker.ts
    participant FS as File System

    Host->>Worker: spawn(workerData, limits)
    Worker->>FS: lstatSync / readdirSync (logs & dumps)
    Worker->>FS: openSync (O_NOFOLLOW / O_RDONLY)
    FS-->>Worker: File Descriptors
    Worker->>Worker: AdmZip.addFile()
    Note over Worker: Check MAX_DIAGNOSTIC_EVIDENCE_BYTES
    Worker->>FS: writeSync (diagnostics-*.zip)
    Worker-->>Host: { ok: true, path: string }
    Host->>Worker: terminate()
```
**Sources:** [dsh-plugin-desktop/src/diagnostic-export.ts:44-90](), [dsh-plugin-desktop/src/diagnostic-export-worker.ts:167-200]()

---

## 3. Diagnostics Service (Cordis Plugin)

The `desktop-diagnostics` plugin integrates the export functionality into the Host's plugin system and the native UI.

*   **Tray Integration:** The plugin registers a "Export Diagnostics..." item in the native system tray under the `tools` group [dsh-plugin-desktop/src/diagnostics.ts:16-21]().
*   **Locale Support:** The tray label is dynamically localized based on the active desktop locale [dsh-plugin-desktop/src/diagnostics.ts:19-19]().
*   **Runtime Dependency:** It injects the `desktopRuntime` service to access the native export and tray registration APIs [dsh-plugin-desktop/src/diagnostics.ts:11-11]().

**Sources:** [dsh-plugin-desktop/src/diagnostics.ts:7-24](), [dsh-plugin-desktop/tests/diagnostics.spec.ts:7-39]()

---

## 4. Lifecycle Ownership & Cancellation

The `DesktopStartupRecoveryWindow` explicitly manages the lifecycle of diagnostic tasks initiated during a recovery scenario.

*   **AbortController:** Each recovery window generation owns an `AbortController`. Closing the window or restarting the application triggers the signal, which immediately terminates the diagnostic worker [.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.md:15-17]().
*   **Single-Flight:** Multiple requests for diagnostics within the same window (e.g., an automatic trigger and a manual user click) share a single in-flight task [.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.md:58-58]().
*   **Error Handling:** If a worker times out or fails, the task is cleared, allowing the user to retry without restarting the recovery session [.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.md:60-60]().

**Sources:** [dsh-plugin-desktop/src/diagnostic-export.ts:44-90](), [.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.md:37-50]()

---

## 5. CLI Usage

Diagnostics can be triggered without booting the full application Host or UI using the CLI flag.

*   **Flag:** `--export-diagnostics`
*   **Behavior:** The `exportDesktopDiagnostics` function is called directly using the user data directory. This bypasses profile composition and Host startup, ensuring diagnostics can be collected even if the application is completely unbootable [dsh-plugin-desktop/src/diagnostic-export.ts:123-137]().

**Sources:** [dsh-plugin-desktop/src/diagnostic-export.ts:123-137]()

---

# Page: Startup Recovery & Install Rollback

# Startup Recovery & Install Rollback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-recovery-diagnostics-lifecycle-ownership.zh.md)
- [dsh-plugin-desktop/docs/operation-reliability-matrix.yaml](dsh-plugin-desktop/docs/operation-reliability-matrix.yaml)
- [dsh-plugin-desktop/scripts/operation-reliability.mjs](dsh-plugin-desktop/scripts/operation-reliability.mjs)
- [dsh-plugin-desktop/scripts/operation-reliability.spec.mjs](dsh-plugin-desktop/scripts/operation-reliability.spec.mjs)
- [dsh-plugin-desktop/scripts/verify-operation-reliability.mjs](dsh-plugin-desktop/scripts/verify-operation-reliability.mjs)
- [dsh-plugin-desktop/src/desktop-boot-recovery.ts](dsh-plugin-desktop/src/desktop-boot-recovery.ts)
- [dsh-plugin-desktop/src/install-recovery.ts](dsh-plugin-desktop/src/install-recovery.ts)
- [dsh-plugin-desktop/src/native-ui/profile-create/App.tsx](dsh-plugin-desktop/src/native-ui/profile-create/App.tsx)
- [dsh-plugin-desktop/src/native-ui/recovery/App.tsx](dsh-plugin-desktop/src/native-ui/recovery/App.tsx)
- [dsh-plugin-desktop/src/profile-checkpoint.ts](dsh-plugin-desktop/src/profile-checkpoint.ts)
- [dsh-plugin-desktop/src/profile-materializer.ts](dsh-plugin-desktop/src/profile-materializer.ts)
- [dsh-plugin-desktop/src/startup-recovery-window.ts](dsh-plugin-desktop/src/startup-recovery-window.ts)
- [dsh-plugin-desktop/src/startup-state-commit.ts](dsh-plugin-desktop/src/startup-state-commit.ts)
- [dsh-plugin-desktop/tests/desktop-boot-recovery.spec.ts](dsh-plugin-desktop/tests/desktop-boot-recovery.spec.ts)
- [dsh-plugin-desktop/tests/install-recovery.spec.ts](dsh-plugin-desktop/tests/install-recovery.spec.ts)
- [dsh-plugin-desktop/tests/profile-checkpoint.spec.ts](dsh-plugin-desktop/tests/profile-checkpoint.spec.ts)
- [dsh-plugin-desktop/tests/profile-materializer.spec.ts](dsh-plugin-desktop/tests/profile-materializer.spec.ts)
- [dsh-plugin-desktop/tests/startup-recovery-window.spec.ts](dsh-plugin-desktop/tests/startup-recovery-window.spec.ts)
- [dsh-plugin-desktop/tests/startup-state-commit.spec.ts](dsh-plugin-desktop/tests/startup-state-commit.spec.ts)

</details>



DSH Desktop implements a multi-layered recovery system designed to handle startup failures and plugin installation crashes. The system ensures that the application can always return to a "Last Known Good" (LKG) state, even if a profile composition or plugin update renders the Host process unbootable.

## Recovery Architecture Overview

The recovery system bridges the gap between the Electron main process (the Host) and the native filesystem. It utilizes a Write-Ahead Log (WAL) for installations and a declarative checkpoint system for profile state.

### System Entity Mapping

The following diagram maps high-level recovery concepts to their specific implementation classes and data structures.

**Diagram: Recovery Entity Mapping**
```mermaid
graph TD
    subgraph "Host Recovery Space"
        Commit["DesktopStartupStateCommit"]
        Router["routeDesktopStartupFailure"]
        Store["DesktopInstallRecoveryStore"]
    end

    subgraph "Durable Storage (Disk)"
        WAL["state.json (WAL)"]
        Checkpoint["health-snapshots/"]
        Backups["backups/ (pre-install)"]
    end

    subgraph "UI Space"
        RecoveryWin["DesktopStartupRecoveryWindow"]
        BootPage["desktopBootRecoveryInjections"]
    end

    Commit -->|"manages"| Store
    Commit -->|"queries"| Router
    Store -->|"persists to"| WAL
    Store -->|"manages"| Backups
    RecoveryWin -->|"consumes"| Store
    RecoveryWin -->|"triggers"| Checkpoint
```
**Sources:** [dsh-plugin-desktop/src/startup-state-commit.ts:47-51](), [dsh-plugin-desktop/src/install-recovery.ts:90-112](), [dsh-plugin-desktop/src/profile-checkpoint.ts:88-96]()

---

## Install Recovery WAL

The `DesktopInstallRecoveryStore` manages a crash-recoverable Write-Ahead Log (WAL) for plugin operations. This is critical for recovering from crashes that occur during `pnpm install` or immediately after a plugin update.

### The Recovery Lifecycle
1.  **Begin**: Before any filesystem changes, `begin()` captures the SHA256 hashes and metadata of `package.json`, `pnpm-lock.yaml`, and `pnpm-workspace.yaml` into a private backup directory `[path/to/file:install-recovery.ts:37-41]()`.
2.  **Seal**: Once the install finishes, `seal()` records the "after" state.
3.  **Claim**: On next boot, the system calls `claim()`. If the previous generation crashed, the `DesktopInstallRecoveryPhase` will indicate `interrupted-install` or `startup-unconfirmed` `[path/to/file:install-recovery.ts:51-59]()`.
4.  **Restore**: If the user chooses to rollback, the WAL uses the pre-install backups to restore the profile's declarative state.

### Reliability Matrix
The system is tested against a reliability matrix (`operation-reliability-matrix.yaml`) that simulates failures at every phase of the installation.

**Sources:** [dsh-plugin-desktop/src/install-recovery.ts:1-112](), [dsh-plugin-desktop/docs/operation-reliability-matrix.yaml:1-50]()

---

## Startup Failure Routing

When a failure occurs, `DesktopStartupStateCommit` uses `routeDesktopStartupFailure` to determine the appropriate UI path based on the `DesktopStartupFailureStage`.

| Stage | Logic | Outcome |
| :--- | :--- | :--- |
| `electron-ready` to `runtime-bootstrap` | Critical Host failure | Native error dialog or quit. |
| `install-recovery` | WAL mismatch detected | Route to `protected-install-recovery`. |
| `profile-composition` | Plugin conflict | Route to `last-known-good` or `Recovery Window`. |
| `health-commit` | Renderer timeout | Mark profile failed; offer rollback. |

**Sources:** [dsh-plugin-desktop/src/startup-state-commit.ts:95-144](), [dsh-plugin-desktop/src/startup-recovery-window.ts:35-44]()

---

## Startup Recovery Window UI

The `DesktopStartupRecoveryWindow` is a specialized `BrowserWindow` that loads `recovery.html`. It provides four functional tabs for user-driven recovery.

### Recovery Tabs Implementation
1.  **Plugins (`plugins`)**: Allows users to disable specific plugins that may be causing composition failures. It interacts with the `DesktopStartupRecoverySnapshot` to list bundles `[path/to/file:native-ui/recovery/App.tsx:19-21]()`.
2.  **Rollback (`rollback`)**: Provides one-click restoration of the `DesktopInstallRecoveryStore` pre-install state or the last healthy profile checkpoint.
3.  **Profiles (`profiles`)**: Interface to switch to a different, potentially healthy profile or open the Profile Creator `[path/to/file:startup-recovery-window.ts:83-90]()`.
4.  **Diagnostics (`diagnostics`)**: Triggers the `exportDiagnostics` worker to package logs and crash dumps into a ZIP file for support `[path/to/file:startup-recovery-window.ts:68-68]()`.

**Sources:** [dsh-plugin-desktop/src/startup-recovery-window.ts:164-182](), [dsh-plugin-desktop/src/native-ui/recovery/App.tsx:52-53]()

---

## Profile Checkpoint & Rollback

The `DesktopProfileCheckpoint` class manages "health snapshots" located in the `health-snapshots/` directory within Electron's `userData`.

### Checkpoint Logic
-   **Capture**: On every successful `health-commit`, the system captures a snapshot of the declarative files (`package.json`, `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `cordis.patch.yml`) `[path/to/file:profile-checkpoint.ts:41-47]()`.
-   **Deduplication**: Snapshots are content-addressed; if the profile hasn't changed, the system deduplicates the storage `[path/to/file:profile-checkpoint.ts:98-103]()`.
-   **Restoration**: The `restoreLatest` function performs an atomic swap of the declarative files. It does **not** copy `node_modules`; instead, it triggers a `ProfileMaterializer` run to reconcile dependencies using the restored lockfile `[path/to/file:profile-checkpoint.ts:1-7]()`.

### Profile Materialization
When a profile is restored or migrated, `materializeProfile` spawns the bundled `pnpm` binary in a sanitized environment to rebuild the `node_modules` tree without a full Host boot `[path/to/file:profile-materializer.ts:112-114]()`.

**Sources:** [dsh-plugin-desktop/src/profile-checkpoint.ts:114-127](), [dsh-plugin-desktop/src/profile-materializer.ts:133-140]()

---

## Early-Boot Recovery Injection

For failures that occur before the React-based renderer can load, the `desktopBootRecoveryInjections` provides a "framework-free" recovery interface.

**Diagram: Early Boot Recovery Data Flow**
```mermaid
sequenceDiagram
    participant WebServer as "Webserver (Host)"
    participant HTML as "index.html (Renderer)"
    participant API as "Desktop API (/api/desktop/*)"

    WebServer->>HTML: Inject DESKTOP_BOOT_RECOVERY_SCRIPT
    HTML->>HTML: Detect Plugin Load Failure
    HTML->>HTML: Render Recovery UI (CSS-only)
    Note over HTML: User clicks "Run Rollback"
    HTML->>API: POST /api/desktop/profiles/rollback
    API-->>HTML: 200 OK (Restarting)
    Note over API: DesktopStartupStateCommit.restoreLastKnownGoodProfile()
```

This script is injected directly into the `IndexInjection` of the webserver, ensuring that even if the client-side JavaScript bundles fail to parse, the user still has access to terminal, rollback, and diagnostic export actions.

**Sources:** [dsh-plugin-desktop/src/desktop-boot-recovery.ts:153-175](), [dsh-plugin-desktop/src/startup-state-commit.ts:87-92]()

---

# Page: Updates & Desktop Terminal

# Updates & Desktop Terminal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.i18n.yaml](.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.md](.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.md)
- [.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.zh.md](.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.zh.md)
- [dsh-plugin-desktop/src/desktop-cli.ts](dsh-plugin-desktop/src/desktop-cli.ts)
- [dsh-plugin-desktop/src/desktop-terminal.ts](dsh-plugin-desktop/src/desktop-terminal.ts)
- [dsh-plugin-desktop/src/terminal.ts](dsh-plugin-desktop/src/terminal.ts)
- [dsh-plugin-desktop/src/update-download.ts](dsh-plugin-desktop/src/update-download.ts)
- [dsh-plugin-desktop/src/update-lifecycle.ts](dsh-plugin-desktop/src/update-lifecycle.ts)
- [dsh-plugin-desktop/src/updates.ts](dsh-plugin-desktop/src/updates.ts)
- [dsh-plugin-desktop/src/windows-volume-diagnostics.ts](dsh-plugin-desktop/src/windows-volume-diagnostics.ts)
- [dsh-plugin-desktop/tests/desktop-terminal.spec.ts](dsh-plugin-desktop/tests/desktop-terminal.spec.ts)
- [dsh-plugin-desktop/tests/terminal.spec.ts](dsh-plugin-desktop/tests/terminal.spec.ts)
- [dsh-plugin-desktop/tests/update-download.spec.ts](dsh-plugin-desktop/tests/update-download.spec.ts)
- [dsh-plugin-desktop/tests/updates.spec.ts](dsh-plugin-desktop/tests/updates.spec.ts)
- [dsh-plugin-desktop/tests/windows-volume-diagnostics.spec.ts](dsh-plugin-desktop/tests/windows-volume-diagnostics.spec.ts)

</details>



This page documents the two primary system-level features of the DSH Desktop environment: the automated update delivery pipeline and the integrated per-profile terminal environment.

## Update System

The update system is a generation-scoped subsystem managed by the `desktop-updates` Cordis plugin. It coordinates background polling, user notifications, artifact validation, and native installer handoff.

### Architecture & Lifecycle

Update operations are encapsulated within the `DesktopUpdateLifecycleOwner` class, which manages the transition between polling, confirmation, and downloading states.

**Update Lifecycle Flow**

```mermaid
graph TD
  subgraph "Host Generation (Cordis)"
    Plugin["desktop-updates plugin"] -- "apply()" --> Lifecycle["DesktopUpdateLifecycleOwner"]
  end

  subgraph "State & Scheduling"
    Lifecycle -- "loadState()" --> StateFile["state.json (v3)"]
    Lifecycle -- "setTimeout" --> PollTimer["Background Poll"]
  end

  subgraph "Version Discovery"
    PollTimer -- "checkForStableUpdate()" --> Remote["dshdesktop.cn API"]
    Tray["Tray: Check for Updates"] -- "runManualCheck()" --> Remote
  end

  subgraph "Handoff"
    Remote -- "update-available" --> Notify["Desktop Notification"]
    Notify -- "confirmDownload()" --> Dialog["Native Confirm Dialog"]
    Dialog -- "Yes" --> Downloader["downloadDesktopUpdate()"]
    Downloader -- "Atomic Write" --> DownloadsDir["Downloads Folder"]
    Downloader -- "spawn" --> Installer["Native Installer (NSIS/DMG)"]
  end
```

**Sources:**
- `dsh-plugin-desktop/src/updates.ts:41-51` (Plugin application)
- `dsh-plugin-desktop/src/update-lifecycle.ts:61-89` (Lifecycle owner initialization)
- `.agents/notes/implemented/architecture/2026-08-19-desktop-update-lifecycle-ownership.md:52-66` (Lifecycle diagram)

### Implementation Details

*   **Version Check**: The system polls `https://www.dshdesktop.cn/api/downloads/[mac|windows]` to compare `currentVersion` against the latest stable release [dsh-plugin-desktop/src/update-download.ts:13-16]().
*   **State Persistence**: User notification history is stored in a private `state.json` (limited to 4KB) to prevent duplicate alerts for the same version [dsh-plugin-desktop/src/update-lifecycle.ts:19-52]().
*   **Artifact Validation**:
    *   **Windows**: Validates the presence of `MZ` and `PE` signatures in the downloaded `.exe` [dsh-plugin-desktop/src/update-download.ts:78-80]().
    *   **macOS**: Validates the `koly` trailer magic in the `.dmg` file [dsh-plugin-desktop/src/update-download.ts:76-77]().
*   **Atomic Downloads**: Installers are written to a `.partial` file and only renamed to the final destination after successful validation [dsh-plugin-desktop/src/update-download.ts:137-144]().
*   **Cleanup**: The system tracks `pending-installer.json` to allow the application to clean up artifacts after a successful upgrade [dsh-plugin-desktop/src/update-download.ts:96-98]().

**Sources:**
- `dsh-plugin-desktop/src/update-download.ts:104-156` (Download and validation logic)
- `dsh-plugin-desktop/src/update-lifecycle.ts:129-135` (Notification logic)

---

## Desktop Terminal

The Desktop Terminal feature provides an isolated shell environment pre-configured for a specific DSH profile. It shims `node`, `pnpm`, and `dsh` to ensure they execute within the Electron-based runtime context.

### Shim Generation & Environment

When a terminal is opened, the system creates a temporary `stateDir` containing platform-specific shims.

| Entity | Role |
| :--- | :--- |
| `dsh` Shim | Injects `--profile` and calls `dsh-terminal-bootstrap.js` via Electron [dsh-plugin-desktop/src/desktop-terminal.ts:121-123](). |
| `pnpm` Shim | Configures `npm_config_runtime=electron` and sets headers for native module compilation [dsh-plugin-desktop/src/desktop-terminal.ts:124-125](). |
| `node` Shim | Aliases the Electron executable with `ELECTRON_RUN_AS_NODE=1` [dsh-plugin-desktop/src/desktop-terminal.ts:126-127](). |
| `welcome` Script | An interactive script that prints the profile status and sets the shell `PATH` [dsh-plugin-desktop/src/desktop-terminal.ts:128-129](). |

**Terminal Bootstrap Mapping**

```mermaid
graph LR
  subgraph "Code Entities"
    Launch["openDesktopTerminal()"]
    Bootstrap["runDesktopDshCli()"]
    Recovery["DesktopInstallRecoveryStore"]
  end

  subgraph "System Concepts"
    Env["Process Environment"]
    Profile["Active Profile Context"]
    Shim["PATH Shims"]
  end

  Launch -- "generates" --> Shim
  Shim -- "sets" --> Env
  Env -- "consumed by" --> Bootstrap
  Bootstrap -- "wraps 'plugin add'" --> Recovery
  Recovery -- "ensures" --> Profile
```

**Sources:**
- `dsh-plugin-desktop/src/desktop-terminal.ts:118-133` (`DesktopTerminalLaunch` interface)
- `dsh-plugin-desktop/src/desktop-cli.ts:172-183` (`runDesktopDshCli` implementation)

### Execution Safety & Recovery

1.  **ELECTRON_RUN_AS_NODE**: The bootstrap script (`desktop-cli.ts`) explicitly clears this environment variable before invoking the `dsh` entry point to prevent Electron-specific behaviors from leaking into child processes [dsh-plugin-desktop/src/desktop-cli.ts:22-26]().
2.  **Install Recovery**: When running `dsh plugin add` within the terminal, the command is wrapped in a `DesktopInstallRecoveryStore` transaction. This ensures that if a plugin installation fails mid-way, the Desktop's startup recovery system can detect and roll back the changes [dsh-plugin-desktop/src/desktop-cli.ts:116-163]().
3.  **Profile Isolation**: Shims are stored in a directory named by a SHA-256 hash of the profile name, ensuring that multiple open terminals for different profiles do not conflict [dsh-plugin-desktop/src/desktop-terminal.ts:141-146]().

### Windows-Specific Launching

On Windows, the terminal attempts to locate `wt.exe` (Windows Terminal). If unavailable, it falls back to `powershell.exe` or `cmd.exe`. It uses a "Welcome Broker" script to ensure the environment variables are correctly inherited by the interactive shell session [dsh-plugin-desktop/src/desktop-terminal.ts:22-31]().

**Sources:**
- `dsh-plugin-desktop/src/desktop-terminal.ts:187-210` (Windows launcher logic)
- `dsh-plugin-desktop/tests/desktop-terminal.spec.ts:106-116` (Profile isolation tests)

---

# Page: Build Infrastructure & Patches

# Build Infrastructure & Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.zh.md](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.zh.md)
- [dsh-community-market/package.json](dsh-community-market/package.json)
- [dsh-community-market/scripts/verify-client-loader.mjs](dsh-community-market/scripts/verify-client-loader.mjs)
- [dsh-plugin-desktop/package.json](dsh-plugin-desktop/package.json)
- [dsh-plugin-desktop/scripts/package-dir.mjs](dsh-plugin-desktop/scripts/package-dir.mjs)
- [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts](dsh-plugin-desktop/scripts/verify-packaged-runtime.ts)
- [dsh-plugin-desktop/tests/package.spec.ts](dsh-plugin-desktop/tests/package.spec.ts)
- [dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts](dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts)
- [dsh-plugin-desktop/tsdown.config.ts](dsh-plugin-desktop/tsdown.config.ts)
- [patches/app-builder-lib@26.15.7.patch](patches/app-builder-lib@26.15.7.patch)
- [patches/dsh-app-boot@0.1.1-rc.2.patch](patches/dsh-app-boot@0.1.1-rc.2.patch)
- [patches/dsh-client-ui-directory-picker-browse@0.1.1-rc.2.patch](patches/dsh-client-ui-directory-picker-browse@0.1.1-rc.2.patch)
- [patches/dsh-client-ui-settings-models@0.1.1-rc.2.patch](patches/dsh-client-ui-settings-models@0.1.1-rc.2.patch)
- [patches/dsh-client-ui-trajectory@0.1.1-rc.2.patch](patches/dsh-client-ui-trajectory@0.1.1-rc.2.patch)
- [patches/dsh-client-ui-workspace@0.1.1-rc.2.patch](patches/dsh-client-ui-workspace@0.1.1-rc.2.patch)
- [patches/dsh-llm-deepseek@0.1.1-rc.2.patch](patches/dsh-llm-deepseek@0.1.1-rc.2.patch)
- [scripts/bilingual-docs.mjs](scripts/bilingual-docs.mjs)
- [scripts/bilingual-docs.test.mjs](scripts/bilingual-docs.test.mjs)
- [scripts/market-dependency-direction.mjs](scripts/market-dependency-direction.mjs)
- [scripts/market-dependency-direction.test.mjs](scripts/market-dependency-direction.test.mjs)
- [scripts/verify-bilingual-docs.mjs](scripts/verify-bilingual-docs.mjs)
- [scripts/verify-layout.mjs](scripts/verify-layout.mjs)
- [scripts/verify-market-dependency-direction.mjs](scripts/verify-market-dependency-direction.mjs)
- [yarn.lock](yarn.lock)

</details>



This page provides a high-level overview of the build pipeline and the patching strategy used to maintain compatibility between the DSH Desktop shell and the upstream DeepSeek Harness (DSH) core. The infrastructure is designed to handle multi-entrypoint builds for Electron, native UI bundling, and strict enforcement of repository layout invariants.

## Build Pipeline Overview

The project utilizes a hybrid build system centered around `tsdown` for Node.js logic and `vite` for native UI surfaces. The `dsh-plugin-desktop` workspace serves as the primary build target, generating artifacts for the Electron main process, preloads, and various CLI shims.

### Build Toolchain
*   **tsdown**: Used for the majority of the backend logic, including the main process, profile management, and diagnostics workers. It is configured with multiple entrypoints in `dsh-plugin-desktop/tsdown.config.ts` [dsh-plugin-desktop/tsdown.config.ts:5-106]().
*   **Vite**: Specifically handles the compilation of native UI components (like the recovery and profile creation windows) using `vite.native-ui.config.ts` [dsh-plugin-desktop/package.json:117]().
*   **TypeScript (tsc)**: Used for generating declaration files (`.d.ts`) and performing static type checking across the workspaces [dsh-plugin-desktop/package.json:117-118]().

For details, see [tsdown Build System & Entrypoints](#8.1).

### Build Entrypoints Relationship
The following diagram illustrates how different source files are mapped to their respective build artifacts within the `lib/` directory.

**Source to Artifact Mapping**
```mermaid
graph TD
    subgraph "Source Space (src/)"
        S_Main["main.ts"]
        S_Bin["bin.ts"]
        S_Client["client/index.ts"]
        S_Diag["diagnostic-export-worker.ts"]
        S_ACL["windows-acl-runner.ts"]
    end

    subgraph "Build Artifacts (lib/)"
        A_Main["main.js (ESM)"]
        A_Bin["bin.js (ESM + Shebang)"]
        A_Client["client.js (CJS Wrapper)"]
        A_Diag["diagnostic-export-worker.js"]
        A_ACL["windows-acl-runner.js"]
    end

    S_Main -- "tsdown (node)" --> A_Main
    S_Bin -- "tsdown (banner)" --> A_Bin
    S_Client -- "tsdown (browser/cjs)" --> A_Client
    S_Diag -- "tsdown" --> A_Diag
    S_ACL -- "tsdown" --> A_ACL

    style A_Client stroke-dasharray: 5 5
```
Sources: [dsh-plugin-desktop/tsdown.config.ts:5-106]()

## Yarn Patches & Resolutions

To ensure the upstream DSH core functions correctly within a sandboxed Electron environment, several patches are applied during the `yarn install` process. These patches reside in the `patches/` directory and are managed via Yarn 4's `resolutions` block [dsh-plugin-desktop/tests/package.spec.ts:160-164]().

### Key Patched Packages
*   **app-builder-lib**: Modified to support `ManifestLongPathAware` in NSIS installers and to fix macOS keychain partition list issues during code signing [patches/app-builder-lib@26.15.7.patch:1-55]().
*   **dsh-app-boot**: Patched to handle empty patch layers gracefully during the boot sequence [dsh-plugin-desktop/tests/package.spec.ts:159-165]().
*   **dsh-web-app / dsh-client-ui-***: Various UI patches to ensure compatibility with the desktop's custom frame and presentation modes.
*   **dsh-sandbox-windows-acl**: Specific adjustments for the Windows privilege escalation runner.

For details, see [Yarn Patches & Dependency Resolutions](#8.2).

## Verification Systems

The codebase employs several "fail-loud" verification scripts to maintain repository health and consistency.

### Invariant Enforcement
| Script | Purpose |
| :--- | :--- |
| `verify-layout.mjs` | Ensures Yarn 4 is pinned, workspace members are correct, and submodules match `upstream.json` [scripts/verify-layout.mjs:21-112](). |
| `verify-packaged-runtime.ts` | Validates that all required files (e.g., `package.json`, `main.js`, `pnpm.mjs`) are present in the final `app.asar` [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:31-93](). |
| `verify-bilingual-docs.mjs` | Checks that English and Chinese documentation files remain in sync by comparing hashes recorded in `.i18n.yaml` files [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml:1-5](). |
| `verify-market-dependency-direction.mjs` | Enforces that `dsh-community-market` does not introduce illegal circular dependencies back into the desktop core. |

### Dependency Flow & Constraints
The following diagram shows the enforced dependency directions and the boundaries verified by `verify-layout.mjs`.

**System Dependency Constraints**
```mermaid
graph LR
    subgraph "Upstream (submodule)"
        DSH_Core["@deepseek-ai/dsh"]
    end

    subgraph "Desktop Workspace"
        DPD["dsh-plugin-desktop"]
        DCM["dsh-community-market"]
        DCF["dsh-community-fabric"]
    end

    DPD -- "pins runtime version" --> DSH_Core
    DCM -- "peerDependency" --> DPD
    DCM -- "restricted" --> DSH_Core
    
    DPD -. "verify-layout.mjs" .-> DSH_Core
    DCM -. "market-dependency-direction" .-> DPD
```
Sources: [scripts/verify-layout.mjs:106-110](), [dsh-community-market/package.json:81-113]()

---

# Page: tsdown Build System & Entrypoints

# 8.1 tsdown Build System & Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsh-plugin-desktop/package.json](dsh-plugin-desktop/package.json)
- [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts](dsh-plugin-desktop/scripts/verify-packaged-runtime.ts)
- [dsh-plugin-desktop/src/bin.ts](dsh-plugin-desktop/src/bin.ts)
- [dsh-plugin-desktop/tests/bin.spec.ts](dsh-plugin-desktop/tests/bin.spec.ts)
- [dsh-plugin-desktop/tests/electron-platform.spec.ts](dsh-plugin-desktop/tests/electron-platform.spec.ts)
- [dsh-plugin-desktop/tests/package.spec.ts](dsh-plugin-desktop/tests/package.spec.ts)
- [dsh-plugin-desktop/tests/theme-presenter.spec.ts](dsh-plugin-desktop/tests/theme-presenter.spec.ts)
- [dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts](dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts)
- [dsh-plugin-desktop/tsconfig.tests.client.json](dsh-plugin-desktop/tsconfig.tests.client.json)
- [dsh-plugin-desktop/tsconfig.tests.json](dsh-plugin-desktop/tsconfig.tests.json)
- [dsh-plugin-desktop/tsdown.config.ts](dsh-plugin-desktop/tsdown.config.ts)

</details>



The DSH Desktop build system is powered by `tsdown` and `vite` to handle a complex multi-entrypoint architecture. This system manages the compilation of the Electron Main process, various CLI utilities, specialized background workers, and the sandboxed Native UI surfaces. A key feature is the custom CommonJS (CJS) client factory wrapper that enables the desktop plugin to integrate with the host's `__ModuleLoader__`.

## Build Pipeline Overview

The build process is orchestrated through `package.json` scripts that sequence icon generation, artifact cleaning, and parallelized compilation of host and client assets.

| Stage | Tool | Purpose |
| :--- | :--- | :--- |
| **Pre-build** | `scripts/generate-*.mjs` | Generates platform-specific icons and tray assets [dsh-plugin-desktop/package.json:117-117](). |
| **Host Build** | `tsdown` | Compiles Node.js entrypoints (Main, CLI, Workers) to ESM [dsh-plugin-desktop/tsdown.config.ts:5-43](). |
| **UI Build** | `vite` | Compiles React-based native UI (Recovery, Profile Create) [dsh-plugin-desktop/package.json:117-117](). |
| **Type Generation** | `tsc` | Emits declaration files for all public exports [dsh-plugin-desktop/package.json:117-117](). |

Sources: [dsh-plugin-desktop/package.json:116-118](), [dsh-plugin-desktop/tsdown.config.ts:5-106]()

## tsdown Configuration & Multi-Entrypoints

The `tsdown.config.ts` file defines four distinct build groups to accommodate different execution environments and module formats.

### 1. Main & Utility Entrypoints (ESM)
These entrypoints constitute the core logic of the desktop plugin, targeting Node.js `es2024`.
*   **Main Process**: `src/main.ts` [dsh-plugin-desktop/tsdown.config.ts:33-33]().
*   **Services**: `profile-service`, `diagnostics`, `updates`, `notifications` [dsh-plugin-desktop/tsdown.config.ts:14-29]().
*   **Workers**: `diagnostic-export-worker` [dsh-plugin-desktop/tsdown.config.ts:20-20]().
*   **Windows Subsystems**: `windows-pwsh-sandbox`, `windows-acl-runner` [dsh-plugin-desktop/tsdown.config.ts:31-32]().

### 2. Binary Launcher (ESM with Banner)
The `bin` entrypoint (`src/bin.ts`) is built with a Node.js shebang (`#!/usr/bin/env node`) to allow direct execution as `dsh-desktop` or `dsh-plugin-desktop` [dsh-plugin-desktop/tsdown.config.ts:45-58]().

### 3. Electron Preload (CJS)
The `preload.cjs` script is built as CommonJS to satisfy Electron's `contextBridge` requirements [dsh-plugin-desktop/tsdown.config.ts:91-105]().

### 4. Client Factory (CJS Wrapper)
The most specialized entrypoint is the `client`, which uses a custom `banner` and `footer` to wrap the entire bundle in a `__ModuleLoader__` factory [dsh-plugin-desktop/tsdown.config.ts:60-89]().

### Entrypoint Distribution Diagram

```mermaid
graph TD
    subgraph "Build Infrastructure (tsdown)"
        Config["tsdown.config.ts"]
    end

    subgraph "ESM Outputs (lib/*.js)"
        Main["main.js"]
        Diag["diagnostics.js"]
        Worker["diagnostic-export-worker.js"]
        ACL["windows-acl-runner.js"]
    end

    subgraph "CJS Outputs (lib/*.js)"
        Preload["preload.cjs"]
        Client["client.js (Wrapped)"]
    end

    subgraph "CLI Outputs (lib/bin.js)"
        Bin["bin.js (Shebang)"]
    end

    Config --> Main
    Config --> Diag
    Config --> Worker
    Config --> ACL
    Config --> Preload
    Config --> Client
    Config --> Bin

    style Client stroke-dasharray: 5 5
```
Sources: [dsh-plugin-desktop/tsdown.config.ts:5-106](), [dsh-plugin-desktop/package.json:17-20]()

## The Client Factory Wrapper

The desktop client bundle (`src/client/index.ts`) is consumed by the host's plugin loader. Because the host expects a specific injection format, `tsdown` is configured to wrap the CJS output in a factory function that registers itself with the global `__ModuleLoader__`.

### Implementation Detail
The `outputOptions` in `tsdown.config.ts` define the wrapping logic:
*   **Banner**: `window.__ModuleLoader__.load({ id: 'dsh-plugin-desktop', factory: (require) => {` [dsh-plugin-desktop/tsdown.config.ts:85-85]()
*   **Intro**: `var module = { exports: {} }; var exports = module.exports;` [dsh-plugin-desktop/tsdown.config.ts:87-87]()
*   **Footer**: `return module.exports; } });` [dsh-plugin-desktop/tsdown.config.ts:86-86]()

This allows the client bundle to behave like a standard module while maintaining compatibility with the host's sandboxed script execution.

Sources: [dsh-plugin-desktop/tsdown.config.ts:60-89]()

## Packaged Runtime Verification

The build system includes a rigorous verification layer (`scripts/verify-packaged-runtime.ts`) that runs after the Electron packaging process. This ensures that all necessary entrypoints are present in the `app.asar` and that native binaries (like `node-pty`) are correctly placed in `app.asar.unpacked`.

### Verification Targets
*   **Required ASAR Entries**: `main.js`, `client.js`, `pnpm.js`, and native UI HTML files [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:32-58]().
*   **Unpacked Mirror**: Files that must exist physically on disk for symlinking, such as `cordis.patch.yml` and `node_modules/pnpm` [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:61-93]().
*   **Windows Native Modules**: Verification of `conpty.node` and `OpenConsole.exe` for the `node-pty` dependency [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:96-101]().

### Runtime Entity Mapping

```mermaid
graph LR
    subgraph "Source Code Space"
        S_Main["src/main.ts"]
        S_CLI["src/bin.ts"]
        S_Worker["src/diagnostic-export-worker.ts"]
        S_UI["src/native-ui/recovery.tsx"]
    end

    subgraph "Code Entity Space (Compiled)"
        E_Main["lib/main.js"]
        E_Bin["lib/bin.js"]
        E_Worker["lib/diagnostic-export-worker.js"]
        E_UI["lib/native-ui/recovery.html"]
    end

    subgraph "Package Space (app.asar)"
        P_Main["REQUIRED_PACKAGED_RUNTIME_ENTRIES"]
        P_Unpacked["REQUIRED_UNPACKED_RUNTIME_ENTRIES"]
    end

    S_Main --> E_Main
    S_CLI --> E_Bin
    S_Worker --> E_Worker
    S_UI --> E_UI

    E_Main --> P_Main
    E_Worker --> P_Main
    E_UI --> P_Main
    E_Main --> P_Unpacked
```
Sources: [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:32-93](), [dsh-plugin-desktop/tsdown.config.ts:8-34]()

## NPM Launcher (`bin.ts`)

The `dsh-plugin-desktop` package provides a headless-safe launcher (`src/bin.ts`) that handles basic CLI operations before deciding whether to spawn the Electron process.

### Key Functions
*   `parseDesktopCli(argv)`: Handles `--export-diagnostics`, `--help`, and `--version` [dsh-plugin-desktop/src/bin.ts:29-35]().
*   `defaultDesktopUserDataDirectory()`: Resolves the platform-specific data path (e.g., `%APPDATA%\DSH Desktop` on Windows) without requiring Electron to be loaded [dsh-plugin-desktop/src/bin.ts:45-61]().
*   `launchElectron()`: Dynamically imports `electron` and spawns the main process using the compiled `lib/main.js` [dsh-plugin-desktop/src/bin.ts:69-97]().

Sources: [dsh-plugin-desktop/src/bin.ts:1-133](), [dsh-plugin-desktop/tests/bin.spec.ts:15-71]()

---

# Page: Yarn Patches & Dependency Resolutions

# Yarn Patches & Dependency Resolutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.yarn/patches/dshmarket-npm-1.17.1-d9fe6da08c.patch](.yarn/patches/dshmarket-npm-1.17.1-d9fe6da08c.patch)
- [dsh-community-market/package.json](dsh-community-market/package.json)
- [dsh-community-market/scripts/verify-client-loader.mjs](dsh-community-market/scripts/verify-client-loader.mjs)
- [dsh-plugin-desktop/src/desktop-plugins.ts](dsh-plugin-desktop/src/desktop-plugins.ts)
- [dsh-plugin-desktop/tests/desktop-plugins.spec.ts](dsh-plugin-desktop/tests/desktop-plugins.spec.ts)
- [dsh-plugin-desktop/tests/dshmarket-compat.spec.ts](dsh-plugin-desktop/tests/dshmarket-compat.spec.ts)
- [dsh-plugin-desktop/tests/market-pnpm-integration.spec.ts](dsh-plugin-desktop/tests/market-pnpm-integration.spec.ts)
- [patches/app-builder-lib@26.15.7.patch](patches/app-builder-lib@26.15.7.patch)
- [patches/dsh-app-boot@0.1.1-rc.2.patch](patches/dsh-app-boot@0.1.1-rc.2.patch)
- [patches/dsh-client-ui-directory-picker-browse@0.1.1-rc.2.patch](patches/dsh-client-ui-directory-picker-browse@0.1.1-rc.2.patch)
- [patches/dsh-client-ui-settings-models@0.1.1-rc.2.patch](patches/dsh-client-ui-settings-models@0.1.1-rc.2.patch)
- [patches/dsh-client-ui-trajectory@0.1.1-rc.2.patch](patches/dsh-client-ui-trajectory@0.1.1-rc.2.patch)
- [patches/dsh-client-ui-workspace@0.1.1-rc.2.patch](patches/dsh-client-ui-workspace@0.1.1-rc.2.patch)
- [patches/dsh-llm-deepseek@0.1.1-rc.2.patch](patches/dsh-llm-deepseek@0.1.1-rc.2.patch)
- [yarn.lock](yarn.lock)

</details>



This page documents the modifications applied to upstream dependencies and the version pinning strategy used in the DSH Desktop monorepo. These interventions ensure compatibility between the sandboxed Electron environment and the standard DeepSeek Harness (DSH) ecosystem.

## Overview

DSH Desktop utilizes Yarn 4's `patch:` protocol and a global `resolutions` block to address three primary technical requirements:
1.  **Platform-Specific Fixes**: Adjusting `app-builder-lib` for macOS code signing and Windows long-path support.
2.  **Host-Desktop Bridging**: Modifying `dsh-market` to support managed installations via the `desktopPnpm` service.
3.  **Stability Pinning**: Enforcing a strict version boundary (`0.1.1-rc.2`) across all DSH core packages to prevent generation drift.

---

## 1. Upstream Build Patches (`app-builder-lib`)

The `app-builder-lib` package (used by `electron-builder`) is patched to support advanced packaging requirements for DSH Desktop.

### macOS Code Signing
The patch for `out/codeSign/macCodeSign.js` fixes an issue where the keychain password was not correctly passed to the `set-key-partition-list` command, which often caused CI hangs during signing [patches/app-builder-lib@26.15.7.patch:1-24]().

### Windows NSIS Manifests
The installer templates are modified to enable `ManifestLongPathAware`. This is critical for DSH Desktop because deep `node_modules` structures in user profiles often exceed the MAX_PATH (260 character) limit [patches/app-builder-lib@26.15.7.patch:25-30]().

### Process Locking Logic
The NSIS `FIND_PROCESS` macro is updated to use a more precise PowerShell check. Instead of checking if a path starts with the `$INSTDIR`, it now checks for exact filename matches to avoid false positives when multiple versions or portable instances are present [patches/app-builder-lib@26.15.7.patch:31-49]().

**Sources:**
- [patches/app-builder-lib@26.15.7.patch:1-55]()

---

## 2. Community Market Compatibility (`dshmarket`)

The `dshmarket` package (upstream for `dsh-community-market`) requires significant patching to operate within the Desktop's managed runtime.

### Managed Installation Bridge
In a standard environment, `dsh-market` executes `pnpm` directly. In DSH Desktop, it must delegate this to the `DesktopPnpmService` via the `runExternalMarketPluginInstall` method [dsh-community-market/scripts/verify-client-loader.mjs:1-26]().

The patch introduces `desktopInstallIdentity`, which enforces that all managed installations use an exact npm version to ensure profile reproducibility [dsh-community-market/package.json:75-80]().

### UI Self-Update Logic
The client-side UI is patched to correctly identify the package name as `dshmarket` (or its alias `dsh-market`) when checking for updates, ensuring the "Update" button appears correctly in the Desktop's Market tab [.yarn/patches/dshmarket-npm-1.17.1-d9fe6da08c.patch:1-22]().

### Data Flow: Market to Desktop Host
The following diagram illustrates how the patch redirects installation commands from the `dsh-market` plugin to the native `DesktopPnpmService`.

**Market Installation Delegation**
```mermaid
graph TD
    subgraph "Market Plugin Space"
        A["dsh-market UI"] --> B["executeOperation()"]
        B --> C["createDesktopPluginRuntime()"]
    end

    subgraph "Patch Layer (.yarn/patches/dshmarket...)"
        C --> D{is 'add' command?}
        D -- "Yes" --> E["desktopInstallIdentity()"]
        E --> F["service.runExternalMarketPluginInstall()"]
    end

    subgraph "Desktop Host Space"
        F --> G["DesktopPnpmService.run()"]
        G --> H["ChildProcess (pnpm)"]
    end
```

**Sources:**
- [.yarn/patches/dshmarket-npm-1.17.1-d9fe6da08c.patch:23-83]()
- [dsh-plugin-desktop/tests/dshmarket-compat.spec.ts:142-190]()

---

## 3. Core Package Patches

Several `dsh-*` packages are patched to handle edge cases specific to the Desktop's generation lifecycle.

| Package | Purpose |
| :--- | :--- |
| `dsh-app-boot` | Adds safety check for empty YAML patch files to prevent startup crashes [patches/dsh-app-boot@0.1.1-rc.2.patch:1-12](). |
| `dsh-client-ui-settings-models` | Enables API customization (baseURL) for providers even if the user doesn't "own" the identity [patches/dsh-client-ui-settings-models@0.1.1-rc.2.patch:1-22](). |
| `dsh-client-ui-workspace` | Injects `data-dsh-workspace-drop-target` attribute to support native file drag-and-drop into the workspace sidebar [patches/dsh-client-ui-workspace@0.1.1-rc.2.patch:1-12](). |
| `dsh-client-ui-directory-picker-browse` | Fixes CSS scoping issues in the Miller Column view [patches/dsh-client-ui-directory-picker-browse@0.1.1-rc.2.patch:1-10](). |

**Sources:**
- [patches/dsh-app-boot@0.1.1-rc.2.patch:1-12]()
- [patches/dsh-client-ui-settings-models@0.1.1-rc.2.patch:1-22]()

---

## 4. Dependency Resolutions

DSH Desktop pins its core dependencies to the `0.1.1-rc.2` release line. This is enforced in the root `package.json` (via the `resolutions` block) and reflected in `yarn.lock`.

### The `0.1.1-rc.2` Boundary
This specific version is chosen as the "Stability Anchor." The Desktop's `DesktopPluginsService` uses this version to validate that incoming plugins are compatible with the Host's internal Cordis version (`4.0.1`) [dsh-plugin-desktop/src/desktop-plugins.ts:38-43]().

**Entity Mapping: Dependency Constraints**
```mermaid
graph LR
    subgraph "Workspace: dsh-community-market"
        M_JSON["package.json"] -- "peerDependencies" --> RC["@deepseek-ai/dsh-* @ 0.1.1-rc.2"]
    end

    subgraph "Yarn Resolution Engine"
        RC --> Y_LOCK["yarn.lock"]
        Y_LOCK -- "resolution" --> P_RC["0.1.1-rc.2"]
    end

    subgraph "Desktop Runtime"
        P_RC --> IMMUTABLE["IMMUTABLE_BUNDLES"]
        IMMUTABLE --> LIST["DesktopPlugins.list()"]
    end
    
    style P_RC stroke-width:4px
```

### Validation
The `verify-client-loader.mjs` script runs during the build to ensure that no dependency has drifted from the pinned resolution, specifically checking the `dsh` metadata block in `package.json` [dsh-community-market/package.json:38-49]().

**Sources:**
- [yarn.lock:1-184]()
- [dsh-community-market/package.json:81-113]()
- [dsh-plugin-desktop/src/desktop-plugins.ts:154-168]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.i18n.yaml](.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.i18n.yaml)
- [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.md](.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.md)
- [.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.zh.md](.agents/notes/implemented/process/2026-08-15-pinned-upstream-and-isolated-yarn-workspace.zh.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [README.en.md](README.en.md)
- [README.i18n.yaml](README.i18n.yaml)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/community-qq-group.jpg](assets/community-qq-group.jpg)
- [assets/community-wechat-group.png](assets/community-wechat-group.png)
- [docs/architecture.md](docs/architecture.md)
- [dsh-community-fabric/README.i18n.yaml](dsh-community-fabric/README.i18n.yaml)
- [dsh-community-fabric/README.md](dsh-community-fabric/README.md)
- [dsh-community-fabric/README.zh.md](dsh-community-fabric/README.zh.md)
- [dsh-community-fabric/docs/architecture/compatibility-layer.i18n.yaml](dsh-community-fabric/docs/architecture/compatibility-layer.i18n.yaml)
- [dsh-community-fabric/docs/architecture/compatibility-layer.md](dsh-community-fabric/docs/architecture/compatibility-layer.md)
- [dsh-community-fabric/docs/architecture/compatibility-layer.zh.md](dsh-community-fabric/docs/architecture/compatibility-layer.zh.md)
- [dsh-community-fabric/docs/research/mature-plugin-frameworks.i18n.yaml](dsh-community-fabric/docs/research/mature-plugin-frameworks.i18n.yaml)
- [dsh-community-fabric/docs/research/mature-plugin-frameworks.md](dsh-community-fabric/docs/research/mature-plugin-frameworks.md)
- [dsh-community-fabric/docs/research/mature-plugin-frameworks.zh.md](dsh-community-fabric/docs/research/mature-plugin-frameworks.zh.md)
- [dsh-community-fabric/scripts/verify-docs.mjs](dsh-community-fabric/scripts/verify-docs.mjs)
- [dsh-community-market/src/api-types.ts](dsh-community-market/src/api-types.ts)
- [dsh-community-market/src/client/MarketOverlay.tsx](dsh-community-market/src/client/MarketOverlay.tsx)
- [dsh-community-market/src/client/MarketSettingsTab.tsx](dsh-community-market/src/client/MarketSettingsTab.tsx)
- [dsh-community-market/src/client/locales.ts](dsh-community-market/src/client/locales.ts)
- [dsh-community-market/src/client/styles.ts](dsh-community-market/src/client/styles.ts)
- [dsh-community-market/tests/browser-plugin.spec.ts](dsh-community-market/tests/browser-plugin.spec.ts)
- [dsh-community-market/tests/client-api.spec.ts](dsh-community-market/tests/client-api.spec.ts)
- [dsh-community-market/tests/client-overlay.spec.tsx](dsh-community-market/tests/client-overlay.spec.tsx)
- [dsh-community-market/tests/market-settings-tab.spec.tsx](dsh-community-market/tests/market-settings-tab.spec.tsx)
- [dsh-plugin-desktop/package.json](dsh-plugin-desktop/package.json)
- [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts](dsh-plugin-desktop/scripts/verify-packaged-runtime.ts)
- [dsh-plugin-desktop/src/client/AdvancedFrame.tsx](dsh-plugin-desktop/src/client/AdvancedFrame.tsx)
- [dsh-plugin-desktop/src/client/extended-styles.ts](dsh-plugin-desktop/src/client/extended-styles.ts)
- [dsh-plugin-desktop/src/client/index.ts](dsh-plugin-desktop/src/client/index.ts)
- [dsh-plugin-desktop/src/client/styles.ts](dsh-plugin-desktop/src/client/styles.ts)
- [dsh-plugin-desktop/src/electron-runtime.ts](dsh-plugin-desktop/src/electron-runtime.ts)
- [dsh-plugin-desktop/src/electron-shell-generation.ts](dsh-plugin-desktop/src/electron-shell-generation.ts)
- [dsh-plugin-desktop/src/index.ts](dsh-plugin-desktop/src/index.ts)
- [dsh-plugin-desktop/src/main.ts](dsh-plugin-desktop/src/main.ts)
- [dsh-plugin-desktop/src/module-resolution.ts](dsh-plugin-desktop/src/module-resolution.ts)
- [dsh-plugin-desktop/src/packaged-runtime-path.ts](dsh-plugin-desktop/src/packaged-runtime-path.ts)
- [dsh-plugin-desktop/src/profile.ts](dsh-plugin-desktop/src/profile.ts)
- [dsh-plugin-desktop/src/runtime.ts](dsh-plugin-desktop/src/runtime.ts)
- [dsh-plugin-desktop/tests/client-environment.spec.ts](dsh-plugin-desktop/tests/client-environment.spec.ts)
- [dsh-plugin-desktop/tests/desktop-cli.spec.ts](dsh-plugin-desktop/tests/desktop-cli.spec.ts)
- [dsh-plugin-desktop/tests/electron-runtime.spec.ts](dsh-plugin-desktop/tests/electron-runtime.spec.ts)
- [dsh-plugin-desktop/tests/module-resolution.spec.ts](dsh-plugin-desktop/tests/module-resolution.spec.ts)
- [dsh-plugin-desktop/tests/package.spec.ts](dsh-plugin-desktop/tests/package.spec.ts)
- [dsh-plugin-desktop/tests/plugin.spec.ts](dsh-plugin-desktop/tests/plugin.spec.ts)
- [dsh-plugin-desktop/tests/profile.spec.ts](dsh-plugin-desktop/tests/profile.spec.ts)
- [dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts](dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts)
- [dsh-plugin-desktop/tsdown.config.ts](dsh-plugin-desktop/tsdown.config.ts)
- [package.json](package.json)
- [upstream.json](upstream.json)

</details>



This glossary defines the technical terms, architectural concepts, and domain-specific abbreviations used within the DSH Desktop codebase. It serves as a reference for onboarding engineers to map natural language concepts to specific code entities and implementation details.

## Core Architectural Concepts

### Generation
A **Generation** represents a single lifecycle instance of the DSH Host and its associated native resources (windows, tray, listeners).
*   **Implementation**: Managed by `ElectronShellGeneration` [dsh-plugin-desktop/src/electron-shell-generation.ts]().
*   **Data Flow**: When a profile is switched or the app restarts, the current generation is disposed of via a `release()` call, and a new one is instantiated [docs/architecture.md:31-33]().
*   **Invariants**: Service references and subprocess handles cannot be cached across generations [docs/architecture.md:31-33]().

### Host-Client Model
DSH Desktop follows a decoupled model where the "Host" provides services and the "Client" provides the UI.
*   **Host**: The Cordis-based root process managing agents, models, and desktop services like `desktopProfiles` [docs/architecture.md:35-36]().
*   **Client**: The sandboxed React-based Web UI that communicates with the Host via a loopback carrier [docs/architecture.md:37-37]().

### Loopback Carrier
A security-constrained HTTP and WebSocket bridge that exposes the Host's capabilities to the sandboxed Electron renderer.
*   **Security**: Restricted to `127.0.0.1` to prevent external access [docs/architecture.md:5-6]().
*   **Implementation**: Handled by the `webserver` export in the desktop plugin [dsh-plugin-desktop/package.json:34-37]().

### Presentation Modes
The desktop shell supports three distinct visual and functional modes for the renderer:
| Mode | Description | Code Reference |
| :--- | :--- | :--- |
| **Compatibility** | Runs the upstream UI with a minimal 36px desktop frame. | `compatibility` [dsh-plugin-desktop/src/electron-runtime.ts:67-67]() |
| **Extended** | Replaces the official root layout with a desktop-owned sidebar and frame. | `extended` [dsh-plugin-desktop/src/electron-runtime.ts:67-67]() |
| **Advanced** | A high-density mode with compact caption geometry. | `advanced` [dsh-plugin-desktop/src/electron-runtime.ts:68-68]() |

---

## Code Entity Mapping: Startup & Recovery

The following diagram bridges the natural language startup phases to the specific classes and controllers responsible for them.

**Startup and Recovery Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Startup Entry"]
        B["Recovery Logic"]
        C["Profile Selection"]
        D["Health Check"]
    end

    subgraph "Code Entity Space"
        A1["main.ts / boot()"]
        B1["DesktopStartupRecoveryController"]
        C1["prepareDesktopProfile()"]
        D1["DesktopRendererHealthGate"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 --> C1
    C1 --> D1
    D1 -- "Failure" --> B1
    B1 --> A1
```
**Sources**: [dsh-plugin-desktop/src/main.ts:1-82](), [dsh-plugin-desktop/src/renderer-health.ts:36-40](), [dsh-plugin-desktop/src/profile.ts:86-88]().

---

## Domain Terms & Abbreviations

### ASAR (Electron Archive)
The read-only archive format used to package the application.
*   **Unpacked Policy**: Files requiring physical execution (like `pnpm` or `node-pty`) are excluded from the ASAR via `asarUnpack` and placed in `app.asar.unpacked` [dsh-plugin-desktop/tests/package.spec.ts:32-32]().
*   **Path Translation**: Handled by `packagedDependencyPath` to resolve real filesystem paths from within the ASAR [dsh-plugin-desktop/src/packaged-runtime-path.ts]().

### Cordis
The underlying plugin framework used by both upstream DeepSeek Harness and DSH Desktop.
*   **Role**: Manages service injection, lifecycle events, and plugin composition [README.md:146-147]().

### DSH CLI
A specialized bootstrap utility used to run commands within the context of a specific profile.
*   **Implementation**: `lib/bin.js` (aliased as `dsh-desktop`) [dsh-plugin-desktop/package.json:17-20]().
*   **Function**: Handles `ELECTRON_RUN_AS_NODE` sanitization and injects profile-specific environment variables [dsh-plugin-desktop/src/main.ts:111-112]().

### Last-Known-Good (LKG)
A mechanism that records a profile's state only after the renderer successfully boots and passes health checks.
*   **Logic**: If a startup fails, the system can offer to roll back to the LKG state [dsh-plugin-desktop/src/main.ts:29-30]().
*   **Storage**: Managed by `DesktopProfileCheckpoint` [dsh-plugin-desktop/src/main.ts:89-89]().

### Profile Layering
The process of composing a runtime environment by merging different configuration sources.
1.  **Base Bundles**: Upstream DSH core.
2.  **Desktop Layer**: Native shell and services.
3.  **Third-Party**: Community plugins.
4.  **User Patches**: Local overrides defined in `profile.patch.yml`.
*   **Source**: `prepareDesktopProfile` [dsh-plugin-desktop/src/profile.ts:86-88]().

---

## Code Entity Mapping: Plugin Marketplace

This diagram maps the Community Market UI concepts to the host-side services and data structures.

**Marketplace Data Flow**
```mermaid
graph LR
    subgraph "Renderer (UI)"
        UI["MarketSettingsTab.tsx"]
        Overlay["MarketOverlay.tsx"]
    end

    subgraph "Host (Logic)"
        Catalog["CatalogService"]
        Receipt["MarketInstallReceipt"]
        Store["SourceStore"]
    end

    UI -- "fetch catalog" --> Catalog
    UI -- "request install" --> Receipt
    Overlay -- "read sources" --> Store
```
**Sources**: [dsh-community-market/src/client/MarketSettingsTab.tsx](), [dsh-community-market/src/api-types.ts]().

---

## Service Contracts

The desktop plugin exposes two primary services to the Cordis registry for use by other plugins.

### `desktopProfiles`
Handles profile lifecycle management.
*   **Key Methods**:
    *   `list()`: Returns all available profiles [dsh-plugin-desktop/src/main.ts:58-58]().
    *   `select(name)`: Switches the active profile and triggers a restart [dsh-plugin-desktop/src/main.ts:62-62]().
    *   `current`: Property returning the active profile metadata [dsh-plugin-desktop/src/profile-manager.ts]().

### `desktopPnpm`
Provides a managed interface to the bundled `pnpm` runtime.
*   **Key Methods**:
    *   `run(args)`: Executes a raw pnpm command [dsh-plugin-desktop/src/main.ts:20-20]().
    *   `runPlugin(plugin, args)`: Executes a command scoped to a specific plugin's directory [docs/architecture.md:54-55]().

---

## System Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **ACL** | Access Control List | Windows-specific permissions runner (`windows-acl-runner`) [dsh-plugin-desktop/tsdown.config.ts](). |
| **NSIS** | Nullsoft Scriptable Install System | The Windows installer packaging format [dsh-plugin-desktop/package.json:135-135](). |
| **DMG** | Disk Image | The macOS distribution format [dsh-plugin-desktop/package.json:134-134](). |
| **WAL** | Write-Ahead Log | Used by `DesktopInstallRecoveryStore` to track plugin operations safely [dsh-plugin-desktop/src/install-recovery.ts:49-53](). |
| **IPC** | Inter-Process Communication | Electron's message passing (minimized in this architecture in favor of Loopback) [docs/architecture.md:5-6](). |

**Sources**:
*   Architecture and Core Concepts: [docs/architecture.md:1-71](), [README.md:1-152]()
*   Plugin and Service Definitions: [dsh-plugin-desktop/package.json:1-170](), [dsh-plugin-desktop/src/electron-runtime.ts:1-165]()
*   Startup and Main Entry: [dsh-plugin-desktop/src/main.ts:1-185]()
*   CI and Build Infrastructure: [.github/workflows/ci.yml:1-172](), [dsh-plugin-desktop/tsdown.config.ts]()