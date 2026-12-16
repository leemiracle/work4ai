<!-- source: DeepWiki mcp.deepwiki.com · repo AssemblyScript/assemblyscript · page 4 Command Line Interface (CLI) · fetched 2026-11-17 -->

# Command Line Interface (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bin/asc.js](bin/asc.js)
- [bin/asinit.js](bin/asinit.js)
- [cli/index.js](cli/index.js)
- [eslint.config.js](eslint.config.js)
- [src/index-wasm.ts](src/index-wasm.ts)
- [src/index.ts](src/index.ts)
- [tests/allocators/index.js](tests/allocators/index.js)
- [tests/allocators/runner.js](tests/allocators/runner.js)
- [tests/asconfig/complicated/asconfig.json](tests/asconfig/complicated/asconfig.json)
- [tests/asconfig/complicated/package.json](tests/asconfig/complicated/package.json)
- [tests/asconfig/cyclical/asconfig.json](tests/asconfig/cyclical/asconfig.json)
- [tests/asconfig/cyclical/assembly/index.ts](tests/asconfig/cyclical/assembly/index.ts)
- [tests/asconfig/cyclical/extends.json](tests/asconfig/cyclical/extends.json)
- [tests/asconfig/index.js](tests/asconfig/index.js)
- [tests/cli/options.js](tests/cli/options.js)
- [util/options.js](util/options.js)
- [util/text.js](util/text.js)

</details>



This document provides a comprehensive guide to using the AssemblyScript command line interface (CLI), which serves as the primary entry point for compiling AssemblyScript code to WebAssembly. For information about programmatic compilation using the Compiler API, see [Compiler API](#4.1).

## Overview

The AssemblyScript CLI consists of two primary binaries: `asc`, the compiler frontend, and `asinit`, a project initializer. The `asc` tool orchestrates the compilation process by parsing command-line arguments, loading configuration files, and invoking the core compiler to generate `.wasm` modules, JavaScript bindings, and TypeScript definitions.

```mermaid
graph TD
    subgraph "CLI Entry Points"
        ASC["bin/asc.js"]
        ASINIT["bin/asinit.js"]
    end

    subgraph "CLI Frontend (cli/index.js)"
        MAIN["main(argv, options)"]
        OPTS_UTIL["util/options.js"]
        CONFIG_LOAD["asconfig.json loader"]
    end

    subgraph "Compiler Core"
        COMPILER["dist/asc.js (Compiler Bundle)"]
    end

    ASC -->|"invokes"| MAIN
    MAIN -->|"uses"| OPTS_UTIL
    MAIN -->|"reads"| CONFIG_LOAD
    MAIN -->|"calls"| COMPILER
    ASINIT -->|"generates"| PROJ["Project Structure"]
```

Sources: [bin/asc.js:29-32](), [cli/index.js:133-157](), [bin/asinit.js:154-165]()

## The `asc` Binary

The `asc` command is the main entry point for compilation. When executed via Node.js, it ensures that the `--enable-source-maps` flag is present by spawning a child process if necessary [bin/asc.js:14-27](). It then calls the `main` function exported by the compiler bundle [bin/asc.js:29-32]().

### Project Initialization with `asinit`

For new projects, the `asinit` utility sets up a recommended directory structure and configuration [bin/asinit.js:110-120](). It creates the following essential files:
*   `assembly/index.ts`: The entry file for the WebAssembly module [bin/asinit.js:101]().
*   `asconfig.json`: Defines build targets like `debug` and `release` [bin/asinit.js:95]().
*   `assembly/tsconfig.json`: Inherits recommended TypeScript settings for AssemblyScript [bin/asinit.js:94]().

Sources: [bin/asinit.js:91-120](), [bin/asinit.js:149-165]()

## CLI Options

The CLI supports a variety of options defined in `cli/index.generated.js` and managed by the utility in `util/options.js`.

### Option Types
The parser handles several data types for flags:
| Type | Description | Internal Code |
|------|-------------|---------------|
| `b` | Boolean flag | [util/options.js:12]() |
| `i` | Integer | [util/options.js:13]() |
| `f` | Float | [util/options.js:14]() |
| `s` | String | [util/options.js:15]() |
| `S` | String Array | [util/options.js:19]() |

### Logic and Merging
The CLI uses `optionsUtil.parse` to convert the `argv` array into a structured object [util/options.js:22-96](). If multiple sources of configuration exist (e.g., CLI arguments and `asconfig.json`), `optionsUtil.merge` handles combining them, respecting mutual exclusivity and array concatenation [util/options.js:174-235]().

Sources: [util/options.js:12-19](), [util/options.js:174-235](), [cli/index.js:156-157]()

## Configuration (`asconfig.json`)

AssemblyScript projects typically use `asconfig.json` to manage complex build pipelines. The CLI automatically looks for this file in the base directory [cli/index.js:208-210]().

### Targets and Extensions
Configuration files can define `targets` (like `debug` or `release`) and can `extend` other JSON files to share common settings [tests/asconfig/index.js:13-21](). The CLI resolves these paths relative to the configuration file's location [util/options.js:247-253]().

```mermaid
graph LR
    subgraph "Option Resolution"
        CLI_ARGS["Command Line Args"]
        ASCONFIG["asconfig.json"]
        EXTENDS["extends.json"]
    end

    EXTENDS -->|"base for"| ASCONFIG
    ASCONFIG -->|"merged with"| CLI_ARGS
    CLI_ARGS -->|"overrides"| FINAL["Final Compiler Options"]
```

Sources: [util/options.js:174-180](), [cli/index.js:208-215]()

## Build and Distribution Pipeline

The CLI coordinates several outputs beyond the raw WebAssembly binary:
1.  **WebAssembly Binary**: Generated via Binaryen integration [cli/index.js:185-186]().
2.  **JavaScript Bindings**: Created using `JSBuilder` to facilitate module instantiation [src/index-wasm.ts:32]().
3.  **TypeScript Definitions**: Created using `TSDBuilder` for type-safe interaction from TypeScript [src/index-wasm.ts:31]().

The CLI also manages the optimization lifecycle, applying Binaryen optimization passes based on the `optimizeLevel` (default 3) and `shrinkLevel` (default 0) [cli/index.js:93-97]().

Sources: [cli/index.js:93-97](), [src/index-wasm.ts:30-33](), [cli/index.js:123-130]()

## Programmatic Usage

While this page covers the command-line interface, the same functionality is available via a JavaScript API. The `asc.main` and `asc.compileString` functions allow for in-memory compilation without disk I/O.

For details, see [Compiler API](#4.1).

Sources: [cli/index.js:116-130](), [cli/index.js:133-157]()

---

