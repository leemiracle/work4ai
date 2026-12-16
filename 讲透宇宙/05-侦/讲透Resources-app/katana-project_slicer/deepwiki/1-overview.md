<!-- source: DeepWiki mcp.deepwiki.com · repo katana-project/slicer · page 1 Overview · fetched 2026-11-16 -->

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [assets/slicer.png](assets/slicer.png)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/app.svelte](src/app.svelte)
- [src/lib/components/dialog/about.svelte](src/lib/components/dialog/about.svelte)
- [src/lib/components/pane/media/media.svelte](src/lib/components/pane/media/media.svelte)
- [src/lib/components/pane/root.svelte](src/lib/components/pane/root.svelte)
- [src/lib/script.ts](src/lib/script.ts)
- [src/lib/theme.ts](src/lib/theme.ts)
- [src/lib/utils.ts](src/lib/utils.ts)
- [vite.config.ts](vite.config.ts)

</details>



slicer is a modern, browser-based Java reverse engineering tool. It allows users to disassemble and decompile Java class files directly within their web browser, eliminating the need for local setup. The project emphasizes ease of use for quick analysis of class files, offering features like multiple decompiler backends, graph visualizations, bytecode-level search, and a scripting API [README.md:3-45]().

## 1.1. Getting Started & Build Configuration

slicer is built as a Progressive Web Application (PWA) and can be installed directly from the browser [README.md:29-33](). For local development, the project uses `pnpm` as its package manager [package.json:76-77]() and is configured as a monorepo. The build process is managed by Vite [vite.config.ts:7-8]() and leverages Svelte 5 for the UI [package.json:64](). Tailwind CSS is used for styling [package.json:69]().

