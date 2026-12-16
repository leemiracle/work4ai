<!-- source: DeepWiki mcp.deepwiki.com · repo gchq/CyberChef · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/workflows/master.yml](.github/workflows/master.yml)
- [.github/workflows/pull_requests.yml](.github/workflows/pull_requests.yml)
- [.github/workflows/releases.yml](.github/workflows/releases.yml)
- [.gitignore](.gitignore)
- [.nvmrc](.nvmrc)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Gruntfile.js](Gruntfile.js)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/Dish.mjs](src/core/Dish.mjs)
- [src/core/Utils.mjs](src/core/Utils.mjs)
- [src/core/config/Categories.json](src/core/config/Categories.json)
- [src/core/config/scripts/newMinorVersion.mjs](src/core/config/scripts/newMinorVersion.mjs)
- [src/core/operations/GetTime.mjs](src/core/operations/GetTime.mjs)
- [src/core/operations/RandomizeColourPalette.mjs](src/core/operations/RandomizeColourPalette.mjs)
- [src/node/NodeDish.mjs](src/node/NodeDish.mjs)
- [src/node/NodeRecipe.mjs](src/node/NodeRecipe.mjs)
- [src/node/api.mjs](src/node/api.mjs)
- [src/node/apiUtils.mjs](src/node/apiUtils.mjs)
- [src/node/config/excludedOperations.mjs](src/node/config/excludedOperations.mjs)
- [src/node/config/scripts/generateNodeIndex.mjs](src/node/config/scripts/generateNodeIndex.mjs)
- [src/node/repl.mjs](src/node/repl.mjs)
- [src/node/wrapper.js](src/node/wrapper.js)
- [tests/node/consumers/cjs-consumer.js](tests/node/consumers/cjs-consumer.js)
- [tests/node/consumers/esm-consumer.mjs](tests/node/consumers/esm-consumer.mjs)
- [tests/node/tests/nodeApi.mjs](tests/node/tests/nodeApi.mjs)
- [tests/node/tests/operations.mjs](tests/node/tests/operations.mjs)
- [tests/operations/index.mjs](tests/operations/index.mjs)
- [webpack.config.js](webpack.config.js)

</details>



CyberChef is a web-based data transformation and analysis tool designed as "The Cyber Swiss Army Knife" for performing various encoding, encryption, compression, and data manipulation operations. This document provides a high-level overview of CyberChef's architecture, core concepts, and system components.

