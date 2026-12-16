<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · page 2 Desktop Application · fetched 2026-11-12 -->

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/desktop/src/index.ts
- apps/server/src/types/desktop.ts

</details>



## Purpose and Scope

The `apps/desktop` package provides the desktop shell for Toonflow, built using the **Electrobun** framework on top of the Bun runtime [apps/desktop/src/index.ts:13](). It encapsulates the Express backend server, local agent and MCP runtimes, and the Vue 3 web frontend into a cross-platform desktop application. 

This page serves as a high-level overview of the desktop application architecture, startup sequence, embedded server integration, update pipeline, and installer configurations. For detailed technical implementations, refer to the child pages:
- **Startup & Desktop Runtime**: [Startup & Desktop Runtime](#2.1)
- **Update System**: [Update System](#2.2)
- **Installers & Platform Compatibility**: [Installers & Platform Compatibility](#2.3)

**Sources:** [apps/desktop/src/index.ts:1-148](), [apps/server/src/types/desktop.ts:35-54]()

---

## Desktop Application Architecture

The desktop shell manages the complete application lifecycle, from resolving local data directories and displaying native splash screens to bootstrapping the embedded server on an ephemeral port and registering custom protocol handlers (`toonflow://`) [apps/desktop/src/index.ts:73-148]().

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "ElectrobunMainProcess [apps/desktop/src/index.ts]"
        Start["start()"]
        Splash["showNativeSplash()"]
        Protocol["open-url event"]
    end
    
    subgraph "EmbeddedServer [@toonflow/server]"
        CreateApp["createApp()"]
        Listener["app.listen(0)"]
        McpInit["initializeMcpRuntime()"]
    end

    subgraph "PlatformServices"
        WinUpdater["createWindowsUpdater()"]
        RuntimeAPI["DesktopRuntime API"]
    end

    Start -->|"1. Resolve Data Dir"| Splash
    Splash -->|"2. Spawn Server"| CreateApp
    CreateApp --> Listener
    Listener -->|"3. Init MCP"| McpInit
    Start -->|"4. Register Handlers"| Protocol
    Start -->|"5. Bind Desktop Bridge"| RuntimeAPI
```

**Diagram: Desktop Application Startup & Runtime Architecture**

**Sources:** [apps/desktop/src/index.ts:73-148](), [apps/server/src/types/desktop.ts:35-54]()

---

## 2.1 Startup & Desktop Runtime

The startup sequence initializes data directories, detects localization settings, triggers native splash animations, and spins up the backend server on an ephemeral loopback port before mounting the main application window [apps/desktop/src/index.ts:72-143](). It also exposes the `DesktopRuntime` interface to bridge native operations with the webview [apps/server/src/types/desktop.ts:36-58]().

For deep-dive documentation on data directory resolution, locale fallback, native splash handling, ephemeral port binding, MCP runtime initialization, and the `DesktopRuntime` API, see [Startup & Desktop Runtime](#2.1).

**Sources:** [apps/desktop/src/index.ts:72-143](), [apps/server/src/types/desktop.ts:36-58]()

---

## 2.2 Update System

Toonflow implements an end-to-end update pipeline supporting multiple update sources, background check/download/apply endpoints, bspatch + zstd delta patching, and transactional rollbacks via C# helpers (`updateHelper.cs`) with TAR validation [apps/server/src/types/desktop.ts:4-34]().

For details on update manifests, patch application, update state persistence (`desktopUpdateAttempt`), and the frontend update store/UI, see [Update System](#2.2).

**Sources:** [apps/server/src/types/desktop.ts:4-34]()

---

## 2.3 Installers & Platform Compatibility

Packaging and platform compatibility cover Windows NSIS installer scripts, WebView2 runtime detection (`checkWebView2.cs`, `webview2.nsh`), initial plugin seeding (`initializeInstall.ts`), macOS code signing and localization, as well as Intel-Mac compatibility builds (`compat/macIntel`) [apps/desktop/src/index.ts:36-70]().

For comprehensive instructions on packaging, platform scripts, and dependency checks, see [Installers & Platform Compatibility](#2.3).

**Sources:** [apps/desktop/src/index.ts:36-70]()

---

