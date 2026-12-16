<!-- source: DeepWiki mcp.deepwiki.com · repo numandev1/react-native-decompiler · page 1 Overview · fetched 2026-11-16 -->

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

