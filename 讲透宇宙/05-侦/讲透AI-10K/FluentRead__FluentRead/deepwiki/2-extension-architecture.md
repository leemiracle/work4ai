<!-- source: DeepWiki mcp.deepwiki.com · repo FluentRead/FluentRead · page 2 Extension Architecture · fetched 2026-11-19 -->

# Extension Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entrypoints/background.ts](entrypoints/background.ts)
- [entrypoints/content.ts](entrypoints/content.ts)
- [entrypoints/options/index.html](entrypoints/options/index.html)
- [entrypoints/options/main.ts](entrypoints/options/main.ts)
- [entrypoints/popup/main.ts](entrypoints/popup/main.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [styles/theme.css](styles/theme.css)
- [tests/extensionManifestContract.test.ts](tests/extensionManifestContract.test.ts)
- [wxt.config.ts](wxt.config.ts)

</details>



FluentRead is built on the [WXT framework](https://wxt.dev/) [package.json:80](), utilizing a Manifest V3 architecture to provide a seamless translation experience across Chromium-based browsers (Chrome, Edge) and Firefox [wxt.config.ts:41-59](). The system is partitioned into specialized execution contexts that communicate via a centralized message bus and shared configuration state.

### System Context Diagram

The following diagram bridges natural language concepts of browser execution contexts to specific code entrypoints and composition roots in the codebase.

**Extension Execution Contexts and Code Entities**
```mermaid
graph TD
    subgraph "Background Context"
        BackgroundServiceWorker["BackgroundServiceWorker"]:::code -->|DelegatesTo| startBackgroundApp["startBackgroundApp()"]
        startBackgroundApp -->|InitializedIn| backgroundEntry["entrypoints/background.ts"]
    end

    subgraph "Content Script Context"
        ContentScript["ContentScript"]:::code -->|DelegatesTo| startContentApp["startContentApp()"]
        startContentApp -->|InitializedIn| contentEntry["entrypoints/content.ts"]
    end

    subgraph "Offscreen Document Context"
        OffscreenDocument["OffscreenDocument"]:::code -->|DelegatesTo| startOffscreenApp["startOffscreenApp()"]
        startOffscreenApp -->|InitializedIn| offscreenEntry["entrypoints/offscreen/main.ts"]
    end

    subgraph "Build and Manifest"
        BuildSystem["BuildSystem"]:::code -->|ConfiguredIn| wxtConfig["wxt.config.ts"]
        wxtConfig -->|Generates| manifest["createExtensionManifest()"]
    end

    backgroundEntry -.->|Messaging| contentEntry
    offscreenEntry -.->|OCR/TTS/Bridge| backgroundEntry
```
Sources: [entrypoints/background.ts:1-13](), [entrypoints/content.ts:1-13](), [wxt.config.ts:41-95]()

---

## Core Execution Contexts

### Background Service Worker
The background script, defined in `entrypoints/background.ts`, acts as the extension's central nervous system. It delegates its lifecycle to `startBackgroundApp` [entrypoints/background.ts:7-12](). It manages the lifecycle of translation requests, coordinates between content scripts and offscreen documents, and handles persistent storage, context menus, and global alarms.

For details, see [Background Service Worker](#2.1).
Sources: [entrypoints/background.ts:1-13](), [wxt.config.ts:49-50]()

### Content Script Orchestration
The content script entrypoint `entrypoints/content.ts` is injected into `<all_urls>` [entrypoints/content.ts:9](). It delegates initialization to `startContentApp` [entrypoints/content.ts:7-13](). It is responsible for DOM observation, identifying translatable text nodes, and managing the lifecycle of injected Vue components within a Shadow DOM to prevent style leakage.

For details, see [Content Script Orchestration](#2.2).
Sources: [entrypoints/content.ts:1-13]()

### Offscreen Document
Due to Manifest V3 limitations on service workers (such as lack of DOM access for OCR or audio playback), FluentRead utilizes an `offscreen` document, conditionally enabled based on browser capabilities [wxt.config.ts:66](). This context handles resource-intensive or API-restricted tasks including `Tesseract.js` OCR [package.json:59](), Edge TTS synthesis, and the Chrome built-in Translation API.

For details, see [Offscreen Document](#2.3).
Sources: [wxt.config.ts:61-67](), [package.json:59-59]()

### Build System and Extension Manifest
The extension uses WXT to manage the build pipeline [wxt.config.ts:99](), targeting both Chromium and Firefox. The build configuration handles permission generation, Content Security Policy (`wasm-unsafe-eval` for OCR) [wxt.config.ts:68-70](), and Vite plugins like `escapeExtensionNoncharacters` to ensure compatibility with Edge's strict Unicode handling [wxt.config.ts:19-38]().

For details, see [Build System and Extension Manifest](#2.4).
Sources: [wxt.config.ts:19-95](), [package.json:11-18]()

### Userscript Build Variant
Alongside the browser extension targets, FluentRead provides a standalone userscript build variant located in `userscript/`. It uses a custom Vite configuration to adapt the core application logic to run inside userscript managers like Tampermonkey using GM storage adapters and context shims.

For details, see [Userscript Build Variant](#2.5).
Sources: [package.json:15-35]()

---

## Communication and Data Flow

Communication between execution contexts is handled primarily through runtime messaging protocols and shared storage layers.

**Cross-Context Messaging Flow**
```mermaid
sequenceDiagram
    participant C as "entrypoints/content.ts"
    participant B as "entrypoints/background.ts"
    participant O as "OffscreenContext"

    C->>B: "browser.runtime.sendMessage()"
    B->>B: "Route message to handler modules"
    alt Requires Offscreen Capability
        B->>O: "Dispatch task (OCR / TTS / Translate)"
        O-->>B: "Return task result"
    end
    B-->>C: "sendResponse(result)"
```
Sources: [entrypoints/content.ts:7-13](), [entrypoints/background.ts:7-13]()

### Configuration Persistence and Synchronization
Configuration is managed via a unified store that supports revision tracking and synchronization across contexts. The system uses `@wxt-dev/storage` [package.json:49]() and handles migration logic for settings and provider credentials.

For details, see [Configuration System](#5).
Sources: [package.json:49-49](), [entrypoints/background.ts:7-13]()

---

