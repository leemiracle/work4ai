<!-- source: DeepWiki mcp.deepwiki.com · repo sirmalloc/ccstatusline · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/USAGE.md](docs/USAGE.md)
- [eslint.config.js](eslint.config.js)
- [package.json](package.json)
- [screenshots/powerline-flex.png](screenshots/powerline-flex.png)
- [tsconfig.json](tsconfig.json)

</details>



This guide covers the development environment, build system, and workflow for contributing to `ccstatusline`. It focuses on the tools, scripts, and processes used to build, test, and maintain the codebase.

For information about the overall architecture and components, see [Architecture Overview](#3). For details about specific subsystems like the build tools and dependencies, see [Build System](#7.1) and [Dependencies and Tech Stack](#7.2).

## Development Environment Setup

`ccstatusline` uses Bun as the primary runtime and build tool, providing a modern JavaScript/TypeScript development experience. The project requires Node.js 14+ for the final distributed binary but leverages Bun for faster builds and development workflows.

### Prerequisites

- **Bun (v1.0+)**: Primary development runtime, test runner, and build tool [docs/DEVELOPMENT.md:9]().
- **Node.js 14+**: Target runtime environment for the built `dist/ccstatusline.js` binary [docs/DEVELOPMENT.md:11]().
- **Git**: Required for source control and repository status widgets [docs/DEVELOPMENT.md:10]().

### Project Structure

The repository is organized into distinct directories for source code, configuration, and build artifacts:

| Directory | Purpose |
| :--- | :--- |
| `src/tui/` | React/Ink components for the interactive configuration interface [CLAUDE.md:51-57]() |
| `src/widgets/` | Implementations of status line widgets using the `Widget` interface [CLAUDE.md:80-109]() |
| `src/utils/` | Core logic including `renderer.ts`, `config.ts`, and `usage-types.ts` [CLAUDE.md:58-79]() |
| `scripts/` | Build-time utilities like `replace-version.ts` [CLAUDE.md:139]() |
| `dist/` | Bundled Node.js 14+ compatible output [package.json:22]() |

Sources: [docs/DEVELOPMENT.md:100-139](), [CLAUDE.md:46-108](), [package.json:22]()

## Build System Architecture

The build system uses `bun build` for compilation and bundling, targeting Node.js environments. It features a two-step process to ensure version consistency and terminal compatibility.

### Build Pipeline

The build process is orchestrated through Bun scripts defined in `package.json`.

**Build Pipeline Diagram**

```mermaid
flowchart TD
    "SourceCode"["src/ccstatusline.ts"] -- "bun build" --> "Bundle"["dist/ccstatusline.js"]
    "PackageJSON"["package.json"] -- "version" --> "VersionScript"["scripts/replace-version.ts"]
    "Bundle" --> "VersionScript"
    "VersionScript" -- "sed-like replacement" --> "FinalBinary"["dist/ccstatusline.js (Updated)"]
    
    subgraph "QualityGate"["Quality Gate"]
        "Lint"["bun run lint"]
        "Test"["bun test"]
    end
    
    "QualityGate" -- "Pre-requisite" --> "SourceCode"
```

Sources: [CLAUDE.md:137-140](), [package.json:24-38](), [.github/workflows/ci.yml:27-36]()

### Version Injection
The project uses a placeholder replacement system. The source code contains a `__PACKAGE_VERSION__` string which is replaced by the actual version from `package.json` during the `postbuild` phase [package.json:27](), [docs/DEVELOPMENT.md:84]().

## Code Quality and Standards

### Linting and Type Checking
Code quality is enforced using ESLint (Flat Config) and TypeScript's compiler. The command `bun run lint` performs both type checking via `tsc --noEmit` and linting via `eslint` [package.json:34]().

| Tool | Configuration | Purpose |
|------|---------------|---------|
| **ESLint** | `eslint.config.js` | Enforces style, React hooks, and import order [eslint.config.js:1-147]() |
| **TypeScript** | `tsconfig.json` | Strict type checking and environment setup [CLAUDE.md:36](), [tsconfig.json:1-31]() |
| **Vitest** | `package.json` | Unit testing for core logic [package.json:69](), [CLAUDE.md:29]() |

### Dependency Patching
The project includes a critical patch for `ink@6.2.0` to fix backspace key handling (`\x7f`) on macOS terminals. This is applied automatically during `bun install` via `patchedDependencies` [package.json:91-93](), [CLAUDE.md:131-136]().

Sources: [CLAUDE.md:131-136](), [eslint.config.js:27-147](), [package.json:91-93]()

## Development Workflow

### Common Commands

| Task | Command | Description |
|------|---------|-------------|
| **Install** | `bun install` | Installs dependencies and applies patches [CLAUDE.md:15]() |
| **Dev TUI** | `bun run start` | Launches the interactive configuration tool [package.json:25]() |
| **Test Piped** | `bun run example` | Simulates Claude Code input for testing [package.json:28]() |
| **Test** | `bun test` | Runs the Vitest suite covering context, parsing, etc. [CLAUDE.md:29]() |
| **Build** | `bun run build` | Generates the Node-compatible distribution [package.json:26]() |
| **Docs** | `bun run docs` | Generates TypeDoc API documentation [package.json:36]() |

Sources: [CLAUDE.md:13-40](), [docs/DEVELOPMENT.md:24-47]()

### CI/CD Pipeline
The project uses GitHub Actions to validate every push and pull request. The workflow ensures the code passes linting, tests successfully, and builds correctly [.github/workflows/ci.yml:1-36]().

**Entity Mapping: CI to Code**

```mermaid
graph LR
    subgraph "GitHub Actions Workflow"
        "CI_YAML"["ci.yml"]
        "Publish_YAML"["publish.yml"]
    end

    subgraph "Code Execution"
        "CI_YAML" -- "triggers" --> "BunLint"["bun run lint"]
        "CI_YAML" -- "triggers" --> "BunTest"["bun test"]
        "Publish_YAML" -- "triggers" --> "NPMPublish"["npm publish"]
    end

    "BunLint" -- "invokes" --> "ESLintConfig"["eslint.config.js"]
    "BunTest" -- "runs" --> "Vitest"["vitest"]
    "NPMPublish" -- "bundles" --> "DistFolder"["dist/"]
```

Sources: [.github/workflows/ci.yml:8-36](), [.github/workflows/publish.yml:1-36]()

## Technical Reference Links

For deeper dives into specific development topics, see the following child pages:
- [Build System](#7.1) — Detailed Bun configuration, TypeScript compilation, and bundling process.
- [Dependencies and Tech Stack](#7.2) — Breakdown of React/Ink, runtime libraries, and their roles.
- [Terminal Utilities](#7.3) — Cross-platform terminal handling, width detection, and environment utilities.

---

