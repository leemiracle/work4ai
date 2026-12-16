<!-- source: DeepWiki mcp.deepwiki.com · repo wux1an/wxapkg · page 4 Frontend Application · fetched 2026-11-16 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/App.vue](frontend/src/App.vue)
- [frontend/src/main.ts](frontend/src/main.ts)

</details>



The frontend application provides a modern, responsive graphical user interface for the `wxapkg` desktop tool. Built using **Vue 3**, **TypeScript**, and **PrimeVue**, the frontend runs inside the Wails webview container and communicates seamlessly with the Go backend via generated TypeScript bindings (`wailsjs/go/main/AppService`) and runtime event subscriptions (`window.runtime.EventsOn`) [frontend/src/App.vue:1-214](), [frontend/src/main.ts:1-17]().

```mermaid
graph TD
    sub5["Bootstrap"]
    sub5 --> mainTS["main.ts"]
    mainTS --> appVue["App.vue"]

    sub6["Core Components"]
    appVue --> scanDlg["ScanDialog.vue"]
    appVue --> unpackDlg["UnpackDialog.vue"]
    appVue --> settingsDlg["SettingsDialog.vue"]

    sub7["UI Framework"]
    appVue --> primeTable["PrimeVue DataTable"]
    appVue --> primeToast["PrimeVue Toast"]

    style mainTS fill:#fff,stroke:#333,stroke-width:2px
    style appVue fill:#fff,stroke:#333,stroke-width:2px
    style scanDlg fill:#fff,stroke:#333,stroke-width:2px
    style unpackDlg fill:#fff,stroke:#333,stroke-width:2px
    style settingsDlg fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 4.1: High-level Vue component structure bridging entry bootstrap to dashboard shell and modals.*

Sources: `frontend/src/App.vue:1-15`, `frontend/src/main.ts:1-18`

---

## Application Bootstrap and Styling Layer

The application entry point is managed by `frontend/src/main.ts`, which initializes the Vue instance, mounts `App.vue` to the DOM root, and registers essential UI libraries including PrimeVue components, global tooltip directives, and Toast notification services [frontend/src/main.ts:1-17]().

Global styling assets—including custom fonts (`fonts.css`), base application layouts (`style.css`), and PrimeIcons (`primeicons.css`)—are bundled directly into the frontend entry point [frontend/src/main.ts:7-9]().

Sources: `frontend/src/main.ts:1-17`

---

## Component Architecture Overview

The frontend architecture separates concerns into a central dashboard shell (`App.vue`) and discrete modal dialog components for specific user workflows.

```mermaid
sequenceDiagram
    participant Vue as "App.vue"
    participant Wails as "window.runtime"
    participant Go as "AppService"

    Go-->>Wails: "EventUnpackProgress (uuid)"
    Wails-->>Vue: "processProgress(uuid)"
    Vue->>Go: "GetWxapkgItem(uuid)"
    Go-->>Vue: "WxapkgItem data"
    Vue->>Vue: "Update wxapkgItems state & trigger Toast"
```
*Figure 4.2: Sequence flow between backend unpack events and frontend reactive state updates.*

Sources: `frontend/src/App.vue:169-213`

### 1. Main Dashboard (`App.vue`)
The central dashboard shell manages the state of scanned mini programs (`WxapkgItem[]`), search filtering, output directory preference persistence, table rendering via PrimeVue, progress event handling, and notification dispatching [frontend/src/App.vue:32-209]().
* For details, see [Main Dashboard (App.vue)](#4.1).

### 2. Scan Dialog (`ScanDialog.vue`)
Provides controls for discovering WeChat mini program packages, supporting both automated platform path detection and manual directory/file specification [frontend/src/App.vue:3]().
* For details, see [Scan Dialog](#4.2).

### 3. Unpack Dialog (`UnpackDialog.vue`)
Manages the extraction wizard across multiple stages (`config`, `progress`, `complete`, `error`), allowing users to configure `UnpackOptions`, supply decryption keys, and select custom save directories [frontend/src/App.vue:9]().
* For details, see [Unpack Dialog](#4.3).

### 4. Settings and Styling (`SettingsDialog.vue`)
Encapsulates application configuration options, preferences, and modal interactions alongside the global stylesheet and asset layers [frontend/src/App.vue:10]().
* For details, see [Settings and Styling](#4.4).

Sources: `frontend/src/App.vue:1-214`, `frontend/src/main.ts:1-18`

---

