<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTBox-dev/chatGPTBox · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-tests.yml](.github/workflows/pr-tests.yml)
- [.github/workflows/pre-release-build.yml](.github/workflows/pre-release-build.yml)
- [.github/workflows/tagged-release.yml](.github/workflows/tagged-release.yml)
- [.github/workflows/verify-configs.yml](.github/workflows/verify-configs.yml)
- [.nvmrc](.nvmrc)
- [AGENTS.md](AGENTS.md)
- [CURRENT_CHANGE.md](CURRENT_CHANGE.md)
- [build.mjs](build.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides essential information for developers working on the ChatGPTBox browser extension codebase. It covers the development environment setup, build system, project structure, and development workflows.

For architectural overview and component interactions, see [Architecture](#3). For detailed implementation of specific systems, refer to [Core Components](#4) and [AI Service Implementations](#5).

## Development Environment Setup

ChatGPTBox uses a modern JavaScript development stack with Webpack as the build system and supports multiple browser platforms.

### Prerequisites

The project requires Node.js 22 or higher for development and build processes [package.json:4-5](). The build system supports multiple target browsers:

- **Chromium-based browsers**: Chrome, Edge, Opera (Manifest V3) [src/manifest.json]()
- **Firefox**: Standard Firefox extension format (Manifest V2) [src/manifest.v2.json]()
- **Safari**: macOS-specific build with Xcode integration [package.json:8](), [safari/build.sh]()

### Package Management

The project uses npm with a lockfile for dependency management. Key development dependencies include:

| Category | Dependencies |
|----------|-------------|
| Build System | `webpack`, `esbuild`, `babel-loader`, `css-loader`, `sass-loader` |
| Code Quality | `eslint`, `prettier`, `pre-commit` |
| Testing | `c8` (coverage), `jsdom` |
| Bundling | `archiver`, `fs-extra` |

**Sources:** [package.json:1-112](), [package-lock.json:1-92]()

## Build System Architecture

The build system is centered around `build.mjs`, which orchestrates Webpack to produce various browser-specific artifacts.

```mermaid
graph TB
    SRC["src/"]
    BUILD_SCRIPT["build.mjs"]
    WEBPACK["webpack.run()"]
    
    subgraph "Build Targets (build/)"
        CHROMIUM["chromium/ (MV3)"]
        FIREFOX["firefox/ (MV2)"] 
        SAFARI["safari.dmg"]
        CHROMIUM_LITE["chromium-without-katex-and-tiktoken/"]
        FIREFOX_LITE["firefox-without-katex-and-tiktoken/"]
    end
    
    subgraph "Code Entities"
        CS["content-script.js"]
        BG["background.js"]
        POP["popup.js"]
    end
    
    SRC --> BUILD_SCRIPT
    BUILD_SCRIPT --> WEBPACK
    WEBPACK --> CHROMIUM
    WEBPACK --> FIREFOX
    WEBPACK --> SAFARI
    WEBPACK --> CHROMIUM_LITE
    WEBPACK --> FIREFOX_LITE
    
    CHROMIUM --> CS
    CHROMIUM --> BG
    CHROMIUM --> POP
```

The build system provides several npm scripts for different development scenarios:

| Script | Purpose | Environment |
|--------|---------|-------------|
| `npm run dev` | Development build with watch mode [package.json:9]() | Development |
| `npm run build` | Production build for all platforms [package.json:7]() | Production |
| `npm run build:safari` | Safari-specific build with macOS tooling [package.json:8]() | Production |
| `npm run analyze` | Bundle analysis for optimization [package.json:10]() | Development |
| `npm run lint` | Code linting with ESLint [package.json:11]() | Development |
| `npm run pretty` | Code formatting with Prettier [package.json:15]() | Development |

**Sources:** [build.mjs:119-210](), [package.json:6-25](), [AGENTS.md:9-40]()

## Development Workflow

### Code Quality Pipeline

The project implements automated code quality checks through pre-commit hooks defined in `package.json` [package.json:26-30]():

```mermaid
graph LR
    COMMIT["git commit"]
    PRETTIER["prettier --write"]
    STAGE["git add"]
    LINT["eslint"]
    SUCCESS["Commit Success"]
    
    COMMIT --> PRETTIER
    PRETTIER --> STAGE
    STAGE --> LINT
    LINT --> SUCCESS
```

### Build Performance Options

Developers can tune the build process using environment variables in `build.mjs`:
- `BUILD_PARALLEL`: Toggles parallel build of production variants [build.mjs:31]().
- `BUILD_THREAD`: Controls `thread-loader` for Babel parallelism [build.mjs:82]().
- `BUILD_CACHE_COMPRESSION`: Webpack filesystem cache compression settings [build.mjs:42]().

**Sources:** [build.mjs:18-85](), [AGENTS.md:20-39]()

## Release Process

### Automated Release Pipeline

The release process is fully automated through GitHub Actions when version tags (e.g., `v2.6.1`) are pushed or manually triggered.

```mermaid
graph TB
    TAG["git push tag v*"]
    TRIGGER["tagged-release.yml"]
    
    subgraph "Release Steps"
        UPDATE_VERSION["Update manifest versions"]
        GH_RELEASE["gh release create"]
        BUILD_ALL["npm run build"]
        UPLOAD_ASSETS["gh release upload"]
        SUBMIT["npm run release:submit"]
    end
    
    TAG --> TRIGGER
    TRIGGER --> UPDATE_VERSION
    UPDATE_VERSION --> GH_RELEASE
    GH_RELEASE --> BUILD_ALL
    BUILD_ALL --> UPLOAD_ASSETS
    UPLOAD_ASSETS --> SUBMIT
```

### Version Management

Version numbers are automatically synchronized across multiple manifest files during the release workflow:
- `src/manifest.json` (Manifest V3) [.github/workflows/tagged-release.yml:60-67]()
- `src/manifest.v2.json` (Manifest V2) [.github/workflows/tagged-release.yml:68-75]()

**Sources:** [.github/workflows/tagged-release.yml:1-137](), [CURRENT_CHANGE.md:1-26]()

## Testing Infrastructure

The project utilizes a custom test runner setup involving `browser-shim.mjs` to simulate extension environments.

| Component | Description |
|-----------|-------------|
| **Unit Tests** | Located in `tests/`, covering utils, config, and services [package.json:12](). |
| **Coverage** | Managed via `c8`, reporting to `badges/coverage.json` [package.json:13](). |
| **CI Integration** | `pr-tests.yml` runs tests on every pull request [ .github/workflows/pr-tests.yml:1-48](). |

**Sources:** [package.json:12-13](), [.github/workflows/pr-tests.yml:34-48]()

## Detailed Development Guides

For deeper technical details, please refer to the following child pages:

- **[Project Structure and Dependencies](#9.1)**: Details on directory layout, `package.json` dependencies, and module aliasing.
- **[Build System and Release Process](#9.2)**: In-depth look at `build.mjs`, GitHub Action workflows, and store submission scripts.
- **[Testing Infrastructure](#9.3)**: Documentation on writing unit tests, the browser shim, and coverage reporting.

---

