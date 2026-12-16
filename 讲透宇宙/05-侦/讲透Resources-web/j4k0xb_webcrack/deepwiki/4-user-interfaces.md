<!-- source: DeepWiki mcp.deepwiki.com · repo j4k0xb/webcrack · page 4 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/guide/api.md](apps/docs/src/guide/api.md)
- [apps/docs/src/guide/cli.md](apps/docs/src/guide/cli.md)
- [apps/docs/src/guide/common-errors.md](apps/docs/src/guide/common-errors.md)
- [packages/webcrack/src/plugin.ts](packages/webcrack/src/plugin.ts)
- [packages/webcrack/test/plugins.test.ts](packages/webcrack/test/plugins.test.ts)

</details>



This document describes the three primary ways users can interact with webcrack: the Command Line Interface (CLI), the Programmatic API, and the Web Playground. Each interface provides access to the same underlying deobfuscation engine but is optimized for different use cases and workflows.

For detailed information about the core processing pipeline that all interfaces utilize, see [Architecture](#2). For information about extending webcrack's functionality, see [Plugin System](#2.4).

## Interface Overview

webcrack provides three distinct user interfaces, each designed for specific use cases:

| Interface | Use Case | Entry Point | Output Format | Execution Environment |
|-----------|----------|-------------|---------------|----------------------|
| **CLI** | Batch processing, automation, CI/CD pipelines | [apps/docs/src/guide/cli.md:1-60]() | stdout or file system | Node.js |
| **API** | Programmatic integration, custom tooling | [apps/docs/src/guide/api.md:36-51]() | `WebcrackResult` object | Node.js or Browser |
| **Playground** | Interactive exploration, quick testing | [apps/docs/src/guide/api.md:95-130]() | Monaco editor, file downloads | Browser |

All three interfaces share the same core processing pipeline but differ in how they accept input and handle execution context (e.g., sandboxing).

**Sources:** [apps/docs/src/guide/cli.md:1-60](), [apps/docs/src/guide/api.md:36-130]()

## System Architecture

The following diagram shows how each interface connects to the `webcrack` core library and the flow of data through the system:

### Data Flow and Code Entity Mapping

```mermaid
graph TB
    subgraph "User Input Layer"
        CLI_INPUT["CLI Entry<br/>packages/webcrack/src/cli.ts<br/>readStdin() / readFile()"]
        API_INPUT["API Entry<br/>packages/webcrack/src/index.ts<br/>webcrack()"]
        PLAYGROUND_INPUT["Playground Entry<br/>apps/playground/src/webcrack.worker.ts<br/>Worker Thread"]
    end
    
    subgraph "Configuration"
        CLI_OPTS["CLI Options<br/>Commander flags<br/>-o, -f, -m, --no-jsx"]
        API_OPTS["Options Interface<br/>apps/docs/src/guide/api.md:71-81<br/>jsx, unpack, mangle, etc."]
    end
    
    subgraph "Core Processing"
        WEBCRACK_CORE["webcrack() function<br/>apps/docs/src/guide/api.md:36<br/>Pipeline stages loop"]
        SANDBOX["Sandbox Execution<br/>createNodeSandbox()<br/>createBrowserSandbox()"]
    end
    
    subgraph "Output Layer"
        CLI_OUTPUT["CLI Output<br/>stdout / result.save()"]
        API_OUTPUT["WebcrackResult<br/>apps/docs/src/guide/api.md:56-65<br/>{code, bundle, save()}"]
        PLAYGROUND_OUTPUT["Playground UI<br/>Monaco Editor<br/>FileTree.tsx"]
    end
    
    CLI_INPUT --> CLI_OPTS
    API_INPUT --> API_OPTS
    CLI_OPTS --> WEBCRACK_CORE
    API_OPTS --> WEBCRACK_CORE
    PLAYGROUND_INPUT --> WEBCRACK_CORE
    
    WEBCRACK_CORE <--> SANDBOX
    
    WEBCRACK_CORE --> CLI_OUTPUT
    WEBCRACK_CORE --> API_OUTPUT
    WEBCRACK_CORE --> PLAYGROUND_OUTPUT
```

**Sources:** [apps/docs/src/guide/api.md:36-81](), [apps/docs/src/guide/cli.md:21-68]()

## Command Line Interface

The CLI provides a command-line tool for batch processing and automation. It is implemented using the `commander` library to handle arguments [apps/docs/src/guide/cli.md:21-37]().

### Key Features
- **Input Flexibility**: Accepts code via file path or `stdin` [apps/docs/src/guide/cli.md:39-45]().
- **Output Management**: Can write the main deobfuscated code to `stdout` or use the `-o` flag to save an entire unpacked bundle to a directory [apps/docs/src/guide/cli.md:47-68]().
- **Safety**: Includes a `--force` flag to prevent accidental overwriting of output directories [apps/docs/src/guide/cli.md:29-30]().

For detailed CLI usage, options, input/output handling, and example commands, see [Command Line Interface](#4.1).

**Sources:** [apps/docs/src/guide/cli.md:21-37]()

## Programmatic API

The programmatic API allows developers to integrate webcrack into their own applications. The primary entry point is the `webcrack` function exported from the core package [apps/docs/src/guide/api.md:36-40]().

### Key Interfaces

```mermaid
classDiagram
    class Options {
        +boolean jsx
        +boolean unpack
        +boolean deobfuscate
        +boolean unminify
        +boolean|function mangle
        +Object plugins
        +function sandbox
    }
    class WebcrackResult {
        +string code
        +Bundle bundle
        +save(path) Promise
    }
    class webcrack {
        <<function>>
        webcrack(code, options) WebcrackResult
    }
    webcrack ..> Options : accepts
    webcrack ..> WebcrackResult : returns
```

### Usage Pattern
```javascript
import { webcrack } from 'webcrack';
const result = await webcrack('const a = 1+1;');
console.log(result.code); // 'const a = 2;'
```

The API supports advanced features like custom `mappings` for module renaming and `plugins` for hooking into specific pipeline stages [apps/docs/src/guide/api.md:142-190](). For complete API documentation including the `webcrack` function signature, `Options` interface, and `WebcrackResult` interface, see [Programmatic API](#4.2).

**Sources:** [apps/docs/src/guide/api.md:36-190]()

## Web Playground

The playground is a browser-based application built with Solid.js. It allows users to paste code and see deobfuscated results instantly.

### Architecture Components
- **Worker-based Processing**: To prevent UI freezing, `webcrack` runs in a web worker [apps/docs/src/guide/api.md:97-128]().
- **Monaco Editor**: Provides a high-performance code editing experience [apps/docs/src/guide/api.md:113-114]().
- **File Tree**: Visualizes the structure of unpacked bundles using file tree components [apps/docs/src/guide/api.md:113-114]().
- **Browser Sandbox**: Uses a specialized `sandbox` implementation to safely execute string array decoders in the browser environment [apps/docs/src/guide/api.md:97-129]().

For details on the playground application architecture, Monaco editor integration, `DeobfuscateContext`, workspace persistence (IndexedDB), settings/theme hooks, and file operations, see [Web Playground](#4.3).

**Sources:** [apps/docs/src/guide/api.md:97-130]()

## Troubleshooting Common Interface Issues

| Issue | Interface | Cause | Solution |
|-------|-----------|-------|----------|
| `isolated-vm` error | CLI / API (Node) | Incompatible Node.js version | Use Node 20+ or `--no-node-snapshot` [apps/docs/src/guide/common-errors.md:3-37]() |
| `Cannot Find Module` | CLI / API (pnpm) | pnpm 10 skips postinstall build | Re-run with `--allow-build=isolated-vm --force` [apps/docs/src/guide/common-errors.md:39-46]() |
| `__DECODE_0__` | All | Deobfuscator failed | String array decoding failed; check sandbox [apps/docs/src/guide/common-errors.md:71-76]() |
| Out of Memory | CLI / API | Large bundles | Increase `--max-old-space-size` [apps/docs/src/guide/common-errors.md:47-69]() |

**Sources:** [apps/docs/src/guide/common-errors.md:1-76]()

---

