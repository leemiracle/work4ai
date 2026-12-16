<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 11 Update System · fetched 2026-11-19 -->

# Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/download-extension/src/index.ts](extensions/download-extension/src/index.ts)
- [src-tauri/src/core/downloads/models.rs](src-tauri/src/core/downloads/models.rs)
- [src-tauri/src/core/mod.rs](src-tauri/src/core/mod.rs)
- [src-tauri/src/core/updater/commands.rs](src-tauri/src/core/updater/commands.rs)
- [src-tauri/src/core/updater/custom_updater.rs](src-tauri/src/core/updater/custom_updater.rs)
- [src-tauri/src/core/updater/hmac_client.rs](src-tauri/src/core/updater/hmac_client.rs)
- [src-tauri/src/core/updater/mod.rs](src-tauri/src/core/updater/mod.rs)
- [src-tauri/src/core/updater/session.rs](src-tauri/src/core/updater/session.rs)
- [web-app/src/components/ui/skeleton.tsx](web-app/src/components/ui/skeleton.tsx)
- [web-app/src/containers/dialogs/AppUpdater.tsx](web-app/src/containers/dialogs/AppUpdater.tsx)
- [web-app/src/hooks/__tests__/useAppUpdater.test.ts](web-app/src/hooks/__tests__/useAppUpdater.test.ts)
- [web-app/src/hooks/useAppUpdater.ts](web-app/src/hooks/useAppUpdater.ts)
- [web-app/src/hooks/useGeneralSetting.ts](web-app/src/hooks/useGeneralSetting.ts)
- [web-app/src/routes/settings/general.tsx](web-app/src/routes/settings/general.tsx)
- [web-app/src/services/updater/__tests__/tauri.test.ts](web-app/src/services/updater/__tests__/tauri.test.ts)
- [web-app/src/services/updater/tauri.ts](web-app/src/services/updater/tauri.ts)

</details>



## Purpose and Scope

This document details the update infrastructure for Jan, outlining the dual-updater architecture responsible for managing core application updates and backend inference binaries independently. It covers version checking, HMAC-signed request mechanisms, session/nonce seed management via Tauri stores, download and installation flows, and data folder relocation or factory reset mechanisms.

Sources: `src-tauri/src/core/mod.rs:23-28`, `web-app/src/services/updater/tauri.ts:1-140`

---

## Update Architecture & Dual-Updater Design

Jan implements a **dual-updater architecture** that separates core application updates from specialized backend inference binaries and extensions.

1. **Application Updates**: Manages the UI, core logic, and desktop shell via `TauriUpdaterService` [web-app/src/services/updater/tauri.ts:76-181]() and `tauri-plugin-updater`.
2. **Backend Updates**: Manages engine runtimes like `llama-server` and hardware-specific runtime libraries through extension download and installation flows [extensions/download-extension/src/index.ts:33-105]().

### Diagram: Update Architecture Flow (Code Entity Space)
```mermaid
graph TB
    subgraph "UI Layer"
        GenSettings["GeneralSettings Route\nweb-app/src/routes/settings/general.tsx"]
        AppUpdaterUI["DialogAppUpdater\nweb-app/src/containers/dialogs/AppUpdater.tsx"]
    end

    subgraph "Hooks & Services Layer"
        UseAppUpdater["useAppUpdater()\nweb-app/src/hooks/useAppUpdater.ts"]
        TauriUpdaterSvc["TauriUpdaterService\nweb-app/src/services/updater/tauri.ts"]
        DefaultUpdaterSvc["DefaultUpdaterService\nweb-app/src/services/updater/default.ts"]
    end

    subgraph "Rust Backend Layer"
        CheckUpdatesCmd["check_for_app_updates()\nsrc-tauri/src/core/updater/commands.rs"]
        SessionMgr["get_session_id_with_app()\nsrc-tauri/src/core/updater/session.rs"]
        TauriPlugin["tauri-plugin-updater"]
    end

    GenSettings --> UseAppUpdater
    AppUpdaterUI --> UseAppUpdater
    UseAppUpdater --> TauriUpdaterSvc
    TauriUpdaterSvc --> DefaultUpdaterSvc
    TauriUpdaterSvc --> CheckUpdatesCmd
    CheckUpdatesCmd --> SessionMgr
    TauriUpdaterSvc --> TauriPlugin
```

Sources: `web-app/src/routes/settings/general.tsx:155-170`, `web-app/src/hooks/useAppUpdater.ts:52-138`, `web-app/src/services/updater/tauri.ts:76-126`, `src-tauri/src/core/updater/session.rs:23-53`

---

## Application Updates & Tauri Integration

