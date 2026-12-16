# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/decompileIcon.png](media/decompileIcon.png)
- [package.json](package.json)

</details>



The `react-native-decompiler` is a specialized command-line tool designed to reconstruct readable JavaScript source code from bundled React Native and Webpack applications. It targets Android APKs (via `index.android.bundle`) and iOS IPAs (via `main.jsbundle`), as well as Webpack-based web bundles [README.md:13-24]().

The tool is intended for security researchers, developers performing forensics on legacy applications, and engineers needing to recover lost source code. It employs a multi-pass transformation pipeline that not only unpacks bundles but also reverses common minification patterns and transpilation artifacts [README.md:25-26]().

## System Architecture

The decompiler operates as a pipeline that transitions from raw file ingestion to a structured `Module` data model, which is then refined through three distinct plugin phases.

### Core Workflow

1.  **Ingestion**: Supported files (single bundles or folder-based chunks) are parsed into individual modules [README.md:115-122]().
2.  **Tagger Phase**: Analyzes module metadata to identify NPM packages, CSS content, or React components [README.md:127-127]().
3.  **Editor Phase**: Performs structural AST modifications, such as unwrapping comma operators or inlining Babel helpers [README.md:128-128]().
4.  **Decompiler Phase**: Reconstructs high-level logic, including JSX, ES6 classes, and imports/exports [README.md:129-129]().

### Code Entity Map

The following diagram maps the high-level conceptual stages to the primary classes and files that implement them.

**Decompilation Pipeline Mapping**
```mermaid
graph TD
    subgraph "Ingestion Space"
        A["CLI Input (-i)"] --> B["FileParserRouter"]
        B --> C["ReactNativeSingleParser"]
        B --> D["WebpackSingleParser"]
    end

    subgraph "Processing Space (Router)"
        C & D --> E["Module Class"]
        E --> F["Router.run()"]
        F --> G["Tagger Plugins"]
        F --> H["Editor Plugins"]
        F --> I["Decompiler Plugins"]
    end

    subgraph "Output Space"
        I --> J["ESLint / Prettier"]
        J --> K["Output Folder (-o)"]
    end

    style E stroke-width:4px
    style F stroke-width:4px
```
Sources: [package.json:8-11](), [README.md:125-129](), [README.md:58-59]()

## Getting Started

The tool can be executed directly via `npx` or installed globally.

### Quick Start
```sh
# Using npx
npx react-native-decompiler -i ./index.android.bundle -o ./output

# Using global install
npm i -g react-native-decompiler
rnd -i ./main.jsbundle -o ./output
```
Sources: [README.md:29-55]()

### Requirements
*   **Android**: Requires `apktool` to extract the bundle from the APK [README.md:75-97]().
*   **iOS**: Requires the `unzip` utility to access the IPA payload [README.md:101-113]().

