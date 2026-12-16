<!-- source: DeepWiki mcp.deepwiki.com · repo anywhere-labs/dsh-desktop · page 3 Desktop Plugin (dsh-plugin-desktop) · fetched 2026-11-19 -->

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

