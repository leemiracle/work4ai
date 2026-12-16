<!-- source: DeepWiki mcp.deepwiki.com · repo buxuku/SmartSub · page 2 System Architecture · fetched 2026-11-17 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/background.ts](main/background.ts)
- [main/helpers/fileProcessor.ts](main/helpers/fileProcessor.ts)
- [main/helpers/ipcHandlers.ts](main/helpers/ipcHandlers.ts)
- [main/helpers/taskManager.ts](main/helpers/taskManager.ts)
- [main/helpers/whisper.ts](main/helpers/whisper.ts)
- [renderer/components/CommandPalette.tsx](renderer/components/CommandPalette.tsx)
- [renderer/components/Layout.tsx](renderer/components/Layout.tsx)
- [renderer/components/tasks/TaskGridList.tsx](renderer/components/tasks/TaskGridList.tsx)
- [renderer/components/tasks/TaskRowList.tsx](renderer/components/tasks/TaskRowList.tsx)
- [renderer/components/tasks/stageUtils.ts](renderer/components/tasks/stageUtils.ts)
- [renderer/pages/[locale]/tasks/[type].tsx](renderer/pages/[locale]/tasks/[type].tsx)
- [renderer/public/locales/en/tasks.json](renderer/public/locales/en/tasks.json)
- [renderer/public/locales/zh/tasks.json](renderer/public/locales/zh/tasks.json)
- [types/types.ts](types/types.ts)

</details>



This document provides a high-level overview of the SmartSub (妙幕) desktop application's system architecture, explaining how the main Electron process and the Next.js/React renderer process interact, how inter-process communication (IPC) is structured, and how persistent storage and bootstrap are managed. 

As a PARENT page, this document summarizes core architectural domains and links to dedicated child pages for deep technical specifications:
- For background lifecycle, custom protocols, preload bridges, and IPC registration modules, see [Main Process Bootstrap and IPC Layer](#2.1).
- For packaging, `electron-builder` configuration, CI workflows, and native addon fetching, see [Build and Release System](#2.2).
- For storage roots, `electron-store` schemas, system info discovery, and GPU selection, see [Storage, Paths and System Info](#2.3).

Sources: [main/background.ts:1-97](), [main/helpers/ipcHandlers.ts:1-42]()

## Overview and Process Boundaries

SmartSub follows a standard Electron multi-process architecture consisting of a single **Main Process** controlling operating system integrations, hardware acceleration, and disk I/O, alongside one or more **Renderer Processes** managing the user interface.

```mermaid
graph TD
    User["User Interface"] --> Renderer["Renderer Process\n\"renderer/\" (Next.js/React)"]
    Renderer <-->|"IPC Bridge / preload.js"| IPC["Electron IPC Channels"]
    IPC <--> Main["Main Process\n\"main/background.ts\""]
    
    Main --> TaskManager["Task Management\n\"main/helpers/taskManager.ts\""]
    Main --> FileProc["File Processing\n\"main/helpers/fileProcessor.ts\""]
    Main --> Store["Configuration Storage\n\"main/helpers/storeManager.ts\""]
```

Sources: [main/background.ts:11-25](), [renderer/components/Layout.tsx:1-50]()

---

## 2.1 Main Process Bootstrap and IPC Layer

The main process initializes via `main/background.ts`, setting up libuv thread pool sizing, environment variables, privileged custom file protocols like `media://`, and app lifecycle hooks [main/background.ts:1-110](). Inter-process communication relies on modular IPC handlers registered during bootstrap.

For a comprehensive breakdown of the background lifecycle, the `media://` protocol handler, preload security bridges, and individual handler modules (`ipcHandlers`, `ipcStoreHandlers`, `ipcEngineHandlers`, etc.), see [Main Process Bootstrap and IPC Layer](#2.1).

Sources: [main/background.ts:11-59](), [main/helpers/ipcHandlers.ts:1-93]()

---

## 2.2 Build and Release System

SmartSub packages its application bundle and native binaries using `electron-builder`, paired with GitHub Actions workflows for automated cross-platform releases. Build-time scripts inject version metadata and fetch required native platform runtimes (such as Whisper addons or Python environments).

For details on configuration parameters, Homebrew tap sync, GitCode synchronization, and native addon bundling, see [Build and Release System](#2.2).

Sources: [main/helpers/whisper.ts:1-32]()

---

## 2.3 Storage, Paths and System Info

Application configuration and persistent state are managed via `electron-store` and a unified storage root architecture [main/helpers/storeManager.ts](). The application automatically detects system capabilities, CUDA device availability, and allocates dedicated model and runtime directories.

For schema definitions, path resolution logic, and GPU/CUDA device selection mechanisms, see [Storage, Paths and System Info](#2.3).

Sources: [main/background.ts:147-178](), [types/types.ts:16-74]()

---

