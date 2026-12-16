<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 9 Build System · fetched 2026-11-12 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [wiki/Install.md](wiki/Install.md)

</details>



The CCXT build system transpiles TypeScript source code in [ts/src/]() to multiple target languages (JavaScript, Python, PHP, C#, Go, and Java). The system is orchestrated primarily through npm scripts defined in [package.json:33-116]() and executed in CI/CD workflows.

## Overview of the Build System

CCXT maintains TypeScript as the single source of truth in [ts/src/](), from which all other language implementations are generated through automated transpilation. The build system consists of multiple stages: pre-transpilation, TypeScript compilation, language-specific transpilation, and post-transpilation validation.

**High-Level Build Flow Diagram**

```mermaid
flowchart TD
    TS["ts/src/<br>TypeScript Source"]
    
    subgraph NPM["npm Scripts (package.json)"]
        BUILD["npm run build"]
        PRETRANS["npm run pre-transpile"]
        TSC["npm run tsBuild<br>(TypeScript Compiler)"]
        TRANSPILE["npm run transpile*<br>(language transpilers)"]
        POST["npm run post-transpile"]
    end
    
    subgraph OUTPUT["Generated Files"]
        JS["js/<br>JavaScript"]
        PY["python/<br>Python"]
        PHP["php/<br>PHP"]
        CS["cs/<br>C#"]
        GO["go/v4/<br>Go"]
        JAVA["java/<br>Java"]
    end
    
    TS --> BUILD
    BUILD --> PRETRANS
    PRETRANS --> TSC
    TSC --> JS
    BUILD --> TRANSPILE
    TRANSPILE --> PY
    TRANSPILE --> PHP
    TRANSPILE --> CS
    TRANSPILE --> GO
    TRANSPILE --> JAVA
    TRANSPILE --> POST
```

Sources: [package.json:88-99](), [build/transpile.ts:1-10]()

## Build System Architecture

The build system orchestrates transpilation through npm scripts. The core logic resides in `ast-transpiler`, a custom library developed by the CCXT team to convert TypeScript AST into other languages [package-lock.json:34]().

**NPM Script Dependencies Diagram**

```mermaid
flowchart LR
    subgraph INIT["Initialization"]
        INSTALL["npm install"]
        EXPORT["npm run export-exchanges"]
    end
    
    subgraph PRETRANS["Pre-Transpilation"]
        VSS["npm run vss"]
        EMITAPI["npm run emitAPI"]
    end
    
    subgraph BUILD["Transpilation"]
        TSC["npm run tsBuild"]
        TRANSPILE_JS["tsc → js/"]
        TRANSPILE_PY["tsx build/transpile.ts --python"]
        TRANSPILE_PHP["tsx build/transpile.ts --php"]
        TRANSPILE_CS["tsx build/csharpTranspiler.ts"]
        TRANSPILE_GO["tsx build/goTranspiler.ts"]
        TRANSPILE_JAVA["tsx build/javaTranspiler.ts"]
    end
    
    subgraph VALIDATE["Validation"]
        CHECK_PHP["npm run check-php-syntax"]
        CHECK_PY["npm run check-python-syntax"]
    end
    
    INSTALL --> EXPORT
    EXPORT --> VSS
    VSS --> EMITAPI
    EMITAPI --> TSC
    TSC --> TRANSPILE_JS
    EMITAPI --> TRANSPILE_PY
    EMITAPI --> TRANSPILE_PHP
    EMITAPI --> TRANSPILE_CS
    EMITAPI --> TRANSPILE_GO
    EMITAPI --> TRANSPILE_JAVA
    TRANSPILE_PHP --> CHECK_PHP
    TRANSPILE_PY --> CHECK_PY
```

Sources: [package.json:90-97](), [build/transpile.ts:73-84]()

### CI/CD Workflow Integration

Each language build is verified via GitHub Actions. The build system supports incremental transpilation by detecting "dirty" files—exchanges whose TypeScript source is newer than the generated output [build/transpile.ts:75-84]().

| Language | Transpiler Script | Main Build Script |
|----------|-------------------|-------------------|
| Python   | [build/transpile.ts]() | `npm run transpile-py` |
| PHP      | [build/transpile.ts]() | `npm run transpile-php` |
| C#       | [build/csharpTranspiler.ts]() | `npm run csharp` |
| Go       | [build/goTranspiler.ts]() | `npm run go` |
| Java     | [build/javaTranspiler.ts]() | `npm run java` |

Sources: [package.json:66-68](), [build/csharpTranspiler.ts:1-20](), [build/goTranspiler.ts:1-20](), [build/javaTranspiler.ts:1-20]()

## Transpilation Process

The transpilation process executes in a specific order to ensure dependencies are resolved correctly. The system uses a worker pool via `piscina` to parallelize transpilation tasks across multiple CPU cores [build/worker-program-batch.js:1-24]().

For details, see [Transpilation Pipeline](#9.2).

**Transpilation Pipeline Sequence Diagram**

```mermaid
flowchart TD
    SRC["ts/src/*.ts"]
    
    subgraph STAGE1["Stage 1: Export & API Generation"]
        EXPORT["npm run export-exchanges<br>→ ts/ccxt.ts"]
        EMIT["npm run emitAPI<br>→ Implicit API methods"]
    end
    
    subgraph STAGE2["Stage 2: TypeScript Compilation"]
        TSC["tsc<br>→ js/*.js"]
    end
    
    subgraph STAGE3["Stage 3: Worker Pool Transpilation"]
        PISCINA["Piscina Worker Pool"]
        PY_TRANS["build/transpile.ts --python"]
        PHP_TRANS["build/transpile.ts --php"]
        CS_TRANS["build/csharpTranspiler.ts"]
        GO_TRANS["build/goTranspiler.ts"]
        JAVA_TRANS["build/javaTranspiler.ts"]
    end
    
    subgraph STAGE4["Stage 4: Language Build"]
        DOTNET["dotnet build cs/"]
        GRADLE["./gradlew build"]
        GOBUILD["go build ./v4"]
    end
    
    SRC --> EXPORT
    EXPORT --> EMIT
    EMIT --> TSC
    TSC --> PISCINA
    PISCINA --> PY_TRANS
    PISCINA --> PHP_TRANS
    PISCINA --> CS_TRANS
    PISCINA --> GO_TRANS
    PISCINA --> JAVA_TRANS
    CS_TRANS --> DOTNET
    JAVA_TRANS --> GRADLE
    GO_TRANS --> GOBUILD
```

Sources: [build/worker-program-batch.js:9-14](), [package.json:48-52](), [build/java-worker.js:23-55]()

### Transpilation Stages

**Stage 1: Pre-Transpilation**
Before any transpilation occurs, exchange metadata must be exported.
- `npm run export-exchanges`: Scans `ts/src/` and generates `ts/ccxt.ts` [package.json:109]().
- `npm run emitAPI`: Generates implicit API method definitions for each exchange based on the `describe()` metadata [package.json:81-87]().

**Stage 2: TypeScript Compilation**
The TypeScript compiler (`tsc`) compiles TypeScript source to JavaScript. This generates the `js/` directory contents which are used as a reference for some transpilers [package.json:79]().

**Stage 3: Language-Specific Transpilation**
Target languages use specialized transpiler drivers that utilize `ast-transpiler`.
- **C#**: Rewrites core methods to typed `Task<T>` returns [build/csharpTranspiler.ts:61-164]().
- **Go**: Handles async-to-goroutine trampoline patterns [build/goTranspiler.ts:40-60]().
- **Java**: Generates both sync and `CompletableFuture` async wrappers [build/javaTranspiler.ts:45-79]().

## Build Scripts Reference

The build system provides npm scripts in [package.json]() for different build scenarios.

For details, see [Build Scripts Reference](#9.3).

### Key Build Commands

| Command | Purpose |
|---------|---------|
| `npm run build` | Standard build (pre-transpile, transpile, post-transpile, docs) [package.json:88]() |
| `npm run force-build` | Full multi-language build including Go, C#, and Java [package.json:70]() |
| `npm run tsBuild` | Compile TypeScript and add headers [package.json:79]() |
| `npm run bundle` | Generate browser bundles using Rollup [package.json:97]() |

## Development Environment Setup

To run the build system locally, developers need multiple runtimes. The `package.json` specifies Node.js >= 18.0.0 [package.json:20-22](). Additional requirements include:
- **Python 3** for Python builds.
- **PHP 8.1+** for PHP builds.
- **.NET SDK** for C# builds [package.json:48]().
- **Go 1.19+** for Go builds [package.json:52]().
- **Java 21+** and **Gradle** for Java builds [package.json:50-51]().

For details, see [Development Environment Setup](#9.1).

## Transpiler Code Style Rules

The transpilers rely on strict coding patterns in TypeScript to correctly map logic to target languages. Because the transpiler works at the AST level, certain JavaScript/TypeScript idioms may not transpile correctly to languages like C# or Go.

For details, see [Transpiler Code Style Rules](#9.4).

Sources: [build/csharp-worker.js:7-12](), [build/goTranspiler.ts:124-128]()

---

