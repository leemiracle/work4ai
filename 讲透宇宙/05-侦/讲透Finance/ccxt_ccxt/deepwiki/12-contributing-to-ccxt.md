<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 12 Contributing to CCXT · fetched 2026-11-12 -->

# Contributing to CCXT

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



This document provides a comprehensive guide for contributing code, documentation, and bug reports to the CCXT library. It covers the essential development workflow, critical rules that must be followed, and the process for submitting contributions.

For detailed information on specific topics, see:
- [Code Style and Standards](#12.1) — Detailed transpiler rules and formatting requirements
- [Pull Request Process](#12.2) — Step-by-step guide for submitting pull requests
- [Issue Reporting Guidelines](#12.3) — How to submit effective bug reports
- [Requesting New Exchange Support](#12.4) — Process for requesting new exchanges

For information about the build system architecture, see [Build System](#9). For testing procedures, see [Testing Framework](#10). For CI/CD workflows, see [CI/CD and Release Process](#11).

---

## Understanding CCXT's Architecture

Before contributing, it is essential to understand that CCXT uses a **single-source transpilation model**. TypeScript serves as the source of truth, and all other language implementations are automatically generated.

### Source vs Generated Files

```mermaid
graph TB
    subgraph "Source Files - Edit These"
        TS["TypeScript Source<br/>ts/src/*.ts"]
        TS_PRO["TypeScript WebSocket<br/>ts/src/pro/*.ts"]
        TS_BASE["TypeScript Base Class<br/>ts/src/base/Exchange.ts"]
    end
    
    subgraph "Generated Files - Do Not Edit"
        JS["JavaScript<br/>js/src/*.js"]
        PY["Python Exchanges<br/>python/ccxt/*.py"]
        PHP["PHP Exchanges<br/>php/*.php"]
        CS["C# Exchanges<br/>cs/ccxt/exchanges/*.cs"]
        GO["Go Exchanges<br/>go/v4/*.go"]
        JAVA["Java Exchanges<br/>java/src/main/java/io/github/ccxt/ccxt/*.java"]
    end
    
    TS -->|tsc| JS
    TS -->|transpile.ts| PY
    TS -->|transpile.ts| PHP
    TS -->|csharpTranspiler.ts| CS
    TS -->|goTranspiler.ts| GO
    TS -->|javaTranspiler.ts| JAVA
    
    style TS fill:#ffffff,stroke:#333,stroke-width:2px
    style TS_PRO fill:#ffffff,stroke:#333,stroke-width:2px
    style TS_BASE fill:#ffffff,stroke:#333,stroke-width:2px
    
    style JS fill:#ffffff,stroke-dasharray: 5 5
    style PY fill:#ffffff,stroke-dasharray: 5 5
    style PHP fill:#ffffff,stroke-dasharray: 5 5
    style CS fill:#ffffff,stroke-dasharray: 5 5
    style GO fill:#ffffff,stroke-dasharray: 5 5
    style JAVA fill:#ffffff,stroke-dasharray: 5 5
```

**Sources:** [package.json:38-63](), [build/goTranspiler.ts:1-20](), [build/csharpTranspiler.ts:1-20](), [build/javaTranspiler.ts:1-20](), [js/src/base/Exchange.js:3-5]()

---

## Critical Rules

These rules are **mandatory** and violations will cause build failures or pull request rejection:

### 1. Make Your Code Unified
**ALL CODE MUST BE UNIFIED** — Changes must work consistently across all supported languages (JavaScript, Python, PHP, C#, Go, Java). This is achieved by adhering to the subset of TypeScript supported by the custom transpilers.

### 2. Configure Git Hooks
Before any push, configure the local hooks to ensure linting and basic checks run:
`git config core.hooksPath .git-templates/hooks`

### 3. Do Not Edit Generated Files
Generated files contain a header warning: `PLEASE DO NOT EDIT THIS FILE, IT IS GENERATED AND WILL BE OVERWRITTEN`. Edit the corresponding `.ts` file in `ts/src/` instead.

**Never commit these files in pull requests:**
- `/js/src/*` (Compiled from TypeScript)
- `/python/ccxt/*.py` (Transpiled)
- `/php/*.php` (Transpiled)
- `/cs/ccxt/exchanges/*.cs` (Transpiled)
- `/go/v4/*.go` (Transpiled)
- `/java/src/main/java/io/github/ccxt/ccxt/*.java` (Transpiled)

**Sources:** [js/src/base/Exchange.js:3-5](), [package.json:88-99]()

### 4. Ensure Build Success
Before submitting, your changes must pass the local build:
`npm run build`

---

## Development Environment Setup

### Required Dependencies

| Dependency | Purpose |
|------------|---------|
| Node.js 18.0+ | Primary build tool and JS runtime [package.json:20-22]() |
| Python 3 | Python testing and environment [README.md:25]() |
| PHP 8.1+ | PHP testing and environment [README.md:25]() |
| .NET | C# compilation and testing [package.json:48-49]() |
| Go 1.20+ | Go compilation and testing [README.md:25]() |
| Java 21+ | Java compilation and testing [README.md:25]() |

**Sources:** [package.json:20-22](), [README.md:25](), [package-lock.json:12-19]()

### Installation Steps

```bash
git clone https://github.com/ccxt/ccxt.git
cd ccxt
npm ci
npm run build
```

---

## Contribution Workflow

```mermaid
graph TD
    START["Start Contributing"] --> FORK["Fork & Clone Repository"]
    FORK --> EDIT["Edit TypeScript Source<br/>ts/src/exchangename.ts"]
    EDIT --> BUILD["Run Build<br/>npm run build"]
    
    BUILD --> BUILD_CHECK{Build Success?}
    BUILD_CHECK -->|No| FIX_SYNTAX["Fix Syntax/Transpiler Errors"]
    FIX_SYNTAX --> EDIT
    BUILD_CHECK -->|Yes| TEST["Run Tests<br/>node run-tests exchangename"]
    
    TEST --> TEST_CHECK{Tests Pass?}
    TEST_CHECK -->|No| FIX_LOGIC["Fix Logic Errors"]
    FIX_LOGIC --> EDIT
    TEST_CHECK -->|Yes| COMMIT["Commit ONLY Source Files"]
    
    COMMIT --> PR["Create Pull Request"]
```

**Sources:** [package.json:88-97](), [README.md:7]()

---

## Code Must Follow Transpiler Rules

The custom transpilers in `build/` use regex-based substitution. Code must be written in a "transpiler-friendly" style.

### Key Transpiler Rules
- **No empty lines inside methods**: This can break the regex parser for method boundaries.
- **Use `this.safe*` methods**: Essential for portable property access across languages.
- **Indentation**: Use 4 spaces.
- **Explicit Semicolons**: Required for C# and PHP transpilation.

**Sources:** [js/src/base/Exchange.js:33-35](), [package.json:38-63]()

---

## Special Considerations

### Market IDs vs Unified Symbols
Always convert unified symbols to exchange-specific IDs before making requests. The `BaseExchange` class provides mapping logic.

### Safe Method Usage
The `BaseExchange` class provides a suite of `safe*` methods to handle the differences in how languages treat missing keys or null values.

| Method | Role |
|--------|------|
| `safeValue` | Safely extract a value from a dictionary [js/src/base/Exchange.js:33]() |
| `safeString` | Safely extract a string [js/src/base/Exchange.js:33]() |
| `safeInteger` | Safely extract an integer [js/src/base/Exchange.js:33]() |
| `safeFloat` | Safely extract a float [js/src/base/Exchange.js:35]() |

**Sources:** [js/src/base/Exchange.js:33-35](), [dist/cjs/src/base/Exchange.js:54-56]()

---

## Testing Your Changes

### Local Testing
You can run tests for a specific exchange. The build system includes scripts for running tests across different language environments.

### Static Tests
CCXT uses static request/response snapshots to verify normalization without hitting live APIs. These are executed via `npm run nyc-coverage` and other test scripts.

**Sources:** [package.json:34-36](), [package.json:90-98]()

---

## CI/CD and Release Process

CCXT uses GitHub Actions to automate the build and release of packages to npm, PyPI, NuGet, Go, and Maven.

- **Automated Commits**: CI workflows transpile the code and can auto-commit results to the repository.
- **Releases**: The release process handles version bumping (current version `4.5.76`) and deployment to package registries.

**Sources:** [package.json:3-5](), [js/ccxt.js:42](), [package.json:51]()

---

