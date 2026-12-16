<!-- source: DeepWiki mcp.deepwiki.com · repo Zettlr/Zettlr · page 6 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/config.yml
- .vscode/settings.json
- .yarnrc.yml
- CHANGELOG.md
- CONTRIBUTING.md
- forge.config.js
- package.json
- scripts/assets/nightly-index.php
- scripts/assets/nightly-sm_preview.png
- scripts/get-pandoc.sh
- static/defaults/pandoc-defaults-schema.json
- tsconfig.json
- webpack.main.config.js
- webpack.renderer.config.js
- webpack.rules.js
- yarn.lock

</details>



This guide provides a high-level overview for developers working on the Zettlr codebase. It covers the development environment, the service-oriented architecture, the build system, and testing workflows. Zettlr is an Electron-based application built with TypeScript and Vue.js, utilizing a Service Provider pattern to manage complexity.

For deep dives into specific subsystems, refer to the child pages linked throughout this guide.

## Development Environment Setup

Zettlr requires a modern Node.js environment and several system-level utilities to handle document processing and internationalization.

### Prerequisites
- **Node.js**: v20 or later [package.json:1-153]()
- **Yarn**: Package manager (v4+ recommended) [.yarnrc.yml:1-10]()
- **System Utilities**: `cURL`, `unzip`, and `jq` (required for scripts like Pandoc retrieval and i18n workflows).

### Initial Setup
To prepare the repository for development:
```bash
git clone https://github.com/Zettlr/Zettlr.git
cd Zettlr
yarn install
```
The project uses `node-modules` linking via Yarn [.yarnrc.yml:7]().

### Development Commands
Commonly used scripts defined in `package.json`:
| Command | Description |
|---------|-------------|
| `yarn start` | Launches Zettlr in development mode via `scripts/test-gui` [package.json:19]() |
| `yarn lint` | Runs ESLint and `vue-tsc` for type checking [package.json:41]() |
| `yarn test` | Executes the Mocha unit test suite [package.json:36]() |
| `yarn package` | Bundles the app for the current platform using Electron Forge [package.json:20]() |

Sources: [package.json:18-44](), [.yarnrc.yml:1-10]()

## Architecture Overview

Zettlr follows a strict separation between the **Main Process** (Node.js) and **Renderer Processes** (Chromium).

### Service Provider Pattern
The Main Process logic is encapsulated within "Service Providers." These modules are managed by an `AppServiceContainer` and follow a `ProviderContract`. Key providers include:
- `ConfigProvider`: Handles application settings.
- `FSAL`: The File System Abstraction Layer.
- `DocumentManager`: Manages the state of open files and tabs.
- `WindowProvider`: Orchestrates the creation of `BrowserWindow` instances.

### System Mapping: Natural Language to Code Entities

The following diagram maps high-level system concepts to their specific implementations in the codebase.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Configuration"]
        B["File System Access"]
        C["Markdown Editing"]
        D["State Management"]
    end

    subgraph "Code Entity Space"
        A --> ConfigProvider["ConfigProvider<br>(source/app/service-providers/config)"]
        B --> FSAL["FSAL<br>(source/app/service-providers/fsal)"]
        C --> CodeMirror["CodeMirror 6<br>(source/common/modules/markdown-editor)"]
        D --> Pinia["Pinia Stores<br>(source/pinia)"]
    end
    
    FSAL --> AnyDescriptor["AnyDescriptor Type Hierarchy<br>(source/types/fsal.ts)"]
    ConfigProvider --> DataJSON["data.json Constants<br>(source/common/data.json)"]
```
Sources: [package.json:48-153](), [tsconfig.json:20-25](), [webpack.main.config.js:45-52]()

## Build System & CI/CD

Zettlr's build pipeline uses **Webpack** for bundling, **Electron Forge** for packaging, and **Electron Builder** for distribution.

### Build Pipeline Logic
1. **Asset Generation**: The `generateAssets` hook in `forge.config.js` retrieves the Git hash and ensures Pandoc is bundled [forge.config.js:92-101]().
2. **Pandoc Bundling**: The `scripts/get-pandoc.sh` script downloads platform-specific binaries (v3.10) [scripts/get-pandoc.sh:8-16]().
3. **Main Process**: Bundled via `webpack.main.config.js` [webpack.main.config.js:1-55]().
4. **Renderer Process**: Bundled via `webpack.renderer.config.js`, using `vue-loader` for SFCs [webpack.renderer.config.js:1-64]().

For details on the CI/CD workflows and signing, see **[Build System & CI/CD Pipeline](#6.1)**.

Sources: [forge.config.js:85-146](), [webpack.main.config.js:17-55](), [webpack.renderer.config.js:37-64](), [scripts/get-pandoc.sh:1-142]()

## File Types & Data Structures

Zettlr abstracts the file system into a hierarchy of **Descriptors**. This allows the UI to interact with files without direct `fs` calls.

- **MDFileDescriptor**: Represents Markdown files with parsed metadata.
- **DirDescriptor**: Represents directories/workspaces.
- **FSAL Cache**: A persistence layer for file metadata to ensure fast startups.

For documentation on core TypeScript types and the `data.json` constants, see **[File Types & Data Structures](#6.2)**.

Sources: [tsconfig.json:1-34](), [package.json:152]()

## Testing Infrastructure

Zettlr employs a multi-tiered testing strategy:
- **Unit Tests**: Powered by Mocha and JSDOM, focusing on AST parsing, URI utilities, and the FSAL cache [package.json:35-37]().
- **GUI Tests**: A custom harness in `scripts/test-gui` allows for testing the application in a controlled development environment [package.json:37]().

**Test Execution Flow**
```mermaid
flowchart LR
    subgraph "Test Suite"
        Mocha["Mocha Runner"]
        JSDOM["JSDOM Environment"]
        TestUtils["codemirror-test-utils"]
    end

    subgraph "Target Areas"
        AST["Markdown AST Parsing"]
        FSAL["FSAL Cache Logic"]
        Search["Full-Text Search Engine"]
    end

    Mocha --> JSDOM
    Mocha --> TestUtils
    JSDOM --> AST
    TestUtils --> AST
    Mocha --> FSAL
    Mocha --> Search
```

For details on test coverage and writing new tests, see **[Testing Infrastructure](#6.3)**.

Sources: [package.json:35-37](), [CHANGELOG.md:54-55]()

## Shared UI Component Library

To maintain visual consistency across multiple windows (Main, Preferences, Stats, etc.), Zettlr uses a shared Vue component library located in `source/common/vue`.

- **Form Controls**: Standardized inputs like `TextControl`, `SelectControl`, and `TokenList`.
- **Window Chrome**: Components for the `WindowToolbar`, `WindowStatusbar`, and `SplitView` layout.
- **CodeEditor**: A wrapper around the CodeMirror 6 instance used for snippets and CSS editing.

For a catalog of available components and their props, see **[Shared Vue Component Library](#6.4)**.

Sources: [webpack.renderer.config.js:52-57](), [webpack.rules.js:33-41](), [CHANGELOG.md:47-49]()

## Contributing Guidelines

1. **AI Usage**: Contributors must be transparent about the use of LLMs in their code or documentation [CONTRIBUTING.md:151-162]().
2. **Translations**: Improvements to `*.po` files in `static/lang` are welcomed via Pull Request [CONTRIBUTING.md:113-132]().
3. **Code Style**: All code must pass the `yarn lint` check, which enforces ESLint rules and TypeScript strictness [package.json:41](), [tsconfig.json:8-15]().

Sources: [CONTRIBUTING.md:1-162](), [package.json:38-41]()

---

