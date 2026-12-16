<!-- source: DeepWiki mcp.deepwiki.com · repo masterflai/pmca-re-reloaded · extra page GUI Frontend Build Toolchain · fetched 2026-11-16 -->

# GUI Frontend Build Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-gui/package-lock.json](crates/pmca-gui/package-lock.json)
- [crates/pmca-gui/package.json](crates/pmca-gui/package.json)
- [crates/pmca-gui/src/update.ts](crates/pmca-gui/src/update.ts)

</details>



## Purpose and Scope
This document details the frontend build toolchain, configuration, and update-checking architecture for the Tauri-based graphical user interface (`pmca-gui`). It covers the integration of Vite, TypeScript configuration, bundler bindings (Rolldown), style processors (LightningCSS), npm task definitions, and the client-side update check workflow interacting with the Tauri backend.

---

## 1. Build Toolchain Configuration and Dependencies
The `pmca-gui` frontend is a modern single-page application built without heavy framework abstractions, relying on native DOM manipulation, TypeScript, and Vite. The build configuration is defined in `crates/pmca-gui/package.json` [crates/pmca-gui/package.json:1-21](), which specifies dependencies like `@tauri-apps/api` [crates/pmca-gui/package.json:13-15]() and development dependencies including `typescript` and `vite` [crates/pmca-gui/package.json:16-20]().

Under the hood, modern bundling infrastructure utilizes Rolldown native bindings (such as `@rolldown/binding-darwin-arm64`, `@rolldown/binding-linux-x64-gnu`, etc.) declared in the lockfile [crates/pmca-gui/package-lock.json:29-212](), providing high-performance compilation and asset handling.

```mermaid
graph TD
    sub5[""ToolchainGraph""]
    Pkg[""package.json""] --> Vite[""vite""]
    Pkg --> TSC[""typescript""]
    Lock[""package-lock.json""] --> Rolldown[""@rolldown/bindings""]
    Vite --> Rolldown
    Vite --> LightningCSS[""LightningCSS""]
```
*Sources: [crates/pmca-gui/package.json:1-21](), [crates/pmca-gui/package-lock.json:29-212]()*

---

## 2. NPM Scripts and Execution Workflow
The development and build lifecycle is orchestrated via standard scripts defined in `crates/pmca-gui/package.json` [crates/pmca-gui/package.json:7-12]():

- `dev`: Launches the Vite development server (`vite`) [crates/pmca-gui/package.json:8]().
- `typecheck`: Runs the TypeScript compiler without emitting files (`tsc --noEmit`) to validate types [crates/pmca-gui/package.json:9]().
- `build`: Executes type checking followed by the production Vite build (`tsc --noEmit && vite build`) [crates/pmca-gui/package.json:10]().
- `tauri`: Proxies commands through the Tauri CLI (`tauri`) [crates/pmca-gui/package.json:11]().

```mermaid
graph TD
    sub6[""BuildPipeline""]
    Dev[""npm run dev""] --> ViteDev[""vite""]
    Build[""npm run build""] --> TypeCheck[""tsc --noEmit""]
    TypeCheck --> ViteBuild[""vite build""]
    Tauri[""npm run tauri""] --> TauriCLI[""@tauri-apps/cli""]
```
*Sources: [crates/pmca-gui/package.json:7-12]()*

---

## 3. Update Check System Implementation
The frontend provides a client-side update notification mechanism implemented in `crates/pmca-gui/src/update.ts`. It interacts with the Tauri backend via IPC to query release statuses.

### Startup and Manual Checks
- `announceUpdate()` checks user preferences (`updateCheckOn`) and calls the backend command `check_for_update` to fetch an `AvailableUpdate` DTO [crates/pmca-gui/src/update.ts:14-25]().
- `checkForUpdateNow()` forces an immediate check regardless of startup configurations, updating button states and displaying banners via `showBanner()` [crates/pmca-gui/src/update.ts:28-49]().

```mermaid
sequenceDiagram
    participant UI as ""update.ts""
    participant Tauri as ""Tauri Backend""
    UI->>Tauri: invoke("check_for_update")
    alt Update Available
        Tauri-->>UI: AvailableUpdate DTO
        UI->>UI: showUpdate(update)
        UI->>UI: showBanner()
    else No Update
        Tauri-->>UI: null
        UI->>UI: showDone(status, trFill)
    end
```
*Sources: [crates/pmca-gui/src/update.ts:14-49]()*

### DOM Banner and Preference Synchronization
When an update is found or a manual check concludes, `showUpdate()` constructs status banners containing clipboard copy buttons for the release URL [crates/pmca-gui/src/update.ts:51-74](). Additionally, `syncUpdateToggles()` and `startupChoice()` synchronize checkbox states with local preferences, allowing users to toggle startup checks directly from the notification banner [crates/pmca-gui/src/update.ts:77-114](). Banners can be dismissed via `showBanner()` element removal handlers [crates/pmca-gui/src/update.ts:120-136]().

*Sources: [crates/pmca-gui/src/update.ts:51-136]()*

---

