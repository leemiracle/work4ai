<!-- source: DeepWiki mcp.deepwiki.com · repo Zettlr/Zettlr · page 9 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .yarnrc.yml
- CHANGELOG.md
- LICENSE
- README.md
- forge.config.js
- package.json
- resources/.gitignore
- resources/screenshots/zettlr_view.png
- resources/screenshots/zettlr_view_dark.png
- scripts/get-pandoc.sh
- scripts/test-gui/test-files/README.md
- [scripts/test-gui/test-files/Syntax Highlighting/Functional.md](scripts/test-gui/test-files/Syntax Highlighting/Functional.md)
- [scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md](scripts/test-gui/test-files/Syntax Highlighting/Miscellaneous.md)
- source/app/lifecycle.ts
- source/app/service-providers/cli-provider.ts
- source/app/service-providers/documents/index.ts
- source/app/service-providers/fsal/fsal-attachment.ts
- source/app/service-providers/fsal/fsal-cache.ts
- source/app/service-providers/fsal/fsal-code-file.ts
- source/app/service-providers/fsal/fsal-directory.ts
- source/app/service-providers/fsal/fsal-file.ts
- source/app/service-providers/fsal/fsal-watchdog.ts
- source/app/service-providers/fsal/index.ts
- source/app/service-providers/windows/index.ts
- source/common/modules/markdown-editor/autocomplete/code-blocks.ts
- source/common/modules/markdown-editor/parser/footnote-parser.ts
- source/common/modules/markdown-editor/parser/markdown-parser.ts
- source/common/modules/markdown-editor/theme/syntax.ts
- source/common/modules/markdown-editor/util/custom-tags.ts
- source/common/modules/markdown-utils/markdown-ast/index.ts
- source/common/modules/markdown-utils/markdown-ast/parse-children.ts
- source/common/modules/markdown-utils/markdown-to-html.ts
- source/common/modules/preload/index.ts
- source/global.d.ts
- source/main.ts
- source/types/common/fsal.ts
- static/i18n.pot
- static/lang/da-DA.po
- static/lang/de-DE.po
- static/lang/en-GB.po
- static/lang/en-US.po
- static/lang/es-ES.po
- static/lang/id-ID.po
- static/lang/it-IT.po
- static/lang/vi-VI.po
- static/lang/zh-CN.po
- tsconfig.json
- webpack.main.config.js
- webpack.renderer.config.js
- webpack.rules.js
- yarn.lock

</details>



This page provides definitions for codebase-specific terminology, jargon, and domain concepts used within the Zettlr project. It serves as a reference for onboarding engineers to understand the mapping between natural language concepts and their technical implementations.

## Core Application Concepts

### AppServiceContainer
The central dependency injection and management hub for the main process. It instantiates and holds references to all **Service Providers**.
*   **Implementation:** [source/app/app-service-container.ts:28-28]()
*   **Role:** Orchestrates the lifecycle of services (booting, shutting down) and provides a unified access point via `getAppServiceContainer()`.

### Service Provider
A modular subsystem in the main process that follows the `ProviderContract`. Each provider handles a specific domain (e.g., Configuration, File System, Window Management).
*   **Base Class:** `ProviderContract` in [source/app/service-providers/provider-contract.ts:21-21]() (referenced in [source/app/service-providers/documents/index.ts:21-21]())
*   **Examples:** `DocumentManager`, `FSAL`, `WindowProvider`, `ConfigProvider`.

### Lifecycle
The sequence of stages the application moves through from execution to termination.
*   **Key Functions:** `bootApplication()` and `shutdownApplication()` in [source/app/lifecycle.ts:18-18]().
*   **Entry Point:** [source/main.ts:104-128]() handles the Electron `ready` event and initiates the boot sequence.

### IPC API (Inter-Process Communication)
The strictly typed interface defining messages sent between the Main process and Renderer processes.
*   **Type Definition:** `IPCAPI<T>` utility used to define contracts like `DocumentManagerIPCAPI`.
*   **Implementation:** [source/app/service-providers/documents/index.ts:137-168]().

---

## File System Abstraction Layer (FSAL)

### FSAL (File System Abstraction Layer)
The subsystem responsible for all disk I/O. It abstracts raw file system operations into high-level descriptor objects and manages cross-platform pathing.
*   **Controller:** `FSAL` class in [source/app/service-providers/fsal/index.ts:72-72]().
*   **Implementation:** [source/app/service-providers/fsal/index.ts:1-120]().

### Descriptor
A TypeScript object representing a file or directory on disk, containing metadata (size, mtime) and Zettlr-specific properties (IDs, tags).
*   **Types:**
    *   `MDFileDescriptor`: For Markdown files [source/app/service-providers/fsal/index.ts:26-26]().
    *   `DirDescriptor`: For directories [source/app/service-providers/fsal/index.ts:25-25]().
    *   `CodeFileDescriptor`: For source code files [source/app/service-providers/fsal/index.ts:27-27]().
    *   `AnyDescriptor`: A union type of all descriptor variants [source/app/service-providers/fsal/index.ts:31-31]().

