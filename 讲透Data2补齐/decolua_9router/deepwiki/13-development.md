<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · page 13 Development · fetched 2026-11-22 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [cli/cli.js](cli/cli.js)
- [cli/package.json](cli/package.json)
- [cli/src/cli/utils/launcherProcess.js](cli/src/cli/utils/launcherProcess.js)
- [next.config.mjs](next.config.mjs)
- [open-sse/utils/proxyFetch.js](open-sse/utils/proxyFetch.js)
- [package.json](package.json)
- [tests/unit/cli-launcher-process.test.js](tests/unit/cli-launcher-process.test.js)
- [tests/unit/econnreset-repro.test.js](tests/unit/econnreset-repro.test.js)
- [tests/unit/proxy-keepalive-dead-socket.test.js](tests/unit/proxy-keepalive-dead-socket.test.js)

</details>



This section provides high-level technical guidance for developers extending, modifying, or contributing to 9Router. It outlines the codebase architecture, environment setup, build pipelines, and implementation patterns.

**Scope**: This page is a high-level parent guide. For deep technical details, refer to the child pages:
- [Project Structure](#13.1) — Detailed directory organization, module boundaries between `src/` and `open-sse/`.
- [Development Setup](#13.2) — Local development environment setup, hot reload configuration, instrumentation, and debugging.
- [Adding New Providers](#13.3) — Step-by-step guide for provider registry entries, pricing, capabilities, executors, icons, and format support.
- [Adding Format Translators](#13.4) — Guide for implementing new translation pairs, concerns, and stream state management.
- [Testing](#13.5) — Document the `tests/` suite: unit tests, golden/snapshot tests, and `__baseline__` verification scripts.
- [Building and Packaging](#13.6) — Build process, standalone output tracing, asset copying, native module pruning, and npm CLI packaging.
- [Internationalization](#13.7) — Document the i18n runtime provider, locale constants, public/i18n literals, `LanguageSwitcher`, and translated READMEs.
- [GitBook Documentation Site](#13.8) — Documentation for the `gitbook/` multilingual docs site: `NAV_STRUCTURE`, content pages, language switcher, and deployment.

For deployment configuration (environment variables, Docker), see [Deployment](#12).

---

## Technology Stack

9Router is a full-stack Next.js application designed to run as a local gateway or a containerized service. It uses a standalone build output to minimize production image size and relies on externalized native modules to ensure cross-platform compatibility.

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Framework** | Next.js 16.4.2 | Full-stack framework using App Router [package.json:39]() |
| **Runtime** | Node.js / Bun | Support for standard Node and Bun runtimes [package.json:6-8](), [cli/package.json:36-38]() |
| **Database** | SQLite (Modular) | 3-tier driver fallback (`better-sqlite3`, `sql.js`) [package.json:49-57](), [next.config.mjs:31]() |
| **Routing** | Next Rewrites | Maps `/v1/*`, `/v1beta/*`, and `/codex/*` to internal API routes [next.config.mjs:73-112]() |
| **Dashboard** | React 19.2.4 | Management UI with `zustand` state management and `recharts` [package.json:45-52]() |

Sources: [package.json:1-76](), [next.config.mjs:1-115]()

---

## Architecture & Code Mapping

The following diagrams bridge the natural language space of system features to the code entity space of files and functions across the repository, mapping architectural elements directly to their implementing code entities.

### System Components to Code Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NC["NextJSConfig"]
        CB["CLIBuildScript"]
        CP["CLIPackageManifest"]
        UI["TerminalUIClient"]
    end
    
    subgraph "CodeEntitySpace"
        NextConfig["next.config.mjs:1-115"]
        BuildCli["cli/scripts/build-cli.js:1-21"]
        CliPkg["cli/package.json:1-51"]
        TerminalUI["cli/cli.js:1-199"]
        TestCliBuild["tests/unit/econnreset-repro.test.js:1-163"]
        TestOpenExt["tests/unit/proxy-keepalive-dead-socket.test.js:1-159"]
    end

    NC --> NextConfig
    CB --> BuildCli
    CP --> CliPkg
    UI --> TerminalUI
    NextConfig --> TestOpenExt
    BuildCli --> TestCliBuild
```
Sources: [next.config.mjs:1-115](), [cli/package.json:1-51](), [cli/cli.js:1-199](), [tests/unit/econnreset-repro.test.js:1-162](), [tests/unit/proxy-keepalive-dead-socket.test.js:1-159]()

### Launcher Process to Code Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LP["LauncherProcess"]
        PC["PidRecordController"]
        PF["PortProbeHelper"]
    end
    
    subgraph "CodeEntitySpace"
        LauncherUtil["cli/src/cli/utils/launcherProcess.js:1-187"]
        TestLauncher["tests/unit/cli-launcher-process.test.js:1-187"]
    end

    LP --> LauncherUtil
    PC --> LauncherUtil
    PF --> LauncherUtil
    LauncherUtil --> TestLauncher
```
Sources: [cli/src/cli/utils/launcherProcess.js:1-186](), [tests/unit/cli-launcher-process.test.js:1-187]()

---

## Build & Packaging Pipeline

9Router uses a custom build script to package the Next.js standalone output into a CLI-ready format. This process handles workspace tracing and verifies that required API artifacts and external packages are correctly preserved.

### Build and Packaging Flow
```mermaid
sequenceDiagram
    autonumber
    participant Dev as "Developer"
    participant Script as "cli/package.json"
    participant Next as "next.config.mjs"
    participant Standalone as ".next/standalone"
    participant Artifacts as "tests/unit/cli-launcher-process.test.js"

    Dev->>Script: "npm run build / cli:pack"
    Script->>Next: "Execute Next.js build with workspace tracing"
    Next->>Standalone: "Emit standalone output and server chunks"
    Script->>Standalone: "resolveStandaloneBuild() and copyRecursive()"
    Script->>Artifacts: "Verify CLI build and launcher processes"
    Artifacts-->>Script: "Validation passed for packaged CLI"
```
Sources: [cli/package.json:1-51](), [next.config.mjs:1-115](), [tests/unit/cli-launcher-process.test.js:1-187]()

- **Standalone Output & Externalization**: `next.config.mjs` configures output tracing and flags packages like `open`, `better-sqlite3`, `sql.js`, and `@aws-sdk/credential-providers` as `serverExternalPackages` [next.config.mjs:15-31](). This prevents issues with dynamic imports and absolute path string literals (such as `import.meta.url` resolution on Windows during xAI/Grok token refresh).
- **CLI Packager**: `cli/package.json` and `cli/cli.js` coordinate workspace tasks, execute the Next.js build with tracing options, and merge server build artifacts into the CLI bundle directory [cli/package.json:16-24](), [cli/cli.js:1-199]().
- **Artifact Verification**: Unit tests such as `tests/unit/cli-launcher-process.test.js` ensure process isolation, PID record locking, and proper launcher coordination [tests/unit/cli-launcher-process.test.js:20-68]().

Sources: [next.config.mjs:1-115](), [cli/package.json:1-51](), [cli/cli.js:1-199](), [tests/unit/cli-launcher-process.test.js:1-187]()

---

## Development Guide Sub-Topics

Refer to the child pages for detailed guidance on each sub-topic:

- **Project Structure**: For details on directory organization and module boundaries between `src/` and `open-sse/`, see [Project Structure](#13.1).
- **Development Setup**: For local environment setup, hot reload configuration, and debugging, see [Development Setup](#13.2).
- **Adding New Providers**: For registry entries, pricing schemas, model capabilities, and executors, see [Adding New Providers](#13.3).
- **Adding Format Translators**: For implementation details on translation pairs, concerns, and stream state management, see [Adding Format Translators](#13.4).
- **Testing**: For running unit tests, golden snapshots, and baseline verification scripts, see [Testing](#13.5).
- **Building and Packaging**: For standalone output tracing, asset copying, native module pruning, and npm CLI packaging, see [Building and Packaging](#13.6).
- **Internationalization**: For the i18n runtime provider, locale constants, literals, and the `LanguageSwitcher`, see [Internationalization](#13.7).
- **GitBook Documentation Site**: For multilingual docs site configuration and deployment, see [GitBook Documentation Site](#13.8).

Sources: [package.json:1-76](), [cli/package.json:1-51]()

---