For detailed instructions on setting up a local development environment, configuring the build, and understanding the deployment process (including Wrangler for Cloudflare Workers, `index.html`, PWA manifest, and public assets), refer to the [Getting Started & Build Configuration](#1.1) child page.

Sources:
- [README.md:29-33]()
- [package.json:64]()
- [package.json:76-77]()
- [vite.config.ts:7-8]()
- [package.json:69]()

## 1.2. Application Bootstrap & Global State

The application's entry point is `main.ts` (not provided in the snippets, but implied by a typical Svelte/Vite setup) which orchestrates the mounting of `app.svelte` [src/app.svelte:1-75](). Global application state is managed using Svelte stores, many of which are persisted or URL-persisted, defined in `state.ts` (not provided in snippets). Key global stores include `tabs` [src/app.svelte:8](), `entries` [src/app.svelte:9](), `scripts` [src/app.svelte:11](), `disasms` [src/app.svelte:13](), and `panes` [src/app.svelte:14](). The application also includes a theming system [src/lib/theme.ts:1-150](), a utility library (`$lib/utils`) [src/lib/utils.ts:1-231](), and mechanisms for task tracking and logging.

For a deeper dive into the application's startup sequence, the structure of global state, theming options, and the `utils` library, see the [Application Bootstrap & Global State](#1.2) child page.

Sources:
- [src/app.svelte:1-75]()
- [src/app.svelte:8]()
- [src/app.svelte:9]()
- [src/app.svelte:11]()
- [src/app.svelte:13]()
- [src/app.svelte:14]()
- [src/lib/theme.ts:1-150]()
- [src/lib/utils.ts:1-231]()

## 1.3. Contributing & Project Meta

The project welcomes contributions and provides guidelines in `CONTRIBUTING.md` (not provided in snippets). Standard development practices are enforced through tools like Prettier for code formatting [package.json:60]() and EditorConfig (not provided in snippets). Internationalization is handled via Crowdin, with translation keys and locale files managed within the `i18n` module [src/lib/script.ts:9]().

For information on how to contribute, details on code style, issue reporting, and the translation workflow, refer to the [Contributing & Project Meta](#1.3) child page.

Sources:
- [package.json:60]()
- [src/lib/script.ts:9]()

## High-Level Architecture

slicer operates as a client-side web application, leveraging WebAssembly (WASM) workers for computationally intensive tasks like decompilation and analysis. This architecture allows the application to perform complex reverse engineering operations directly in the browser without server-side processing.

The core components include:
- **User Interface (UI)**: Built with Svelte 5, providing an interactive and responsive experience.
- **Workspace Management**: Handles loading, storing, and organizing Java bytecode entries.
- **Analysis Engine**: Performs various analyses on the loaded bytecode.
- **Disassemblers & Decompilers**: Utilizes multiple backend tools (e.g., CFR, JASM, Vineflower, Procyon) [README.md:13-14]() for different interpretations of bytecode, often running in WASM workers.
- **Scripting API**: Allows users to extend functionality and interact with the application programmatically [src/lib/script.ts:54-62]().

The following diagram illustrates the high-level interaction between these components.

```mermaid
graph TD
    User[("User")] --> UI[("UI (Svelte 5)")]
    UI --> WorkspaceManagement["Workspace Management"]
    UI --> AnalysisEngine["Analysis Engine"]
    UI --> DisassemblersDecompilers["Disassemblers & Decompilers"]
    UI --> ScriptingAPI["Scripting API"]

    WorkspaceManagement --> DataSources["Data Sources (Files, Zips, Remote)"]
    WorkspaceManagement --> EntryModel["Entry Model (Entry, ClassEntry)"]

    AnalysisEngine --> AnalysisWorkers["Analysis Workers (WASM)"]
    AnalysisEngine --> Search["Search"]
    AnalysisEngine --> Transformers["Transformers"]
    AnalysisEngine --> Graphs["Graphs (CFG, Call, Hierarchy)"]
    AnalysisEngine --> Mappings["Mappings (Deobfuscation)"]

    DisassemblersDecompilers --> DisassemblerWorkers["Disassembler Workers (WASM)"]
    DisassemblersDecompilers --> CodeMirror["CodeMirror Editor"]

    ScriptingAPI --> ScriptContext["ScriptContext"]
    ScriptingAPI --> EventHandler["EventHandler"]

    AnalysisWorkers --> EntryModel
    DisassemblerWorkers --> EntryModel

    subgraph Browser Environment
        UI
        WorkspaceManagement
        AnalysisEngine
        DisassemblersDecompilers
        ScriptingAPI
        DataSources
        EntryModel
        AnalysisWorkers
        DisassemblerWorkers
        Search
        Transformers
        Graphs
        Mappings
        CodeMirror
        ScriptContext
        EventHandler
    end
```
Sources:
- [README.md:13-14]()
- [src/lib/script.ts:54-62]()

## Tech Stack

slicer is built using a modern web development stack:

-   **Frontend Framework**: Svelte 5 [package.json:64]() for reactive UI development.
-   **Build Tool**: Vite [package.json:73]() for fast development and optimized builds.
-   **Styling**: Tailwind CSS [package.json:69]() for utility-first CSS.
-   **WebAssembly (WASM) Workers**: Used for offloading heavy computational tasks, particularly for disassemblers and analysis. This is evident in the `optimizeDeps.exclude` configuration in `vite.config.ts` [vite.config.ts:20-22]() which lists WASM-based decompilers like `@run-slicer/jasm`, `@run-slicer/vf`, `@run-slicer/cfr`, and `@run-slicer/procyon`. The `worker.format: "es"` setting in Vite also indicates worker usage [vite.config.ts:34-36]().
-   **State Management**: Svelte stores, with some being persisted or URL-persisted (e.g., `urlScript`, `urlRemote`, `urlRemoteMapping` in `src/app.svelte`) [src/app.svelte:53-60]().
-   **UI Components**: `shadcn-svelte` and `bits-ui` for accessible and customizable UI components [package.json:57]().
-   **Code Editor**: CodeMirror for interactive code viewing and editing [package.json:16-24]().
-   **Graph Visualization**: `@xyflow/svelte` for rendering graphs [package.json:71](), and `elkjs` for graph layout [package.json:40]().

```mermaid
graph TD
    A[("slicer Application")] --> B[("Svelte 5 (UI Framework)")]
    A --> C[("Vite (Build Tool)")]
    A --> D[("Tailwind CSS (Styling)")]
    A --> E[("WebAssembly Workers (Performance)")]
    A --> F[("Svelte Stores (State Management)")]
    A --> G[("shadcn-svelte / bits-ui (UI Components)")]
    A --> H[("CodeMirror (Code Editor)")]
    A --> I[("@xyflow/svelte & elkjs (Graphing)")]

    E --> J["@run-slicer/jasm"]
    E --> K["@run-slicer/vf"]
    E --> L["@run-slicer/cfr"]
    E --> M["@run-slicer/procyon"]

    C --> N["vite.config.ts"]
    E --> N

    F --> O["src/app.svelte"]
    F --> P["src/lib/state.ts (implied)"]

    G --> Q["components/ui/*"]

    H --> R["@codemirror/*"]

    I --> S["@xyflow/svelte"]
    I --> T["elkjs"]
```
Sources:
- [package.json:64]()
- [package.json:73]()
- [package.json:69]()
- [vite.config.ts:20-22]()
- [vite.config.ts:34-36]()
- [src/app.svelte:53-60]()
- [package.json:57]()
- [package.json:16-24]()
- [package.json:71]()
- [package.json:40]()

---