For detailed installation steps and a full list of CLI flags (such as `--es6` or `--agressiveCache`), see [Getting Started](#1.1).

## Technical Foundation

The project is built with **TypeScript** and leverages the **Babel** ecosystem for AST manipulation [package.json:22-25, 54]().

### Project Composition
| Component | Responsibility |
| :--- | :--- |
| **Babel Parser/Traverse** | Used for reading and mutating JavaScript code structures [package.json:23-24](). |
| **Plugin Router** | Manages the execution order and multi-pass logic for transformations [README.md:125-135](). |
| **Patch-Package** | Used to extend type definitions for Babel and filesystem utilities [package.json:52](). |
| **ESLint/Prettier** | Handles post-processing to ensure the output is readable and syntactically valid [package.json:30-33](). |

For a deep dive into the repository layout and build scripts, see [Project Structure & Build Configuration](#1.2).

## Extension Points

The decompiler is designed to be extensible through its plugin architecture. Developers can add new logic by implementing classes that inherit from the base `Plugin` class and registering them in the `Router` [README.md:125-135]().

**Plugin Interaction Model**
```mermaid
classDiagram
    class Plugin {
        <<abstract>>
        +pass: number
        +getVisitor()
        +evaluate()
        +afterPass()
    }
    class Tagger {
        +tagAsNpmModule()
    }
    class Editor {
        +manipulateLines()
    }
    class Decompiler {
        +manipulateCode()
    }
    Plugin <|-- Tagger
    Plugin <|-- Editor
    Plugin <|-- Decompiler
    
    class Router {
        +taggerList: Plugin[]
        +editorList: Plugin[]
        +decompilerList: Plugin[]
        +run(Module)
    }
    Router o-- Plugin
```
Sources: [README.md:125-135]()

## Wiki Navigation

*   **[Core Architecture](#2)**: Understand the `Module` data model and the `Router` engine.
*   **[File Parsers](#3)**: Learn how different bundle formats (Metro vs Webpack) are ingested.
*   **[Tagger Plugins](#4)**: Details on [Tagger Plugins](#4), [Editor Plugins](#5), and [Decompiler Plugins](#6) transformations.
*   **[Utilities](#7)**: Information on performance tracking and TypeScript patches.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [src/interfaces/cmdArgs.ts](src/interfaces/cmdArgs.ts)

</details>



The `react-native-decompiler` is a CLI tool designed to reverse-engineer React Native and Webpack bundles into readable source code. It targets `index.android.bundle` (Android) and `main.jsbundle` (iOS) files, as well as unbundled module folders and Webpack chunks [README.md:13-25]().

The tool utilizes a multi-pass pipeline of Taggers, Editors, and Decompilers to strip minification artifacts and reconstruct high-level patterns like ES6 classes and JSX [README.md:125-135]().

## Prerequisites

Before using the decompiler, you must extract the JavaScript bundle from the mobile application package (APK or IPA).

### 1. External Tools
*   **apktool**: Required for decompiling Android APKs to access the assets folder [README.md:75-90]().
*   **unzip**: Required for extracting iOS IPA files [README.md:101-104]().

### 2. Extraction Workflows

| Platform | Target File | Extraction Method |
| :--- | :--- | :--- |
| **Android** | `index.android.bundle` | Run `apktool d <file>.apk`. Locate bundle at `/assets/index.android.bundle` [README.md:91-97](). |
| **iOS** | `main.jsbundle` | Run `unzip <file>.ipa`. Locate bundle in `Payload/<AppName>.app/main.jsbundle` [README.md:101-113](). |

**Sources:** [README.md:72-113]()

---

## Installation

The tool can be executed via `npx` without local installation or installed globally via `npm`.

### Via npx
```sh
npx react-native-decompiler -i ./index.android.bundle -o ./output
```

### Via npm (Global)
```sh
npm i -g react-native-decompiler
# Usage
rnd -i ./index.android.bundle -o ./output
```
**Sources:** [README.md:29-46](), [package.json:8-11]()

---

## CLI Usage & Options

The CLI is driven by arguments defined in the `CmdArgs` interface [src/interfaces/cmdArgs.ts:16-32]().

### Required Arguments
| Flag | Option | Description |
| :--- | :--- | :--- |
| `-i` | `in` | Input file (bundle) or folder (js-modules) [README.md:58](). |
| `-o` | `out` | Destination directory for decompiled source files [README.md:59](). |

### Transformation & Output Flags
| Flag | Option | Description |
| :--- | :--- | :--- |
| `--es6` | `es6` | Attempts to convert CommonJS `require`/`exports` to ES6 `import`/`export` syntax [README.md:63](). |
| `--unpackOnly` | `unpackOnly` | Only splits the bundle into individual files without running decompiler plugins [README.md:66](). |
| `--noEslint` | `noEslint` | Skips the final ESLint linting/formatting pass [README.md:64](). |
| `--prettier` | `noPrettier` | Skips the Prettier formatting pass [README.md:65](). |

### Debugging & Performance
| Flag | Option | Description |
| :--- | :--- | :--- |
| `-p` | `performance` | Enables the `PerformanceTracker` to print execution time per plugin [README.md:60](). |
| `-v` | `verbose` | Enables verbose console output [README.md:61](). |
| `--debug` | `debug` | Followed by a module ID; prints the AST state after every plugin pass for that module [README.md:70](). |
| `-e` | `entry` | A specific module ID to decompile. Only this module and its dependencies will be processed [README.md:60](). |

### Cache & Optimization
| Flag | Option | Description |
| :--- | :--- | :--- |
| `--agressiveCache`| `agressiveCache` | Skips certain checksum checks to speed up repeated runs [README.md:68](). |
| `--decompileIgnored`| `decompileIgnored` | Forces decompilation of modules flagged as NPM dependencies (usually ignored) [README.md:67](). |
| `--noProgress` | `noProgress` | Disables the `cli-progress` bar in the terminal [README.md:69](). |

**Sources:** [src/interfaces/cmdArgs.ts:16-32](), [README.md:48-71]()

---

## Data Flow: CLI to Execution

The following diagram illustrates how CLI arguments are mapped to the internal execution engine.

### Command Line Interface Mapping
```mermaid
graph TD
  subgraph "Natural Language Space"
    CLI_INPUT["-i ./index.android.bundle"]
    CLI_OUTPUT["-o ./output"]
    CLI_ES6["--es6"]
    CLI_PERF["-p"]
  end

  subgraph "Code Entity Space"
    CMD_ARGS["CmdArgs (interface)"]
    PARSER_ROUTER["FileParserRouter"]
    ROUTER_ENGINE["Router"]
    PERF_TRACKER["PerformanceTracker"]
  end

  CLI_INPUT -->|"maps to"| CMD_ARGS
  CLI_OUTPUT -->|"maps to"| CMD_ARGS
  CLI_ES6 -->|"sets"| CMD_ARGS
  CLI_PERF -->|"enables"| PERF_TRACKER

  CMD_ARGS -->|"provides path to"| PARSER_ROUTER
  CMD_ARGS -->|"configures"| ROUTER_ENGINE
```
**Sources:** [src/interfaces/cmdArgs.ts:16-32](), [package.json:8-11]()

---

## Worked Examples

### Android APK Example
To decompile a standard React Native Android app:
1.  **Extract**: `apktool d my-app.apk`
2.  **Run**:
    ```sh
    rnd -i ./my-app/assets/index.android.bundle -o ./decompiled-src --es6 -p
    ```
    *   This extracts the bundle, attempts ES6 conversion, and shows performance metrics for each plugin pass [README.md:49-55]().

### iOS IPA Example
To decompile an iOS bundle:
1.  **Extract**: `unzip my-app.ipa`
2.  **Copy Bundle**: `cp ./Payload/my-app.app/main.jsbundle ./`
3.  **Run**:
    ```sh
    rnd -i ./main.jsbundle -o ./decompiled-ios --noEslint
    ```
    *   Useful if you want raw output without the overhead of the ESLint pass [README.md:101-113]().

### Single Module Debugging
If a specific module (e.g., ID `502`) is failing or producing weird code:
```sh
rnd -i ./index.android.bundle -o ./out -e 502 --debug 502
```
*   This isolates module `502` and prints the code to the console after every transformation pass [README.md:60,70]().

**Sources:** [README.md:48-71](), [README.md:101-113]()

---

# Page: Project Structure & Build Configuration

# Project Structure & Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [.eslintrc.js](.eslintrc.js)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/node.js.yml](.github/workflows/node.js.yml)
- [.github/workflows/publishnpm.yml](.github/workflows/publishnpm.yml)
- [.npmignore](.npmignore)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This page details the repository layout, build pipelines, and development environment configuration for the `react-native-decompiler`. It covers how the TypeScript source is transformed into a distributable CLI tool and the mechanisms used to maintain code quality and extend third-party type definitions.

## Repository Layout

The project follows a standard TypeScript structure where source files reside in `src/` and compiled output is directed to `out/`.

| Path | Purpose |
| :--- | :--- |
| `src/` | Contains the TypeScript source code for the decompiler, including parsers, plugins, and the router. |
| `out/` | The build artifact directory containing transpiled JavaScript files. |
| `patches/` | (Implicitly managed by `patch-package`) Contains `.patch` files used to modify dependencies in `node_modules`. |
| `.github/workflows/` | CI/CD pipeline definitions for GitHub Actions. |

### Source-to-Artifact Mapping
The entry point for the CLI is defined in `package.json` under the `bin` field, mapping both `react-native-decompiler` and the shorthand `rnd` to the compiled `main.js`.

**Diagram: Build and Execution Flow**
```mermaid
graph TD
    subgraph "Development Space"
        SRC["src/*.ts"]
        TSCONFIG["tsconfig.json"]
        PATCHES["patches/*.patch"]
    end

    subgraph "Build Process"
        TSC["tsc (TypeScript Compiler)"]
        PP["patch-package"]
    end

    subgraph "Distribution Space"
        OUT["out/*.js"]
        MAIN["out/main.js (CLI Entry)"]
        INDEX["out/index.js (Library Entry)"]
    end

    SRC --> TSC
    TSCONFIG --> TSC
    TSC --> OUT
    OUT --> MAIN
    OUT --> INDEX
    PATCHES -.-> PP
    PP -.-> NM["node_modules"]
```
**Sources:** [package.json:8-14](), [tsconfig.json:17-21]()

## TypeScript Configuration

The project uses TypeScript 4.1.3 targeting `ES2018` with `commonjs` modules. The configuration is strictly typed to ensure robustness during complex AST transformations.

### Key Compiler Options
*   **`target: "ES2018"`**: Ensures compatibility with modern Node.js environments while supporting async/await and rest/spread properties [tsconfig.json:5]().
*   **`outDir: "out"`**: Redirects all compiled `.js` files to the output directory [tsconfig.json:17]().
*   **`strict: true`**: Enables all strict type-checking options, including `noImplicitAny` and `strictNullChecks` [tsconfig.json:7-9]().
*   **`incremental: true`**: Speeds up subsequent builds by reusing information from the previous compilation [tsconfig.json:16]().

### Exclusions
The compiler ignores the `output` directory (where decompiled code is written), `node_modules`, and test files (`**/*.spec.ts`) [tsconfig.json:22-28]().

**Sources:** [tsconfig.json:1-30](), [package.json:54]()

## Linting & Formatting

Code quality is enforced via ESLint and Prettier. The project adopts the Airbnb TypeScript base configuration with specific overrides for the decompiler's logic requirements.

### ESLint Configuration
The configuration in `.eslintrc.js` uses `@typescript-eslint/parser` and integrates several plugins:
*   **Plugins**: `@typescript-eslint`, `react`, `import`, `jsx-a11y`, and `react-hooks` [package.json:31, 44, 47-50]().
*   **Rules**:
    *   `max-len`: Extended to 180 characters to accommodate long regex patterns or AST structures [`.eslintrc.js:33`]().
    *   `no-param-reassign`: Disabled for object properties (`props: false`) because the decompiler frequently mutates AST nodes or `Module` instances in place [`.eslintrc.js:39`]().
    *   `no-console`: Set to `off` as the CLI relies on console output for progress reporting and debugging [`.eslintrc.js:35`]().

**Sources:** [.eslintrc.js:16-51](), [package.json:30-33, 44-46]()

## Patch-Package Mechanism

The decompiler relies on `patch-package` to fix bugs or add missing functionality to upstream type definitions and libraries. This is critical for the decompiler because it uses internal or advanced features of Babel that are not always fully exposed in `@types/babel__traverse` or `@types/babel__types`.

### Execution
The patches are automatically applied after dependency installation via the `postinstall` script (referenced as `postinstall_` in the provided source) [package.json:19-20, 52]().

### Areas of Modification
1.  **Babel Traverse**: Adding missing methods like `Scope.crawl()` or improving generics for `registerBinding` to allow safer AST traversal.
2.  **File System**: Augmenting `@types/fs-extra` for better type safety during recursive directory operations.
3.  **CLI Args**: Enhancing `@types/command-line-args` to support the specific flag structures used by the decompiler.

**Sources:** [package.json:19-20, 52]()

## NPM Publish Workflow

The project uses GitHub Actions to automate the release process to the NPM registry.

### Workflow: `publishnpm.yml`
This workflow is triggered manually via `workflow_dispatch` [`.github/workflows/publishnpm.yml:4-9`]().

1.  **Environment Setup**: Runs on `ubuntu-latest` using Node.js 12 [`.github/workflows/publishnpm.yml:13-18`]().
2.  **Dependency Installation**: Uses `yarn install` [`.github/workflows/publishnpm.yml:19`]().
3.  **Automated Versioning**: Uses `phips28/gh-action-bump-version` to increment the version and create a Git tag [`.github/workflows/publishnpm.yml:20-25`]().
4.  **Publication**: Uses `JS-DevTools/npm-publish` to push the package to NPM using the `NPM_TOKEN` secret [`.github/workflows/publishnpm.yml:26-29`]().

### Artifact Selection
The `.npmignore` file ensures that the `src` directory and GitHub workflow definitions are excluded from the published package, leaving only the compiled `out` directory and essential metadata [`.npmignore:1-2`]().

**Sources:** [.github/workflows/publishnpm.yml:1-29](), [.npmignore:1-2](), [package.json:12-14]()

## Summary of Build Scripts

| Script | Command | Description |
| :--- | :--- | :--- |
| `build` | `tsc` | Compiles the TypeScript source code [package.json:16](). |
| `start` | `npm i && ts-node ./src/main.ts` | Installs dependencies and runs the decompiler directly from source using `ts-node` [package.json:17](). |
| `lint` | `eslint ./src` | Runs the linter on the source directory [package.json:18](). |

**Sources:** [package.json:15-20]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.ts](src/main.ts)
- [src/module.ts](src/module.ts)
- [src/plugin.ts](src/plugin.ts)
- [src/router.ts](src/router.ts)

</details>



The core architecture of `react-native-decompiler` is designed as a multi-stage transformation pipeline. It ingests minified JavaScript bundles, abstracts them into a structured data model, and executes series of AST (Abstract Syntax Tree) transformations via a prioritized plugin system.

## The Decompilation Pipeline

The execution flow is managed by `src/main.ts` and follows a linear sequence of stages to convert raw bundles into readable source code.

### 1. Bundle Parsing & Discovery
The process begins with the `FileParserRouter`, which detects the bundle format (e.g., Metro or Webpack) and extracts individual module definitions [src/main.ts:102-103](). Each extracted module is instantiated as a `Module` object containing its raw code, ID, and dependencies [src/module.ts:76-91]().

### 2. Normalization (Unpacking)
Before any logic analysis occurs, the system performs "unpacking." This stage renames standard minified parameters (like `a, b, c, d`) to their functional equivalents (`globals`, `require`, `module`, `exports`) based on the detected `paramMappings` [src/module.ts:129-142]().

### 3. Multi-Stage Plugin Execution
The transformation logic is divided into three distinct phases, each managed by a `Router` instance [src/router.ts:22](). The `Router` executes plugins in "passes," allowing earlier transformations to feed into later, more complex ones.

| Phase | Purpose | Key File |
| :--- | :--- | :--- |
| **Taggers** | Metadata identification (NPM modules, polyfills, static content). | `src/taggers/taggerList.ts` |
| **Editors** | Structural AST cleanup (unwrapping comma operators, inlining Babel helpers). | `src/editors/editorList.ts` |
| **Decompilers** | High-level reconstruction (Classes, JSX, ES6 Imports/Exports). | `src/decompilers/decompilerList.ts` |

For details on the execution engine, see [Plugin System & Router](#2.2).

### 4. Code Generation & Formatting
Once the AST is fully transformed, the system uses `@babel/generator` to produce JavaScript strings. Finally, it applies `Prettier` and `ESLint` to ensure the output matches modern coding standards [src/main.ts:20-25]().

---

## System Entity Map

The following diagram bridges the high-level pipeline stages to the specific classes and lists that implement them.

**Pipeline Entity Mapping**
```mermaid
graph TD
    subgraph "Ingestion Space"
        A["FileParserRouter"] -->|"routes to"| B["ReactNativeSingleParser"]
        A -->|"routes to"| C["WebpackSingleParser"]
    end

    subgraph "Data Space"
        B & C -->|"creates"| D["Module Class"]
        D -->|"stores"| E["moduleCode (BlockStatement)"]
        D -->|"stores"| F["tags (string[])"]
    end

    subgraph "Execution Space"
        G["Router"] -->|"orchestrates"| H["taggerList"]
        G -->|"orchestrates"| I["editorList"]
        G -->|"orchestrates"| J["decompilerList"]
        
        H & I & J -->|"implements"| K["Plugin (Abstract Base)"]
    end

    E --> G
```
**Sources:** [src/main.ts:102-103](), [src/module.ts:25-50](), [src/router.ts:22-47](), [src/plugin.ts:27-29]()

---

## Key Components

### Module Data Model
The `Module` class is the central unit of state. It maintains the Babel AST of the module body (`moduleCode`), a list of `tags` that inform plugin behavior, and dependency tracking [src/module.ts:25-48]().
For details, see [Module Data Model](#2.1).

### Plugin System & Router
Plugins are modular units of logic that either use a Babel `Visitor` for simple pattern matching or an `evaluate` method for complex structural changes [src/plugin.ts:46-49](). The `Router` manages the lifecycle of these plugins, handling performance tracking and multi-pass execution [src/router.ts:49-106]().
For details, see [Plugin System & Router](#2.2).

### Caching System
To optimize development and repeated runs, the system implements a caching layer. It stores processed module metadata and MD5 checksums of the `moduleCode` to skip redundant processing [src/module.ts:144-163]().
For details, see [Caching System](#2.3).

---

## Execution Flow Detail

The diagram below illustrates how a single `Module` flows through the `Router` across different plugin lists.

**Module Transformation Flow**
```mermaid
sequenceDiagram
    participant CLI as main.ts
    participant PR as FileParserRouter
    participant M as Module Instance
    participant R as Router
    participant P as Plugin (Tagger/Editor/Decompiler)

    CLI->>PR: route(cmdArgs)
    PR->>M: new Module()
    CLI->>M: unpack() (Renames a,b,c -> require,module,exports)
    
    loop For each Phase (Tagger, Editor, Decompiler)
        CLI->>R: new Router(pluginList, module)
        loop For each Pass (1 to maxPass)
            R->>P: evaluate() or getVisitor()
            P->>M: Mutate AST / Add Tags
            R->>P: afterPass()
        end
    end

    CLI->>CLI: Generate Code & Run ESLint
```
**Sources:** [src/main.ts:147-175](), [src/router.ts:49-106](), [src/module.ts:129-142]()

---

# Page: Module Data Model

# Module Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/interfaces/cachedFile.ts](src/interfaces/cachedFile.ts)
- [src/interfaces/cmdArgs.ts](src/interfaces/cmdArgs.ts)
- [src/interfaces/paramMappings.ts](src/interfaces/paramMappings.ts)
- [src/module.ts](src/module.ts)

</details>



The `Module` class is the central data structure in the `react-native-decompiler` pipeline. It represents a single unit of code extracted from a bundle (typically a `__d` call in Metro or a chunk in Webpack) and maintains its state through various transformation passes.

## The Module Class

The `Module` class [src/module.ts:25-25]() encapsulates both the AST (Abstract Syntax Tree) of the module and the metadata required to identify, rename, and link it with other modules.

### Core Fields

The following table describes the primary fields of the `Module` class:

| Field | Type | Description |
| :--- | :--- | :--- |
| `moduleId` | `number` | The unique identifier assigned by the bundler [src/module.ts:33-33](). |
| `moduleCode` | `BlockStatement` | The actual AST body of the module function [src/module.ts:31-31](). |
| `dependencies` | `number[]` | List of module IDs that this module requires [src/module.ts:35-35](). |
| `moduleName` | `string` | The human-readable name (defaults to `moduleId` until tagged) [src/module.ts:58-58](). |
| `tags` | `string[]` | Metadata tags (e.g., `jsx`, `npm`) used by plugins [src/module.ts:74-74](). |
| `paramMappings` | `ParamMappings` | Maps function arguments to their roles (globals, require, etc.) [src/module.ts:37-37](). |
| `ignored` | `boolean` | If true, the module is skipped during decompilation and output [src/module.ts:70-70](). |

### Parameter Mapping

Bundlers often minify the standard CommonJS parameters (e.g., `function(g, r, m, e)` instead of `function(global, require, module, exports)`). The `ParamMappings` interface [src/interfaces/paramMappings.ts:19-24]() tracks which index corresponds to which global variable.

**Sources:**
- [src/module.ts:25-75]()
- [src/interfaces/paramMappings.ts:19-24]()

## Lifecycle Methods

The `Module` class provides several methods to manage its lifecycle from extraction to caching.

### 1. Initialization and `getFunctionParam`
In the constructor, the class identifies the specific `Identifier` nodes for `globals`, `require`, `module`, and `exports` based on the provided `paramMappings` [src/module.ts:87-91](). It uses `getFunctionParam` to safely extract these from the `rootPath` parameters [src/module.ts:93-98]().

### 2. `calculateFields()`
This method populates metadata used for identification:
- **`originalCode`**: A compact string representation of the module for checksumming [src/module.ts:101-105]().
- **`moduleStrings`**: Scans the AST for all `StringLiteral` values [src/module.ts:108-110]().
- **`variableNames`**: A `Set` of all identifiers longer than 1 character [src/module.ts:111-115]().
- **`moduleComments`**: Filters comments from the original file that fall within the module's byte range [src/module.ts:118-120]().

### 3. `unpack()`
Standardizes the module environment. It renames the minified parameter identifiers (e.g., `r`) to their standard names (e.g., `require`) using `rootPath.scope.rename` [src/module.ts:129-142](). This ensures downstream plugins can consistently search for `require()` calls.

### 4. `toCache()`
Converts the `Module` instance into a `CachedModule` object [src/module.ts:144-163](). This includes generating a `previousRunChecksum` by MD5 hashing the current `moduleCode.body` [src/module.ts:161-161]().

**Sources:**
- [src/module.ts:76-172]()

## Data Flow & Pipeline Integration

The `Module` instance flows through a multi-stage pipeline. The state of the module is mutated by plugins registered in the `Router`.

### Pipeline Progression Diagram

The following diagram shows how a `Module` is transformed from a raw bundle segment into a structured entity.

**Module Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Bundle Source"]
        B["Module Metadata"]
        C["Transformed Source"]
    end

    subgraph "Code Entity Space"
        A --> D["FileParser (e.g. ReactNativeSingleParser)"]
        D --> E["Module Constructor"]
        E --> F["calculateFields()"]
        F --> G["unpack()"]
        G --> H["Tagger Plugins"]
        H --> I["Editor Plugins"]
        I --> J["Decompiler Plugins"]
        J --> K["toCache() / debugToCode()"]
    end

    E -- "Sets" --> L["moduleId, dependencies"]
    F -- "Extracts" --> M["moduleStrings, variableNames"]
    G -- "Renames" --> N["requireParam, moduleParam"]
    H -- "Assigns" --> O["isNpmModule, isStatic"]
```

**Sources:**
- [src/module.ts:76-172]()
- [src/interfaces/cachedFile.ts:23-40]()

## Caching and Debugging

The `Module` class facilitates incremental builds and debugging through specialized output methods.

### CachedModule Interface
The `CachedModule` interface represents the serialized state of a module. It includes fields like `inputChecksum` and `originalDependencies` to detect if a module needs re-processing [src/interfaces/cachedFile.ts:23-40]().

### Debugging Methods
- **`validate()`**: Ensures that critical metadata like `originalCode` and `moduleStrings` have been calculated before proceeding [src/module.ts:123-127]().
- **`debugToCode()`**: Generates a string representation of the current `moduleCode.body` wrapped in a virtual `Program` node [src/module.ts:165-171](). This is used to inspect the AST state between plugin passes.

### Module State Summary

| State Field | Source of Truth | Purpose |
| :--- | :--- | :--- |
| `originalCode` | `generator()` output | Used for initial checksumming [src/module.ts:101-105](). |
| `previousRunChecksum` | `crypto.createHash('md5')` | Detects if the AST changed since the last pass [src/module.ts:161-161](). |
| `failedToDecompile` | Set by `Router` | Flags modules that crashed plugins [src/module.ts:72-72](). |

**Sources:**
- [src/module.ts:123-172]()
- [src/interfaces/cachedFile.ts:23-40]()
- [src/interfaces/cmdArgs.ts:16-32]()

---

# Page: Plugin System & Router

# Plugin System & Router

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/plugin.ts](src/plugin.ts)
- [src/router.ts](src/router.ts)
- [src/util/performanceTracker.ts](src/util/performanceTracker.ts)
- [src/util/progressBar.ts](src/util/progressBar.ts)

</details>



The Plugin System and the Router form the core execution engine of the React Native Decompiler. This system allows for modular, multi-pass transformations of the Abstract Syntax Tree (AST) while providing robust performance tracking and debugging capabilities.

## The Plugin System

All transformations in the decompiler are encapsulated within plugins that extend the `Plugin` abstract base class [src/plugin.ts:27-27](). Plugins are instantiated via the `PluginConstructor` interface, which provides the necessary context: command-line arguments, the current `Module`, and the full `moduleList` [src/plugin.ts:23-25]().

### Plugin Architecture
A plugin can implement three primary methods to interact with the AST:

1.  **`getVisitor`**: Returns a Babel `Visitor` object. This is the preferred method for standard AST traversals [src/plugin.ts:46-46]().
2.  **`evaluate`**: Provides direct access to the module's function expression block. This is used for advanced logic or plugins that do not require a full traversal [src/plugin.ts:49-49]().
3.  **`afterPass`**: Executed after a pass is completed, allowing for cleanup or logic based on mutations performed during the pass [src/plugin.ts:52-52]().

### Plugin Base Class Methods
The `Plugin` class provides several utility methods to facilitate common decompilation tasks:
*   **`getModuleDependency`**: Resolves a `CallExpression` (like `require(123)`) to a specific `Module` object using the module's dependency map [src/plugin.ts:108-130]().
*   **`bindingTraverse`**: Scopes a traversal to a specific Babel `Binding`, ensuring that variable renaming or analysis doesn't leak into unrelated scopes [src/plugin.ts:138-147]().
*   **`mergeBindings`**: Renames and merges one variable binding into another, typically used when consolidating minified variable names [src/plugin.ts:155-160]().
*   **`debugPathToCode`**: Converts a specific `NodePath` back into a code string for logging, provided debugging is enabled [src/plugin.ts:67-74]().

### Natural Language to Code Entity: Plugin Structure
The following diagram maps the logical requirements of a plugin to its implementation in `src/plugin.ts`.

| Natural Language Concept | Code Entity (Class/Interface/Method) |
| :--- | :--- |
| **Plugin Blueprint** | `PluginConstructor` [src/plugin.ts:23]() |
| **Logic Implementation** | `Plugin` (Abstract Class) [src/plugin.ts:27]() |
| **Execution Order** | `pass` (Property) [src/plugin.ts:29]() |
| **AST Traversal** | `getVisitor` [src/plugin.ts:46]() |
| **Manual Analysis** | `evaluate` [src/plugin.ts:49]() |
| **Post-Pass Logic** | `afterPass` [src/plugin.ts:52]() |

**Sources:** [src/plugin.ts:23-161]()

---

## The Router

The `Router` is the orchestration engine responsible for executing plugins across multiple passes [src/router.ts:22-22](). It manages the lifecycle of plugins for a specific `Module` and ensures that visitors from different plugins are merged for performance.

### Execution Flow
When `runPass(pass)` is called, the Router performs the following steps:
1.  **Filtering**: Selects all plugins assigned to the current pass number [src/router.ts:52-52]().
2.  **Visitor Merging**: To avoid redundant AST traversals, the Router collects `Visitor` objects from all plugins in the pass and merges them into a single visitor object [src/router.ts:68-91]().
3.  **Traversal**: Executes a single `module.rootPath.traverse(visitor)` call [src/router.ts:94-94]().
4.  **Evaluation**: Plugins implementing `evaluate` are run individually [src/router.ts:62-63]().
5.  **Post-Processing**: Runs `afterPass` for all active plugins [src/router.ts:98-100]().

### Router Execution Engine Diagram
This diagram illustrates how the `Router` handles multiple plugins within a single pass.

```mermaid
graph TD
    subgraph "Router::runPass(pass)"
        Start["Start Pass"] --> Filter["Filter Plugins by .pass"]
        Filter --> CheckDebug{"Is --debug ID?"}
        
        CheckDebug -- Yes --> DebugPass["runDebugPass()"]
        CheckDebug -- No --> PrepareVisitors["Collect getVisitor() & evaluate()"]
        
        PrepareVisitors --> Eval["Execute .evaluate()"]
        Eval --> Merge["Merge Visitor Functions"]
        Merge --> Traverse["module.rootPath.traverse(visitor)"]
        Traverse --> AfterPass["Execute .afterPass()"]
        
        DebugPass --> End["End Pass"]
        AfterPass --> End
    end

    subgraph "Performance Tracking"
        Traverse -.-> PT["Router.traverseTimeTaken"]
        Eval -.-> PK["Router.timeTaken[PluginName]"]
    end
```
**Sources:** [src/router.ts:49-106](), [src/router.ts:108-132]()

---

## Performance Tracking & Debugging

### Performance Monitoring
The `Router` tracks execution time at both a global and per-plugin level when the `--performance` flag is enabled [src/router.ts:38-40]().
*   **`Router.traverseTimeTaken`**: Cumulative time spent inside Babel's `traverse` function [src/router.ts:23-23]().
*   **`Router.timeTaken`**: A map of plugin names to the milliseconds spent executing their specific logic [src/router.ts:25-25]().
*   **`PerformanceTracker`**: A utility class used throughout the codebase to measure specific blocks of code using `performance.now()` [src/util/performanceTracker.ts:19-67]().

### Debug Pass Mechanism
If the `--debug` flag matches the current `moduleId`, the Router triggers `runDebugPass` [src/router.ts:54-56](). Unlike a standard pass, the debug pass:
1.  Executes plugins sequentially rather than merging visitors [src/router.ts:110-118]().
2.  Logs the state of the code after every plugin's `afterPass` execution [src/router.ts:119-131]().
3.  Uses `module.debugToCode()` to print the current AST state to the console, allowing developers to see exactly which plugin caused a specific transformation [src/router.ts:124-124]().

### Progress Visualization
The `ProgressBar` singleton provides a visual indicator of the decompilation progress [src/util/progressBar.ts:18-18](). It is typically initialized with the total number of modules and incremented as each module completes its routing cycles [src/util/progressBar.ts:41-53]().

### Code Entity Association: Utilities
| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Global Timer** | `PerformanceTracker` | [src/util/performanceTracker.ts:19]() |
| **Execution Metrics** | `Router.timeTaken` | [src/router.ts:25]() |
| **CLI Progress** | `ProgressBar` | [src/util/progressBar.ts:18]() |
| **Module Debugging** | `runDebugPass` | [src/router.ts:108]() |

**Sources:** [src/router.ts:134-142](), [src/util/performanceTracker.ts:19-67](), [src/util/progressBar.ts:18-62]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cacheParse.ts](src/cacheParse.ts)
- [src/fileParsers/cacheParser.ts](src/fileParsers/cacheParser.ts)
- [src/interfaces/cachedFile.ts](src/interfaces/cachedFile.ts)

</details>



The caching system in `react-native-decompiler` is designed to accelerate the decompilation process by persisting the state of processed modules to disk. This allows the tool to skip expensive parsing and analysis phases on subsequent runs if the input bundle has not changed.

## Overview

The system revolves around the generation and validation of a `.cache` file located in the output directory. It utilizes MD5 checksums to ensure data integrity and provides an "aggressive" mode to further optimize performance by stripping module bodies for known third-party libraries.

### Key Components

| Component | Role |
| :--- | :--- |
| `CacheParse` | Responsible for writing the cache file to disk after a decompilation run. |
| `CacheParser` | A `FileParser` implementation that reads and validates the cache file before a run. |
| `CachedFile` | The top-level interface defining the JSON structure of the `.cache` file. |
| `CachedModule` | The interface representing the serialized state of a single `Module`. |

Sources: [src/cacheParse.ts:23-23](), [src/fileParsers/cacheParser.ts:27-27](), [src/interfaces/cachedFile.ts:18-21](), [src/interfaces/cachedFile.ts:23-40]()

---

## Data Structures

The cache is stored as a single JSON file. The structure is defined by the `CachedFile` and `CachedModule` interfaces.

### CachedFile Interface
The `CachedFile` contains metadata about the input files and the list of serialized modules.
* `inputChecksum`: An array of MD5 hex strings representing the input files [src/interfaces/cachedFile.ts:19-19]().
* `modules`: An array of `CachedModule` objects [src/interfaces/cachedFile.ts:20-20]().

### CachedModule Interface
This interface captures the full state of a `Module` instance required to reconstruct it without re-running the initial bundle parsers or taggers. Key fields include:
* `code`: The stringified module source [src/interfaces/cachedFile.ts:24-24]().
* `moduleId`: The unique numeric identifier [src/interfaces/cachedFile.ts:25-25]().
* `dependencies`: The resolved dependency list [src/interfaces/cachedFile.ts:26-26]().
* `isNpmModule` / `isPolyfill`: Boolean flags identifying the module type [src/interfaces/cachedFile.ts:33-34]().
* `previousRunChecksum`: Used to detect if the module itself changed between runs [src/interfaces/cachedFile.ts:38-38]().

Sources: [src/interfaces/cachedFile.ts:18-40]()

---

## Validation and Checksums

Before the `CacheParser` accepts a cache file, it performs a checksum validation to ensure the input bundle hasn't been modified.

### Validation Flow
1. **Filename Resolution**: The cache file is looked up at `${args.out}/${args.entry}.cache` [src/fileParsers/cacheParser.ts:32-32]().
2. **Checksum Generation**: The system generates MD5 hashes for the current input. If the input is a directory, it reads every file and hashes them individually [src/fileParsers/cacheParser.ts:52-58]().
3. **Comparison**: The `inputChecksum` stored in the JSON is compared against the newly generated hashes [src/fileParsers/cacheParser.ts:37-37]().
4. **Invalidation**: If any checksum mismatches, the cache file is deleted from the filesystem and an error is thrown to trigger a fresh parse [src/fileParsers/cacheParser.ts:38-40]().

### Checksum Generation Logic
The logic for generating checksums is shared between `CacheParse` (for writing) and `CacheParser` (for reading).

```mermaid
graph TD
    subgraph "Checksum Generation (generateInputChecksums)"
    A["Input Path"] --> B{"Is Directory?"}
    B -- "Yes" --> C["fs.readdir()"]
    C --> D["fs.readFile() (all files)"]
    D --> E["crypto.createHash('md5')"]
    B -- "No" --> F["fs.readFile(single file)"]
    F --> E
    E --> G["Array of Hex Strings"]
    end
```
Sources: [src/cacheParse.ts:37-45](), [src/fileParsers/cacheParser.ts:51-59]()

---

## Cache Loading and Aggressive Mode

When `CacheParser.parse()` is invoked, it reconstructs `Module` objects from the JSON data.

### Aggressive Cache (`--agressiveCache`)
The `--agressiveCache` flag changes how modules are loaded to maximize speed:
* **Filtering**: If aggressive cache is enabled, modules that are marked as `ignored` and are NOT NPM modules are filtered out of the loading process [src/fileParsers/cacheParser.ts:68-71]().
* **Body Stripping**: For NPM modules with a code length greater than 128 characters, the parser replaces the actual module body with a dummy function: `(function(a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p){})` [src/fileParsers/cacheParser.ts:79-80](). This significantly reduces AST parsing time for large third-party libraries that do not need to be decompiled.
* **State Restoration**: When aggressive mode is active, the `Module` instance is populated with cached metadata (tags, names, and static content) directly, bypassing the `Router`'s tagging phase [src/fileParsers/cacheParser.ts:84-92]().

### Reconstitution Process
For every `CachedModule`, the parser:
1. Parses the code (or dummy code) into a Babel AST [src/fileParsers/cacheParser.ts:80-80]().
2. Uses `traverse` to find the primary `FunctionExpression` [src/fileParsers/cacheParser.ts:81-82]().
3. Instantiates a new `Module` using the AST node and cached dependency/mapping data [src/fileParsers/cacheParser.ts:83-83]().
4. Restores auxiliary data like `moduleStrings`, `moduleComments`, and `variableNames` [src/fileParsers/cacheParser.ts:93-95]().

Sources: [src/fileParsers/cacheParser.ts:61-110]()

---

## System Integration

The following diagram illustrates how the caching entities interact with the core `Module` and the filesystem.

```mermaid
sequenceDiagram
    participant CLI as "CmdArgs"
    participant CP as "CacheParser"
    participant M as "Module"
    participant FS as "fs-extra / .cache"
    participant WR as "CacheParse"

    Note over CP, FS: Startup Phase
    CLI->>CP: canParse(args)
    CP->>FS: readJSON()
    CP->>CP: generateInputChecksums()
    alt Checksum Mismatch
        CP->>FS: remove()
        CP-->>CLI: return false
    else Checksum Match
        CP-->>CLI: return true
    end

    Note over CLI, M: Parsing Phase
    CLI->>CP: parse(args)
    CP->>M: new Module(cachedData)
    M-->>CLI: Array<Module>

    Note over CLI, WR: Shutdown Phase
    CLI->>WR: writeCache(filename, modules)
    WR->>M: module.toCache()
    M-->>WR: CachedModule
    WR->>FS: writeJSON(CachedFile)
```

Sources: [src/fileParsers/cacheParser.ts:30-49](), [src/fileParsers/cacheParser.ts:61-110](), [src/cacheParse.ts:30-35]()

---

# Page: File Parsers

# File Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fileParsers/fileParser.ts](src/fileParsers/fileParser.ts)
- [src/fileParsers/fileParserRouter.ts](src/fileParsers/fileParserRouter.ts)

</details>



The File Parser subsystem is the first stage of the `react-native-decompiler` pipeline. Its primary responsibility is to ingest raw input—whether it be a single JavaScript bundle, a directory of files extracted from an APK/IPA, or a cached session—and transform it into an array of `Module` objects that the rest of the tool can process.

## The FileParser Interface

All ingestion logic is encapsulated within classes implementing the `FileParser` interface [src/fileParsers/fileParser.ts:19-31](). This interface ensures that the system can polymorphically handle various bundle formats (Metro, Webpack, etc.) and input structures (single files vs. folders).

The interface defines two primary methods:
1.  `canParse(args: CmdArgs)`: A heuristic check to determine if the input provided in the command-line arguments matches the format expected by the parser [src/fileParsers/fileParser.ts:24-24]().
2.  `parse(args: CmdArgs)`: The execution logic that reads the files, extracts module definitions, and returns a `Module[]` [src/fileParsers/fileParser.ts:30-30]().

### Parser Selection Strategy

The system uses the **Strategy Pattern** via the `FileParserRouter` class to determine which parser to use for a given input [src/fileParsers/fileParserRouter.ts:28-45]().

**Parser Resolution Flow**

```mermaid
graph TD
  A["CLI Entry Point"] --> B["FileParserRouter.route(args)"]
  B --> C{"Check canParse()"}
  C -- "CacheParser" --> D["parse() via Cache"]
  C -- "ReactNativeSingleParser" --> E["parse() Single JS Bundle"]
  C -- "ReactNativeFolderParser" --> F["parse() Extracted Folder"]
  C -- "WebpackSingleParser" --> G["parse() Webpack Bundle"]
  C -- "WebpackFolderParser" --> H["parse() Webpack Assets"]
  D & E & F & G & H --> I["Array of Module Objects"]
  I --> J["Main Decompiler Pipeline"]
```
Sources: [src/fileParsers/fileParserRouter.ts:29-43](), [src/fileParsers/fileParser.ts:19-31]()

## FileParserRouter Implementation

The `FileParserRouter` maintains an ordered list of available parsers [src/fileParsers/fileParserRouter.ts:29-35](). When `route()` is called, it executes the `canParse` check for every parser in parallel and selects the first one that returns `true` [src/fileParsers/fileParserRouter.ts:37-39]().

| Parser Class | Input Type | Format Targeted |
| :--- | :--- | :--- |
| `CacheParser` | `.cache` file | Internal tool cache (Aggressive Cache) |
| `ReactNativeSingleParser` | `.js` / `.bundle` | Single-file Metro Bundler output |
| `ReactNativeFolderParser` | Directory | Extracted assets from APK/IPA |
| `WebpackSingleParser` | `.js` | Single-file Webpack bundle |
| `WebpackFolderParser` | Directory | Multiple Webpack chunks/assets |

Sources: [src/fileParsers/fileParserRouter.ts:29-35]()

## Supported Formats

The tool currently supports two major bundler ecosystems. Each has specific logic for identifying module boundaries and extracting dependencies.

### React Native Bundle Parsers
These parsers focus on the Metro Bundler format. They look for the `__d` (define) function calls typically found in React Native apps. They handle the extraction of module IDs and the mapping of numeric dependencies.

For details, see [React Native Bundle Parsers](#3.1).

### Webpack Bundle Parsers
These parsers handle standard Webpack bundles, including entry points (often starting with `!function(e)`) and lazy-loaded chunks (typically identified by `window.webpackJsonp` or similar signatures).

For details, see [Webpack Bundle Parsers](#3.2).

### Caching System
While technically a parser, the `CacheParser` is a specialized implementation that bypasses the standard extraction logic. If a valid `.cache` file exists and the `--aggressiveCache` flag is used, this parser restores the `Module` objects directly from the previous session's serialized state.

For details, see [Caching System](#2.3).

## Data Flow: From Files to Modules

The following diagram illustrates how the `FileParserRouter` bridges the "Natural Language Space" (user intent/files) to the "Code Entity Space" (`Module` objects).

**Ingestion Pipeline Mapping**

```mermaid
graph LR
  subgraph "Natural Language Space (Input)"
    Input["'index.android.bundle'"]
    Folder["'assets/bin/'"]
  end

  subgraph "FileParserRouter (Strategy Selection)"
    Router["FileParserRouter"]
    RNSingle["ReactNativeSingleParser"]
    RNFolder["ReactNativeFolderParser"]
  end

  subgraph "Code Entity Space (Output)"
    M1["Module (ID: 0)"]
    M2["Module (ID: 1)"]
    M3["Module (ID: n)"]
  end

  Input --> Router
  Folder --> Router
  Router -- "matches file" --> RNSingle
  Router -- "matches dir" --> RNFolder
  RNSingle -- "extracts" --> M1
  RNFolder -- "extracts" --> M2
  RNFolder -- "extracts" --> M3
```
Sources: [src/fileParsers/fileParserRouter.ts:28-45](), [src/fileParsers/fileParser.ts:19-31]()

---

# Page: React Native Bundle Parsers

# React Native Bundle Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fileParsers/reactNativeFolderParser.ts](src/fileParsers/reactNativeFolderParser.ts)
- [src/fileParsers/reactNativeSingleParser.ts](src/fileParsers/reactNativeSingleParser.ts)
- [src/interfaces/paramMappings.ts](src/interfaces/paramMappings.ts)

</details>



The React Native bundle parsers are responsible for identifying and extracting module definitions from JavaScript bundles generated by the Metro bundler. These bundles typically use the `__d` (define) function to register modules within the React Native runtime.

## Overview of Parsers

The codebase provides two primary classes for handling React Native bundles, both of which implement the `FileParser` interface:

1.  `ReactNativeSingleParser`: Used when the input is a single large JavaScript bundle file (e.g., `index.android.bundle`).
2.  `ReactNativeFolderParser`: Used when the input is a directory containing multiple JavaScript files, which is common in some extracted APK/IPA structures.

### Module Detection Heuristics

Both parsers use a regex-based heuristic in their `canParse` methods to detect if a file contains Metro-bundled code. They specifically look for the `__d` function signature with varying numbers of parameters (typically 5, 6, or 7) [src/fileParsers/reactNativeSingleParser.ts:38-40](), [src/fileParsers/reactNativeFolderParser.ts:43-45]().

The regex checks for the pattern: `/__d\(function\([a-z],...\)/`.

### The SEVEN_PARAM_MAPPING

Metro modules are wrapped in a function that receives several runtime arguments. The parsers define a `SEVEN_PARAM_MAPPING` of type `ParamMappings` [src/interfaces/paramMappings.ts:19-24]() to identify which argument index corresponds to core CommonJS entities [src/fileParsers/reactNativeSingleParser.ts:27-32]().

| Entity | Index | Description |
| :--- | :--- | :--- |
| `globals` | 0 | The global object context. |
| `require` | 1 | The Metro-specific require function. |
| `module` | 4 | The module object (containing `exports`). |
| `exports` | 5 | The exports object for the module. |

**Sources:** [src/fileParsers/reactNativeSingleParser.ts:27-32](), [src/fileParsers/reactNativeFolderParser.ts:29-34](), [src/interfaces/paramMappings.ts:19-24]()

---

## Implementation Details

### Data Flow: From Bundle to Module Objects

The following diagram illustrates how the `ReactNativeSingleParser` transforms a raw JavaScript bundle into an array of `Module` instances.

**Bundle Extraction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputFile["Metro Bundle File"]
        AST["Abstract Syntax Tree"]
        ModuleList["Extracted Modules"]
    end

    subgraph "Code Entity Space"
        FS["fs.readFile"]
        Parser["babylon.parse"]
        Trav["traverse (Babel)"]
        DCall["CallExpression (__d)"]
        ModClass["new Module()"]
        
        InputFile --> FS
        FS --> Parser
        Parser --> AST
        AST --> Trav
        Trav --> DCall
        DCall --> ModClass
        ModClass --> ModuleList
    end
```
**Sources:** [src/fileParsers/reactNativeSingleParser.ts:50-78]()

### Extraction Logic

When the `parse` method is called, the parser performs the following steps:

1.  **AST Generation**: The file content is parsed into an AST using `@babel/parser` (referred to as `babylon`) [src/fileParsers/reactNativeSingleParser.ts:51]().
2.  **Traversal**: The parser uses `@babel/traverse` to find all `CallExpression` nodes where the callee is named `__d` [src/fileParsers/reactNativeSingleParser.ts:60-62]().
3.  **Argument Extraction**: It extracts three critical pieces of information from the `__d` call arguments [src/fileParsers/reactNativeSingleParser.ts:63-65]():
    *   `arguments[0]`: The function expression containing the module code.
    *   `arguments[1]`: The `moduleId` (usually a numeric literal).
    *   `arguments[2]`: An array of numeric literals representing the module's `dependencies`.
4.  **Module Instantiation**: A new `Module` object is created for each valid definition, passing the `SEVEN_PARAM_MAPPING` to ensure the decompiler knows how to resolve `require` and `exports` inside the module body [src/fileParsers/reactNativeSingleParser.ts:71-73]().

### ReactNativeFolderParser Logic

The `ReactNativeFolderParser` extends this logic to handle directories. It iterates through all `.js` files in the input directory [src/fileParsers/reactNativeFolderParser.ts:53]().

**Folder Parsing Sequence**
```mermaid
sequenceDiagram
    participant CLI
    participant RNFP as "ReactNativeFolderParser"
    participant FS as "fs-extra"
    participant Mod as "Module"

    CLI->>RNFP: parse(args)
    RNFP->>FS: readdir(args.in)
    FS-->>RNFP: fileNames[]
    loop For each fileName
        RNFP->>FS: readFile(path)
        FS-->>RNFP: fileContent
        RNFP->>RNFP: babylon.parse(fileContent)
        Note over RNFP: traverse AST for __d
        RNFP->>Mod: new Module(...)
        RNFP->>Mod: calculateFields()
    end
    RNFP-->>CLI: Module[]
```
**Sources:** [src/fileParsers/reactNativeFolderParser.ts:52-92]()

## Key Classes and Functions

### ReactNativeSingleParser
*   `canParse(args: CmdArgs)`: Returns `true` if the input file matches the `__d` regex [src/fileParsers/reactNativeSingleParser.ts:34-44]().
*   `parse(args: CmdArgs)`: Reads the file, traverses the AST, and populates the `modules` array [src/fileParsers/reactNativeSingleParser.ts:46-83]().

### ReactNativeFolderParser
*   `canParse(args: CmdArgs)`: Scans the directory and returns `true` if any file matches the `__d` regex [src/fileParsers/reactNativeFolderParser.ts:37-50]().
*   `parse(args: CmdArgs)`: Processes all files in the directory, using a `ProgressBar` to track progress [src/fileParsers/reactNativeFolderParser.ts:52-92]().

### Shared Logic
Both parsers use `PerformanceTracker` to measure the time taken for the "parse" and "find-modules" phases [src/fileParsers/reactNativeSingleParser.ts:48-80](), [src/fileParsers/reactNativeFolderParser.ts:56-89]().

**Sources:** [src/fileParsers/reactNativeSingleParser.ts:26](), [src/fileParsers/reactNativeFolderParser.ts:28]()

---

# Page: Webpack Bundle Parsers

# Webpack Bundle Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fileParsers/webpackFolderParser.ts](src/fileParsers/webpackFolderParser.ts)
- [src/fileParsers/webpackParser.ts](src/fileParsers/webpackParser.ts)
- [src/fileParsers/webpackSingleParser.ts](src/fileParsers/webpackSingleParser.ts)

</details>



The Webpack bundle parsers are responsible for identifying, extracting, and normalizing modules from Webpack-bundled JavaScript files. Unlike Metro (React Native) bundles which use the `__d` function, Webpack bundles typically wrap modules in a large array or object passed to an IIFE (Immediately Invoked Function Expression) or a global callback like `window.webpackJsonp`.

## Overview of the Webpack Parsing Logic

The system utilizes a base class, `WebpackParser`, to provide shared logic for detecting Webpack structures and extracting module code, while `WebpackSingleParser` and `WebpackFolderParser` handle file I/O for single-file and directory-based inputs respectively.

### Detection Heuristics
A file is identified as a Webpack entry point if its source code contains specific strings associated with the Webpack runtime:
*   `window.webpackHotUpdate`
*   `"Loading chunk "` combined with `"ChunkLoadError"`

These checks are implemented in the `fileIsWebpackEntry` method [src/fileParsers/webpackParser.ts:31-31]().

### Module Parameter Mapping
Webpack modules generally follow a standard parameter signature: `(module, exports, __webpack_require__)`. The parser defines a fixed `PARAM_MAPPING` to handle these:
*   `module`: Index 0
*   `exports`: Index 1
*   `require`: Index 2

Sources: [src/fileParsers/webpackParser.ts:25-29]()

---

## The WebpackParser Base Class

The `WebpackParser` class [src/fileParsers/webpackParser.ts:24-115]() contains the core AST traversal logic. It searches for two primary patterns of module definition.

### 1. Entrypoint Pattern (Array-based)
In standard Webpack entry bundles, modules are often passed as an `ArrayExpression` to a `CallExpression` where the callee is an anonymous `FunctionExpression`.
*   **Structure**: `!function(modules) { ... }([ function(e, t, n) { ... }, ... ])`
*   **Handling**: The `parseAst` method detects this [src/fileParsers/webpackParser.ts:37-38]() and delegates to `parseArray`.

### 2. Chunk Pattern (JSONP)
Webpack "chunks" (lazy-loaded files) often use a global array push that is intercepted by the Webpack runtime.
*   **Structure**: `(window["webpackJsonp"] = window["webpackJsonp"] || []).push([[chunkId], { moduleId: function(e, t, n) { ... } }])`
*   **Handling**: The parser looks for `CallExpression` nodes where the callee involves an assignment to a property starting with `webpackJsonp` [src/fileParsers/webpackParser.ts:39-48](). It then extracts modules from either an array or an object [src/fileParsers/webpackParser.ts:49-56]().

### Module Extraction Flow

The following diagram illustrates how the `WebpackParser` traverses the AST to locate and instantiate `Module` objects.

**Webpack AST Extraction Logic**
```mermaid
graph TD
    subgraph "parseAst(ast, modules)"
        Start["traverse(ast)"] --> Call["CallExpression Found"]
        Call --> IsEntry{"Is Entrypoint?"}
        IsEntry -- "Yes (IIFE + Array)" --> PArray["parseArray()"]
        IsEntry -- "No" --> IsChunk{"Is webpackJsonp?"}
        IsChunk -- "Yes" --> CheckType{"Is Array or Object?"}
        CheckType -- "Array" --> PArray
        CheckType -- "Object" --> PObject["parseObject()"]
    end

    subgraph "Module Instantiation"
        PArray --> ExtractDeps["Extract Dependency IDs"]
        PObject --> ExtractDeps
        ExtractDeps --> NewMod["new Module(file, path, id, deps, mapping)"]
        NewMod --> Calc["newModule.calculateFields()"]
    end
```
Sources: [src/fileParsers/webpackParser.ts:33-62](), [src/fileParsers/webpackParser.ts:64-86](), [src/fileParsers/webpackParser.ts:88-114]()

---

## Implementation Details

### Dependency Extraction
Unlike Metro bundles which explicitly list dependencies in an array, Webpack bundles require the parser to scan the module's function body for calls to the `require` identifier (the 3rd parameter). 
1.  The parser identifies the `requireIdentifier` from the module function parameters [src/fileParsers/webpackParser.ts:70-71]().
2.  It traverses the module's scope to find `CallExpression` nodes where the callee matches this identifier [src/fileParsers/webpackParser.ts:73-75]().
3.  If the first argument is a `NumericLiteral`, it is recorded as a dependency [src/fileParsers/webpackParser.ts:76-76]().

### Parser Variants

| Class | Purpose | Key Methods |
| :--- | :--- | :--- |
| `WebpackSingleParser` | Parses a single `.js` file. | `canParse`, `parse` [src/fileParsers/webpackSingleParser.ts:24-53]() |
| `WebpackFolderParser` | Scans a directory for any Webpack entry points and parses all files in the folder. | `canParse`, `parse` [src/fileParsers/webpackFolderParser.ts:25-55]() |

**Data Flow: From File to Modules**
```mermaid
sequenceDiagram
    participant CLI as "CmdArgs"
    participant FP as "WebpackSingle/FolderParser"
    participant WP as "WebpackParser (Base)"
    participant M as "Module Class"

    CLI->>FP: canParse(args)
    FP->>WP: fileIsWebpackEntry(content)
    WP-->>FP: boolean
    CLI->>FP: parse(args)
    FP->>FP: fs.readFile / babylon.parse
    FP->>WP: parseAst(ast, modules)
    loop For each Module Node
        WP->>WP: parseArray / parseObject
        WP->>M: new Module(...)
        M->>M: calculateFields()
        WP->>WP: modules[id] = newModule
    end
    FP-->>CLI: Module[]
```
Sources: [src/fileParsers/webpackSingleParser.ts:34-53](), [src/fileParsers/webpackFolderParser.ts:35-55](), [src/fileParsers/webpackParser.ts:82-84]()

## Key Functions and Classes

*   **`WebpackParser.parseAst(ast, modules)`**: The entry point for AST analysis. It uses `@babel/traverse` to find the Webpack module container [src/fileParsers/webpackParser.ts:33-62]().
*   **`WebpackParser.parseArray(file, ast, modules)`**: Iterates through an array of function expressions, using the array index as the `moduleId` [src/fileParsers/webpackParser.ts:64-86]().
*   **`WebpackParser.parseObject(file, ast, modules)`**: Iterates through an object's properties, using the property key (if it's a numeric literal) as the `moduleId` [src/fileParsers/webpackParser.ts:88-114]().
*   **`Module.calculateFields()`**: Called immediately after a module is extracted to initialize its internal state and metadata [src/fileParsers/webpackParser.ts:83]().

Sources: [src/fileParsers/webpackParser.ts:24-115](), [src/fileParsers/webpackSingleParser.ts:1-54](), [src/fileParsers/webpackFolderParser.ts:1-56]()

---

# Page: Tagger Plugins

# Tagger Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/taggers/taggerList.ts](src/taggers/taggerList.ts)

</details>



The **Tagger** phase is the first stage of the plugin pipeline executed by the `Router`. Its primary purpose is to analyze the raw code and metadata of a `Module` to assign "tags"—boolean flags or string identifiers—that influence how the module is handled in subsequent **Editor** and **Decompiler** phases.

Taggers do not typically transform the AST; instead, they categorize modules (e.g., as NPM modules, CSS, or empty files) to optimize the decompilation process and improve the accuracy of module name resolution.

### The Role of Tags

Tags are stored within the `Module` instance and serve as signals for the rest of the system. For example:
*   **`isNpmModule`**: Set by module finders to indicate the code originates from a third-party library. This often prevents unnecessary decompilation of library internals and helps in mapping `require()` calls to package names.
*   **`isIgnored`**: Set when a module is empty or irrelevant, signaling the `Router` to skip further processing.
*   **`isStatic`**: Set for non-JavaScript content like CSS, which requires different output handling.

### Tagger Execution Order

Taggers are executed in two distinct passes defined in the `taggerList`. This ordering ensures that basic identification (like finding NPM modules) happens before more complex remapping logic.

#### Tagger Execution Flow
The following diagram illustrates how the `Router` iterates through the `taggerList` to process a `Module`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Start Tagger Phase"]
        Pass1["Pass 1: Identification"]
        Pass2["Pass 2: Refinement & Static Detection"]
        End["End Tagger Phase"]
    end

    subgraph "Code Entity Space"
        ModuleInstance["class Module"]
        RouterExec["class Router"]
        TaggerList["taggerList.ts"]
        
        EmptyIgnorer["EmptyIgnorer"]
        SimpleFinder["SimpleModuleFinder"]
        PolyfillFinder["PolyfillModuleFinder"]
        BabelFinder["BabelModuleFinder"]
        
        Remapper["PassthroughModuleRemapper"]
        CssFinder["CssFinder"]
    end

    Start --> RouterExec
    RouterExec --> TaggerList
    
    TaggerList -- "Pass 1" --> EmptyIgnorer
    EmptyIgnorer --> SimpleFinder
    SimpleFinder --> PolyfillFinder
    PolyfillFinder --> BabelFinder
    
    BabelFinder -- "Pass 2" --> Remapper
    Remapper --> CssFinder
    CssFinder --> End

    EmptyIgnorer -. "sets isIgnored" .-> ModuleInstance
    SimpleFinder -. "sets isNpmModule" .-> ModuleInstance
    CssFinder -. "sets isStatic" .-> ModuleInstance
```
**Sources:**
* `src/taggers/taggerList.ts:24-35`
* `src/module.ts` (for tag definitions)

---

### Tagger Categories

#### NPM Module Finders
These plugins attempt to match the module's code or metadata against known patterns used by popular libraries and build tools. They are critical for reconstructing a readable file tree, as they map numeric IDs back to human-readable package names.
*   **SimpleModuleFinder**: Matches modules based on exact string matches or common library signatures.
*   **BabelModuleFinder**: Identifies internal Babel helpers and transpilation artifacts.
*   **PolyfillModuleFinder**: Detects standard environment polyfills (e.g., `es6.promise`).

For details, see [NPM Module Finders](#4.1).

**Sources:**
* `src/taggers/taggerList.ts:27-29`

#### Structural & Static Taggers
These taggers handle the lifecycle and content type of the module, ensuring that the decompiler doesn't waste resources on empty files or misinterpret static assets.
*   **EmptyIgnorer**: Flags modules with no meaningful content so they can be discarded early.
*   **CssFinder**: Detects static CSS strings often found in Webpack or React Native Web bundles and sets the `isStatic` flag.
*   **PassthroughModuleRemapper**: Handles modules that simply re-export another module (common in bundled code), ensuring dependencies point to the ultimate destination.

For details, see [Other Taggers](#4.2).

**Sources:**
* `src/taggers/taggerList.ts:26`
* `src/taggers/taggerList.ts:31-32`

---

### Plugin Pipeline Integration
Taggers implement the `PluginConstructor` interface. While they have access to the Babel AST via `getVisitor`, many taggers operate on the `Module` object directly during the `evaluate` or `afterPass` hooks to set metadata.

| Plugin | Pass | Primary Responsibility | Target Tag/Field |
| :--- | :--- | :--- | :--- |
| `EmptyIgnorer` | 1 | Detects null/empty modules | `module.isIgnored` |
| `SimpleModuleFinder` | 1 | Matches known NPM strings | `module.isNpmModule` |
| `PassthroughModuleRemapper` | 2 | Resolves `module.exports = require(x)` | `module.dependencies` |
| `CssFinder` | 2 | Identifies raw CSS content | `module.isStatic` |

**Sources:**
* `src/taggers/taggerList.ts:24-33`
* `src/plugin.ts`

---

# Page: NPM Module Finders

# NPM Module Finders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/taggers/npmModuleFinders/babelModuleFinder.ts](src/taggers/npmModuleFinders/babelModuleFinder.ts)
- [src/taggers/npmModuleFinders/moduleFinder.ts](src/taggers/npmModuleFinders/moduleFinder.ts)
- [src/taggers/npmModuleFinders/polyfillModuleFinder.ts](src/taggers/npmModuleFinders/polyfillModuleFinder.ts)
- [src/taggers/npmModuleFinders/simpleModuleFinder.ts](src/taggers/npmModuleFinders/simpleModuleFinder.ts)

</details>



NPM Module Finders are a specialized category of Tagger plugins responsible for identifying third-party libraries and polyfills within a bundled JavaScript file. Because minified bundles strip away file names and directory structures, these finders use heuristics—such as unique error strings, license comments, and code structural patterns—to map anonymous module IDs back to their original NPM package names.

## The ModuleFinder Base Class

All NPM detection logic inherits from the `ModuleFinder` abstract class. This class provides the foundational mechanism for marking a module as a known third-party entity.

### Key Mechanism: tagAsNpmModule
The `tagAsNpmModule` method is the primary API for committing a detection result to the `Module` object [src/taggers/npmModuleFinders/moduleFinder.ts:23-32](). 

When a match is found:
1.  **Validation**: It checks if the module has already been tagged. If a conflict occurs (e.g., two different finders claim the same module), it throws an error [src/taggers/npmModuleFinders/moduleFinder.ts:24-26]().
2.  **Tagging**: It sets `this.module.isNpmModule` to `true` [src/taggers/npmModuleFinders/moduleFinder.ts:28]().
3.  **Ignoring**: It sets `this.module.ignored = true`, which instructs the decompiler to skip source code reconstruction for this module, as it is a known external dependency [src/taggers/npmModuleFinders/moduleFinder.ts:29]().
4.  **Naming**: It assigns the official package name (e.g., `react`) and an optional preferred variable name (e.g., `React`) [src/taggers/npmModuleFinders/moduleFinder.ts:30-31]().

**Sources:**
- [src/taggers/npmModuleFinders/moduleFinder.ts:20-35]()

---

## SimpleModuleFinder

`SimpleModuleFinder` is the most extensive finder, using three primary mapping strategies to identify common libraries like `react`, `redux`, and `crypto-js`.

### Detection Strategies
1.  **Comment Mappings**: Matches unique strings in code comments, typically license headers or file names (e.g., `react.production.min.js`) [src/taggers/npmModuleFinders/simpleModuleFinder.ts:25-31]().
2.  **String Mappings**: Matches specific internal strings, such as error messages or documentation URLs that are unlikely to appear in other packages (e.g., React's error decoder URL) [src/taggers/npmModuleFinders/simpleModuleFinder.ts:33-50]().
3.  **Code Regex Mappings**: Uses regular expressions to match structural code patterns for complex libraries like `jsonwebtoken` or `elliptic` [src/taggers/npmModuleFinders/simpleModuleFinder.ts:52-58]().

### Data Flow: Simple Identification
The following diagram illustrates how `SimpleModuleFinder` processes a module's metadata to identify a package.

**SimpleModuleFinder Identification Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RN["'react-native'"]
        RDOM["'react-dom'"]
        ERR_STR["'progress-bar-android-moved'"]
    end

    subgraph "Code Entity Space"
        SMF["SimpleModuleFinder"]
        MOD["Module Object"]
        TAG["tagAsNpmModule()"]
        STR_MAP["stringMappings"]
    end

    MOD -- "contains" --> ERR_STR
    SMF -- "looks up" --> STR_MAP
    STR_MAP -- "matches" --> ERR_STR
    SMF -- "calls" --> TAG
    TAG -- "sets moduleName" --> RN
```
**Sources:**
- [src/taggers/npmModuleFinders/simpleModuleFinder.ts:22-101]()
- [src/taggers/npmModuleFinders/moduleFinder.ts:23-32]()

---

## BabelModuleFinder

`BabelModuleFinder` specifically targets Babel runtime helpers. Unlike general libraries, these helpers are often inlined or slightly modified by minifiers, requiring precise regular expressions that account for minified variable names.

### Supported Helpers
It identifies several critical `@babel/runtime/helpers` including:
*   `classCallCheck`
*   `toConsumableArray` [src/taggers/npmModuleFinders/babelModuleFinder.ts:25-27]()
*   `slicedToArray` [src/taggers/npmModuleFinders/babelModuleFinder.ts:28-30]()
*   `interopRequireDefault` [src/taggers/npmModuleFinders/babelModuleFinder.ts:31-34]()
*   `createClass` [src/taggers/npmModuleFinders/babelModuleFinder.ts:38-40]()

### Implementation Detail
The `evaluate` function iterates through a `moduleMap` where keys are Babel package paths and values are arrays of `RegExp`. It tests these against `this.module.originalCode` [src/taggers/npmModuleFinders/babelModuleFinder.ts:46-53]().

**Sources:**
- [src/taggers/npmModuleFinders/babelModuleFinder.ts:20-54]()

---

## PolyfillModuleFinder

`PolyfillModuleFinder` identifies environment polyfills (e.g., `ResizeObserver`). It functions similarly to `SimpleModuleFinder` but additionally sets the `this.module.isPolyfill` flag to `true` [src/taggers/npmModuleFinders/polyfillModuleFinder.ts:40,48,56]().

### Evaluation Logic
The finder prioritizes detection in the following order:
1.  **Comments**: Scans `moduleComments`.
2.  **Strings**: Scans `moduleStrings`.
3.  **Regex**: Scans `originalCode` for structural patterns like `void 0!==window.ResizeObserver` [src/taggers/npmModuleFinders/polyfillModuleFinder.ts:32,52]().

**Sources:**
- [src/taggers/npmModuleFinders/polyfillModuleFinder.ts:22-58]()

---

## Summary of Finder Heuristics

The following table summarizes the data points used by the finders to differentiate modules:

| Finder | Primary Target | Data Sources Used | Key Code Entities |
| :--- | :--- | :--- | :--- |
| **Simple** | General NPM Packages | `moduleComments`, `moduleStrings`, `originalCode` | `commentMappings`, `stringMappings`, `codeRegexMappings` |
| **Babel** | `@babel/runtime` | `originalCode` (Regex) | `moduleMap` |
| **Polyfill** | Environment Shims | `moduleComments`, `moduleStrings`, `originalCode` | `codeRegexMappings`, `isPolyfill` flag |

### Finder Execution Architecture
The Router executes these finders during the first pass of the Tagger phase.

**Module Identification Architecture**
```mermaid
graph TD
    subgraph "Input Processing"
        MOD_CODE["Module.originalCode"]
        MOD_STR["Module.moduleStrings"]
        MOD_COM["Module.moduleComments"]
    end

    subgraph "Finder Logic"
        FINDER_BASE["ModuleFinder (Abstract)"]
        SMF["SimpleModuleFinder"]
        BMF["BabelModuleFinder"]
        PMF["PolyfillModuleFinder"]
    end

    subgraph "Output State"
        IS_NPM["isNpmModule = true"]
        IS_IGN["ignored = true"]
        MOD_NAME["moduleName = '...'"]
    end

    MOD_CODE & MOD_STR & MOD_COM --> SMF & BMF & PMF
    SMF & BMF & PMF -- "inherits" --> FINDER_BASE
    FINDER_BASE -- "invokes tagAsNpmModule" --> IS_NPM & IS_IGN & MOD_NAME
```

**Sources:**
- [src/taggers/npmModuleFinders/moduleFinder.ts:20-35]()
- [src/taggers/npmModuleFinders/simpleModuleFinder.ts:82-101]()
- [src/taggers/npmModuleFinders/babelModuleFinder.ts:46-53]()
- [src/taggers/npmModuleFinders/polyfillModuleFinder.ts:35-58]()

---

# Page: Other Taggers

# Other Taggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/taggers/remappers/passthroughModuleRemapper.ts](src/taggers/remappers/passthroughModuleRemapper.ts)
- [src/taggers/static/cssFinder.ts](src/taggers/static/cssFinder.ts)
- [src/taggers/vanilla/emptyIgnorer.ts](src/taggers/vanilla/emptyIgnorer.ts)

</details>



The "Other Taggers" category encompasses specialized plugins within the Tagger phase that perform cleanup, optimization, and static asset detection. Unlike the NPM Module Finders which focus on library identification, these taggers handle structural anomalies like empty modules, passthrough export patterns, and static CSS content extraction.

## EmptyIgnorer

The `EmptyIgnorer` is a simple utility plugin that identifies modules containing no executable code. This is common in bundles where modules might be reserved but stripped, or serve as empty placeholders.

### Implementation
The plugin operates during **Pass 1** [src/taggers/vanilla/emptyIgnorer.ts:22-22](). It inspects the `body` of the module's root AST node. If the length of the body statements is zero, the module is marked as `ignored` [src/taggers/vanilla/emptyIgnorer.ts:26-29]().

### Logic Flow
1. Access `this.module.rootPath.node.body.body` [src/taggers/vanilla/emptyIgnorer.ts:26-26]().
2. Check if the statement array is empty.
3. If empty, set `this.module.ignored = true` and log the action [src/taggers/vanilla/emptyIgnorer.ts:27-28]().

**Sources:**
- [src/taggers/vanilla/emptyIgnorer.ts:21-31]()

---

## PassthroughModuleRemapper

The `PassthroughModuleRemapper` is a structural optimization plugin. It identifies modules that exist solely to re-export another module (a common pattern in minified bundles or library entry points). Instead of keeping these "middle-man" modules, it remaps all references to point directly to the target module and ignores the passthrough.

### Implementation Details
This plugin runs during **Pass 2** [src/taggers/vanilla/emptyIgnorer.ts:27-27](). It looks for modules where the entire body consists of a single assignment to `module.exports` (or the equivalent parameter mapping) [src/taggers/remappers/passthroughModuleRemapper.ts:31-31]().

### Remapping Process
1. **Identification**: The plugin verifies the assignment is targeting the `exports` property of the module's parameter [src/taggers/remappers/passthroughModuleRemapper.ts:35-37]().
2. **Dependency Resolution**: It identifies the target module being called or referenced in the assignment [src/taggers/remappers/passthroughModuleRemapper.ts:44-44]().
3. **Global Update**: It iterates through the entire `moduleList`. For every module that depended on the current passthrough module, it updates their dependency list to point to the `passthroughDependency.moduleId` instead [src/taggers/remappers/passthroughModuleRemapper.ts:55-57]().
4. **Tagging**: The passthrough module is marked as `ignored` and flagged as `isNpmModule` to ensure it doesn't interfere with source reconstruction [src/taggers/remappers/passthroughModuleRemapper.ts:52-53]().

### Passthrough Remapping Logic
Title: PassthroughModuleRemapper Data Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["PassthroughModuleRemapper"]
        B["this.module (Source)"]
        C["passthroughDependency (Target)"]
        D["this.moduleList"]
    end

    A -->|"evaluates body length == 1"| B
    B -->|"AssignmentExpression"| Target["module.exports = require(ID)"]
    Target -->|"getModuleDependency()"| C
    C -->|"updates all references"| D
    D -->|"dep === Source.id ? Target.id : dep"| D
    B -->|"set ignored = true"| B
```

**Sources:**
- [src/taggers/remappers/passthroughModuleRemapper.ts:26-61]()

---

## CssFinder

The `CssFinder` plugin detects static CSS content embedded within bundles, specifically targeting patterns generated by `css-loader` and `style-loader`.

### Implementation
Running in **Pass 2**, this plugin looks for a specific dependency structure: a module that has exactly two dependencies, one of which is `style-loader` [src/taggers/static/cssFinder.ts:22-28]().

### Data Extraction
If the criteria are met, the plugin performs the following:
1. **Identify CSS Source**: It finds the dependency ID that is NOT the `style-loader` [src/taggers/static/cssFinder.ts:31-32]().
2. **Set Static Flag**: Sets `this.module.isStatic = true` [src/taggers/static/cssFinder.ts:34-34]().
3. **Capture Content**: It pulls the raw CSS string from the `moduleStrings` array of the CSS dependency module and assigns it to `this.module.staticContent` [src/taggers/static/cssFinder.ts:36-36]().
4. **Cleanup**: Marks both the current module and the raw CSS dependency module as `ignored` [src/taggers/static/cssFinder.ts:35-39]().
5. **Tagging**: Adds the `css` tag to the module's `tags` array [src/taggers/static/cssFinder.ts:37-37]().

### CSS Detection Architecture
Title: CssFinder Static Content Extraction
```mermaid
graph LR
    subgraph "Natural Language Space"
        L1["Style Loader Module"]
        L2["Raw CSS Module"]
        L3["Main CSS Entry"]
    end

    subgraph "Code Entity Space"
        M1["this.moduleList[styleLoaderDep]"]
        M2["this.moduleList[cssDep]"]
        M3["this.module"]
    end

    M3 -- "depends on" --> M1
    M3 -- "depends on" --> M2
    
    M2 -.->|"moduleStrings[0]"| Content["staticContent"]
    Content ==> M3
    
    M3 -- "tags.push('css')" --> Tags["module.tags"]
    M3 -- "isStatic = true" --> StaticFlag["module.isStatic"]
```

**Sources:**
- [src/taggers/static/cssFinder.ts:21-41]()

---

## Summary of Tagger Roles

| Tagger | Pass | Primary Action | Key Property Modified |
| :--- | :--- | :--- | :--- |
| `EmptyIgnorer` | 1 | Drops empty modules | `module.ignored` |
| `PassthroughModuleRemapper` | 2 | Bypasses proxy modules | `module.dependencies` (global) |
| `CssFinder` | 2 | Extracts CSS strings | `module.isStatic`, `module.staticContent` |

**Sources:**
- [src/taggers/vanilla/emptyIgnorer.ts:22-22]()
- [src/taggers/remappers/passthroughModuleRemapper.ts:27-27]()
- [src/taggers/static/cssFinder.ts:22-22]()

---

# Page: Editor Plugins

# Editor Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/editors/editorList.ts](src/editors/editorList.ts)

</details>



The **Editor** phase is the second stage of the `react-native-decompiler` pipeline, executing immediately after the **Tagger** phase and before the main **Decompiler** phase [src/router.ts:100-110](). While Taggers identify the nature of modules, Editors perform structural and line-level AST transformations to normalize the code.

The primary goal of this phase is to "undo" specific minification patterns and transpilation artifacts that would otherwise confuse the more complex decompiler logic in later passes. The editors are registered in a central `editorList` [src/editors/editorList.ts:22-28]() and are executed by the `Router` across two distinct passes.

### Execution Pipeline

The Editor phase operates on the AST (Abstract Syntax Tree) generated from the `moduleCode` [src/module.ts:24](). By cleaning up the AST early, these plugins ensure that subsequent passes (like JSX conversion or Class reconstruction) encounter a more standard JavaScript structure.

#### Editor Pass Architecture
The following diagram illustrates how the `editorList` integrates into the `Router` execution flow:

**Editor Plugin Integration**
```mermaid
graph TD
    subgraph "Router Execution Engine"
        A["Tagger Phase (Pass 0)"] --> B["Editor Phase (Pass 1 & 2)"]
        B --> C["Decompiler Phase (Pass 1-4)"]
    end

    subgraph "editorList [src/editors/editorList.ts]"
        B1["CommaOperatorUnwrapper (Pass 1)"]
        B2["BabelInlineConverters (Pass 2)"]
        B3["EsModuleCleaner (Pass 2)"]
        B4["NoUndefinedExport (Pass 2)"]
    end

    B --- B1
    B --- B2
    B --- B3
    B --- B4
```
**Sources:** [src/editors/editorList.ts:22-28](), [src/router.ts:100-110]()

---

### Structural Editors
Structural editors focus on the fundamental shape of the JavaScript code. They transform complex, minified expressions into multiple discrete statements, which is essential for accurate variable tracking and scope analysis.

*   **CommaOperatorUnwrapper**: This plugin targets the comma operator (`,`), which minifiers use to chain multiple expressions into a single statement. It "unwraps" these into separate lines, making the code readable and allowing Babel's scope crawler to correctly identify variable assignments.
*   **NoUndefinedExport**: This plugin cleans up unnecessary export assignments where a module attempts to export an `undefined` value, often a remnant of aggressive dead-code elimination or specific bundling configurations.
*   **EsModuleCleaner**: Handles the removal of `__esModule` flag definitions [src/editors/editorList.ts:17]() that are redundant once the decompiler has identified the module type.

For more details on these structural transformations, see **[Structural Editors (#5.1)]**.

**Sources:** [src/editors/editorList.ts:16-20](), [src/editors/unwrappers/commaOperatorUnwrapper.ts:1-10]()

---

### Babel Inline Converters
Babel often inlines small helper functions (like `_interopRequireDefault` or `_classCallCheck`) directly into every file in a bundle to save on import overhead. This results in significant code duplication and obscures the original source logic.

The `BabelInlineConverters` plugin [src/editors/editorList.ts:19]() identifies these inlined patterns and replaces them with standard `require()` calls to `@babel/runtime/helpers`. This not only cleans the code but also allows the decompiler to treat these helpers as standard external dependencies.

**Inlined Helper Detection**
```mermaid
graph LR
    subgraph "Natural Language Space"
        H1["Class Check Helper"]
        H2["Default Import Helper"]
        H3["Array Slicing Helper"]
    end

    subgraph "Code Entity Space (BabelInlineConverters)"
        C1["classCallCheck"]
        C2["interopRequireDefault"]
        C3["slicedToArray"]
    end

    H1 --- C1
    H2 --- C2
    H3 --- C3

    C1 --> R["require('@babel/runtime/helpers/classCallCheck')"]
    C2 --> R2["require('@babel/runtime/helpers/interopRequireDefault')"]
```

For a deep dive into the detection heuristics for these helpers, see **[Babel Inline Converters (#5.2)]**.

**Sources:** [src/editors/editorList.ts:19](), [src/editors/converters/babelInlineConverters.ts:1-20]()

---

### Editor List Configuration
The order of execution is defined in `editorList.ts`. Note that `CommaOperatorUnwrapper` typically runs in Pass 1 to prepare the ground for the more specific converters in Pass 2.

| Plugin | Pass | Purpose |
| :--- | :--- | :--- |
| `CommaOperatorUnwrapper` | 1 | Splits `a(), b()` into `a(); b();` |
| `BabelInlineConverters` | 2 | Replaces inlined helpers with `@babel/runtime` |
| `EsModuleCleaner` | 2 | Removes `Object.defineProperty(exports, "__esModule", ...)` |
| `NoUndefinedExport` | 2 | Removes `exports.foo = undefined` |

**Sources:** [src/editors/editorList.ts:22-28]()

---

# Page: Structural Editors

# Structural Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/editors/cleaners/esModuleCleaner.ts](src/editors/cleaners/esModuleCleaner.ts)
- [src/editors/unwrappers/commaOperatorUnwrapper.ts](src/editors/unwrappers/commaOperatorUnwrapper.ts)
- [src/editors/variables/noUndefinedExport.ts](src/editors/variables/noUndefinedExport.ts)

</details>



Structural Editors represent the first stage of AST transformation in the `react-native-decompiler` pipeline. These plugins focus on normalizing minified or transpiled JavaScript structures into a format that subsequent decompiler passes can easily analyze. Specifically, they handle the unwrapping of complex comma-separated expressions and the removal of boilerplate export initializations.

### Overview of Structural Transformation
Structural editors run during the early passes of the `Router` execution engine. Their primary goal is to simplify the AST hierarchy without yet attempting to reconstruct high-level language features like classes or JSX. By breaking down multi-expression statements and cleaning up minifier artifacts, they ensure that later plugins (such as `BabelClassEvaluator` or `RequireMapper`) operate on a predictable, linear statement structure.

| Plugin | Pass | Primary Responsibility |
| :--- | :--- | :--- |
| `CommaOperatorUnwrapper` | 1 | Splits `SequenceExpression` (comma operators) into individual `ExpressionStatement` nodes. |
| `NoUndefinedExport` | 2 | Removes `exports.X = void 0` assignments commonly found in transpiled code. |
| `EsModuleCleaner` | 2 | Identifies and removes `__esModule` property definitions, tagging the module for ES6 conversion. |

Sources: [src/editors/unwrappers/commaOperatorUnwrapper.ts:23-25](), [src/editors/variables/noUndefinedExport.ts:23-25](), [src/editors/cleaners/esModuleCleaner.ts:30-31]()

---

### CommaOperatorUnwrapper
Minifiers frequently use the comma operator to group multiple operations into a single statement, reducing byte count but obscuring the logical flow. `CommaOperatorUnwrapper` reverses this by identifying `SequenceExpression` nodes in critical positions and lifting them into separate statements.

#### Implementation Details
The plugin utilizes a `Visitor` to target three specific locations where comma operators occur:

1.  **Return Statements**: Converts `return a(), b(), c;` into:
    ```javascript
    a();
    b();
    return c;
    ```
    [src/editors/unwrappers/commaOperatorUnwrapper.ts:29-42]()
2.  **Variable Declarations**: Handles cases where a variable's initial value is a sequence. It also attempts to merge assignments within the sequence back into the declaration if the identifiers match. [src/editors/unwrappers/commaOperatorUnwrapper.ts:43-67]()
3.  **Expression Statements**: Directly replaces a standalone sequence expression with a series of individual statements using `path.replaceWithMultiple`. [src/editors/unwrappers/commaOperatorUnwrapper.ts:68-76]()

#### Filtering Heuristics
Not all expressions in a sequence are converted to statements. The helper `sequenceExpressionToStatements` filters out certain "useless" expressions that might be artifacts of minification, such as standalone member expressions (e.g., `this.a;`) that do not perform a side effect. [src/editors/unwrappers/commaOperatorUnwrapper.ts:80-87]()

#### Data Flow: Sequence Unwrapping
The following diagram illustrates how the `CommaOperatorUnwrapper` processes a `SequenceExpression` within a `ReturnStatement`.

**Logic Flow for ReturnStatement Unwrapping**
```mermaid
graph TD
    node_start["ReturnStatement Path"] --> node_check["Is argument a SequenceExpression?"]
    node_check -- "Yes" --> node_extract["Extract expressions.slice(0, -1)"]
    node_check -- "No" --> node_exit["Exit"]
    node_extract --> node_convert["sequenceExpressionToStatements()"]
    node_convert --> node_insert["path.insertBefore(Statements)"]
    node_insert --> node_replace["Replace Return argument with final expression"]
    node_replace --> node_remove["Remove processed expressions from original path"]
```
Sources: [src/editors/unwrappers/commaOperatorUnwrapper.ts:29-42](), [src/editors/unwrappers/commaOperatorUnwrapper.ts:80-87]()

---

### NoUndefinedExport
Transpilers like Babel often initialize all exported members to `undefined` (using `void 0`) at the top of a module to ensure the shape of the `exports` object is defined before execution. `NoUndefinedExport` identifies and removes these assignments to reduce noise in the final output.

#### Identification Criteria
The plugin looks for `AssignmentExpression` nodes that meet the following strict criteria:
*   **Left Side**: A `MemberExpression` where the object name is exactly `exports`. [src/editors/variables/noUndefinedExport.ts:30-32]()
*   **Right Side**: A `UnaryExpression` using the `void` operator on a numeric literal `0` (the standard minified representation of `undefined`). [src/editors/variables/noUndefinedExport.ts:30-32]()

When a match is found, the plugin locates the parent `ExpressionStatement` and removes it entirely from the AST. [src/editors/variables/noUndefinedExport.ts:34-36]()

**Entity Mapping: Export Cleanup**
```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["'exports.foo = void 0'"]
        S2["'Remove the line'"]
    end

    subgraph "Code Entity Space"
        C1["AssignmentExpression"]
        C2["NoUndefinedExport.getVisitor()"]
        C3["path.remove()"]
    end

    S1 <--> C1
    C1 --> C2
    C2 --> C3
    C3 <--> S2
```
Sources: [src/editors/variables/noUndefinedExport.ts:27-39]()

---

### EsModuleCleaner
While primarily a "cleaner," `EsModuleCleaner` performs a structural role by identifying if a module was originally an ES6 module. It searches for the standard Babel/TypeScript boilerplate:
`Object.defineProperty(exports, '__esModule', { value: true });`

#### Functional Logic
1.  **Traversal**: It navigates to the module body using `this.navigateToModuleBody(path)`. [src/editors/cleaners/esModuleCleaner.ts:34]()
2.  **Validation**: It checks for a `CallExpression` calling `Object.defineProperty`. It specifically validates that the first argument refers to the `exports` parameter of the module function by checking the scope's binding identifier. [src/editors/cleaners/esModuleCleaner.ts:38-43]()
3.  **Tagging**: If the `__esModule` string literal is found as the second argument, the plugin adds the `__esModule` tag to the `Module` instance. [src/editors/cleaners/esModuleCleaner.ts:44-46]()
4.  **Removal**: The line is filtered out of the module's body to prevent it from appearing in the final decompiled source. [src/editors/cleaners/esModuleCleaner.ts:47]()

Sources: [src/editors/cleaners/esModuleCleaner.ts:33-49]()

---

# Page: Babel Inline Converters

# Babel Inline Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/editors/converters/babelInlineConverters.ts](src/editors/converters/babelInlineConverters.ts)

</details>



The `BabelInlineConverters` plugin is a structural editor responsible for identifying and replacing inlined Babel runtime helpers with standardized `require()` calls to `@babel/runtime/helpers`. 

When code is bundled and minified, Babel helpers (like those for class creation, inheritance, or destructuring) are often inlined directly into the module or defined as local utility functions to save space. This plugin reverses that process, making the AST cleaner for subsequent decompiler passes like the `BabelClassEvaluator` [src/editors/converters/babelInlineConverters.ts:20-23]().

## Overview

`BabelInlineConverters` operates during the **Editor** phase on **Pass 2** [src/editors/converters/babelInlineConverters.ts:24-25](). It targets specific code patterns that match the structure of Babel's transpilation artifacts.

### Key Responsibilities
*   **Detection**: Uses AST pattern matching to find inlined functions that perform Babel runtime tasks.
*   **Normalization**: Replaces local helper definitions with `require('@babel/runtime/helpers/...')`.
*   **Deduplication**: Tracks if a helper has already been "required" in the current module to avoid redundant declarations [src/editors/converters/babelInlineConverters.ts:69-75]().
*   **Tagging**: Adds metadata tags like `babel-interop` or `babel-createClass` to the module for downstream processing [src/editors/converters/babelInlineConverters.ts:76]().

## Implementation Details

The plugin implements a Babel `Visitor` that hooks into `FunctionDeclaration`, `CallExpression`, and `VariableDeclarator` nodes [src/editors/converters/babelInlineConverters.ts:30-45]().

### Conversion Logic Flow

The following diagram illustrates how the `BabelInlineConverters` processes a module to identify and replace helpers.

**Babel Helper Normalization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Inlined Helper Code"]
        B["Standardized Runtime Call"]
    end

    subgraph "Code Entity Space"
        direction TB
        Node["Babel NodePath"] --> Visitor["getVisitor()"]
        Visitor --> FD["FunctionDeclaration"]
        Visitor --> CE["CallExpression"]
        Visitor --> VD["VariableDeclarator"]

        FD --> IRDF["interopRequireDefaultFunction()"]
        CE --> CCF["createClassFunctionInline()"]
        CE --> CCC["classCallCheckInline()"]
        CE --> ATI["assertThisInitalizedInline()"]
        VD --> IRDV["interopRequireDefaultVarInline()"]
        VD --> STA["slicedToArrayFunction()"]

        IRDF -- "Match Pattern" --> GEN["generateRequireDeclaration()"]
        CCF -- "Match Pattern" --> GEN
    end

    A --> Node
    GEN --> B
```
Sources: [src/editors/converters/babelInlineConverters.ts:30-45](), [src/editors/converters/babelInlineConverters.ts:47-51]()

### Supported Helpers

| Helper | Detection Strategy | Replacement |
| :--- | :--- | :--- |
| `interopRequireDefault` | Detects functions checking for `__esModule` and returning `.default` [src/editors/converters/babelInlineConverters.ts:57-64](). | `require('@babel/runtime/helpers/interopRequireDefault')` |
| `createClass` | Detects an IIFE that defines property descriptors for prototypes [src/editors/converters/babelInlineConverters.ts:102-111](). | `require('@babel/runtime/helpers/createClass')` |
| `classCallCheck` | Detects function calls containing the error string "Cannot call a class as a function" [src/editors/converters/babelInlineConverters.ts:133-141](). | Node is removed (redundant for decompilation) [src/editors/converters/babelInlineConverters.ts:149](). |
| `slicedToArray` | Detects variable declarators implementing array iterator logic [src/editors/converters/babelInlineConverters.ts:42](). | `require('@babel/runtime/helpers/slicedToArray')` |

## Data Flow & State Management

The plugin maintains internal state during the traversal of a single module to ensure that once a helper is converted to a `require` statement, subsequent occurrences of the same helper within that module point to the same identifier.

**Stateful Identifier Mapping**
```mermaid
sequenceDiagram
    participant P as BabelInlineConverters
    participant S as Babel Scope
    participant N as NodePath

    P->>N: Detects interopRequireDefault pattern
    alt interopRequireName is undefined
        P->>P: Store path.node.id.name in interopRequireName
        P->>N: replaceWith(require('@babel/runtime/...'))
    else interopRequireName exists
        P->>S: rename(current_id, interopRequireName)
        P->>N: remove()
    end
    P->>P: addTag('babel-interop')
```
Sources: [src/editors/converters/babelInlineConverters.ts:69-77](), [src/editors/converters/babelInlineConverters.ts:119-127]()

### Pattern Matching Example: `interopRequireDefault`
The plugin looks for a specific structure where a function takes one argument and returns a conditional expression checking the `__esModule` property:

1.  **Check Params**: Exactly 1 parameter [src/editors/converters/babelInlineConverters.ts:59]().
2.  **Check Body**: Exactly 1 statement, which must be a `ReturnStatement` [src/editors/converters/babelInlineConverters.ts:59]().
3.  **Check Logic**: The return argument must be a `ConditionalExpression` testing for the existence of the object and its `__esModule` property [src/editors/converters/babelInlineConverters.ts:60-64]().

If these conditions are met, the plugin logs the removal via `debugLog` and performs the replacement [src/editors/converters/babelInlineConverters.ts:66-74]().

## Helper Functions

*   `generateRequireDeclaration(name, module)`: Creates a `const name = require('module')` statement [src/editors/converters/babelInlineConverters.ts:47-51]().
*   `generateRequireDeclarator(name, module)`: Creates a variable declarator `name = require('module')` for use inside existing `var/let/const` blocks [src/editors/converters/babelInlineConverters.ts:53-55]().

Sources:
* [src/editors/converters/babelInlineConverters.ts:1-154]()

---

# Page: Decompiler Plugins

# Decompiler Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompilers/decompilerList.ts](src/decompilers/decompilerList.ts)

</details>



The **Decompiler Phase** is the final and most complex stage of the transformation pipeline. While the Tagger phase identifies modules and the Editor phase performs initial structural normalization, the Decompiler phase focuses on reconstructing high-level JavaScript and React patterns from minified, transpiled, and bundled code.

This phase is governed by the `decompilerList` [src/decompilers/decompilerList.ts:35-56](), which orchestrates a sequence of plugins across four distinct passes. These passes are designed to ensure that simple syntax expansions (like converting `!0` to `true`) occur before complex structural reconstructions (like converting `React.createElement` to JSX).

### Pipeline Execution Flow

The decompiler phase transitions the Abstract Syntax Tree (AST) from "Machine-Optimized" to "Human-Readable" through a series of progressive transformations. The `Router` executes these plugins based on their assigned `pass` property.

#### Decompiler Pass Architecture

The following diagram illustrates how the `decompilerList` maps specific code entities to the transformation passes.

**Decompiler Entity Mapping**
```mermaid
graph TD
    subgraph "Pass 1: Normalization & Mapping"
        [RequireMapper] --> "require(123) -> require('./Module')"
        [VoidZeroToUndefined] --> "void 0 -> undefined"
        [LongBooleans] --> "!0 -> true"
        [PowCleaner] --> "Math.pow(a, b) -> a ** b"
    end

    subgraph "Pass 2: Module System Conversion"
        [ExportsToEs6] --> "module.exports -> export"
        [ImportsToEs6] --> "require() -> import"
    end

    subgraph "Pass 3: Structural Reconstruction"
        [BabelClassEvaluator] --> "ES5 Prototype -> ES6 Class"
        [JSXConverter] --> "React.createElement -> <JSX />"
        [ToConsumableArrayCleaner] --> "_toConsumableArray -> [...arr]"
    end

    subgraph "Pass 4: Refinement"
        [SetStateRenamer] --> "Rename obfuscated React state setters"
    end

    "Pass 1" --> "Pass 2"
    "Pass 2" --> "Pass 3"
    "Pass 3" --> "Pass 4"
```
Sources: [src/decompilers/decompilerList.ts:35-56]()

### Plugin Categories

The decompiler plugins are categorized by the type of transformation they perform. Each category addresses a specific artifact of the build process (minification, Babel transpilation, or bundling).

#### Code Cleaners & Longhanders
These plugins reverse minifier optimizations. They convert compact, "short" syntax back into "long" syntax that is standard in source code. Examples include converting `!0` to `true` or unwrapping hanging `if-else` statements.
For details, see [Code Cleaners & Longhanders](#6.1).

#### Evaluators & Mappers
These plugins handle the core logic of the bundle structure. The `RequireMapper` is critical here, as it replaces numerical module IDs with actual file paths determined during the parsing phase. Other evaluators handle array destructuring and spread syntax reconstruction.
For details, see [Evaluators & Mappers](#6.2).

#### Babel-Specific Decompilers
Babel transforms modern ES6+ features into ES5 for compatibility. These plugins detect common Babel helper patterns (like `_classCallCheck` or `_toConsumableArray`) and reverse them to restore classes and modern array operations.
For details, see [Babel-Specific Decompilers](#6.3).

#### ES6 Module Conversion
When the `--es6` flag is provided to the CLI, these plugins attempt to convert CommonJS `require` and `module.exports` syntax into standard ES6 `import` and `export` statements. This process relies on detecting the `__esModule` flag and analyzing binding usage.
For details, see [ES6 Module Conversion](#6.4).

#### React-Specific Decompilers
These plugins target React-specific patterns. The most significant is the `JSXConverter`, which transforms `React.createElement` calls back into JSX syntax. It also tags modules with the `jsx` tag, ensuring they are saved with a `.jsx` or `.tsx` extension.
For details, see [React-Specific Decompilers](#6.5).

### Pass Ordering Rationale

The order of plugins in `decompilerList` is strictly controlled to prevent transformation conflicts:

1.  **Pass 1 (Normalization):** Cleans up basic minification. It is essential that `RequireMapper` [src/decompilers/decompilerList.ts:38-38]() runs early so that subsequent plugins can identify dependencies by name rather than ID.
2.  **Pass 2 (Module System):** Converts the module syntax [src/decompilers/decompilerList.ts:48-49](). This is done before Pass 3 because structural reconstructions (like classes) often involve imported components.
3.  **Pass 3 (High-Level Syntax):** Reconstructs complex structures like Classes and JSX [src/decompilers/decompilerList.ts:51-53](). These plugins require a "clean" AST where imports and basic expressions are already normalized.
4.  **Pass 4 (Refinement):** Final naming adjustments, such as `SetStateRenamer` [src/decompilers/decompilerList.ts:55-55](), which rely on the full context of the reconstructed component.

**Decompiler Pipeline Summary**
| Plugin | Pass | Target Artifact |
| :--- | :--- | :--- |
| `VoidZeroToUndefined` | 1 | Minification (`void 0`) |
| `RequireMapper` | 1 | Bundler (Module IDs) |
| `ImportsToEs6` | 2 | CommonJS Syntax |
| `BabelClassEvaluator` | 3 | Babel ES5 Transpilation |
| `JSXConverter` | 3 | React Transpilation |
| `SetStateRenamer` | 4 | Minified React Code |

Sources: [src/decompilers/decompilerList.ts:16-56]()

---

# Page: Code Cleaners & Longhanders

# Code Cleaners & Longhanders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompilers/cleaners/assignmentIfElseToTernary.ts](src/decompilers/cleaners/assignmentIfElseToTernary.ts)
- [src/decompilers/cleaners/cleanReturns.ts](src/decompilers/cleaners/cleanReturns.ts)
- [src/decompilers/cleaners/powCleaner.ts](src/decompilers/cleaners/powCleaner.ts)
- [src/decompilers/cleaners/uselessCommaOperatorCleaner.ts](src/decompilers/cleaners/uselessCommaOperatorCleaner.ts)
- [src/decompilers/longhanders/hangingIfElseWrapper.ts](src/decompilers/longhanders/hangingIfElseWrapper.ts)
- [src/decompilers/longhanders/longBooleans.ts](src/decompilers/longhanders/longBooleans.ts)
- [src/decompilers/longhanders/voidZeroToUndefined.ts](src/decompilers/longhanders/voidZeroToUndefined.ts)

</details>



The **Code Cleaners & Longhanders** are a category of Decompiler plugins responsible for reversing minifier optimizations and normalizing JavaScript syntax. Minifiers like Terser or UglifyJS often replace standard language constructs with shorter, equivalent patterns to save bytes (e.g., `void 0` instead of `undefined`). These plugins identify such patterns and expand them back into their "longhand" or "clean" forms to improve human readability of the decompiled output.

All plugins described in this section are assigned to **Pass 1** of the decompiler phase [src/decompilers/cleaners/cleanReturns.ts:24](), [src/decompilers/longhanders/hangingIfElseWrapper.ts:24]().

## Transformation Logic Overview

The following diagram maps the logical transformations performed by these plugins to their respective classes.

### Minification Reversal Mapping
```mermaid
graph TD
    subgraph "Minified Input"
        V0["void 0"]
        B0["!0 / !1"]
        MP["Math.pow(a, b)"]
        UC["(0, func)()"]
        CR["return a = b"]
        AE["return a && b || c"]
        HI["cond && expr"]
    end

    subgraph "Plugin Entities"
        VoidZeroToUndefined["VoidZeroToUndefined"]
        LongBooleans["LongBooleans"]
        PowCleaner["PowCleaner"]
        UselessCommaOperatorCleaner["UselessCommaOperatorCleaner"]
        CleanReturns["CleanReturns"]
        AssignmentIfElseToTernary["AssignmentIfElseToTernary"]
        HangingIfElseWrapper["HangingIfElseWrapper"]
    end

    subgraph "Normalized Output"
        UND["undefined"]
        BOOL["true / false"]
        EXP["a ** b"]
        FUNC["func()"]
        RET["a = b; return a;"]
        TERN["return a ? b : c"]
        IF["if (cond) expr"]
    end

    V0 --> VoidZeroToUndefined --> UND
    B0 --> LongBooleans --> BOOL
    MP --> PowCleaner --> EXP
    UC --> UselessCommaOperatorCleaner --> FUNC
    CR --> CleanReturns --> RET
    AE --> AssignmentIfElseToTernary --> TERN
    HI --> HangingIfElseWrapper --> IF
```
**Sources:** [src/decompilers/longhanders/voidZeroToUndefined.ts:23-34](), [src/decompilers/longhanders/longBooleans.ts:23-35](), [src/decompilers/cleaners/powCleaner.ts:23-37](), [src/decompilers/cleaners/uselessCommaOperatorCleaner.ts:23-34](), [src/decompilers/cleaners/cleanReturns.ts:23-36](), [src/decompilers/cleaners/assignmentIfElseToTernary.ts:23-36](), [src/decompilers/longhanders/hangingIfElseWrapper.ts:23-96]()

---

## Cleaner Plugins

These plugins focus on removing redundant operators or restructuring statements for clarity.

### CleanReturns
Minifiers often combine an assignment and a return statement into a single expression: `return a = 5`. `CleanReturns` splits this into an `AssignmentExpression` followed by a `ReturnStatement` returning the identifier [src/decompilers/cleaners/cleanReturns.ts:28-32]().

### PowCleaner
Converts legacy `Math.pow(a, b)` calls into the modern ES6 exponentiation operator `a ** b` [src/decompilers/cleaners/powCleaner.ts:33](). It specifically looks for `MemberExpression` nodes where the object is `Math` and the property is `pow` [src/decompilers/cleaners/powCleaner.ts:29-30]().

### UselessCommaOperatorCleaner
Removes the common minifier pattern `(0, function_name)(args)`. This pattern is typically used to ensure a function is called with a global `this` context rather than the parent object's context. The plugin detects `SequenceExpression` nodes of length 2 where the first element is a `NumericLiteral` and replaces the sequence with the second expression [src/decompilers/cleaners/uselessCommaOperatorCleaner.ts:28-31]().

### AssignmentIfElseToTernary
Minifiers often use logical short-circuiting to represent ternary operations: `return a && b || c`. This plugin converts these back into a `conditionalExpression` (`a ? b : c`) specifically when they are children of a `ReturnStatement` [src/decompilers/cleaners/assignmentIfElseToTernary.ts:28-32]().

**Sources:** [src/decompilers/cleaners/cleanReturns.ts:23-36](), [src/decompilers/cleaners/powCleaner.ts:23-37](), [src/decompilers/cleaners/uselessCommaOperatorCleaner.ts:23-34](), [src/decompilers/cleaners/assignmentIfElseToTernary.ts:23-36]()

---

## Longhander Plugins

These plugins expand shorthand expressions into their full statement equivalents.

### VoidZeroToUndefined & LongBooleans
*   **VoidZeroToUndefined**: Replaces `void 0` (and any `void` operator applied to `0`) with the `undefined` identifier [src/decompilers/longhanders/voidZeroToUndefined.ts:28-31]().
*   **LongBooleans**: Replaces `!0` with `true` and `!1` with `false` [src/decompilers/longhanders/longBooleans.ts:28-32]().

### HangingIfElseWrapper
This is the most complex longhander. It transforms "hanging" logical or conditional expressions into proper `if/else` statements.

| Input Pattern | Output Pattern | Implementation Method |
| :--- | :--- | :--- |
| `cond && expr` | `if (cond) { expr }` | `convertShorthandIf` [src/decompilers/longhanders/hangingIfElseWrapper.ts:51-54]() |
| `cond \|\| expr` | `if (!cond) { expr }` | `convertShorthandIf` [src/decompilers/longhanders/hangingIfElseWrapper.ts:51-54]() |
| `cond ? a : b` | `if (cond) { a } else { b }` | `convertShorthandIfElse` [src/decompilers/longhanders/hangingIfElseWrapper.ts:61-64]() |
| `return cond ? (a, b) : c` | `if (cond) { a; return b; } else { return c; }` | `convertToReturnBody` [src/decompilers/longhanders/hangingIfElseWrapper.ts:87-95]() |

#### Data Flow in HangingIfElseWrapper
The plugin identifies `ExpressionStatement` nodes inside blocks or switch cases [src/decompilers/longhanders/hangingIfElseWrapper.ts:30](). If the expression is a `LogicalExpression` or `ConditionalExpression`, it triggers a recursive conversion process.

```mermaid
graph TD
    "getVisitor()" -- "ExpressionStatement" --> "Check Parent"
    "Check Parent" -- "BlockStatement / SwitchCase" --> "Check Operator"
    "Check Operator" -- "&& / ||" --> "convertShorthandIf()"
    "Check Operator" -- "?" --> "convertShorthandIfElse()"
    
    "convertShorthandIfElse()" --> "parseConditionalToIfElse()"
    "parseConditionalToIfElse()" -- "Recursive" --> "parseConditionalToIfElse()"
    "parseConditionalToIfElse()" --> "convertToBody()"
    
    "convertToBody()" -- "SequenceExpression" --> "blockStatement()"
    "convertToBody()" -- "LogicalExpression" --> "parseConditionalIf()"
```

The `convertToBody` [src/decompilers/longhanders/hangingIfElseWrapper.ts:71]() and `convertToReturnBody` [src/decompilers/longhanders/hangingIfElseWrapper.ts:87]() functions handle the conversion of expressions (including `SequenceExpression` nodes) into valid `Statement` blocks, ensuring that the final expression in a sequence becomes the `ReturnStatement` if applicable [src/decompilers/longhanders/hangingIfElseWrapper.ts:89]().

**Sources:** [src/decompilers/longhanders/voidZeroToUndefined.ts:23-34](), [src/decompilers/longhanders/longBooleans.ts:23-35](), [src/decompilers/longhanders/hangingIfElseWrapper.ts:23-96]()

---

# Page: Evaluators & Mappers

# Evaluators & Mappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompilers/evaluators/arrayDestructureEvaluator.ts](src/decompilers/evaluators/arrayDestructureEvaluator.ts)
- [src/decompilers/evaluators/defaultInteropEvaluator.ts](src/decompilers/evaluators/defaultInteropEvaluator.ts)
- [src/decompilers/evaluators/spreadifier.ts](src/decompilers/evaluators/spreadifier.ts)
- [src/decompilers/mappers/requireMapper.ts](src/decompilers/mappers/requireMapper.ts)

</details>



Evaluators and Mappers are specialized decompiler plugins that handle complex structural transformations. They bridge the gap between minified/transpiled patterns and high-level ES6+ syntax by evaluating binding relationships and mapping abstract module identifiers to concrete file paths.

## DefaultInteropEvaluator

The `DefaultInteropEvaluator` is responsible for reversing Babel's interop helpers, such as `_interopRequireDefault` and `_interopRequireWildcard`. These helpers are typically used to ensure compatibility between CommonJS and ES Modules by wrapping required modules in an object with a `.default` property.

### Implementation Details
The plugin operates in **Pass 1** [src/decompilers/evaluators/defaultInteropEvaluator.ts:27-27](). It identifies variable declarations that are assigned the result of these Babel helpers by checking if the variable is associated with known dependency names [src/decompilers/evaluators/defaultInteropEvaluator.ts:33-33]().

When an interop variable is found:
1. It traverses all bindings of the interop variable [src/decompilers/evaluators/defaultInteropEvaluator.ts:35-35]().
2. It replaces calls to the interop function (e.g., `_interopRequireDefault(obj)`) with the underlying object or identifier [src/decompilers/evaluators/defaultInteropEvaluator.ts:39-43]().
3. It merges bindings if the result is assigned to a new variable [src/decompilers/evaluators/defaultInteropEvaluator.ts:43-43]().
4. Finally, it removes the original helper variable declaration [src/decompilers/evaluators/defaultInteropEvaluator.ts:47-47]().

**Sources:** [src/decompilers/evaluators/defaultInteropEvaluator.ts:16-52]()

---

## ArrayDestructureEvaluator

The `ArrayDestructureEvaluator` reverses Babel's transpilation of array destructuring, which often uses the `slicedToArray` helper.

### Logic Flow
This plugin runs in **Pass 2** [src/decompilers/evaluators/arrayDestructureEvaluator.ts:47-47](). It performs a two-step process: collection during traversal and reconstruction in the `afterPass` hook.

1. **Detection**: It checks if the current module depends on `@babel/runtime/helpers/slicedToArray` [src/decompilers/evaluators/arrayDestructureEvaluator.ts:57-58]().
2. **Collection**: During the `VariableDeclarator` visit, it tracks potential destructuring patterns and array access patterns (e.g., `var a = arr[0]`) [src/decompilers/evaluators/arrayDestructureEvaluator.ts:78-86]().
3. **Reconstruction**: In `afterPass()`, it correlates the `slicedToArray` calls with subsequent indexed variable assignments to rebuild the `t.arrayPattern` [src/decompilers/evaluators/arrayDestructureEvaluator.ts:113-124]().

### Data Structure: VariableDeclaratorData
The plugin uses a private interface to track the state of variables across the pass:

| Property | Description |
| :--- | :--- |
| `couldBeDestructure` | Boolean indicating if the init is a call to a slicing helper [src/decompilers/evaluators/arrayDestructureEvaluator.ts:35-35](). |
| `couldBeArrayAccess` | Boolean indicating if the init is a member expression with a numeric literal [src/decompilers/evaluators/arrayDestructureEvaluator.ts:38-38](). |
| `destructureBindingStart` | The start position of the binding for the slicing function [src/decompilers/evaluators/arrayDestructureEvaluator.ts:36-36](). |

**Sources:** [src/decompilers/evaluators/arrayDestructureEvaluator.ts:31-135]()

---

## Spreadifier

The `Spreadifier` plugin converts legacy `.apply()` calls and `arguments` object loops back into modern ES6 spread and rest elements.

### Key Transformations
- **Function Apply to Spread**: Converts `x.apply(x, [...].concat(y))` patterns into `x(...elements, ...y)` [src/decompilers/evaluators/spreadifier.ts:28-47]().
- **Arguments to Rest**: Detects `ForStatement` patterns that iterate over the `arguments` object to populate a local array. It replaces the loop with a `t.restElement` in the function parameters [src/decompilers/evaluators/spreadifier.ts:48-70]().

### Spreadifier Logic Flow
Title: Spreadifier Transformation Logic
```mermaid
graph TD
    "NodePath<CallExpression>" --> "isMemberExpression(callee)"
    "isMemberExpression(callee)" -- "property === 'apply'" --> "CheckArguments"
    "CheckArguments" -- "isConcatPattern" --> "ReplaceWithSpread"
    "ReplaceWithSpread" --> "callee.replaceWith(callee.node.object)"
    "ReplaceWithSpread" --> "path.node.arguments = [elements, ...spread]"
    
    "NodePath<ForStatement>" --> "CheckArgumentsUsage"
    "CheckArgumentsUsage" -- "References 'arguments' object" --> "ConvertToRest"
    "ConvertToRest" --> "func.pushContainer('params', restElement)"
    "ConvertToRest" --> "path.remove()"
```
**Sources:** [src/decompilers/evaluators/spreadifier.ts:16-73]()

---

## RequireMapper

The `RequireMapper` is a critical plugin that maps numeric module IDs used in `require()` calls to human-readable module names or file paths.

### Mapping Strategy
The plugin runs in **Pass 1** [src/decompilers/mappers/requireMapper.ts:25-25](). It uses the `getModuleDependency` helper from the base `Plugin` class to resolve the `Module` object associated with a `CallExpression` [src/decompilers/mappers/requireMapper.ts:32-32]().

The `generateModuleName` function determines the string literal for the `require` argument:
1. **NPM Modules**: Uses the actual package name (e.g., `react`) [src/decompilers/mappers/requireMapper.ts:61-63]().
2. **Static Assets**: Appends `.css` for modules tagged as static [src/decompilers/mappers/requireMapper.ts:64-66]().
3. **Local Modules**: Uses the generated `moduleName` with a relative `./` prefix [src/decompilers/mappers/requireMapper.ts:67-67]().

### Variable Renaming
In addition to updating the `require()` call, the plugin renames the local variable assigned the result of the require to match the module's identified name or a generic `module${id}` pattern [src/decompilers/mappers/requireMapper.ts:55-55]().

### RequireMapper Entity Mapping
Title: RequireMapper Entity Space Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Dependency Resolution"
        "Path Normalization"
        "Variable Refactoring"
    end

    subgraph "Code Entity Space"
        "RequireMapper" --> "getModuleDependency()"
        "RequireMapper" --> "generateModuleName()"
        "generateModuleName()" --> "Module.isNpmModule"
        "generateModuleName()" --> "Module.moduleName"
        "RequireMapper" --> "path.scope.rename()"
    end

    "Dependency Resolution" -.-> "getModuleDependency()"
    "Path Normalization" -.-> "generateModuleName()"
    "Variable Refactoring" -.-> "path.scope.rename()"
```
**Sources:** [src/decompilers/mappers/requireMapper.ts:24-69]()

---

# Page: Babel-Specific Decompilers

# Babel-Specific Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompilers/babel/class/babelClassEvaluator.ts](src/decompilers/babel/class/babelClassEvaluator.ts)
- [src/decompilers/babel/cleaners/toConsumableArrayCleaner.ts](src/decompilers/babel/cleaners/toConsumableArrayCleaner.ts)

</details>



The Babel-specific decompiler plugins target common artifacts produced by the Babel compiler when transpiling modern JavaScript (ES6+) into ES5 compatibility code. These plugins focus on reconstructing high-level syntax—such as classes and spread operators—from the verbose helper functions and structural patterns injected by Babel.

## BabelClassEvaluator

The `BabelClassEvaluator` is responsible for identifying transpiled ES5 class patterns and reconstructing them into standard ES6 `class` syntax [src/decompilers/babel/class/babelClassEvaluator.ts:24-25](). It primarily targets code that utilizes the `@babel/runtime/helpers/createClass` helper.

### Implementation Details

The evaluator operates in `pass 3` of the decompiler pipeline [src/decompilers/babel/class/babelClassEvaluator.ts:25](). It functions by identifying the local identifier bound to the `createClass` helper and then tracking its usage across the module [src/decompilers/babel/class/babelClassEvaluator.ts:33-57]().

#### Data Collection Phase
During the AST traversal, the plugin populates two primary maps:
1.  **`callExpressions`**: Stores calls to the class creation helper [src/decompilers/babel/class/babelClassEvaluator.ts:28]().
2.  **`assignmentExpressions`**: Tracks assignments to prototype members or static properties [src/decompilers/babel/class/babelClassEvaluator.ts:29]().

#### Reconstruction Logic
In the `afterPass` hook, the plugin performs the following steps:
1.  **Inheritance Detection**: It searches for "Super expression" error strings within function wrappers to identify the base class (extends) [src/decompilers/babel/class/babelClassEvaluator.ts:73-89]().
2.  **Constructor Extraction**: Uses `createConstructor` to find the function declaration representing the class constructor and converts it to a `t.classMethod` [src/decompilers/babel/class/babelClassEvaluator.ts:112-122]().
3.  **Static Member Extraction**: Uses `createStatic` to identify assignments to the class identifier itself and converts them into static methods [src/decompilers/babel/class/babelClassEvaluator.ts:124-139]().
4.  **Instance Method Extraction**: Uses `createMethods` to parse the array of method descriptors passed as the second argument to the `createClass` helper [src/decompilers/babel/class/babelClassEvaluator.ts:141-154]().

### BabelClassEvaluator Structure
The following diagram illustrates how the `BabelClassEvaluator` maps Babel's transpiled structures back to ES6 Class entities.

| Transpiled Entity | Decompiler Target | Source Code Entity |
| :--- | :--- | :--- |
| `_createClass(Constructor, [...])` | `createMethods()` | `class { ... }` |
| `function Constructor() { ... }` | `createConstructor()` | `constructor() { ... }` |
| `Constructor.staticProp = ...` | `createStatic()` | `static staticProp() { ... }` |

**BabelClassEvaluator Data Flow**
```mermaid
graph TD
    subgraph "AST Traversal (getVisitor)"
        V1["VariableDeclarator/Import"] -- "Identify" --> C1["classCreateName"]
        V2["CallExpression"] -- "Store" --> C2["callExpressions (ArrayMap)"]
        V3["AssignmentExpression"] -- "Store" --> C3["assignmentExpressions (ArrayMap)"]
    end

    subgraph "Reconstruction (afterPass)"
        C2 --> P1["Identify className & extendsId"]
        P1 --> P2["createConstructor()"]
        P1 --> P3["createStatic()"]
        P1 --> P4["createMethods()"]
        P2 & P3 & P4 --> P5["t.classDeclaration"]
        P5 --> P6["Replace ES5 Pattern"]
    end
```
**Sources:** [src/decompilers/babel/class/babelClassEvaluator.ts:24-155]()

---

## ToConsumableArrayCleaner

The `ToConsumableArrayCleaner` reverses the effects of the Babel `_toConsumableArray` helper, which is typically used to implement the spread operator (`[...]`) in environments that do not support it natively [src/decompilers/babel/cleaners/toConsumableArrayCleaner.ts:29-31]().

### Implementation Details

The cleaner runs in `pass 3` [src/decompilers/babel/cleaners/toConsumableArrayCleaner.ts:32](). It only activates if the module explicitly depends on `@babel/runtime/helpers/toConsumableArray` [src/decompilers/babel/cleaners/toConsumableArrayCleaner.ts:42-43]().

#### Identification
The plugin identifies the local variable that holds the imported helper by checking `VariableDeclarator` nodes where the initialization is a call to the specific Babel dependency [src/decompilers/babel/cleaners/toConsumableArrayCleaner.ts:58-68](). It tracks the `moduleBindingLocation` to ensure it only cleans calls associated with that specific import [src/decompilers/babel/cleaners/toConsumableArrayCleaner.ts:36]().

#### Transformation
In the `afterPass` phase, the plugin iterates through all recorded `CallExpression` nodes:
1.  **Variable Aliasing**: If the result of the helper is immediately assigned to a variable, it renames the variable to match the source argument and removes the redundant assignment [src/decompilers/babel/cleaners/toConsumableArrayCleaner.ts:79-83]().
2.  **Expression Replacement**: In other cases, it replaces the call `_toConsumableArray(x)` with the original expression `x` [src/decompilers/babel/cleaners/toConsumableArrayCleaner.ts:85-86]().

### ToConsumableArrayCleaner Mapping
This diagram shows the relationship between the Babel helper and the cleaned AST output.

**Spread Reconstruction Flow**
```mermaid
graph LR
    subgraph "Babel ES5 Artifact"
        A["_toConsumableArray(myArray)"]
    end

    subgraph "ToConsumableArrayCleaner Logic"
        B["getBindingIdentifier()"]
        C["moduleBindingLocation check"]
        D["exp.replaceWith(args[0])"]
    end

    subgraph "Decompiled Output"
        E["myArray"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```

**Sources:** [src/decompilers/babel/cleaners/toConsumableArrayCleaner.ts:31-90]()

## Summary of Babel Plugins

| Plugin | Pass | Target Helper | Outcome |
| :--- | :--- | :--- | :--- |
| `BabelClassEvaluator` | 3 | `createClass` | Reconstructs `class` declarations with methods and inheritance. |
| `ToConsumableArrayCleaner` | 3 | `toConsumableArray` | Removes helper calls and restores original array expressions. |

**Sources:** [src/decompilers/babel/class/babelClassEvaluator.ts:25](), [src/decompilers/babel/cleaners/toConsumableArrayCleaner.ts:32]()

---

# Page: ES6 Module Conversion

# ES6 Module Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompilers/es6/exportsToEs6.ts](src/decompilers/es6/exportsToEs6.ts)
- [src/decompilers/es6/importsToEs6.ts](src/decompilers/es6/importsToEs6.ts)

</details>



The **ES6 Module Conversion** phase is a specialized decompiler stage that transforms CommonJS-style module patterns (`require`, `module.exports`, `exports`) into ES6 `import` and `export` syntax. This phase is only active when the `--es6` flag is provided via the CLI [src/decompilers/es6/importsToEs6.ts:27]().

It relies heavily on module metadata (tags) generated during earlier passes—specifically the `__esModule` tag, which identifies modules transpiled from ES6, and the `defaultExportOnly` tag, which indicates a simplified export structure.

## Overview of the Conversion Pipeline

The conversion is split into two primary plugins, both executing in **Pass 2** of the decompiler phase [src/decompilers/es6/exportsToEs6.ts:24](), [src/decompilers/es6/importsToEs6.ts:24]().

### Conversion Logic Flow

The following diagram illustrates how the system determines whether to convert a `require` call into a standard default import or a destructured named import.

**Import Transformation Logic**
```mermaid
graph TD
    A["CallExpression (require)"] --> B{"--es6 flag active?"}
    B -- "No" --> End["Keep as require()"]
    B -- "Yes" --> C{"Target Module Tags"}
    
    C -- "defaultExportOnly OR NOT __esModule" --> D["Default Import Path"]
    C -- "__esModule AND NOT defaultExportOnly" --> E["Named Import Path"]
    
    D --> F["Replace require with 'import ID from path'"]
    D --> G["bindingTraverse: Replace ID.default with ID"]
    
    E --> H["bindingTraverse: Collect property access (ID.prop)"]
    H --> I["Generate 'import { prop } from path'"]
    I --> J["Replace ID.prop with prop"]
    
    F --> K["Remove original VariableDeclarator"]
    J --> K
```
Sources: [src/decompilers/es6/importsToEs6.ts:27-77]()

## ImportsToEs6

The `ImportsToEs6` class handles the conversion of `require()` calls into `import` declarations. It uses `bindingTraverse` to analyze how the imported object is used throughout the module scope to determine which specifiers are needed [src/decompilers/es6/importsToEs6.ts:57-64]().

### Implementation Details
- **Dependency Resolution**: It identifies the target module via `getModuleDependency(path)` to check for specific tags [src/decompilers/es6/importsToEs6.ts:32-33]().
- **Default Interop**: If the target module lacks the `__esModule` tag or is tagged `defaultExportOnly`, the plugin assumes a default export. It then traverses all usages of the imported variable and simplifies `importedVar.default` to just `importedVar` [src/decompilers/es6/importsToEs6.ts:40-47]().
- **Named Exports**: If the target is an ES module, the plugin identifies all `MemberExpression` accesses on the imported identifier (e.g., `lib.foo`, `lib.bar`). It replaces these with direct identifiers and constructs a named `import { foo, bar }` declaration [src/decompilers/es6/importsToEs6.ts:58-76]().

Sources: [src/decompilers/es6/importsToEs6.ts:23-81]()

## ExportsToEs6

The `ExportsToEs6` class converts assignments to the `exports` object into ES6 `export` statements. It specifically targets modules tagged with `__esModule` [src/decompilers/es6/exportsToEs6.ts:27]().

### Key Transformation Patterns

| Original CommonJS Pattern | ES6 Output Pattern | Logic Condition |
| :--- | :--- | :--- |
| `exports.default = ...` | `export default ...` | Property name is `default` [src/decompilers/es6/exportsToEs6.ts:32]() |
| `exports.name = function() {}` | `export function name() {}` | Right side is `FunctionExpression` [src/decompilers/es6/exportsToEs6.ts:58-60]() |
| `exports.name = { ... }` | `export const name = { ... }` | Right side is `ObjectExpression` [src/decompilers/es6/exportsToEs6.ts:55-57]() |

### Implementation Details
- **Assignment Detection**: The plugin looks for `AssignmentExpression` where the left-hand side is a `MemberExpression` targeting the `exports` identifier [src/decompilers/es6/exportsToEs6.ts:29-31]().
- **Scope Renaming**: If a function is being exported and is already assigned to a local variable, the plugin renames the local variable to match the export name using `path.scope.rename()` to ensure consistency [src/decompilers/es6/exportsToEs6.ts:38-39]().
- **Statement Replacement**: The original `ExpressionStatement` containing the assignment is replaced entirely by the new `ExportNamedDeclaration` or `ExportDefaultDeclaration` [src/decompilers/es6/exportsToEs6.ts:36-37]().

**Entity Mapping: ExportsToEs6 Classes and Methods**
```mermaid
classDiagram
    class ExportsToEs6 {
        +pass: number = 2
        +getVisitor() Visitor
        -generateEs6Export(node, isDefault) ExportDeclaration
    }
    class Plugin {
        <<abstract>>
        #module: Module
        #cmdArgs: CommandArgs
    }
    ExportsToEs6 --|> Plugin
    ExportsToEs6 ..> "t.exportDefaultDeclaration" : Creates
    ExportsToEs6 ..> "t.exportNamedDeclaration" : Creates
```
Sources: [src/decompilers/es6/exportsToEs6.ts:23-66]()

## Binding Traversal and Scope Management

Both plugins rely on Babel's scope tracking to ensure transformations do not break code references.

1.  **`bindingTraverse`**: Used in `ImportsToEs6` to find all references to an imported module's identifier. This allows the decompiler to "pull" property accesses into the import header [src/decompilers/es6/importsToEs6.ts:57-64]().
2.  **`registerBinding`**: After inserting a new `importDeclaration`, the plugin registers the new binding in the scope to maintain AST integrity for subsequent passes [src/decompilers/es6/importsToEs6.ts:49]().
3.  **Variable Removal**: Once a `require` call is converted to an `import`, the original `VariableDeclarator` is removed to prevent duplicate definitions [src/decompilers/es6/importsToEs6.ts:50, 77]().

Sources: [src/decompilers/es6/importsToEs6.ts:40-78]()

---

# Page: React-Specific Decompilers

# React-Specific Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompilers/react/jsxConverter.ts](src/decompilers/react/jsxConverter.ts)
- [src/decompilers/react/setStateRenamer.ts](src/decompilers/react/setStateRenamer.ts)

</details>



The React-Specific Decompilers are specialized plugins within the decompiler phase designed to reconstruct React-specific syntax and patterns from transpiled code. These plugins handle the conversion of `React.createElement` calls back into JSX and restore standard naming conventions for React Hook state setters.

## JSXConverter

The `JSXConverter` plugin is responsible for identifying `React.createElement` calls and transforming them into `JSXElement` nodes. This transformation is critical for readability, as it reverts the effects of the Babel React transform.

### Implementation Details
`JSXConverter` runs during **Pass 3** of the decompiler phase [src/decompilers/react/jsxConverter.ts:50-50](). It targets `CallExpression` nodes where the callee is a member expression matching `React.createElement` [src/decompilers/react/jsxConverter.ts:55-57]().

Key features of the conversion process:
*   **Tagging**: When a match is found, the plugin adds the `'jsx'` tag to the current module [src/decompilers/react/jsxConverter.ts:60-60](). This tag is used by the system to assign the `.jsx` file extension during output.
*   **Recursive Parsing**: The `parseJsx` method recursively processes arguments to handle nested components and children [src/decompilers/react/jsxConverter.ts:65-110]().
*   **Attribute Mapping**: It converts `ObjectExpression` properties into `JSXAttribute` nodes, handling string literals, boolean shorthand (e.g., `disabled` instead of `disabled={true}`), and standard expression containers [src/decompilers/react/jsxConverter.ts:82-97]().
*   **Component Naming**: It supports both simple identifiers (e.g., `<View>`) and member expressions (e.g., `<Text.Props>`) as component types [src/decompilers/react/jsxConverter.ts:72-80]().

### JSX Conversion Data Flow

Title: JSX Transformation Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["React.createElement Call"]
        B["JSX Tagging"]
        C["JSX Syntax"]
    end

    subgraph "Code Entity Space"
        D["CallExpression"]
        E["this.module.tags.push('jsx')"]
        F["parseJsx()"]
        G["JSXElement"]
    end

    A --- D
    B --- E
    C --- G

    D -->|Match React.createElement| E
    D -->|Input to| F
    F -->|Recursive AST Mapping| G
```
Sources: [src/decompilers/react/jsxConverter.ts:49-111]()

## SetStateRenamer

The `SetStateRenamer` plugin restores the conventional naming pattern for state setters in React Hooks (e.g., `[count, setCount]`). In minified or transpiled code, the second element of a `useState` destructuring array often loses its descriptive name.

### Implementation Details
`SetStateRenamer` runs during **Pass 4** [src/decompilers/react/setStateRenamer.ts:30-30](). It is specifically ordered to run after the `ArrayDestructureEvaluator` has finished reconstructing array patterns from property assignments.

The plugin performs the following steps:
1.  **Pattern Matching**: It looks for `VariableDeclaration` nodes where the initializer is `React.useState` and the identifier is an `ArrayPattern` with exactly two elements [src/decompilers/react/setStateRenamer.ts:34-42]().
2.  **Naming Logic**: It takes the name of the first element (the state variable) and generates a new name for the second element (the setter) by prepending "set" and capitalizing the first letter of the state variable [src/decompilers/react/setStateRenamer.ts:44-44]().
3.  **Scope Rebinding**: It calls `scope.crawl()` to ensure the AST scope is up-to-date and then uses `scope.rename()` to globally update all references to the setter function within that scope [src/decompilers/react/setStateRenamer.ts:43-44]().

### State Setter Renaming Process

Title: SetStateRenamer Workflow
```mermaid
graph LR
    subgraph "Natural Language Space"
        StateVar["State Variable (e.g., 'data')"]
        SetterVar["Setter Variable (e.g., '_ref')"]
        Result["Renamed Setter (e.g., 'setData')"]
    end

    subgraph "Code Entity Space"
        ID0["varNode.id.elements[0]"]
        ID1["varNode.id.elements[1]"]
        Rename["scope.rename()"]
    end

    ID0 --- StateVar
    ID1 --- SetterVar
    Rename --- Result

    ID0 -->|Read Name| Rename
    ID1 -->|Target for Rename| Rename
    Rename -->|Apply Pattern| Result
```
Sources: [src/decompilers/react/setStateRenamer.ts:28-49]()

## React Plugin Summary

| Plugin | Pass | Primary Action | Metadata Impact |
| :--- | :--- | :--- | :--- |
| `JSXConverter` | 3 | Replaces `React.createElement(...)` with `<Component />` | Adds `jsx` tag to module |
| `SetStateRenamer` | 4 | Renames `useState` setters to `set[Variable]` | Updates scope bindings |

Sources: [src/decompilers/react/jsxConverter.ts:49-63](), [src/decompilers/react/setStateRenamer.ts:28-49]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/util/arrayMap.ts](src/util/arrayMap.ts)
- [src/util/bindingArrayMap.ts](src/util/bindingArrayMap.ts)
- [src/util/performanceTracker.ts](src/util/performanceTracker.ts)
- [src/util/progressBar.ts](src/util/progressBar.ts)

</details>



The `react-native-decompiler` codebase utilizes several shared utility classes to manage complex data structures and provide cross-cutting concerns like performance monitoring and CLI feedback. These utilities are designed to support the specific needs of AST traversal and high-volume module processing.

### System Utility Overview

The following diagram illustrates how these utility classes are integrated into the system's execution flow.

**Utility Integration Map**
```mermaid
graph TD
    subgraph "Execution & Monitoring"
        [Router] --> [PerformanceTracker]
        [Router] --> [ProgressBar]
        [PerformanceTracker] -- "measures" --> [PluginPasses]
    end

    subgraph "Data Structures"
        [BindingArrayMap] -- "uses" --> [ArrayMap]
        [DecompilerPlugins] -- "store bindings" --> [BindingArrayMap]
        [ModuleParsers] -- "collect values" --> [ArrayMap]
    end

    style [PerformanceTracker] stroke-dasharray: 5 5
    style [ProgressBar] stroke-dasharray: 5 5
```
Sources: [src/util/performanceTracker.ts:19-21](), [src/util/progressBar.ts:18-21](), [src/util/bindingArrayMap.ts:22-24]()

---

### Collection Utilities
The project implements specialized Map structures to handle cases where a single key must map to multiple values, a common requirement when tracking variable bindings or module dependencies.

*   **`ArrayMap<K, V>`**: A wrapper around the native `Map` that automatically initializes an empty array for new keys. It provides a `push(key, value)` method to simplify multi-value collection [src/util/arrayMap.ts:19-48]().
*   **`BindingArrayMap<V>`**: A more complex implementation designed specifically for Babel `Binding` objects. It uses a two-tier indexing system (based on identifier names and internal binding references) to disambiguate different scopes that might share the same variable name [src/util/bindingArrayMap.ts:22-60]().

For details on API usage and internal indexing, see **[Collection Utilities](#7.1)**.

Sources: [src/util/arrayMap.ts:19-31](), [src/util/bindingArrayMap.ts:22-42]()

---

### Performance & Progress Utilities
To handle large-scale decompilation of production bundles, the tool includes mechanisms for measuring execution time and providing visual feedback to the user.

*   **`PerformanceTracker`**: A base class that provides high-resolution timing via `perf_hooks`. It supports starting, pausing, unpausing, and stopping timers using unique tags [src/util/performanceTracker.ts:19-61](). It is globally controlled via a static `enabled` flag, typically toggled by the `-p` CLI argument [src/util/performanceTracker.ts:21-29]().
*   **`ProgressBar`**: A singleton wrapper for `cli-progress` that manages the visual status bar during long-running operations like the `Router`'s module traversal [src/util/progressBar.ts:18-28]().

For details on how these metrics integrate with the Router's `traverseTimeTaken` and `recrawlTimeTaken`, see **[Performance & Progress Utilities](#7.2)**.

Sources: [src/util/performanceTracker.ts:19-67](), [src/util/progressBar.ts:18-62]()

---

### Class Hierarchy and Code Entities

The following diagram maps the natural language concepts of "Tracking" and "Mapping" to the specific classes and methods found in the `src/util/` directory.

**Utility Entity Mapping**
```mermaid
classDiagram
    class PerformanceTracker {
        <<Utility>>
        -static enabled: boolean
        -tag: string
        #startTimer(tag)
        #pauseTimer(tag)
        #stopTimer(tag)
    }

    class ProgressBar {
        <<Singleton>>
        -static instance: ProgressBar
        +start(startValue, total)
        +increment(amount)
        +stop()
    }

    class ArrayMap {
        <<DataStructure>>
        -map: Map
        +push(key, value)
        +get(key)
        +forEachElement(key, fn)
    }

    class BindingArrayMap {
        <<DataStructure>>
        -map: ArrayMap
        -innerBindingMap: ArrayMap
        +push(key, value)
        -findBindingIndex(binding)
    }

    BindingArrayMap ..> ArrayMap : uses
```
Sources: [src/util/performanceTracker.ts:19-67](), [src/util/progressBar.ts:18-62](), [src/util/arrayMap.ts:19-89](), [src/util/bindingArrayMap.ts:22-90]()

---

# Page: Collection Utilities

# Collection Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/util/arrayMap.ts](src/util/arrayMap.ts)
- [src/util/bindingArrayMap.ts](src/util/bindingArrayMap.ts)

</details>



The `react-native-decompiler` utilizes specialized collection classes to manage multi-value mappings, particularly when dealing with Babel AST `Binding` objects. These utilities extend or wrap the standard JavaScript `Map` to provide a "push-based" API, simplifying the management of arrays associated with specific keys.

## ArrayMap

`ArrayMap<K, V>` is a generic utility class that implements the `Map<K, V[]>` interface. It is designed to handle keys that map to multiple values by automatically initializing an empty array if a key is accessed but does not yet exist.

### Core Implementation
The class wraps a standard `Map<K, V[]>` [src/util/arrayMap.ts:20-20](). Its primary differentiator is the `get` method, which ensures that a valid array is always returned, eliminating the need for null-checks in calling code [src/util/arrayMap.ts:26-31]().

### Key Methods
| Method | Description |
| :--- | :--- |
| `push(key: K, value: V)` | Appends a value to the array associated with the key. [src/util/arrayMap.ts:46-48]() |
| `get(key: K)` | Returns the array for the key; creates it if missing. [src/util/arrayMap.ts:26-31]() |
| `has(key: K)` | Returns `true` only if the key exists **and** the associated array is not empty. [src/util/arrayMap.ts:37-39]() |
| `forEachElement(key, fn)` | A convenience wrapper to iterate over the values within a specific key's array. [src/util/arrayMap.ts:55-57]() |

**Sources:**
- [src/util/arrayMap.ts:19-89]()

---

## BindingArrayMap

`BindingArrayMap<V>` is a specialized collection designed to store values indexed by Babel `Binding` objects. Because `Binding` objects can be complex, this class uses a two-tier disambiguation strategy based on the identifier name and the object reference.

### Two-Tier Disambiguation Logic
Standard `Map` usage with `Binding` objects can sometimes be unreliable if the underlying AST references change. `BindingArrayMap` manages this by:
1.  Using an `ArrayMap<string, Binding>` to group bindings by their identifier name (`key.identifier.name`).
2.  Maintaining a parallel `ArrayMap<string, V[]>` to store the actual values.
3.  Resolving the specific index of a `Binding` within the name-group to retrieve the correct value array.

### Data Flow: Push and Retrieval
The following diagram illustrates how a value is associated with a `Binding` through the internal indexing system.

**Binding Resolution Flow**
```mermaid
graph TD
    "Input_Binding"["Input Binding"] --> "GetName"["Extract identifier.name"]
    "GetName" --> "Search_InnerMap"["Search innerBindingMap by Name"]
    "Search_InnerMap" --> "FindIndex"["findIndex (Reference Equality)"]
    
    subgraph "Storage Logic"
    "FindIndex" -- "Found (Index N)" --> "Access_ValueMap"["Access map[Name][N]"]
    "FindIndex" -- "Not Found" --> "Push_New"["Push Binding to innerBindingMap"]
    "Push_New" --> "Init_Array"["Initialize Empty Array in map[Name]"]
    "Init_Array" --> "Access_ValueMap"
    end
    
    "Access_ValueMap" --> "Push_Value"["Push Value to Array"]
```

### Key Functions
*   **`findBindingIndex(binding)`**: Searches the `innerBindingMap` for the specific `Binding` reference using `findIndex` [src/util/bindingArrayMap.ts:48-50]().
*   **`push(key, value)`**: Uses `findOrPushBindingIndex` to locate or create the slot for the binding, then appends the value [src/util/bindingArrayMap.ts:39-42]().
*   **`get(key)`**: Returns the array associated with the binding, or an empty array if the binding is unknown [src/util/bindingArrayMap.ts:34-37]().
*   **`size`**: Calculated dynamically by summing the lengths of all binding arrays stored in `innerBindingMap` [src/util/bindingArrayMap.ts:26-32]().

### Map Interface Implementation Status
While `BindingArrayMap` implements `Map<Binding, V[]>`, several standard Map methods are explicitly left unimplemented and will throw an Error if called:
*   `clear()`, `delete()`, `has()`, `set()` [src/util/bindingArrayMap.ts:62-76]()
*   Iterators: `[Symbol.iterator]()`, `entries()`, `keys()`, `values()` [src/util/bindingArrayMap.ts:77-88]()

**Sources:**
- [src/util/bindingArrayMap.ts:22-90]()
- [src/util/arrayMap.ts:19-89]()

---

## Technical Mapping

The following diagram maps the high-level logic of collection management to the specific class members in the codebase.

**Collection Logic to Code Entity Map**
```mermaid
classDiagram
    class ArrayMap {
        -map: Map~K, V[]~
        +get(key: K) V[]
        +push(key: K, value: V)
        +forEachElement(key, fn)
    }
    class BindingArrayMap {
        -map: ArrayMap~string, V[]~
        -innerBindingMap: ArrayMap~string, Binding~
        +push(key: Binding, value: V)
        +get(key: Binding) V[]
        -findBindingIndex(binding) number
    }

    BindingArrayMap ..> ArrayMap : Uses for internal storage
    ArrayMap ..> "JavaScript Map" : Wraps
```

**Sources:**
- [src/util/arrayMap.ts:19-20]()
- [src/util/bindingArrayMap.ts:22-24]()

---

# Page: Performance & Progress Utilities

# Performance & Progress Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/util/performanceTracker.ts](src/util/performanceTracker.ts)
- [src/util/progressBar.ts](src/util/progressBar.ts)

</details>



The `react-native-decompiler` provides specialized utilities to track execution timing and visualize progress during the multi-pass decompilation process. These utilities are primarily controlled by CLI flags (such as `-p` for performance tracking) and are integrated into the `Router` to monitor the overhead of AST traversals and scope recrawls.

## PerformanceTracker

The `PerformanceTracker` class is a base utility that leverages the Node.js `perf_hooks` API to provide high-resolution timing [src/util/performanceTracker.ts:17](). It is designed to be extended by other classes (like `Router`) or used directly to measure specific execution blocks.

### State Management and Global Toggle
The tracker uses a static `enabled` flag to determine if timing logic should execute [src/util/performanceTracker.ts:21](). If this flag is false, all timer methods return immediately to minimize overhead [src/util/performanceTracker.ts:34,53]().

- **`enable()`**: Globally activates performance tracking [src/util/performanceTracker.ts:27-29]().
- **`isEnabled()`**: Checks the current status of the tracker [src/util/performanceTracker.ts:23-25]().

### Timer Operations
The class maintains a static map `performanceTimes` to store start timestamps associated with specific tags [src/util/performanceTracker.ts:20]().

| Method | Description |
| :--- | :--- |
| `startTimer(tag)` | Records the current `performance.now()` for the given tag [src/util/performanceTracker.ts:33-36](). |
| `pauseTimer(tag)` | Effectively stops the timer and stores the elapsed duration in the tag slot instead of a timestamp [src/util/performanceTracker.ts:38-42](). |
| `unpauseTimer(tag)` | Restores the timer by subtracting the previously stored duration from the current time [src/util/performanceTracker.ts:44-50](). |
| `stopTimer(tag)` | Calculates total elapsed time, clears the tag slot, and returns the value in milliseconds [src/util/performanceTracker.ts:52-61](). |
| `stopAndPrintTime(tag)` | Calls `stopTimer` and logs the result to `console.log` [src/util/performanceTracker.ts:63-66](). |

### Performance Tracking Flow
The following diagram illustrates how the `PerformanceTracker` manages time intervals using its internal `performanceTimes` registry.

**Timer Lifecycle and State Flow**
```mermaid
graph TD
    subgraph "PerformanceTracker Entity"
        PT_Map["performanceTimes (Record<string, number>)"]
        PT_Enabled["enabled (boolean)"]
    end

    Start["startTimer(tag)"] -->|Set timestamp| PT_Map
    PT_Map --> Pause["pauseTimer(tag)"]
    Pause -->|Calculate & Store Delta| PT_Map
    PT_Map --> Unpause["unpauseTimer(tag)"]
    Unpause -->|Resume with Offset| PT_Map
    PT_Map --> Stop["stopTimer(tag)"]
    Stop -->|Return ms & Clear| Result["Total Time (ms)"]

    style PT_Map stroke-dasharray: 5 5
```
Sources: [src/util/performanceTracker.ts:19-67]()

## ProgressBar

The `ProgressBar` is a singleton wrapper around the `cli-progress` library [src/util/progressBar.ts:16,18](). It provides a unified way to show the user the status of the decompilation pipeline, particularly during long-running plugin passes.

### Singleton Implementation
Access to the progress bar is managed via `getInstance()`, ensuring only one progress bar instance exists across the application [src/util/progressBar.ts:23-28]().

### Key Methods
- **`start(startValue, total)`**: Initializes the bar with a specific range. It uses the `shades_classic` preset [src/util/progressBar.ts:20,41-44]().
- **`increment(amount)`**: Advances the progress. Defaults to an increment of 1 [src/util/progressBar.ts:50-53]().
- **`stop()`**: Finalizes the progress bar display [src/util/progressBar.ts:58-61]().
- **`disable()`**: A static method to suppress all progress bar output, used when the environment does not support TTY or when specific flags are set [src/util/progressBar.ts:30-32]().

Sources: [src/util/progressBar.ts:18-62]()

## Integration with Router Metrics

The `Router` class (the engine that executes plugins) extends `PerformanceTracker` to collect metrics on the internal costs of AST manipulation. Two primary metrics are tracked and exposed:

1.  **`traverseTimeTaken`**: The cumulative time spent inside Babel's `traverse()` calls.
2.  **`recrawlTimeTaken`**: The cumulative time spent in `scope.crawl()` operations, which are necessary to refresh the AST binding information after significant mutations.

### Relationship Diagram: CLI to Utilities
This diagram shows how CLI flags trigger the activation of these utilities and how they are consumed by the `Router`.

**CLI Integration and Utility Usage**
```mermaid
graph LR
    CLI_Args["CLI Arguments (-p flag)"] -- "PerformanceTracker.enable()" --> PT["PerformanceTracker Class"]
    CLI_Args -- "ProgressBar.disable() (if applicable)" --> PB["ProgressBar Singleton"]

    subgraph "Router Engine"
        R_Exec["Router.execute()"]
        R_Metric1["traverseTimeTaken"]
        R_Metric2["recrawlTimeTaken"]
    end

    PT -- "Inherited by" --> R_Exec
    R_Exec -- "startTimer / stopTimer" --> R_Metric1
    R_Exec -- "startTimer / stopTimer" --> R_Metric2
    
    R_Exec -- "increment()" --> PB
```
Sources: [src/util/performanceTracker.ts:19-30](), [src/util/progressBar.ts:18-32]()

---

# Page: Type Patches & TypeScript Configuration

# Type Patches & TypeScript Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patches/@babel+types+7.12.11.patch](patches/@babel+types+7.12.11.patch)
- [patches/@types+babel__traverse+7.11.0.patch](patches/@types+babel__traverse+7.11.0.patch)
- [patches/@types+command-line-args+5.0.0.patch](patches/@types+command-line-args+5.0.0.patch)
- [patches/@types+fs-extra+9.0.6.patch](patches/@types+fs-extra+9.0.6.patch)
- [tsconfig.json](tsconfig.json)

</details>



The `react-native-decompiler` project utilizes TypeScript for static type safety and a robust development experience. Because the decompilation process involves heavy AST (Abstract Syntax Tree) manipulation and complex file system operations, the standard type definitions provided by `@types` packages are sometimes insufficient or overly restrictive.

This page outlines the project's TypeScript configuration and the use of `patch-package` to augment external type definitions for Babel, `fs-extra`, and `command-line-args`.

## TypeScript Configuration

The project is configured to compile into CommonJS modules targeting `ES2018`. The configuration enforces strict type checking and ensures that the output is optimized for a Node.js environment.

| Option | Value | Purpose |
| :--- | :--- | :--- |
| `module` | `commonjs` | Ensures compatibility with Node.js runtime [tsconfig.json:4-4](). |
| `target` | `ES2018` | Provides a balance of modern JS features and compatibility [tsconfig.json:5-5](). |
| `strict` | `true` | Enables all strict type-checking options [tsconfig.json:7-7](). |
| `outDir` | `out` | Redirects compiled `.js` files to the `out` directory [tsconfig.json:17-17](). |
| `incremental` | `true` | Speeds up subsequent builds by reusing information from previous compilations [tsconfig.json:16-16](). |

Sources: [tsconfig.json:1-29]()

## Type Augmentation via patch-package

The project uses `patch-package` to modify files within `node_modules`. This is primarily used to fix missing methods or add generics to third-party type definitions, allowing for safer code without resorting to `any` casts.

### Generic Type Improvements
Several patches introduce generics to allow for better type inference when handling dynamic data:

*   **`fs-extra`**: Augmented `readJson`, `writeJson`, and their synchronous counterparts to support generics. This allows the compiler to know the structure of JSON data read from the cache or configuration files [patches/@types+fs-extra+9.0.6.patch:64-98]().
*   **`command-line-args`**: The `commandLineArgs` function and `CommandLineOptions` interface were patched to accept a generic type parameter `T`. This ensures that CLI flags accessed in the code are type-safe [patches/@types+command-line-args+5.0.0.patch:9-21]().

### Babel API Augmentation
The most critical patches are applied to Babel's traversal and types packages. These patches expose internal methods necessary for the `Router` to manage scope and sibling nodes during multi-pass decompilation.

*   **Scope Management**: Added `Scope.crawl()` to force a re-scan of the scope and updated `registerBinding` to be generic [patches/@types+babel__traverse+7.11.0.patch:9-19]().
*   **Sibling Navigation**: Added `getPrevSibling()` and `getNextSibling()` to `NodePath`, which are used extensively by plugins to analyze surrounding context [patches/@types+babel__traverse+7.11.0.patch:27-28]().
*   **Type Aliases**: Added `Scope` to the `Aliases` interface in `@babel/types` to assist in structural checks [patches/@babel+types+7.12.11.patch:9-9]().

### Patch Application Logic

The following diagram illustrates how the build system integrates these patches into the developer workflow.

**Type Patch Integration Flow**
```mermaid
graph TD
    subgraph "Local Environment"
        A["npm install"] --> B["postinstall script"]
        B --> C["patch-package"]
        C --> D["Apply .patch files to node_modules/"]
    end

    subgraph "Code Entities"
        D --> E["@types/babel__traverse"]
        D --> F["@types/fs-extra"]
        D --> G["@types/command-line-args"]
    end

    E --> H["tsc (TypeScript Compiler)"]
    F --> H
    G --> H
    H --> I["out/ (Compiled JS)"]
```
Sources: [patches/@types+babel__traverse+7.11.0.patch:1-41](), [patches/@types+fs-extra+9.0.6.patch:50-102](), [patches/@types+command-line-args+5.0.0.patch:1-25]()

## Scoping: Child Pages

This parent page provides a high-level overview. For deep technical details on specific configurations, refer to the child pages:

### [Babel Type Patches](#8.1)
Detailed breakdown of why `Scope.crawl` and `NodePath` sibling methods are necessary for safe AST mutation. Explains the interaction between the `Router` and the Babel `Scope` object.

### [ESLint Output Configuration](#8.2)
Explains the `eslintConfig.ts` module, which defines the rules used to format the final decompiled code. It covers how the tool uses ESLint programmatically and how the `--noEslint` flag interacts with this configuration.

---

**Type System Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        "File System"
        "CLI Options"
        "AST Traversal"
    end

    subgraph "Code Entity Space"
        "File System" --- fs["readJson&lt;T&gt;()"]
        "CLI Options" --- cli["commandLineArgs&lt;T&gt;()"]
        "AST Traversal" --- babel["NodePath.getNextSibling()"]
    end
```
Sources: [patches/@types+fs-extra+9.0.6.patch:64-64](), [patches/@types+command-line-args+5.0.0.patch:10-10](), [patches/@types+babel__traverse+7.11.0.patch:28-28]()

---

# Page: Babel Type Patches

# Babel Type Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patches/@babel+types+7.12.11.patch](patches/@babel+types+7.12.11.patch)
- [patches/@types+babel__traverse+7.11.0.patch](patches/@types+babel__traverse+7.11.0.patch)
- [patches/@types+fs-extra+9.0.6.patch](patches/@types+fs-extra+9.0.6.patch)

</details>



The `react-native-decompiler` relies heavily on complex AST (Abstract Syntax Tree) manipulation. To ensure type safety during these transformations and to access necessary internal Babel APIs that are not exposed in standard type definitions, the project uses `patch-package` to augment `@babel/traverse` and `@babel/types`. These patches allow the decompiler to safely mutate the AST, re-trigger scope analysis, and navigate sibling nodes with full TypeScript support.

## Overview of Patches

The patches are primarily located in the `patches/` directory and are applied automatically during the installation process. They target three main areas:
1.  **Scope Management**: Exposing methods to manually trigger scope re-crawling.
2.  **Generic Binding Registration**: Allowing type-safe registration of new bindings during AST reconstruction.
3.  **Sibling Navigation**: Adding convenience methods for relative node traversal.

### Data Flow: AST Mutation and Scope Reconciliation

When a plugin (e.g., `CommaOperatorUnwrapper` or `ImportsToEs6`) modifies the AST, the internal Babel scope information can become stale. The patches enable the decompiler to force a refresh of this information.

| Patch Target | Added/Modified Entity | Purpose |
| :--- | :--- | :--- |
| `@babel/traverse` | `Scope.crawl()` | Re-scans the scope to update bindings after manual AST mutation [patches/@types+babel__traverse+7.11.0.patch:9-9](). |
| `@babel/traverse` | `Scope.registerBinding<T>` | Allows registering a new variable binding with a specific `NodePath` type [patches/@types+babel__traverse+7.11.0.patch:19-19](). |
| `@babel/traverse` | `NodePath.getPrevSibling()` | Returns the immediate previous sibling `NodePath` [patches/@types+babel__traverse+7.11.0.patch:27-27](). |
| `@babel/traverse` | `NodePath.getNextSibling()` | Returns the immediate next sibling `NodePath` [patches/@types+babel__traverse+7.11.0.patch:28-28](). |
| `@babel/types` | `Aliases.Scope` | Adds `Scope` to the `Aliases` interface to assist in type-checking scopable nodes [patches/@babel+types+7.12.11.patch:9-9](). |

**Sources:**
- [patches/@types+babel__traverse+7.11.0.patch:1-41]()
- [patches/@babel+types+7.12.11.patch:1-13]()

## Technical Implementation

### Scope Recrawling
In complex decompiler passes, such as when converting `require` calls to ES6 imports, the decompiler may remove nodes or inject new ones. Standard Babel traversal does not always update the `Scope` object immediately. By patching `Scope.crawl()`, plugins can ensure that subsequent calls to `path.scope.getBinding()` return accurate information.

### Sibling Navigation
While `@babel/traverse` provides `getAllPrevSiblings()`, the decompiler frequently needs to look exactly one node behind or ahead (e.g., checking if an expression is preceded by a specific variable declaration). The addition of `getPrevSibling()` and `getNextSibling()` to the `NodePath` class simplifies this logic significantly.

### Type Entity Mapping
The following diagram illustrates how the patches bridge the gap between the standard Babel library and the decompiler's requirements.

**Babel Type Augmentation Map**
```mermaid
graph TD
    subgraph "Standard @babel/traverse"
        A["Scope Class"]
        B["NodePath Class"]
    end

    subgraph "Patched Entities (react-native-decompiler)"
        A1["Scope.crawl()"]
        A2["Scope.registerBinding<T>()"]
        B1["NodePath.getPrevSibling()"]
        B2["NodePath.getNextSibling()"]
    end

    subgraph "Usage in Decompiler"
        C["Router.execute()"]
        D["ImportsToEs6 Plugin"]
        E["CommaOperatorUnwrapper"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2

    A1 -.->|"Refresh Bindings"| D
    A2 -.->|"Type-safe registration"| D
    B1 -.->|"Lookback analysis"| E
    B2 -.->|"Lookahead analysis"| E
```
**Sources:**
- [patches/@types+babel__traverse+7.11.0.patch:5-30]()

## Auxiliary Patches

### fs-extra Generics
In addition to Babel, the project patches `@types/fs-extra` to introduce generics for JSON operations. This prevents the pervasive use of `any` when reading module caches or configuration files.

**FS-Extra Type Improvements**
```mermaid
graph LR
    subgraph "Original @types/fs-extra"
        OR["readJson(file): Promise<any>"]
        OW["writeJson(file, object: any)"]
    end

    subgraph "Patched @types/fs-extra"
        PR["readJson<T>(file): Promise<T>"]
        PW["writeJson<T>(file, object: T)"]
    end

    OR --> PR
    OW --> PW
```

| Function | Original Return | Patched Return |
| :--- | :--- | :--- |
| `readJson` | `Promise<any>` | `Promise<T = unknown>` [patches/@types+fs-extra+9.0.6.patch:64-69]() |
| `readJsonSync` | `any` | `T = unknown` [patches/@types+fs-extra+9.0.6.patch:73-74]() |
| `writeJson` | `void` (takes `any`) | `void` (takes `T`) [patches/@types+fs-extra+9.0.6.patch:91-93]() |

**Sources:**
- [patches/@types+fs-extra+9.0.6.patch:58-98]()

## Rationale for Patches
Standard TypeScript definitions for Babel are often conservative, omitting internal methods like `crawl()` which are essential for tools that perform heavy AST restructuring rather than simple linting or transformation. By using `patch-package`, the `react-native-decompiler` maintains a clean `node_modules` while ensuring that all contributors have access to the same augmented API surface without requiring custom type declaration files (`.d.ts`) that might fall out of sync with the underlying library.

---

# Page: ESLint Output Configuration

# ESLint Output Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.js](.eslintrc.js)
- [src/eslintConfig.ts](src/eslintConfig.ts)

</details>



The `react-native-decompiler` employs ESLint as a post-processing engine to ensure that the reconstructed source code is not only syntactically correct but also follows modern JavaScript/React best practices. This stage is crucial for transforming raw AST-generated strings into readable, formatted code.

## The eslintConfig.ts Module

The `eslintConfig.ts` file defines a static configuration object of type `Linter.Config` [src/eslintConfig.ts:16-19](). This configuration is a curated subset of rules primarily derived from `eslint-config-airbnb`, specifically tailored for decompiled output [src/eslintConfig.ts:18-19]().

### Environment and Parser Options
The configuration sets up the environment for Node.js and prepares the parser for modern ECMAScript features:
*   **ECMA Version**: 2020 [src/eslintConfig.ts:24-24]().
*   **JSX Support**: Explicitly enabled to handle React components reconstructed by the `JSXConverter` [src/eslintConfig.ts:25-27]().
*   **Source Type**: Set to `module` to support ES6 import/export syntax generated during the final decompiler passes [src/eslintConfig.ts:28-28]().

### Core Formatting Rules
The configuration enforces strict formatting to improve the readability of minified-to-readable code:
*   **Indentation**: Fixed at 2 spaces, with specific rules for `SwitchCase`, `VariableDeclarator`, and function parameters [src/eslintConfig.ts:54-72]().
*   **Semicolons**: Enforced [src/eslintConfig.ts:46-46]().
*   **Quotes**: Prefers template literals where applicable [src/eslintConfig.ts:103-103]().
*   **Trailing Spaces**: Disallowed to ensure clean output files [src/eslintConfig.ts:99-102]().

### Code Quality and Modernization
Several rules are configured to "fix" patterns common in transpiled or minified code:
*   **Variable Declarations**: Enforces `no-var` and `prefer-const` [src/eslintConfig.ts:36-40](). This helps clean up artifacts from minifiers that frequently use `var`.
*   **Arrow Functions**: Prefers arrow callbacks and enforces `as-needed` body style [src/eslintConfig.ts:41-49]().
*   **Object Shorthand**: Enforces shorthand properties [src/eslintConfig.ts:79-82]().

### JSX and React Handling
Since the decompiler targets React Native, specific plugins and rules are included:
*   **Plugins**: Includes `eslint-plugin-react` and `eslint-plugin-import` [src/eslintConfig.ts:30-33]().
*   **JSX Indentation**: A comprehensive list of `ignoredNodes` is provided for JSX elements (e.g., `JSXAttribute`, `JSXSpreadChild`) to prevent the standard indent rule from conflicting with complex JSX structures [src/eslintConfig.ts:74-76]().
*   **React Specifics**: Enforces `react/jsx-one-expression-per-line` [src/eslintConfig.ts:106-106]().

Sources: [src/eslintConfig.ts:16-115]()

## Data Flow: Post-Processing Pipeline

The following diagram illustrates how the `eslintConfig` is consumed during the final stage of the decompilation process.

**Decompiled Code Formatting Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Module.moduleCode (String)"]
        B["eslintConfig (Linter.Config)"]
        C["ESLint Linter Instance"]
        D["Linter.verifyAndFix()"]
        E["Formatted Source Code"]
    end

    subgraph "Natural Language Space"
        Step1["Raw Decompiled Text"]
        Step2["Load Ruleset"]
        Step3["Apply Fixes"]
        Step4["Final Output File"]
    end

    A --> Step1
    B --> Step2
    Step2 --> C
    C --> D
    Step1 --> D
    D --> E
    E --> Step4
```
Sources: [src/eslintConfig.ts:19-33](), [src/eslintConfig.ts:34-112]()

## Bypassing ESLint

The CLI provides a `--noEslint` flag to bypass this post-processing stage. 

| Feature | Description |
| :--- | :--- |
| **Bypass Mechanism** | When the `--noEslint` flag is detected by the CLI, the Router skips the invocation of the ESLint `Linter` instance. |
| **Result** | The output files contain the raw string representation generated by `@babel/generator`. |
| **Use Case** | Useful for debugging AST transformation issues where ESLint might fail to parse an invalid intermediate state or when performance is a priority over readability. |

## Internal Tooling Configuration (.eslintrc.js)

Distinct from the `eslintConfig.ts` used for output, the project contains a `.eslintrc.js` file in the root directory. This file governs the code quality of the **decompiler source code itself**, not the output it produces.

*   **Parser**: `@typescript-eslint/parser` [/.eslintrc.js:18-18]().
*   **Base Config**: Extends `airbnb-typescript/base` and recommended TypeScript rules [/.eslintrc.js:26-31]().
*   **Project Link**: Points to `./tsconfig.json` for type-aware linting [/.eslintrc.js:21-21]().

**Source Code vs. Output Configuration Mapping**
```mermaid
graph LR
    subgraph "Project Internal"
        RC[".eslintrc.js"] --> TS["TypeScript Source Files"]
    end

    subgraph "Decompiler Output"
        EC["src/eslintConfig.ts"] --> OUT["Decompiled .js/.jsx Files"]
    end

    style RC stroke-dasharray: 5 5
    style EC stroke-width: 2px
```
Sources: [/.eslintrc.js:16-31](), [src/eslintConfig.ts:19-22]()

## Summary of Rules in eslintConfig.ts

| Rule Category | Key Rules | Purpose |
| :--- | :--- | :--- |
| **Variables** | `no-var`, `prefer-const`, `one-var: never` | Modernize variable declarations from minified `var` blocks. |
| **Style** | `semi`, `indent`, `eol-last`, `comma-dangle` | Ensure consistent visual structure across all modules. |
| **Logic** | `eqeqeq`, `yoda`, `no-else-return` | Clean up logic patterns to be more idiomatic. |
| **Imports** | `import/order`, `import/first` | Organize reconstructed ES6 imports at the top of the file. |
| **React** | `jsx: true`, `react/jsx-one-expression-per-line` | Handle JSX syntax and formatting correctly. |

Sources: [src/eslintConfig.ts:34-112]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/decompilers/decompilerList.ts](src/decompilers/decompilerList.ts)
- [src/decompilers/react/jsxConverter.ts](src/decompilers/react/jsxConverter.ts)
- [src/editors/converters/babelInlineConverters.ts](src/editors/converters/babelInlineConverters.ts)
- [src/fileParsers/reactNativeFolderParser.ts](src/fileParsers/reactNativeFolderParser.ts)
- [src/fileParsers/reactNativeSingleParser.ts](src/fileParsers/reactNativeSingleParser.ts)
- [src/main.ts](src/main.ts)
- [src/module.ts](src/module.ts)
- [src/plugin.ts](src/plugin.ts)
- [src/router.ts](src/router.ts)
- [src/taggers/taggerList.ts](src/taggers/taggerList.ts)
- [src/util/bindingArrayMap.ts](src/util/bindingArrayMap.ts)

</details>



This glossary defines technical terms, domain-specific concepts, and abbreviations used throughout the `react-native-decompiler` codebase.

## System Architecture Overview

The decompiler operates as a multi-stage pipeline where code is ingested, transformed into a high-level `Module` representation, and then iteratively refined through specialized plugins managed by a `Router`.

### Pipeline Data Flow

The following diagram illustrates how raw bundle files are transformed into structured `Module` objects and processed.

**Pipeline Flow: File to Decompiled Source**
```mermaid
graph TD
    subgraph "Ingestion Phase"
        A["Input Bundle (APK/IPA/JS)"] --> B["FileParserRouter"]
        B --> C["ReactNativeSingleParser"]
        B --> D["ReactNativeFolderParser"]
        B --> E["WebpackParser"]
    end

    subgraph "Module Entity Space"
        C & D & E --> F["Module Object"]
        F -- "moduleId" --> G["number"]
        F -- "moduleCode" --> H["BlockStatement (AST)"]
        F -- "tags" --> I["string[]"]
    end

    subgraph "Execution Phase"
        F --> J["Router (Taggers)"]
        J --> K["Router (Editors)"]
        K --> L["Router (Decompilers)"]
        L --> M["Output File System"]
    end
```
**Sources:** [src/main.ts:102-103](), [src/main.ts:157-200](), [src/router.ts:22-47]()

---

## Core Definitions

### Module
The primary data structure representing a single unit of code extracted from a bundle. It encapsulates the Babel AST, metadata like `moduleId`, and state flags used by plugins.
*   **Key Field `moduleCode`**: The actual logic of the module, represented as a `BlockStatement` [src/module.ts:31-31]().
*   **Key Field `tags`**: A list of strings used to signal properties to downstream plugins (e.g., `jsx`, `babel-interop`) [src/module.ts:74-74]().
*   **Method `unpack()`**: Renames minified parameters (e.g., `a`, `b`, `c`) to standard names like `require`, `module`, and `exports` [src/module.ts:129-142]().

### Router
The execution engine that coordinates the application of `Plugin` instances. It handles multi-pass execution and performance tracking [src/router.ts:22-25]().
*   **`runPass(pass)`**: Filters plugins assigned to a specific pass number and executes them against the module's AST [src/router.ts:49-53]().
*   **`runPlugin(constructor)`**: Allows a plugin to trigger another plugin's execution immediately, facilitating recursive transformations [src/router.ts:148-160]().

### Plugin
An abstract base class for all transformation logic. Plugins are categorized into three lists: `taggerList`, `editorList`, and `decompilerList` [src/plugin.ts:27-40]().
*   **`getVisitor()`**: Returns a Babel `Visitor` object for AST traversal [src/plugin.ts:46-46]().
*   **`evaluate()`**: Used for complex plugins that require manual control over the traversal or non-AST logic [src/plugin.ts:49-49]().

---

## Domain Concepts

### __d (Define)
The global function used by the Metro bundler (React Native) to define a module. It typically accepts the module factory function, a numeric ID, and a dependency map [src/fileParsers/reactNativeSingleParser.ts:62-67]().

### Param Mapping
A configuration object that identifies which arguments in the module factory function correspond to standard CommonJS variables [src/interfaces/paramMappings.ts]().
*   **`SEVEN_PARAM_MAPPING`**: The standard mapping for React Native bundles where `require` is at index 1 and `exports` is at index 5 [src/fileParsers/reactNativeSingleParser.ts:27-32]().

### Tagger
A specific type of plugin that populates the `tags` array or sets boolean flags (like `isNpmModule`) on a `Module`. These run in the first phase of the pipeline [src/taggers/taggerList.ts:24-33]().

### Editor
Plugins that perform structural AST cleanup, such as unwrapping comma operators or converting inlined Babel helpers back to `require` calls [src/editors/editorList.ts]().

### Decompiler
The final phase of plugins that perform high-level transformations, such as converting `React.createElement` to JSX or CommonJS to ES6 modules [src/decompilers/decompilerList.ts:35-56]().

---

## Utility Entities

### BindingArrayMap
A specialized map used to associate Babel `Binding` objects with multiple values. It is essential for tracking variable usage across scopes [src/util/bindingArrayMap.ts:22-24]().

### PerformanceTracker
A utility class that provides `startTimer` and `stopAndPrintTime` methods. It is used by parsers and the Router to generate the performance report triggered by the `-p` flag [src/util/performanceTracker.ts](), [src/main.ts:80-82]().

**Entity Mapping: Code Logic to Class Responsibilities**
| Code Entity | Responsibility | Implementation Detail |
| :--- | :--- | :--- |
| `FileParserRouter` | Format Detection | Uses `canParse()` heuristics [src/main.ts:102-103]() |
| `BabelInlineConverters` | Helper Restoration | Replaces inlined code with `@babel/runtime` [src/editors/converters/babelInlineConverters.ts:23-26]() |
| `JSXConverter` | React Reconstruction | Converts `createElement` calls to `jsxElement` [src/decompilers/react/jsxConverter.ts:49-51]() |
| `CacheParse` | Persistence | Reads/Writes `.cache` files to avoid re-parsing [src/main.ts:31-31]() |

**Sources:** [src/module.ts:25-54](), [src/router.ts:22-32](), [src/plugin.ts:23-35](), [src/fileParsers/reactNativeSingleParser.ts:26-32](), [src/util/bindingArrayMap.ts:22-25]()