<!-- source: DeepWiki mcp.deepwiki.com · repo Zettlr/Zettlr · page 1 Zettlr Overview · fetched 2026-11-12 -->

# Zettlr Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .yarnrc.yml
- CHANGELOG.md
- CITATION.cff
- LICENSE
- README.md
- forge.config.js
- package.json
- resources/.gitignore
- resources/screenshots/zettlr_view.png
- resources/screenshots/zettlr_view_dark.png
- scripts/get-pandoc.sh
- tsconfig.json
- webpack.main.config.js
- webpack.renderer.config.js
- webpack.rules.js
- yarn.lock

</details>



This page provides a comprehensive technical overview of Zettlr's architecture, core systems, and operational flow. It is intended for developers and technical contributors who want to understand the internal workings of the application. For installation and basic usage information, see [Installation & Getting Started](#1.1).

## What is Zettlr?

Zettlr is an open-source Markdown editor designed as a comprehensive publication workbench for writers, academics, and researchers. Built on Electron, it provides a cross-platform desktop application that combines a powerful Markdown editor with academic writing features, knowledge management, and robust document export capabilities via Pandoc.

Key features include:
- **Privacy-first design**: Your notes remain local and private [README.md:71-71]().
- **Citation management**: Deep integration with reference managers like Zotero and JabRef [README.md:72-73]().
- **Publication focus**: Support for LaTeX, Word templates, and professional export pipelines [README.md:75-78]().
- **Knowledge Management**: Built-in support for Zettelkasten techniques [README.md:82-82]().

Sources: [README.md:1-15](), [README.md:69-85](), [CITATION.cff:1-4]()

## High-Level Architecture

Zettlr follows an Electron-based architecture consisting of a **Main Process** and multiple **Renderer Processes**. The application logic is heavily modularized using a **Service Provider** pattern.

**Diagram: High-Level Architecture Overview**

```mermaid
graph TD
    subgraph "MainProcess [source/main.ts]"
        AppServiceContainer["AppServiceContainer"]
        WindowManager["WindowProvider"]
        FSAL["FSAL (File System Abstraction Layer)"]
    end

    subgraph "RendererProcess [source/win-main/index.ts]"
        VueApp["Vue Application"]
        Pinia["Pinia Stores"]
        CM6["CodeMirror 6 Editor"]
    end

    AppServiceContainer --> WindowManager
    AppServiceContainer --> FSAL
    WindowManager -- "Creates" --> VueApp
    FSAL -- "File Events" --> Pinia
    Pinia -- "State" --> VueApp
    VueApp -- "User Input" --> CM6
    CM6 -- "IPC" --> AppServiceContainer
```

The application is structured around these core components:
- **Main Process**: Entry point is `source/main.ts` [webpack.main.config.js:19-19](). It coordinates the lifecycle, manages windows, and hosts the `AppServiceContainer`.
- **Renderer Processes**: Each window (Main, Preferences, etc.) is a Vue-based application [webpack.renderer.config.js:9-15]().
- **IPC Bridge**: Communication occurs via a preload script located at `source/common/modules/preload/index.ts` [forge.config.js:79-81]().

Sources: [webpack.main.config.js:17-21](), [forge.config.js:59-83](), [package.json:16-16]()

## Service Provider Architecture

Zettlr implements a service provider pattern where core functionalities are encapsulated into providers registered within the `AppServiceContainer`. This facilitates dependency injection and clear separation of concerns.

**Diagram: System Service Mapping**

```mermaid
graph LR
    subgraph "ServiceProviders [source/app/service-providers]"
        Config["ConfigProvider"]
        FSALService["FSAL (File System)"]
        DocManager["DocumentManager"]
        WinProv["WindowProvider"]
        Citeproc["CiteprocProvider"]
    end

    subgraph "CodeEntities"
        ConfigContract["ProviderContract"]
        AppContainer["AppServiceContainer"]
    end

    AppContainer -- "manages" --> Config
    AppContainer -- "manages" --> FSALService
    AppContainer -- "manages" --> DocManager
    
    Config -- "implements" --> ConfigContract
```

Key service providers include:
- **ConfigProvider**: Manages application configuration and preferences [package.json:104-105]().
- **FSAL**: Abstracts file system operations into descriptors like `MDFileDescriptor` [package.json:94-94]().
- **DocumentManager**: Controls the lifecycle of open documents and the `DocumentTree`.
- **WindowProvider**: Factory for creating `BrowserWindow` instances using `generateRendererEntrypoint` [forge.config.js:74-83]().

For details on the service pattern, see [Main Process & Service Providers](#2.1).

Sources: [forge.config.js:74-83](), [package.json:48-153]()

## Core Systems

### File System Abstraction Layer (FSAL)
The FSAL ensures that Zettlr interacts with the disk in a platform-agnostic way. It utilizes `chokidar` for file watching [package.json:94-94]() and maintains a cache to improve performance.
For detailed information, see [File System Abstraction Layer (FSAL)](#3).

### Markdown Editor
Zettlr uses **CodeMirror 6** for its editor [package.json:50-80](). It features a custom parser based on **Lezer** [package.json:81-84]() and provides live-rendering for images, math (via KaTeX [package.json:104-104]()), and diagrams (via Mermaid [package.json:109-109]()).
For details, see [Markdown Editor](#4).

### Export and Import System
The export system is powered by **Pandoc** [scripts/get-pandoc.sh:8-8](). Zettlr bundles specific Pandoc binaries for each platform (macOS, Windows, Linux) and architecture (x64, ARM) [forge.config.js:108-142]().
For more details, see [Export & Import System](#5.2).

## Application Lifecycle

Zettlr's lifecycle involves environment validation, service booting, and window restoration.

1. **Initialization**: The main process checks for environment variables like `ZETTLR_DISABLE_UPDATE_CHECK` [forge.config.js:88-90]().
2. **Booting**: Services are initialized.
3. **Shutdown**: Graceful handling of unsaved files and state persistence in `window_state.yml`.

For more details, see [Application Lifecycle](#2.2).

Sources: [forge.config.js:86-91](), [CHANGELOG.md:120-125]()

## Development and Build System

The build pipeline uses **Webpack** for bundling [webpack.main.config.js:1-4]() and **Electron Forge** for packaging [package.json:20-26](). 

- **Transpilation**: TypeScript is handled via `ts-loader` [webpack.rules.js:75-84]().
- **Packaging**: Forge hooks handle asset generation, such as downloading the correct Pandoc version [forge.config.js:9-57]().
- **Distribution**: Electron Builder is used for final production releases [package.json:27-32]().

For more details, see [Build System & CI/CD Pipeline](#6.1).

Sources: [package.json:18-44](), [forge.config.js:85-146](), [webpack.rules.js:1-85]()

## Configuration and Internationalization

- **Internationalization**: Zettlr uses `gettext-parser` [package.json:102-102]() and `.po` files for translations. Supported languages include German, French, Japanese, Turkish, and many others [CHANGELOG.md:18-21]().
- **Configuration**: Preferences are schema-driven, allowing for granular control over editor behavior, appearance, and Zettelkasten settings [CHANGELOG.md:104-105]().

For more information, see [Preferences & Configuration](#7.1) and [Internationalization System](#5.3).

Sources: [CHANGELOG.md:18-29](), [package.json:102-102]()

---

