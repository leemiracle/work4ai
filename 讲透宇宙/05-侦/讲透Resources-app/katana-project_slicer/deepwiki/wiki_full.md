# Page: Overview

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

# Page: Getting Started & Build Configuration

# Getting Started & Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.node-version](.node-version)
- [.vscode/extensions.json](.vscode/extensions.json)
- [LICENSE](LICENSE)
- [index.html](index.html)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [public/favicon-192x192.png](public/favicon-192x192.png)
- [public/favicon-512x512.png](public/favicon-512x512.png)
- [public/favicon.ico](public/favicon.ico)
- [public/manifest.json](public/manifest.json)
- [public/robots.txt](public/robots.txt)
- [public/sitemap.xml](public/sitemap.xml)
- [src/lib/script.ts](src/lib/script.ts)
- [src/main.ts](src/main.ts)
- [svelte.config.js](svelte.config.js)
- [vite.config.ts](vite.config.ts)
- [wrangler.toml](wrangler.toml)

</details>



This page details the local development setup, build configuration, and deployment aspects of the `slicer` project. It covers the use of `pnpm` for workspace management, `Vite` for bundling, `Svelte` for the UI framework, and `Tailwind CSS` for styling. It also outlines the required Node.js version and deployment considerations for Cloudflare Workers (Wrangler), `index.html` structure, PWA manifest, and public assets.

## Local Development Setup

The `slicer` project uses `pnpm` as its package manager, which is configured as a workspace. The required Node.js version is specified in the `.node-version` file [./.node-version:1-1]().

### Node.js Version

The project requires Node.js version `22.19.0` [./.node-version:1-1](). It is recommended to use a Node Version Manager (NVM) like `nvm` or `fnm` to easily switch between Node.js versions.

### pnpm Workspace

The `packageManager` field in `package.json` specifies `pnpm@10.19.0` [./package.json:76-76](). The `pnpm-lock.yaml` file manages the dependencies for the workspace [./pnpm-lock.yaml:1-2766]().

To install dependencies, navigate to the project root and run:
```bash
pnpm install
```

### Development Server

To start the development server, use the `dev` script defined in `package.json` [./package.json:9-9]():
```bash
pnpm run dev
```
This command leverages `Vite` to serve the application locally.

Sources:
- [./.node-version:1-1]()
- [./package.json:76-76]()
- [./package.json:9-9]()
- [./pnpm-lock.yaml:1-2766]()

## Build Configuration

The project uses `Vite` for its build process, configured in `vite.config.ts` [./vite.config.ts:1-38]().

### Vite Configuration

The `vite.config.ts` file defines the build process and development server settings [./vite.config.ts:1-38]().

**Plugins**:
- `@tailwindcss/vite`: Integrates Tailwind CSS with Vite [./vite.config.ts:8-8]().
- `@sveltejs/vite-plugin-svelte`: Provides Svelte support for Vite [./vite.config.ts:8-8]().

**Build Options**:
- `sourcemap: "hidden"`: Generates sourcemaps but does not expose them publicly [./vite.config.ts:10-10]().
- `rolldownOptions`: Configures Rollup-specific options, disabling plugin timings and comments in the output [./vite.config.ts:11-17]().

**Dependency Optimization**:
- `optimizeDeps.exclude`: Excludes specific WASM-based packages from Vite's dependency optimization to prevent issues with WASM fetches [./vite.config.ts:20-22](). These packages include `@run-slicer/jasm`, `@run-slicer/vf`, `@run-slicer/cfr`, and `@run-slicer/procyon`.

**Server Options**:
- `fs.strict: false`: Relaxes file system restrictions for the development server [./vite.config.ts:26-27]().

**Alias Resolution**:
- `$lib`: An alias is set up to resolve to the `src/lib` directory, simplifying imports [./vite.config.ts:30-32]().

**Worker Configuration**:
- `worker.format: "es"`: Specifies that web workers should be output in ES module format [./vite.config.ts:35-36]().

**Environment Variables**:
- `envPrefix: "WORKERS_CI_"`: Exposes environment variables prefixed with `WORKERS_CI_` to the client-side code [./vite.config.ts:37-37]().

### Svelte Configuration

The `svelte.config.js` file configures Svelte-specific settings [./svelte.config.js:1-19]().
- `preprocess: vitePreprocess()`: Integrates Vite's preprocessor for Svelte components [./svelte.config.js:13-13]().
- `compilerOptions.warningFilter`: Filters out specific Svelte compiler warnings, such as `state_referenced_locally` [./svelte.config.js:15-15]().

### Tailwind CSS

Tailwind CSS is integrated via the `@tailwindcss/vite` plugin [./vite.config.ts:8-8](). This allows for utility-first styling within Svelte components.

### Build Command

To build the application for production, use the `build` script in `package.json` [./package.json:10-10]():
```bash
pnpm run build
```
This command executes `vite build`, which compiles the Svelte application, bundles assets, and optimizes the output for deployment.

Sources:
- [./vite.config.ts:1-38]()
- [./svelte.config.js:1-19]()
- [./package.json:10-10]()
- [./package.json:8-8]()
- [./vite.config.ts:20-22]()
- [./vite.config.ts:30-32]()
- [./vite.config.ts:35-36]()
- [./vite.config.ts:37-37]()

## Deployment

The `slicer` application is designed for web deployment, with specific considerations for Cloudflare Workers and Progressive Web App (PWA) features.

### Cloudflare Workers (Wrangler)

The project uses `wrangler` for deploying to Cloudflare Workers [./package.json:74-74](). The `wrangler.toml` file (not provided in full, but implied by `wrangler` dependency) would contain the configuration for Cloudflare Pages or Workers deployment.

### `index.html` Structure

The `index.html` file is the entry point of the application [./index.html:1-74]().
- **Meta Tags**: Includes standard meta tags for character set, viewport, and theme color [./index.html:4-6]().
- **Canonical URL**: Specifies the canonical URL for SEO purposes [./index.html:7-7]().
- **PWA Manifest**: Links to the `manifest.json` file for PWA capabilities [./index.html:8-8]().
- **Title and Description**: Sets the page title and description for search engines and social media [./index.html:9-14]().
- **Discord Component Embed**: Contains a JSON script block for Discord rich embeds, providing a structured preview when the URL is shared on Discord [./index.html:15-68](). This includes the application name, description, and links to "Get started" and "Read the docs".
- **App Mount Point**: The Svelte application is mounted within the `<div id="app"></div>` element [./index.html:71-71]().
- **Main Script**: The `src/main.ts` script is loaded as a module, bootstrapping the Svelte application [./index.html:72-72]().

### PWA Manifest

The `public/manifest.json` file defines the Progressive Web App (PWA) characteristics [./public/manifest.json:1-31]().
- **Name and Description**: Provides the application's name and a short description [./public/manifest.json:2-3]().
- **Icons**: Specifies various icon sizes for different devices and contexts [./public/manifest.json:4-14]().
- **Start URL**: Defines the URL that loads when the application is launched [./public/manifest.json:16-16]().
- **Display Modes**: Sets `display` to `standalone` and `display_override` to `window-controls-overlay` for an app-like experience [./public/manifest.json:17-18]().
- **Theme and Background Colors**: Configures the theme and background colors for the application [./public/manifest.json:19-20]().
- **File Handlers**: Declares file types that the PWA can handle, allowing it to open `.zip`, `.jar`, `.war`, `.ear`, `.jmod`, and `.class` files directly [./public/manifest.json:21-30]().

### Public Assets

The `public/` directory contains static assets that are served directly.
- `favicon.ico`: The traditional favicon [./public/favicon.ico:1-2]().
- `favicon-192x192.png`: PWA icon for 192x192 resolution [./public/favicon-192x192.png:1-2]().
- `favicon-512x512.png`: PWA icon for 512x512 resolution [./public/favicon-512x512.png:1-2]().
- `manifest.json`: The PWA manifest file [./public/manifest.json:1-31]().
- `robots.txt`: (Not shown in full) Controls web crawler access.
- `sitemap.xml`: (Not shown in full) Provides a sitemap for search engines.

Sources:
- [./package.json:74-74]()
- [./index.html:1-74]()
- [./public/manifest.json:1-31]()
- [./public/favicon.ico:1-2]()
- [./public/favicon-192x192.png:1-2]()
- [./public/favicon-512x512.png:1-2]()

## Build and Deployment Workflow

The following diagram illustrates the high-level build and deployment workflow for the `slicer` application.

```mermaid
graph TD
    A[Developer] --> B{pnpm install};
    B --> C{pnpm run dev};
    C --> D[Local Development Server (Vite)];
    D --> E[Browser];

    A --> F{pnpm run build};
    F --> G[Vite Build Process];
    G --> H[Production Assets (dist/)];
    H --> I[Cloudflare Wrangler Deployment];
    I --> J[Cloudflare Pages/Workers];
    J --> K[End User Browser];

    subgraph "Build Configuration"
        G -- "Uses" --> L[vite.config.ts];
        G -- "Uses" --> M[svelte.config.js];
        G -- "Uses" --> N[package.json scripts];
    end

    subgraph "Deployment Configuration"
        I -- "Uses" --> O[wrangler.toml];
        J -- "Serves" --> P[index.html];
        J -- "Serves" --> Q[public/manifest.json];
        J -- "Serves" --> R[public/assets];
    end

    subgraph "Dependencies"
        B -- "Manages" --> S[pnpm-lock.yaml];
        B -- "Reads" --> T[package.json dependencies];
    end

    subgraph "Node.js Version"
        A -- "Uses" --> U[.node-version];
    end
```
**Diagram: Build and Deployment Workflow**

Sources:
- [./package.json:8-14]()
- [./vite.config.ts:1-38]()
- [./svelte.config.js:1-19]()
- [./pnpm-lock.yaml:1-2766]()
- [./.node-version:1-1]()
- [./index.html:1-74]()
- [./public/manifest.json:1-31]()

## Vite Configuration Details

The `vite.config.ts` file is central to how `slicer` is built and served.

```mermaid
graph TD
    A[vite.config.ts] --> B[Plugins];
    A --> C[Build Options];
    A --> D[Optimize Deps];
    A --> E[Server Options];
    A --> F[Resolve Aliases];
    A --> G[Worker Config];
    A --> H[Env Prefix];

    B --> B1["@tailwindcss/vite"];
    B --> B2["@sveltejs/vite-plugin-svelte"];

    C --> C1["sourcemap: 'hidden'"];
    C --> C2["rolldownOptions"];
    C2 --> C2a["checks: { pluginTimings: false }"];
    C2 --> C2b["output: { comments: false }"];

    D --> D1["exclude: WASM modules"];
    D1 --> D1a["@run-slicer/jasm"];
    D1 --> D1b["@run-slicer/vf"];
    D1 --> D1c["@run-slicer/cfr"];
    D1 --> D1d["@run-slicer/procyon"];

    E --> E1["fs: { strict: false }"];

    F --> F1["$lib: './src/lib'"];

    G --> G1["format: 'es'"];

    H --> H1["'WORKERS_CI_'"];
```
**Diagram: Vite Configuration Structure**

Sources:
- [./vite.config.ts:1-38]()
- [./vite.config.ts:8-8]()
- [./vite.config.ts:10-10]()
- [./vite.config.ts:11-17]()
- [./vite.config.ts:20-22]()
- [./vite.config.ts:26-27]()
- [./vite.config.ts:30-32]()
- [./vite.config.ts:35-36]()
- [./vite.config.ts:37-37]()

---

# Page: Application Bootstrap & Global State

# Application Bootstrap & Global State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app.svelte](src/app.svelte)
- [src/lib/components/crumb/task.svelte](src/lib/components/crumb/task.svelte)
- [src/lib/components/crumb/tasks.svelte](src/lib/components/crumb/tasks.svelte)
- [src/lib/components/editor/theme.ts](src/lib/components/editor/theme.ts)
- [src/lib/components/menu/menu.svelte](src/lib/components/menu/menu.svelte)
- [src/lib/components/ui/command/command-group.svelte](src/lib/components/ui/command/command-group.svelte)
- [src/lib/components/ui/command/command-link-item.svelte](src/lib/components/ui/command/command-link-item.svelte)
- [src/lib/lang/parser/jasm.ts](src/lib/lang/parser/jasm.ts)
- [src/lib/lang/parser/log.ts](src/lib/lang/parser/log.ts)
- [src/lib/log.ts](src/lib/log.ts)
- [src/lib/state.ts](src/lib/state.ts)
- [src/lib/tab.ts](src/lib/tab.ts)
- [src/lib/task.ts](src/lib/task.ts)
- [src/lib/theme.ts](src/lib/theme.ts)
- [src/lib/utils.ts](src/lib/utils.ts)

</details>



This page details the application's bootstrap process, focusing on the orchestration between `main.ts` (implicitly, as `app.svelte` is the root component) and `app.svelte`, the management of global state using Svelte stores, including persisted and URL-persisted stores, theming, the utility library, and task tracking and logging mechanisms.

## Application Orchestration (`app.svelte`)

The `app.svelte` component serves as the root of the Svelte application, orchestrating the main UI components and initializing global functionalities. It imports and renders key components such as the `Menu`, `Content`, `Crumb`, and `Command` palette, which together form the primary user interface.

The component uses Svelte's reactivity features, with `$derived` declarations to create reactive variables from Svelte stores. For instance, `tabs0`, `entries0`, `classes0`, `tasks0`, `disasms0`, and `transformers0` are derived from their respective stores, ensuring that UI updates automatically when the underlying data changes [src/app.svelte:27-32]().

### Initialization and Lifecycle Hooks

`app.svelte` utilizes Svelte's `onMount` lifecycle hook for several initialization tasks:
*   **Shortcut Registration**: It registers global keyboard shortcuts [src/app.svelte:34]().
*   **Context Menu Handling**: It overrides the default browser context menu behavior to prevent it from appearing on single right-clicks, only allowing it on double right-clicks [src/app.svelte:37-49]().
*   **URL Parameter Handling**: It checks for specific URL parameters (`urlScript`, `urlRemoteMapping`, `urlRemote`) to handle initial application state, such as loading scripts, remote mappings, or remote files directly from the URL [src/app.svelte:51-75](). This allows for deep linking and sharing specific application states.

### Core UI Components

The `app.svelte` component renders the following main UI elements:
*   **ModeWatcher**: Manages the application's theme mode (light/dark) and persists it using `themeStorageKey` and `modeStorageKey` [src/app.svelte:78]().
*   **Toaster**: Displays toast notifications for user feedback [src/app.svelte:79]().
*   **Menu**: The main application menu, providing access to various features and settings [src/app.svelte:80-89]().
*   **Content**: The central area where different tabs and panes are displayed [src/app.svelte:90-98]().
*   **Crumb**: A breadcrumb-like component, often displaying current task status and encoding information [src/app.svelte:99]().
*   **Command**: The command palette for quick access to actions [src/app.svelte:100]().
*   **Modals**: A container for modal dialogs [src/app.svelte:101]().

```mermaid
graph TD
    A[main.ts] --> B[app.svelte];
    B --> C[ModeWatcher];
    B --> D[Toaster];
    B --> E[Menu];
    B --> F[Content];
    B --> G[Crumb];
    B --> H[Command];
    B --> I[Modals];

    subgraph "app.svelte Lifecycle"
        B -- "onMount" --> J[registerShortcuts()];
        B -- "onMount" --> K[Override Context Menu];
        B -- "onMount" --> L[Handle URL Parameters];
        L -- "urlScript" --> M[ScriptLoadShareDialog];
        L -- "urlRemoteMapping" --> N[handler.loadRemoteMappings()];
        L -- "urlRemote" --> O[handler.addRemote()];
        L -- "urlRemoteFile" --> P[handler.open(entry)];
    end

    E -- "bind:panes" --> Q[panes store];
    E -- "tab" --> R[currentTab store];
    E -- "entries" --> S[entries store];
    E -- "classes" --> T[classes store];
    E -- "scripts" --> U[scripts store];
    E -- "disasms" --> V[disasms store];
    E -- "transformers" --> W[transformers store];
    E -- "handler" --> X[eventHandler];

    F -- "panes" --> Q;
    F -- "tabs" --> R;
    F -- "entries" --> S;
    F -- "classes" --> T;
    F -- "logEntries" --> Y[logEntries store];
    F -- "disasms" --> V;
    F -- "handler" --> X;

    G -- "tab" --> R;
    G -- "tasks" --> Z[tasks store];
    G -- "encoding" --> AA[currentEncoding store];
    G -- "handler" --> X;

    H -- "entries" --> S;
    H -- "handler" --> X;
```
**Diagram: `app.svelte` Orchestration**
Sources: [src/app.svelte:1-101](), [src/lib/state.ts:64-68]()

## Global State Management (`state.ts`)

The `src/lib/state.ts` file is central to managing the application's global state. It defines and exports various Svelte stores, many of which are persisted to `localStorage` or derived from URL parameters. This ensures that user preferences and application layout are maintained across sessions and can be shared via URLs.

### Persisted Stores

The `persisted` utility function [src/lib/state.ts:3]() creates Svelte writable stores that automatically save their values to `localStorage` under a specified root key (`slicer.state`) [src/lib/state.ts:5](). This allows user preferences and application settings to persist across browser sessions.

Examples of persisted stores include:
*   `locale`: User's preferred language [src/lib/state.ts:31]().
*   `themeColor`, `themeRadius`: Theming preferences [src/lib/state.ts:32-33]().
*   `projectMode`: How projects are handled ("file" or "package") [src/lib/state.ts:34]().
*   `workspaceEncoding`, `workspaceArchiveEncoding`: Encoding settings for workspace and archives [src/lib/state.ts:42-43]().
*   `toolsDisasm`, `toolsDisasmCache`, `toolsDisasmOptions`: Disassembler settings [src/lib/state.ts:49-51]().
*   `scriptingScripts`: List of loaded scripts [src/lib/state.ts:52]().
*   `editorWrap`, `editorTextSize`, `editorTextSizeSync`, `editorTextSizeLock`: Editor display settings [src/lib/state.ts:53-56]().
*   `analysisBackground`, `analysisJdkClasses`, `analysisTransformers`: Analysis engine settings [src/lib/state.ts:58-60]().
*   `panes`: The layout and content of UI panes, including their position, active tabs, and open/closed state [src/lib/state.ts:64-68](). This is a crucial store for restoring the UI layout.

### URL-Persisted Stores

The `urlPersistedRaw` and `urlPersistedRawArray` utility functions [src/lib/state.ts:3]() create Svelte stores that read their initial values from URL query parameters. This enables sharing specific application states or loading resources directly via a URL.

Examples of URL-persisted stores:
*   `urlScript`: URL of a script to load [src/lib/state.ts:92]().
*   `urlRemote`: Array of URLs for remote files to add to the workspace [src/lib/state.ts:93]().
*   `urlRemoteFile`: Specific remote file to open [src/lib/state.ts:94]().
*   `urlRemoteMapping`: URL of a mapping file to load [src/lib/state.ts:95]().

### State Management Functions

`state.ts` also provides utility functions for managing the persisted state:
*   `load(data: string)`: Loads application state from a JSON string, typically from a backup. It parses the JSON and sets items in `localStorage`, then reloads the window [src/lib/state.ts:70-79]().
*   `save()`: Exports the current `localStorage` content as a JSON string [src/lib/state.ts:81-83]().
*   `clear()`: Clears all `localStorage` data and reloads the window, effectively resetting the application to its default state [src/lib/state.ts:85-88]().

```mermaid
graph TD
    A[Application State] --> B[src/lib/state.ts];

    subgraph "Persisted Stores (localStorage)"
        B --> P1[locale];
        B --> P2[themeColor];
        B --> P3[themeRadius];
        B --> P4[projectMode];
        B --> P5[workspaceEncoding];
        B --> P6[toolsDisasm];
        B --> P7[scriptingScripts];
        B --> P8[editorWrap];
        B --> P9[analysisBackground];
        B --> P10[panes];
    end

    subgraph "URL-Persisted Stores"
        B --> U1[urlScript];
        B --> U2[urlRemote];
        B --> U3[urlRemoteFile];
        B --> U4[urlRemoteMapping];
    end

    subgraph "State Management Functions"
        B --> F1[load(data: string)];
        B --> F2[save(): string];
        B --> F3[clear()];
    end

    P10 -- "Initializes" --> T[src/lib/tab.ts::tabs store];
    T -- "Subscribes to" --> P10;
```
**Diagram: Global State Management**
Sources: [src/lib/state.ts:1-95](), [src/lib/tab.ts:117-186]()

## Theming

Theming in slicer is managed through a combination of Svelte stores and CSS variables. The `src/lib/theme.ts` file defines available themes and their associated CSS variables.

*   **`themes` array**: An array of `Theme` objects, each defining a `name`, an optional `label`, and `cssVars` for both `dark` and `light` modes [src/lib/theme.ts:14-120](). These `cssVars` are Oklch color values that are applied to the `:root` element, allowing for dynamic theme changes.
*   **`themeColor` store**: A persisted Svelte store from `src/lib/state.ts` that holds the name of the currently active theme (e.g., "zinc", "stone", "neutral") [src/lib/state.ts:32]().
*   **`themeRadius` store**: A persisted Svelte store from `src/lib/state.ts` that controls the border-radius of UI elements [src/lib/state.ts:33]().
*   **`mode` store**: Imported from `mode-watcher`, this store indicates whether the application is in "light" or "dark" mode [src/lib/theme.ts:3]().

The `Menu` component [src/lib/components/menu/menu.svelte:167-174]() allows users to select a theme color and radius, which updates the `themeColor` and `themeRadius` stores. The `ModeWatcher` component in `app.svelte` [src/app.svelte:78]() handles the automatic switching between light and dark modes based on system preferences or user selection, persisting the mode preference.

Editor themes are defined separately in `src/lib/components/editor/theme.ts`, providing `dark` and `light` themes for the CodeMirror editor [src/lib/components/editor/theme.ts:63-119](). These themes define specific syntax highlighting rules and editor UI colors.

Sources: [src/lib/state.ts:32-33](), [src/lib/theme.ts:1-150](), [src/lib/components/menu/menu.svelte:167-174](), [src/app.svelte:78](), [src/lib/components/editor/theme.ts:63-119]()

## Utility Library (`utils.ts`)

The `src/lib/utils.ts` file provides a collection of general-purpose utility functions used throughout the application. These functions cover array manipulations, asynchronous programming patterns, and Svelte store enhancements.

Key utility functions include:
*   **Array Operations**:
    *   `partition<T>(arr: T[], func: (e: T) => boolean)`: Divides an array into two based on a predicate function [src/lib/utils.ts:7-15]().
    *   `groupBy<K, V>(arr: V[], func: (e: V) => K)`: Groups elements of an array into a `Map` based on a key-generating function [src/lib/utils.ts:17-31]().
    *   `chunk<T>(arr: T[], size: number)`: Splits an array into smaller chunks of a specified size [src/lib/utils.ts:33-40]().
    *   `distribute<T>(xs: T[], ys: T[])`: Interleaves two arrays, distributing elements from the smaller array into the larger one [src/lib/utils.ts:44-79]().
    *   `uniqueBy<T, K>(arr: T[], func: (e: T) => K)`: Returns an array with unique elements based on a key-generating function [src/lib/utils.ts:229-231]().
*   **Asynchronous Operations**:
    *   `roundRobin<T>(size: number, func: () => T)`: Creates a round-robin scheduler for a given number of items [src/lib/utils.ts:81-95]().
    *   `createSemaphore(maxConcurrent: number)`: Creates a semaphore to limit concurrent operations [src/lib/utils.ts:103-125]().
    *   `rateLimit<T extends (...args: any[]) => Promise<any>>(func: T, rate: number)`: Wraps an async function to limit its execution rate using a semaphore [src/lib/utils.ts:128-141]().
    *   `Cancellable<T>` interface and `cancellable<T>(func: ...)`: Provides a mechanism to create cancellable promises, allowing long-running operations to be interrupted [src/lib/utils.ts:151-219](). This is crucial for responsive UI and resource management.
    *   `CancelledError`: A custom error class for cancelled operations [src/lib/utils.ts:144-149]().
*   **Svelte Store Enhancements**:
    *   `persisted<T>(root: string, key: string, initial: T)`: Creates a Svelte writable store that persists its value to `localStorage` [src/lib/utils.ts:233-259]().
    *   `urlPersistedRaw(key: string)` and `urlPersistedRawArray(key: string)`: Creates Svelte writable stores that read/write values from/to URL query parameters [src/lib/utils.ts:261-300]().
    *   `throttled<T>(store: Writable<T>, ms: number)`: Creates a throttled version of a writable Svelte store, limiting how frequently updates are propagated [src/lib/utils.ts:302-317]().
*   **Other Utilities**:
    *   `tryOrNull<T>(func: () => T)`: Executes a function and returns its result or `null` if an error occurs [src/lib/utils.ts:221-227]().
    *   `cyrb53(str: string, seed: number = 0)`: A fast hash function for strings [src/lib/utils.ts:319-330]().

Sources: [src/lib/utils.ts:1-231](), [src/lib/state.ts:3]()

## Task Tracking

The application includes a robust task tracking system to provide feedback to the user about ongoing background operations. This system is defined in `src/lib/task.ts`.

*   **`Task` interface**: Defines the structure of a task, including a unique `id`, a `name` (translation key), an optional `desc` (description), a `start` timestamp, and an optional `progress` (0-100) [src/lib/task.ts:6-12]().
*   **`tasks` store**: A Svelte writable store that holds a `Map` of active tasks, keyed by their `id` [src/lib/task.ts:19]().
*   **`add(task: Task)`**: Adds a new task to the `tasks` store, setting its `start` time if not already present [src/lib/task.ts:21-32]().
*   **`create(name: TranslationKey, desc: string | null, indeterminate: boolean = true)`**: Factory function to create a new `Task` object. It generates a unique ID using `cyrb53` and `Math.random()` [src/lib/task.ts:34-40](). Progress can be indeterminate or a throttled writable store.
*   **`phase(task: Task)`**: Records the time taken for a phase of a task, logs it, and resets the task's `start` time for the next phase [src/lib/task.ts:42-58]().
*   **`remove(task: Task, endPhase: boolean = true)`**: Removes a task from the `tasks` store and returns a `TaskResult` [src/lib/task.ts:60-68]().
*   **`recordTimed<T>(name: TranslationKey, desc: string | null, call: TaskAction<T>)`**: A higher-order function that creates a task, adds it, executes an asynchronous `call` function, and then removes the task, returning the result and the time taken [src/lib/task.ts:77-94]().
*   **`recordTimedProgress<T>(name: TranslationKey, desc: string | null, call: TaskAction<T>)`**: Similar to `recordTimed`, but specifically for tasks with a progress indicator [src/lib/task.ts:96-113]().
*   **`record<T>(name: TranslationKey, desc: string | null, call: TaskAction<T>)` and `recordProgress<T>(name: TranslationKey, desc: string | null, call: TaskAction<T>)`**: Simplified versions of `recordTimed` and `recordTimedProgress` that only return the result of the `call` [src/lib/task.ts:115-121]().

The `Crumb` component [src/app.svelte:99]() displays active tasks, with `tasks.svelte` [src/lib/components/crumb/tasks.svelte:18-41]() showing a summary of tasks and a popover for detailed task information. Individual tasks are rendered by `task.svelte` [src/lib/components/crumb/task.svelte:14-20]().

```mermaid
graph TD
    A[User Action] --> B{record/recordProgress};
    B --> C[create(name, desc, indeterminate)];
    C --> D[add(task)];
    D --> E[tasks store];
    E -- "Updates UI" --> F[Crumb Component];
    F --> G[tasks.svelte];
    G --> H[task.svelte];
    D -- "Executes" --> I[TaskAction<T>];
    I -- "Completes/Errors" --> J[remove(task)];
    J --> E;
    J --> K[Log Task Duration];
```
**Diagram: Task Tracking Flow**
Sources: [src/lib/task.ts:1-121](), [src/app.svelte:99](), [src/lib/components/crumb/tasks.svelte:18-41](), [src/lib/components/crumb/task.svelte:14-20]()

## Logging

The application's logging system, defined in `src/lib/log.ts`, captures and displays messages at different severity levels. It also overrides the default `console` methods to integrate with the application's logging store.

*   **`LogLevel` enum**: Defines `INFO`, `WARN`, and `ERROR` severity levels [src/lib/log.ts:4-7]().
*   **`LogEntry` interface**: Represents a single log message, including its `level`, `message`, and an optional `error` object [src/lib/log.ts:9-13]().
*   **`entries` store**: A Svelte writable store that holds an array of `LogEntry` objects. It maintains a maximum of `MAX_ENTRIES` (1000) to prevent excessive memory usage [src/lib/log.ts:16]().
*   **`log0(level, message, error)`**: The internal function that formats the log message, logs it to the browser console, and adds it to the `entries` store [src/lib/log.ts:26-52]().
*   **`jsLog(level, data)`**: A helper function to process arguments passed to the overridden `console` methods [src/lib/log.ts:54-60]().
*   **Console Overrides**: The `console.info`, `console.warn`, and `console.error` methods are overridden to pipe their output through `jsLog` and into the application's `entries` store [src/lib/log.ts:62-64](). `console.log` is aliased to `console.info` [src/lib/log.ts:66]().
*   **Convenience Functions**: `log`, `warn`, and `error` functions are provided for easy logging at specific levels [src/lib/log.ts:68-70]().

The `Content` component [src/app.svelte:90-98]() receives `$logEntries` and displays them, typically in a dedicated logging pane.

Sources: [src/lib/log.ts:1-70](), [src/app.svelte:90-98]()

---

# Page: Contributing & Project Meta

# Contributing & Project Meta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.prettierignore](.prettierignore)
- [.prettierrc](.prettierrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [assets/slicer.png](assets/slicer.png)
- [crowdin.yml](crowdin.yml)
- [src/lib/components/dialog/about.svelte](src/lib/components/dialog/about.svelte)
- [src/lib/components/pane/media/media.svelte](src/lib/components/pane/media/media.svelte)
- [src/lib/components/pane/root.svelte](src/lib/components/pane/root.svelte)

</details>



This page outlines the guidelines and processes for contributing to the `slicer` project, including code formatting, issue reporting, and the translation workflow.

## Contributing Guidelines

The `slicer` project welcomes contributions. To ensure a smooth collaboration, contributors should adhere to the following guidelines:

1.  **Code Formatting**: All code should be formatted using [Prettier](https://prettier.io/) to maintain a consistent style. You can run `pnpm format` to automatically format your code before submitting a pull request [CONTRIBUTING.md:7-8]().
2.  **Styling**: When defining colors and other styles (e.g., rounding), use CSS variables declared in `src/main.css` [CONTRIBUTING.md:9-10](). This approach facilitates easy theme changes.
3.  **JavaScript Syntax**: Prefer arrow functions over traditional function declarations. Use `const` or `let` for variable declarations instead of `var` [CONTRIBUTING.md:11-12]().
4.  **UI Actions**: Avoid triggering UI actions (such as toast notifications) directly within internal functions, especially those located in `$lib/workspace` [CONTRIBUTING.md:13-14](). If a UI response is necessary, implement it in the component that calls the function or through the generalized UI handler in `$lib/event` [CONTRIBUTING.md:14]().
5.  **Major Features**: For significant feature implementations, it is recommended to open an issue or discussion first to deliberate on the proposed changes [CONTRIBUTING.md:15-16](). This ensures alignment with the project's direction and prevents wasted effort.
6.  **Translations**: To contribute translations for `slicer`, use the [Crowdin project](https://crowdin.com/project/slicer) [CONTRIBUTING.md:17](). Translations are periodically synced from Crowdin to the repository. If a language is not available, please open an issue to request its addition [CONTRIBUTING.md:17-18]().

Sources:
- [CONTRIBUTING.md:1-19]()

## Issue Templates

The `slicer` project uses GitHub issue templates to streamline the reporting of bugs and feature requests. These templates help gather necessary information for efficient issue resolution.

### Bug Report

The bug report template (`.github/ISSUE_TEMPLATE/bug_report.md`) prompts contributors to provide a clear and concise description of the bug, steps to reproduce it, the expected behavior, and optional screenshots [.github/ISSUE_TEMPLATE/bug_report.md:9-23]().

### Feature Request

The feature request template (`.github/ISSUE_TEMPLATE/feature_request.md`) guides contributors in describing the problem their feature aims to solve and the desired solution [.github/ISSUE_TEMPLATE/feature_request.md:9-12]().

Sources:
- [.github/ISSUE_TEMPLATE/bug_report.md:1-23]()
- [.github/ISSUE_TEMPLATE/feature_request.md:1-12]()

## Formatting Conventions

Code formatting is enforced using Prettier and configured via `.prettierrc`. This ensures a consistent code style across the project.

### Prettier Configuration

The `.prettierrc` file specifies the following formatting rules:
-   `arrowParens`: `always` [.prettierrc:2]()
-   `singleQuote`: `false` [.prettierrc:3]()
-   `semi`: `true` [.prettierrc:4]()
-   `trailingComma`: `es5` [.prettierrc:5]()
-   `organizeImportsSkipDestructiveCodeActions`: `true` [.prettierrc:6]()
-   `plugins`: Includes `prettier-plugin-organize-imports`, `prettier-plugin-svelte`, and `prettier-plugin-tailwindcss` [.prettierrc:7]().
-   `overrides`: For `.svelte` files, the parser is set to `svelte` [.prettierrc:8]().

### Ignored Files

The `.prettierignore` file lists files and directories that Prettier should not format. This typically includes lock files and generated code.
-   `pnpm-lock.yaml` [.prettierignore:2]()
-   `/src/locale/index.ts` [.prettierignore:5]()
-   `crowdin.yml` [.prettierignore:6]()

Sources:
- [.prettierignore:1-6]()
- [.prettierrc:1-9]()

## Translation Workflow via Crowdin

`slicer` uses Crowdin for managing translations, enabling community members to contribute to localizing the application.

### Crowdin Integration

The `crowdin.yml` configuration file defines how source language files are mapped to translation files:
-   **Source File**: `/src/locale/en.json` is designated as the primary source file for translations [crowdin.yml:2]().
-   **Translation Pattern**: Translated files will be generated following the pattern `/src/locale/%two_letters_code%.json` [crowdin.yml:3](). This means, for example, the German translation would be `de.json`.

This setup allows Crowdin to automatically synchronize the English source file with various language translations, which are then pulled back into the repository.

### Translation Process

1.  **Join the Crowdin Project**: Contributors interested in translating `slicer` should join the official [Crowdin project](https://crowdin.com/project/slicer) [CONTRIBUTING.md:17]().
2.  **Translate Strings**: Within the Crowdin platform, translators can access the source English strings and provide translations for their target language.
3.  **Syncing Translations**: The project maintainers periodically sync the completed translations from Crowdin back into the `slicer` repository. These translated files are then integrated into the application, making the new languages available to users.

### Translation Workflow Diagram

```mermaid
graph TD
    A["Contributor"] --> B["Crowdin Platform"];
    B -- "Translates strings" --> C["Translated Files (e.g., de.json, es.json)"];
    C -- "Periodically synced" --> D["slicer Repository"];
    D -- "Build Process" --> E["slicer Application"];
    E -- "User selects language" --> F["Localized UI"];

    subgraph "slicer Repository"
        D_en["/src/locale/en.json"]
        D_crowdin_yml["crowdin.yml"]
    end

    D_en -- "Source for Crowdin" --> B;
    D_crowdin_yml -- "Defines sync pattern" --> B;
```
**Diagram: Crowdin Translation Workflow**

Sources:
- [CONTRIBUTING.md:17]()
- [crowdin.yml:1-3]()
- [src/lib/components/pane/media/media.svelte:5]()
- [src/lib/components/dialog/about.svelte:16]()
- [src/lib/components/pane/root.svelte:5]()

---

# Page: Workspace & Entry Model

# Workspace & Entry Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/icons/index.ts](src/lib/components/icons/index.ts)
- [src/lib/components/pane/structure/summary.svelte](src/lib/components/pane/structure/summary.svelte)
- [src/lib/workspace/analysis/types.ts](src/lib/workspace/analysis/types.ts)
- [src/lib/workspace/index.ts](src/lib/workspace/index.ts)

</details>



The Workspace in slicer is the central hub for all loaded data, its representation, and the subsequent analysis. This page provides a high-level overview of how data is ingested, transformed into `Entry` objects, and managed within the application. Detailed explanations of each component are provided in the linked child pages.

## Data Loading and Entry Representation

slicer can load various types of data, including individual files, ZIP archives, and remote resources. Once loaded, this raw data is abstracted and represented as `Entry` objects. An `Entry` is a fundamental data structure that encapsulates the raw data along with metadata such as its type, name, and current analysis state. Different types of entries exist to represent specific data structures, such as `ClassEntry` for Java class files and `MemberEntry` for individual class members. The system also supports aliases and transformations, allowing for flexible data handling and renaming.

For details, see [Entries, Data Sources and Loading](#2.1).

### Entry Object Model

The core `Entry` interface and its specialized forms are defined in [src/lib/workspace/index.ts:58-80]().

```typescript
export interface Entry extends Named {
    type: EntryType;
    parent?: Entry;
    data: Data;
    state: AnalysisState;
}

export interface ArchiveEntry extends Entry {
    type: EntryType.ARCHIVE;
    archive: Zip;
}

export interface ClassEntry extends Entry {
    type: EntryType.CLASS | EntryType.MEMBER;
    node: Node;
    entryPoints: EntryPointType[];
    characteristics: CharacteristicType[];
}

export interface MemberEntry extends ClassEntry {
    type: EntryType.MEMBER;
    member: Member;
}
```

The `EntryType` enum categorizes the nature of the data:
```typescript
export const enum EntryType {
    FILE = "file",
    ARCHIVE = "archive",

    // post-analysis types
    CLASS = "class",
    MEMBER = "member",
    BINARY_XML = "binary_xml",
}
```
Sources: [src/lib/workspace/index.ts:30-38]()

### Entry Lifecycle Diagram

```mermaid
graph TD
    A[Raw Data] --> B{Data Source};
    B -- "File/URL" --> C[Data Abstraction (Data)];
    C --> D[Entry Creation (Entry)];
    D -- "Type: FILE, ARCHIVE" --> E[Initial Analysis (AnalysisState.NONE)];
    E -- "Analyze (analyze())" --> F[Full Analysis (AnalysisState.FULL)];
    F -- "Class File" --> G[ClassEntry];
    F -- "Member" --> H[MemberEntry];
    F -- "Binary XML" --> I[BinaryXmlEntry];
    G -- "Transform (transform())" --> J[Transformed ClassEntry];
    H -- "Transform (transform())" --> K[Transformed MemberEntry];
    J --> L[Workspace (entries store)];
    K --> L;
    I --> L;
    D -- "Alias (aliasEntry())" --> M[Aliased Entry];
    M --> L;

    subgraph "Code Entities"
        B -- "fileData(), memoryData(), zipData()" --> C;
        C -- "Entry interface" --> D;
        D -- "EntryType enum" --> D;
        E -- "analyze(), AnalysisState" --> F;
        G -- "ClassEntry interface" --> G;
        H -- "MemberEntry interface" --> H;
        J -- "transform()" --> J;
        K -- "transform()" --> K;
        L -- "entries writable store" --> L;
        M -- "aliasEntry()" --> M;
    end
```
Sources: [src/lib/workspace/index.ts:58-80](), [src/lib/workspace/index.ts:30-38](), [src/lib/workspace/index.ts:27](), [src/lib/workspace/index.ts:150-163](), [src/lib/workspace/index.ts:171]()

## Format Readers

The `reader/` subsystem is responsible for parsing and interpreting various file formats. This includes specialized readers for common binary formats like hexadecimal data, Android binary XML, and HPROF heap dumps. To maintain application responsiveness, computationally intensive parsing tasks are often offloaded to Web Workers.

For details, see [Format Readers](#2.2).

## JDK Classpath & Source Lookup

slicer provides support for managing the JDK classpath, which is crucial for accurate Java bytecode analysis and decompilation. This subsystem assists in resolving source code for disassembled classes and includes helpers for parsing Java language constructs. This enables features like displaying original source code alongside bytecode and providing context-aware analysis.

For details, see [JDK Classpath & Source Lookup](#2.3).

## Workspace Management

The `entries` writable store [src/lib/workspace/index.ts:171]() holds all currently loaded `Entry` objects. This store is central to the workspace, allowing other parts of the application to access and manipulate the loaded data. The workspace also manages background analysis tasks and reacts to changes in mappings, triggering re-analysis when necessary [src/lib/workspace/index.ts:181-195]().

### Entry Point and Characteristic Types

`ClassEntry` objects can have associated `EntryPointType` and `CharacteristicType` values, which are used to identify specific behaviors or roles of a class. These types are defined in [src/lib/workspace/analysis/types.ts:1-20]().

```typescript
export enum EntryPointType {
    MAIN = "main",
    AGENT = "agent",
    MINECRAFT_BUKKIT = "minecraft.bukkit",
    MINECRAFT_BUNGEE = "minecraft.bungee",
    MINECRAFT_VELOCITY = "minecraft.velocity",
    MINECRAFT_FORGE = "minecraft.forge",
    MINECRAFT_FABRIC = "minecraft.fabric",
}

export enum CharacteristicType {
    CLASS_LOADING = "class-loading",
    ENCRYPTION = "encryption",
    FILE_IO = "file-io",
    NETWORK_IO = "network-io",
    OBJECT_SERDES = "object-serdes",
    REFLECTION = "reflection",
    NATIVE_CODE = "native-code",
    PROCESS_MANIPULATION = "process-manipulation",
}
```
These types are used throughout the UI, for example, in the structure pane summary to group and display classes by their identified entry points and characteristics [src/lib/components/pane/structure/summary.svelte:31-73](). Icons are also provided for these types [src/lib/components/icons/index.ts:125-137]().

### Workspace Data Flow

```mermaid
graph TD
    A[User Action: Load File/Archive] --> B(Data Sources);
    B -- "fileData(), zipData(), memoryData()" --> C[Data Abstraction (Data)];
    C --> D[Entry Creation];
    D -- "EntryType.FILE, EntryType.ARCHIVE" --> E[entries writable store];
    E -- "New/Updated Entries" --> F[Analysis Pipeline];
    F -- "analyze(), analyzeBackground()" --> G[AnalysisState Update];
    G -- "ClassEntry, MemberEntry" --> E;
    E -- "mappings.subscribe()" --> F;
    F -- "transform()" --> H[Transformed Entry];
    H --> E;
    E -- "derived stores (classes)" --> I[UI Components];
    I -- "entryIcon(), classIcon()" --> J[Icon Rendering];
    I -- "handler.open(entry)" --> K[Tab/Pane Display];

    subgraph "Code Entities"
        B -- "src/lib/workspace/data.ts" --> C;
        D -- "Entry interface" --> D;
        E -- "src/lib/workspace/index.ts:171" --> E;
        F -- "src/lib/workspace/analysis/index.ts" --> F;
        G -- "AnalysisState enum" --> G;
        H -- "src/lib/workspace/index.ts:82-104" --> H;
        I -- "src/lib/components/pane/structure/summary.svelte" --> I;
        J -- "src/lib/components/icons/index.ts:119-142" --> J;
        K -- "src/lib/event/handler.ts" --> K;
    end
```
Sources: [src/lib/workspace/index.ts:171](), [src/lib/workspace/index.ts:181-195](), [src/lib/workspace/analysis/types.ts:1-20](), [src/lib/components/pane/structure/summary.svelte:31-73](), [src/lib/components/icons/index.ts:125-137](), [src/lib/workspace/index.ts:82-104]()

---

# Page: Entries, Data Sources and Loading

# Entries, Data Sources and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [script/index.d.ts](script/index.d.ts)
- [src/lib/components/command.svelte](src/lib/components/command.svelte)
- [src/lib/components/dialog/properties.svelte](src/lib/components/dialog/properties.svelte)
- [src/lib/components/icons/index.ts](src/lib/components/icons/index.ts)
- [src/lib/components/pane/code/usage.svelte](src/lib/components/pane/code/usage.svelte)
- [src/lib/components/pane/code/usages.svelte](src/lib/components/pane/code/usages.svelte)
- [src/lib/components/pane/structure/summary.svelte](src/lib/components/pane/structure/summary.svelte)
- [src/lib/workspace/analysis/types.ts](src/lib/workspace/analysis/types.ts)
- [src/lib/workspace/data.ts](src/lib/workspace/data.ts)
- [src/lib/workspace/encoding.ts](src/lib/workspace/encoding.ts)
- [src/lib/workspace/index.ts](src/lib/workspace/index.ts)

</details>



This page details how data is represented, loaded, and managed within slicer. It covers the core `Entry` model, various data sources (files, ZIP archives, remote URLs), mechanisms for aliasing and transforming entries, and how character encodings are handled.

## The Entry Model

The fundamental unit of data in slicer is an `Entry` [src/lib/workspace/index.ts:58-63](). An `Entry` represents a file or a logical component within a file, such as a Java class or a member of a class. All data loaded into the workspace is eventually represented as one or more `Entry` objects.

### Entry Types

The `EntryType` enum [src/lib/workspace/index.ts:30-38]() defines the different categories of entries:

*   `FILE`: A standalone file.
*   `ARCHIVE`: A file that contains other files, such as a ZIP or JAR.
*   `CLASS`: A Java class file.
*   `MEMBER`: A member (method or field) within a Java class.
*   `BINARY_XML`: An Android binary XML file.

### Core Entry Interfaces

The base `Entry` interface [src/lib/workspace/index.ts:58-63]() includes:
*   `type`: The `EntryType` of the entry.
*   `name`: The full path or identifier of the entry.
*   `shortName`: A shorter, display-friendly name.
*   `extension`: The file extension, if any.
*   `parent`: An optional reference to a parent entry (e.g., an archive for an archive entry, or a class for a member).
*   `data`: A `Data` object providing access to the entry's raw bytes.
*   `state`: The `AnalysisState` indicating the current analysis status of the entry.

Specialized entry types extend the base `Entry` interface:
*   `ArchiveEntry` [src/lib/workspace/index.ts:65-68](): Represents an archive file, containing a `Zip` object.
*   `ClassEntry` [src/lib/workspace/index.ts:70-75](): Represents a Java class, including its `Node` (from `@katana-project/asm`), `entryPoints`, and `characteristics`.
*   `MemberEntry` [src/lib/workspace/index.ts:77-80](): Represents a Java class member, extending `ClassEntry` and adding a `Member` object.

### Entry References

`EntryRef` [src/lib/workspace/index.ts:41-44]() provides a way to reference an entry by its name, allowing for indirect access that sidesteps Svelte's reactivity system. The `entryRef` function [src/lib/workspace/index.ts:46-56]() creates such a reference.

### Entry Icons

Icons for entries are dynamically determined by their `EntryType` and other properties. The `entryIcon` function [src/lib/components/icons/index.ts:119-142]() in `src/lib/components/icons/index.ts` maps an `Entry` to an appropriate icon component. For `ClassEntry` objects, it further inspects the class's access modifiers to return specific icons for abstract classes, interfaces, enums, records, and annotations [src/lib/components/icons/index.ts:73-84]().

#### Entry Icon Resolution
```mermaid
graph TD
    A[Entry] --> B{EntryType?};
    B -- "ARCHIVE" --> C[FileArchive Icon];
    B -- "MEMBER" --> D[Parentheses Icon];
    B -- "CLASS" --> E{ClassEntry Node?};
    E -- "Yes" --> F{Parse Modifiers};
    F --> G{Is Abstract?};
    G -- "Yes" --> H[Abstract Icon];
    G -- "No" --> I{Is Annotation?};
    I -- "Yes" --> J[Annotation Icon];
    I -- "No" --> K{Is Interface?};
    K -- "Yes" --> L[Interface Icon];
    K -- "No" --> M{Is Enum?};
    M -- "Yes" --> N[Enum Icon];
    M -- "No" --> O{Is Record?};
    O -- "Yes" --> P[Record Icon];
    O -- "No" --> Q[Class Icon];
    B -- "FILE" --> R{File Extension?};
    R -- "class, java" --> S[Coffee Icon];
    R -- "kt, kts" --> T[Kotlin Icon];
    R -- "json, jsonc, json5" --> U[Braces Icon];
    R -- "jpg, png, gif, webp" --> V[Image Icon];
    R -- "mp4, webm, ogg, mp3, wav, flac, mov, avi, m4a, aac, mkv" --> W[FilePlay Icon];
    R -- "html, xml, xhtml, mhtml, htm, svg" --> X[CodeXml Icon];
    R -- "yaml, yml" --> Y[TextQuote Icon];
    R -- "toml" --> Z[TOML Icon];
    R -- "apk, xapk" --> AA[Android Icon];
    R -- "jar, zip, tar, war, ear, jmod, gz, rar, lzma, mrpack" --> AB[FileArchive Icon];
    R -- "hprof" --> AC[FileDigit Icon];
    R -- "properties, md, rst, adoc" --> AD[FileText Icon];
    R -- "txt" --> AE[TextAlignStart Icon];
    R -- "js, mjs, cjs, jsx" --> AF[JavaScript Icon];
    R -- "ts, tsx" --> AG[TypeScript Icon];
    R -- "Other" --> AH[File Icon];
```
Sources:
* [src/lib/workspace/index.ts:30-38]()
* [src/lib/workspace/index.ts:58-63]()
* [src/lib/workspace/index.ts:65-68]()
* [src/lib/workspace/index.ts:70-75]()
* [src/lib/workspace/index.ts:77-80]()
* [src/lib/workspace/index.ts:41-44]()
* [src/lib/workspace/index.ts:46-56]()
* [src/lib/components/icons/index.ts:119-142]()
* [src/lib/components/icons/index.ts:73-84]()

## Data Abstraction

The `Data` interface [src/lib/workspace/data.ts:48-53]() provides a unified way to access the raw content of an entry, regardless of its origin. It defines methods for streaming, retrieving bytes, getting text, and obtaining a Blob.

### Data Types

The `DataType` enum [src/lib/workspace/data.ts:42-46]() categorizes the source of the data:
*   `FILE`: Data originating from a user-selected file.
*   `ZIP`: Data extracted from an entry within a ZIP archive.
*   `MEMORY`: Data held in memory, often as a result of transformations or programmatic creation.

### Implementations

*   `FileData` [src/lib/workspace/data.ts:55-58](): Wraps a standard `File` object. The `fileData` function [src/lib/workspace/data.ts:60-79]() creates `FileData` instances.
*   `ZipData` [src/lib/workspace/data.ts:81-84](): Represents an entry within a `Zip` archive. The `zipData` function [src/lib/workspace/data.ts:86-116]() processes a `Zip` object to create multiple `ZipData` instances.
*   `MemoryData` [src/lib/workspace/data.ts:118-121](): Holds data as a `Uint8Array` or `Blob`. The `memoryData` function [src/lib/workspace/data.ts:123-155]() is used to create these. `textMemoryData` [src/lib/workspace/data.ts:159-161]() is a convenience function for creating `MemoryData` from a string.
*   `TransformData` [src/lib/workspace/data.ts:163-165](): Extends `MemoryData` to track the `origin` of transformed data, allowing for unwrapping to the original source using `unwrapTransforms` [src/lib/workspace/data.ts:171-178]().

### Naming and Paths

The `Named` interface [src/lib/workspace/data.ts:13-17]() defines common naming properties (`name`, `shortName`, `extension`). The `parseName` function [src/lib/workspace/data.ts:19-40]() extracts these properties from a given path string, handling common cases like trailing slashes in ZIP entries.

### Data Flow for Loading
```mermaid
graph TD
    A[User Action: Load File/Archive] --> B{File Input};
    B -- "File" --> C[fileData(File)];
    B -- "Archive (e.g., .zip, .jar)" --> D[readBlob(File)];
    D --> E[Zip Object];
    E --> F[zipData(Zip)];
    F --> G[Array of ZipData];
    C --> H[Entry Creation];
    G --> H;
    H --> I[Entry (type: FILE, ARCHIVE)];
    I --> J[entries Svelte Store];
    J --> K[Analysis Pipeline];
    K --> L[ClassEntry / MemberEntry Creation];
    L --> J;
```
Sources:
* [src/lib/workspace/data.ts:48-53]()
* [src/lib/workspace/data.ts:42-46]()
* [src/lib/workspace/data.ts:55-58]()
* [src/lib/workspace/data.ts:60-79]()
* [src/lib/workspace/data.ts:81-84]()
* [src/lib/workspace/data.ts:86-116]()
* [src/lib/workspace/data.ts:118-121]()
* [src/lib/workspace/data.ts:123-155]()
* [src/lib/workspace/data.ts:159-161]()
* [src/lib/workspace/data.ts:163-165]()
* [src/lib/workspace/data.ts:171-178]()
* [src/lib/workspace/data.ts:13-17]()
* [src/lib/workspace/data.ts:19-40]()

## Loading Mechanisms

slicer supports loading data from various sources, including local files, ZIP archives, and potentially remote URLs (though the remote loading mechanism is not explicitly detailed in the provided snippets, `fetchProgress` [src/lib/workspace/index.ts:5]() hints at its existence).

### File Loading

When a user selects a file, it's wrapped in a `FileData` object [src/lib/workspace/data.ts:60-79](). This `FileData` then forms the `data` property of a new `Entry` object.

### ZIP Archive Loading

For ZIP archives (e.g., `.jar`, `.apk`), the entire archive is first read as a `Blob` using `readBlob` from `@katana-project/zip` [src/lib/workspace/index.ts:10](). This `Blob` is then processed into a `Zip` object. The `zipData` function [src/lib/workspace/data.ts:86-116]() iterates through the entries within the `Zip` object, creating individual `ZipData` objects for each non-directory entry. Each `ZipData` object then becomes the `data` for a new `Entry`.

### Remote Loading

While not fully detailed, the presence of `fetchProgress` [src/lib/workspace/index.ts:5]() suggests a mechanism for loading data from remote URLs, likely involving fetching a `Blob` and then processing it similarly to local files or archives.

### Encoding Handling

slicer allows users to configure the character encoding for both general files and archive entries.
*   `workspaceEncoding` [src/lib/workspace/encoding.ts:1]() and `workspaceArchiveEncoding` [src/lib/workspace/encoding.ts:1]() are Svelte stores that hold the selected encoding IDs.
*   The `encodings` object [src/lib/workspace/encoding.ts:15]() defines supported encodings like `utf-8`, `utf-16`, `iso-8859-1`, and `shift-jis`.
*   `decoder` [src/lib/workspace/encoding.ts:22]() and `archiveDecoder` [src/lib/workspace/encoding.ts:23-26]() are derived Svelte stores that provide `TextDecoder` instances based on the currently selected encodings. These decoders are used when converting byte arrays to strings (e.g., `Data.text()` [src/lib/workspace/data.ts:9]()).

## Aliases and Transforms

slicer provides mechanisms to create alternative representations or views of existing entries without duplicating the underlying data.

### Aliases

Aliases allow an entry to be referenced by a different name or path.
*   `aliasEntry` [src/lib/workspace/index.ts:150-163]() creates a new `Entry` object that shares the same `data` as the original but has a different `name`, `shortName`, and `extension`. This is useful for presenting files under more conventional names or paths.
*   `classAliasEntry` [src/lib/workspace/index.ts:166-169]() is a specialized alias function for `ClassEntry` objects, creating an alias with a `.class` extension based on the internal class name.

### Transforms

Transforms modify the content of an entry, typically for display or analysis purposes.
*   `transformEntry` [src/lib/workspace/index.ts:118-129]() creates a new `Entry` with transformed content (provided as a string `value`) and a new extension. The original data is encoded using `utf8Encoder`.
*   `transformData` [src/lib/workspace/data.ts:167-169]() creates a `TransformData` object, which wraps the transformed `Uint8Array` while retaining a reference to the `origin`al `Data` object. This allows for tracking the transformation history.
*   `readDeferred` [src/lib/workspace/index.ts:82-104]() is a key function that applies transformations. For `CLASS` or `MEMBER` entries, it calls the internal `transform` function [src/lib/workspace/index.ts:87](). For other entry types, it dispatches a `transform` event [src/lib/workspace/index.ts:91-96]() to the scripting engine, allowing external scripts to modify the entry's data. If a script modifies the data, a new `Entry` with `transformData` is returned.

#### Entry Transformation Flow
```mermaid
graph TD
    A[Original Entry] --> B{EntryType?};
    B -- "CLASS or MEMBER" --> C[Internal transform(ClassEntry)];
    B -- "Other" --> D[rootContext.dispatchEvent("transform")];
    D -- "Script modifies data" --> E[transformData(originalData, transformedBytes)];
    D -- "Script does not modify data" --> F[Return Original Entry];
    C --> G[Transformed Entry];
    E --> G;
    F --> H[readDeferred returns Entry];
    G --> H;
```
Sources:
* [src/lib/workspace/index.ts:5]()
* [src/lib/workspace/index.ts:10]()
* [src/lib/workspace/data.ts:86-116]()
* [src/lib/workspace/encoding.ts:1]()
* [src/lib/workspace/encoding.ts:1]()
* [src/lib/workspace/encoding.ts:15]()
* [src/lib/workspace/encoding.ts:22]()
* [src/lib/workspace/encoding.ts:23-26]()
* [src/lib/workspace/data.ts:9]()
* [src/lib/workspace/index.ts:150-163]()
* [src/lib/workspace/index.ts:166-169]()
* [src/lib/workspace/index.ts:118-129]()
* [src/lib/workspace/data.ts:167-169]()
* [src/lib/workspace/data.ts:171-178]()
* [src/lib/workspace/index.ts:82-104]()
* [src/lib/workspace/index.ts:87]()
* [src/lib/workspace/index.ts:91-96]()

## Workspace Management

The `entries` Svelte store [src/lib/workspace/index.ts:171]() holds a `Map<string, Entry>` representing all loaded entries in the workspace.

*   **Background Analysis**: When `analysisBackground` [src/lib/workspace/index.ts:3]() is enabled, entries are scheduled for background analysis via `analyzeSchedule` [src/lib/workspace/index.ts:176]() and `analyzeBackground` [src/lib/workspace/index.ts:177]().
*   **Mapping Changes**: Changes to mappings (e.g., deobfuscation maps) trigger a re-analysis of `CLASS` entries to ensure their structure and member information are up-to-date [src/lib/workspace/index.ts:181-195]().
*   **Unload Prevention**: If there are entries in the workspace and `workspacePreventUnload` [src/lib/workspace/index.ts:3]() is active, the user is prompted for confirmation before navigating away from the page [src/lib/workspace/index.ts:198-201]().
*   **Class and Member Access**: The `classes` derived store [src/lib/workspace/index.ts:203-209]() provides a filtered view of only `CLASS` entries.

### Entry Properties Dialog

The `Properties` dialog [src/lib/components/dialog/properties.svelte:29-94]() displays detailed information about a selected `Entry`. It unwraps any transformations using `unwrapTransforms` [src/lib/components/dialog/properties.svelte:20]() to show properties of the original data source. It presents general properties like type, size, and last modified date, and specific properties for `ZipData` (compressed size, compression method, CRC32) [src/lib/components/dialog/properties.svelte:58-75](), `ClassEntry` (class name) [src/lib/components/dialog/properties.svelte:76-81](), `MemberEntry` (member description) [src/lib/components/dialog/properties.svelte:82-86](), and `ArchiveEntry` (number of entries) [src/lib/components/dialog/properties.svelte:87-90]().

### Workspace Search

The command palette [src/lib/components/command.svelte:116-126]() includes a workspace search feature. It filters entries based on a search term, considering both the entry's `name` and, for `ClassEntry` objects, an `alternateName` derived from the internal class name [src/lib/components/command.svelte:35-40](). Results can be sorted by name, size, or last modification date [src/lib/components/command.svelte:44-65]().

### Usages Pane

The usages pane [src/lib/components/pane/code/usages.svelte:57-71]() displays where a specific class or member is referenced. It performs a search across all loaded classes [src/lib/components/pane/code/usages.svelte:28-34]() and groups the results by the class containing the usage [src/lib/components/pane/code/usages.svelte:50-54](). Each usage can be double-clicked to open the corresponding entry [src/lib/components/pane/code/usage.svelte:61-65]().

### Structure Summary Pane

The structure summary pane [src/lib/components/pane/structure/summary.svelte:76-110]() provides an overview of the workspace, including the total number of classes, files, and mapped entries. It also groups classes by detected `EntryPointType` [src/lib/workspace/analysis/types.ts:1-9]() and `CharacteristicType` [src/lib/workspace/analysis/types.ts:11-20](), such as main methods, agents, or classes exhibiting file I/O or reflection [src/lib/components/pane/structure/summary.svelte:32-73]().

Sources:
* [src/lib/workspace/index.ts:171]()
* [src/lib/workspace/index.ts:3]()
* [src/lib/workspace/index.ts:176]()
* [src/lib/workspace/index.ts:177]()
* [src/lib/workspace/index.ts:181-195]()
* [src/lib/workspace/index.ts:3]()
* [src/lib/workspace/index.ts:198-201]()
* [src/lib/workspace/index.ts:203-209]()
* [src/lib/components/dialog/properties.svelte:29-94]()
* [src/lib/components/dialog/properties.svelte:20]()
* [src/lib/components/dialog/properties.svelte:58-75]()
* [src/lib/components/dialog/properties.svelte:76-81]()
* [src/lib/components/dialog/properties.svelte:82-86]()
* [src/lib/components/dialog/properties.svelte:87-90]()
* [src/lib/components/command.svelte:116-126]()
* [src/lib/components/command.svelte:35-40]()
* [src/lib/components/command.svelte:44-65]()
* [src/lib/components/pane/code/usages.svelte:57-71]()
* [src/lib/components/pane/code/usages.svelte:28-34]()
* [src/lib/components/pane/code/usages.svelte:50-54]()
* [src/lib/components/pane/code/usage.svelte:61-65]()
* [src/lib/components/pane/structure/summary.svelte:76-110]()
* [src/lib/workspace/analysis/types.ts:1-9]()
* [src/lib/workspace/analysis/types.ts:11-20]()
* [src/lib/components/pane/structure/summary.svelte:32-73]()

---

# Page: Format Readers

# Format Readers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/pane/dump/dump.svelte](src/lib/components/pane/dump/dump.svelte)
- [src/lib/components/pane/dump/table.svelte](src/lib/components/pane/dump/table.svelte)
- [src/lib/reader/axml/index.ts](src/lib/reader/axml/index.ts)
- [src/lib/reader/hprof/buffer.ts](src/lib/reader/hprof/buffer.ts)
- [src/lib/reader/hprof/index.ts](src/lib/reader/hprof/index.ts)
- [src/lib/reader/index.ts](src/lib/reader/index.ts)
- [src/lib/reader/worker.ts](src/lib/reader/worker.ts)

</details>


The `reader/` subsystem in Slicer is responsible for parsing and interpreting various binary and text formats. This includes general-purpose hex/binary reading, specialized parsers for Android Binary XML (AXML) and HPROF heap dumps, and mapping file readers. To maintain responsiveness of the main UI thread, computationally intensive parsing tasks are offloaded to web workers.

## Architecture and Worker Offloading
The core of the `reader/` subsystem is defined by the `Reader` interface [src/lib/reader/index.ts:6-11]() and its worker implementation. The `Reader` interface specifies methods for parsing different formats:
*   `hex(bytes: Uint8Array, rowBytes: number): Promise<string>`: Formats a byte array into a human-readable hexadecimal string.
*   `axml(bytes: Uint8Array): Promise<string>`: Parses Android Binary XML data and returns its XML representation.
*   `hprof(blob: Blob): Promise<SlurpResult>`: Parses an HPROF heap dump blob and returns a structured `SlurpResult`.
*   `mappings(data: string, src?: string, dst?: string): Promise<MappingSet>`: Parses mapping data (e.g., ProGuard, Tiny) into a `MappingSet`.

These operations are executed within a web worker to prevent blocking the main thread. This is achieved using `comlink` for RPC between the main thread and the worker.

### Reader Worker Pool
A default worker pool for `Reader` instances is created using `createDefaultWorkerPool` [src/lib/reader/index.ts:13](). Each worker instance is an instance of `ReaderWorker` [src/lib/reader/index.ts:4]().

```mermaid
graph TD
    A[Main Thread] -->|Calls methods on `workers`| B{Reader Worker Pool};
    B --> C[ReaderWorker Instance 1];
    B --> D[ReaderWorker Instance 2];
    C -->|Exposes `Reader` interface methods| E[src/lib/reader/worker.ts];
    D -->|Exposes `Reader` interface methods| E;
    E --> F{formatHex};
    E --> G{axml};
    E --> H{hprof};
    E --> I{mappings};
```
**Title: Reader Worker Pool Architecture**
Sources:
* src/lib/reader/index.ts
* src/lib/reader/worker.ts

The `ReaderWorker` [src/lib/reader/worker.ts:1-23]() exposes the `Reader` interface methods. Each method delegates to a specific parsing function:
*   `hex` calls `formatHex` [src/lib/reader/worker.ts:9-11]().
*   `hprof` calls `hprof` [src/lib/reader/worker.ts:12-14]().
*   `axml` calls `axml` [src/lib/reader/worker.ts:15-17]().
*   `mappings` calls `mappings` [src/lib/reader/worker.ts:18-22]().

Sources:
* src/lib/reader/index.ts
* src/lib/reader/worker.ts

## Hex/Binary Readers
The `hex` method [src/lib/reader/index.ts:7]() is a utility for displaying raw binary data in a hexadecimal format. It takes a `Uint8Array` and a `rowBytes` parameter to determine how many bytes are displayed per line. The actual formatting logic resides in the `formatHex` function [src/lib/reader/worker.ts:9-11](), which is part of the `utils` library.

Sources:
* src/lib/reader/index.ts
* src/lib/reader/worker.ts

## Android Binary XML (AXML)
The `axml` method [src/lib/reader/index.ts:8]() is designed to parse Android's compiled binary XML format, commonly found in `AndroidManifest.xml` files within APKs. It takes a `Uint8Array` representing the AXML data and returns a human-readable XML string.

The parsing logic is implemented in `src/lib/reader/axml/index.ts`. This file defines several `enum`s for chunk types [src/lib/reader/axml/index.ts:1-18](), complex units [src/lib/reader/axml/index.ts:20-29](), and value types [src/lib/reader/axml/index.ts:31-51]() used in the AXML format.

The `BinaryReader` class [src/lib/reader/axml/index.ts:72-122]() is a custom utility for reading various data types (U8, U16, U32, CStr) from a `Uint8Array` with position tracking.

Key parsing functions include:
*   `parseStringPool(reader: BinaryReader): string[]` [src/lib/reader/axml/index.ts:124-169](): Extracts strings from the string pool chunk.
*   `parseResourceMap(reader: BinaryReader, headerSize: number): number[]` [src/lib/reader/axml/index.ts:171-177](): Parses the resource map.

The `attrNames` array [src/lib/reader/axml/index.ts:180-264]() provides a lookup for common Android attribute names, aiding in the interpretation of attribute IDs.

Sources:
* src/lib/reader/index.ts
* src/lib/reader/axml/index.ts

## HPROF Heap Dumps
The `hprof` method [src/lib/reader/index.ts:9]() processes HPROF heap dump files, which are used for analyzing memory usage in Java applications. It accepts a `Blob` containing the HPROF data and returns a `SlurpResult` [src/lib/reader/hprof/index.ts:75-79]() object.

The HPROF parsing is handled by `src/lib/reader/hprof/index.ts`. This module defines:
*   `Tag` enum [src/lib/reader/hprof/index.ts:8-23]() and `HeapDumpTag` enum [src/lib/reader/hprof/index.ts:25-39]() for identifying different record types within the HPROF file.
*   `Type` enum [src/lib/reader/hprof/index.ts:41-51]() for primitive and object types.
*   `SlurpEntryType` enum [src/lib/reader/hprof/index.ts:54-58]() and `SlurpEntry` interface [src/lib/reader/hprof/index.ts:60-68]() to represent summarized heap objects.

The parsing process involves:
1.  **Buffer Management**: The `Buffer` interface [src/lib/reader/hprof/buffer.ts:7-27]() and `wrap` function [src/lib/reader/hprof/buffer.ts:43-209]() provide an asynchronous way to read data from a `Blob` in chunks, preventing large files from being loaded entirely into memory at once. This is crucial for handling potentially very large HPROF files. The `CHUNK_SIZE` [src/lib/reader/hprof/buffer.ts:1]() is set to 25 MiB.
2.  **Record Processing**: The `read` function [src/lib/reader/hprof/index.ts:300-488]() iterates through the HPROF file, identifying and processing different record tags.
3.  **Heap Dump Segment Handling**: Within heap dump segments, specific record types like `GC_CLASS_DUMP`, `GC_INSTANCE_DUMP`, `GC_OBJ_ARRAY_DUMP`, and `GC_PRIM_ARRAY_DUMP` are processed by functions like `readClassDumpRec` [src/lib/reader/hprof/index.ts:147-193](), `readInstanceDumpRec` [src/lib/reader/hprof/index.ts:195-216](), `readObjArrayDumpRec` [src/lib/reader/hprof/index.ts:218-242](), and `readPrimArrayDumpRec` [src/lib/reader/hprof/index.ts:244-257](). These functions extract relevant information about classes, instances, and arrays.
4.  **Summarization**: The parsed data is aggregated into `SlurpEntry` objects, which provide a summary of object counts and sizes, rather than a full object graph. This is a performance optimization for displaying heap statistics.

### HPROF Dump Pane
The `dump.svelte` component [src/lib/components/pane/dump/dump.svelte:1-70]() is responsible for displaying the parsed HPROF heap dump data.
It uses the `workers.instance().cancellable(async (w) => w.hprof(await entry.data.blob()))` [src/lib/components/pane/dump/dump.svelte:16-25]() call to offload the HPROF parsing to a worker. The `onDestroy` hook [src/lib/components/pane/dump/dump.svelte:28-30]() ensures that the parsing task can be cancelled if the component is destroyed.

The component displays key information from the `SlurpResult` such as timestamp, ID size, and total size [src/lib/components/pane/dump/dump.svelte:37-54](). The detailed entries are rendered in a `Table` component [src/lib/components/pane/dump/dump.svelte:58]().

The `table.svelte` component [src/lib/components/pane/dump/table.svelte:1-146]() provides a sortable and filterable table view of the `SlurpEntry` objects. It uses `@tanstack/table-core` for table functionalities like pagination, sorting, and filtering.

```mermaid
graph TD
    A[dump.svelte] -->|Calls `hprof` on worker| B{Reader Worker};
    B --> C[src/lib/reader/hprof/index.ts::read];
    C --> D[src/lib/reader/hprof/buffer.ts::wrap];
    D --> E[Blob (HPROF file)];
    C --> F[SlurpResult];
    F --> A;
    A --> G[table.svelte];
    G --> H[SlurpEntry[]];
```
**Title: HPROF Dump Data Flow**
Sources:
* src/lib/components/pane/dump/dump.svelte
* src/lib/components/pane/dump/table.svelte
* src/lib/reader/hprof/index.ts
* src/lib/reader/hprof/buffer.ts

Sources:
* src/lib/reader/index.ts
* src/lib/reader/hprof/index.ts
* src/lib/reader/hprof/buffer.ts
* src/lib/components/pane/dump/dump.svelte
* src/lib/components/pane/dump/table.svelte

---

# Page: JDK Classpath & Source Lookup

# JDK Classpath & Source Lookup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/icons/javascript.svelte](src/lib/components/icons/javascript.svelte)
- [src/lib/components/icons/toml.svelte](src/lib/components/icons/toml.svelte)
- [src/lib/components/icons/typescript.svelte](src/lib/components/icons/typescript.svelte)
- [src/lib/disasm/source.ts](src/lib/disasm/source.ts)
- [src/lib/lang/index.ts](src/lib/lang/index.ts)
- [src/lib/lang/parser/java.ts](src/lib/lang/parser/java.ts)
- [src/lib/lang/parser/toml.ts](src/lib/lang/parser/toml.ts)
- [src/lib/workspace/jdk.ts](src/lib/workspace/jdk.ts)

</details>



This page details how Slicer manages the JDK classpath, resolves source code for disassemblers, and provides utilities for Java language parsing. It covers the fetching and caching of JDK class files, the mechanism for disassemblers to locate required classes, and the integration of Java language support for code viewing.

## JDK Classpath Support

Slicer provides built-in support for resolving and fetching JDK class files. This is crucial for disassemblers that need to analyze or decompile code that depends on standard Java library classes. The system uses pre-indexed JDK class data hosted remotely and caches it locally using IndexedDB.

### Data Flow and Implementation

The core logic for JDK classpath management resides in `src/lib/workspace/jdk.ts` [src/lib/workspace/jdk.ts:1-83]().

1.  **Index Fetching**: Slicer fetches a `RawDataIndex` from a remote URL. This index maps Java module names to a list of class names within that module [src/lib/workspace/jdk.ts:16-28](). The current implementation uses OpenJDK 25 data from `https://data.slicer.run/25` [src/lib/workspace/jdk.ts:31-32]().
2.  **Index Creation**: The `RawDataIndex` is transformed into a `DataIndex` (a `Map<string, string>`) where each fully qualified class name is mapped directly to its corresponding `.class` file URL [src/lib/workspace/jdk.ts:34-46](). This `index` map is then exported for global use [src/lib/workspace/jdk.ts:47]().
3.  **Class Fetching and Caching**: The `findClass` function is responsible for retrieving the bytecode for a given class name [src/lib/workspace/jdk.ts:56-79]().
    *   It first checks an IndexedDB cache (`jdk-cache` database, `classes-25` object store) for the class data [src/lib/workspace/jdk.ts:57-59]().
    *   If not found in the cache, it uses the `index` map to get the URL for the class [src/lib/workspace/jdk.ts:63]().
    *   The class file is then fetched from the URL [src/lib/workspace/jdk.ts:69]().
    *   Upon successful fetch, the bytecode (`Uint8Array`) is stored in the IndexedDB cache for future use [src/lib/workspace/jdk.ts:76]().
    *   Errors during fetching are logged and displayed as toasts [src/lib/workspace/jdk.ts:70-73]().
4.  **External Type References**: The `jdkRefs` array provides a list of `ExternalTypeReference` objects for all JDK classes, useful for type resolution and autocompletion features [src/lib/workspace/jdk.ts:81-83]().

### Diagram: JDK Class Data Flow

```mermaid
graph TD
    A["slicer.run (Browser)"] --> B["fetchIndex(url)"];
    B --> C["Remote Server (data.slicer.run)"];
    C -- "index.json" --> B;
    B -- "RawDataIndex" --> D["createIndex()"];
    D -- "DataIndex (Map<className, url>)" --> E["index (Global)"];

    subgraph "findClass(name)"
        F["findClass(name)"] --> G{"IndexedDB Cache?"};
        G -- "Yes" --> H["Return cached data"];
        G -- "No" --> I["Get URL from index"];
        I --> J{"URL found?"};
        J -- "No" --> K["Return null"];
        J -- "Yes" --> L["Fetch class data from URL"];
        L -- "Uint8Array" --> M["Store in IndexedDB Cache"];
        M --> N["Return fetched data"];
    end

    E --> I;
    L --> C;
```
Sources:
- src/lib/workspace/jdk.ts:1-84

## Disassembler Source Resolution

Disassemblers often need to resolve references to other classes to provide complete and accurate output. Slicer provides a unified `EntrySource` mechanism for disassemblers to look up class bytecode, whether it's from the currently loaded workspace or the JDK classpath.

### `EntrySource` Implementation

The `createSource` function in `src/lib/disasm/source.ts` [src/lib/disasm/source.ts:7-24]() constructs an `EntrySource` function. This function takes a class name and returns its bytecode as a `Uint8Array` or `null` if not found.

The resolution order is as follows:

1.  **Current Class**: If the requested class name matches the `name` of the class being disassembled, its provided `buf` (bytecode) is returned directly [src/lib/disasm/source.ts:11-13]().
2.  **Workspace Classes**: It checks if the class exists within the currently loaded workspace entries (`$classes` store) [src/lib/disasm/source.ts:15](). If found and it's a `CLASS` entry, its bytecode is returned [src/lib/disasm/source.ts:16-19]().
3.  **JDK Classes**: If `useJdkClasses` is true, it attempts to find the class using `findClass` from the JDK classpath [src/lib/disasm/source.ts:22]().

The `createResources` function [src/lib/disasm/source.ts:27-31]() provides a list of all available class names, combining those from the workspace and, optionally, from the JDK index. This is useful for features like autocompletion or type lookup.

### Diagram: Class Resolution Flow for Disassemblers

```mermaid
graph TD
    A["Disassembler Request: resolveClass(className)"] --> B["createSource(currentClassName, currentBytecode, useJdkClasses)"];
    B --> C["EntrySource Function"];

    subgraph "EntrySource Function Logic"
        C --> D{"className == currentClassName?"};
        D -- "Yes" --> E["Return currentBytecode"];
        D -- "No" --> F{"Class in Workspace?"};
        F -- "Yes" --> G["Return Workspace Class Bytecode"];
        F -- "No" --> H{"useJdkClasses is true?"};
        H -- "Yes" --> I["findClass(className) from JDK"];
        H -- "No" --> J["Return null"];
        I --> K{"JDK Class Found?"};
        K -- "Yes" --> L["Return JDK Class Bytecode"];
        K -- "No" --> J;
    end

    G --> M["Disassembler Output"];
    L --> M;
    E --> M;
    J --> M;
```
Sources:
- src/lib/disasm/source.ts:1-32
- src/lib/workspace/jdk.ts:56-79

## Java Language Parsing Helpers

Slicer integrates various language parsers to provide syntax highlighting and other editor features. For Java, it leverages a Lezer-based parser.

The `src/lib/lang/index.ts` file [src/lib/lang/index.ts:1-94]() acts as a central registry for loading language support extensions for CodeMirror.

*   The `load` function [src/lib/lang/index.ts:17-43]() dynamically imports and returns `LanguageSupport` objects based on the requested `Language` enum value.
*   For `"java"`, it imports `java()` from `src/lib/lang/parser/java.ts` [src/lib/lang/index.ts:20]().
*   The `java` function in `src/lib/lang/parser/java.ts` [src/lib/lang/parser/java.ts:22]() creates a `LanguageSupport` instance using `javaLanguage`.
*   `javaLanguage` is defined using `LRLanguage.define` and configured with a Lezer parser (`@run-slicer/lezer-java`) [src/lib/lang/parser/java.ts:4-20](). This configuration includes properties for code folding (e.g., blocks, comments) and comment tokens.

This setup allows the CodeMirror editor to correctly highlight Java syntax, provide folding capabilities, and potentially support other language-aware features.

### Diagram: Language Parser Integration

```mermaid
graph TD
    A["CodeMirror Editor"] --> B["load(lang: Language)"];
    B --> C{"lang == 'java'?"};
    C -- "Yes" --> D["import('./parser/java').java()"];
    C -- "No" --> E["Other Language Parsers (e.g., Kotlin, XML)"];

    D --> F["java() function"];
    F --> G["new LanguageSupport(javaLanguage)"];
    G --> H["javaLanguage (LRLanguage.define)"];
    H --> I["@run-slicer/lezer-java parser"];
    I --> J["CodeMirror Language Support"];
    J --> A;
```
Sources:
- src/lib/lang/index.ts:1-95
- src/lib/lang/parser/java.ts:1-23

---

# Page: Analysis Engine

# Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/pane/search/dropdown.svelte](src/lib/components/pane/search/dropdown.svelte)
- [src/lib/components/pane/search/search.svelte](src/lib/components/pane/search/search.svelte)
- [src/lib/workspace/analysis/index.ts](src/lib/workspace/analysis/index.ts)
- [src/lib/workspace/analysis/search.ts](src/lib/workspace/analysis/search.ts)
- [src/lib/workspace/analysis/worker.ts](src/lib/workspace/analysis/worker.ts)

</details>



The Analysis Engine is responsible for processing bytecode, extracting meaningful information, and enabling various features like search, graph generation, and deobfuscation. It leverages a worker pool for parallel processing and manages the lifecycle of analysis states for entries.

## Analysis Pipeline & Workers

The analysis pipeline orchestrates how bytecode entries are processed. It defines different `AnalysisState`s (e.g., `NONE`, `PARTIAL`, `FULL`) [src/lib/workspace/analysis/index.ts:17-21]() that an `Entry` can be in, reflecting the depth of analysis performed. Analysis tasks are offloaded to a pool of `AnalysisWorker` instances [src/lib/workspace/analysis/index.ts:23](), which run in Web Workers to prevent blocking the main UI thread. These workers perform tasks such as reading class files, collecting entry points, and identifying characteristics of classes. Background analysis is scheduled to process entries efficiently without user intervention.

For details, see [Analysis Pipeline & Workers](#3.1).

Sources:
- src/lib/workspace/analysis/index.ts
- src/lib/workspace/analysis/worker.ts

## Search

The search functionality allows users to query the loaded bytecode for various patterns. It supports different `QueryType`s (e.g., `PSEUDOCODE`, `CONSTANT_POOL`, `STRING`, `FIELD`, `METHOD`) and `SearchMode`s (e.g., `PARTIAL_MATCH`, `EXACT_MATCH`, `REGEXP`) [src/lib/workspace/analysis/search.ts:4-16](). Search queries are executed on `AnalysisWorker` instances [src/lib/workspace/analysis/index.ts:187]() to leverage parallel processing. The results are then displayed in a dedicated search pane, allowing users to navigate to the relevant code sections.

For details, see [Search](#3.2).

### Search Workflow Diagram

```mermaid
graph TD
    A[User Input in Search Pane] --> B{Search Pane UI: search.svelte};
    B -- "Query (QueryType, SearchMode, Value)" --> C[search() function: index.ts];
    C -- "Filter Class Entries" --> D[Rate-limited ClassEntry Iteration];
    D -- "Dispatch to AnalysisWorker" --> E[AnalysisWorker.search(): worker.ts];
    E -- "Process SearchData (Node, Query)" --> F{Create Comparator};
    F -- "Apply Comparator based on QueryType" --> G[Search Logic (e.g., searchPoolEntries, searchMembers)];
    G -- "SearchResultData (value, member)" --> H[onResult Callback in search() function];
    H -- "Aggregate SearchResult (value, entry, member)" --> I[Update Search Pane Results];
    I --> J[Render Results in ResultGroup: results.svelte];

    subgraph UI Thread
        B
        C
        D
        H
        I
        J
    end

    subgraph Worker Thread
        E
        F
        G
    end

    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
- src/lib/workspace/analysis/index.ts
- src/lib/workspace/analysis/search.ts
- src/lib/workspace/analysis/worker.ts
- src/lib/components/pane/search/search.svelte
- src/lib/components/pane/search/dropdown.svelte

## Transformers

Bytecode transformers modify the bytecode representation of classes. These transformations can be used for normalization, improving readability, or applying deobfuscation techniques. Transformers are applied at specific `TransformationPoint`s during the analysis lifecycle [src/lib/workspace/analysis/index.ts:46](), ensuring that modifications occur at the appropriate stage. They can operate in-place on the `ClassEntry`'s `Node` object.

For details, see [Transformers](#3.3).

Sources:
- src/lib/workspace/analysis/index.ts

## Graphs: Control Flow, Call and Hierarchy

The Analysis Engine computes various graph representations of the codebase to aid understanding. This includes:
*   **Control Flow Graphs (CFG)**: Illustrate the flow of execution within methods.
*   **Call Graphs**: Show relationships between methods (who calls whom).
*   **Inheritance Graphs**: Depict class hierarchies.

These graphs are computed by the `AnalysisWorker`s [src/lib/workspace/analysis/worker.ts:21]() and then laid out using algorithms like ELK. The visual rendering is handled by SvelteFlow, with custom Svelte components for nodes and edges.

For details, see [Graphs: Control Flow, Call and Hierarchy](#3.4).

Sources:
- src/lib/workspace/analysis/worker.ts

## Mappings (Deobfuscation)

Mappings are crucial for deobfuscation, allowing the tool to translate obfuscated names back to their original, human-readable forms. The Analysis Engine supports various mapping formats, including Tiny v1/v2, SRG, CSRG, TSRG, and ProGuard. It provides functionality to load, store, and export these mappings, which are then applied during analysis and display to enhance readability.

For details, see [Mappings (Deobfuscation)](#3.5).

---

# Page: Analysis Pipeline & Workers

# Analysis Pipeline & Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/icons/index.ts](src/lib/components/icons/index.ts)
- [src/lib/components/pane/search/dropdown.svelte](src/lib/components/pane/search/dropdown.svelte)
- [src/lib/components/pane/search/search.svelte](src/lib/components/pane/search/search.svelte)
- [src/lib/components/pane/structure/summary.svelte](src/lib/components/pane/structure/summary.svelte)
- [src/lib/worker.ts](src/lib/worker.ts)
- [src/lib/workspace/analysis/index.ts](src/lib/workspace/analysis/index.ts)
- [src/lib/workspace/analysis/search.ts](src/lib/workspace/analysis/search.ts)
- [src/lib/workspace/analysis/transform/index.ts](src/lib/workspace/analysis/transform/index.ts)
- [src/lib/workspace/analysis/types.ts](src/lib/workspace/analysis/types.ts)
- [src/lib/workspace/analysis/worker.ts](src/lib/workspace/analysis/worker.ts)
- [src/lib/workspace/index.ts](src/lib/workspace/index.ts)

</details>



This page details the analysis pipeline within Slicer, focusing on the lifecycle of `AnalysisState`, how analysis tasks are scheduled and executed in the background, the `AnalysisWorker` interface, and the detection of entry points and characteristics within Java bytecode.

## Analysis State Lifecycle

The `AnalysisState` enum [src/lib/workspace/analysis/index.ts:17-21]() defines the different stages of analysis an `Entry` can be in:
*   `NONE`: No analysis has been performed.
*   `PARTIAL`: A quick, lightweight analysis has been performed, primarily for initial identification.
*   `FULL`: A comprehensive analysis has been completed, including detailed bytecode parsing and characteristic detection.

The `Entry` interface [src/lib/workspace/index.ts:58-63]() includes a `state` property to track its current analysis status.

## Scheduling and Background Analysis

Analysis tasks are managed by a worker pool and can be scheduled for background execution.

### Analysis Scheduling

When new entries are added to the workspace or when mappings change, entries might need re-analysis. The `analyzeSchedule` function [src/lib/workspace/analysis/index.ts:106-108]() adds entries to a queue for processing.

```typescript
export const analyzeSchedule = (...entries: Entry[]) => {
    entries.forEach((e) => queue.add(e));
};
```
Sources: [src/lib/workspace/analysis/index.ts:106-108]()

The `analysisBackground` Svelte store [src/lib/state]() (not shown in provided files, but referenced) controls whether background analysis is enabled. When this store changes, if enabled, `analyzeSchedule` is called for all existing entries, and `analyzeBackground` is triggered [src/lib/workspace/index.ts:174-179]().

### Background Analysis Execution

The `analyzeBackground` function [src/lib/workspace/analysis/index.ts:111-155]() is responsible for processing the queued entries.

**Diagram: Background Analysis Flow**
```mermaid
graph TD
    A[analysisBackground.subscribe] --> B{analysisBackground enabled?};
    B -- Yes --> C[analyzeSchedule all entries];
    C --> D[analyzeBackground()];
    D --> E{backgroundRunning?};
    E -- Yes --> F[Add callback to backgroundCallbacks];
    E -- No --> G[backgroundRunning = true];
    G --> H[Snapshot queue];
    H --> I[Clear queue];
    I --> J{Queue not empty & analysisBackground enabled?};
    J -- Yes --> K[recordProgress "task.analyze"];
    K --> L[Process entries in parallel with rateLimit];
    L --> M[analyze(entry, AnalysisState.PARTIAL)];
    M --> N[Update entries store];
    N --> O[backgroundRunning = false];
    O --> P{Callbacks want re-run?};
    P -- Yes --> D;
    P -- No --> Q[End];
```
Sources: [src/lib/workspace/index.ts:174-179](), [src/lib/workspace/analysis/index.ts:111-155]()

The `analyzeBackground` function:
1.  Checks if another background analysis is already running. If so, it queues a callback to run again after the current one finishes [src/lib/workspace/analysis/index.ts:113-116]().
2.  Sets `backgroundRunning` to `true` [src/lib/workspace/analysis/index.ts:119]().
3.  Takes a snapshot of the `queue` and clears it [src/lib/workspace/analysis/index.ts:122-124]().
4.  If background analysis is enabled and there are entries in the snapshot, it records progress using `recordProgress` [src/lib/workspace/analysis/index.ts:126-127]().
5.  It then processes entries in parallel, using `rateLimit` to control concurrency based on the number of available workers [src/lib/workspace/analysis/index.ts:129-138](). Each entry is passed to the `analyze` function.
6.  After processing, it updates the `entries` Svelte store to trigger UI updates [src/lib/workspace/analysis/index.ts:144-145]().
7.  Resets `backgroundRunning` to `false` [src/lib/workspace/analysis/index.ts:148]().
8.  Checks if any pending callbacks requested another run and, if so, calls `analyzeBackground` again [src/lib/workspace/analysis/index.ts:149-154]().

The `waitForBackgroundAnalysis` function [src/lib/workspace/analysis/index.ts:157-166]() allows other parts of the application to execute a function and potentially trigger a re-analysis if the background analysis is not currently running, or queue the function to be executed after the current background analysis completes. This is used, for example, when mappings change, to ensure re-analysis happens after any ongoing analysis is done [src/lib/workspace/index.ts:182-194]().

### The `analyze` Function

The core `analyze` function [src/lib/workspace/analysis/index.ts:65-102]() performs the actual analysis of an `Entry`.

**Diagram: `analyze` Function Logic**
```mermaid
graph TD
    A[analyze(entry, state)] --> B{entry.state === AnalysisState.FULL?};
    B -- Yes --> C[Return];
    B -- No --> D[unwrapTransforms(entry.data)];
    D --> E{state};
    E -- PARTIAL --> F[Switch on entry.extension];
    F -- "class" --> G[analyzeClass(entry, true)];
    E -- FULL --> H[Read magic bytes from blob];
    H --> I{Magic bytes indicate BINARY_XML?};
    I -- Yes --> J[entry.type = EntryType.BINARY_XML];
    I -- No --> K{Magic bytes indicate Java class?};
    K -- Yes --> L[analyzeClass(entry, false)];
    K -- No --> M[Break];
    J --> N[Break];
    L --> N;
    G --> N;
    N --> O[entry.state = state];
```
Sources: [src/lib/workspace/analysis/index.ts:65-102]()

Key steps in `analyze`:
1.  It first checks if the entry is already fully analyzed [src/lib/workspace/analysis/index.ts:66]().
2.  It unwraps any transformations on the entry's data to get the original bytes for analysis [src/lib/workspace/analysis/index.ts:69]().
3.  Based on the requested `AnalysisState`:
    *   `PARTIAL`: Performs a quick analysis. For `.class` files, it calls `analyzeClass` with `skipAttr = true` [src/lib/workspace/analysis/index.ts:74-78]().
    *   `FULL`: Performs a more thorough analysis. It reads magic bytes from the entry's data to detect file types like Android Binary XML or Java class files [src/lib/workspace/analysis/index.ts:82-96](). If it's a Java class, it calls `analyzeClass` with `skipAttr = false`.
4.  Finally, it updates the `entry.state` [src/lib/workspace/analysis/index.ts:101]().

The `analyzeClass` function [src/lib/workspace/analysis/index.ts:24-62]() is specifically for Java class files. It uses the `AnalysisWorker` to read the bytecode into a `Node` object, performs early transformations via `transformInPlace`, and then collects `EntryPointType` and `CharacteristicType` data.

## AnalysisWorker Interface

The `AnalysisWorker` interface [src/lib/workspace/analysis/worker.ts:15-22]() defines the operations that can be offloaded to a Web Worker. This is crucial for keeping the main thread responsive.

```typescript
export interface AnalysisWorker {
    read(data: Uint8Array, flags: number): Promise<Node>;
    search(data: SearchData): Promise<SearchResultData[]>;

    collectEntryPoints(node: Node): Promise<EntryPointType[]>;
    collectCharacteristics(node: Node): Promise<CharacteristicType[]>;
    findCallees(member: Member, owner: Node): Promise<Callable[]>;
}
```
Sources: [src/lib/workspace/analysis/worker.ts:15-22]()

These methods are exposed via Comlink [src/lib/workspace/analysis/worker.ts:98]() and executed in a dedicated worker thread.

### Worker Pool

Slicer uses a `WorkerPool` [src/lib/worker.ts:11-14]() to manage multiple `AnalysisWorker` instances. The `createDefaultWorkerPool` function [src/lib/worker.ts:119-121]() creates a pool with a size determined by `navigator.hardwareConcurrency`. This allows parallel processing of analysis tasks.

**Diagram: Worker Pool Interaction**
```mermaid
graph TD
    A[Main Thread] --> B{workers.instance().task()};
    B --> C[Worker Pool];
    C --> D[Worker 1];
    C --> E[Worker 2];
    C --> F[Worker N];
    D -- Comlink --> G[AnalysisWorker.read()];
    E -- Comlink --> H[AnalysisWorker.collectEntryPoints()];
    F -- Comlink --> I[AnalysisWorker.search()];
    G --> J[Return Node];
    H --> K[Return EntryPointType[]];
    I --> L[Return SearchResultData[]];
    J --> B;
    K --> B;
    L --> B;
```
Sources: [src/lib/workspace/analysis/index.ts:23](), [src/lib/worker.ts:119-121](), [src/lib/workspace/analysis/worker.ts:15-22]()

When a task is submitted using `workers.instance().task()`, the pool selects an available worker (or the next in a round-robin fashion if all are busy) to execute the task [src/lib/worker.ts:133-149](). Tasks can also be cancellable using `cancellable` [src/lib/worker.ts:86-115]().

## Entry Points and Characteristics Detection

After a class file is parsed into a `Node` object, the `AnalysisWorker` collects specific metadata: `EntryPointType` and `CharacteristicType`.

### Entry Point Detection

The `collectEntryPoints` method [src/lib/workspace/analysis/worker.ts:143-200]() identifies common entry points in Java applications.

**Diagram: Entry Point Detection Logic**
```mermaid
graph TD
    A[collectEntryPoints(node)] --> B{Has main method?};
    B -- Yes --> C[Add EntryPointType.MAIN];
    C --> D{Has @Agent.Premain or @Agent.AgentMain?};
    D -- Yes --> E[Add EntryPointType.AGENT];
    E --> F{Implements ModInitializer?};
    F -- Yes --> G[Add EntryPointType.MINECRAFT_FABRIC];
    G --> H{Extends JavaPlugin?};
    H -- Yes --> I[Add EntryPointType.MINECRAFT_BUKKIT];
    I --> J{Extends Plugin?};
    J -- Yes --> K[Add EntryPointType.MINECRAFT_BUNGEE];
    K --> L{Extends VelocityPlugin?};
    L -- Yes --> M[Add EntryPointType.MINECRAFT_VELOCITY];
    M --> N{Has @Mod?};
    N -- Yes --> O[Add EntryPointType.MINECRAFT_FORGE];
    O --> P[Return collected entry points];
```
Sources: [src/lib/workspace/analysis/worker.ts:143-200](), [src/lib/workspace/analysis/types.ts:1-9]()

The `EntryPointType` enum [src/lib/workspace/analysis/types.ts:1-9]() includes:
*   `MAIN`: Standard `public static void main(String[] args)` method [src/lib/workspace/analysis/worker.ts:146-151]().
*   `AGENT`: Classes annotated with `@Agent.Premain` or `@Agent.AgentMain` [src/lib/workspace/analysis/worker.ts:172-173]().
*   `MINECRAFT_FABRIC`: Classes implementing `net/fabricmc/api/ModInitializer` or similar [src/lib/workspace/analysis/worker.ts:202-206]().
*   `MINECRAFT_BUKKIT`: Classes extending `org/bukkit/plugin/java/JavaPlugin` [src/lib/workspace/analysis/worker.ts:208-211]().
*   `MINECRAFT_BUNGEE`: Classes extending `net/md_5/bungee/api/plugin/Plugin` [src/lib/workspace/analysis/worker.ts:213-216]().
*   `MINECRAFT_VELOCITY`: Classes extending `com/velocitypowered/api/plugin/Plugin` [src/lib/workspace/analysis/worker.ts:218-221]().
*   `MINECRAFT_FORGE`: Classes annotated with `@Mod` [src/lib/workspace/analysis/worker.ts:223-226]().

These entry points are displayed in the Structure pane's summary view [src/lib/components/pane/structure/summary.svelte:113-151]().

### Characteristics Detection

The `collectCharacteristics` method [src/lib/workspace/analysis/worker.ts:230-372]() identifies various characteristics of a class by analyzing its constant pool and method instructions.

The `CharacteristicType` enum [src/lib/workspace/analysis/types.ts:11-20]() includes:
*   `CLASS_LOADING`: Uses `Class.forName`, `ClassLoader.loadClass`, etc. [src/lib/workspace/analysis/worker.ts:233-236]()
*   `ENCRYPTION`: Uses `Cipher`, `MessageDigest`, `SecretKeyFactory`, etc. [src/lib/workspace/analysis/worker.ts:238-241]()
*   `FILE_IO`: Uses `FileInputStream`, `FileOutputStream`, `Files`, `Path`, etc. [src/lib/workspace/analysis/worker.ts:243-246]()
*   `NETWORK_IO`: Uses `Socket`, `ServerSocket`, `URL`, `HttpURLConnection`, etc. [src/lib/workspace/analysis/worker.ts:248-251]()
*   `OBJECT_SERDES`: Uses `ObjectInputStream`, `ObjectOutputStream`, `Serializable`, etc. [src/lib/workspace/analysis/worker.ts:253-256]()
*   `REFLECTION`: Uses `Class.getMethod`, `Class.getField`, `Method.invoke`, etc. [src/lib/workspace/analysis/worker.ts:258-261]()
*   `NATIVE_CODE`: Uses `System.loadLibrary`, `System.load`, `Native.loadLibrary`, etc. [src/lib/workspace/analysis/worker.ts:263-266]()
*   `PROCESS_MANIPULATION`: Uses `Runtime.exec`, `ProcessBuilder`, etc. [src/lib/workspace/analysis/worker.ts:268-271]()

These characteristics are also displayed in the Structure pane's summary view [src/lib/components/pane/structure/summary.svelte:113-151]().

Sources:
*   [src/lib/workspace/index.ts:1-448]()
*   [src/lib/workspace/analysis/index.ts:1-201]()
*   [src/lib/workspace/analysis/types.ts:1-20]()
*   [src/lib/workspace/analysis/worker.ts:1-373]()
*   [src/lib/worker.ts:1-151]()
*   [src/lib/components/pane/structure/summary.svelte:1-243]()
*   [src/lib/components/icons/index.ts:1-224]()
*   [src/lib/workspace/analysis/search.ts:1-40]()
*   [src/lib/components/pane/search/search.svelte:1-170]()
*   [src/lib/components/pane/search/dropdown.svelte:1-59]()
*   [src/lib/workspace/analysis/transform/index.ts:1-83]()

---

# Page: Search

# Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/pane/search/dropdown.svelte](src/lib/components/pane/search/dropdown.svelte)
- [src/lib/components/pane/search/menu.svelte](src/lib/components/pane/search/menu.svelte)
- [src/lib/components/pane/search/result.svelte](src/lib/components/pane/search/result.svelte)
- [src/lib/components/pane/search/results.svelte](src/lib/components/pane/search/results.svelte)
- [src/lib/components/pane/search/search.svelte](src/lib/components/pane/search/search.svelte)
- [src/lib/components/pane/structure/menu.svelte](src/lib/components/pane/structure/menu.svelte)
- [src/lib/workspace/analysis/index.ts](src/lib/workspace/analysis/index.ts)
- [src/lib/workspace/analysis/search.ts](src/lib/workspace/analysis/search.ts)
- [src/lib/workspace/analysis/worker.ts](src/lib/workspace/analysis/worker.ts)

</details>



This page details the search functionality within Slicer, covering the data structures for queries and results, the worker-side implementation of the search logic, and the user interface components for performing searches and rendering results.

## Search Concepts: QueryType, SearchMode, SearchQuery, SearchResult

The search feature in Slicer is built around several key concepts that define how searches are performed and how results are structured.

*   **`QueryType`**: This enum [src/lib/workspace/analysis/search.ts:4-9]() specifies the type of content to search within a Java class.
    *   `PSEUDOCODE`: Searches within the disassembled bytecode instructions.
    *   `CONSTANT_POOL`: Searches within the constant pool entries of a class.
    *   `STRING`: Specifically searches for string literals in the constant pool.
    *   `FIELD`: Searches for field names or field references.
    *   `METHOD`: Searches for method names or method references.
*   **`SearchMode`**: This enum [src/lib/workspace/analysis/search.ts:12-15]() defines how the search `value` is matched against the target content.
    *   `PARTIAL_MATCH`: Matches if the target string contains the search `value`.
    *   `EXACT_MATCH`: Matches if the target string is identical to the search `value`.
    *   `REGEXP`: Matches if the target string matches the provided regular expression `value`.
*   **`SearchQuery`**: This interface [src/lib/workspace/analysis/search.ts:18-23]() encapsulates all parameters for a search operation. It includes the `type`, `value`, `mode`, and a `ref` boolean indicating whether to search for references (e.g., field references instead of field names).
*   **`SearchResult`**: This interface [src/lib/workspace/analysis/search.ts:25-29]() represents a single search hit. It contains the `value` that matched, the `entry` (a `ClassEntry`) where the match was found, and an optional `member` (a `Member`) if the result is associated with a specific field or method.

### Search Data Flow

The `SearchQuery` and `SearchResult` interfaces have corresponding `SearchData` and `SearchResultData` interfaces [src/lib/workspace/analysis/search.ts:33-40]() used for marshalling data across the worker boundary. `SearchData` includes the `Node` object (representing the parsed class file) in addition to the query parameters, while `SearchResultData` omits the `entry` as it's added back on the main thread.

Sources:
*   src/lib/workspace/analysis/search.ts
*   src/lib/workspace/analysis/index.ts

## Worker-Side Search Implementation

The actual search logic is offloaded to a Web Worker to keep the main UI thread responsive. The `AnalysisWorker` interface [src/lib/workspace/analysis/worker.ts:15-22]() defines the `search` method, which takes `SearchData` and returns a promise of `SearchResultData[]`.

### `AnalysisWorker`

The `AnalysisWorker` is implemented in `src/lib/workspace/analysis/worker.ts`. It exposes several asynchronous methods, including `read`, `search`, `collectEntryPoints`, `collectCharacteristics`, and `findCallees` [src/lib/workspace/analysis/worker.ts:98-141]().

The `search` method [src/lib/workspace/analysis/worker.ts:102-141]() is responsible for executing the search query against a given `Node` (parsed class file).

#### `createComparator`

A helper function `createComparator` [src/lib/workspace/analysis/worker.ts:25-34]() is used to create a comparison function based on the `SearchMode`. This function handles `PARTIAL_MATCH`, `EXACT_MATCH`, and `REGEXP` modes.

#### Search Logic per `QueryType`

The `search` method uses a `switch` statement on `QueryType` to delegate to specific search implementations:

*   **`QueryType.PSEUDOCODE`**: Iterates through all methods in the `Node`, reads their `CodeAttribute` using `readCode0` [src/lib/workspace/analysis/worker.ts:37-50](), and formats each instruction using `formatInsn` [src/lib/workspace/analysis/worker.ts:113-114](). The formatted instruction string is then compared using the `comparator`.
*   **`QueryType.CONSTANT_POOL`**: Iterates through all entries in the `node.pool`, formats them using `formatEntry` [src/lib/workspace/analysis/worker.ts:122-124](), and applies the `comparator`.
*   **`QueryType.STRING`**: Calls `searchPoolEntries` [src/lib/workspace/analysis/worker.ts:66-76]() with a filter to only include `ConstantType.STRING` entries.
*   **`QueryType.FIELD`**:
    *   If `ref` is true, it calls `searchPoolEntries` [src/lib/workspace/analysis/worker.ts:131-134]() to search for `NAME_AND_TYPE` entries that are not methods.
    *   Otherwise, it calls `searchMembers` [src/lib/workspace/analysis/worker.ts:83-90]() to search directly within the `node.fields`.
*   **`QueryType.METHOD`**:
    *   If `ref` is true, it calls `searchPoolEntries` [src/lib/workspace/analysis/worker.ts:138]() to search for `NAME_AND_TYPE` entries that are methods using `isMethodNameType` [src/lib/workspace/analysis/worker.ts:79-81]().
    *   Otherwise, it calls `searchMembers` [src/lib/workspace/analysis/worker.ts:139]() to search directly within the `node.methods`.

### Worker Pool Integration

The `workers` constant [src/lib/workspace/analysis/index.ts:23]() is a `DefaultWorkerPool` instance that manages `AnalysisWorker` instances. The main thread interacts with these workers via `workers.instance().task(...)` [src/lib/workspace/analysis/index.ts:187](), which dispatches tasks to available workers.

The `search` function on the main thread [src/lib/workspace/analysis/index.ts:170-190]() filters for `ClassEntry` types, then uses `Promise.all` and `rateLimit` to distribute search tasks across the worker pool. Each worker's result is then augmented with the `entry` object and passed to the `onResult` callback.

```mermaid
graph TD
    A[Main Thread] --> B{search(entries, query, onResult)};
    B --> C{Filter entries to ClassEntry};
    C --> D[Create Cancellable Task];
    D --> E[recordProgress "task.search"];
    E --> F{Iterate ClassEntry[]};
    F --> G[rateLimit tasks to workers.size * 2];
    G --> H{workers.instance().task(w => w.search(SearchData))};
    H --> I[AnalysisWorker.search(SearchData)];
    I --> J{createComparator(value, mode)};
    I --> K{Switch QueryType};
    K --> L[Search Logic (e.g., searchPoolEntries, searchMembers, formatInsn)];
    L --> M[SearchResultData[]];
    M --> N[Augment SearchResultData with Entry];
    N --> O[onResult(SearchResult)];
    O --> P[Update UI with results];
```

**Diagram: Search Data Flow**

Sources:
*   src/lib/workspace/analysis/worker.ts
*   src/lib/workspace/analysis/index.ts
*   src/lib/workspace/analysis/search.ts

## Search Pane UI and Result Rendering

The search functionality is exposed through a dedicated search pane in the Slicer UI, implemented in `src/lib/components/pane/search/search.svelte`.

### Search Pane (`search.svelte`)

The `search.svelte` component [src/lib/components/pane/search/search.svelte:1-170]() provides the user interface for performing searches.

#### State Management

The component uses Svelte's `$state` and `$derived` runes for reactive state management:
*   `value`: The current search query string [src/lib/components/pane/search/search.svelte:19]().
*   `searching`: A boolean indicating if a search is currently in progress [src/lib/components/pane/search/search.svelte:21]().
*   `time`: The time taken for the search, updated during the search [src/lib/components/pane/search/search.svelte:22]().
*   `cancelSearch`: A function to cancel the ongoing search [src/lib/components/pane/search/search.svelte:23]().
*   `type`: The selected `QueryType` [src/lib/components/pane/search/search.svelte:25]().
*   `mode`: The selected `SearchMode` [src/lib/components/pane/search/search.svelte:26]().
*   `ref`: A boolean indicating if references should be searched [src/lib/components/pane/search/search.svelte:27]().
*   `results`: An array of `SearchResult` objects [src/lib/components/pane/search/search.svelte:29]().
*   `resultsByEntry`: A derived state that groups `results` by their `entry.name` [src/lib/components/pane/search/search.svelte:37]().

#### User Interaction

*   **Input Field**: An `Input` component [src/lib/components/pane/search/search.svelte:122-130]() binds to the `value` state. Pressing `Enter` in this field triggers `handleSearch` [src/lib/components/pane/search/search.svelte:40]().
*   **Search Button**: Implicitly triggered by `Enter` key.
*   **Clear Button**: An `X` button [src/lib/components/pane/search/search.svelte:131-137]() calls `handleClear` [src/lib/components/pane/search/search.svelte:78]() to stop an ongoing search or clear results.
*   **Dropdown**: A `Dropdown` component [src/lib/components/pane/search/search.svelte:121]() (from `dropdown.svelte`) allows selecting `QueryType`, `SearchMode`, and the `ref` option.

#### `handleSearch` Function

The `handleSearch` function [src/lib/components/pane/search/search.svelte:39-77]() orchestrates the search process:
1.  Clears previous `results`.
2.  Sets `searching` to `true` and starts a timer.
3.  Calls the global `search` function [src/lib/workspace/analysis/index.ts:170]() with the current `entries`, `QueryType`, `value`, `SearchMode`, and `ref`.
4.  The `onResult` callback passed to `search` updates the `results` array incrementally [src/lib/components/pane/search/search.svelte:51-60]().
5.  If `SearchMode.PARTIAL_MATCH` is used, results are sorted by length for better relevance [src/lib/components/pane/search/search.svelte:55-57]().
6.  Handles cancellation via `task.cancel()` [src/lib/components/pane/search/search.svelte:63]().
7.  Catches errors and displays a toast notification [src/lib/components/pane/search/search.svelte:67-72]().
8.  Stops the timer and sets `searching` to `false` upon completion or error.

#### Initial Selection and Focus

On mount, `applySelection` [src/lib/components/pane/search/search.svelte:89-97]() checks for selected text in the window and uses it as the initial search query. The search input is also focused [src/lib/components/pane/search/search.svelte:103](). A global keyboard shortcut (Ctrl+Shift+F or Cmd+Shift+F) is registered to refocus the search input and apply selection [src/lib/components/pane/search/search.svelte:107-116]().

### Dropdown (`dropdown.svelte`)

The `dropdown.svelte` component [src/lib/components/pane/search/dropdown.svelte:1-59]() provides the UI for selecting search parameters. It uses `DropdownMenu` components from the UI library.
*   It binds to `type`, `mode`, and `ref` properties [src/lib/components/pane/search/dropdown.svelte:24]().
*   `QueryType` options are rendered as `DropdownMenuRadioItem` within a `DropdownMenuRadioGroup` [src/lib/components/pane/search/dropdown.svelte:36-41]().
*   `SearchMode` options are similarly rendered [src/lib/components/pane/search/dropdown.svelte:52-57]().
*   The `ref` option is a `DropdownMenuCheckboxItem` [src/lib/components/pane/search/dropdown.svelte:44-49]() and is disabled for certain `QueryType`s (pseudocode, constant pool, string) where references don't apply.

### Result Rendering (`results.svelte` and `result.svelte`)

Search results are rendered using `VList` from `virtua/svelte` for efficient virtualization of long lists.

*   **`results.svelte`**: This component [src/lib/components/pane/search/results.svelte:1-39]() receives `name` (entry name), `results` (an array of `SearchResult` for that entry), and `handler`.
    *   It groups results by `entry.name` and displays the entry name with its icon [src/lib/components/pane/search/results.svelte:22-32]().
    *   Clicking on an entry name opens the corresponding `Entry` in a new tab [src/lib/components/pane/search/results.svelte:27-28]().
    *   It iterates over the `results` for that entry and renders each using the `Result` component [src/lib/components/pane/search/results.svelte:37-39]().
    *   A `ContextMenu` is provided for the entry group, allowing actions like opening the code or graph view for the `Entry` [src/lib/components/pane/search/results.svelte:20-35]().
*   **`result.svelte`**: This component [src/lib/components/pane/search/result.svelte:1-44]() displays an individual `SearchResult`.
    *   It shows the `result.value` (the matched string) [src/lib/components/pane/search/result.svelte:38]().
    *   If the `SearchResult` has an associated `member`, it creates a `MemberEntry` [src/lib/workspace/index.ts:100]() and makes the result clickable. Clicking opens the `MemberEntry` in a new tab [src/lib/components/pane/search/result.svelte:19-23]().
    *   A `ContextMenu` is available for each individual result, offering options to open the associated `Entry` (or `MemberEntry`) in code or graph view [src/lib/components/pane/search/result.svelte:26-43]().

### Result Menu (`menu.svelte`)

The `menu.svelte` component [src/lib/components/pane/search/menu.svelte:1-33]() defines the context menu content for search results. It provides options to:
*   Open the associated `Entry` in a `TabType.CODE` tab (disassembler) [src/lib/components/pane/search/menu.svelte:26-29]().
*   Open the associated `Entry` in a `TabType.GRAPH` tab [src/lib/components/pane/search/menu.svelte:30-33]().

```mermaid
graph TD
    A[search.svelte] --> B[Input (Search Query)];
    A --> C[Dropdown (QueryType, SearchMode, Ref)];
    B -- "onkeydown: Enter" --> D[handleSearch()];
    C -- "bind:type, bind:mode, bind:ref" --> A;
    D -- "calls" --> E[search(entries, query, onResult)];
    E -- "dispatches to" --> F[AnalysisWorker.search()];
    F -- "returns SearchResultData[]" --> E;
    E -- "onResult callback" --> G[results: SearchResult[]];
    G -- "grouped by entry.name" --> H[resultsByEntry];
    H --> I[VList (virtua/svelte)];
    I -- "renders each group" --> J[results.svelte];
    J -- "renders each result" --> K[result.svelte];
    J -- "ContextMenuTrigger" --> L[menu.svelte (for Entry)];
    K -- "ContextMenuTrigger" --> L[menu.svelte (for MemberEntry)];
    L -- "ContextMenuItem" --> M[handler.open(entry, TabType.CODE/GRAPH)];

    subgraph "UI Components"
        B; C; I; J; K; L;
    end

    subgraph "Search Logic"
        D; E; F; G; H;
    end
```

**Diagram: Search Pane UI and Result Rendering**

Sources:
*   src/lib/components/pane/search/search.svelte
*   src/lib/components/pane/search/dropdown.svelte
*   src/lib/components/pane/search/results.svelte
*   src/lib/components/pane/search/result.svelte
*   src/lib/components/pane/search/menu.svelte
*   src/lib/workspace/analysis/index.ts

---

# Page: Transformers

# Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/worker.ts](src/lib/worker.ts)
- [src/lib/workspace/analysis/transform/index.ts](src/lib/workspace/analysis/transform/index.ts)
- [src/lib/workspace/analysis/transform/internal.ts](src/lib/workspace/analysis/transform/internal.ts)
- [src/lib/workspace/analysis/transform/norm.ts](src/lib/workspace/analysis/transform/norm.ts)
- [src/lib/workspace/analysis/transform/read.ts](src/lib/workspace/analysis/transform/read.ts)

</details>


This page details the bytecode transformers within Slicer, which are used to modify the bytecode of `ClassEntry` objects. It covers their general structure, the categorization into normalization and readability groups, the concept of transformation points, and how transformations are applied, including in-place modifications.

Transformers operate on the bytecode representation of Java classes, specifically the `Node` object from the `@katana-project/asm` library, which represents a parsed class file. They are designed to keep the `ClassEntry` structures up-to-date, as no additional analysis is performed after a transformation.

## Transformer Structure and Groups
Transformers are defined as objects implementing the `Transformer` interface [src/lib/workspace/analysis/transform/types.ts](). Each transformer has a unique `id`, an optional `group`, an optional `icon`, and a `run` method that performs the actual transformation. The `internal` flag indicates whether a transformer is part of the core system and cannot be disabled by the user.

Transformers are categorized into groups:
*   **Internal Transformers**: These are core transformers essential for Slicer's functionality, such as remapping and script-based transformations. They are always enabled.
*   **Normalization Transformers**: These transformers aim to normalize bytecode, often by removing obfuscation or applying standard optimizations. Examples include verifying bytecode, cleaning up modifiers, removing obfuscated try-catch blocks, and removing unused local variables.
*   **Readability Transformers**: These transformers focus on improving the readability of the bytecode by removing non-essential attributes or constructs that might be added by obfuscators or compilers but are not critical for execution. Examples include removing annotations, try-catch blocks, monitor instructions, local variable tables, signatures, and debug information.

The `transformers` store [src/lib/workspace/analysis/transform/index.ts:13-18]() holds all registered transformers, combining internal, readability, and normalization transformers.

```mermaid
graph TD
    subgraph "Transformer Categories"
        A[internalEarlyTransformers] --> T{transformers: Writable<Transformer[]>}
        B[readabilityTransformers] --> T
        C[normalizationTransformers] --> T
        D[internalTransformers] --> T
    end

    subgraph "Internal Transformers (src/lib/workspace/analysis/transform/internal.ts)"
        IE1[remap]
        IE2[script]
    end

    subgraph "Normalization Transformers (src/lib/workspace/analysis/transform/norm.ts)"
        N1[norm.verify]
        N2[norm.modifier]
        N3[norm.try-catch]
        N4[norm.lvt]
        N5[norm.unreachable]
    end

    subgraph "Readability Transformers (src/lib/workspace/analysis/transform/read.ts)"
        R1[read.annotation]
        R2[read.try-catch]
        R3[read.monitor]
        R4[read.lvt]
        R5[read.signature]
        R6[read.debug]
    end

    IE1 --> A
    IE2 --> D
    N1 --> C
    N2 --> C
    N3 --> C
    N4 --> C
    N5 --> C
    R1 --> B
    R2 --> B
    R3 --> B
    R4 --> B
    R5 --> B
    R6 --> B

    style T fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Transformer Categorization**
Sources: [src/lib/workspace/analysis/transform/index.ts:13-18](), [src/lib/workspace/analysis/transform/internal.ts:25-50](), [src/lib/workspace/analysis/transform/internal.ts:140-156](), [src/lib/workspace/analysis/transform/norm.ts:31-159](), [src/lib/workspace/analysis/transform/read.ts:47-148]()

## Transformation Points
Transformers can be configured to run at specific `TransformationPoint`s [src/lib/workspace/analysis/transform/types.ts](). This allows for fine-grained control over when a transformation is applied during the analysis pipeline. The available transformation points are:
*   `EARLY`: Applied early in the analysis process.
*   `LATE`: Applied later in the analysis process (default).
*   `ANY`: Can be applied at any point.

The `transform` function [src/lib/workspace/analysis/transform/index.ts:33-71]() filters transformers based on the specified `point` before execution.

## Transformation Process
The core transformation logic resides in the `transform` function [src/lib/workspace/analysis/transform/index.ts:33-71](). This asynchronous function takes a `ClassEntry` and an optional `TransformationPoint`.

1.  **Filter Transformers**: It first filters the list of all registered transformers, keeping only those that are enabled and match the specified `TransformationPoint` (or `ANY`).
2.  **Unwrap Data**: The original bytecode data of the `ClassEntry` is unwrapped to get the raw bytes, discarding any previous transformations for a clean slate. This is done via `unwrapTransforms(entry.data)` [src/lib/workspace/analysis/transform/index.ts:42]().
3.  **Clone Entry**: A shallow clone of the `ClassEntry` is created, and its `node` (the parsed class file representation) is deep-cloned using `window.structuredClone` [src/lib/workspace/analysis/transform/index.ts:46](). This ensures that transformations operate on a mutable copy without affecting the original `ClassEntry` until the transformation is complete and successful.
4.  **Execute Transformers**: Each enabled transformer's `run` method is executed sequentially. The `run` method receives the cloned `ClassEntry` and the current bytecode data. It is expected to return the modified bytecode data.
5.  **Error Handling**: If any transformer fails, an error is logged, and the original, untransformed `ClassEntry` is returned, discarding all changes made by previous transformers in the sequence [src/lib/workspace/analysis/transform/index.ts:57-59]().
6.  **Apply Transformed Data**: If transformations occurred (i.e., the `data` changed from `originalData` or previous transformations were unwrapped), the `cloneEntry`'s data is updated using `transformData` [src/lib/workspace/analysis/transform/index.ts:66](), which wraps the new bytecode with the original data source.
7.  **Return Entry**: The transformed `ClassEntry` (or the original if no transformations occurred or an error happened) is returned.

### In-Place Application
The `transformInPlace` function [src/lib/workspace/analysis/transform/index.ts:73-81]() provides a utility to apply transformations directly to an existing `ClassEntry` object. It calls `transform` to get the transformed entry and then uses `Object.assign` [src/lib/workspace/analysis/transform/index.ts:78]() to update the original `ClassEntry` with the properties of the transformed one, effectively modifying the entry in place.

```mermaid
graph TD
    A[ClassEntry] --> B{transform(entry, point)}
    B --> C{Filter Transformers}
    C --> D[unwrapTransforms(entry.data)]
    D --> E[originalData]
    A --> F[cloneEntry = structuredClone(entry)]
    E --> G{Loop through enabledTrfs}
    F --> G
    G --> H{transformer.run(cloneEntry, currentData)}
    H -- Success --> I[currentData = result]
    H -- Failure --> J[Log Error & Return Original Entry]
    I --> G
    G -- Loop End --> K{currentData !== originalData OR unwrappedData !== entry.data?}
    K -- Yes --> L[cloneEntry.data = transformData(unwrappedData, currentData)]
    L --> M[Return cloneEntry]
    K -- No --> N[Return original entry]
    J --> O[End]
    M --> O
    N --> O

    subgraph "transformInPlace(entry, point)"
        P[entry: ClassEntry] --> Q{transform(entry, point)}
        Q --> R[transformedEntry]
        R --> S{transformedEntry !== entry?}
        S -- Yes --> T[Object.assign(entry, transformedEntry)]
        S -- No --> U[No-op]
        T --> V[Return void]
        U --> V
    end
```
**Diagram: Transformation Data Flow**
Sources: [src/lib/workspace/analysis/transform/index.ts:33-71](), [src/lib/workspace/analysis/transform/index.ts:73-81]()

## Key Transformers

### Internal Transformers
*   **`remap`** [src/lib/workspace/analysis/transform/internal.ts:140-156](): This transformer applies loaded mappings to the class node. It uses a `remapper` derived store [src/lib/workspace/analysis/transform/internal.ts:56-138]() that translates class, method, and field names based on the currently active mappings. If no mappings are loaded, it skips the remapping process. The remapping is performed by the `@katana-project/asm/analysis/remap` utility.
*   **`script`** [src/lib/workspace/analysis/transform/internal.ts:25-50](): This transformer allows external scripts to modify the bytecode. It dispatches `transform` and `preload` events to the `rootContext` [src/lib/script:1](), enabling scripts to intercept and alter the `ClassEntry`'s data.

### Normalization Transformers
*   **`norm.verify`** [src/lib/workspace/analysis/transform/norm.ts:36-40](): Verifies the bytecode of the class node using `@katana-project/asm/analysis/verify`.
*   **`norm.modifier`** [src/lib/workspace/analysis/transform/norm.ts:41-54](): Cleans up synthetic and bridge modifiers from fields and methods, especially those related to obfuscated access patterns.
*   **`norm.try-catch`** [src/lib/workspace/analysis/transform/norm.ts:56-87](): Removes invalid or obfuscated try-catch blocks where `startPC` is greater than or equal to `endPC`, or where the handler points to an invalid instruction or an `ATHROW` instruction.
*   **`norm.lvt`** [src/lib/workspace/analysis/transform/norm.ts:89-142](): Removes unused local variables by replacing their store instructions with `POP` or `POP2` instructions if the variable is never loaded.
*   **`norm.unreachable`** [src/lib/workspace/analysis/transform/norm.ts:144-158](): Removes unreachable code from methods using `@katana-project/asm/analysis/reach`.

### Readability Transformers
*   **`read.annotation`** [src/lib/workspace/analysis/transform/read.ts:48-56](): Removes all annotation-related attributes from the class node, fields, and methods.
*   **`read.try-catch`** [src/lib/workspace/analysis/transform/read.ts:58-75](): Clears the exception table for all methods, effectively removing all try-catch blocks.
*   **`read.monitor`** [src/lib/workspace/analysis/transform/read.ts:77-96](): Replaces `MONITORENTER` and `MONITOREXIT` instructions with `POP` instructions.
*   **`read.lvt`** [src/lib/workspace/analysis/transform/read.ts:98-117](): Removes local variable table attributes and method parameter attributes.
*   **`read.signature`** [src/lib/workspace/analysis/transform/read.ts:119-127](): Removes `Signature` attributes.
*   **`read.debug`** [src/lib/workspace/analysis/transform/read.ts:129-147](): Removes various debug-related attributes such as `Deprecated`, `SourceFile`, `SourceDebugExtension`, and `LineNumberTable`.

Sources: [src/lib/workspace/analysis/transform/index.ts:13-18](), [src/lib/workspace/analysis/transform/internal.ts:25-50](), [src/lib/workspace/analysis/transform/internal.ts:56-138](), [src/lib/workspace/analysis/transform/internal.ts:140-156](), [src/lib/workspace/analysis/transform/norm.ts:36-40](), [src/lib/workspace/analysis/transform/norm.ts:41-54](), [src/lib/workspace/analysis/transform/norm.ts:56-87](), [src/lib/workspace/analysis/transform/norm.ts:89-142](), [src/lib/workspace/analysis/transform/norm.ts:144-158](), [src/lib/workspace/analysis/transform/read.ts:48-56](), [src/lib/workspace/analysis/transform/read.ts:58-75](), [src/lib/workspace/analysis/transform/read.ts:77-96](), [src/lib/workspace/analysis/transform/read.ts:98-117](), [src/lib/workspace/analysis/transform/read.ts:119-127](), [src/lib/workspace/analysis/transform/read.ts:129-147]()

---

# Page: Graphs: Control Flow, Call and Hierarchy

# Graphs: Control Flow, Call and Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/icons/java/mark/final-mark.svelte](src/lib/components/icons/java/mark/final-mark.svelte)
- [src/lib/components/icons/java/mark/static-mark.svelte](src/lib/components/icons/java/mark/static-mark.svelte)
- [src/lib/components/pane/code/hierarchy.svelte](src/lib/components/pane/code/hierarchy.svelte)
- [src/lib/components/pane/flow/canvas.ts](src/lib/components/pane/flow/canvas.ts)
- [src/lib/components/pane/flow/edge.svelte](src/lib/components/pane/flow/edge.svelte)
- [src/lib/components/pane/flow/edge.ts](src/lib/components/pane/flow/edge.ts)
- [src/lib/components/pane/flow/flow.svelte](src/lib/components/pane/flow/flow.svelte)
- [src/lib/components/pane/flow/graph.ts](src/lib/components/pane/flow/graph.ts)
- [src/lib/components/pane/flow/menu.svelte](src/lib/components/pane/flow/menu.svelte)
- [src/lib/components/pane/flow/nodes/call.svelte](src/lib/components/pane/flow/nodes/call.svelte)
- [src/lib/components/pane/flow/nodes/control_flow.svelte](src/lib/components/pane/flow/nodes/control_flow.svelte)
- [src/lib/components/pane/flow/nodes/hierarchy.svelte](src/lib/components/pane/flow/nodes/hierarchy.svelte)
- [src/lib/components/pane/image/image.svelte](src/lib/components/pane/image/image.svelte)
- [src/lib/components/pane/welcome/welcome.svelte](src/lib/components/pane/welcome/welcome.svelte)
- [src/lib/workspace/analysis/graph.ts](src/lib/workspace/analysis/graph.ts)
- [src/main.css](src/main.css)

</details>



This page details the implementation of graph visualizations within slicer, specifically focusing on Control Flow Graphs (CFG), Call Graphs, and Class Hierarchy Graphs. It covers their computation, layout using ELK, rendering with SvelteFlow, and the custom Svelte components used for nodes and edges.

## Graph Types and Computation

slicer supports three primary types of graphs for visualizing code structure:

*   **Control Flow Graph (CFG)**: Visualizes the flow of execution within a single method.
*   **Call Graph**: Illustrates method calls between different methods and classes.
*   **Hierarchy Graph**: Shows the inheritance and implementation relationships between classes and interfaces.

The computation of these graphs is handled by functions defined in [src/lib/components/pane/flow/graph.ts]().

### Control Flow Graph

The Control Flow Graph (CFG) is generated for a specific method within a class. It visualizes the basic blocks and transitions within the method's bytecode.

The `computeControlFlowGraph` function [src/lib/components/pane/flow/graph.ts:79-184]() takes a `ClassNode`, a `Member` (representing the method), and a boolean `withExcHandlers` to include exception handling edges.

1.  It first retrieves the `CodeAttribute` for the method [src/lib/components/pane/flow/graph.ts:84-85]().
2.  The core graph structure (nodes and edges) is computed using `@katana-project/asm/analysis/graph`'s `computeGraph` function [src/lib/components/pane/flow/graph.ts:90]().
3.  Exception handling edges are then added if `withExcHandlers` is true [src/lib/components/pane/flow/graph.ts:98-105]().
4.  Each graph node is transformed into `ControlFlowNodeData` [src/lib/components/pane/flow/graph.ts:108-120](), which includes formatted instruction lines and calculated dimensions for rendering. Text size calculation uses a canvas element to accurately measure text width [src/lib/components/pane/flow/graph.ts:29-39]().
5.  The graph is then laid out using ELK (Eclipse Layout Kernel) with specific `controlFlowLayoutOptions` [src/lib/components/pane/flow/graph.ts:57-62, src/lib/components/pane/flow/graph.ts:138]().

Sources:
* [src/lib/components/pane/flow/graph.ts]()

### Call Graph

The Call Graph visualizes method invocations. It can be computed for a specific method and shows its callers and callees.

The `createCallGraph` function [src/lib/workspace/analysis/graph.ts:185-214]() is responsible for building the call graph data structure.

1.  It takes a `MemberEntry` (the root method) and a list of `ClassEntry` objects.
2.  It iteratively explores method calls, building a graph of `CGraphNode` and `CGraphEdge` objects.
3.  The `computeCallGraph` function [src/lib/components/pane/flow/graph.ts:190-230]() then takes this `CallGraph` and converts it into SvelteFlow nodes and edges, applying ELK layout with `callLayoutOptions` [src/lib/components/pane/flow/graph.ts:64-70]().

Sources:
* [src/lib/components/pane/flow/graph.ts]()
* [src/lib/workspace/analysis/graph.ts]()

### Hierarchy Graph

The Hierarchy Graph displays the inheritance and implementation relationships between classes and interfaces.

The `createIGraph` function [src/lib/workspace/analysis/graph.ts:95-153]() builds the `InheritanceGraph` data structure:

1.  It iterates through all `ClassEntry` objects [src/lib/workspace/analysis/graph.ts:104]().
2.  For each class, it identifies its superclass and implemented interfaces, creating `IGraphNode` and `IGraphEdge` objects [src/lib/workspace/analysis/graph.ts:107-126]().
3.  It then populates `subClasses` and `implementations` arrays for each node to represent the "down" direction of the hierarchy [src/lib/workspace/analysis/graph.ts:129-149]().
4.  The `inheritanceGraph` Svelte store [src/lib/workspace/analysis/graph.ts:155-156]() is a derived store that automatically updates the graph when the set of loaded classes changes.

The `computeHierarchyGraph` function [src/lib/components/pane/flow/graph.ts:232-272]() converts the `InheritanceGraph` into SvelteFlow nodes and edges, applying ELK layout with `hierarchyLayoutOptions` [src/lib/components/pane/flow/graph.ts:72-75]().

Sources:
* [src/lib/components/pane/flow/graph.ts]()
* [src/lib/workspace/analysis/graph.ts]()

## Graph Layout with ELK

slicer uses ELK (Eclipse Layout Kernel) for automatic graph layout. The `elkjs` library is used, with a web worker for offloading layout computations [src/lib/components/pane/flow/graph.ts:11-12, src/lib/components/pane/flow/graph.ts:77]().

Each graph type has specific layout options to optimize its visual representation:

*   **Control Flow**: `controlFlowLayoutOptions` [src/lib/components/pane/flow/graph.ts:57-62]() uses a `DOWN` direction and `LONGEST_PATH_SOURCE` layering strategy.
*   **Call Graph**: `callLayoutOptions` [src/lib/components/pane/flow/graph.ts:64-70]() uses a `RIGHT` direction and merges edges.
*   **Hierarchy Graph**: `hierarchyLayoutOptions` [src/lib/components/pane/flow/graph.ts:72-75]() uses an `UP` direction.

Common layout options are defined in `commonOptions` [src/lib/components/pane/flow/graph.ts:41-54]() to ensure consistent spacing and routing.

## SvelteFlow Rendering

The graphs are rendered using SvelteFlow, a library for building interactive node-based editors. The main component for rendering graphs is `flow.svelte` [src/lib/components/pane/flow/flow.svelte]().

### Data Flow

The `flow.svelte` component receives `tab`, `handler`, and `classes` as props [src/lib/components/pane/flow/flow.svelte:32]().

1.  It determines the `graphType` based on whether a `member` (method) is selected [src/lib/components/pane/flow/flow.svelte:54]().
2.  The `computeGraph` function [src/lib/components/pane/flow/flow.svelte:58-81]() is an asynchronous function that calls the appropriate graph computation logic (`computeHierarchyGraph`, `computeCallGraph`, or `computeControlFlowGraph`) based on the `graphType`.
3.  The result of `computeGraph` (an array of SvelteFlow `Node`s and `Edge`s) is awaited [src/lib/components/pane/flow/flow.svelte:88]().
4.  These `nodes` and `edges` are then passed to the `<SvelteFlow>` component for rendering [src/lib/components/pane/flow/flow.svelte:91-103]().

### Node and Edge Components

Custom Svelte components are used to render different types of nodes and edges:

*   **Control Flow Node**: `ControlFlowNode` [src/lib/components/pane/flow/nodes/control_flow.svelte]() renders basic blocks with instruction lines. It uses `Handle` components for connecting edges.
*   **Hierarchy Node**: `HierarchyNode` [src/lib/components/pane/flow/nodes/hierarchy.svelte]() displays class names, fields, and methods, with handles for connections.
*   **Call Node**: `CallNode` (not fully shown, but referenced in [src/lib/components/pane/flow/flow.svelte:102]()) would display information about methods in the call graph.
*   **Flow Edge**: `FlowEdge` [src/lib/components/pane/flow/edge.svelte]() is a custom edge component that uses `getSmoothStepPathFromElk` [src/lib/components/pane/flow/edge.ts]() to draw paths based on ELK's layout.

### UI Controls

The `flow.svelte` component includes various UI controls:

*   **Graph Type Selection**: A `<Select>` component allows switching between graph types (Hierarchy, Call, Control Flow) [src/lib/components/pane/flow/flow.svelte:137-146]().
*   **Method Selection**: For Control Flow and Call Graphs, a `<Select>` component allows choosing a specific method within a class [src/lib/components/pane/flow/flow.svelte:137-146]().
*   **Graph-specific Controls**:
    *   For Control Flow, a button toggles the visibility of exception handler edges [src/lib/components/pane/flow/flow.svelte:107-116]().
    *   For Hierarchy, a button toggles the display of subtypes [src/lib/components/pane/flow/flow.svelte:117-126]().
*   **Context Menu**: A `ContextMenu` [src/lib/components/pane/flow/flow.svelte:86-87]() provides options like exporting the graph as SVG, PNG, or JPEG [src/lib/components/pane/flow/menu.svelte:76-93](). The `checkDims` utility [src/lib/components/pane/flow/canvas.ts:7-34]() is used to handle large image exports.

### Styling

The styling for SvelteFlow components is defined in `src/main.css` [src/main.css:99-109](), using CSS variables for theming.

```mermaid
graph TD
    subgraph "slicer UI"
        FlowPane[flow.svelte]
        FlowMenu[menu.svelte]
        ControlFlowNode[nodes/control_flow.svelte]
        HierarchyNode[nodes/hierarchy.svelte]
        CallNode[nodes/call.svelte]
        FlowEdge[edge.svelte]
    end

    subgraph "Graph Computation & Layout"
        GraphTS[graph.ts]
        InheritanceGraphTS[workspace/analysis/graph.ts]
        ELK[ELK Layout Engine]
    end

    subgraph "Data Sources"
        ClassEntry[ClassEntry]
        MemberEntry[MemberEntry]
        ASM[ASM Library]
    end

    FlowPane -- "tab, handler, classes" --> GraphTS
    FlowPane -- "member, graphType, showHandlerEdges, showSubtypes" --> GraphTS: computeGraph()
    GraphTS -- "ClassNode, Member" --> ASM: computeGraph() (CFG)
    GraphTS -- "MemberEntry, ClassEntry[]" --> InheritanceGraphTS: createCallGraph()
    GraphTS -- "ClassNode, InheritanceGraph" --> InheritanceGraphTS: computeHierarchyGraph()

    InheritanceGraphTS -- "InheritanceGraph, CallGraph" --> GraphTS
    GraphTS -- "ElkNode, layoutOptions" --> ELK: layout()
    ELK -- "Layouted Nodes/Edges" --> GraphTS

    GraphTS -- "SvelteFlow Nodes/Edges" --> FlowPane: <SvelteFlow>
    FlowPane -- "nodeTypes" --> ControlFlowNode
    FlowPane -- "nodeTypes" --> HierarchyNode
    FlowPane -- "nodeTypes" --> CallNode
    FlowPane -- "edgeTypes" --> FlowEdge

    FlowPane -- "parentElem, node, member" --> FlowMenu
    FlowMenu -- "exportImage()" --> FlowPane: .svelte-flow__viewport
    FlowMenu -- "html-to-image" --> FlowMenu: toSvg/toPng/toJpeg

    ControlFlowNode -- "ControlFlowNodeData" --> FlowPane
    HierarchyNode -- "HierarchyNodeData" --> FlowPane
    CallNode -- "CallNodeData" --> FlowPane
    FlowEdge -- "ElkExtendedEdge" --> FlowPane

    style FlowPane fill:#f9f,stroke:#333,stroke-width:2px
    style GraphTS fill:#ccf,stroke:#333,stroke-width:2px
    style InheritanceGraphTS fill:#ccf,stroke:#333,stroke-width:2px
    style ELK fill:#cfc,stroke:#333,stroke-width:2px
    style ClassEntry fill:#ffc,stroke:#333,stroke-width:1px
    style MemberEntry fill:#ffc,stroke:#333,stroke-width:1px
    style ASM fill:#ffc,stroke:#333,stroke-width:1px
    style ControlFlowNode fill:#fcf,stroke:#333,stroke-width:1px
    style HierarchyNode fill:#fcf,stroke:#333,stroke-width:1px
    style CallNode fill:#fcf,stroke:#333,stroke-width:1px
    style FlowEdge fill:#fcf,stroke:#333,stroke-width:1px
    style FlowMenu fill:#fcf,stroke:#333,stroke-width:1px
```
Title: Graph Visualization Data Flow

Sources:
* [src/lib/components/pane/flow/flow.svelte]()
* [src/lib/components/pane/flow/graph.ts]()
* [src/lib/components/pane/flow/nodes/control_flow.svelte]()
* [src/lib/components/pane/flow/nodes/hierarchy.svelte]()
* [src/lib/components/pane/flow/edge.svelte]()
* [src/lib/components/pane/flow/edge.ts]()
* [src/lib/components/pane/flow/menu.svelte]()
* [src/lib/components/pane/flow/canvas.ts]()
* [src/lib/workspace/analysis/graph.ts]()
* [src/main.css]()

## Hierarchy Tree View

In addition to the visual graph, a hierarchical tree view of class relationships is available in `src/lib/components/pane/code/hierarchy.svelte` [src/lib/components/pane/code/hierarchy.svelte](). This component provides a collapsible list of superclasses, interfaces, subclasses, and implementations.

1.  It uses the `inheritanceGraph` store [src/lib/workspace/analysis/graph.ts:155-156]() to get the graph data.
2.  The `walk` method of `IGraphNode` [src/lib/workspace/analysis/graph.ts:50-92]() is used to traverse the inheritance tree in a specified direction (`WalkDirection.DOWN` in this case) and collect nodes with their respective levels.
3.  The `VList` component from `virtua/svelte` is used for efficient rendering of potentially large lists.
4.  Nodes can be expanded or collapsed using the `toggleExpanded` function [src/lib/components/pane/code/hierarchy.svelte:51-56]().
5.  Double-clicking a node in the tree view will open the corresponding class entry [src/lib/components/pane/code/hierarchy.svelte:76-81]().

Sources:
* [src/lib/components/pane/code/hierarchy.svelte]()
* [src/lib/workspace/analysis/graph.ts]()

```mermaid
classDiagram
    direction BT
    class "ClassEntry" as ClassEntry {
        +node: ClassNode
    }
    class "MemberEntry" as MemberEntry {
        +member: Member
    }
    class "PaneProps" as PaneProps {
        +tab: Tab
        +handler: EventHandler
        +classes: Map<string, ClassEntry>
    }
    class "flow.svelte" as FlowSvelte {
        +tab: Tab
        +handler: EventHandler
        +classes: Map<string, ClassEntry>
        -graphType: GraphType
        -member: Member | null
        -showHandlerEdges: boolean
        -showSubtypes: boolean
        +computeGraph(): [Node[], Edge[]]
    }
    class "graph.ts" as GraphTS {
        +GraphType: enum
        +ControlFlowNodeData: type
        +computeControlFlowGraph()
        +computeCallGraph()
        +computeHierarchyGraph()
    }
    class "workspace/analysis/graph.ts" as AnalysisGraphTS {
        +IGraphNode: interface
        +IGraphEdge: interface
        +InheritanceGraph: type
        +CallGraph: type
        +createIGraph()
        +createCallGraph()
        +inheritanceGraph: SvelteStore<InheritanceGraph>
    }
    class "ELK" as ELK {
        +layout()
    }
    class "SvelteFlow" as SvelteFlow {
        +nodes: Node[]
        +edges: Edge[]
        +nodeTypes: object
        +edgeTypes: object
    }
    class "ControlFlowNode" as ControlFlowNode {
        +data: ControlFlowNodeData
    }
    class "HierarchyNode" as HierarchyNode {
        +data: HierarchyNodeData
    }
    class "CallNode" as CallNode {
        +data: CallNodeData
    }
    class "FlowEdge" as FlowEdge {
        +data: ElkExtendedEdge
    }
    class "menu.svelte" as MenuSvelte {
        +node: Node | null
        +member: Member | null
        +parentElem: HTMLElement
        +exportImage()
    }
    class "canvas.ts" as CanvasTS {
        +checkDims()
    }
    class "hierarchy.svelte" as HierarchyTreeSvelte {
        +open: boolean
        +name: string | null
        +handler: EventHandler
        -data: IGraphNode | null
        -rows: Array<{node: IGraphNode, level: number}>
        +toggleExpanded()
    }

    PaneProps --> FlowSvelte
    FlowSvelte --> GraphTS: calls compute*Graph
    FlowSvelte --> AnalysisGraphTS: uses inheritanceGraph store
    GraphTS --> ELK: for layout
    GraphTS --> AnalysisGraphTS: for graph data structures
    FlowSvelte --> SvelteFlow: renders
    SvelteFlow --> ControlFlowNode
    SvelteFlow --> HierarchyNode
    SvelteFlow --> CallNode
    SvelteFlow --> FlowEdge
    FlowSvelte --> MenuSvelte
    MenuSvelte --> CanvasTS
    ClassEntry --> AnalysisGraphTS
    MemberEntry --> AnalysisGraphTS

    HierarchyTreeSvelte --> AnalysisGraphTS: uses inheritanceGraph store and IGraphNode.walk()
```
Title: Code Entity Relationship Diagram for Graph Components

Sources:
* [src/lib/components/pane/flow/flow.svelte]()
* [src/lib/components/pane/flow/graph.ts]()
* [src/lib/workspace/analysis/graph.ts]()
* [src/lib/components/pane/flow/nodes/control_flow.svelte]()
* [src/lib/components/pane/flow/nodes/hierarchy.svelte]()
* [src/lib/components/pane/flow/edge.svelte]()
* [src/lib/components/pane/flow/menu.svelte]()
* [src/lib/components/pane/flow/canvas.ts]()
* [src/lib/components/pane/code/hierarchy.svelte]()

---

# Page: Mappings (Deobfuscation)

# Mappings (Deobfuscation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/dialog/export_mappings.svelte](src/lib/components/dialog/export_mappings.svelte)
- [src/lib/reader/mappings/csrg.ts](src/lib/reader/mappings/csrg.ts)
- [src/lib/reader/mappings/index.ts](src/lib/reader/mappings/index.ts)
- [src/lib/reader/mappings/proguard.ts](src/lib/reader/mappings/proguard.ts)
- [src/lib/reader/mappings/srg.ts](src/lib/reader/mappings/srg.ts)
- [src/lib/reader/mappings/tiny_v1.ts](src/lib/reader/mappings/tiny_v1.ts)
- [src/lib/reader/mappings/tiny_v2.ts](src/lib/reader/mappings/tiny_v2.ts)
- [src/lib/reader/mappings/tsrg.ts](src/lib/reader/mappings/tsrg.ts)
- [src/lib/workspace/analysis/mapping/data.ts](src/lib/workspace/analysis/mapping/data.ts)
- [src/lib/workspace/analysis/mapping/index.ts](src/lib/workspace/analysis/mapping/index.ts)
- [src/lib/writer/mappings/csrg.ts](src/lib/writer/mappings/csrg.ts)
- [src/lib/writer/mappings/proguard.ts](src/lib/writer/mappings/proguard.ts)
- [src/lib/writer/mappings/srg.ts](src/lib/writer/mappings/srg.ts)
- [src/lib/writer/mappings/tiny.ts](src/lib/writer/mappings/tiny.ts)
- [src/lib/writer/mappings/tiny_v1.ts](src/lib/writer/mappings/tiny_v1.ts)
- [src/lib/writer/mappings/tiny_v2.ts](src/lib/writer/mappings/tiny_v2.ts)
- [src/lib/writer/mappings/tsrg.ts](src/lib/writer/mappings/tsrg.ts)

</details>



This page details the mapping (deobfuscation) functionality within Slicer. It covers the supported mapping formats, how they are read and written, the internal data structures used to store mappings, and the user interface flows for loading and exporting mapping files.

## Mapping Formats and Readers/Writers

Slicer supports several common Java mapping formats for deobfuscation. The `MappingType` enum [src/lib/reader/mappings/index.ts:9-16]() defines the supported types:

*   `TINY_V1`
*   `TINY_V2`
*   `PROGUARD`
*   `SRG`
*   `CSRG`
*   `TSRG`

### Mapping Detection

The `detect` function [src/lib/reader/mappings/index.ts:18-39]() in `src/lib/reader/mappings/index.ts` attempts to automatically determine the mapping file type based on its content. This detection logic examines the first few lines and specific patterns within the file:

*   **Tiny v2**: Starts with `tiny\t2\t` and contains tab indents.
*   **TSRG**: Contains tab indents but does not start with `tiny\t2\t`.
*   **Tiny v1**: Starts with `v1\t`.
*   **ProGuard**: Contains `->` and `:` characters.
*   **SRG**: Contains lines starting with `PK:`, `CL:`, `FD:`, or `MD:`.
*   **CSRG**: Default if none of the above match.

### Readers

Each mapping format has a dedicated reader function located in `src/lib/reader/mappings/`. The main `read` function [src/lib/reader/mappings/index.ts:56-71]() dispatches to the appropriate reader based on the detected `MappingType`.

#### Tiny v1

*   **Reader**: `readTinyV1` [src/lib/reader/mappings/tiny_v1.ts:60-80]()
*   **Namespace Reading**: `readTinyV1Namespaces` [src/lib/reader/mappings/tiny_v1.ts:5-13]() extracts namespaces from the header.
*   **Implementation Details**: Parses lines starting with `CLASS`, `FIELD`, and `METHOD`. Supports specifying source and destination namespaces for multi-namespace files.

#### Tiny v2

*   **Reader**: `readTinyV2` [src/lib/reader/mappings/tiny_v2.ts:120-140]()
*   **Namespace Reading**: `readTinyV2Namespaces` [src/lib/reader/mappings/tiny_v2.ts:24-34]() extracts namespaces from the header.
*   **Implementation Details**: Handles `tiny 2` header, properties like `escaped-names`, and hierarchical structure using tab indentation for classes (`c`), fields (`f`), and methods (`m`). Supports specifying source and destination namespaces. The `unescape` function [src/lib/reader/mappings/tiny_v2.ts:5-22]() handles escaped characters.

#### ProGuard

*   **Reader**: `readProguard` [src/lib/reader/mappings/proguard.ts:10-30]()
*   **Implementation Details**: Parses lines defining class mappings (`original -> obfuscated:`) and member mappings (`type member -> originalMember`).

#### SRG

*   **Reader**: `readSrg` [src/lib/reader/mappings/srg.ts:19-77]()
*   **Implementation Details**: Parses `CL:`, `FD:`, and `MD:` entries for classes, fields, and methods respectively. The `splitRef` function [src/lib/reader/mappings/srg.ts:7-17]() helps parse member references.

#### CSRG

*   **Reader**: `readCsrg` [src/lib/reader/mappings/csrg.ts:1-20]()
*   **Implementation Details**: A simpler format where each line represents a class, field, or method mapping.

#### TSRG

*   **Reader**: `readTsrg` [src/lib/reader/mappings/tsrg.ts:88-112]()
*   **Namespace Reading**: `readTsrgNamespaces` [src/lib/reader/mappings/tsrg.ts:8-16]() extracts namespaces from the `tsrg2` header.
*   **Implementation Details**: Supports both TSRG v1 (no header) and TSRG v2 (with `tsrg2` header). Uses tab indentation to distinguish classes from members. Supports specifying source and destination namespaces.

Sources:
*   [src/lib/reader/mappings/index.ts]()
*   [src/lib/reader/mappings/tiny_v1.ts]()
*   [src/lib/reader/mappings/tiny_v2.ts]()
*   [src/lib/reader/mappings/proguard.ts]()
*   [src/lib/reader/mappings/srg.ts]()
*   [src/lib/reader/mappings/csrg.ts]()
*   [src/lib/reader/mappings/tsrg.ts]()

### Writers

Slicer also provides functionality to export mappings into various formats. These writers are located in `src/lib/writer/mappings/`.

#### Tiny v1

*   **Writer**: `write` [src/lib/writer/mappings/tiny_v1.ts:4-23]()
*   **Implementation Details**: Outputs `v1\tsrc\tdst` header, followed by `CLASS`, `FIELD`, and `METHOD` entries. Uses `escape` [src/lib/writer/mappings/tiny.ts:1-18]() for special characters.

#### Tiny v2

*   **Writer**: `write` [src/lib/writer/mappings/tiny_v2.ts:4-21]()
*   **Implementation Details**: Outputs `tiny\t2\t0\tsrc\tdst` header and `escaped-names` property, followed by `c`, `f`, and `m` entries with tab indentation. Uses `escape` [src/lib/writer/mappings/tiny.ts:1-18]() for special characters.

#### ProGuard

*   **Writer**: `write` [src/lib/writer/mappings/proguard.ts:8-34]()
*   **Implementation Details**: Outputs class mappings as `obfuscated.Class -> original.Class:` and member mappings with their types and names. Uses `remapType` [src/lib/workspace/analysis/mapping/data.ts:138-161]() to ensure types are correctly remapped.

#### SRG

*   **Writer**: `write` [src/lib/writer/mappings/srg.ts:4-24]()
*   **Implementation Details**: Outputs `CL:`, `FD:`, and `MD:` entries. Uses `remapType` [src/lib/workspace/analysis/mapping/data.ts:138-161]() for method descriptors.

#### CSRG

*   **Writer**: `write` [src/lib/writer/mappings/csrg.ts:4-19]()
*   **Implementation Details**: Outputs simple space-separated mappings.

#### TSRG

*   **Writer**: `write` [src/lib/writer/mappings/tsrg.ts:3-19]()
*   **Implementation Details**: Outputs class mappings on one line, followed by tab-indented field and method mappings.

Sources:
*   [src/lib/writer/mappings/tiny_v1.ts]()
*   [src/lib/writer/mappings/tiny_v2.ts]()
*   [src/lib/writer/mappings/proguard.ts]()
*   [src/lib/writer/mappings/srg.ts]()
*   [src/lib/writer/mappings/csrg.ts]()
*   [src/lib/writer/mappings/tsrg.ts]()
*   [src/lib/writer/mappings/tiny.ts]()

## Mapping Store and Data Structures

Mappings are stored in a hierarchical data structure defined in `src/lib/workspace/analysis/mapping/data.ts`.

### Core Interfaces

*   `MappedElement` [src/lib/workspace/analysis/mapping/data.ts:97-100](): Base interface for any mapped item, containing `src` (source name) and optional `dst` (destination name).
*   `MappedMember` [src/lib/workspace/analysis/mapping/data.ts:102-104](): Extends `MappedElement` for fields and methods, adding `srcDesc` (source descriptor).
*   `MappedClass` [src/lib/workspace/analysis/mapping/data.ts:113-116](): Represents a mapped class, extending `MappedElement` and containing collections for its `fields` and `methods`.
*   `MappingSet` [src/lib/workspace/analysis/mapping/data.ts:134](): The top-level collection holding all `MappedClass` objects. It implements `MappingCollection<MappedClass>`.

### Collections

The `MappingCollection` interface [src/lib/workspace/analysis/mapping/data.ts:10-14]() provides methods for getting, getting-or-null, and merging mapped elements.
There are specialized implementations:

*   `elementCollection` [src/lib/workspace/analysis/mapping/data.ts:36-57](): Used for `MappingSet` and `MappedClass` to manage elements by their source name.
*   `memberCollection` [src/lib/workspace/analysis/mapping/data.ts:60-95](): Used for `MappedClass.fields` and `MappedClass.methods` to manage members by a combined key of `src:srcDesc`.

### Type Remapping

The `remapType` function [src/lib/workspace/analysis/mapping/data.ts:138-161]() is crucial for updating Java type descriptors (e.g., method signatures, field types) based on the loaded mappings. It recursively renames object types within method signatures and array types.

### Merging Mappings

The `mergeAssociated` function [src/lib/workspace/analysis/mapping/data.ts:164-199]() handles the complex scenario of merging two mapping sets (e.g., `zeroToSrc` and `zeroToDst`) to produce a `srcToDst` mapping. This is particularly useful for multi-namespace mapping formats like Tiny v2 and TSRG.

Sources:
*   [src/lib/workspace/analysis/mapping/data.ts]()

## Mapping Data Flow

The following diagram illustrates the data flow when loading and exporting mappings.

```mermaid
graph TD
    subgraph "Load Mappings"
        A["User Action: Load Mappings"] --> B{{"EventHandler.loadMappings()"}}
        B --> C["File System Access (Browser API)"]
        C --> D["Mapping File Content (string)"]
        D --> E{{"reader/mappings/index.ts::detect()"}}
        E --> F{{"reader/mappings/index.ts::read()"}}
        F --> G["Specific Reader (e.g., readTinyV2)"]
        G --> H["MappingSet (in-memory)"]
        H --> I{{"analysis/mapping/index.ts::applyMappingSet()"}}
        I --> J["Workspace State Update"]
    end

    subgraph "Export Mappings"
        K["User Action: Export Mappings"] --> L{{"EventHandler.exportMappings()"}}
        L --> M["MappingSet (from Workspace State)"]
        M --> N{{"writer/mappings/index.ts::write()"}}
        N --> O["Specific Writer (e.g., writeTinyV2)"]
        O --> P["Mapping File Content (string)"]
        P --> Q["File System Access (Browser API)"]
        Q --> R["Download Mapping File"]
    end
```
**Diagram: Mapping Load and Export Data Flow**

Sources:
*   [src/lib/reader/mappings/index.ts]()
*   [src/lib/writer/mappings/index.ts]()
*   [src/lib/workspace/analysis/mapping/index.ts]()

## Load/Export Flows and Dialogs

### Loading Mappings

When a user initiates a mapping load operation, the following sequence occurs:

1.  **User Interaction**: The user selects "Load Mappings" from the UI.
2.  **File Selection**: A file dialog prompts the user to select a mapping file.
3.  **Content Reading**: The selected file's content is read as a string.
4.  **Type Detection**: The `detect` function [src/lib/reader/mappings/index.ts:18-39]() determines the mapping format.
5.  **Namespace Selection (if applicable)**: For multi-namespace formats (Tiny v1/v2, TSRG), a dialog may appear to allow the user to select source and destination namespaces. This is handled by `namespaces` function [src/lib/reader/mappings/index.ts:42-54]().
6.  **Parsing**: The appropriate reader function (e.g., `readTinyV2` [src/lib/reader/mappings/tiny_v2.ts:120-140]()) parses the file content into a `MappingSet` object.
7.  **Application**: The `MappingSet` is then applied to the workspace, updating the internal representation of classes and members.

### Exporting Mappings

The export process is as follows:

1.  **User Interaction**: The user selects "Export Mappings" from the UI.
2.  **Export Mappings Dialog**: The `ExportMappingsDialog` component [src/lib/components/dialog/export_mappings.svelte]() is displayed. This dialog allows the user to:
    *   Select the desired output format (e.g., Tiny v2, ProGuard).
    *   Specify source and destination namespaces if the format supports it.
3.  **MappingSet Retrieval**: The current `MappingSet` from the workspace's analysis state is retrieved.
4.  **Writing**: The appropriate writer function (e.g., `writeTinyV2` [src/lib/writer/mappings/tiny_v2.ts:4-21]()) converts the `MappingSet` into a string representation of the chosen format.
5.  **File Download**: The generated string content is then offered to the user as a downloadable file.

```mermaid
graph TD
    A["User Clicks 'Export Mappings'"] --> B["ExportMappingsDialog.svelte"]
    B -- "Select Format, Namespaces" --> C{{"EventHandler.exportMappings()"}}
    C --> D["Get current MappingSet from Workspace"]
    D --> E{{"writer/mappings/index.ts::write(format, mappingSet)"}}
    E --> F["Specific Writer (e.g., writeTinyV2)"]
    F --> G["Formatted Mapping String"]
    G --> H["Browser Download API"]
    H --> I["Mapping File Downloaded"]
```
**Diagram: Export Mappings Flow**

Sources:
*   [src/lib/reader/mappings/index.ts]()
*   [src/lib/writer/mappings/index.ts]()
*   [src/lib/components/dialog/export_mappings.svelte]()

---

# Page: Disassemblers & Code Viewing

# Disassemblers & Code Viewing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/pane/code/code.svelte](src/lib/components/pane/code/code.svelte)
- [src/lib/components/pane/code/index.ts](src/lib/components/pane/code/index.ts)
- [src/lib/disasm/index.ts](src/lib/disasm/index.ts)

</details>



This page provides a high-level overview of how Slicer handles disassemblers and displays code. At its core, Slicer abstracts various disassembler backends, allowing users to view the interpreted contents of entries in a flexible and interactive code pane. This system is responsible for detecting the appropriate interpretation for an entry, selecting a disassembler, and rendering the output in a feature-rich editor.

For detailed information on specific components, please refer to the child pages:
- [Disassembler Registry & Workers](#4.1) — Covers the `Disassembler` interface, its registry, and the built-in backends like JASM, CFR, Procyon, Vineflower, and Slicer's own disassembler, along with their WebAssembly workers.
- [Code Pane & Interpretations](#4.2) — Explains how Slicer detects and handles different interpretations (text, hex, class, binary-xml), language detection, the read pipeline, cancellable tasks, and the code pane's menu.
- [Editor Integration (CodeMirror)](#4.3) — Details the CodeMirror editor component, themes, in-editor search, language parsers (Java, JASM, Kotlin, TOML, Log, Hex), type resolution, tooltips, and usage highlighting.

## Disassembler Abstraction

Slicer employs a `Disassembler` interface [src/lib/disasm/index.ts:11-22]() to provide a unified way to interact with different bytecode analysis tools. This abstraction allows the application to seamlessly switch between various disassembler backends, each potentially offering different levels of detail, output formats, or performance characteristics. The `Disassembler` interface defines methods for disassembling entire classes (`class`) and, optionally, individual methods (`method`). Each disassembler also specifies its `id`, `name`, `version`, and supported `language`.

The system maintains a registry of all available disassemblers, which can be extended or modified. When a user selects an entry, Slicer determines the most suitable disassembler based on the entry's type and user preferences. The output from the chosen disassembler is then presented in the code pane.

For details, see [Disassembler Registry & Workers](#4.1).

Sources:
- [src/lib/disasm/index.ts:11-22]()
- [src/lib/disasm/index.ts:24-31]()

## Code Pane and Interpretation

The code pane (`CodeEditor` [src/lib/components/pane/code/code.svelte:5]()) is the primary component for displaying the interpreted content of an `Entry`. It dynamically adapts its display based on the `Interpretation` type detected for the given `Entry`. Slicer supports several interpretation types, including `TEXT`, `HEX`, `CLASS`, and `BINARY_XML` [src/lib/components/pane/code/index.ts:8-13]().

The process involves:
1.  **Interpretation Detection**: The `detectInterpretation` function [src/lib/components/pane/code/index.ts:34]() determines the best way to display an `Entry` based on its type and extension. For example, `.class` files are interpreted as `CLASS`, while `.jar` files might be interpreted as `HEX`.
2.  **Language Detection**: Once the interpretation is known, `detectLanguage` [src/lib/components/pane/code/index.ts:55]() identifies the appropriate programming language for syntax highlighting and other editor features.
3.  **Content Reading**: The `read` function [src/lib/components/pane/code/index.ts:68]() orchestrates the actual content retrieval. This might involve calling a disassembler for `CLASS` entries, a hex reader for `HEX` entries, or a binary XML parser for `BINARY_XML` entries. All read operations are `Cancellable` [src/lib/utils:4]() tasks, allowing for responsive UI even during long-running operations.

The code pane also provides a context menu (`CodeMenu` [src/lib/components/pane/code/code.svelte:140]()) with various actions relevant to the displayed code, such as changing disassemblers or adjusting display settings.

For details, see [Code Pane & Interpretations](#4.2).

Sources:
- [src/lib/components/pane/code/code.svelte:5]()
- [src/lib/components/pane/code/code.svelte:140]()
- [src/lib/components/pane/code/index.ts:8-13]()
- [src/lib/components/pane/code/index.ts:34]()
- [src/lib/components/pane/code/index.ts:55]()
- [src/lib/components/pane/code/index.ts:68]()
- [src/lib/utils:4]()

### Code Pane Workflow
```mermaid
graph TD
    A[User selects Entry] --> B{Entry Type?};
    B -- CLASS/MEMBER --> C[detectInterpretation(Entry) = CLASS];
    B -- BINARY_XML --> D[detectInterpretation(Entry) = BINARY_XML];
    B -- Other --> E[detectInterpretation(Entry) = TEXT/HEX];

    C --> F[Select Disassembler (e.g., jasm, vf)];
    F --> G[disassemble(Entry, Disassembler)];
    G --> H[detectLanguage(Entry, Disassembler, CLASS) -> Language];

    D --> I[workers.instance().axml(Entry.data.bytes())];
    I --> J[detectLanguage(Entry, Disassembler, BINARY_XML) -> "xml"];

    E --> K[read(Entry.data.bytes()) or workers.instance().hex(Entry.data.bytes())];
    K --> L[detectLanguage(Entry, Disassembler, TEXT/HEX) -> Language];

    H & J & L --> M[CodeEditor displays content];
    M --> N[CodeMirror Editor Integration];

    subgraph "src/lib/components/pane/code/index.ts"
        C; D; E; H; J; L; K;
    end

    subgraph "src/lib/disasm/index.ts"
        G;
    end

    subgraph "src/lib/components/pane/code/code.svelte"
        F; M; N;
    end

    subgraph "src/lib/reader/index.ts"
        I; K;
    end
```
Sources:
- [src/lib/components/pane/code/code.svelte:61-63]()
- [src/lib/components/pane/code/index.ts:34-42]()
- [src/lib/components/pane/code/index.ts:55-66]()
- [src/lib/components/pane/code/index.ts:68-93]()
- [src/lib/disasm/index.ts:129-140]()
- [src/lib/disasm/index.ts:142-160]()

## Editor Integration (CodeMirror)

The actual rendering and interaction with the code are handled by a CodeMirror-based editor component (`CodeEditor` [src/lib/components/editor/editor.svelte]()). This component provides a rich editing experience, even for read-only views. It supports:
-   **Syntax Highlighting**: Based on the detected language, CodeMirror applies appropriate syntax highlighting.
-   **Theming**: The editor respects the application's theming.
-   **In-editor Search**: Users can search within the displayed code.
-   **Language Parsers**: Slicer integrates various language parsers for Java, JASM, Kotlin, TOML, Log, and Hex, enabling advanced features like type resolution.
-   **Type Resolution and Tooltips**: For Java and JASM code, the editor can resolve type references and display tooltips with additional information about classes and members. This is facilitated by `createTypeReferenceResolver` [src/lib/components/pane/code/code.svelte:104]() and `typeResolver` [src/lib/components/pane/code/code.svelte:112]().
-   **Usages**: The editor can highlight usages of selected symbols.

The editor's behavior, such as text size and word wrap, can be configured via application state stores like `editorTextSize` and `editorWrap` [src/lib/state:13-16]().

For details, see [Editor Integration (CodeMirror)](#4.3).

Sources:
- [src/lib/components/editor/editor.svelte]()
- [src/lib/components/pane/code/code.svelte:104]()
- [src/lib/components/pane/code/code.svelte:112]()
- [src/lib/state:13-16]()

### CodeMirror Extension for Type Resolution
```mermaid
graph TD
    A[CodeEditor Component] --> B{CodeMirror View};
    B --> C[Language Parser (e.g., Java)];
    C --> D[Syntax Tree (from @codemirror/language)];
    D --> E[parseUnit(tree, doc) from @katana-project/laser];
    E --> F[Unit (AST representation)];
    F --> G[createTypeReferenceResolver(Unit, classRefs) from @katana-project/laser];
    G --> H[TypeReferenceResolver];
    H --> I[typeResolver(Resolver, handler, classes) from ./resolver];
    I --> J[CodeMirror Extension (Compartment)];
    J --> B;
    B --> K[Tooltip Component (./tooltip.svelte)];
    K --> H;

    subgraph "src/lib/components/pane/code/code.svelte"
        A; B; E; G; I; K;
    end

    subgraph "src/lib/components/editor/editor.svelte"
        A;
    end

    subgraph "CodeMirror Libraries"
        C; D; J;
    end

    subgraph "@katana-project/laser"
        E; G;
    end

    subgraph "src/lib/components/pane/code/resolver.ts"
        I;
    end
```
Sources:
- [src/lib/components/pane/code/code.svelte:86-104]()
- [src/lib/components/pane/code/code.svelte:106-114]()
- [src/lib/components/pane/code/code.svelte:137-138]()
- [src/lib/components/pane/code/code.svelte:149-151]()
- [src/lib/components/pane/code/resolver.ts]()
- [src/lib/components/pane/code/tooltip.svelte]()

---

# Page: Disassembler Registry & Workers

# Disassembler Registry & Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/pane/code/code.svelte](src/lib/components/pane/code/code.svelte)
- [src/lib/components/pane/code/index.ts](src/lib/components/pane/code/index.ts)
- [src/lib/disasm/builtin.ts](src/lib/disasm/builtin.ts)
- [src/lib/disasm/index.ts](src/lib/disasm/index.ts)
- [src/lib/disasm/worker/cfr.ts](src/lib/disasm/worker/cfr.ts)
- [src/lib/disasm/worker/index.ts](src/lib/disasm/worker/index.ts)
- [src/lib/disasm/worker/jasm.ts](src/lib/disasm/worker/jasm.ts)
- [src/lib/disasm/worker/procyon.ts](src/lib/disasm/worker/procyon.ts)
- [src/lib/disasm/worker/slicer.ts](src/lib/disasm/worker/slicer.ts)
- [src/lib/disasm/worker/vf.ts](src/lib/disasm/worker/vf.ts)

</details>



This page details the disassembler interface, its registry, and the built-in disassembler backends. It covers how disassemblers are integrated into the Slicer application, including their WASM worker implementations for offloading heavy computational tasks.

## Disassembler Interface

The core of the disassembler system is the `Disassembler` interface, defined in [src/lib/disasm/index.ts:11-22](). This interface specifies the contract that all disassemblers must adhere to.

```typescript
export interface Disassembler {
    id: string;
    name?: string;
    version?: string;
    concurrency?: number;
    options: DisassemblerOptions;

    language(entry?: ClassEntry): Language;

    class: (entry: ClassEntry) => Cancellable<string>;
    method?: (entry: ClassEntry, method: Member) => Cancellable<string>;
}
```

Key properties and methods of the `Disassembler` interface:
*   `id`: A unique identifier for the disassembler.
*   `name`: A human-readable name for the disassembler.
*   `version`: The version of the disassembler.
*   `concurrency`: The number of concurrent tasks the disassembler can handle.
*   `options`: An object containing disassembler-specific configuration options [src/lib/disasm/index.ts:10]().
*   `language(entry?: ClassEntry)`: A method that returns the programming language of the disassembled output for a given `ClassEntry` [src/lib/disasm/index.ts:18]().
*   `class(entry: ClassEntry)`: A method that disassembles an entire class and returns the output as a `Cancellable<string>` [src/lib/disasm/index.ts:20]().
*   `method?(entry: ClassEntry, method: Member)`: An optional method for disassembling a specific method within a class [src/lib/disasm/index.ts:21]().

Sources:
* [src/lib/disasm/index.ts:11-22]()

## Disassembler Registry

All available disassemblers are stored in a Svelte writable store named `all` [src/lib/disasm/index.ts:24](). This store is a `Map` where keys are disassembler IDs and values are `Disassembler` objects.

```typescript
export const all = writable<Map<string, Disassembler>>(
    new Map([
        [slicer.id, slicer],
        [jasm.id, jasm],
        [cfr.id, cfr],
        [vf.id, vf],
        [procyon.id, procyon],
    ])
);
```

The registry provides functions to manage disassemblers:
*   `find(id: string)`: Retrieves a disassembler by its ID [src/lib/disasm/index.ts:34-36]().
*   `add(disasm: Disassembler)`: Adds a new disassembler to the registry [src/lib/disasm/index.ts:38-43]().
*   `remove(id: string)`: Removes a disassembler from the registry by its ID [src/lib/disasm/index.ts:45-50]().

### Disassembly Caching

To improve performance, Slicer implements a disassembly cache. This cache stores the disassembled output for classes and methods, keyed by disassembler ID, entry name, and a hash of the entry's bytecode [src/lib/disasm/index.ts:89-99](). The cache has a maximum entry limit (`MAX_ENTRIES = 100`) and uses a least recently accessed (LRA) eviction policy [src/lib/disasm/index.ts:69-85]().

The `disassemble` and `disassembleMethod` functions utilize this cache [src/lib/disasm/index.ts:129-160]().

Sources:
* [src/lib/disasm/index.ts:24]()
* [src/lib/disasm/index.ts:34-36]()
* [src/lib/disasm/index.ts:38-43]()
* [src/lib/disasm/index.ts:45-50]()
* [src/lib/disasm/index.ts:69-85]()
* [src/lib/disasm/index.ts:89-99]()
* [src/lib/disasm/index.ts:129-160]()

## Built-in Disassembler Backends

Slicer includes several built-in disassembler backends, each implemented as a WebAssembly (WASM) worker for isolation and performance. These workers are created using `createFromWorker` [src/lib/disasm/worker/index.ts:19-72](), which wraps the worker logic and integrates it with the `Disassembler` interface.

### Disassembler Worker Architecture

The `createFromWorker` function [src/lib/disasm/worker/index.ts:19-72]() is a factory that takes a partial `Disassembler` object and a worker function, returning a fully functional `Disassembler`. It sets up a worker pool using `createDefaultWorkerPool` [src/lib/disasm/worker/index.ts:25]() and handles the communication with the WASM worker via Comlink.

Each worker implements the `DisassemblyWorker` interface [src/lib/disasm/worker/index.ts:8-17](), which defines `class` and `method` functions that perform the actual disassembly within the worker thread.

```typescript
export interface DisassemblyWorker {
    class(name: string, resources: string[], source: EntrySource, options?: DisassemblerOptions): Promise<string>;
    method(
        name: string,
        signature: string,
        resources: string[],
        source: EntrySource,
        options?: DisassemblerOptions
    ): Promise<string>;
}
```

The `createFromWorker` function also manages disassembler-specific options, storing them in the `toolsDisasmOptions` Svelte store [src/lib/disasm/worker/index.ts:30-37]().

#### Disassembler Worker Flow

```mermaid
graph TD
    A[Code Pane] --> B{Disassemble Class/Method};
    B --> C{Disassembler Registry};
    C --> D[Selected Disassembler];
    D -- "Calls .class() or .method()" --> E[createFromWorker];
    E -- "Gets worker from pool" --> F[DisassemblyWorker Pool];
    F --> G[WASM Worker Instance];
    G -- "Comlink proxy" --> H[DisassemblyWorker Interface];
    H -- "Calls .class() or .method()" --> I[WASM Disassembler Logic];
    I -- "Returns disassembled string" --> H;
    H --> G;
    G --> F;
    F --> E;
    E -- "Returns Cancellable<string>" --> D;
    D --> B;
    B --> J[Code Editor];
```
**Disassembler Worker Flow**

Sources:
* [src/lib/disasm/worker/index.ts:8-17]()
* [src/lib/disasm/worker/index.ts:19-72]()
* [src/lib/disasm/worker/index.ts:25]()
* [src/lib/disasm/worker/index.ts:30-37]()

### JASM

*   **ID**: `jasm`
*   **Name**: JASM
*   **Version**: 2.8.0
*   **Language**: `jasm` (Java Assembly)
*   **Worker**: `JASMWorker` [src/lib/disasm/builtin.ts:28-33]()
*   **Implementation**: Uses `@run-slicer/jasm` for bytecode disassembly [src/lib/disasm/worker/jasm.ts:1](). Supports both class and method disassembly [src/lib/disasm/worker/jasm.ts:12-38]().

Sources:
* [src/lib/disasm/builtin.ts:28-33]()
* [src/lib/disasm/worker/jasm.ts:1]()
* [src/lib/disasm/worker/jasm.ts:12-38]()

### CFR

*   **ID**: `cfr`
*   **Name**: CFR
*   **Version**: 0.152
*   **Language**: `java`
*   **Worker**: `CFRWorker` [src/lib/disasm/builtin.ts:13-21]()
*   **Implementation**: Uses `@run-slicer/cfr` for decompilation [src/lib/disasm/worker/cfr.ts:1](). Supports both class and method decompilation [src/lib/disasm/worker/cfr.ts:15-34](). It also includes logic to remove the CFR header from the output [src/lib/disasm/worker/cfr.ts:7-11]().

Sources:
* [src/lib/disasm/builtin.ts:13-21]()
* [src/lib/disasm/worker/cfr.ts:1]()
* [src/lib/disasm/worker/cfr.ts:7-11]()
* [src/lib/disasm/worker/cfr.ts:15-34]()

### Procyon

*   **ID**: `procyon`
*   **Name**: Procyon
*   **Version**: 0.6.0
*   **Language**: `java`
*   **Worker**: `ProcyonWorker` [src/lib/disasm/builtin.ts:58-68]()
*   **Implementation**: Uses `@run-slicer/procyon` for decompilation [src/lib/disasm/worker/procyon.ts:1](). Only supports class decompilation; single-method disassembly is not supported [src/lib/disasm/worker/procyon.ts:8-18](). Procyon is configured not to use JDK classes by default due to its behavior [src/lib/disasm/builtin.ts:67]().

Sources:
* [src/lib/disasm/builtin.ts:58-68]()
* [src/lib/disasm/builtin.ts:67]()
* [src/lib/disasm/worker/procyon.ts:1]()
* [src/lib/disasm/worker/procyon.ts:8-18]()

### Vineflower (VF)

*   **ID**: `vf`
*   **Name**: Vineflower
*   **Version**: 1.12.0
*   **Language**: `java` or `kotlin` (detects Kotlin metadata)
*   **Worker**: `VFWorker` [src/lib/disasm/builtin.ts:35-56]()
*   **Implementation**: Uses `@run-slicer/vf` for decompilation [src/lib/disasm/worker/vf.ts:1](). Supports both class and method decompilation [src/lib/disasm/worker/vf.ts:8-27](). It intelligently detects if a class is Kotlin by checking for the `Lkotlin/Metadata;` annotation in the constant pool [src/lib/disasm/builtin.ts:47-50]() and adjusts the reported language accordingly.

Sources:
* [src/lib/disasm/builtin.ts:35-56]()
* [src/lib/disasm/builtin.ts:47-50]()
* [src/lib/disasm/worker/vf.ts:1]()
* [src/lib/disasm/worker/vf.ts:8-27]()

### Slicer (Internal)

*   **ID**: `slicer`
*   **Name**: slicer
*   **Language**: `java`
*   **Worker**: `SlicerWorker` [src/lib/disasm/builtin.ts:70-78]()
*   **Implementation**: This is Slicer's own internal disassembler, using `@katana-project/asm` for bytecode parsing and disassembly [src/lib/disasm/worker/slicer.ts:2-3](). It supports both class and method disassembly [src/lib/disasm/worker/slicer.ts:15-47]().

Sources:
* [src/lib/disasm/builtin.ts:70-78]()
* [src/lib/disasm/worker/slicer.ts:2-3]()
* [src/lib/disasm/worker/slicer.ts:15-47]()

## Disassembler Integration in Code Pane

The `code.svelte` component [src/lib/components/pane/code/code.svelte:1]() is responsible for rendering disassembled code. It dynamically selects and uses disassemblers based on user preferences and entry type.

```mermaid
graph TD
    A[Code Pane Component] --> B{Entry Type};
    B -- "CLASS or MEMBER" --> C[Detect Interpretation];
    C --> D{Interpretation.CLASS};
    D --> E[Select Disassembler];
    E -- "User Preference (toolsDisasm)" --> F[Disassembler Registry];
    F --> G[Selected Disassembler (e.g., JASM, CFR)];
    G -- "Calls .class() or .method()" --> H[Disassemble Function];
    H -- "Returns Cancellable<string>" --> I[Read Promise];
    I --> J[Code Editor];
    J -- "Displays Disassembled Code" --> A;

    subgraph "Disassembler Selection"
        E --> E1[usableDisasms];
        E1 -- "Filter by EntryType" --> E2[disasmId (from $toolsDisasm)];
        E2 --> G;
    end

    subgraph "Language Detection"
        G -- "Calls .language()" --> L[detectLanguage];
        L --> J;
    end
```
**Code Pane Disassembler Integration**

When an `Entry` of type `CLASS` or `MEMBER` is loaded, the `code.svelte` component:
1.  **Detects Interpretation**: It determines that the entry should be interpreted as `Interpretation.CLASS` [src/lib/components/pane/code/index.ts:35-37]().
2.  **Selects Disassembler**: It uses the `disasmId` (from the `$toolsDisasm` store) to find the currently selected disassembler from the `usableDisasms` list [src/lib/components/pane/code/code.svelte:60-62](). `usableDisasms` is filtered to only show disassemblers that support method disassembly if the entry is a `MEMBER` [src/lib/components/pane/code/code.svelte:46]().
3.  **Detects Language**: The `detectLanguage` function [src/lib/components/pane/code/index.ts:55-58]() calls the selected disassembler's `language()` method to determine the syntax highlighting language for the editor.
4.  **Reads Disassembly**: The `read` function [src/lib/components/pane/code/index.ts:68-77]() invokes either `disassemble` or `disassembleMethod` from the selected disassembler, returning a `Cancellable<string>` promise. This task is recorded for tracking [src/lib/components/pane/code/code.svelte:83]().
5.  **Renders Output**: Once the promise resolves, the disassembled string is passed to the `CodeEditor` component for display [src/lib/components/pane/code/code.svelte:128-137]().

Sources:
* [src/lib/components/pane/code/code.svelte:1]()
* [src/lib/components/pane/code/code.svelte:46]()
* [src/lib/components/pane/code/code.svelte:60-62]()
* [src/lib/components/pane/code/code.svelte:83]()
* [src/lib/components/pane/code/code.svelte:128-137]()
* [src/lib/components/pane/code/index.ts:35-37]()
* [src/lib/components/pane/code/index.ts:55-58]()
* [src/lib/components/pane/code/index.ts:68-77]()

---

# Page: Code Pane & Interpretations

# Code Pane & Interpretations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/editor/editor.svelte](src/lib/components/editor/editor.svelte)
- [src/lib/components/pane/code/code.svelte](src/lib/components/pane/code/code.svelte)
- [src/lib/components/pane/code/index.ts](src/lib/components/pane/code/index.ts)
- [src/lib/components/pane/code/menu.svelte](src/lib/components/pane/code/menu.svelte)
- [src/lib/components/pane/logging/logging.svelte](src/lib/components/pane/logging/logging.svelte)
- [src/lib/components/pane/prefs/label.svelte](src/lib/components/pane/prefs/label.svelte)
- [src/lib/components/pane/prefs/section.svelte](src/lib/components/pane/prefs/section.svelte)
- [src/lib/components/pane/prefs/sections/analysis.svelte](src/lib/components/pane/prefs/sections/analysis.svelte)
- [src/lib/components/pane/prefs/sections/editor.svelte](src/lib/components/pane/prefs/sections/editor.svelte)
- [src/lib/components/pane/prefs/sections/general.svelte](src/lib/components/pane/prefs/sections/general.svelte)
- [src/lib/components/pane/prefs/sections/workspace.svelte](src/lib/components/pane/prefs/sections/workspace.svelte)
- [src/lib/disasm/index.ts](src/lib/disasm/index.ts)

</details>



The Code Pane is a central component in Slicer, responsible for displaying various interpretations of loaded entries. It dynamically adapts its rendering based on the entry's type and user preferences, offering views such as disassembled bytecode, hexadecimal dumps, or plain text. This page details the mechanisms behind interpretation detection, language identification, the read pipeline, cancellable tasks, and the functionality provided by the code pane's context menu.

## Interpretation Detection

The `detectInterpretation` function determines the most suitable way to display an `Entry` based on its type and extension.
[src/lib/components/pane/code/index.ts:34-42]()

```typescript
export enum Interpretation {
    TEXT = "text",
    HEX = "hex",
    CLASS = "class",
    BINARY_XML = "binary-xml",
}

export const detectInterpretation = (entry: Entry): Interpretation => {
    if (entry.type === EntryType.CLASS || entry.type === EntryType.MEMBER) {
        return Interpretation.CLASS;
    } else if (entry.type === EntryType.BINARY_XML) {
        return Interpretation.BINARY_XML;
    }

    return entry.extension ? typesByExts.get(entry.extension) || Interpretation.TEXT : Interpretation.TEXT;
};
```

The `typesByExts` map [src/lib/components/pane/code/index.ts:30-32]() is pre-populated with common binary extensions that should be interpreted as `HEX`. For `CLASS` and `MEMBER` entry types, the interpretation is always `CLASS`. For `BINARY_XML` entry types, it's `BINARY_XML`. Otherwise, it defaults to `TEXT`.

The `canInterpret` function [src/lib/components/pane/code/index.ts:44-53]() checks if a given `Entry` can be displayed with a specific `Interpretation` type.

Sources:
* [src/lib/components/pane/code/index.ts:34-42]()
* [src/lib/components/pane/code/index.ts:30-32]()
* [src/lib/components/pane/code/index.ts:44-53]()

## Language Detection

Once an interpretation type is determined, the `detectLanguage` function [src/lib/components/pane/code/index.ts:55-66]() identifies the appropriate programming language for syntax highlighting.

```typescript
export const detectLanguage = (entry: Entry, disasm: Disassembler, options: InterpretationOptions): Language => {
    switch (options.type) {
        case Interpretation.CLASS:
            return disasm.language(entry as ClassEntry) || "plaintext";
        case Interpretation.HEX:
            return "hex";
        case Interpretation.BINARY_XML:
            return "xml";
    }

    return entry.extension ? fromExtension(entry.extension) : "plaintext";
};
```

For `CLASS` interpretations, the language is determined by the selected `Disassembler`. `HEX` interpretations are always "hex", and `BINARY_XML` are "xml". For other types, the language is inferred from the entry's file extension.

Sources:
* [src/lib/components/pane/code/index.ts:55-66]()

## Read Pipeline

The `read` function [src/lib/components/pane/code/index.ts:68-93]() is responsible for fetching and processing the content of an `Entry` based on the detected `Interpretation` and selected `Disassembler`. This function returns a `Cancellable<string>` promise, allowing the operation to be interrupted.

```typescript
export const read = (entry: Entry, disasm: Disassembler, options: InterpretationOptions): Cancellable<string> => {
    switch (options.type) {
        case Interpretation.CLASS:
            if (entry.type === EntryType.MEMBER) {
                const memberEntry = entry as MemberEntry;
                return disassembleMethod(memberEntry, memberEntry.member, disasm);
            }
            return disassemble(entry as ClassEntry, disasm);
        case Interpretation.HEX:
            return workers.instance().cancellable(async (w) => w.hex(await entry.data.bytes(), options.hexRowBytes));
        case Interpretation.BINARY_XML: {
            return workers.instance().cancellable(async (w) => {
                try {
                    return await w.axml(await entry.data.bytes());
                } catch (e) {
                    error("failed to interpret entry as binary XML", e);
                    return `<!-- Failed to parse. (${e!.toString()}) -->`;
                }
            });
        }
    }
    return cancellable(() => entry.data.text());
};
```

- **CLASS Interpretation**: If the entry is a `MEMBER`, `disassembleMethod` [src/lib/components/pane/code/index.ts:74]() is called. Otherwise, `disassemble` [src/lib/components/pane/code/index.ts:77]() is used for `ClassEntry` types. These functions leverage the selected `Disassembler` to produce the code.
- **HEX Interpretation**: The `hex` worker [src/lib/components/pane/code/index.ts:79]() is used to generate a hexadecimal dump of the entry's bytes.
- **BINARY_XML Interpretation**: The `axml` worker [src/lib/components/pane/code/index.ts:81]() attempts to parse and convert Android binary XML to human-readable XML. Error handling is included to display parsing failures.
- **TEXT Interpretation**: For all other cases, the raw text content of the entry is read.

The `disassemble` and `disassembleMethod` functions [src/lib/disasm/index.ts:129-160]() utilize a caching mechanism (`cacheInstance`) to store disassembly results, improving performance for frequently accessed entries. The cache has a maximum size (`MAX_ENTRIES`) and evicts least recently accessed entries when full.
[src/lib/disasm/index.ts:69]()

### Read Pipeline Data Flow
```mermaid
graph TD
    A[Entry] --> B{detectInterpretation};
    B -- Interpretation.CLASS --> C{EntryType.MEMBER?};
    C -- Yes --> D[disassembleMethod];
    C -- No --> E[disassemble];
    B -- Interpretation.HEX --> F[workers.hex];
    B -- Interpretation.BINARY_XML --> G[workers.axml];
    B -- Interpretation.TEXT --> H[entry.data.text];
    D --> I[Cancellable<string>];
    E --> I;
    F --> I;
    G --> I;
    H --> I;
    I --> J[CodeEditor];
```
Sources:
* [src/lib/components/pane/code/index.ts:68-93]()
* [src/lib/components/pane/code/index.ts:74]()
* [src/lib/components/pane/code/index.ts:77]()
* [src/lib/components/pane/code/index.ts:79]()
* [src/lib/components/pane/code/index.ts:81]()
* [src/lib/disasm/index.ts:129-160]()
* [src/lib/disasm/index.ts:69]()

## Cancellable Tasks

The `read` operation is wrapped in a `Cancellable` promise [src/lib/utils/index.ts](), allowing it to be cancelled if the user navigates away or selects a different interpretation. This is crucial for maintaining responsiveness, especially with long-running disassembly tasks.

The `prevReadTask` variable [src/lib/components/pane/code/code.svelte:68]() stores the currently active read task. Before initiating a new read, `prevReadTask?.cancel?.()` [src/lib/components/pane/code/code.svelte:71]() is called to abort any ongoing operation. The `onDestroy` lifecycle hook [src/lib/components/pane/code/code.svelte:76-79]() also ensures that any pending read task is cancelled when the component is destroyed.

Sources:
* [src/lib/components/pane/code/code.svelte:68]()
* [src/lib/components/pane/code/code.svelte:71]()
* [src/lib/components/pane/code/code.svelte:76-79]()

## Code Pane Menu

The `CodeMenu` component [src/lib/components/pane/code/menu.svelte]() provides a context menu with various actions related to the displayed code.

### Menu Structure
```mermaid
graph TD
    A[CodeMenu] --> B[Reference];
    B --> B1[Declaration];
    B --> B2[Usages];
    B --> B3[Implementations];
    A --> C[Editor];
    C --> C1[Word Wrap];
    C --> C2[Lock Zoom];
    A --> D[File];
    D --> D1[Export];
    D1 --> D1a[Raw];
    D1 --> D1b[Disassembled];
```

### Reference Actions

These actions are available when a type reference is resolved under the mouse cursor.
[src/lib/components/pane/code/menu.svelte:76-100]()

- **Declaration**: Navigates to the definition of the referenced type or member. This uses `detail?.open()` [src/lib/components/pane/code/menu.svelte:83]().
- **Usages**: Opens a floating modal (`UsagesContent`) [src/lib/components/pane/code/menu.svelte:143]() to display all usages of the referenced type or member.
- **Implementations**: Opens a floating modal (`HierarchyContent`) [src/lib/components/pane/code/menu.svelte:155]() to show the inheritance hierarchy and implementations of the referenced class. This relies on the `inheritanceGraph` [src/lib/workspace/analysis/graph.ts]() to determine if a graph node exists for the class.

### Editor Actions

These actions control the appearance and behavior of the `CodeEditor`.
[src/lib/components/pane/code/menu.svelte:104-111]()

- **Word Wrap**: Toggles word wrapping in the editor, controlled by the `wrap` state variable [src/lib/components/pane/code/code.svelte:41]() and persisted in `$editorWrap` [src/lib/state/index.ts]().
- **Lock Zoom**: Toggles whether the editor's text size is locked, preventing it from resizing with the pane. This is controlled by `$editorTextSizeLock` [src/lib/state/index.ts]().

### File Actions

These actions allow exporting the entry's content.
[src/lib/components/pane/code/menu.svelte:115-129]()

- **Export Raw**: Exports the original, raw bytes of the entry using `handler.export([entry])` [src/lib/components/pane/code/menu.svelte:118]().
- **Export Disassembled**: Exports the currently displayed, interpreted content (e.g., disassembled code) using `handler.export([transformEntry(entry, toExtension(lang), value)])` [src/lib/components/pane/code/menu.svelte:125](). This option is disabled if the interpretation is plain `TEXT`.

Sources:
* [src/lib/components/pane/code/menu.svelte]()
* [src/lib/components/pane/code/menu.svelte:76-100]()
* [src/lib/components/pane/code/menu.svelte:83]()
* [src/lib/components/pane/code/menu.svelte:143]()
* [src/lib/components/pane/code/menu.svelte:155]()
* [src/lib/workspace/analysis/graph.ts]()
* [src/lib/components/pane/code/menu.svelte:104-111]()
* [src/lib/components/pane/code/code.svelte:41]()
* [src/lib/state/index.ts]()
* [src/lib/components/pane/code/menu.svelte:115-129]()
* [src/lib/components/pane/code/menu.svelte:118]()
* [src/lib/components/pane/code/menu.svelte:125]()

---

# Page: Editor Integration (CodeMirror)

# Editor Integration (CodeMirror)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/editor/search.svelte](src/lib/components/editor/search.svelte)
- [src/lib/components/editor/theme.ts](src/lib/components/editor/theme.ts)
- [src/lib/components/icons/javascript.svelte](src/lib/components/icons/javascript.svelte)
- [src/lib/components/icons/toml.svelte](src/lib/components/icons/toml.svelte)
- [src/lib/components/icons/typescript.svelte](src/lib/components/icons/typescript.svelte)
- [src/lib/components/menu/export_all.svelte](src/lib/components/menu/export_all.svelte)
- [src/lib/components/pane/code/resolver.ts](src/lib/components/pane/code/resolver.ts)
- [src/lib/components/pane/code/tooltip.svelte](src/lib/components/pane/code/tooltip.svelte)
- [src/lib/components/ui/command/command-group.svelte](src/lib/components/ui/command/command-group.svelte)
- [src/lib/components/ui/command/command-link-item.svelte](src/lib/components/ui/command/command-link-item.svelte)
- [src/lib/lang/index.ts](src/lib/lang/index.ts)
- [src/lib/lang/parser/hex.ts](src/lib/lang/parser/hex.ts)
- [src/lib/lang/parser/jasm.ts](src/lib/lang/parser/jasm.ts)
- [src/lib/lang/parser/log.ts](src/lib/lang/parser/log.ts)
- [src/lib/lang/parser/toml.ts](src/lib/lang/parser/toml.ts)
- [src/lib/log.ts](src/lib/log.ts)
- [src/locale/cs.json](src/locale/cs.json)
- [src/locale/de.json](src/locale/de.json)
- [src/locale/es.json](src/locale/es.json)

</details>



This page details the integration of CodeMirror as the primary editor component within slicer. It covers aspects such as editor themes, in-editor search functionality, support for various programming language parsers (Java, JASM, Kotlin, TOML, Log, Hex), type resolution, tooltips, and usage highlighting.

## Editor Component

The core editor functionality in slicer is provided by CodeMirror. It is used to display and interact with various code interpretations within the application.

## Themes

slicer provides both light and dark themes for the CodeMirror editor, which are defined in `src/lib/components/editor/theme.ts` [src/lib/components/editor/theme.ts:63-119](). These themes customize the editor's appearance, including background color, text color, caret color, selection highlighting, and syntax highlighting.

The `createTheme` function [src/lib/components/editor/theme.ts:22-60]() is responsible for generating a CodeMirror `Extension` based on provided `ThemeOptions`. This includes setting base editor styles and defining a `HighlightStyle` for syntax highlighting using `@lezer/highlight` tags.

### Dark Theme
The dark theme [src/lib/components/editor/theme.ts:63-91]() uses a dark background (`--background`) and light foreground (`--foreground`). Specific syntax elements are colored as follows:
- Keywords and type operators: `#ff7b72`
- Class names and property names: `#d2a8ff`
- Variables, attributes, numbers, operators: `#79c0ff`
- Strings, meta, regex: `#a5d6ff`
- Comments: `#8b949e`
- Log info: `#58a6ff`
- Log warn: `#d29922`
- Log error: `#f85149`

### Light Theme
The light theme [src/lib/components/editor/theme.ts:92-119]() uses a light background and dark foreground. Syntax highlighting colors are adjusted for better readability in a light environment:
- Keywords and type operators: `#d73a49`
- Class names and property names: `#6f42c1`
- Variables, attributes, numbers, operators: `#005cc5`
- Strings, meta, regex: `#032f62`
- Comments: `#6a737d`
- Log info: `#0366d6`
- Log warn: `#e36209`
- Log error: `#d73a49`

Sources:
- [src/lib/components/editor/theme.ts:63-119]()

## In-Editor Search

The in-editor search functionality is implemented in `src/lib/components/editor/search.svelte` [src/lib/components/editor/search.svelte:1-205](). It provides a search panel within the CodeMirror editor, allowing users to find text, navigate through matches, and apply search options like case sensitivity, regular expressions, and whole word matching.

The search panel uses CodeMirror's built-in search extensions, specifically `setSearchQuery`, `findNext`, `findPrevious`, and `closeSearchPanel` from `@codemirror/search` [src/lib/components/editor/search.svelte:5-10]().

### Search Functionality
- **Input Field**: Users type their search query into an `Input` component [src/lib/components/editor/search.svelte:120-126]().
- **Options**: Toggles are provided for `CaseSensitive` [src/lib/components/editor/search.svelte:128-136](), `Regex` [src/lib/components/editor/search.svelte:137-145](), and `WholeWord` [src/lib/components/editor/search.svelte:146-154]() matching.
- **Navigation**: Buttons with `ChevronUp` [src/lib/components/editor/search.svelte:179-187]() and `ChevronDown` [src/lib/components/editor/search.svelte:190-198]() icons allow navigating to the previous and next matches, respectively.
- **Match Count**: The component displays the current match and total number of matches found [src/lib/components/editor/search.svelte:156-167](). For performance, the total matches are capped at 10,000 [src/lib/components/editor/search.svelte:58-60]().
- **Keyboard Shortcuts**:
    - `Enter`: Navigates to the next match.
    - `Shift + Enter`: Navigates to the previous match.
    - `Escape`: Closes the search panel.
- **State Management**: The search query and options are managed using Svelte's `$state` reactive primitives [src/lib/components/editor/search.svelte:26-29](). Changes to these states trigger an update to the CodeMirror search query via `setSearchQuery.of()` [src/lib/components/editor/search.svelte:72-79]().

### Match Counting
The `updateMatchCounts` function [src/lib/components/editor/search.svelte:33-67]() iterates through the editor's document using `query.getCursor()` to count all occurrences of the search term. This process is debounced to prevent performance issues during rapid typing [src/lib/components/editor/search.svelte:82-89]().

```mermaid
graph TD
    A[User Input Search Query] --> B{Search Query / Options Change?};
    B -- Yes --> C[Debounce Timer Starts/Resets];
    C -- Timer Expires --> D[Call updateMatchCounts];
    D --> E[Get CodeMirror Search Cursor];
    E --> F{Iterate through document};
    F -- Match Found --> G[Increment totalMatches];
    F -- Match Found & Before Cursor --> H[Update currentMatch];
    F -- Max Matches (10000) Reached --> I[Stop Counting];
    F -- No More Matches --> J[Update UI with Match Counts];
    B -- No --> K[No-op (if totalMatches >= 10000)];
```
**Figure: In-Editor Search Data Flow**

Sources:
- [src/lib/components/editor/search.svelte:1-205]()
- [src/lib/components/editor/search.svelte:5-10]()
- [src/lib/components/editor/search.svelte:120-126]()
- [src/lib/components/editor/search.svelte:128-136]()
- [src/lib/components/editor/search.svelte:137-145]()
- [src/lib/components/editor/search.svelte:146-154]()
- [src/lib/components/editor/search.svelte:179-187]()
- [src/lib/components/editor/search.svelte:190-198]()
- [src/lib/components/editor/search.svelte:156-167]()
- [src/lib/components/editor/search.svelte:58-60]()
- [src/lib/components/editor/search.svelte:26-29]()
- [src/lib/components/editor/search.svelte:72-79]()
- [src/lib/components/editor/search.svelte:33-67]()
- [src/lib/components/editor/search.svelte:82-89]()

## Language Parsers

slicer supports syntax highlighting and basic language features for several programming languages and file formats through CodeMirror's language support extensions. The `src/lib/lang/index.ts` [src/lib/lang/index.ts:1-94]() file acts as a central registry for loading these parsers dynamically.

The `Language` type [src/lib/lang/index.ts:3-15]() defines the supported languages. The `load` function [src/lib/lang/index.ts:17-43]() asynchronously imports and returns the appropriate `LanguageSupport` extension for a given language.

### Supported Languages and Their Parsers:
- **Java**: `src/lib/lang/parser/java.ts`
- **JASM**: `src/lib/lang/parser/jasm.ts` [src/lib/lang/parser/jasm.ts:1-97]()
    - Uses a `StreamParser` [src/lib/lang/parser/jasm.ts:7-93]() to tokenize JASM assembly code. It handles comments, identifiers, labels, numbers, strings, and characters.
- **Kotlin**: `src/lib/lang/parser/kotlin.ts`
- **TOML**: `src/lib/lang/parser/toml.ts` [src/lib/lang/parser/toml.ts:1-6]()
    - Leverages `@codemirror/legacy-modes/mode/toml` for TOML parsing.
- **Log**: `src/lib/lang/parser/log.ts`
    - Custom parser for log files, highlighting different log levels (info, warn, error).
- **Hex**: `src/lib/lang/parser/hex.ts`
    - Custom parser for hexadecimal data.
- **XML**: `@codemirror/lang-xml`
- **JSON/JavaScript**: `@codemirror/lang-javascript`
- **TypeScript**: `@codemirror/lang-javascript` (with `typescript: true`)
- **YAML**: `@codemirror/lang-yaml`
- **Properties**: `src/lib/lang/parser/properties.ts`
- **Plaintext**: Default fallback.

The `toExtension` [src/lib/lang/index.ts:45-55]() and `fromExtension` [src/lib/lang/index.ts:57-94]() functions provide utilities for converting between `Language` types and file extensions, aiding in language detection.

```mermaid
graph TD
    A[Code Pane] --> B{Interpretation Language Detected};
    B -- "java" --> C[src/lib/lang/parser/java.ts];
    B -- "jasm" --> D[src/lib/lang/parser/jasm.ts];
    B -- "kotlin" --> E[src/lib/lang/parser/kotlin.ts];
    B -- "toml" --> F[src/lib/lang/parser/toml.ts];
    B -- "hex" --> G[src/lib/lang/parser/hex.ts];
    B -- "log" --> H[src/lib/lang/parser/log.ts];
    B -- "xml" --> I[@codemirror/lang-xml];
    B -- "json" / "js" / "ts" --> J[@codemirror/lang-javascript];
    B -- "yaml" --> K[@codemirror/lang-yaml];
    B -- "properties" --> L[src/lib/lang/parser/properties.ts];
    B -- Other --> M[Plaintext];

    C -- LanguageSupport --> N[CodeMirror Editor];
    D -- LanguageSupport --> N;
    E -- LanguageSupport --> N;
    F -- LanguageSupport --> N;
    G -- LanguageSupport --> N;
    H -- LanguageSupport --> N;
    I -- LanguageSupport --> N;
    J -- LanguageSupport --> N;
    K -- LanguageSupport --> N;
    L -- LanguageSupport --> N;
    M -- LanguageSupport --> N;
```
**Figure: Language Parser Integration**

Sources:
- [src/lib/lang/index.ts:1-94]()
- [src/lib/lang/index.ts:3-15]()
- [src/lib/lang/index.ts:17-43]()
- [src/lib/lang/parser/jasm.ts:1-97]()
- [src/lib/lang/parser/jasm.ts:7-93]()
- [src/lib/lang/parser/toml.ts:1-6]()
- [src/lib/lang/index.ts:45-55]()
- [src/lib/lang/index.ts:57-94]()

## Type Resolution, Tooltips, and Usages

slicer provides advanced code navigation features within the CodeMirror editor, including type resolution, tooltips, and the ability to jump to definitions. This functionality is primarily handled by `src/lib/components/pane/code/resolver.ts` [src/lib/components/pane/code/resolver.ts:1-192]() and `src/lib/components/pane/code/tooltip.svelte`.

### Type Resolution
The `typeResolver` extension [src/lib/components/pane/code/resolver.ts:79-192]() integrates with CodeMirror to enable interactive type resolution. It uses a `TypeReferenceResolver` (from `@katana-project/laser`) to identify type references in the code.

- **Highlighting**: When the `Ctrl` or `Meta` key is pressed and the mouse hovers over a type reference, the `ViewPlugin` [src/lib/components/pane/code/resolver.ts:84-116]() highlights the reference with the `cm-resolved-type` class [src/lib/components/pane/code/resolver.ts:109]().
- **Navigation**: Clicking on a highlighted type reference while `Ctrl`/`Meta` is pressed triggers the `navigateToClass` function [src/lib/components/pane/code/resolver.ts:118-119](). This function calls `resolveType` [src/lib/components/pane/code/resolver.ts:17-77]() to determine the target class or declaration and then opens it.
    - If the reference is to a declaration within the current editor, it scrolls to that declaration [src/lib/components/pane/code/resolver.ts:63-67]().
    - If it's a reference to an external class (either in the workspace or JDK classpath), it opens the corresponding `Entry` in a new pane [src/lib/components/pane/code/resolver.ts:68-71]().

### `resolveType` Function
The `resolveType` function [src/lib/components/pane/code/resolver.ts:17-77]() takes a `ResolvedType` object, an `EventHandler`, the `EditorView`, and a map of `Entry` objects (representing classes in the workspace). It attempts to find the fully qualified class name by iterating through parts of the `qualifiedName` and checking against both workspace classes and the JDK index [src/lib/workspace/jdk:3]().

```mermaid
graph TD
    A[User hovers over text in Editor] --> B{Ctrl/Meta key pressed?};
    B -- Yes --> C[typeResolver plugin activated];
    C --> D[resolver.resolveAt(hoverPos)];
    D -- ResolvedType found --> E[Highlight text with "cm-resolved-type"];
    E --> F{User Clicks on highlighted text?};
    F -- Yes --> G[Call resolveType(ResolvedType)];
    G --> H{Is it an internal declaration?};
    H -- Yes --> I[Scroll to declaration in current editor];
    H -- No --> J{Is it a workspace class?};
    J -- Yes --> K[handler.open(Entry) for class];
    J -- No --> L[Check JDK classpath (index.has)];
    L -- Yes --> K;
    L -- No --> M[No action (builtin or unresolvable)];
    B -- No --> N[No highlighting];
```
**Figure: Type Resolution and Navigation Flow**

Sources:
- [src/lib/components/pane/code/resolver.ts:1-192]()
- [src/lib/components/pane/code/resolver.ts:79-192]()
- [src/lib/components/pane/code/resolver.ts:84-116]()
- [src/lib/components/pane/code/resolver.ts:109]()
- [src/lib/components/pane/code/resolver.ts:118-119]()
- [src/lib/components/pane/code/resolver.ts:17-77]()
- [src/lib/components/pane/code/resolver.ts:63-67]()
- [src/lib/components/pane/code/resolver.ts:68-71]()
- [src/lib/workspace/jdk:3]()

### Tooltips
Tooltips are provided by `src/lib/components/pane/code/tooltip.svelte`. This component is responsible for displaying contextual information when hovering over elements in the code editor. The content of these tooltips is dynamically generated based on the resolved type information.

Sources:
- [src/lib/components/pane/code/tooltip.svelte]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/content.svelte](src/lib/components/content.svelte)
- [src/lib/components/pane/header/item.svelte](src/lib/components/pane/header/item.svelte)
- [src/lib/components/pane/pane.svelte](src/lib/components/pane/pane.svelte)
- [src/lib/components/pane/structure/structure.svelte](src/lib/components/pane/structure/structure.svelte)
- [src/lib/components/pane/structure/util.ts](src/lib/components/pane/structure/util.ts)

</details>



The user interface (UI) layer of Slicer is built with Svelte 5 and leverages the `shadcn-svelte` and `bits-ui` component libraries for a consistent and accessible design. This section provides a high-level overview of how the UI is structured, including its pane-based layout, tab management, menu systems, dialogs, and the underlying component library.

The UI is organized around a flexible pane system, allowing users to arrange and interact with various types of content. Tabs within these panes provide different views and functionalities, while menus and dialogs offer access to application commands and settings.

## Tabs & Pane Layout

Slicer employs a dynamic tab and pane layout system, managed primarily by the `tab.ts` module [src/lib/tab.ts](). The application's main content area is divided into resizable panes, each capable of hosting multiple tabs. Tabs are defined by `Tab` objects [src/lib/tab.ts]() and can be positioned in various `TabPosition`s, such as `PRIMARY_CENTER`, `SECONDARY_LEFT`, `SECONDARY_RIGHT`, and `PRIMARY_BOTTOM` [src/lib/tab.ts]().

The `Pane` component [src/lib/components/pane/pane.svelte]() is responsible for rendering a collection of tabs for a given position, including their headers and content. It handles tab activation, closing, pinning, and drag-and-drop reordering [src/lib/components/pane/pane.svelte:59-70](). The `PaneHeaderItem` component [src/lib/components/pane/header/item.svelte]() provides context menus for tab-specific actions like closing multiple tabs or pinning them. The overall layout is managed by `content.svelte` [src/lib/components/content.svelte](), which uses `ResizablePaneGroup` and `ResizablePane` from the UI component library to create a flexible, resizable workspace.

For details on tab lifecycle, pane structure, and the breadcrumb bar, see [Tabs & Pane Layout](#5.1).

### Pane and Tab Structure

```mermaid
graph TD
    A[App.svelte] --> B[Content.svelte]
    B --> C1[ResizablePaneGroup (Vertical)]
    C1 --> D1[ResizablePane (Top)]
    C1 --> D2[ResizablePane (Bottom)]

    D1 --> E1[ResizablePaneGroup (Horizontal)]
    E1 --> F1[Pane (Secondary Left)]
    E1 --> F2[Pane (Primary Center)]
    E1 --> F3[Pane (Secondary Right)]

    D2 --> F4[Pane (Primary Bottom)]

    F1 --> G1[PaneHeader]
    F1 --> G2[RootPane (Tab Content)]
    F2 --> G3[PaneHeader]
    F2 --> G4[RootPane (Tab Content)]
    F3 --> G5[PaneHeader]
    F3 --> G6[RootPane (Tab Content)]
    F4 --> G7[PaneHeader]
    F4 --> G8[RootPane (Tab Content)]

    G1 --> H1[PaneHeaderItem (Tab)]
    G1 --> H2[PaneMenu]

    H1 --> I1[Tab Context Menu]
    I1 --> J1[Close Self]
    I1 --> J2[Close Others]
    I1 --> J3[Pin/Unpin]
    I1 --> J4[Copy Remote URL]

    G2 --> K1[Tab Content Component (e.g., StructurePane)]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style F1 fill:#f9f,stroke:#333,stroke-width:2px
    style F2 fill:#f9f,stroke:#333,stroke-width:2px
    style F3 fill:#f9f,stroke:#333,stroke-width:2px
    style F4 fill:#f9f,stroke:#333,stroke-width:2px
    style G1 fill:#f9f,stroke:#333,stroke-width:2px
    style G3 fill:#f9f,stroke:#333,stroke-width:2px
    style G5 fill:#f9f,stroke:#333,stroke-width:2px
    style G7 fill:#f9f,stroke:#333,stroke-width:2px
    style H1 fill:#f9f,stroke:#333,stroke-width:2px
    style H2 fill:#f9f,stroke:#333,stroke-width:2px
    style I1 fill:#f9f,stroke:#333,stroke-width:2px
    style K1 fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [src/lib/components/pane/pane.svelte:1-181](), [src/lib/components/pane/header/item.svelte:1-138](), [src/lib/components/content.svelte:1-66]()

## Pane Types

Slicer provides a variety of specialized panes, each designed to display and interact with specific types of data or functionality. These panes are rendered within the `RootPane` component [src/lib/components/pane/root.svelte]() based on the active tab's type. Examples include:

*   **Project Tree Pane**: Displays the hierarchical structure of loaded entries.
*   **Class/Structure Pane**: Shows the detailed structure of a selected class, including fields, methods, and inner classes [src/lib/components/pane/structure/structure.svelte:1-148](). It utilizes helper functions like `methods`, `fields`, and `innerClasses` [src/lib/components/pane/structure/util.ts:31-102]() to extract and format class member information.
*   **Image Pane**: For viewing image assets.
*   **Media Pane**: For playing media files.
*   **Dump Pane**: For raw data dumps.
*   **Playground Pane**: An interactive environment for scripting or testing.
*   **Logging Pane**: Displays application logs and messages.
*   **Welcome Pane**: The initial view when no project is loaded.
*   **Script Pane**: For managing and interacting with user scripts.

Each pane type is a Svelte component that receives `PaneProps` [src/lib/components/pane/index.ts]() and renders its specific content.

For a comprehensive catalog of all pane types and their functionalities, see [Pane Types](#5.2).

## Menus, Command Palette & Shortcuts

The Slicer UI offers multiple ways to access commands and navigate:

*   **Menubar**: A traditional top-level menu providing access to global application functions (e.g., File, Edit, View).
*   **Export Menus**: Context-specific menus for exporting data in various formats.
*   **Pane Buttons**: Small action buttons often found in pane headers for common operations related to that pane.
*   **Command Palette**: A searchable overlay for quickly finding and executing any available command.
*   **Keyboard Shortcut Registry**: A centralized system for defining and managing keyboard shortcuts, allowing users to perform actions efficiently without using the mouse. Shortcuts can include modifiers like `CTRL` or `ALT` [src/lib/components/pane/header/item.svelte:118]().

For detailed information on the menubar structure, command palette, and keyboard shortcut management, see [Menus, Command Palette & Shortcuts](#5.3).

## Dialogs & Preferences

Interactive dialogs and a comprehensive preferences system are crucial for user configuration and interaction:

*   **Modal Dialog Registry**: A system for managing and displaying various modal dialogs.
*   **Individual Dialogs**: Specific dialogs for tasks such as loading new files, clearing workspace data, deleting entries, viewing properties, managing scripts, and configuring mappings.
*   **Preferences Pane Sections**: The preferences interface is organized into sections, allowing users to customize application behavior, appearance, and other settings.

For an in-depth look at the dialog registry, individual dialogs, and preferences pane sections, see [Dialogs & Preferences](#5.4).

## UI Component Library & Icons

Slicer's UI is built upon a robust component library, primarily utilizing `shadcn-svelte` and `bits-ui` primitives. These libraries provide a foundation for accessible and visually consistent UI elements.

*   **`components/ui`**: This directory [src/lib/components/ui]() houses a collection of reusable UI components, including `menubar`, `dialog`, `select`, `command`, `table`, and many others. These components are styled with Tailwind CSS and provide a consistent look and feel across the application.
*   **Icon System**: Slicer incorporates a comprehensive icon system. This includes general-purpose icons from libraries like Lucide Svelte (e.g., `Plus` [src/lib/components/pane/pane.svelte:10](), `Pin` [src/lib/components/pane/header/item.svelte:6](), `X` [src/lib/components/pane/header/item.svelte:6](), `Search` [src/lib/components/pane/structure/structure.svelte:3](), `LayoutDashboard` [src/lib/components/pane/structure/structure.svelte:3]()), as well as specialized icons for Java members (e.g., `Field`, `Constructor`, `Method`, `AbstractMethod`) and access modifiers [src/lib/components/pane/structure/structure.svelte:4](). The `entryIcon` function [src/lib/components/icons/index.ts]() dynamically provides icons based on the `EntryType`.

For a detailed overview of the UI component library and the icon system, including Java member icons, see [UI Component Library & Icons](#5.5).

Sources: [src/lib/components/pane/pane.svelte:1-181](), [src/lib/components/pane/header/item.svelte:1-138](), [src/lib/components/content.svelte:1-66](), [src/lib/components/pane/structure/structure.svelte:1-148](), [src/lib/components/pane/structure/util.ts:31-102]()

---

# Page: Tabs & Pane Layout

# Tabs & Pane Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/content.svelte](src/lib/components/content.svelte)
- [src/lib/components/crumb/crumb.svelte](src/lib/components/crumb/crumb.svelte)
- [src/lib/components/menu/menu.svelte](src/lib/components/menu/menu.svelte)
- [src/lib/components/pane/header/header.svelte](src/lib/components/pane/header/header.svelte)
- [src/lib/components/pane/header/item.svelte](src/lib/components/pane/header/item.svelte)
- [src/lib/components/pane/index.ts](src/lib/components/pane/index.ts)
- [src/lib/components/pane/pane.svelte](src/lib/components/pane/pane.svelte)
- [src/lib/components/pane/structure/structure.svelte](src/lib/components/pane/structure/structure.svelte)
- [src/lib/components/pane/structure/util.ts](src/lib/components/pane/structure/util.ts)
- [src/lib/state.ts](src/lib/state.ts)
- [src/lib/tab.ts](src/lib/tab.ts)

</details>



This page details the implementation of tabs and the overall pane layout within the slicer application. It covers the lifecycle of tabs, their types and positions, how dynamic tabs are defined, the structure of the pane and content layout, pane headers, and the breadcrumb bar.

## Tab Lifecycle and Definitions

Tabs are a fundamental UI element in slicer, allowing users to view and interact with different aspects of the loaded workspace. Each tab is represented by the `Tab` interface [src/lib/tab.ts:39-53](), which includes properties like `id`, `type`, `name`, `position`, `active` status, and an optional `entry` (representing the data displayed in the tab).

The `TabType` enum [src/lib/tab.ts:14-28]() defines the various built-in tab types, such as `PROJECT`, `LOGGING`, `CODE`, `SEARCH`, and `PREFS`.

```mermaid
enum TabType {
    PROJECT,
    LOGGING,
    PLAYGROUND,
    SEARCH,
    WELCOME,
    PREFS,
    CODE,
    GRAPH,
    CLASS,
    IMAGE,
    MEDIA,
    HEAP_DUMP,
    STRUCTURE
}
```
Title: `TabType` Enum
Sources: [src/lib/tab.ts:14-28]()

Tabs can also be dynamic, meaning they are defined by loaded scripts. The `TabTypeOrDynamic` type [src/lib/tab.ts:30]() allows for both built-in and script-defined tab types. Dynamic tab definitions are stored in the `dynamicTabDefs` writable store [src/lib/tab.ts:66](), which is a `Map<string, DynamicTabDefinition>`. A `DynamicTabDefinition` [src/lib/tab.ts:61-64]() contains the `ScriptContext` and the `TabDeclaration` from the script.

The `tabDefs` derived store [src/lib/tab.ts:100-112]() combines the `defaultTabDefs` [src/lib/tab.ts:68-96]() with the currently active `dynamicTabDefs` to provide a comprehensive list of available tab definitions.

The `tabs` writable store [src/lib/tab.ts:117-148]() manages the state of all open tabs. When this store is updated, a subscriber [src/lib/tab.ts:151-187]() persists the state of unscoped tabs (their type, position, active status, and pinned status) into the `panes` persisted store [src/lib/state.ts:64-68](). This ensures that the tab layout is restored across sessions.

The `updatePane` function [src/lib/tab.ts:190-201]() is a utility to open or close a pane at a specific `TabPosition`.

Sources: [src/lib/tab.ts:14-28](), [src/lib/tab.ts:30](), [src/lib/tab.ts:39-53](), [src/lib/tab.ts:61-64](), [src/lib/tab.ts:66](), [src/lib/tab.ts:68-96](), [src/lib/tab.ts:100-112](), [src/lib/tab.ts:117-148](), [src/lib/tab.ts:151-187](), [src/lib/tab.ts:190-201](), [src/lib/state.ts:64-68]()

## Pane and Content Layout

The overall layout of the application is managed by resizable panes. The `content.svelte` component [src/lib/components/content.svelte:1-66]() orchestrates the main layout using `ResizablePaneGroup` and `ResizablePane` components from `@radix-ui/react-resizable`.

The application defines four `TabPosition` values [src/lib/tab.ts:32-37]():
*   `PRIMARY_CENTER`: The main content area.
*   `PRIMARY_BOTTOM`: A pane typically used for logs or other secondary information.
*   `SECONDARY_LEFT`: A sidebar on the left, often for the project tree.
*   `SECONDARY_RIGHT`: A sidebar on the right, often for structure or search results.

```mermaid
enum TabPosition {
    PRIMARY_CENTER,
    PRIMARY_BOTTOM,
    SECONDARY_LEFT,
    SECONDARY_RIGHT
}
```
Title: `TabPosition` Enum
Sources: [src/lib/tab.ts:32-37]()

The `panes` store [src/lib/state.ts:64-68]() holds an array of `PaneData` objects [src/lib/state.ts:13-17](), each describing a pane's `position`, its `tabs`, and whether it is `open`.

The `content.svelte` component [src/lib/components/content.svelte:1-66]() uses nested `ResizablePaneGroup` components to create a flexible layout:
*   A vertical `ResizablePaneGroup` [src/lib/components/content.svelte:20]() divides the screen into a top section (for `PRIMARY_CENTER`, `SECONDARY_LEFT`, `SECONDARY_RIGHT`) and a bottom section (`PRIMARY_BOTTOM`).
*   The top section contains a horizontal `ResizablePaneGroup` [src/lib/components/content.svelte:22]() for the `SECONDARY_LEFT`, `PRIMARY_CENTER`, and `SECONDARY_RIGHT` panes.

Each `Pane` component [src/lib/components/pane/pane.svelte:1-181]() receives a `TabPosition` and filters the global `tabs` store to display only the tabs relevant to its position. The `RootPane` component [src/lib/components/pane/index.ts:7]() is responsible for rendering the actual content of a given tab based on its `TabType`.

Sources: [src/lib/components/content.svelte:1-66](), [src/lib/components/pane/pane.svelte:1-181](), [src/lib/components/pane/index.ts:7](), [src/lib/state.ts:13-17](), [src/lib/state.ts:64-68](), [src/lib/tab.ts:32-37]()

## Pane Headers

Each `Pane` [src/lib/components/pane/pane.svelte:1-181]() includes a `PaneHeader` component [src/lib/components/pane/header/header.svelte:1-11]() at its top. This header displays the tabs currently open within that pane.

The `PaneHeader` uses `PaneHeaderItem` components [src/lib/components/pane/header/item.svelte:1-138]() to represent individual tabs. These items show the tab's name, icon, and indicate if it's active or pinned. They also provide functionality for:
*   Switching active tabs (`onclick`) [src/lib/components/pane/header/item.svelte:79]().
*   Closing tabs (`onclose`) [src/lib/components/pane/header/item.svelte:105]().
*   Pinning/unpinning tabs (`onpin`) [src/lib/components/pane/header/item.svelte:94]().
*   Copying a remote URL for the tab's entry (`oncopy`) [src/lib/components/pane/header/item.svelte:135]().

Tabs within a pane can be reordered using drag-and-drop, implemented with `svelte-dnd-action` [src/lib/components/pane/pane.svelte:139-145](). The `normalizeTabs` function [src/lib/components/pane/pane.svelte:45-57]() ensures that pinned tabs always appear before unpinned tabs.

A `PaneMenu` [src/lib/components/menu/menu.svelte:1-174]() is also part of the `PaneHeader`, offering additional actions related to the pane, such as opening new tabs.

Sources: [src/lib/components/menu/menu.svelte:1-174](), [src/lib/components/pane/pane.svelte:1-181](), [src/lib/components/pane/pane.svelte:45-57](), [src/lib/components/pane/pane.svelte:139-145](), [src/lib/components/pane/header/header.svelte:1-11](), [src/lib/components/pane/header/item.svelte:1-138](), [src/lib/components/pane/header/item.svelte:79](), [src/lib/components/pane/header/item.svelte:94](), [src/lib/components/pane/header/item.svelte:105](), [src/lib/components/pane/header/item.svelte:135]()

## Breadcrumb Bar

The breadcrumb bar, implemented in `crumb.svelte` [src/lib/components/crumb/crumb.svelte:1-74](), provides navigation context for the currently active tab. It displays the hierarchical path of the `Entry` associated with the `current` tab [src/lib/tab.ts:203-205]().

The `flatten` function [src/lib/components/crumb/crumb.svelte:3-12]() recursively retrieves all parent `Entry` objects for a given `Entry`, creating the hierarchical path. Each part of the path is rendered as a `BreadcrumbItem` [src/lib/components/crumb/crumb.svelte:47-56](), allowing users to click on parent entries to open them.

In addition to the entry path, the breadcrumb bar also displays:
*   Active tasks (`Tasks` component) [src/lib/components/crumb/crumb.svelte:66]().
*   The encoding of the current tab's content, if the tab is encoding-dependent [src/lib/components/crumb/crumb.svelte:67-72]().

Sources: [src/lib/components/crumb/crumb.svelte:1-74](), [src/lib/components/crumb/crumb.svelte:3-12](), [src/lib/components/crumb/crumb.svelte:47-56](), [src/lib/components/crumb/crumb.svelte:66](), [src/lib/components/crumb/crumb.svelte:67-72](), [src/lib/tab.ts:203-205]()

```mermaid
graph TD
    A[src/lib/state.ts] --> B{panes store};
    C[src/lib/tab.ts] --> D{TabType enum};
    C --> E{TabPosition enum};
    C --> F{Tab interface};
    C --> G{dynamicTabDefs store};
    C --> H{tabDefs store};
    C --> I{tabs store};
    C --> J{current tab derived store};

    B -- Persists --> I;
    I -- Manages --> F;
    H -- Defines available --> D;
    G -- Extends --> H;

    K[src/lib/components/content.svelte] --> B;
    K --> I;
    K --> E;
    K -- Renders layout with --> L[ResizablePaneGroup];
    L -- Contains --> M[Pane components];
    M -- Filters tabs by --> E;
    M -- Renders content with --> N[RootPane];
    M -- Includes --> O[PaneHeader];

    O --> P[PaneHeaderItem];
    P -- Displays --> F;
    P -- Handles interactions for --> F;
    O --> Q[PaneMenu];

    R[src/lib/components/crumb/crumb.svelte] --> J;
    R -- Displays path of --> S[Entry];
    R -- Shows --> T[Tasks];
    R -- Shows --> U[Encoding];

    S[Entry] -- Flattened by --> R;

    subgraph Tab Management
        D
        E
        F
        G
        H
        I
        J
    end

    subgraph Layout Components
        K
        L
        M
        N
        O
        P
        Q
    end

    subgraph Breadcrumb
        R
        S
        T
        U
    end
```
Title: Tabs and Pane Layout Overview
Sources: [src/lib/state.ts:13-17](), [src/lib/state.ts:64-68](), [src/lib/tab.ts:14-28](), [src/lib/tab.ts:32-37](), [src/lib/tab.ts:39-53](), [src/lib/tab.ts:61-64](), [src/lib/tab.ts:66](), [src/lib/tab.ts:100-112](), [src/lib/tab.ts:117-148](), [src/lib/tab.ts:203-205](), [src/lib/components/content.svelte:1-66](), [src/lib/components/pane/pane.svelte:1-181](), [src/lib/components/pane/index.ts:7](), [src/lib/components/pane/header/header.svelte:1-11](), [src/lib/components/pane/header/item.svelte:1-138](), [src/lib/components/menu/menu.svelte:1-174](), [src/lib/components/crumb/crumb.svelte:1-74](), [src/lib/components/crumb/crumb.svelte:3-12]()

---

# Page: Pane Types

# Pane Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [src/lib/components/pane/class/class.svelte](src/lib/components/pane/class/class.svelte)
- [src/lib/components/pane/class/fields.svelte](src/lib/components/pane/class/fields.svelte)
- [src/lib/components/pane/class/methods.svelte](src/lib/components/pane/class/methods.svelte)
- [src/lib/components/pane/class/overview.svelte](src/lib/components/pane/class/overview.svelte)
- [src/lib/components/pane/class/pool.svelte](src/lib/components/pane/class/pool.svelte)
- [src/lib/components/pane/dump/table_cell.svelte](src/lib/components/pane/dump/table_cell.svelte)
- [src/lib/components/pane/dump/table_header.svelte](src/lib/components/pane/dump/table_header.svelte)
- [src/lib/components/pane/flow/canvas.ts](src/lib/components/pane/flow/canvas.ts)
- [src/lib/components/pane/flow/flow.svelte](src/lib/components/pane/flow/flow.svelte)
- [src/lib/components/pane/flow/graph.ts](src/lib/components/pane/flow/graph.ts)
- [src/lib/components/pane/flow/menu.svelte](src/lib/components/pane/flow/menu.svelte)
- [src/lib/components/pane/image/image.svelte](src/lib/components/pane/image/image.svelte)
- [src/lib/components/pane/image/menu_button.svelte](src/lib/components/pane/image/menu_button.svelte)
- [src/lib/components/pane/playground/playground.svelte](src/lib/components/pane/playground/playground.svelte)
- [src/lib/components/pane/playground/repl.ts](src/lib/components/pane/playground/repl.ts)
- [src/lib/components/pane/playground/result.svelte](src/lib/components/pane/playground/result.svelte)
- [src/lib/components/pane/script.svelte](src/lib/components/pane/script.svelte)
- [src/lib/components/pane/tree/menu.svelte](src/lib/components/pane/tree/menu.svelte)
- [src/lib/components/pane/tree/node.svelte](src/lib/components/pane/tree/node.svelte)
- [src/lib/components/pane/tree/tree.svelte](src/lib/components/pane/tree/tree.svelte)
- [src/lib/components/pane/welcome/welcome.svelte](src/lib/components/pane/welcome/welcome.svelte)
- [src/main.css](src/main.css)

</details>



This page catalogs the various pane types available in Slicer, detailing their purpose, implementation, and key components. Panes are the primary content display areas within the Slicer UI, each designed to present specific types of data or functionality.

## Project Tree Pane

The Project Tree pane (`src/lib/components/pane/tree/tree.svelte`[]) provides a hierarchical view of all loaded entries in the workspace. It allows users to navigate through files and directories, open entries in other panes, and perform file-system-like operations.

### Structure and Data Flow

The `tree.svelte` component is responsible for rendering the project tree. It receives a list of `entries` and an `handler` (event handler) as props [src/lib/components/pane/tree/tree.svelte:15]().

1.  **Root Node Construction**: A `$derived` block computes the `root` node of the tree [src/lib/components/pane/tree/tree.svelte:58-115](). This process involves:
    *   Grouping class entries by their names to handle duplicates [src/lib/components/pane/tree/tree.svelte:61-64]().
    *   Iterating through all `entries` and building a tree structure based on their names (paths) [src/lib/components/pane/tree/tree.svelte:65-108]().
    *   In "package" mode (`$projectMode`), non-class entries are skipped, and class names are used for tree construction [src/lib/components/pane/tree/tree.svelte:67-77]().
    *   Nodes are created with unique IDs, labels, and references to their corresponding `Entry` objects [src/lib/components/pane/tree/tree.svelte:96-107]().
2.  **Node Sorting**: After construction, nodes are sorted so that non-leaf nodes (directories) appear before leaf nodes (files) [src/lib/components/pane/tree/tree.svelte:110]().
3.  **Single-Child Directory Collapse**: The `collapseSingleChildDirs` function recursively collapses directories that contain only a single child directory, merging their labels for a more compact view [src/lib/components/pane/tree/tree.svelte:17-40](). It also converts valid Java package paths to package notation in "package" mode [src/lib/components/pane/tree/tree.svelte:31-37]().
4.  **Rendering**: The tree is rendered using recursive `TreeNode` components (`src/lib/components/pane/tree/node.svelte`[]) [src/lib/components/pane/tree/tree.svelte:147-158](). Each `TreeNode` can be expanded or collapsed [src/lib/components/pane/tree/node.svelte:59]().
5.  **Context Menu**: Right-clicking on a node opens a `NodeMenu` (`src/lib/components/pane/tree/menu.svelte`[]) [src/lib/components/pane/tree/tree.svelte:176-178](), allowing actions like opening the entry in different pane types, viewing properties, exporting, or deleting [src/lib/components/pane/tree/menu.svelte:53-124]().
6.  **Drag and Drop**: The pane supports drag-and-drop functionality to add new files to the workspace [src/lib/components/pane/tree/tree.svelte:123-132]().

### Project Mode

The project tree can display entries in different modes, controlled by the `$projectMode` Svelte store [src/lib/components/pane/tree/tree.svelte:180]().
*   **Default Mode**: Displays entries as they are in the loaded archive/filesystem.
*   **Package Mode**: Organizes `.class` files into Java package structures, collapsing common prefixes.

### Diagram: Project Tree Pane Data Flow

```mermaid
graph TD
    A[User Interaction] --> B{tree.svelte};
    B -- "entries: Entry[]" --> C[Root Node Construction];
    C -- "root: Node" --> D[collapseSingleChildDirs];
    D -- "processed root" --> E[TreeNode (recursive rendering)];
    E -- "onmenu event" --> F[NodeMenu];
    F -- "handler.open/export/delete" --> G[EventHandler];
    B -- "ondrop event" --> H[handleDrop];
    H -- "handler.add(files)" --> G;
    B -- "$projectMode change" --> C;
    G -- "updates entries" --> B;

    subgraph "src/lib/components/pane/tree/"
        B[tree.svelte]
        E[TreeNode (recursive rendering)]
        F[NodeMenu]
    end
    subgraph "src/lib/workspace"
        G[EventHandler]
    end
```
Sources: [src/lib/components/pane/tree/tree.svelte](), [src/lib/components/pane/tree/node.svelte](), [src/lib/components/pane/tree/menu.svelte]()

## Class/Structure Pane

The Class/Structure pane (`src/lib/components/pane/class/class.svelte`[]) provides a detailed view of Java class files. It is divided into several sub-panes: Overview, Fields, Methods, and Constant Pool.

### Overview Tab

The Overview tab (`src/lib/components/pane/class/overview.svelte`[]) displays general information about the class:
*   Magic number, minor and major versions [src/lib/components/pane/class/overview.svelte:49-78]().
*   Class name, modifiers, superclass, and implemented interfaces [src/lib/components/pane/class/overview.svelte:80-110]().
*   Permitted subclasses (for sealed classes), generic signature, and source file name if available [src/lib/components/pane/class/overview.svelte:112-133]().
This information is extracted directly from the `ClassNode` object [src/lib/components/pane/class/overview.svelte:26]().

### Fields Tab

The Fields tab (`src/lib/components/pane/class/fields.svelte`[]) lists all fields defined in the class:
*   Index, modifiers, type, and name of each field [src/lib/components/pane/class/fields.svelte:28-41]().
*   Uses `formatMod` from `@katana-project/asm/analysis/disasm` to display human-readable modifiers [src/lib/components/pane/class/fields.svelte:25]().

### Methods Tab

The Methods tab (`src/lib/components/pane/class/methods.svelte`[]) lists all methods defined in the class:
*   Index, modifiers, name, and type (signature) of each method [src/lib/components/pane/class/methods.svelte:38-53]().
*   Provides a dropdown menu for each method to open it in the Code pane (disassembly) or Graph pane (control flow graph) [src/lib/components/pane/class/methods.svelte:55-78]().
*   Uses `memberEntry` to create an `Entry` for the specific method when opening it in another pane [src/lib/components/pane/class/methods.svelte:67,73]().

### Constant Pool Tab

The Constant Pool tab (`src/lib/components/pane/class/pool.svelte`[]) displays the class's constant pool entries.

### Diagram: Class Pane Structure

```mermaid
graph TD
    A[Class Pane (class.svelte)] --> B[Overview Tab (overview.svelte)];
    A --> C[Fields Tab (fields.svelte)];
    A --> D[Methods Tab (methods.svelte)];
    A --> E[Constant Pool Tab (pool.svelte)];

    B -- "node: ClassNode" --> B1[Magic, Version, Name, Modifiers, Super, Interfaces, etc.];
    C -- "node.fields" --> C1[Index, Modifiers, Type, Name];
    D -- "node.methods" --> D1[Index, Modifiers, Name, Type];
    D1 -- "Open in Code Pane" --> D2[handler.open(memberEntry, TabType.CODE)];
    D1 -- "Open in Graph Pane" --> D3[handler.open(memberEntry, TabType.GRAPH)];
    E -- "node.pool" --> E1[Constant Pool Entries];
```
Sources: [src/lib/components/pane/class/class.svelte](), [src/lib/components/pane/class/overview.svelte](), [src/lib/components/pane/class/fields.svelte](), [src/lib/components/pane/class/methods.svelte](), [src/lib/components/pane/class/pool.svelte]()

## Image Pane

The Image pane (`src/lib/components/pane/image/image.svelte`[]) is designed to display image files. It provides basic image viewing functionalities like zooming, panning, and smoothing control.

### Functionality

1.  **Image Loading**: The pane asynchronously loads the image `Blob` from the `entry.data` and converts it to a data URL for display [src/lib/components/pane/image/image.svelte:111]().
2.  **Zoom and Pan**:
    *   **Zoom**: Uses a Svelte `Tween` for smooth scaling (`scale` variable) [src/lib/components/pane/image/image.svelte:78](). Zooming can be done via buttons (`ZoomIn`, `ZoomOut`) or mouse wheel [src/lib/components/pane/image/image.svelte:118-119,152]().
    *   **Pan**: Uses `Tween`s for `offsetX` and `offsetY` [src/lib/components/pane/image/image.svelte:19-20](). Panning is implemented using pointer events (`handlePointerDown`, `handlePointerMove`, `handlePointerUp`) to track centroid changes for multi-touch/multi-pointer panning [src/lib/components/pane/image/image.svelte:49-76]().
3.  **Reset View**: A "Fullscreen" button resets the zoom and pan to their initial states [src/lib/components/pane/image/image.svelte:89-93,117]().
4.  **Image Smoothing**:
    *   Controls image rendering quality (`image-rendering-auto` vs. `image-rendering-pixelated`) [src/lib/components/pane/image/image.svelte:166]().
    *   Options include "on", "off", and "auto" [src/lib/components/pane/image/image.svelte:122-138]().
    *   "Auto" mode dynamically disables smoothing for small images (e.g., pixel art) based on their natural dimensions [src/lib/components/pane/image/image.svelte:100-108]().
5.  **Information Display**: Shows image dimensions, format, and file size [src/lib/components/pane/image/image.svelte:141-143]().

### Styling

The `main.css` file defines utility classes for image rendering:
*   `image-rendering-auto`: `image-rendering: auto;` [src/main.css:41-43]()
*   `image-rendering-pixelated`: `image-rendering: pixelated;` [src/main.css:45-47]()
These are applied conditionally based on the `smoothing` state [src/lib/components/pane/image/image.svelte:166]().

Sources: [src/lib/components/pane/image/image.svelte](), [src/main.css]()

## Media Pane

The Media pane (`src/lib/components/pane/media/media.svelte`[]) is a placeholder for displaying various media types. Its implementation is not detailed in the provided snippets, but it is listed as an option in the Project Tree context menu [src/lib/components/pane/tree/menu.svelte:68]().

Sources: [src/lib/components/pane/tree/menu.svelte]()

## Dump Pane

The Dump pane (`src/lib/components/pane/dump/dump.svelte`[]) is designed to display heap dump files, specifically HPROF format. It provides a structured view of the heap contents.

### Components

*   `table_header.svelte`: Renders the header for the dump table [src/lib/components/pane/dump/table_header.svelte]().
*   `table_cell.svelte`: Renders individual cells within the dump table [src/lib/components/pane/dump/table_cell.svelte]().

The Dump pane is accessible via the Project Tree context menu [src/lib/components/pane/tree/menu.svelte:90]().

Sources: [src/lib/components/pane/dump/table_header.svelte](), [src/lib/components/pane/dump/table_cell.svelte](), [src/lib/components/pane/tree/menu.svelte]()

## Playground Pane

The Playground pane (`src/lib/components/pane/playground/playground.svelte`[]) provides an interactive environment for executing scripts or code snippets. It typically includes a code editor and a display area for results.

### Components

*   `repl.ts`: Likely contains the core logic for the Read-Eval-Print Loop (REPL) functionality [src/lib/components/pane/playground/repl.ts]().
*   `result.svelte`: Renders the output or results of the executed code [src/lib/components/pane/playground/result.svelte]().

Sources: [src/lib/components/pane/playground/playground.svelte](), [src/lib/components/pane/playground/repl.ts](), [src/lib/components/pane/playground/result.svelte]()

## Logging Pane

The Logging pane (`src/lib/components/pane/logging/logging.svelte`[]) displays application logs, providing insights into background operations, errors, and other system messages.

Sources: [src/lib/components/pane/logging/logging.svelte]()

## Welcome Pane

The Welcome pane (`src/lib/components/pane/welcome/welcome.svelte`[]) is the initial view presented to the user when no files are loaded or when the application starts. It offers quick access to common actions and customization options.

### Features

1.  **Get Started**: Buttons to "Open" (load files) or "Add" (add files to existing workspace) [src/lib/components/pane/welcome/welcome.svelte:32-39](). These actions trigger `handler.load()` and `handler.add()` respectively.
2.  **Help**: Links to documentation, JVM specification, GitHub repository, and sponsorship page [src/lib/components/pane/welcome/welcome.svelte:42-74]().
3.  **Customize**:
    *   **Theme Selection**: Allows users to switch between "system", "dark", and "light" themes using `mode-watcher` [src/lib/components/pane/welcome/welcome.svelte:80-96]().
    *   **Color Palette**: Provides a selection of predefined color themes (`themes` from `$lib/theme`) [src/lib/components/pane/welcome/welcome.svelte:97-111]().
4.  **Tips**: Displays a rotating set of helpful tips, which can be cycled by clicking on them [src/lib/components/pane/welcome/welcome.svelte:119-124](). The tips are loaded from `tls("pane.welcome.tips")` [src/lib/components/pane/welcome/welcome.svelte:14]().

Sources: [src/lib/components/pane/welcome/welcome.svelte]()

## Script Pane

The Script pane (`src/lib/components/pane/script.svelte`[]) is used for managing and interacting with user-defined scripts. It likely provides an interface to load, edit, execute, and debug scripts that extend Slicer's functionality.

Sources: [src/lib/components/pane/script.svelte]()

## Graph Pane

The Graph pane (`src/lib/components/pane/flow/flow.svelte`[]) visualizes various graph structures related to Java bytecode, such as Control Flow Graphs (CFG), Call Graphs, and Class Hierarchy Graphs. It leverages `SvelteFlow` for rendering.

### Graph Types

The pane supports three main types of graphs, defined by `GraphType` enum [src/lib/components/pane/flow/graph.ts:14-18]():
*   `CONTROL_FLOW`: Visualizes the execution flow within a method.
*   `CALL`: Shows method call relationships.
*   `HIERARCHY`: Displays class inheritance and interface implementation relationships.

The `graphType` is derived based on whether a `member` (method) is selected; if so, it defaults to `CONTROL_FLOW`, otherwise `HIERARCHY` [src/lib/components/pane/flow/flow.svelte:54]().

### Graph Computation

The `computeGraph` function [src/lib/components/pane/flow/flow.svelte:57-80]() is responsible for generating nodes and edges for the selected graph type:
*   **Hierarchy Graph**: `computeHierarchyGraph(node, inheritanceGraph, showSubtypes, handler)` [src/lib/components/pane/flow/graph.ts:309-370]()
*   **Call Graph**: `computeCallGraph(await createCallGraph(methodEntry, actualClasses), handler)` [src/lib/components/pane/flow/graph.ts:230-307]()
*   **Control Flow Graph**: `computeControlFlowGraph(node, member, showHandlerEdges)` [src/lib/components/pane/flow/graph.ts:79-184]()

These functions utilize `ELK` (Eclipse Layout Kernel) for graph layout [src/lib/components/pane/flow/graph.ts:77]().

### Rendering

The graph is rendered using `SvelteFlow` [src/lib/components/pane/flow/flow.svelte:91-129]().
*   **Node Types**: Custom Svelte components are used for different node types: `ControlFlowNode`, `HierarchyNode`, `CallNode` [src/lib/components/pane/flow/flow.svelte:102]().
*   **Edge Types**: `FlowEdge` is used for rendering edges [src/lib/components/pane/flow/flow.svelte:103]().
*   **Controls**: Provides interactive controls for zooming, panning, and specific graph options (e.g., `showHandlerEdges` for CFG, `showSubtypes` for Hierarchy) [src/lib/components/pane/flow/flow.svelte:106-127]().

### Context Menu

A `FlowMenu` (`src/lib/components/pane/flow/menu.svelte`[]) provides options like exporting the graph as SVG, PNG, or JPEG [src/lib/components/pane/flow/flow.svelte:132](). The export functionality uses `html-to-image` to convert the SvelteFlow viewport to an image [src/lib/components/pane/flow/menu.svelte:51-72]().

### Diagram: Graph Pane Data Flow

```mermaid
graph TD
    A[User Interaction] --> B{flow.svelte};
    B -- "tab.entry, member selection" --> C{computeGraph};
    C -- "GraphType.HIERARCHY" --> D[computeHierarchyGraph];
    C -- "GraphType.CALL" --> E[computeCallGraph];
    C -- "GraphType.CONTROL_FLOW" --> F[computeControlFlowGraph];

    D -- "inheritanceGraph" --> D1[ELK Layout];
    E -- "createCallGraph" --> E1[ELK Layout];
    F -- "CodeAttribute" --> F1[ELK Layout];

    D1 --> G[Nodes, Edges];
    E1 --> G;
    F1 --> G;

    G --> H[SvelteFlow Rendering];
    H -- "nodeTypes: ControlFlowNode, HierarchyNode, CallNode" --> H1[Custom Node Components];
    H -- "edgeTypes: FlowEdge" --> H2[Custom Edge Component];
    H -- "Controls" --> H3[Interactive Graph Options];

    B -- "Right-click" --> I[FlowMenu];
    I -- "Export Image (SVG/PNG/JPEG)" --> J[html-to-image];

    subgraph "src/lib/components/pane/flow/"
        B[flow.svelte]
        C{computeGraph}
        D[computeHierarchyGraph]
        E[computeCallGraph]
        F[computeControlFlowGraph]
        I[FlowMenu]
    end
    subgraph "src/lib/components/pane/flow/nodes/"
        H1[Custom Node Components]
    end
    subgraph "src/lib/components/pane/flow/"
        H2[Custom Edge Component]
    end
    subgraph "External Libraries"
        D1, E1, F1[ELK Layout]
        H[SvelteFlow Rendering]
        J[html-to-image]
    end
```
Sources: [src/lib/components/pane/flow/flow.svelte](), [src/lib/components/pane/flow/graph.ts](), [src/lib/components/pane/flow/menu.svelte]()

---

# Page: Menus, Command Palette & Shortcuts

# Menus, Command Palette & Shortcuts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [script/index.d.ts](script/index.d.ts)
- [src/lib/components/command.svelte](src/lib/components/command.svelte)
- [src/lib/components/dialog/properties.svelte](src/lib/components/dialog/properties.svelte)
- [src/lib/components/editor/search.svelte](src/lib/components/editor/search.svelte)
- [src/lib/components/menu/export_all.svelte](src/lib/components/menu/export_all.svelte)
- [src/lib/components/menu/menu.svelte](src/lib/components/menu/menu.svelte)
- [src/lib/components/menu/pane_button.svelte](src/lib/components/menu/pane_button.svelte)
- [src/lib/components/menu/shortcut.svelte](src/lib/components/menu/shortcut.svelte)
- [src/lib/components/pane/code/usage.svelte](src/lib/components/pane/code/usage.svelte)
- [src/lib/components/pane/code/usages.svelte](src/lib/components/pane/code/usages.svelte)
- [src/lib/components/pane/menu.svelte](src/lib/components/pane/menu.svelte)
- [src/lib/shortcut.ts](src/lib/shortcut.ts)
- [src/lib/state.ts](src/lib/state.ts)
- [src/lib/tab.ts](src/lib/tab.ts)
- [src/lib/workspace/data.ts](src/lib/workspace/data.ts)
- [src/locale/cs.json](src/locale/cs.json)
- [src/locale/de.json](src/locale/de.json)
- [src/locale/es.json](src/locale/es.json)

</details>



This page details the implementation of the user interface elements related to navigation and command execution in slicer. This includes the main menubar, context-sensitive export menus, pane-specific action buttons, the global command palette, and the keyboard shortcut registry.

## Menubar Structure

The main menubar is implemented in `src/lib/components/menu/menu.svelte` and provides top-level application controls and access to various features. It uses shadcn-svelte components like `Menubar`, `MenubarMenu`, `MenubarTrigger`, `MenubarContent`, `MenubarItem`, `MenubarSub`, `MenubarSubTrigger`, `MenubarSubContent`, `MenubarSeparator`, `MenubarCheckboxItem`, and `MenubarRadioGroup`/`MenubarRadioItem` [src/lib/components/menu/menu.svelte:25-37]().

The menubar is dynamically populated based on application state and available scripts. The primary menus are:

*   **slicer (Root Menu)**: Contains application-level actions like "About", "Documentation", "Theme" (color and radius selection), and "Preferences" [src/lib/components/menu/menu.svelte:150-209](). Theme settings (`themeColor`, `themeRadius`) are persisted using Svelte stores [src/lib/state.ts:32-33]().
*   **File**: Actions related to workspace management, such as "Open", "Add", "Add from URL", "Clear All", "Export All", "Export Classes", "Close", and "Export" [src/lib/components/menu/menu.svelte:211-280](). These actions typically invoke methods on the `EventHandler` [src/lib/components/menu/menu.svelte:75]().
*   **View**: Options to change the interpretation of the currently active entry, such as "Properties", "Code", "Class", "Graph", and "Encoding" [src/lib/components/menu/menu.svelte:282-330]().
*   **Analysis**: Contains tools for code analysis, including "Search" and "Transformers" [src/lib/components/menu/menu.svelte:332-360](). Transformers can be toggled on/off and their state is managed by the `analysisTransformers` store [src/lib/state.ts:60]().
*   **Mapping**: Functionality for loading, clearing, and exporting deobfuscation mappings [src/lib/components/menu/menu.svelte:362-400]().
*   **Scripts**: Manages loaded scripts, allowing import from URL, file, or clipboard, and providing controls for individual scripts (enable/disable, info, reload, delete) [src/lib/components/menu/menu.svelte:402-460](). Scripts can also inject their own menu items.

### Script-Injected Menus

Scripts can extend the menubar by defining `Option` objects in their `script/index.d.ts` [script/index.d.ts:31-62]() interface. These options specify their `position` using translation keys (e.g., `"menu.file"`, `"menu.analysis"`) or custom strings. If a script specifies a `position` that is not one of the `KNOWN_MENUS` [src/lib/components/menu/menu.svelte:121-128](), a new top-level menu will be created for it [src/lib/components/menu/menu.svelte:130-144](). The `InjectedScriptMenu` component [src/lib/components/menu/script/injected.svelte]() handles rendering these dynamic menu items.

### Menubar Component Diagram

```mermaid
graph TD
    A[menu.svelte] --> B{Menubar};
    B --> C[MenubarMenu "slicer"];
    B --> D[MenubarMenu "File"];
    B --> E[MenubarMenu "View"];
    B --> F[MenubarMenu "Analysis"];
    B --> G[MenubarMenu "Mapping"];
    B --> H[MenubarMenu "Scripts"];
    B --> I[Dynamic Menus];

    C --> C1[AboutDialog];
    C --> C2[Docs Link];
    C --> C3[Theme Submenu];
    C3 --> C3a[Theme Color RadioGroup];
    C3 --> C3b[Theme Radius RadioGroup];
    C --> C4[Preferences Item];

    D --> D1[LoadExternalDialog];
    D --> D2[ClearDialog];
    D --> D3[ExportAllMenubarSubContent];
    D --> D4[Export Item];

    E --> E1[PropertiesDialog];
    E --> E2[Tab Type Items];
    E --> E3[Encoding RadioGroup];

    F --> F1[Search Item];
    F --> F2[Transformers Submenu];
    F2 --> F2a[Transformer CheckboxItems];

    G --> G1[LoadMappingsDialog];
    G --> G2[ExportMappingsDialog];

    H --> H1[ScriptLoadDialog];
    H --> H2[ScriptLoadFileDialog];
    H --> H3[ScriptMenu];
    H --> H4[InjectedScriptMenu];

    I --> I1[Script-defined Menus];

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fff,stroke:#333,stroke-width:1px
    style F fill:#fff,stroke:#333,stroke-width:1px
    style G fill:#fff,stroke:#333,stroke-width:1px
    style H fill:#fff,stroke:#333,stroke-width:1px
    style I fill:#fff,stroke:#333,stroke-width:1px
```
Sources:
* `src/lib/components/menu/menu.svelte`
* `src/lib/state.ts`
* `script/index.d.ts`
* `src/locale/cs.json`
* `src/locale/es.json`
* `src/locale/de.json`

## Export Menus

The "Export All" functionality is handled by `src/lib/components/menu/export_all.svelte`. This component provides options to export all entries in their raw format or as disassembler output.

*   **Export Raw**: Exports the original files as they were loaded into the workspace. This uses the `handler.export` method with the `raw` flag set to `true` [src/lib/components/menu/export_all.svelte:30-32]().
*   **Export Disassembler Output**: Exports the disassembled output of all class entries. This involves iterating through class entries, disassembling them using the selected disassembler, and then packaging the results into a ZIP file [src/lib/components/menu/export_all.svelte:34-48](). The `download` utility function from `src/lib/workspace/data.ts` is used to create the ZIP archive [src/lib/workspace/data.ts:180-197]().

## Pane Buttons

Each pane header includes a set of buttons for common actions related to that pane. These are rendered by `src/lib/components/menu/pane_button.svelte`. These buttons typically allow opening new tabs within the pane or toggling the visibility of certain UI elements. For example, the "Project" pane might have buttons to switch between file and package view modes, while the "Code" pane might have buttons for searching within the editor or showing usages.

The `PaneButton` component takes an `icon`, `label`, and an `onclick` handler. It also supports a `shortcut` prop to display associated keyboard shortcuts [src/lib/components/menu/pane_button.svelte:1-20]().

## Command Palette

The command palette provides a quick way to access various commands and search for workspace entries. It is implemented in `src/lib/components/command.svelte`.

The command palette is triggered by a double-tap of the `Shift` key [src/lib/components/command.svelte:101-108](). It uses the `CommandDialog` component from shadcn-svelte [src/lib/components/command.svelte:116]().

Key features:

*   **Global Commands**: When `searchWorkspace` is `false`, the palette lists general application commands and allows opening various tab types [src/lib/components/command.svelte:180-195]().
*   **Workspace Search**: When `searchWorkspace` is `true`, the palette switches to searching for entries within the current workspace.
    *   **Filtering**: Entries are filtered based on their name or, for class entries, their pretty internal name [src/lib/components/command.svelte:75-84]().
    *   **Sorting**: Search results can be sorted by "name", "size", or "last-modified" [src/lib/components/command.svelte:133-153](). The sort direction ("asc", "desc", "auto") can also be configured [src/lib/components/command.svelte:156-172](). These preferences are persisted in `commandWorkspaceSearchSort` and `commandWorkspaceSearchSortDir` Svelte stores [src/lib/state.ts:35-39]().
    *   **Debouncing**: The search input is debounced to improve performance [src/lib/components/command.svelte:92-95]().
    *   **Virtual List**: `virtua/svelte`'s `VList` component is used to efficiently render potentially large lists of search results [src/lib/components/command.svelte:200]().

### Command Palette Workflow

```mermaid
graph TD
    A[User double-taps Shift] --> B{CommandDialog opens};
    B --> C[CommandInput];
    C -- User types --> D{Search Term};

    subgraph Command Mode
        D -- No workspace search --> E[Filter global commands];
        E --> F[Display CommandList of global actions];
        F -- User selects command --> G[Execute handler action or open tab];
    end

    subgraph Workspace Search Mode
        B -- User clicks "Search Workspace" button --> H{searchWorkspace = true};
        H --> I[Filter workspace entries];
        I -- Filtered entries --> J[Rank entries based on sort mode];
        J -- Sorted entries --> K[Display VList of entries];
        K -- User selects entry --> L[Open entry in new tab];
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fff,stroke:#333,stroke-width:1px
    style F fill:#fff,stroke:#333,stroke-width:1px
    style G fill:#fff,stroke:#333,stroke-width:1px
    style H fill:#fff,stroke:#333,stroke-width:1px
    style I fill:#fff,stroke:#333,stroke-width:1px
    style J fill:#fff,stroke:#333,stroke-width:1px
    style K fill:#fff,stroke:#333,stroke-width:1px
    style L fill:#fff,stroke:#333,stroke-width:1px
```
Sources:
* `src/lib/components/command.svelte`
* `src/lib/state.ts`

## Keyboard Shortcut Registry

Keyboard shortcuts are managed by `src/lib/shortcut.ts`. This module provides functions to register global keyboard listeners and format shortcut displays.

### Shortcut Registration

The `register()` function [src/lib/shortcut.ts:42-59]() sets up global `keydown` event listeners for predefined shortcuts:

*   `Ctrl+Shift+O`: Add file to workspace (`handler.add()`) [src/lib/shortcut.ts:46]()
*   `Ctrl+O`: Open file (`handler.load()`) [src/lib/shortcut.ts:47]()
*   `Ctrl+Alt+W`: Close current tab (`handler.close()`) [src/lib/shortcut.ts:48]()
*   `Ctrl+E`: Export current entry (`handler.export()`) [src/lib/shortcut.ts:49]()
*   `Ctrl+Shift+F`: Open search pane (`handler.openUnscoped(TabType.SEARCH)`) [src/lib/shortcut.ts:50-55]()

Each shortcut listener prevents default browser behavior and event propagation [src/lib/shortcut.ts:31-32](). The `listen` function [src/lib/shortcut.ts:17-40]() handles modifier key checks (Ctrl/Cmd, Shift, Alt) and ensures the correct key is pressed. It also accounts for OS differences, mapping `Ctrl` to `Meta` (Command) on macOS [src/lib/shortcut.ts:20]().

### Shortcut Formatting

The `format()` function [src/lib/shortcut.ts:61-79]() converts a key and modifier bitmask into a human-readable string representation. It has a special `formatMac()` function [src/lib/shortcut.ts:81-94]() to display macOS-specific symbols for modifiers (e.g., `⌘` for Command, `⌥` for Option, `⇧` for Shift).

The `Shortcut` Svelte component (`src/lib/components/menu/shortcut.svelte`) uses this formatting utility to display shortcuts next to menu items.

### Shortcut System Diagram

```mermaid
graph TD
    A[User presses keys] --> B(window.addEventListener("keydown"));
    B --> C{Shortcut Registry (register())};

    subgraph listen(key, mod, callback)
        C --> D{Check key match};
        C --> E{Check Modifier.CTRL (Ctrl/Cmd)};
        C --> F{Check Modifier.SHIFT};
        C --> G{Check Modifier.ALT};
    end

    D & E & F & G -- All checks pass --> H[e.preventDefault(), e.stopPropagation()];
    H --> I[Execute ShortcutCallback];

    I -- Example: Ctrl+O --> J[EventHandler.load()];
    I -- Example: Ctrl+Shift+F --> K[EventHandler.openUnscoped(TabType.SEARCH)];

    L[format(key, mod)] --> M{isMac?};
    M -- Yes --> N[formatMac(key, mod)];
    M -- No --> O[formatWindowsLinux(key, mod)];
    N & O --> P[Display formatted shortcut in UI];

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fff,stroke:#333,stroke-width:1px
    style F fill:#fff,stroke:#333,stroke:#333,stroke-width:1px
    style G fill:#fff,stroke:#333,stroke:#333,stroke-width:1px
    style H fill:#fff,stroke:#333,stroke-width:1px
    style I fill:#fff,stroke:#333,stroke-width:1px
    style J fill:#fff,stroke:#333,stroke-width:1px
    style K fill:#fff,stroke:#333,stroke-width:1px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:1px
    style N fill:#fff,stroke:#333,stroke-width:1px
    style O fill:#fff,stroke:#333,stroke-width:1px
    style P fill:#fff,stroke:#333,stroke-width:1px
```
Sources:
* `src/lib/shortcut.ts`
* `src/lib/components/menu/shortcut.svelte`

---

# Page: Dialogs & Preferences

# Dialogs & Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/dialog/clear.svelte](src/lib/components/dialog/clear.svelte)
- [src/lib/components/dialog/delete.svelte](src/lib/components/dialog/delete.svelte)
- [src/lib/components/dialog/index.ts](src/lib/components/dialog/index.ts)
- [src/lib/components/dialog/load_external.svelte](src/lib/components/dialog/load_external.svelte)
- [src/lib/components/dialog/load_mappings.svelte](src/lib/components/dialog/load_mappings.svelte)
- [src/lib/components/dialog/load_mappings_file.svelte](src/lib/components/dialog/load_mappings_file.svelte)
- [src/lib/components/dialog/prefs_clear.svelte](src/lib/components/dialog/prefs_clear.svelte)
- [src/lib/components/dialog/script.svelte](src/lib/components/dialog/script.svelte)
- [src/lib/components/dialog/script_delete.svelte](src/lib/components/dialog/script_delete.svelte)
- [src/lib/components/dialog/script_load.svelte](src/lib/components/dialog/script_load.svelte)
- [src/lib/components/dialog/script_load_file.svelte](src/lib/components/dialog/script_load_file.svelte)
- [src/lib/components/dialog/script_load_share.svelte](src/lib/components/dialog/script_load_share.svelte)
- [src/lib/components/editor/editor.svelte](src/lib/components/editor/editor.svelte)
- [src/lib/components/menu/script/menu.svelte](src/lib/components/menu/script/menu.svelte)
- [src/lib/components/menu/script/option.svelte](src/lib/components/menu/script/option.svelte)
- [src/lib/components/pane/code/menu.svelte](src/lib/components/pane/code/menu.svelte)
- [src/lib/components/pane/logging/logging.svelte](src/lib/components/pane/logging/logging.svelte)
- [src/lib/components/pane/prefs/label.svelte](src/lib/components/pane/prefs/label.svelte)
- [src/lib/components/pane/prefs/prefs.svelte](src/lib/components/pane/prefs/prefs.svelte)
- [src/lib/components/pane/prefs/section.svelte](src/lib/components/pane/prefs/section.svelte)
- [src/lib/components/pane/prefs/sections/analysis.svelte](src/lib/components/pane/prefs/sections/analysis.svelte)
- [src/lib/components/pane/prefs/sections/editor.svelte](src/lib/components/pane/prefs/sections/editor.svelte)
- [src/lib/components/pane/prefs/sections/general.svelte](src/lib/components/pane/prefs/sections/general.svelte)
- [src/lib/components/pane/prefs/sections/interp.svelte](src/lib/components/pane/prefs/sections/interp.svelte)
- [src/lib/components/pane/prefs/sections/workspace.svelte](src/lib/components/pane/prefs/sections/workspace.svelte)

</details>



This page details the implementation of modal dialogs and the preferences pane within the Slicer application. It covers the registry of various dialogs, their individual functionalities (loading, clearing, deleting, properties, script management, and mappings), and the structure of the preferences pane with its distinct sections.

## Dialog Registry and Usage

Slicer utilizes a centralized approach for managing modal dialogs, primarily through the `svelte-modals` library. Dialog components are defined as Svelte components and then imported and exposed via `src/lib/components/dialog/index.ts` for easy access throughout the application.

### Common Dialogs

The `src/lib/components/dialog/index.ts` file serves as the main registry for all application-wide dialogs.

```typescript
// src/lib/components/dialog/index.ts
import AboutDialog from "./about.svelte";
import ClearDialog from "./clear.svelte";
import DeleteDialog from "./delete.svelte";
import ExportMappingsDialog from "./export_mappings.svelte";
import LoadExternalDialog from "./load_external.svelte";
import LoadMappingsDialog from "./load_mappings.svelte";
import LoadMappingsFileDialog from "./load_mappings_file.svelte";
import PrefsClearDialog from "./prefs_clear.svelte";
import PropertiesDialog from "./properties.svelte";
import ScriptDialog from "./script.svelte";
import ScriptDeleteDialog from "./script_delete.svelte";
import ScriptLoadDialog from "./script_load.svelte";
import ScriptLoadFileDialog from "./script_load_file.svelte";
import ScriptLoadShareDialog from "./script_load_share.svelte";

export {
    AboutDialog,
    ClearDialog,
    DeleteDialog,
    ExportMappingsDialog,
    LoadExternalDialog,
    LoadMappingsDialog,
    LoadMappingsFileDialog,
    PrefsClearDialog,
    PropertiesDialog,
    ScriptDeleteDialog,
    ScriptDialog,
    ScriptLoadDialog,
    ScriptLoadFileDialog,
    ScriptLoadShareDialog,
};
```
Sources: [src/lib/components/dialog/index.ts:1-31]()

These dialogs are typically opened using `modals.open(DialogComponent, props)` [src/lib/components/menu/script/menu.svelte:48]().

### Specific Dialog Implementations

#### Load Dialogs

Slicer provides several dialogs for loading various types of data:

*   **`LoadExternalDialog`**: Used for loading external files or URLs.
*   **`LoadMappingsDialog`**: Facilitates loading mappings from a remote URL [src/lib/components/dialog/load_mappings.svelte:1-65]().
    *   It takes a URL input and, upon confirmation, calls `handler.loadRemoteMappings(value0)` [src/lib/components/dialog/load_mappings.svelte:34]().
*   **`LoadMappingsFileDialog`**: For loading mappings from a local file.
*   **`ScriptLoadDialog`**: Allows loading a script from a URL [src/lib/components/dialog/script_load.svelte:1-69]().
    *   It includes an input for the script URL and a toggle to enable/disable the script immediately [src/lib/components/dialog/script_load.svelte:51-62](). The `loadScript` function validates the URL and calls `handler.addScript(value0, enabled)` [src/lib/components/dialog/script_load.svelte:35]().
*   **`ScriptLoadFileDialog`**: For loading scripts from a local file.
*   **`ScriptLoadShareDialog`**: A special dialog for handling scripts loaded via a shared URL, often from URL parameters [src/lib/components/dialog/script_load_share.svelte:1-57]().
    *   It presents the URL and asks the user to confirm whether to accept and enable the script. It calls `handler.addScript(url, enabled)` [src/lib/components/dialog/script_load_share.svelte:29]().

#### Clear Dialogs

*   **`ClearDialog`**: A general dialog for clearing workspace data.
*   **`PrefsClearDialog`**: Specifically for clearing preferences [src/lib/components/dialog/prefs_clear.svelte](). This dialog is invoked from the preferences pane [src/lib/components/pane/prefs/prefs.svelte:101]().

#### Delete Dialogs

*   **`DeleteDialog`**: A generic dialog for confirming deletion of items.
*   **`ScriptDeleteDialog`**: Used to confirm the deletion of a specific script [src/lib/components/dialog/script_delete.svelte](). This dialog is opened from the script menu [src/lib/components/menu/script/menu.svelte:60]().

#### Properties Dialogs

*   **`PropertiesDialog`**: Displays detailed properties of a selected item.

#### Script Dialogs

*   **`ScriptDialog`**: Shows detailed information about a loaded script, including its ID, name, description, and version, and displays its source code [src/lib/components/dialog/script.svelte:1-76]().
    *   The script's metadata is displayed in a table [src/lib/components/dialog/script.svelte:42-63]().
    *   The script's content is fetched asynchronously and displayed in a `textarea` [src/lib/components/dialog/script.svelte:67-74]().

#### Mappings Dialogs

*   **`ExportMappingsDialog`**: For exporting mappings.
*   **`LoadMappingsDialog`**: (As described above) for loading remote mappings.
*   **`LoadMappingsFileDialog`**: (As described above) for loading local mappings.

### Dialog Interaction Flow

The general flow for dialogs involves:
1.  A user action triggers `modals.open()` with the desired dialog component and its props.
2.  The dialog component receives `isOpen` and `close` props from `svelte-modals`.
3.  The dialog's UI is rendered, often using `AlertDialog` or `Dialog` components from `src/lib/components/ui/`.
4.  User interaction (e.g., clicking "Confirm" or "Cancel") calls the `close()` function and potentially triggers an `EventHandler` action.

```mermaid
graph TD
    A[User Action] --> B{modals.open(DialogComponent, props)};
    B --> C[DialogComponent Rendered];
    C -- bind:open={isOpen} --> D[Dialog Content Displayed];
    D -- User Interaction --> E{Handle Action};
    E -- Calls close() --> F[Dialog Closed];
    E -- Optional --> G[EventHandler Action Triggered];
```
**Diagram: General Dialog Interaction Flow**
Sources: [src/lib/components/dialog/script_load.svelte:40](), [src/lib/components/dialog/script_load_share.svelte:37](), [src/lib/components/dialog/script.svelte:35]()

## Preferences Pane

The preferences pane, implemented in `src/lib/components/pane/prefs/prefs.svelte`, provides a centralized location for users to configure various aspects of the Slicer application. It is structured into several sections, each managing a specific category of settings.

### Structure

The preferences pane is divided into logical sections, each represented by a Svelte component. These sections are defined in the `<script lang="ts" module>` block of `prefs.svelte` [src/lib/components/pane/prefs/prefs.svelte:1-26]().

```typescript
// src/lib/components/pane/prefs/prefs.svelte
type SectionID = "general" | "editor" | "workspace" | "analysis" | "interp";
interface Section {
    id: SectionID;
    icon: Icon;
    component: Component<PaneProps>;
}

const sections: Section[] = [
    { id: "general", icon: Settings, component: GeneralSection },
    { id: "editor", icon: Type, component: EditorSection },
    { id: "workspace", icon: FolderOpen, component: WorkspaceSection },
    { id: "analysis", icon: SquareActivity, component: AnalysisSection },
    { id: "interp", icon: SquareCode, component: InterpSection },
];
```
Sources: [src/lib/components/pane/prefs/prefs.svelte:13-26]()

Users can navigate between these sections using a sidebar with icon buttons [src/lib/components/pane/prefs/prefs.svelte:50-65]().

### Preferences Management

Preferences are managed using Svelte stores (e.g., `$interpHexRowBytes` [src/lib/components/pane/prefs/sections/interp.svelte:5], `$editorWrap` [src/lib/components/pane/prefs/sections/editor.svelte:4]). These stores are persisted, meaning their values are saved and loaded across sessions.

The preferences pane also includes functionality to:
*   **Export preferences**: Saves current preferences to a JSON file [src/lib/components/pane/prefs/prefs.svelte:68-78]().
*   **Import preferences**: Loads preferences from a JSON file [src/lib/components/pane/prefs/prefs.svelte:83-93]().
*   **Clear preferences**: Resets all preferences, typically via the `PrefsClearDialog` [src/lib/components/pane/prefs/prefs.svelte:98-102]().

```mermaid
graph TD
    A[Preferences Pane] --> B[Sidebar Navigation];
    B --> C1[General Section];
    B --> C2[Editor Section];
    B --> C3[Workspace Section];
    B --> C4[Analysis Section];
    B --> C5[Interpretation Section];

    C1 -- Manages --> D1[General Settings (e.g., theme)];
    C2 -- Manages --> D2[Editor Settings (e.g., font size, word wrap)];
    C3 -- Manages --> D3[Workspace Settings (e.g., encoding, unload prevention)];
    C4 -- Manages --> D4[Analysis Settings (e.g., worker pool)];
    C5 -- Manages --> D5[Interpretation Settings (e.g., hex view, disassembler options)];

    A -- Export Button --> E[Save Preferences to JSON];
    A -- Import Button --> F[Load Preferences from JSON];
    A -- Clear Button --> G[Open PrefsClearDialog];
```
**Diagram: Preferences Pane Structure and Functionality**
Sources: [src/lib/components/pane/prefs/prefs.svelte:13-26](), [src/lib/components/pane/prefs/prefs.svelte:68-102]()

### Preferences Sections

#### General Section

*   Component: `src/lib/components/pane/prefs/sections/general.svelte`
*   Manages general application settings.

#### Editor Section

*   Component: `src/lib/components/pane/prefs/sections/editor.svelte`
*   Controls settings related to the code editor:
    *   **Word Wrap**: Toggles line wrapping (`$editorWrap`) [src/lib/components/pane/prefs/sections/editor.svelte:13-16]().
    *   **Text Size**: Adjusts the font size of the editor (`$editorTextSize`) [src/lib/components/pane/prefs/sections/editor.svelte:17-26]().
    *   **Sync Text Size**: Synchronizes text size across multiple editor panes (`$editorTextSizeSync`) [src/lib/components/pane/prefs/sections/editor.svelte:27-32]().
    *   **Lock Text Size**: Prevents accidental changes to text size (`$editorTextSizeLock`) [src/lib/components/pane/prefs/sections/editor.svelte:33-38]().

#### Workspace Section

*   Component: `src/lib/components/pane/prefs/sections/workspace.svelte`
*   Manages settings related to the workspace and data loading:
    *   **Prevent Unload**: Prevents accidental unloading of the workspace (`$workspacePreventUnload`) [src/lib/components/pane/prefs/sections/workspace.svelte:20-25]().
    *   **File Encoding**: Sets the default encoding for files (`$workspaceEncoding`) [src/lib/components/pane/prefs/sections/workspace.svelte:26-42]().
    *   **Archive Encoding**: Sets the encoding for files within archives (`$workspaceArchiveEncoding`) [src/lib/components/pane/prefs/sections/workspace.svelte:43-59]().
    *   **Duplicate Handling**: Defines how duplicate entries are handled when loading archives (`$workspaceArchiveDuplicateHandling`) [src/lib/components/pane/prefs/sections/workspace.svelte:60-78]().

#### Analysis Section

*   Component: `src/lib/components/pane/prefs/sections/analysis.svelte`
*   Configures settings for the analysis engine.

#### Interpretation Section

*   Component: `src/lib/components/pane/prefs/sections/interp.svelte`
*   Manages settings for how data is interpreted and displayed:
    *   **Hex View Bytes Per Row**: Configures the number of bytes displayed per row in the hex viewer (`$interpHexRowBytes`) [src/lib/components/pane/prefs/sections/interp.svelte:61-67]().
    *   **Disassembler Cache**: Toggles caching for disassembler results (`$toolsDisasmCache`) [src/lib/components/pane/prefs/sections/interp.svelte:70-74]().
    *   **Disassembler Options**: Allows users to select a disassembler and configure its specific options (`$toolsDisasmOptions`) [src/lib/components/pane/prefs/sections/interp.svelte:75-169]().
        *   Users can add, edit, and remove key-value pairs for the selected disassembler's options.

The `Section` component (`src/lib/components/pane/prefs/section.svelte`) provides a consistent layout for each preference section, including a title and description. The `Label` component (`src/lib/components/pane/prefs/label.svelte`) is used for consistent labeling of individual preference items.

Sources: [src/lib/components/pane/prefs/sections/general.svelte](), [src/lib/components/pane/prefs/sections/editor.svelte:1-45](), [src/lib/components/pane/prefs/sections/workspace.svelte:1-79](), [src/lib/components/pane/prefs/sections/analysis.svelte](), [src/lib/components/pane/prefs/sections/interp.svelte:1-169]()

---

# Page: UI Component Library & Icons

# UI Component Library & Icons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/icon.svelte](src/lib/components/icon.svelte)
- [src/lib/components/icons/android.svelte](src/lib/components/icons/android.svelte)
- [src/lib/components/icons/github.svelte](src/lib/components/icons/github.svelte)
- [src/lib/components/icons/java/abstract.svelte](src/lib/components/icons/java/abstract.svelte)
- [src/lib/components/icons/java/annotation.svelte](src/lib/components/icons/java/annotation.svelte)
- [src/lib/components/icons/java/class.svelte](src/lib/components/icons/java/class.svelte)
- [src/lib/components/icons/java/enum.svelte](src/lib/components/icons/java/enum.svelte)
- [src/lib/components/icons/java/interface.svelte](src/lib/components/icons/java/interface.svelte)
- [src/lib/components/icons/java/record.svelte](src/lib/components/icons/java/record.svelte)
- [src/lib/components/icons/kotlin.svelte](src/lib/components/icons/kotlin.svelte)
- [src/lib/components/menu/script/injected.svelte](src/lib/components/menu/script/injected.svelte)
- [src/lib/components/ui/button/button.svelte](src/lib/components/ui/button/button.svelte)
- [src/lib/components/ui/command/command-item.svelte](src/lib/components/ui/command/command-item.svelte)
- [src/lib/components/ui/command/command.svelte](src/lib/components/ui/command/command.svelte)
- [src/lib/components/ui/data-table/data-table.svelte.ts](src/lib/components/ui/data-table/data-table.svelte.ts)
- [src/lib/components/ui/data-table/flex-render.svelte](src/lib/components/ui/data-table/flex-render.svelte)
- [src/lib/components/ui/dialog/dialog-content.svelte](src/lib/components/ui/dialog/dialog-content.svelte)
- [src/lib/components/ui/dialog/dialog-description.svelte](src/lib/components/ui/dialog/dialog-description.svelte)
- [src/lib/components/ui/dialog/dialog-footer.svelte](src/lib/components/ui/dialog/dialog-footer.svelte)
- [src/lib/components/ui/dialog/dialog-header.svelte](src/lib/components/ui/dialog/dialog-header.svelte)
- [src/lib/components/ui/dialog/dialog-overlay.svelte](src/lib/components/ui/dialog/dialog-overlay.svelte)
- [src/lib/components/ui/dialog/dialog-portal.svelte](src/lib/components/ui/dialog/dialog-portal.svelte)
- [src/lib/components/ui/dialog/dialog-title.svelte](src/lib/components/ui/dialog/dialog-title.svelte)
- [src/lib/components/ui/dialog/index.ts](src/lib/components/ui/dialog/index.ts)
- [src/lib/components/ui/dropdown-menu/dropdown-menu-checkbox-group.svelte](src/lib/components/ui/dropdown-menu/dropdown-menu-checkbox-group.svelte)
- [src/lib/components/ui/dropdown-menu/index.ts](src/lib/components/ui/dropdown-menu/index.ts)
- [src/lib/components/ui/input/input.svelte](src/lib/components/ui/input/input.svelte)
- [src/lib/components/ui/label/label.svelte](src/lib/components/ui/label/label.svelte)
- [src/lib/components/ui/menubar/menubar-item.svelte](src/lib/components/ui/menubar/menubar-item.svelte)
- [src/lib/components/ui/menubar/menubar-label.svelte](src/lib/components/ui/menubar/menubar-label.svelte)
- [src/lib/components/ui/menubar/menubar-shortcut.svelte](src/lib/components/ui/menubar/menubar-shortcut.svelte)
- [src/lib/components/ui/menubar/menubar-sub-content.svelte](src/lib/components/ui/menubar/menubar-sub-content.svelte)
- [src/lib/components/ui/menubar/menubar-trigger.svelte](src/lib/components/ui/menubar/menubar-trigger.svelte)
- [src/lib/components/ui/menubar/menubar.svelte](src/lib/components/ui/menubar/menubar.svelte)
- [src/lib/components/ui/select/index.ts](src/lib/components/ui/select/index.ts)
- [src/lib/components/ui/select/select-group-heading.svelte](src/lib/components/ui/select/select-group-heading.svelte)
- [src/lib/components/ui/select/select-trigger.svelte](src/lib/components/ui/select/select-trigger.svelte)
- [src/lib/components/ui/separator/separator.svelte](src/lib/components/ui/separator/separator.svelte)
- [src/lib/components/ui/sonner/sonner.svelte](src/lib/components/ui/sonner/sonner.svelte)
- [src/lib/components/ui/table/table-cell.svelte](src/lib/components/ui/table/table-cell.svelte)
- [src/lib/components/ui/table/table-head.svelte](src/lib/components/ui/table/table-head.svelte)
- [src/lib/components/ui/table/table-row.svelte](src/lib/components/ui/table/table-row.svelte)
- [src/lib/lang/parser/kotlin.ts](src/lib/lang/parser/kotlin.ts)
- [src/lib/lang/parser/properties.ts](src/lib/lang/parser/properties.ts)

</details>



This page details the UI component library used in Slicer, focusing on the integration of `shadcn-svelte` and `bits-ui` primitives, and the icon system, including specialized Java member icons. The Slicer UI leverages these libraries to provide a consistent and accessible user experience.

## UI Component Library

Slicer's user interface is built upon a component library primarily derived from `shadcn-svelte` and `bits-ui`. These libraries provide a set of unstyled, accessible primitives that are then styled using Tailwind CSS to match Slicer's design system. This approach allows for high customizability and ensures accessibility standards are met.

The core components are located in `src/lib/components/ui/` and include common UI elements such as:

*   **Button**: `src/lib/components/ui/button/button.svelte`
*   **Dialog**: `src/lib/components/ui/dialog/`
*   **Input**: `src/lib/components/ui/input/input.svelte`
*   **Command Palette**: `src/lib/components/ui/command/`
*   **Menubar**: `src/lib/components/ui/menubar/`
*   **Select**: `src/lib/components/ui/select/`
*   **Table**: `src/lib/components/ui/table/`
*   **Separator**: `src/lib/components/ui/separator/separator.svelte`
*   **Sonner (Toasts)**: `src/lib/components/ui/sonner/sonner.svelte`

### Implementation Details

Each component typically consists of a Svelte file that wraps a `bits-ui` primitive and applies styling.

#### Example: Button Component

The `Button` component (`src/lib/components/ui/button/button.svelte`) demonstrates this pattern. It defines `buttonVariants` using `tailwind-variants` to manage different visual styles (e.g., `default`, `destructive`, `outline`) and sizes (`default`, `sm`, `lg`, `icon`).
[src/lib/components/ui/button/button.svelte:6-32]()

```svelte
<script lang="ts" module>
    import { cn, type WithElementRef } from "$lib/components/utils.js";
    import type { HTMLAnchorAttributes, HTMLButtonAttributes } from "svelte/elements";
    import { type VariantProps, tv } from "tailwind-variants";

    export const buttonVariants = tv({
        base: "focus-visible:border-ring focus-visible:ring-ring/50 aria-invalid:ring-destructive/20 dark:aria-invalid:ring-destructive/40 aria-invalid:border-destructive inline-flex shrink-0 items-center justify-center gap-2 rounded-md text-sm font-medium whitespace-nowrap transition-all outline-none focus-visible:ring-[3px] disabled:pointer-events-none disabled:opacity-50 aria-disabled:pointer-events-none aria-disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*='size-'])]:size-4",
        variants: {
            variant: {
                default: "bg-primary text-primary-foreground hover:bg-primary/90 shadow-xs",
                destructive:
                    "bg-destructive hover:bg-destructive/90 focus-visible:ring-destructive/20 dark:focus-visible:ring-destructive/40 dark:bg-destructive/60 text-white shadow-xs",
                outline:
                    "bg-background hover:bg-accent hover:text-accent-foreground dark:bg-input/30 dark:border-input dark:hover:bg-input/50 border shadow-xs",
                secondary: "bg-secondary text-secondary-foreground hover:bg-secondary/80 shadow-xs",
                ghost: "hover:bg-accent hover:text-accent-foreground dark:hover:bg-accent/50",
                link: "text-primary underline-offset-4 hover:underline",
            },
            size: {
                default: "h-9 px-4 py-2 has-[>svg]:px-3",
                sm: "h-8 gap-1.5 rounded-md px-3 has-[>svg]:px-2.5",
                lg: "h-10 rounded-md px-6 has-[>svg]:px-4",
                icon: "size-9",
                "icon-sm": "size-8",
                "icon-lg": "size-10",
            },
        },
        defaultVariants: {
            variant: "default",
            size: "default",
        },
    });
</script>
```
The component then conditionally renders either an `<a>` tag or a `<button>` tag based on the `href` prop, applying the generated Tailwind classes.
[src/lib/components/ui/button/button.svelte:58-82]()

#### Example: Dialog Component

The `Dialog` component is a composite component, with `src/lib/components/ui/dialog/index.ts` exporting various sub-components like `DialogContent`, `DialogHeader`, `DialogTitle`, etc.
[src/lib/components/ui/dialog/index.ts:1-10]()
`DialogContent.svelte` (`src/lib/components/ui/dialog/dialog-content.svelte`) wraps `DialogPrimitive.Content` from `bits-ui` and applies styling for positioning, animation, and includes a close button with an `XIcon` from `@lucide/svelte`.
[src/lib/components/ui/dialog/dialog-content.svelte:26-44]()

#### Example: Input Component

The `Input` component (`src/lib/components/ui/input/input.svelte`) handles different input types, specifically distinguishing between `type="file"` and other input types. It uses `cn` (a utility for conditionally joining class names) to apply consistent styling.
[src/lib/components/ui/input/input.svelte:23-51]()

#### Example: Sonner (Toasts)

The `Sonner` component (`src/lib/components/ui/sonner/sonner.svelte`) integrates `svelte-sonner` for displaying toast notifications. It customizes the icons for different toast types (loading, success, error, info, warning) using Lucide icons.
[src/lib/components/ui/sonner/sonner.svelte:14-33]()

### UI Component Structure
The following diagram illustrates the general structure of how `bits-ui` primitives are wrapped and styled within Slicer's UI components.

```mermaid
graph TD
    subgraph "Slicer UI Component Library (src/lib/components/ui)"
        A["Component.svelte (e.g., button.svelte)"] --> B["bits-ui Primitive (e.g., Button.Root)"]
        A --> C["Tailwind CSS Classes (via cn utility)"]
        A --> D["Props & Logic (Svelte script)"]
        C --> E["tailwind-variants (for dynamic styling)"]
    end
    subgraph "External Libraries"
        B --> F["bits-ui (headless UI primitives)"]
        C --> G["Tailwind CSS (styling framework)"]
        E --> G
    end
    subgraph "Icon System"
        A --> H["Lucide Icons (e.g., XIcon)"]
        A --> I["Custom Icons (e.g., Kotlin.svelte)"]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#cfc,stroke:#333,stroke-width:2px
    style D fill:#fcc,stroke:#333,stroke-width:2px
    style E fill:#ffc,stroke:#333,stroke-width:2px
    style F fill:#eee,stroke:#333,stroke-width:1px
    style G fill:#eee,stroke:#333,stroke-width:1px
    style H fill:#eef,stroke:#333,stroke-width:1px
    style I fill:#eef,stroke:#333,stroke-width:1px
```
**Diagram: UI Component Architecture**
Sources:
[src/lib/components/ui/button/button.svelte:1-82]()
[src/lib/components/ui/dialog/dialog-content.svelte:1-45]()
[src/lib/components/ui/dialog/index.ts:1-34]()
[src/lib/components/ui/input/input.svelte:1-52]()
[src/lib/components/ui/separator/separator.svelte:1-21]()
[src/lib/components/ui/sonner/sonner.svelte:1-34]()

## Icon System

Slicer employs a comprehensive icon system to visually represent various elements, including file types, programming language constructs, and UI actions. The system primarily uses `Lucide` icons and custom SVG icons.

### Lucide Icons

Many general-purpose icons are sourced from `Lucide` (e.g., `XIcon` in dialogs, `CircleCheckIcon` in sonner toasts). These are imported directly from `@lucide/svelte`.
[src/lib/components/ui/dialog/dialog-content.svelte:4]()
[src/lib/components/ui/sonner/sonner.svelte:2-6]()

### Custom Icons

For specific needs, such as programming language logos or Java member types, custom SVG icons are created as Svelte components. These are located in `src/lib/components/icons/`.

Examples include:
*   `Kotlin.svelte` (`src/lib/components/icons/kotlin.svelte`) for the Kotlin logo.
*   `Android.svelte` (`src/lib/components/icons/android.svelte`) for the Android logo.
*   `Github.svelte` (`src/lib/components/icons/github.svelte`) for the GitHub logo.

These custom icon components typically accept `size` and `class` props, similar to Lucide icons, and apply them to the SVG element.
[src/lib/components/icons/kotlin.svelte:1-15]()

### Java Member Icons

A specialized set of icons is used to represent different Java member types (classes, methods, fields, etc.). These are located under `src/lib/components/icons/java/`.

Examples:
*   `Annotation.svelte` (`src/lib/components/icons/java/annotation.svelte`)
*   `Class.svelte` (`src/lib/components/icons/java/class.svelte`)
*   `Abstract.svelte` (`src/lib/components/icons/java/abstract.svelte`)
*   `Record.svelte` (`src/lib/components/icons/java/record.svelte`)
*   `Enum.svelte` (`src/lib/components/icons/java/enum.svelte`)
*   `Interface.svelte` (`src/lib/components/icons/java/interface.svelte`)

These icons are crucial for providing visual cues in the project tree and other views where Java code structure is displayed.

### Icon Usage Flow

The `src/lib/components/icon.svelte` component acts as a central point for rendering icons, allowing for dynamic selection based on a string identifier. This component likely maps string names to the actual Svelte icon components.

```mermaid
graph TD
    A[UI Component (e.g., Button, Tree View)] --> B[Icon Component (src/lib/components/icon.svelte)]
    B --> C{Icon Type?}
    C -- "General Purpose" --> D[Lucide Icon (e.g., XIcon)]
    C -- "Language/Platform Specific" --> E[Custom SVG Icon (e.g., Kotlin.svelte)]
    C -- "Java Member Type" --> F[Java Member Icon (e.g., Class.svelte)]

    D --> G[Rendered SVG]
    E --> G
    F --> G

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#ffc,stroke:#333,stroke-width:2px
    style D fill:#eef,stroke:#333,stroke-width:1px
    style E fill:#eef,stroke:#333,stroke-width:1px
    style F fill:#eef,stroke:#333,stroke-width:1px
    style G fill:#cfc,stroke:#333,stroke-width:2px
```
**Diagram: Icon System Flow**
Sources:
[src/lib/components/icon.svelte]()
[src/lib/components/icons/android.svelte]()
[src/lib/components/icons/github.svelte]()
[src/lib/components/icons/java/abstract.svelte]()
[src/lib/components/icons/java/annotation.svelte]()
[src/lib/components/icons/java/class.svelte]()
[src/lib/components/icons/java/enum.svelte]()
[src/lib/components/icons/java/interface.svelte]()
[src/lib/components/icons/java/record.svelte]()
[src/lib/components/icons/kotlin.svelte:1-15]()
[src/lib/components/ui/dialog/dialog-content.svelte:4]()
[src/lib/components/ui/sonner/sonner.svelte:2-6]()

---

# Page: Event Handling & Scripting

# Event Handling & Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/lib/event/handler.ts](src/lib/event/handler.ts)
- [src/lib/event/index.ts](src/lib/event/index.ts)
- [src/lib/script.ts](src/lib/script.ts)
- [src/locale/en.json](src/locale/en.json)
- [vite.config.ts](vite.config.ts)

</details>



This page provides a high-level overview of how user interactions and internal system events are managed within `slicer`. It covers the central `EventHandler` dispatch layer, which orchestrates various application actions, and introduces the external scripting API, allowing users to extend `slicer`'s functionality. Additionally, it touches upon the internationalization (i18n) system that supports multiple languages across the application and scripts.

## 6.1. EventHandler

The `EventHandler` is the central dispatch layer for most user-initiated and internal application actions in `slicer`. It defines a comprehensive interface [src/lib/event/index.ts:12-31]() that includes methods for loading, adding, opening, removing, exporting, clearing, and closing various data types and UI elements. This handler acts as a single point of entry for triggering complex workflows, such as loading files, managing tabs, and handling mappings.

For example, when a user selects "Open" from the file menu, the `EventHandler.load()` method is invoked, which then orchestrates the reading of files, processing them into `Entry` objects, and updating the UI. Similarly, actions related to mappings (like `loadMappings()` or `exportMappings()`) and scripts (like `addScript()` or `reloadScript()`) are all routed through this central handler. The default implementation, `defaultHandler` [src/lib/event/handler.ts:130-527](), provides the concrete logic for these operations, often involving asynchronous tasks, progress tracking, and user notifications via toasts.

For details, see [EventHandler](#6.1).

Sources:
- [src/lib/event/handler.ts:130-527]()
- [src/lib/event/index.ts:12-31]()

## 6.2. Script API & Lifecycle

`slicer` provides a powerful external scripting API that allows users to extend its capabilities. Scripts are managed through `ProtoScript` objects [src/lib/script.ts:72-79](), which track their URL, name, ID, and current `ScriptState` (e.g., `UNLOADED`, `LOADED`, `FAILED`) [src/lib/script.ts:66-70](). The `scriptingScripts` store [src/lib/script.ts:14]() holds the collection of all loaded scripts.

The `ScriptContext` [src/lib/script.ts:55]() is a crucial component of the scripting API, providing scripts with access to various `slicer` functionalities through sub-contexts like `DisassemblerContext`, `EditorContext`, `I18NContext`, `MappingContext`, `NotificationContext`, and `WorkspaceContext` [src/lib/script.ts:43-62](). This allows scripts to interact with disassemblers, modify editor settings, add translations, manage mappings, display notifications, and manipulate the workspace. The system also includes `wrap` and `unwrap` functions [src/lib/script.ts:98-142]() to bridge `slicer`'s internal data structures (like `Entry` and `Tab`) with their script-friendly counterparts (`ScriptEntry`, `ScriptTab`). Public typings for the scripting API are provided in the `@run-slicer/script` package [package.json:33]().

For details, see [Script API & Lifecycle](#6.2).

### Scripting API Contexts
```mermaid
graph TD
    ScriptContext["ScriptContext"] --> DisassemblerContext["DisassemblerContext"]
    ScriptContext --> EditorContext["EditorContext"]
    ScriptContext --> I18NContext["I18NContext"]
    ScriptContext --> MappingContext["MappingContext"]
    ScriptContext --> NotificationContext["NotificationContext"]
    ScriptContext --> WorkspaceContext["WorkspaceContext"]
```
Sources:
- [src/lib/script.ts:43-62]()
- [src/lib/script.ts:66-70]()
- [src/lib/script.ts:72-79]()
- [src/lib/script.ts:98-142]()
- [src/lib/script.ts:14]()
- [package.json:33]()

## 6.3. Internationalization

`slicer` supports internationalization (i18n) to provide a localized user experience. The `i18n` store [src/lib/i18n.ts:10]() manages the current locale and provides translation functions. Translation keys follow a conventional dot-separated naming scheme (e.g., `menu.file.open` [src/locale/en.json:19](), `toast.success.title.add` [src/lib/event/handler.ts:93]()) and are stored in locale-specific JSON files, such as `en.json` [src/locale/en.json:1-142]() for English.

The `tl()` function [src/lib/i18n.ts:10]() is used throughout the codebase to retrieve translated strings. The system is designed to synchronize translations via Crowdin, and scripts can also contribute their own translations, allowing for a fully localized extension ecosystem.

For details, see [Internationalization](#6.3).

### Internationalization Flow
```mermaid
graph TD
    UserAction["User Action"] --> UIComponent["UI Component"]
    UIComponent --> TranslationKey["Translation Key (e.g., 'menu.file.open')"]
    TranslationKey --> tlFunction["tl() function"]
    tlFunction --> i18nStore["i18n store"]
    i18nStore --> LocaleJSON["Locale JSON files (e.g., src/locale/en.json)"]
    LocaleJSON --> TranslatedString["Translated String"]
    TranslatedString --> DisplayedUI["Displayed UI"]
    Script["External Script"] --> addTl["addTl() (script-provided translations)"]
    addTl --> i18nStore
    CrowdinSync["Crowdin Sync"] --> LocaleJSON
```
Sources:
- [src/lib/event/handler.ts:93]()
- [src/lib/i18n.ts:10]()
- [src/locale/en.json:1-142]()
- [src/locale/en.json:19]()

---

# Page: EventHandler

# EventHandler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/icons/index.ts](src/lib/components/icons/index.ts)
- [src/lib/components/pane/structure/summary.svelte](src/lib/components/pane/structure/summary.svelte)
- [src/lib/event/handler.ts](src/lib/event/handler.ts)
- [src/lib/event/index.ts](src/lib/event/index.ts)
- [src/lib/workspace/analysis/types.ts](src/lib/workspace/analysis/types.ts)
- [src/lib/workspace/index.ts](src/lib/workspace/index.ts)
- [src/locale/en.json](src/locale/en.json)

</details>



The `EventHandler` interface and its default implementation, `handler.ts`, serve as the central dispatch mechanism for user interactions and system events within slicer. It orchestrates various actions such as loading, adding, opening, removing, exporting, clearing, and closing workspace entries and tabs. Additionally, it manages mapping-related operations and script lifecycle events. This page details the structure of the `EventHandler` interface and the implementation of its core functionalities.

## EventHandler Interface

The `EventHandler` interface defines a contract for all high-level actions that can be performed in slicer. This abstraction allows for a clear separation between the UI components triggering actions and the underlying logic that executes them.

```typescript
export interface EventHandler {
    load(): Awaitable<void>;
    add(files?: File[]): Awaitable<void>;
    addRemote(url: string): Awaitable<void>;
    clear(): Awaitable<void>;
    open(entry: Entry, tabType?: TabTypeOrDynamic): Awaitable<void>;
    openUnscoped(def: TabDefinition, position: TabPosition, move: boolean): Awaitable<void>;
    remove(entries: Entry[]): Awaitable<void>;
    export(entries?: Entry[], disasm?: Disassembler): Awaitable<void>;
    close(tab?: Tab): Awaitable<void>;

    loadMappings(data?: Data, src?: string, dst?: string): Awaitable<void>;
    loadRemoteMappings(url: string): Awaitable<void>;
    exportMappings(format: MappingType, clipboard: boolean): Awaitable<void>;

    addScript(data?: string | File, load?: boolean): Awaitable<void>;
    loadScript(proto: ProtoScript): Awaitable<void>;
    unloadScript(proto: ProtoScript): Awaitable<void>;
    reloadScript(proto: ProtoScript): Awaitable<void>;
    removeScript(proto: ProtoScript): Awaitable<void>;
}

export const handler = writable<EventHandler>(defaultHandler);
```
[src/lib/event/index.ts:12-34]()

The `handler` writable store holds the currently active `EventHandler` implementation, which by default is `defaultHandler` [src/lib/event/index.ts:34]().

Sources:
- [src/lib/event/index.ts:12-34]()

## Core Actions

The `defaultHandler` [src/lib/event/handler.ts:130]() implements the `EventHandler` interface, providing the concrete logic for each action.

### Load and Add Files

The `load()` and `add()` methods are responsible for bringing new files into the workspace.

-   `load()`: Initiates a file selection dialog, allowing the user to select one or more ZIP-compatible archives (e.g., JAR, ZIP). It then processes these files, loading their contents into the workspace.
    -   It uses `readFiles()` to open a file dialog [src/lib/event/handler.ts:132-136]().
    -   For each selected file, it calls `loadZip()` to extract entries [src/lib/event/handler.ts:145]().
    -   Progress and error handling are managed via `recordTimed()` and `toast` notifications [src/lib/event/handler.ts:144-186]().
-   `add(files?: File[])`: Similar to `load()`, but can accept an optional array of `File` objects directly, bypassing the file selection dialog. This is used for adding individual files to the workspace.
    -   If no files are provided, it opens a file selection dialog [src/lib/event/handler.ts:189-190]().
    -   It uses `loadFile()` for each selected file [src/lib/event/handler.ts:197]().
    -   It leverages `toastAdd()` for consistent success/error notifications [src/lib/event/handler.ts:204]().

#### Data Flow for Loading Files

```mermaid
graph TD
    A[User Action: Load/Add File] --> B{EventHandler.load() / EventHandler.add()};
    B -- "No files provided" --> C[readFiles() - File Dialog];
    C --> D{Selected Files};
    B -- "Files provided" --> D;
    D -- "For each file" --> E{Is ZIP?};
    E -- "Yes" --> F[loadZip(file)];
    E -- "No" --> G[loadFile(file)];
    F --> H{LoadResult[]};
    G --> H;
    H --> I{Partition into Created/Skipped};
    I --> J[toastAdd(created, skipped, time)];
    J --> K[Workspace Updated];
```
Sources:
- [src/lib/event/handler.ts:131-205]()
- [src/lib/event/handler.ts:77-100]()
- [src/lib/workspace/index.ts:58-63]()

### Add Remote Files

The `addRemote(url: string)` method allows adding files to the workspace directly from a URL.

-   It updates the `urlRemote` store to keep track of loaded remote URLs [src/lib/event/handler.ts:207-208]().
-   A task is created to track the download progress [src/lib/event/handler.ts:210]().
-   `fetchProgress()` is used to download the file, with progress updates sent to the task [src/lib/event/handler.ts:211-212]().
-   The downloaded data is then passed to `loadFile()` for processing [src/lib/event/handler.ts:213]().
-   Success or error toasts are displayed [src/lib/event/handler.ts:214-222]().

Sources:
- [src/lib/event/handler.ts:206-223]()
- [src/lib/event/handler.ts:103-113]()

### Open Entries and Tabs

The `open()` and `openUnscoped()` methods are responsible for displaying workspace entries in new or existing tabs.

-   `open(entry: Entry, tabType?: TabTypeOrDynamic)`: Opens a specific `Entry` in a tab.
    -   It first calls `readDeferred()` to ensure the entry is fully analyzed [src/lib/event/handler.ts:226]().
    -   It then uses `openTab()` to create or switch to the appropriate tab, potentially determining the `TabType` based on the entry's characteristics [src/lib/event/handler.ts:227-259]().
    -   Special handling exists for `EntryType.CLASS` to open a `TabType.CLASS` tab [src/lib/event/handler.ts:230-231]().
    -   If the entry is an `ARCHIVE`, it opens a `TabType.PROJECT` tab [src/lib/event/handler.ts:232-233]().
    -   For other file types, it attempts to open specific tabs like `TabType.IMAGE`, `TabType.MEDIA`, `TabType.DUMP`, or defaults to `TabType.CODE` [src/lib/event/handler.ts:234-257]().
-   `openUnscoped(def: TabDefinition, position: TabPosition, move: boolean)`: Opens a tab that is not directly tied to a workspace `Entry`. This is used for tabs like "Welcome", "Preferences", or "Logging".
    -   It directly calls `openUnscopedTab()` [src/lib/event/handler.ts:261]().

Sources:
- [src/lib/event/handler.ts:224-262]()
- [src/lib/workspace/index.ts:82-104]()
- [src/lib/tab/index.ts:20-29]()
- [src/lib/components/icons/index.ts:106-114]()

### Remove and Clear

-   `remove(entries: Entry[])`: Removes specified `Entry` objects from the workspace and closes any associated tabs.
    -   It iterates through the provided entries, calling `removeWs()` for each [src/lib/event/handler.ts:265-266]().
    -   It also removes any open tabs associated with the removed entries [src/lib/event/handler.ts:267]().
-   `clear()`: Clears the entire workspace, removing all entries and closing all tabs.
    -   It calls `clearWs()` to remove all workspace entries [src/lib/event/handler.ts:271]().
    -   It calls `clearTabs()` to close all open tabs [src/lib/event/handler.ts:272]().
    -   It also clears any loaded mappings [src/lib/event/handler.ts:273]().

Sources:
- [src/lib/event/handler.ts:263-274]()
- [src/lib/workspace/index.ts:300-308]()
- [src/lib/tab/index.ts:100-102]()

### Export

The `export()` method handles exporting workspace entries, optionally disassembled.

-   `export(entries?: Entry[], disasm?: Disassembler)`: Exports selected entries.
    -   If no entries are specified, it exports all entries in the workspace [src/lib/event/handler.ts:277-278]().
    -   It creates a task to track the export progress [src/lib/event/handler.ts:280]().
    -   If a `disasm` (disassembler) is provided, it disassembles each entry using `disassembleEntry()` and exports the result as a `.jasm` file [src/lib/event/handler.ts:284-290]().
    -   Otherwise, it exports the raw bytes of each entry [src/lib/event/handler.ts:292-296]().
    -   The exported data is then downloaded as a ZIP archive using `downloadBlob()` [src/lib/event/handler.ts:298-300]().

Sources:
- [src/lib/event/handler.ts:275-301]()
- [src/lib/disasm/index.ts:10-12]()
- [src/lib/utils/index.ts:100-102]()

### Close Tab

-   `close(tab?: Tab)`: Closes a specific tab. If no tab is provided, it closes the currently active tab.
    -   It uses `currentTab` to get the active tab if `tab` is undefined [src/lib/event/handler.ts:304]().
    -   It then calls `removeTab()` to close the tab [src/lib/event/handler.ts:305]().

Sources:
- [src/lib/event/handler.ts:302-306]()
- [src/lib/tab/index.ts:104-110]()

## Mapping Actions

The `EventHandler` also provides methods for managing mappings, which are used for deobfuscation.

-   `loadMappings(data?: Data, src?: string, dst?: string)`: Loads mappings from provided data or a file.
    -   If no `data` is provided, it prompts the user to select a mapping file [src/lib/event/handler.ts:310-311]().
    -   It then calls `mappings.load()` to process and apply the mappings [src/lib/event/handler.ts:312-313]().
-   `loadRemoteMappings(url: string)`: Loads mappings from a remote URL.
    -   Similar to `addRemote`, it fetches the data from the URL with progress tracking [src/lib/event/handler.ts:320-325]().
    -   The fetched data is then passed to `mappings.load()` [src/lib/event/handler.ts:326]().
-   `exportMappings(format: MappingType, clipboard: boolean)`: Exports the currently loaded mappings.
    -   It uses `writeMappings()` to serialize the mappings into the specified `format` [src/lib/event/handler.ts:333]().
    -   If `clipboard` is true, the mappings are copied to the clipboard [src/lib/event/handler.ts:334-336]().
    -   Otherwise, they are downloaded as a file [src/lib/event/handler.ts:338-340]().

Sources:
- [src/lib/event/handler.ts:308-341]()
- [src/lib/workspace/analysis/mapping.ts:10-12]()
- [src/lib/writer/mappings.ts:10-12]()

## Script Actions

The `EventHandler` manages the lifecycle of external scripts.

-   `addScript(data?: string | File, load?: boolean)`: Adds a new script to slicer.
    -   If no `data` is provided, it prompts the user to select a script file or input from clipboard [src/lib/event/handler.ts:345-350]().
    -   It then calls `readScript()` to parse the script data [src/lib/event/handler.ts:351]().
    -   If `load` is true, it immediately loads the script using `loadScript()` [src/lib/event/handler.ts:352-353]().
-   `loadScript(proto: ProtoScript)`: Loads a previously added script.
    -   It calls `loadScript()` from the script module [src/lib/event/handler.ts:357]().
-   `unloadScript(proto: ProtoScript)`: Unloads an active script.
    -   It calls `unloadScript()` from the script module [src/lib/event/handler.ts:361]().
-   `reloadScript(proto: ProtoScript)`: Reloads an existing script.
    -   It calls `reloadScript()` from the script module [src/lib/event/handler.ts:365]().
-   `removeScript(proto: ProtoScript)`: Removes a script from the system.
    -   It calls `removeScript()` from the script module [src/lib/event/handler.ts:369]().

Sources:
- [src/lib/event/handler.ts:343-370]()
- [src/lib/script/index.ts:10-15]()

## Helper Functions

The `defaultHandler` also includes several helper functions:

-   `toastAdd(created: LoadResult[], skipped: LoadResult[], time: number)`: Displays toast notifications for successful and skipped file additions [src/lib/event/handler.ts:77-100]().
-   `remoteProgress(task: Task, url: string)`: Returns a progress callback function for remote file downloads, updating the associated task [src/lib/event/handler.ts:103-113]().
-   `isToastDismissed(key: string)`: Checks if a specific toast message has been dismissed by the user [src/lib/event/handler.ts:116-118]().
-   `dismissToast(key: string)`: Marks a toast message as dismissed [src/lib/event/handler.ts:120-127]().

Sources:
- [src/lib/event/handler.ts:77-127]()

## Event Handling Architecture

The following diagram illustrates the interaction between the UI, the `EventHandler`, and various backend modules.

```mermaid
graph TD
    UI[User Interface (Svelte Components)] --> A{EventHandler (handler.ts)};

    subgraph "Workspace Management"
        A -- "load(), add(), addRemote()" --> B[Workspace Module (workspace/index.ts)];
        B -- "loadFile(), loadZip(), loadRemote()" --> C[Data Module (workspace/data.ts)];
        B -- "analyze(), transform()" --> D[Analysis Module (workspace/analysis)];
        A -- "remove(), clear()" --> B;
    end

    subgraph "Tab Management"
        A -- "open(), openUnscoped(), close()" --> E[Tab Module (tab/index.ts)];
    end

    subgraph "Mapping Management"
        A -- "loadMappings(), loadRemoteMappings()" --> F[Mapping Module (workspace/analysis/mapping.ts)];
        A -- "exportMappings()" --> G[Mapping Writer (writer/mappings.ts)];
    end

    subgraph "Script Management"
        A -- "addScript(), loadScript(), unloadScript(), reloadScript(), removeScript()" --> H[Script Module (script/index.ts)];
    end

    subgraph "Export Functionality"
        A -- "export()" --> I[Disassembler Module (disasm/index.ts)];
        A -- "export()" --> J[Utils Module (utils/index.ts) - downloadBlob];
    end

    subgraph "Notifications & Logging"
        A -- "toast.success(), toast.info(), toast.error()" --> K[Toast Library (svelte-sonner)];
        A -- "error()" --> L[Log Module (log.ts)];
    end

    subgraph "Task Management"
        A -- "recordTimed(), addTask(), removeTask()" --> M[Task Module (task.ts)];
    end

    C -- "File/Blob operations" --> N[Browser File API];
    C -- "Remote fetching" --> O[Browser Fetch API];
    F -- "Mapping parsing" --> P[Mapping Readers (reader/mappings.ts)];
    H -- "Script execution" --> Q[Web Worker / JS Engine];
```
Sources:
- [src/lib/event/handler.ts]()
- [src/lib/workspace/index.ts]()
- [src/lib/tab/index.ts]()
- [src/lib/workspace/analysis/mapping.ts]()
- [src/lib/writer/mappings.ts]()
- [src/lib/script/index.ts]()
- [src/lib/disasm/index.ts]()
- [src/lib/utils/index.ts]()
- [src/lib/log.ts]()
- [src/lib/task.ts]()

---

# Page: Script API & Lifecycle

# 6.2 Script API & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [script/LICENSE](script/LICENSE)
- [script/README.md](script/README.md)
- [script/index.d.ts](script/index.d.ts)
- [script/package.json](script/package.json)
- [script/pnpm-lock.yaml](script/pnpm-lock.yaml)
- [src/lib/components/command.svelte](src/lib/components/command.svelte)
- [src/lib/components/dialog/clear.svelte](src/lib/components/dialog/clear.svelte)
- [src/lib/components/dialog/delete.svelte](src/lib/components/dialog/delete.svelte)
- [src/lib/components/dialog/properties.svelte](src/lib/components/dialog/properties.svelte)
- [src/lib/components/dialog/script.svelte](src/lib/components/dialog/script.svelte)
- [src/lib/components/dialog/script_delete.svelte](src/lib/components/dialog/script_delete.svelte)
- [src/lib/components/dialog/script_load_share.svelte](src/lib/components/dialog/script_load_share.svelte)
- [src/lib/components/menu/script/menu.svelte](src/lib/components/menu/script/menu.svelte)
- [src/lib/components/menu/script/option.svelte](src/lib/components/menu/script/option.svelte)
- [src/lib/components/pane/code/usage.svelte](src/lib/components/pane/code/usage.svelte)
- [src/lib/components/pane/code/usages.svelte](src/lib/components/pane/code/usages.svelte)
- [src/lib/script.ts](src/lib/script.ts)
- [src/lib/workspace/data.ts](src/lib/workspace/data.ts)
- [vite.config.ts](vite.config.ts)

</details>



This page details the scripting capabilities within Slicer, covering how scripts are defined, loaded, executed, and interact with the application's core functionalities. It explains the `ProtoScript` and `ScriptState` concepts, the mechanisms for loading and unloading scripts, the various `ScriptContext` sub-contexts that expose Slicer's API to scripts, and the `wrap`/`unwrap` bridging between internal Slicer objects and script-facing types. Finally, it introduces the public typings package `@run-slicer/script` which defines the Script API.

## Script Definition and State

Scripts in Slicer are represented internally by a `ProtoScript` interface [src/lib/script.ts:72-78] which tracks their URL, name, unique ID, current `ScriptState`, and references to the loaded `Script` object and its `ScriptContext`.

The `ScriptState` enum [src/lib/script.ts:66-70] defines the lifecycle stages of a script:
*   `UNLOADED`: The script has not been loaded or has been explicitly unloaded.
*   `LOADED`: The script has been successfully loaded and is active.
*   `FAILED`: The script failed to load due to an error.

The `deriveScriptName` function [src/lib/script.ts:81-89]() is used to generate a human-readable name for a script based on its URL, falling back to a generated ID if necessary. The `displayName` function [src/lib/script.ts:91-93]() provides the name to be displayed in the UI, preferring the script's own `name` property if available.

All currently managed `ProtoScript` instances are stored in a writable Svelte store named `scripts` [src/lib/script.ts:96]().

### Script Lifecycle Diagram

```mermaid
graph TD
    A[Script URL/Name] --> B{deriveScriptName};
    B --> C[ProtoScript (UNLOADED)];
    C -- User Action: Load --> D{loadScript};
    D -- Success --> E[ProtoScript (LOADED)];
    D -- Failure --> F[ProtoScript (FAILED)];
    E -- User Action: Unload --> G{unloadScript};
    G --> C;
    E -- User Action: Reload --> H{reloadScript};
    H --> D;
    F -- User Action: Reload --> H;
    E -- Script.name defined --> I[displayName (Script.name)];
    C -- No Script.name --> J[displayName (ProtoScript.name)];
```
Sources:
*   [src/lib/script.ts:66-70]()
*   [src/lib/script.ts:72-78]()
*   [src/lib/script.ts:81-89]()
*   [src/lib/script.ts:91-93]()
*   [src/lib/script.ts:96]()

## Loading and Unloading Scripts

Scripts are loaded and unloaded via the `EventHandler` interface, specifically through `handler.loadScript(proto)` and `handler.unloadScript(proto)` [src/lib/components/menu/script/menu.svelte:27-31]().

When a script is loaded:
1.  The script's JavaScript code is fetched from its `url` [src/lib/components/dialog/script.svelte:17-20]().
2.  A new `ScriptContext` is created for the script [src/lib/script.ts:290-291](). This context provides the script with access to various Slicer APIs.
3.  The script's `load` function (if defined) is called, passing the `ScriptContext` [src/lib/script.ts:300]().
4.  Any disassemblers, tabs, or event listeners declared by the script are registered with Slicer [src/lib/script.ts:302-304]().
5.  The `ProtoScript`'s state is updated to `LOADED` [src/lib/script.ts:306]().

When a script is unloaded:
1.  The script's `unload` function (if defined) is called [src/lib/script.ts:320]().
2.  Any resources registered by the script (disassemblers, tabs, event listeners) are unregistered [src/lib/script.ts:322-324]().
3.  The `ProtoScript`'s state is updated to `UNLOADED` [src/lib/script.ts:326]().

Reloading a script involves unloading it and then loading it again [src/lib/script.ts:330]().

### Script Loading and Unloading Flow

```mermaid
graph TD
    A[User Action: Load Script] --> B{handler.loadScript(proto)};
    B --> C[Fetch Script Code];
    C -- Success --> D[Create ScriptContext];
    D --> E[Call script.load(context)];
    E --> F[Register Script Resources (Disassemblers, Tabs, Events)];
    F --> G[Update ProtoScript State to LOADED];
    C -- Failure --> H[Update ProtoScript State to FAILED];

    I[User Action: Unload Script] --> J{handler.unloadScript(proto)};
    J --> K[Call script.unload()];
    K --> L[Unregister Script Resources];
    L --> M[Update ProtoScript State to UNLOADED];

    N[User Action: Reload Script] --> J;
    N --> B;
```
Sources:
*   [src/lib/script.ts:290-306]()
*   [src/lib/script.ts:320-326]()
*   [src/lib/script.ts:330]()
*   [src/lib/components/menu/script/menu.svelte:27-31]()
*   [src/lib/components/dialog/script.svelte:17-20]()

## ScriptContext Sub-Contexts

The `ScriptContext` object [script/index.d.ts:700-703]() passed to a script's `load` function provides a sandboxed API for scripts to interact with Slicer. It is composed of several sub-contexts, each exposing specific functionalities:

*   **`workspace`**: Manages workspace entries.
    *   `entries`: A Svelte store containing all current workspace entries [src/lib/script.ts:340]().
    *   `load(data, name)`: Loads new data into the workspace [src/lib/script.ts:341]().
    *   `remove(entry)`: Removes an entry from the workspace [src/lib/script.ts:342]().
    *   `clear()`: Clears all entries from the workspace [src/lib/script.ts:343]().
    *   `analyze(entry, state)`: Triggers analysis for an entry [src/lib/script.ts:344]().
    *   `search(entries, query, onResult)`: Performs a search within entries [src/lib/script.ts:345]().
    *   `jdkClasses`: A Svelte store for JDK classes [src/lib/script.ts:346]().
*   **`tabs`**: Manages UI tabs.
    *   `open(entry, type, position)`: Opens a new tab for an entry [src/lib/script.ts:350]().
    *   `openUnscoped(type, position)`: Opens a new unscoped tab [src/lib/script.ts:351]().
    *   `find(id)`: Finds an existing tab by ID [src/lib/script.ts:352]().
    *   `current`: A Svelte store for the currently active tab [src/lib/script.ts:353]().
    *   `all`: A Svelte store for all open tabs [src/lib/script.ts:354]().
    *   `refresh(tab)`: Refreshes a tab [src/lib/script.ts:355]().
    *   `declare(declaration)`: Declares a new dynamic tab type [src/lib/script.ts:356]().
*   **`disassemblers`**: Manages disassemblers.
    *   `add(disassembler)`: Registers a new disassembler [src/lib/script.ts:360]().
    *   `remove(id)`: Removes a disassembler by ID [src/lib/script.ts:361]().
    *   `find(id)`: Finds a disassembler by ID [src/lib/script.ts:362]().
    *   `all`: A Svelte store for all registered disassemblers [src/lib/script.ts:363]().
*   **`i18n`**: Provides internationalization utilities.
    *   `t(key, args)`: Translates a key with optional arguments [src/lib/script.ts:367]().
    *   `locale`: A Svelte store for the current locale [src/lib/script.ts:368]().
    *   `add(locale, translations)`: Adds new translations for a locale [src/lib/script.ts:369]().
    *   `remove(locale)`: Removes translations for a locale [src/lib/script.ts:370]().
*   **`notifications`**: Displays toast notifications.
    *   `toast(message, options)`: Shows a toast notification [src/lib/script.ts:374]().
*   **`editor`**: Provides editor-related functionalities.
    *   `createClassSource(entry)`: Creates a source provider for class files [src/lib/script.ts:378]().
    *   `createResources(entry)`: Creates a resource provider for an entry [src/lib/script.ts:379]().
*   **`mappings`**: Manages deobfuscation mappings.
    *   `all`: A Svelte store for all loaded mapping sets [src/lib/script.ts:383]().
    *   `write(type, mappings)`: Writes mappings in a specific format [src/lib/script.ts:384]().
*   **`events`**: Provides an event bus for inter-script communication and reacting to Slicer events.
    *   `on(type, listener)`: Registers an event listener [src/lib/script.ts:388]().
    *   `off(type, listener)`: Unregisters an event listener [src/lib/script.ts:389]().
    *   `emit(event)`: Emits an event [src/lib/script.ts:390]().
*   **`utils`**: General utility functions.
    *   `cancellable(promise)`: Wraps a promise to make it cancellable [src/lib/script.ts:394]().
    *   `base64Encode(data)`: Base64 encodes data [src/lib/script.ts:395]().
    *   `workers`: Access to worker pool utilities [src/lib/script.ts:396]().

### ScriptContext Structure

```mermaid
graph TD
    A[ScriptContext] --> B[workspace];
    A --> C[tabs];
    A --> D[disassemblers];
    A --> E[i18n];
    A --> F[notifications];
    A --> G[editor];
    A --> H[mappings];
    A --> I[events];
    A --> J[utils];

    B --> B1[entries];
    B --> B2[load(data, name)];
    B --> B3[remove(entry)];
    B --> B4[clear()];
    B --> B5[analyze(entry, state)];
    B --> B6[search(entries, query, onResult)];
    B --> B7[jdkClasses];

    C --> C1[open(entry, type, position)];
    C --> C2[openUnscoped(type, position)];
    C --> C3[find(id)];
    C --> C4[current];
    C --> C5[all];
    C --> C6[refresh(tab)];
    C --> C7[declare(declaration)];

    D --> D1[add(disassembler)];
    D --> D2[remove(id)];
    D --> D3[find(id)];
    D --> D4[all];

    E --> E1[t(key, args)];
    E --> E2[locale];
    E --> E3[add(locale, translations)];
    E --> E4[remove(locale)];

    F --> F1[toast(message, options)];

    G --> G1[createClassSource(entry)];
    G --> G2[createResources(entry)];

    H --> H1[all];
    H --> H2[write(type, mappings)];

    I --> I1[on(type, listener)];
    I --> I2[off(type, listener)];
    I --> I3[emit(event)];

    J --> J1[cancellable(promise)];
    J --> J2[base64Encode(data)];
    J --> J3[workers];
```
Sources:
*   [src/lib/script.ts:338-396]()
*   [script/index.d.ts:700-703]()

## Wrap/Unwrap Bridging

To maintain a clean API surface for scripts and prevent direct manipulation of internal Slicer objects, a bridging mechanism is employed. This involves "wrapping" internal Slicer objects into script-friendly interfaces when passed to scripts, and "unwrapping" them back to internal objects when scripts return them.

*   **`wrapEntry(e: Entry): ScriptEntry`**: Converts an internal `Entry` object into a `ScriptEntry` [src/lib/script.ts:118-133](). The `ScriptEntry` exposes properties like `type`, `name`, `meta`, and methods to retrieve `bytes()` or `blob()`. It stores the original `Entry` in a private `_entry` property.
*   **`unwrapEntry(e: ScriptEntry): Entry`**: Extracts the original internal `Entry` from a `ScriptEntry` [src/lib/script.ts:135-142]().
*   **`wrapMetadata(e: Entry): EntryMetadata`**: Extracts and formats metadata from an `Entry` into a `ScriptEntryMetadata` object [src/lib/script.ts:98-116](). This includes handling specific metadata for `ZIP` entries.
*   **`wrapTab(t: Tab): ScriptTab`**: Converts an internal `Tab` object into a `ScriptTab` [src/lib/script.ts:144-157]().
*   **`wrapDisasm(disasm: Disassembler): ScriptDisassembler`**: Converts an internal `Disassembler` object into a `ScriptDisassembler` [src/lib/script.ts:159-221](). This wrapper provides methods like `class` and `method` that simulate entry creation and analysis for disassembler operations.

This wrapping and unwrapping ensures that scripts interact with a stable and documented API, while Slicer's internal logic operates on its native data structures.

### Object Bridging Diagram

```mermaid
graph TD
    subgraph Slicer Internal
        S_Entry[Entry]
        S_Tab[Tab]
        S_Disassembler[Disassembler]
        S_Data[Data]
    end

    subgraph Script API
        API_ScriptEntry[ScriptEntry]
        API_ScriptTab[ScriptTab]
        API_ScriptDisassembler[ScriptDisassembler]
        API_EntryMetadata[EntryMetadata]
    end

    S_Entry -- wrapEntry --> API_ScriptEntry;
    API_ScriptEntry -- unwrapEntry --> S_Entry;

    S_Entry -- wrapMetadata --> API_EntryMetadata;

    S_Tab -- wrapTab --> API_ScriptTab;

    S_Disassembler -- wrapDisasm --> API_ScriptDisassembler;

    API_ScriptEntry -- bytes()/blob() --> S_Data;
    API_ScriptDisassembler -- class()/method() --> S_Entry;
```
Sources:
*   [src/lib/script.ts:98-116]()
*   [src/lib/script.ts:118-133]()
*   [src/lib/script.ts:135-142]()
*   [src/lib/script.ts:144-157]()
*   [src/lib/script.ts:159-221]()
*   [src/lib/workspace/data.ts:48-53]()

## Public Typings Package: `@run-slicer/script`

The public API for Slicer scripts is defined in the `@run-slicer/script` package. This package primarily contains TypeScript declaration files (`index.d.ts`) that expose the interfaces and types available to script developers.

The `package.json` for this package [script/package.json:1-12]() specifies its name, version, author, license, and importantly, points to `index.d.ts` as its main type definition file. This allows script authors to benefit from type checking and autocompletion when developing Slicer scripts.

The main Slicer application links to this package using a `link:` specifier in its `package.json` [package.json:33](), indicating that it's a local dependency. This setup facilitates development and ensures consistency between the application's internal script handling and the public API.

The `index.d.ts` file [script/index.d.ts]() defines all the interfaces and types that form the Script API, including:
*   `Icon`, `Option`, `GroupOption`, `ButtonOption`, `CheckboxOption`, `RadioOption`, `RadioItem` for UI menu extensions.
*   `Event`, `EventType`, `EventListener`, `EventMap`, `OptionChangeEvent`, `LocaleChangeEvent`, `TransformEvent` for the event system.
*   `EntryMetadata`, `ArchiveEntryMetadata` for workspace entry metadata.
*   `Entry`, `ClassEntry`, `MemberEntry`, `ArchiveEntry` for workspace entries.
*   `Tab`, `TabDeclaration` for UI tabs.
*   `Disassembler` for custom disassemblers.
*   `MappingType` for deobfuscation mappings.
*   `ScriptContext` and its sub-contexts, providing the core API.
*   The main `Script` interface with `name`, `version`, `description`, `options`, `load`, `unload`, `on` properties.

This comprehensive typing ensures that script developers have a clear understanding of the available functionalities and how to interact with Slicer programmatically.
Sources:
*   [package.json:33]()
*   [script/index.d.ts]()
*   [script/package.json:1-12]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crowdin.yml](crowdin.yml)
- [src/lib/components/editor/search.svelte](src/lib/components/editor/search.svelte)
- [src/lib/components/menu/export_all.svelte](src/lib/components/menu/export_all.svelte)
- [src/lib/event/handler.ts](src/lib/event/handler.ts)
- [src/lib/event/index.ts](src/lib/event/index.ts)
- [src/lib/i18n.ts](src/lib/i18n.ts)
- [src/locale/cs.json](src/locale/cs.json)
- [src/locale/de.json](src/locale/de.json)
- [src/locale/en.json](src/locale/en.json)
- [src/locale/es.json](src/locale/es.json)

</details>



This page details the internationalization (i18n) system in slicer, covering how translations are stored, the conventions for translation keys, the structure of locale JSON files, the Crowdin synchronization process, and how scripts can provide their own translations.

## i18n Store and Translation Key Conventions

The core of slicer's internationalization is managed by the `src/lib/i18n.ts` module. This module provides a Svelte store `t` which is a derived store that provides a translation function. This function takes a `TranslationKey` and optional arguments, returning the translated string.

The `TranslationKey`s are simple strings following a hierarchical, dot-separated convention. For example, `menu.root.about` refers to the "About" item under the "slicer" root menu [src/locale/en.json:4-4](). This convention helps organize translations logically within the application's UI structure.

The `tl` function [src/lib/i18n.ts:81-81]() is a utility function that directly retrieves the translation from the `t` store, making it easier to use in non-Svelte contexts or when direct store subscription is not needed.

For dynamic content, translation keys can include placeholders like `{0}`, `{1}`, etc., which are replaced by provided arguments. For instance, `pane.structure.summary.total-classes` is defined as `"{0} class(es)"` [src/locale/en.json:130-130](), where `{0}` will be replaced by the number of classes.

The `tls` function [src/lib/i18n.ts:83-89]() allows retrieving all translation values that start with a specific group prefix, useful for displaying lists of related translated strings.

### Translation Key Examples

| Key                                   | English Translation [src/locale/en.json]() | Czech Translation [src/locale/cs.json]() | Spanish Translation [src/locale/es.json]() | German Translation [src/locale/de.json]() |
| :------------------------------------ | :----------------------------------------- | :--------------------------------------- | :--------------------------------------- | :---------------------------------------- |
| `menu.root.about`                     | "About"                                    | "O aplikaci"                             | "Acerca de"                              | "Info"                                    |
| `menu.file.open`                      | "Open"                                     | "Otevřít"                                | "Abrir"                                  | "Öffnen"                                  |
| `pane.loading`                        | "Loading..."                               | "Načítání..."                            | "Cargando..."                            | "Wird geladen..."                         |
| `pane.structure.summary.total-classes`| "{0} class(es)"                            | "{0} tříd(a/y)"                          | "{0} clase(s)"                           | "{0} Klasse(n)"                           |
| `editor.search.placeholder`           | "Search..."                                | "Hledat..."                              | "Buscar..."                              | "Suchen..."                               |

Sources:
- [src/lib/i18n.ts:1-89]()
- [src/locale/en.json:1-142]()
- [src/locale/cs.json:1-139]()
- [src/locale/es.json:1-137]()
- [src/locale/de.json:1-137]()
- [src/lib/components/editor/search.svelte:121-121]()

## Locale JSON Files

slicer stores its translations in JSON files located in the `src/locale/` directory. Each file corresponds to a specific locale, named using its two-letter ISO 639-1 code (e.g., `en.json` for English, `cs.json` for Czech, `de.json` for German, `es.json` for Spanish).

These JSON files contain key-value pairs where the key is the `TranslationKey` and the value is the translated string for that locale.

### Example: `src/locale/en.json`
```json
{
    "locale.none": "Robot",
    "menu.root": "slicer",
    "menu.root.about": "About",
    "menu.root.docs": "Documentation",
    "menu.root.theme": "Theme",
    // ...
    "pane.welcome.tips.0": "View our documentation at <a href=\"https://docs.slicer.run\" target=\"_blank\" class=\"text-blue-600 hover:text-blue-700 hover:underline\">docs.slicer.run</a>!",
    // ...
}
```
[src/locale/en.json:1-96]()

The `builtinLocales` map [src/lib/i18n.ts:6-10]() in `src/lib/i18n.ts` is populated by dynamically importing all JSON files from `src/locale/`. This ensures that all available built-in locales are registered at runtime.

Sources:
- [src/locale/en.json:1-142]()
- [src/locale/cs.json:1-139]()
- [src/locale/de.json:1-137]()
- [src/locale/es.json:1-137]()
- [src/lib/i18n.ts:6-10]()

## Crowdin Sync

slicer uses Crowdin for managing and synchronizing translations. The `crowdin.yml` configuration file defines how source files are mapped to translation files.

```yaml
files:
  - source: /src/locale/en.json
    translation: /src/locale/%two_letters_code%.json
```
[crowdin.yml:1-3]()

This configuration specifies that `src/locale/en.json` is the source file for all translations. Crowdin will then generate translated files in the `src/locale/` directory, using the two-letter language code (e.g., `cs.json`, `de.json`, `es.json`) for the filename. This automated process ensures that translations are consistently managed and updated.

Sources:
- [crowdin.yml:1-3]()

## Script-Provided Translations

slicer's scripting API allows external scripts to provide their own translations, extending the application's internationalization capabilities. This is managed through the `customLocales` writable store [src/lib/i18n.ts:12-12]() in `src/lib/i18n.ts`.

Scripts can add new translation keys and values for specific locales using the `add` function [src/lib/i18n.ts:15-32](). If a locale does not exist in the built-in locales, a stub is created to allow it to be selected. Similarly, the `remove` function [src/lib/i18n.ts:34-54]() allows scripts to remove their provided translations. If a custom locale becomes empty and is not a built-in locale, its stub is also removed.

This mechanism allows scripts to seamlessly integrate their UI elements and messages into the application's i18n system, ensuring a consistent user experience across both core features and script-provided functionalities.

### Internationalization Data Flow

The following diagram illustrates the data flow for internationalization, including how built-in and script-provided translations are loaded and used.

```mermaid
graph TD
    subgraph "File System"
        A[src/locale/en.json] -->|Source Translations| B(Crowdin)
        B -->|Translated JSONs| C[src/locale/cs.json]
        B -->|Translated JSONs| D[src/locale/de.json]
        B -->|Translated JSONs| E[src/locale/es.json]
    end

    subgraph "slicer Application (Runtime)"
        F[import.meta.glob("../locale/*.json")] -->|Load Built-in Locales| G(builtinLocales Map)
        H[Script API] -->|add(locale, key, value)| I(customLocales Map)
        H -->|remove(locale, key)| I

        J(locale Svelte Store) --> K(localeData Derived Store)
        G --> K
        I --> K

        K -->|Provides translated strings| L(t Svelte Store)
        L --> M(UI Components)
        L --> N(tl function)
        N --> O(EventHandler)
        N --> P(Other Modules)
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
    style O fill:#ccf,stroke:#333,stroke-width:2px
    style P fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Internationalization Data Flow**

Sources:
- [src/lib/i18n.ts:12-54]()
- [src/lib/event/handler.ts:2-2]()
- [src/lib/components/editor/search.svelte:15-15]()
- [src/lib/components/menu/export_all.svelte:4-4]()

### Code Entity to Natural Language Mapping

This diagram illustrates how specific code entities relate to the natural language strings they display, using the `t` and `tl` functions.

```mermaid
graph TD
    subgraph "Code Entities"
        A["src/lib/components/editor/search.svelte"] -->|Uses $t("editor.search.placeholder")| B["editor.search.placeholder"]
        A -->|Uses $t("editor.search.matches", currentMatch, totalMatches)| C["editor.search.matches"]
        A -->|Uses $t("editor.search.no-matches")| D["editor.search.no-matches"]
        A -->|Uses $t("editor.search.case-sensitive")| E["editor.search.case-sensitive"]
        A -->|Uses $t("editor.search.regex")| F["editor.search.regex"]
        A -->|Uses $t("editor.search.whole-word")| G["editor.search.whole-word"]
        A -->|Uses $t("editor.search.previous")| H["editor.search.previous"]
        A -->|Uses $t("editor.search.next")| I["editor.search.next"]
        A -->|Uses $t("editor.search.close")| J["editor.search.close"]

        K["src/lib/event/handler.ts"] -->|Uses tl("toast.info.title.duplicate.single")| L["toast.info.title.duplicate.single"]
        K -->|Uses tl("toast.info.duplicate.single", result.entry.name)| M["toast.info.duplicate.single"]
        K -->|Uses tl("toast.success.title.add")| N["toast.success.title.add"]
        K -->|Uses tl("toast.success.add.single", created[0].entry.name, time)| O["toast.success.add.single"]
        K -->|Uses tl("toast.success.add.multiple", created.length, time)| P["toast.success.add.multiple"]
        K -->|Uses tl("toast.error.title.generic")| Q["toast.error.title.generic"]
        K -->|Uses tl("toast.error.load", f.name)| R["toast.error.load"]

        S["src/lib/components/menu/export_all.svelte"] -->|Uses $t("menu.file.export-all.raw")| T["menu.file.export-all.raw"]
        S -->|Uses $t("menu.file.export-all.disasm")| U["menu.file.export-all.disasm"]
    end

    subgraph "Natural Language (English)"
        B_NL["Search..."]
        C_NL["{0} of {1} matches"]
        D_NL["No matches"]
        E_NL["Case sensitive"]
        F_NL["Regex"]
        G_NL["Whole word"]
        H_NL["Previous match"]
        I_NL["Next match"]
        J_NL["Close search"]

        L_NL["Duplicate entry"]
        M_NL["{0} is already loaded."]
        N_NL["Added to workspace"]
        O_NL["Added {0} in {1}ms"]
        P_NL["Added {0} entries in {1}ms"]
        Q_NL["Error"]
        R_NL["Failed to load {0}"]

        T_NL["Raw"]
        U_NL["Disassembled"]
    end

    B --> B_NL
    C --> C_NL
    D --> D_NL
    E --> E_NL
    F --> F_NL
    G --> G_NL
    H --> H_NL
    I --> I_NL
    J --> J_NL

    L --> L_NL
    M --> M_NL
    N --> N_NL
    O --> O_NL
    P --> P_NL
    Q --> Q_NL
    R --> R_NL

    T --> T_NL
    U --> U_NL
```
**Diagram: Code Entity to Natural Language Mapping**

Sources:
- [src/lib/i18n.ts:75-79]()
- [src/lib/i18n.ts:81-81]()
- [src/lib/components/editor/search.svelte:15-15]()
- [src/lib/components/editor/search.svelte:121-121]()
- [src/lib/components/editor/search.svelte:131-131]()
- [src/lib/components/editor/search.svelte:132-132]()
- [src/lib/components/editor/search.svelte:139-139]()
- [src/lib/components/editor/search.svelte:140-140]()
- [src/lib/components/editor/search.svelte:148-148]()
- [src/lib/components/editor/search.svelte:149-149]()
- [src/lib/components/editor/search.svelte:165-165]()
- [src/lib/components/editor/search.svelte:166-166]()
- [src/lib/components/editor/search.svelte:176-176]()
- [src/lib/components/editor/search.svelte:177-177]()
- [src/lib/components/editor/search.svelte:189-189]()
- [src/lib/components/editor/search.svelte:190-190]()
- [src/lib/components/editor/search.svelte:200-200]()
- [src/lib/components/editor/search.svelte:201-201]()
- [src/lib/event/handler.ts:78-78]()
- [src/lib/event/handler.ts:82-82]()
- [src/lib/event/handler.ts:93-93]()
- [src/lib/event/handler.ts:95-95]()
- [src/lib/event/handler.ts:149-149]()
- [src/lib/event/handler.ts:150-150]()
- [src/lib/event/handler.ts:167-167]()
- [src/lib/event/handler.ts:168-168]()
- [src/lib/event/handler.ts:173-173]()
- [src/lib/event/handler.ts:174-174]()
- [src/lib/event/handler.ts:179-179]()
- [src/lib/event/handler.ts:180-180]()
- [src/lib/components/menu/export_all.svelte:31-31]()
- [src/lib/components/menu/export_all.svelte:35-35]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/lib/components/icons/index.ts](src/lib/components/icons/index.ts)
- [src/lib/components/pane/code/code.svelte](src/lib/components/pane/code/code.svelte)
- [src/lib/components/pane/code/index.ts](src/lib/components/pane/code/index.ts)
- [src/lib/components/pane/search/dropdown.svelte](src/lib/components/pane/search/dropdown.svelte)
- [src/lib/components/pane/search/search.svelte](src/lib/components/pane/search/search.svelte)
- [src/lib/components/pane/structure/summary.svelte](src/lib/components/pane/structure/summary.svelte)
- [src/lib/disasm/index.ts](src/lib/disasm/index.ts)
- [src/lib/event/handler.ts](src/lib/event/handler.ts)
- [src/lib/event/index.ts](src/lib/event/index.ts)
- [src/lib/script.ts](src/lib/script.ts)
- [src/lib/workspace/analysis/index.ts](src/lib/workspace/analysis/index.ts)
- [src/lib/workspace/analysis/search.ts](src/lib/workspace/analysis/search.ts)
- [src/lib/workspace/analysis/types.ts](src/lib/workspace/analysis/types.ts)
- [src/lib/workspace/analysis/worker.ts](src/lib/workspace/analysis/worker.ts)
- [src/lib/workspace/index.ts](src/lib/workspace/index.ts)
- [src/locale/en.json](src/locale/en.json)
- [vite.config.ts](vite.config.ts)

</details>



This page provides definitions for terms specific to the Slicer codebase, offering insights into their purpose, implementation, and relevant code locations.

## Entry
An `Entry` represents a single item within the workspace, such as a file, an archive, a class, or a member of a class. It encapsulates the data and metadata associated with that item.
[src/lib/workspace/index.ts:58-63]()

### EntryType
`EntryType` is an enum that categorizes the type of an `Entry`. This helps in determining how an entry should be processed or displayed.
Possible values include:
*   `FILE`: A generic file.
*   `ARCHIVE`: A compressed archive (e.g., ZIP, JAR).
*   `CLASS`: A Java class file, identified after analysis.
*   `MEMBER`: A specific method or field within a `CLASS` entry.
*   `BINARY_XML`: An Android binary XML file.
[src/lib/workspace/index.ts:30-38]()

### ClassEntry
A `ClassEntry` is a specialized `Entry` representing a Java class. It extends the base `Entry` interface with properties specific to class analysis, such as the parsed bytecode `Node`, detected `entryPoints`, and `characteristics`.
[src/lib/workspace/index.ts:70-75]()

### MemberEntry
A `MemberEntry` is a further specialization of `ClassEntry`, representing a specific method or field within a class. It includes a `member` property that holds the details of the method or field.
[src/lib/workspace/index.ts:77-80]()

## Workspace
The `Workspace` refers to the collection of all `Entry` objects currently loaded and managed by Slicer. It's where all loaded files, archives, and analyzed classes reside. The `entries` writable store holds a `Map` of entry names to `Entry` objects.
[src/lib/workspace/index.ts:171]()

## Pane
A `Pane` is a UI component that displays specific content within the Slicer application. Panes are highly customizable and can be arranged by the user. Examples include the project tree, code viewer, and search results.
[src/locale/en.json:68-72]()

## Tab
A `Tab` represents a specific view or document open within a `Pane`. Each tab has a `TabType` and can display different kinds of content, such as code, a class structure, or a graph.
[src/lib/script.ts:144-156]()

### TabPosition
`TabPosition` defines where a tab is located within the UI layout. This can influence how tabs are rendered and managed.
[src/lib/event/handler.ts:27]()

## Disassembler
A `Disassembler` is an interface for tools that convert bytecode (like Java `.class` files) into human-readable source code. Slicer supports multiple disassembler backends.
[src/lib/disasm/index.ts:11-22]()

### Built-in Disassemblers
Slicer includes several built-in disassemblers, each with its own strengths and characteristics:
*   **JASM**: A custom disassembler for Java bytecode, often used for low-level views.
    [src/lib/disasm/builtin/jasm.ts]()
*   **CFR**: A popular Java decompiler.
    [src/lib/disasm/builtin/cfr.ts]()
*   **Procyon**: Another well-known Java decompiler.
    [src/lib/disasm/builtin/procyon.ts]()
*   **Vineflower (VF)**: A modern Java decompiler.
    [src/lib/disasm/builtin/vf.ts]()
*   **Slicer**: A custom disassembler, likely for specific internal representations or optimizations.
    [src/lib/disasm/builtin/slicer.ts]()

These disassemblers are managed by the `all` writable store in `src/lib/disasm/index.ts:24-32` and can be added or removed dynamically.

## Interpretation
`Interpretation` defines how the content of an `Entry` is displayed in the code pane. This enum dictates the rendering mode, such as plain text, hexadecimal, or decompiled class code.
[src/lib/components/pane/code/index.ts:8-13]()

### Interpretation Detection
The `detectInterpretation` function determines the most suitable `Interpretation` for a given `Entry` based on its type and extension.
[src/lib/components/pane/code/index.ts:34-41]()

## Transformer
A `Transformer` is a mechanism to modify the bytecode or data of an `Entry`. These can be used for various purposes, such as deobfuscation or code manipulation. Transformers can be applied at different `TransformationPoint`s in the analysis pipeline.
[src/lib/workspace/analysis/transform.ts]()

## Mapping
`Mapping` refers to the process and data used to rename obfuscated identifiers (like class, method, and field names) back to their original, more readable names. Slicer supports various mapping formats.
[src/lib/workspace/analysis/mapping/index.ts]()

## AnalysisState
`AnalysisState` is an enum that tracks the current level of analysis performed on an `Entry`.
*   `NONE`: No analysis has been performed.
*   `PARTIAL`: Basic analysis has been completed (e.g., magic header detection, basic class parsing).
*   `FULL`: Comprehensive analysis, including full class node parsing and characteristic detection.
[src/lib/workspace/analysis/index.ts:17-21]()

## EntryPointType
`EntryPointType` is an enum that identifies common entry points in Java applications, such as `main` methods, Java agents, or specific plugin entry points for platforms like Bukkit, BungeeCord, Velocity, Forge, and Fabric. These are detected during the analysis phase.
[src/lib/workspace/analysis/types.ts:10-20]()
[src/lib/components/pane/structure/summary.svelte:134-141]()

## CharacteristicType
`CharacteristicType` is an enum that describes notable characteristics of a class, such as whether it's an annotation, enum, interface, or if it contains native methods. These are also detected during analysis.
[src/lib/workspace/analysis/types.ts:20]()
[src/lib/components/pane/structure/summary.svelte:142]()

## ProtoScript
A `ProtoScript` is an internal representation of a user-provided script before it is fully loaded and executed. It contains metadata like the script's URL, name, ID, and its current `ScriptState`.
[src/lib/script.ts:72-79]()

### ScriptState
`ScriptState` indicates the current status of a `ProtoScript`.
*   `UNLOADED`: The script is not active.
*   `LOADED`: The script has been successfully loaded and is active.
*   `FAILED`: The script failed to load or execute.
[src/lib/script.ts:66-70]()

## ScriptContext
`ScriptContext` provides the API and environment for user-defined scripts to interact with Slicer. It exposes various functionalities, such as workspace manipulation, UI interactions, and event handling.
[src/lib/script.ts:55]()

## Cancellable
A `Cancellable` is a utility type that wraps an asynchronous operation, allowing it to be cancelled before completion. This is crucial for long-running tasks like disassembling large files or performing extensive searches, preventing resource waste and improving responsiveness.
[src/lib/utils/index.ts:10]()
[src/lib/disasm/index.ts:4]()
[src/lib/components/pane/code/code.svelte:28]()

## Persisted Store
A `persisted store` is a Svelte store whose value is automatically saved to and loaded from persistent storage (e.g., `localStorage` or `IndexedDB`). This allows user preferences and application state to persist across browser sessions.
[src/lib/state.ts]()

## GraphType
`GraphType` is an enum used to specify the type of graph to be displayed, such as a control flow graph, call graph, or inheritance graph.
[src/lib/workspace/analysis/graphs/types.ts]()

## HPROF
`HPROF` refers to the Heap Profiling format, a binary format used to dump the Java heap. Slicer can parse and analyze HPROF files.
[src/lib/reader/hprof.ts]()

## AXML
`AXML` stands for Android Binary XML. This is a compact binary representation of XML files used in Android applications (e.g., `AndroidManifest.xml`, layout files). Slicer can interpret and display these files.
[src/lib/reader/axml.ts]()
[src/lib/components/pane/code/index.ts:81-89]()

## JASM
`JASM` is a custom disassembler backend for Java bytecode, developed as part of the Katana Project. It provides a low-level, assembly-like view of Java class files.
[package.json:30]()
[vite.config.ts:22]()
[src/lib/disasm/builtin/jasm.ts]()

## Analysis Worker
An `AnalysisWorker` is a Web Worker responsible for performing computationally intensive analysis tasks in the background, preventing the main UI thread from freezing. These workers handle tasks like bytecode parsing, entry point detection, and characteristic collection.
[src/lib/workspace/analysis/worker.ts]()
[src/lib/workspace/analysis/index.ts:12-13]()

## SearchQuery
A `SearchQuery` object defines the parameters for a search operation within the workspace. It includes the `QueryType` (e.g., string, regex), the search `value`, `SearchMode` (e.g., partial match, exact match), and whether to search for `ref`erences.
[src/lib/workspace/analysis/search.ts:10-15]()
[src/lib/components/pane/search/search.svelte:51]()

## SearchMode
`SearchMode` specifies how the search query should be matched against the content.
*   `PARTIAL_MATCH`: Matches if the query is a substring.
*   `EXACT_MATCH`: Matches only if the query is identical.
*   `REGEX`: Treats the query as a regular expression.
[src/lib/workspace/analysis/search.ts:17-21]()
[src/lib/components/pane/search/search.svelte:26]()

## SearchResult
A `SearchResult` object contains the details of a single match found during a search operation, including the `entry` where it was found and the matched `value`.
[src/lib/workspace/analysis/search.ts:23-26]()
[src/lib/components/pane/search/search.svelte:29]()

## QueryType
`QueryType` defines the nature of the search query.
*   `STRING`: A plain text string.
*   `REGEX`: A regular expression.
[src/lib/workspace/analysis/search.ts:28-31]()
[src/lib/components/pane/search/search.svelte:25]()

## Code Pointers Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Entry["Entry (File, Archive, Class, Member)"]
        NL_EntryType["EntryType (FILE, ARCHIVE, CLASS, MEMBER, BINARY_XML)"]
        NL_ClassEntry["ClassEntry (Java Class)"]
        NL_MemberEntry["MemberEntry (Method/Field)"]
        NL_Workspace["Workspace (Collection of Entries)"]
        NL_Pane["Pane (UI Component)"]
        NL_Tab["Tab (View within a Pane)"]
        NL_TabPosition["TabPosition (Tab Layout)"]
        NL_Disassembler["Disassembler (Bytecode to Source)"]
        NL_Interpretation["Interpretation (Content Display Mode)"]
        NL_Transformer["Transformer (Bytecode Modifier)"]
        NL_Mapping["Mapping (Deobfuscation Data)"]
        NL_AnalysisState["AnalysisState (Analysis Progress)"]
        NL_EntryPointType["EntryPointType (App Entry Points)"]
        NL_CharacteristicType["CharacteristicType (Class Properties)"]
        NL_ProtoScript["ProtoScript (Script Definition)"]
        NL_ScriptState["ScriptState (Script Status)"]
        NL_ScriptContext["ScriptContext (Script API)"]
        NL_Cancellable["Cancellable (Cancelable Async Ops)"]
        NL_PersistedStore["Persisted Store (Persistent State)"]
        NL_GraphType["GraphType (Type of Graph)"]
        NL_HPROF["HPROF (Heap Dump Format)"]
        NL_AXML["AXML (Android Binary XML)"]
        NL_JASM["JASM (Custom Java Disassembler)"]
        NL_AnalysisWorker["Analysis Worker (Background Analysis)"]
        NL_SearchQuery["SearchQuery (Search Parameters)"]
        NL_SearchMode["SearchMode (Match Type)"]
        NL_SearchResult["SearchResult (Single Match)"]
        NL_QueryType["QueryType (Query Format)"]
    end

    subgraph "Code Entity Space"
        CE_Entry["Entry interface (src/lib/workspace/index.ts:58-63)"]
        CE_EntryType["EntryType enum (src/lib/workspace/index.ts:30-38)"]
        CE_ClassEntry["ClassEntry interface (src/lib/workspace/index.ts:70-75)"]
        CE_MemberEntry["MemberEntry interface (src/lib/workspace/index.ts:77-80)"]
        CE_EntriesStore["entries writable store (src/lib/workspace/index.ts:171)"]
        CE_PaneLocale["pane.* locale keys (src/locale/en.json:68-72)"]
        CE_TabInterface["Tab interface (src/lib/script.ts:144-156)"]
        CE_TabPositionEnum["TabPosition enum (src/lib/event/handler.ts:27)"]
        CE_DisassemblerInterface["Disassembler interface (src/lib/disasm/index.ts:11-22)"]
        CE_InterpretationEnum["Interpretation enum (src/lib/components/pane/code/index.ts:8-13)"]
        CE_DetectInterpretationFn["detectInterpretation() (src/lib/components/pane/code/index.ts:34-41)"]
        CE_TransformFn["transform() (src/lib/workspace/analysis/transform.ts)"]
        CE_MappingsStore["mappings writable store (src/lib/workspace/analysis/mapping/index.ts)"]
        CE_AnalysisStateEnum["AnalysisState enum (src/lib/workspace/analysis/index.ts:17-21)"]
        CE_EntryPointTypeEnum["EntryPointType enum (src/lib/workspace/analysis/types.ts:10-20)"]
        CE_CharacteristicTypeEnum["CharacteristicType enum (src/lib/workspace/analysis/types.ts:22-30)"]
        CE_ProtoScriptInterface["ProtoScript interface (src/lib/script.ts:72-79)"]
        CE_ScriptStateEnum["ScriptState enum (src/lib/script.ts:66-70)"]
        CE_ScriptContextInterface["ScriptContext interface (src/lib/script.ts:55)"]
        CE_CancellableType["Cancellable type (src/lib/utils/index.ts:10)"]
        CE_PersistedStoreFn["persisted store functions (src/lib/state.ts)"]
        CE_GraphTypeEnum["GraphType enum (src/lib/workspace/analysis/graphs/types.ts)"]
        CE_HPROFReader["HPROF reader (src/lib/reader/hprof.ts)"]
        CE_AXMLReader["AXML reader (src/lib/reader/axml.ts)"]
        CE_JASMDep["@run-slicer/jasm (package.json:30)"]
        CE_AnalysisWorkerClass["AnalysisWorker class (src/lib/workspace/analysis/worker.ts)"]
        CE_SearchQueryInterface["SearchQuery interface (src/lib/workspace/analysis/search.ts:10-15)"]
        CE_SearchModeEnum["SearchMode enum (src/lib/workspace/analysis/search.ts:17-21)"]
        CE_SearchResultInterface["SearchResult interface (src/lib/workspace/analysis/search.ts:23-26)"]
        CE_QueryTypeEnum["QueryType enum (src/lib/workspace/analysis/search.ts:28-31)"]
    end

    NL_Entry --> CE_Entry
    NL_EntryType --> CE_EntryType
    NL_ClassEntry --> CE_ClassEntry
    NL_MemberEntry --> CE_MemberEntry
    NL_Workspace --> CE_EntriesStore
    NL_Pane --> CE_PaneLocale
    NL_Tab --> CE_TabInterface
    NL_TabPosition --> CE_TabPositionEnum
    NL_Disassembler --> CE_DisassemblerInterface
    NL_Interpretation --> CE_InterpretationEnum
    NL_Interpretation --> CE_DetectInterpretationFn
    NL_Transformer --> CE_TransformFn
    NL_Mapping --> CE_MappingsStore
    NL_AnalysisState --> CE_AnalysisStateEnum
    NL_EntryPointType --> CE_EntryPointTypeEnum
    NL_CharacteristicType --> CE_CharacteristicTypeEnum
    NL_ProtoScript --> CE_ProtoScriptInterface
    NL_ScriptState --> CE_ScriptStateEnum
    NL_ScriptContext --> CE_ScriptContextInterface
    NL_Cancellable --> CE_CancellableType
    NL_PersistedStore --> CE_PersistedStoreFn
    NL_GraphType --> CE_GraphTypeEnum
    NL_HPROF --> CE_HPROFReader
    NL_AXML --> CE_AXMLReader
    NL_JASM --> CE_JASMDep
    NL_AnalysisWorker --> CE_AnalysisWorkerClass
    NL_SearchQuery --> CE_SearchQueryInterface
    NL_SearchMode --> CE_SearchModeEnum
    NL_SearchResult --> CE_SearchResultInterface
    NL_QueryType --> CE_QueryTypeEnum
```
Sources:
[src/lib/workspace/index.ts:58-63]()
[src/lib/workspace/index.ts:30-38]()
[src/lib/workspace/index.ts:70-75]()
[src/lib/workspace/index.ts:77-80]()
[src/lib/workspace/index.ts:171]()
[src/locale/en.json:68-72]()
[src/lib/script.ts:144-156]()
[src/lib/event/handler.ts:27]()
[src/lib/disasm/index.ts:11-22]()
[src/lib/components/pane/code/index.ts:8-13]()
[src/lib/components/pane/code/index.ts:34-41]()
[src/lib/workspace/analysis/transform.ts]()
[src/lib/workspace/analysis/mapping/index.ts]()
[src/lib/workspace/analysis/index.ts:17-21]()
[src/lib/workspace/analysis/types.ts:10-20]()
[src/lib/components/pane/structure/summary.svelte:134-141]()
[src/lib/workspace/analysis/types.ts:20]()
[src/lib/components/pane/structure/summary.svelte:142]()
[src/lib/script.ts:72-79]()
[src/lib/script.ts:66-70]()
[src/lib/script.ts:55]()
[src/lib/utils/index.ts:10]()
[src/lib/disasm/index.ts:4]()
[src/lib/components/pane/code/code.svelte:28]()
[src/lib/state.ts]()
[src/lib/workspace/analysis/graphs/types.ts]()
[src/lib/reader/hprof.ts]()
[src/lib/reader/axml.ts]()
[src/lib/components/pane/code/index.ts:81-89]()
[package.json:30]()
[vite.config.ts:22]()
[src/lib/disasm/builtin/jasm.ts]()
[src/lib/workspace/analysis/worker.ts]()
[src/lib/workspace/analysis/index.ts:12-13]()
[src/lib/workspace/analysis/search.ts:10-15]()
[src/lib/components/pane/search/search.svelte:51]()
[src/lib/workspace/analysis/search.ts:17-21]()
[src/lib/components/pane/search/search.svelte:26]()
[src/lib/workspace/analysis/search.ts:23-26]()
[src/lib/components/pane/search/search.svelte:29]()
[src/lib/workspace/analysis/search.ts:28-31]()
[src/lib/components/pane/search/search.svelte:25]()

## Data Flow for Code Pane Interpretation

```mermaid
graph TD
    A[User opens Entry in Code Pane] --> B{Entry Type?};

    B -- "EntryType.CLASS or EntryType.MEMBER" --> C[detectInterpretation(Entry) -> Interpretation.CLASS];
    B -- "EntryType.BINARY_XML" --> D[detectInterpretation(Entry) -> Interpretation.BINARY_XML];
    B -- "Other EntryType" --> E[detectInterpretation(Entry) -> Interpretation.TEXT or Interpretation.HEX];

    C --> F[User selects Disassembler];
    D --> G[AXML Reader Worker];
    E --> H[Text/Hex Reader Worker];

    F --> I[disassemble(ClassEntry, Disassembler) or disassembleMethod(MemberEntry, Member, Disassembler)];
    I --> J{Disassembler Cache?};
    J -- "Cache Hit" --> K[Return Cached Value];
    J -- "Cache Miss" --> L[Disassembler Worker (e.g., JASM, CFR, VF, Procyon)];

    L --> M[Raw Disassembly Output];
    K --> N[CodeMirror Editor];
    M --> N;
    G --> N;
    H --> N;

    N --> O[Code Pane UI (src/lib/components/pane/code/code.svelte)];

    subgraph "Code Entities"
        CE_Entry["Entry (src/lib/workspace/index.ts:58-63)"]
        CE_EntryType["EntryType (src/lib/workspace/index.ts:30-38)"]
        CE_InterpretationEnum["Interpretation (src/lib/components/pane/code/index.ts:8-13)"]
        CE_DetectInterpretationFn["detectInterpretation() (src/lib/components/pane/code/index.ts:34-41)"]
        CE_DisassemblerInterface["Disassembler (src/lib/disasm/index.ts:11-22)"]
        CE_DisassembleFn["disassemble() (src/lib/disasm/index.ts:129-140)"]
        CE_DisassembleMethodFn["disassembleMethod() (src/lib/disasm/index.ts:142-160)"]
        CE_DisassemblerCache["DisassemblyCache (src/lib/disasm/index.ts:59-61)"]
        CE_AXMLWorker["w.axml() (src/lib/components/pane/code/index.ts:81-89)"]
        CE_HexWorker["w.hex() (src/lib/components/pane/code/index.ts:79-80)"]
        CE_CodeEditorComponent["CodeEditor (src/lib/components/editor/editor.svelte)"]
        CE_CodePaneSvelte["code.svelte (src/lib/components/pane/code/code.svelte)"]
    end

    A --> CE_Entry;
    B --> CE_EntryType;
    C --> CE_InterpretationEnum;
    D --> CE_InterpretationEnum;
    E --> CE_InterpretationEnum;
    B --> CE_DetectInterpretationFn;
    F --> CE_DisassemblerInterface;
    I --> CE_DisassembleFn;
    I --> CE_DisassembleMethodFn;
    J --> CE_DisassemblerCache;
    G --> CE_AXMLWorker;
    H --> CE_HexWorker;
    N --> CE_CodeEditorComponent;
    O --> CE_CodePaneSvelte;
```
Sources:
[src/lib/workspace/index.ts:58-63]()
[src/lib/workspace/index.ts:30-38]()
[src/lib/components/pane/code/index.ts:8-13]()
[src/lib/components/pane/code/index.ts:34-41]()
[src/lib/disasm/index.ts:11-22]()
[src/lib/disasm/index.ts:129-140]()
[src/lib/disasm/index.ts:142-160]()
[src/lib/disasm/index.ts:59-61]()
[src/lib/components/pane/code/index.ts:81-89]()
[src/lib/components/pane/code/index.ts:79-80]()
[src/lib/components/editor/editor.svelte]()
[src/lib/components/pane/code/code.svelte]()