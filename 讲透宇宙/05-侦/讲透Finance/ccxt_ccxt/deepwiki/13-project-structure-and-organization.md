<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 13 Project Structure and Organization · fetched 2026-11-12 -->

# Project Structure and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build/csharp-worker.js](build/csharp-worker.js)
- [build/csharpTranspiler.ts](build/csharpTranspiler.ts)
- [build/go-worker.js](build/go-worker.js)
- [build/goTranspiler.ts](build/goTranspiler.ts)
- [build/java-worker.js](build/java-worker.js)
- [build/javaTranspiler.ts](build/javaTranspiler.ts)
- [build/transpile.ts](build/transpile.ts)
- [build/worker-program-batch.js](build/worker-program-batch.js)
- [cs/ccxt/ccxt.csproj](cs/ccxt/ccxt.csproj)
- [dist/ccxt.browser.js](dist/ccxt.browser.js)
- [dist/ccxt.browser.min.js](dist/ccxt.browser.min.js)
- [dist/ccxt.browser.min.js.map](dist/ccxt.browser.min.js.map)
- [dist/cjs/ccxt.js](dist/cjs/ccxt.js)
- [dist/cjs/src/base/Exchange.js](dist/cjs/src/base/Exchange.js)
- [js/ccxt.d.ts](js/ccxt.d.ts)
- [js/ccxt.js](js/ccxt.js)
- [js/src/base/Exchange.d.ts](js/src/base/Exchange.d.ts)
- [js/src/base/Exchange.js](js/src/base/Exchange.js)
- [js/src/test/base/test.indexBy.d.ts](js/src/test/base/test.indexBy.d.ts)
- [js/src/test/base/test.indexBy.js](js/src/test/base/test.indexBy.js)
- [js/src/test/base/tests.init.js](js/src/test/base/tests.init.js)
- [js/src/test/tests.d.ts](js/src/test/tests.d.ts)
- [js/src/test/tests.js](js/src/test/tests.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [ts/ccxt.ts](ts/ccxt.ts)
- [wiki/Exchange-Markets-By-Country.md](wiki/Exchange-Markets-By-Country.md)
- [wiki/Exchange-Markets.md](wiki/Exchange-Markets.md)
- [wiki/Install.md](wiki/Install.md)
- [wiki/Manual.md](wiki/Manual.md)
- [wiki/_sidebar.md](wiki/_sidebar.md)
- [wiki/baseSpec.md](wiki/baseSpec.md)
- [wiki/ccxt.pro.manual.md](wiki/ccxt.pro.manual.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the CCXT repository structure, explaining how source code, generated artifacts, and configuration files are organized. It serves as an entry point for understanding the physical layout of the codebase and the role of key directories and files.

For detailed information about specific subsystems:
- Repository directory structure and file purposes: see [Repository File Organization](#13.1)
- Git configuration specifics: see [Git Configuration Files](#13.2)
- Package configuration and content control: see [Package Configuration](#13.3)
- Community and support resources: see [Community and Support](#13.4)
- Licensing and ownership: see [License and Code Ownership](#13.5)
- Version history: see [Changelog and Version History](#13.6)

---

## Top-Level Repository Structure

The CCXT repository follows a clear organizational pattern that separates source code (TypeScript) from generated artifacts (JavaScript, Python, PHP, C#, Go, and Java). This separation is fundamental to the library's multi-language support.

```mermaid
graph TB
    subgraph "Source Space (TypeScript)"
        TS["ts/src/<br/>(Source of Truth)"]
    end

    subgraph "Code Entity Space (Generated Targets)"
        JS["js/src/<br/>(JavaScript/ESM)"]
        PY["python/ccxt/<br/>(Python Package)"]
        PHP["php/<br/>(PHP Namespace)"]
        CS["cs/ccxt/<br/>(C# Namespace)"]
        GO["go/v4/<br/>(Go Module)"]
        JAVA["java/src/<br/>(Java Module)"]
    end
    
    subgraph "Metadata & Build"
        PKG_JSON["package.json"]
        BUILD["build/"]
        DIST["dist/"]
    end
    
    TS -->|"Transpilation Pipeline"| JS
    TS -->|"Transpilation Pipeline"| PY
    TS -->|"Transpilation Pipeline"| PHP
    TS -->|"Transpilation Pipeline"| CS
    TS -->|"Transpilation Pipeline"| GO
    TS -->|"Transpilation Pipeline"| JAVA
    
    JS -->|"Bundling"| DIST
    BUILD -.->|"npm run build"| TS
    PKG_JSON -.->|"Defines Scripts"| BUILD
```

**Sources:** [package.json:8-19](), [package.json:33-125](), [js/ccxt.js:3-5]()

---

## Source Code vs Generated Code

The repository maintains a strict separation between source code and generated code. All exchange implementations are written once in TypeScript and then transpiled to other languages. Base classes are manually maintained for each language to handle platform-specific networking and cryptography.

```mermaid
graph LR
    subgraph "Natural Language Space (Developer Intent)"
        DEV["Developer writes Exchange logic"]
    end

    subgraph "Code Entity Space (Implementation)"
        TS_SRC["ts/src/binance.ts"]
        BASE_EX["js/src/base/Exchange.js"]
        BASE_ERR["js/src/base/errors.js"]
        DIST_BROWSER["dist/ccxt.browser.js"]
    end

    DEV --> TS_SRC
    TS_SRC -->|"build/transpile.ts"| GEN_JS["js/src/binance.js"]
    TS_SRC -->|"build/csharpTranspiler.ts"| GEN_CS["cs/ccxt/binance.cs"]
    
    BASE_EX -.->|"Inherited by"| GEN_JS
    GEN_JS -->|"webpack/rspack"| DIST_BROWSER
```

**Key Principle**: Exchange-specific implementations in `ts/src/` are transpiled, while base classes in each language directory are manually maintained. For example, `js/src/base/Exchange.js` [js/src/base/Exchange.js:58-81]() defines the `BaseExchange` class which all transpiled JavaScript exchanges inherit from.

**Sources:** [js/ccxt.js:3-5](), [js/src/base/Exchange.js:58-81](), [js/src/base/errors.js:1-21](), [package.json:38-47]()

---

## Configuration Files Ecosystem

The repository uses multiple configuration files to control version control behavior, package contents, and build processes.

| File | Purpose | Key Responsibility |
|------|---------|-------------------|
| `package.json` | Node.js metadata | Defines project dependencies, versions, and build scripts like `transpile` and `build` [package.json:1-125]() |
| `package-lock.json` | Dependency lock | Ensures reproducible builds for the JS/TS environment [package-lock.json:1-20]() |
| `README.md` | Entry Point | Provides high-level documentation and exchange support status [README.md:1-35]() |
| `dist/` | Distribution | Contains minified and bundled versions for browsers [dist/ccxt.browser.min.js:1]() |

**Sources:** [package.json:1-125](), [package-lock.json:1-20](), [README.md:1-35](), [dist/ccxt.browser.min.js:1]()

---

## Multi-Language Directory Organization

Each target language has its own directory structure with manually-maintained base classes and transpiled exchange implementations:

*   **JavaScript**: The entry point is `js/ccxt.js`, which exports all exchanges and base classes [js/ccxt.js:34-146]().
*   **TypeScript**: Definitions are provided in `js/ccxt.d.ts` for type safety [js/ccxt.d.ts:1-127]().
*   **C#**: Uses a solution-based structure located in `cs/` with transpilation handled by `build/csharpTranspiler.ts` [package.json:40-42]().
*   **Go**: Module structure located in `go/v4/`, built via `buildGO` script [package.json:52]().
*   **Java**: Located in `java/`, using Gradle for builds and `build/javaTranspiler.ts` for generation [package.json:43-45]().
*   **WebSocket (Pro)**: Real-time implementations reside in `src/pro/` subdirectories, such as `js/src/pro/binance.js` [js/ccxt.js:153]().

**Sources:** [js/ccxt.js:34-156](), [js/ccxt.d.ts:1-127](), [package.json:40-68](), [js/src/base/Exchange.js:24-26]()

---

## Build and CI/CD Supporting Files

The build system is orchestrated via `package.json` scripts that trigger various transpilers located in the `build/` directory.

| Task | Command | Site of Action |
|------|---------|----------------|
| **Full Build** | `npm run build` | Runs transpilation, updates badges, and generates docs [package.json:88]() |
| **Transpilation** | `npm run transpile` | Converts TS to multiple target languages [package.json:88]() |
| **Go Build** | `npm run buildGO` | Compiles Go modules and CLI [package.json:52-53]() |
| **Java Build** | `npm run buildJava` | Compiles Java library via Gradle [package.json:50]() |
| **Browser Bundle** | `npm run bundle` | Generates `dist/ccxt.browser.js` [package.json:97]() |

For more details, see [Build System](#9) and [CI/CD and Release Process](#11).

**Sources:** [package.json:33-125](), [dist/ccxt.browser.js:1-25]()

---