Application updates are coordinated through the `useAppUpdater` hook [web-app/src/hooks/useAppUpdater.ts:17-248]() and executed via `TauriUpdaterService` [web-app/src/services/updater/tauri.ts:76-181]().

### Version Checking and HMAC Signing
When `TauriUpdaterService.check()` [web-app/src/services/updater/tauri.ts:81-126]() is invoked:
1. It retrieves a persistent nonce seed/session identifier via `getNonceSeed()` [web-app/src/services/updater/tauri.ts:26-64]().
2. It invokes the Rust backend command `check_for_app_updates` with the `nonceSeed` and `currentVersion` parameters [web-app/src/services/updater/tauri.ts:88-97]().
3. If the custom signed endpoint check fails or returns null, it falls back to standard `tauri-plugin-updater` `check()` [web-app/src/services/updater/tauri.ts:108-113]().

### Session and Nonce Seed Management
Session identifiers and nonce seeds are persisted across application restarts using `tauri-plugin-store` in a file named `updater.json` under the `nonce_seed` key [src-tauri/src/core/updater/session.rs:13-17]().

### Diagram: Tauri Update Check Sequence (Code Entity Space)
```mermaid
sequenceDiagram
    autonumber
    participant Hook as "useAppUpdater()\nuseAppUpdater.ts"
    participant Svc as "TauriUpdaterService\ntauri.ts"
    participant Store as "tauri-plugin-store\nupdater.json"
    participant RustCmd as "check_for_app_updates()\ncommands.rs"

    Hook->>Svc: "check()"
    Svc->>Store: "getNonceSeed()"
    Store-->>Svc: "nonce_seed string"
    Svc->>RustCmd: "invoke('check_for_app_updates', { nonceSeed, currentVersion })"
    alt "Custom Check Succeeds"
        RustCmd-->>Svc: "UpdateInfo object"
        Svc-->>Hook: "UpdateInfo"
    else "Custom Check Fails"
        RustCmd-->>Svc: "Error / Null"
        Svc->>Svc: "check() (tauri-plugin-updater fallback)"
        Svc-->>Hook: "UpdateInfo or null"
    end
```

Sources: `web-app/src/hooks/useAppUpdater.ts:52-138`, `web-app/src/services/updater/tauri.ts:26-126`, `src-tauri/src/core/updater/session.rs:10-53`

---

## Installation Flow and Lifecycle Handling

When an update is ready for installation, the application ensures safe process termination and resource cleanup prior to swapping binaries.

1. **Download Phase**: `downloadAndInstallWithProgress()` downloads the update stream while dispatching progress events (`Started`, `Progress`, `Finished`) to update UI state and emit `AppEvent.onAppUpdateDownloadUpdate` events [web-app/src/hooks/useAppUpdater.ts:175-220]().
2. **Resource Shutdown**: Once download and verification complete successfully, `invoke('shutdown_for_update')` stops active sidecars, agent shells, and inference servers [web-app/src/services/updater/tauri.ts:164-164]().
3. **Installation & Fallback**: `update.install()` executes the platform installer. If installation fails, active MCP servers are restarted via `invoke('restart_mcp_servers')` to restore operational state [web-app/src/services/updater/tauri.ts:166-174]().

Sources: `web-app/src/hooks/useAppUpdater.ts:155-235`, `web-app/src/services/updater/tauri.ts:141-180`

---

## Data Management, Relocation, and Factory Reset

Maintenance tasks such as relocating application data or performing factory resets are managed directly within the general settings workflow [web-app/src/routes/settings/general.tsx:78-153].

### Data Folder Relocation
Users can relocate the `jan-data-folder` to a custom path [web-app/src/routes/settings/general.tsx:105-117]:
1. **Root Protection**: The system verifies that `isRootDir()` returns false to prevent relocating to disk roots (`C:\`, `/`) [web-app/src/routes/settings/general.tsx:79-82]().
2. **Process Termination**: Active models are stopped (`serviceHub.models().stopAllModels()`), and sidecars are terminated (`SystemEvent.KILL_SIDECAR`) [web-app/src/routes/settings/general.tsx:122-123]().
3. **Migration & Relaunch**: `serviceHub.app().relocateJanDataFolder(selectedNewPath)` migrates storage, followed by a application relaunch via `window.core?.api?.relaunch()` [web-app/src/routes/settings/general.tsx:129-132]().

### Factory Reset
Granular resets are supported via `FactoryResetOptions` [web-app/src/routes/settings/general.tsx:78-85](), enabling selective clearing of conversations, model configs, and backend binaries without disrupting core settings.

Sources: `web-app/src/routes/settings/general.tsx:78-153`, `web-app/src/hooks/useAppUpdater.ts:155-235`

---