For detailed information about specific subsystems, see [Core Architecture](#2), [Operations System](#4), [Build and Development](#3), and [Testing Architecture](#5).

## System Architecture

CyberChef consists of several interconnected systems that work together to provide data transformation capabilities across multiple deployment targets, including browsers and Node.js environments.

### System Component Map
The following diagram bridges the high-level system concepts to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Build System"
        Grunt["grunt (Gruntfile.js)"]
        Webpack["webpack (webpack.config.js)"]
    end
    
    subgraph "Core Engine (src/core/)"
        Chef["Chef.mjs"]
        Recipe["Recipe.mjs"]
        Dish["Dish.mjs"]
        Utils["Utils.mjs"]
    end
    
    subgraph "Web Application (src/web/)"
        App["App.mjs"]
        Manager["Manager.mjs"]
        Workers["ChefWorker.js / InputWorker.js"]
    end
    
    subgraph "Node API (src/node/)"
        NodeAPI["index.mjs"]
        Wrapper["wrapper.js"]
        NodeRecipe["NodeRecipe.mjs"]
        NodeDish["NodeDish.mjs"]
    end
    
    subgraph "Configuration (src/core/config/)"
        Categories["Categories.json"]
        GenScripts["scripts/generateConfig.mjs"]
    end
    
    Grunt --> Webpack
    Webpack --> App
    Webpack --> NodeAPI
    GenScripts --> Categories
    
    Chef --> Recipe
    Recipe --> Dish
    Recipe --> Utils
    
    App --> Manager
    Manager --> Workers
    Workers --> Chef
    
    NodeAPI --> NodeRecipe
    NodeRecipe --> Recipe
    Wrapper --> NodeAPI
```

Sources: [Gruntfile.js:19-57](), [webpack.config.js:40-138](), [package.json:30-34](), [src/core/Utils.mjs:18](), [src/core/config/Categories.json:1-10]()

## Core Data Processing Concepts

CyberChef's data processing is built around three fundamental classes that form the core processing pipeline: the `Dish` (data), the `Recipe` (instructions), and the `Chef` (orchestrator).

### Data Flow Architecture
This diagram illustrates how data moves from input to output through the core classes.

```mermaid
graph LR
    Input["Input Data"] --> Dish_Ent["Dish.mjs"]
    Dish_Ent --> Chef_Ent["Chef.mjs"]
    Recipe_Ent["Recipe.mjs"] --> Chef_Ent
    
    subgraph "Execution Loop"
        Chef_Ent --> Op_Run["Operation.run()"]
        Op_Run --> Dish_Ent
    end
    
    Dish_Ent --> Output["Output Data"]
```

| Component | Purpose | Key Methods / File |
|-----------|---------|-------------|
| `Dish` | Data container with type conversion (ArrayBuffer, String, etc.) | `[src/core/Dish.mjs]()` |
| `Recipe` | Manages operation sequence and execution logic | `[src/core/Recipe.mjs]()` |
| `Chef` | Orchestrates recipe execution and manages workers | `[src/core/Chef.mjs]()` |
| `Utils` | Static utility functions for data manipulation | `[src/core/Utils.mjs]()` |

Sources: [src/core/Recipe.mjs:18-20](), [src/core/Utils.mjs:18-188](), [README.md:55-63]()

## Operation Categories and Organization

CyberChef provides over 1000 operations organized into functional categories. Operations are defined in `Categories.json` and categorized for the UI and Node.js API.

| Category | Description | Examples |
|----------|-------------|----------|
| **Data format** | Conversion between raw formats | Hex, Base64, Binary, BCD, Protobuf |
| **Encryption / Encoding** | Modern and historical ciphers | AES, ChaCha, Enigma, Vigenère |
| **Public Key** | Asymmetric cryptography and PKI | RSA, ECDSA, X.509, PGP |
| **Arithmetic / Logic** | Mathematical and bitwise operations | XOR, Bit shift, Sum, Modular Inverse |
| **Networking** | Protocol parsing and IP utilities | IPv6, HTTP request, Parse TCP/UDP |

Sources: [src/core/config/Categories.json:7-245](), [README.md:11-12]()

## Deployment Targets

CyberChef supports multiple deployment environments with different entry points, defined in `package.json` and handled by the Grunt build system.

| Target | Entry Point | Description |
|--------|-------------|-------------|
| **Web Application** | `src/web/index.js` | Browser-based interface with full UI and Web Workers. |
| **Node.js (ESM)** | `src/node/index.mjs` | Native ES module export for modern Node.js environments. |
| **Node.js (CJS)** | `src/node/wrapper.js` | CommonJS wrapper for backward compatibility. |
| **Standalone** | `build/prod/index.html` | A single, portable HTML file containing all assets. |

Sources: [package.json:30-34](), [Gruntfile.js:35-39](), [Gruntfile.js:107-151]()

## Key Features and Capabilities

### Performance and Scale
- **Large File Support**: Files up to 2GB can be loaded directly into the browser [README.md:82-82]().
- **Multi-threading**: Uses Web Workers to prevent the UI from freezing during heavy "bakes" [README.md:83-85]().
- **Memory Management**: Configurable Node.js heap sizes for large data processing [package.json:210-211]().

### Analysis and Automation
- **Magic Detection**: Automatic detection of nested encodings and file formats [README.md:86-87]().
- **Deep Linking**: Recipes and inputs can be shared via URL fragments (e.g., `#recipe=...&input=...`) [README.md:105-112]().
- **Automated Testing**: Comprehensive suite covering operations, Node API, and UI [tests/operations/index.mjs:18-200](), [package.json:200-203]().

### Security and Privacy
- **Client-side Execution**: No data is sent to a server; all processing occurs locally in the user's environment [README.md:100-102]().
- **Air-gap Compatibility**: The standalone build allows deployment in secure, isolated networks [README.md:102-103]().

Sources: [README.md:78-112](), [package.json:200-211](), [tests/operations/index.mjs:1-215]()

---