### FSAL Cache
A persistence layer that stores descriptors to avoid re-parsing the entire file system on every boot.
*   **Implementation:** `FSALCache` in [source/app/service-providers/fsal/fsal-cache.ts:32-32]() (referenced in [source/app/service-providers/fsal/index.ts:86-86]().
*   **Clearing:** Can be triggered via `--clear-cache` CLI flag [source/app/service-providers/fsal/index.ts:126-127]().

### Watchdog
A wrapper around `chokidar` that monitors the file system for external changes and updates the FSAL state.
*   **Implementation:** `FSALWatchdog` in [source/app/service-providers/fsal/fsal-watchdog.ts:22-22]() (referenced in [source/app/service-providers/fsal/index.ts:75-75]().

---

## Document & Editor Domain

### Document Tree
A hierarchical data structure representing the layout of the editor (splits, tabs, and open files).
*   **Implementation:** `DocumentTree` in [source/app/service-providers/documents/document-tree.ts:25-25]().
*   **Persistence:** Saved to disk to restore the user's workspace [source/app/service-providers/documents/index.ts:184-189]().

### Leaf
A terminal node in the Document Tree, representing a single editor pane that can contain multiple tabs.
*   **Type:** `DTLeaf` [source/app/service-providers/documents/index.ts:25-25]().
*   **Logic:** Managed by `DocumentManager` via `LeafLoc` (windowId + leafId) [source/app/service-providers/documents/index.ts:136-136]().

### Document Authority
The logic within `DocumentManager` that acts as the "Source of Truth" for file content. It manages collaborative-style updates using CodeMirror's `collab` module.
*   **Logic:** Handles `pull-updates` and `push-updates` via IPC [source/app/service-providers/documents/index.ts:128-132]().
*   **Version History:** Maintains `MAX_VERSION_HISTORY` to sync multiple editor instances [source/app/service-providers/documents/index.ts:45-45]().

### AST (Abstract Syntax Tree)
The structured representation of a Markdown document used for rendering and analysis.
*   **Function:** `markdownToAST` converts raw text to an AST [source/common/modules/markdown-utils/index.ts:34-34]().
*   **Implementation:** [source/common/modules/markdown-utils/markdown-ast/index.ts]()

---

## Technical Mapping Diagrams

### From User Action to Code Execution
This diagram bridges the natural language concept of "Opening a File" to the specific code entities involved in the data flow.

Title: File Opening Sequence
```mermaid
graph TD
    User["User: Double-clicks file in File Manager"] --> IPC["Renderer: ipc.send('open-file')"]
    IPC --> DM["DocumentManager: openFile()"]
    DM --> FSAL["FSAL: getDescriptorFor(path)"]
    FSAL --> Cache["FSALCache: get(path)"]
    Cache -- "Descriptor Found" --> DM
    DM --> DT["DocumentTree: addTab(path)"]
    DT --> Store["PersistentDataContainer: save()"]
    DM --> Broadcast["broadcastIpcMessage('pages:update')"]
    Broadcast --> Vue["Renderer: Pinia Store Update -> UI Render"]
```
Sources: [source/app/service-providers/documents/index.ts:141-141](), [source/app/service-providers/fsal/index.ts:102-109](), [source/app/service-providers/documents/index.ts:22-22]()

### System Component Architecture
This diagram maps system-level jargon to the primary classes and files that implement them.

Title: System Entity Mapping
```mermaid
graph LR
    subgraph "Main Process Space"
        ASC["AppServiceContainer"] --- DM["DocumentManager (documents/index.ts)"]
        ASC --- FS["FSAL (fsal/index.ts)"]
        ASC --- WP["WindowProvider (windows/index.ts)"]
        ASC --- CP["ConfigProvider (config/index.ts)"]
    end

    subgraph "Domain Concepts"
        DM --- DTree["DocumentTree (document-tree.ts)"]
        DM --- DAuth["DocumentAuthority (Update/ChangeSet)"]
        FS --- FCache["FSALCache (fsal-cache.ts)"]
        FS --- FWatch["FSALWatchdog (fsal-watchdog.ts)"]
    end

    subgraph "Data Entities"
        DTree --- Leaf["DTLeaf"]
        FS --- Desc["AnyDescriptor (MDFileDescriptor)"]
    end
```
Sources: [source/app/service-providers/documents/index.ts:25-31](), [source/app/service-providers/fsal/index.ts:22-32](), [source/app/app-service-container.ts:28-28]()

---

## Build & Environment Terms

### Electron Forge
The build tool used to package the application. Entry points and preload scripts are defined in its configuration.
*   **Config:** [forge.config.js:85-85]().
*   **Renderer Entrypoints:** Generated via `generateRendererEntrypoint` [forge.config.js:74-83]().

### Pandoc
The external document converter used by Zettlr for importing and exporting files.
*   **Bundling:** The `get-pandoc.sh` script downloads specific versions (e.g., 3.10) for the target platform [scripts/get-pandoc.sh:8-16]().
*   **Integration:** Handled during the `generateAssets` hook in the build process [forge.config.js:92-106]().

### CLI Arguments
Flags passed to the Zettlr executable to modify behavior (e.g., `--data-dir`, `--disable-hardware-acceleration`).
*   **Implementation:** `CLIProvider` in [source/app/service-providers/cli-provider.ts]() (referenced in [source/main.ts:23-27]().

---

## Internationalization (i18n)

### POT / PO Files
Files used for managing translations. `.pot` is the template, and `.po` contains language-specific strings.
*   **Template:** [static/i18n.pot]()
*   **Translations:** Found in `static/lang/`, e.g., [static/lang/en-US.po]().
*   **Utility:** `trans()` function in the main process [source/common/i18n-main.ts]() (referenced in [source/app/service-providers/documents/index.ts:36-36]().

Sources: [source/main.ts:1-188](), [source/app/service-providers/documents/index.ts:1-170](), [source/app/service-providers/fsal/index.ts:1-120](), [forge.config.js:1-150](), [scripts/get-pandoc.sh:1-141]().