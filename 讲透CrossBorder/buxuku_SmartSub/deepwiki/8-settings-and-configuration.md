<!-- source: DeepWiki mcp.deepwiki.com · repo buxuku/SmartSub · page 8 Settings and Configuration · fetched 2026-11-17 -->

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/configExporter.ts](main/helpers/configExporter.ts)
- [main/helpers/ipcStoreHandlers.ts](main/helpers/ipcStoreHandlers.ts)
- [main/helpers/store/index.ts](main/helpers/store/index.ts)
- [main/helpers/store/types.ts](main/helpers/store/types.ts)
- [main/helpers/storeManager.ts](main/helpers/storeManager.ts)
- [renderer/pages/[locale]/settings.tsx](renderer/pages/[locale]/settings.tsx)
- [renderer/public/locales/en/settings.json](renderer/public/locales/en/settings.json)
- [renderer/public/locales/zh/settings.json](renderer/public/locales/zh/settings.json)

</details>



This page provides a high-level overview of the settings and configuration system in SmartSub (`妙幕`), which manages persisted user preferences, application paths, network options, and hardware acceleration features. Settings are bound to an `electron-store` schema and surfaced via the settings workbench interface [renderer/pages/[locale]/settings.tsx:1-100]().

As a parent page, this document summarizes the primary configuration domains. For detailed technical information regarding the store schema, validation, IPC synchronization, and export/import encryption, see [Settings Store and IPC Handlers](#8.1). For details on GPU modes, device selection, and hardware acceleration runtimes, see [Hardware Acceleration Settings](#8.2).

Sources: [main/helpers/store/index.ts:1-52](), [renderer/pages/[locale]/settings.tsx:1-100]()

---

## Settings Architecture and Data Flow

The settings system connects user adjustments in the renderer interface to persistent storage in the main process through typed IPC channels and `electron-store`.

```mermaid
graph TD
    UI["SettingsUI\nrenderer/pages/[locale]/settings.tsx"] -->|"invoke('setSettings')"| IPC["IPCBridge\nmain/helpers/ipcStoreHandlers.ts"]
    IPC -->|"store.set('settings')"| Store["ElectronStore\nmain/helpers/store/index.ts"]
    Store -->|"Persists"| Config["ConfigFile\nconfig.json"]
    
    subgraph "Subsystem Side Effects"
        Config -->|"Proxy Routing"| Proxy["proxyManager.ts"]
        Config -->|"Power Blocker"| Power["powerSaveManager.ts"]
        Config -->|"Menu Rebuild"| Menu["menu.ts"]
    end
    
    Sources_Graph["Sources: main/helpers/store/index.ts:1-52, renderer/pages/[locale]/settings.tsx:1-100"]
```

Sources: [main/helpers/store/index.ts:1-52](), [renderer/pages/[locale]/settings.tsx:1-100](), [main/helpers/ipcStoreHandlers.ts:25-30]()

---

## Core Configuration Domains

SmartSub consolidates user configuration into several distinct domains managed through the application settings:

1. **General & Localization**: Controls interface language (`settings.language`) [main/helpers/store/types.ts:46](), custom user-defined language codes (`settings.customLanguages`) [main/helpers/store/types.ts:48](), and task list view modes [main/helpers/store/types.ts:154]().
2. **Storage and Paths**: Manages the unified storage root (`settings.storageRoot`), individual model path overrides [main/helpers/store/types.ts:68-116](), and temporary file directories (`settings.customTempDir`) [main/helpers/store/types.ts:76-77]().
3. **Hardware Acceleration**: Configures GPU modes (`settings.gpuMode`), CUDA device selection (`settings.selectedCudaDevice`), and Apple Silicon acceleration options (`settings.macAccelMode`) [main/helpers/store/types.ts:51-62](). For full details, see [Hardware Acceleration Settings](#8.2).
4. **Network and Proxies**: Sets global HTTP proxies (`settings.proxyMode`, `settings.proxyUrl`) [main/helpers/store/types.ts:145-148]() and customizable download endpoints/mirrors for models and binary components (`settings.downloadEndpoints`) [main/helpers/store/types.ts:151-152]().

For deep technical insights into store defaults, validation routines, sanitization patches, and side-effect triggers (such as runtime shutdowns or menu rebuilds), see [Settings Store and IPC Handlers](#8.1).

Sources: [main/helpers/store/types.ts:43-171](), [renderer/public/locales/en/settings.json:1-72]()

---

## Configuration Portability and Encryption

SmartSub supports exporting and importing application settings, translation provider credentials, and glossaries into portable `.vsm` archive files. 

```mermaid
graph LR
    Export["exportConfig()\nmain/helpers/configExporter.ts"] -->|"AES-256-GCM + PBKDF2"| File[".vsm Archive File"]
    File -->|"importConfig()"| Decrypt["Decrypt & Validate\nmain/helpers/configExporter.ts"]
    Decrypt -->|"Sanitize & Merge"| Store["ElectronStore\nmain/helpers/store/index.ts"]

    Sources_Portability["Sources: main/helpers/configExporter.ts:1-132"]
```

To secure sensitive API keys and provider tokens, configuration export packages data using `aes-256-gcm` authenticated encryption combined with `pbkdf2` key derivation (`100,000` iterations) [main/helpers/configExporter.ts:1-35](). Machine-local paths and hardware identifiers (such as `modelsPath`, `storageRoot`, and `selectedCudaDevice`) are automatically stripped or isolated during export to ensure portability across different host environments [main/helpers/configExporter.ts:75-92]().

Sources: [main/helpers/configExporter.ts:1-132]()

---

