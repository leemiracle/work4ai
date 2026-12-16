<!-- source: DeepWiki mcp.deepwiki.com · repo coder/code-server · page 8 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [.prettierrc.yaml](.prettierrc.yaml)
- [.tours/contributing.tour](.tours/contributing.tour)
- [.tours/start-development.tour](.tours/start-development.tour)
- [ci/dev/doctoc.sh](ci/dev/doctoc.sh)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/MAINTAINING.md](docs/MAINTAINING.md)

</details>



This guide covers the essential information for developers who want to contribute to code-server. Unlike typical Node.js projects, code-server development involves working with the VS Code codebase through a patch-based integration system, a multi-stage build pipeline, and comprehensive testing infrastructure.

This page provides an overview of the development environment and key systems. For step-by-step setup instructions, see [Development Setup](#8.1). For daily development workflows, see [Development Workflow](#8.2). For contribution requirements and guidelines, see [Contributing Guidelines](#8.3).

## Development Environment Architecture

code-server development requires understanding three major systems that interact during the development cycle:

### Development System Components

```mermaid
graph TB
    subgraph "Local Development Environment"
        DevMachine["Developer Machine"]
        
        subgraph "Core Tools"
            Node["node v24.x"]
            Git["git + git-lfs"]
            Quilt["quilt"]
            NPM["npm"]
        end
        
        subgraph "code-server Repository"
            SrcNode["src/node/ TypeScript source"]
            SrcBrowser["src/browser/ Frontend code"]
            Tests["test/ Test suites"]
            CI["ci/ Build scripts"]
        end
        
        subgraph "VS Code Integration"
            VSCodeSubmodule["lib/vscode Git submodule"]
            Patches["patches/*.diff Quilt patches"]
            Series["patches/series Patch order"]
        end
        
        subgraph "Build Outputs"
            Out["out/ Compiled code-server"]
            VSCodeOut["lib/vscode/out-vscode Compiled VS Code"]
            Release["release/ Bundled package"]
        end
        
        subgraph "Testing Tools"
            Jest["Jest Unit tests"]
            Playwright["Playwright E2E tests"]
            Bats["Bats Script tests"]
        end
    end
    
    DevMachine --> Node
    DevMachine --> Git
    DevMachine --> Quilt
    
    NPM --> SrcNode
    NPM --> SrcBrowser
    
    Quilt --> Patches
    Patches --> VSCodeSubmodule
    Series --> Quilt
    
    SrcNode --> Out
    VSCodeSubmodule --> VSCodeOut
    Out --> Release
    VSCodeOut --> Release
    
    Tests --> Jest
    Tests --> Playwright
    Tests --> Bats
```

Sources: [docs/CONTRIBUTING.md:28-54](), [.tours/contributing.tour:6-149]()

## Key Development Systems

### VS Code Patch Management

code-server integrates VS Code as a submodule located at `lib/vscode` and applies modifications using `quilt`-managed patches stored in `patches/`. This approach allows tracking upstream VS Code releases while maintaining code-server-specific features.

The patch system enables:
- **Authentication customization**: Replacing VS Code's built-in authentication with code-server's system [docs/CONTRIBUTING.md:171-174]().
- **Reverse proxy support**: Adding flags for hosting under sub-paths.
- **Port forwarding**: Built-in proxy functionality via `/proxy/` and `/absproxy/` routes [src/node/routes/pathProxy.ts:78]().
- **Marketplace configuration**: Supporting alternative extension marketplaces.
- **Settings persistence**: Using disk-based storage via `SettingsProvider` [src/node/settings.ts:26-29]().

Patches are applied sequentially according to `patches/series`. When updating the VS Code version, developers must pop all patches, update the submodule, and re-apply them, resolving conflicts manually if needed [docs/CONTRIBUTING.md:94-107]().

Sources: [docs/CONTRIBUTING.md:48-49](), [docs/CONTRIBUTING.md:94-107](), [docs/CONTRIBUTING.md:108-121](), [src/node/settings.ts:26-29](), [src/node/routes/pathProxy.ts:78]()

### Build Pipeline

The build process consists of multiple stages orchestrated through npm scripts defined in `package.json`. A full production release requires building both the code-server wrapper and the patched VS Code submodule.

| Stage | Command | Purpose |
|-------|---------|---------|
| VS Code Build | `npm run build:vscode` | Compile VS Code with patches applied [docs/CONTRIBUTING.md:134-134]() |
| code-server Build | `npm run build` | Compile code-server TypeScript source [docs/CONTRIBUTING.md:133-133]() |
| Release Bundle | `npm run release` | Create a bundled package in `./release` [docs/CONTRIBUTING.md:135-135]() |
| Package Creation | `npm run package` | Create `.deb`, `.rpm`, and `.tar.gz` artifacts [docs/CONTRIBUTING.md:161-161]() |

Sources: [docs/CONTRIBUTING.md:122-165]()

### Testing Infrastructure

code-server employs a multi-layered testing strategy [docs/MAINTAINING.md:79-94]():

**Unit Tests**:
- Framework: Jest.
- Target: Individual functions and modules in `src/node/`.
- Execution: `npm run test:unit` [docs/MAINTAINING.md:86-87]().

**Script Tests**:
- Framework: `bats`.
- Target: Shell scripts used for installation and building.
- Execution: `test/scripts` [docs/MAINTAINING.md:88-89]().

**End-to-End Tests**:
- Framework: Playwright.
- Target: Browser-based functionality and workbench interaction.
- Execution: `test/e2e` [docs/MAINTAINING.md:90-91]().

Sources: [docs/CONTRIBUTING.md:16-20](), [docs/CONTRIBUTING.md:52-53](), [docs/MAINTAINING.md:79-94]()

## Repository Structure

The code-server repository is organized into several key areas:

### Directory Layout and Code Entities

```mermaid
graph TD
    Root["/ (Root)"]
    Root --> Src["src/ (Source)"]
    Root --> Lib["lib/ (Dependencies)"]
    Root --> Patches["patches/ (Modifications)"]
    Root --> Ci["ci/ (Scripts)"]
    Root --> Test["test/ (Suites)"]

    Src --> Node["node/ (Backend)"]
    Node --> Entry["entry.ts (Entry Point)"]
    Node --> App["app.ts (Server Setup)"]
    Node --> Routes["routes/ (Express Handlers)"]
    Routes --> Login["login.ts (Auth)"]
    Routes --> VscodeRoute["vscode.ts (VS Code Service)"]

    Lib --> VscodeSub["vscode/ (Submodule)"]
    
    Patches --> Series["series (Patch Order)"]
    
    Test --> Unit["unit/ (Jest)"]
    Test --> E2e["e2e/ (Playwright)"]
```

### Key Files and Their Roles

| File | Purpose |
|------|---------|
| [src/node/entry.ts:66]() | Main entry point; parses CLI and starts the HTTP server. |
| [src/node/cli.ts:28-35]() | Describes all code-server CLI options and parsing logic. |
| [src/node/app.ts:11-15]() | Core HTTP and Web Socket server creation. |
| [src/node/routes/vscode.ts:116-119]() | Serves VS Code HTML and handles workbench websockets. |
| [src/node/vscode.ts:121-124]() | Handles the actual spawning of the VS Code child process. |
| [src/node/settings.ts:26-29]() | Manages reading and writing the code-server settings file. |

Sources: [.tours/contributing.tour:11-125]()

## Development Process Overview

The typical development cycle follows these stages:

### Development Workflow Stages

```mermaid
graph LR
    Setup["1. Setup<br/>Clone & Submodules"] --> Patches["2. Patch<br/>quilt push -a"]
    Patches --> Deps["3. Dependencies<br/>npm install"]
    Deps --> Watch["4. Iteration<br/>npm run watch"]
    Watch --> Test["5. Validation<br/>npm run test"]
    Test --> PR["6. Submit<br/>Signed Commits"]
```

### Common Development Scenarios

**Modifying code-server Source**:
1. Edit files in `src/node/` (Node.js) or `src/browser/` (Frontend) [.tours/contributing.tour:6-8]().
2. Use `npm run watch` to launch a live-reloading instance on `localhost:8080` [docs/CONTRIBUTING.md:73-75]().
3. Note: Building and loading in development mode takes a significant amount of time [docs/CONTRIBUTING.md:84-86]().

**Modifying VS Code Patches**:
1. Use `quilt push` and `quilt pop` to navigate the patch stack [docs/CONTRIBUTING.md:113-113]().
2. Use `quilt add` before modifying a file in `lib/vscode` [docs/CONTRIBUTING.md:115-115]().
3. Use `quilt refresh` to save changes into the `.diff` file [docs/CONTRIBUTING.md:120-120]().
4. Every patch should ideally have an associated E2E test [docs/CONTRIBUTING.md:122-123]().

Sources: [docs/CONTRIBUTING.md:67-79](), [docs/CONTRIBUTING.md:108-123](), [.tours/contributing.tour:6-8]()

## Platform-Specific Considerations

Development requirements vary by operating system due to native module compilation:

### Linux (Ubuntu/Debian)
Requires `build-essential`, `libx11-dev`, `libxkbfile-dev`, and `libsecret-1-dev` for VS Code compatibility [docs/CONTRIBUTING.md:55-62]().

### macOS
Requires Xcode command line tools and specific environment setups for native modules.

### Windows
Requires C++ compiler toolchain and specific handling for path lengths and native modules.

### Termux (Android)
Android is not natively seen as a Linux environment. Developers often use a JS override to pretend the platform is `linux` to allow extension installation.

Sources: [docs/CONTRIBUTING.md:55-62]()

---

