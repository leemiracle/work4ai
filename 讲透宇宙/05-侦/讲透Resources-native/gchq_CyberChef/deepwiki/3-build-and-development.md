<!-- source: DeepWiki mcp.deepwiki.com · repo gchq/CyberChef · page 3 Build and Development · fetched 2026-11-16 -->

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/workflows/master.yml](.github/workflows/master.yml)
- [.github/workflows/pull_requests.yml](.github/workflows/pull_requests.yml)
- [.github/workflows/releases.yml](.github/workflows/releases.yml)
- [.nvmrc](.nvmrc)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Gruntfile.js](Gruntfile.js)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/config/Categories.json](src/core/config/Categories.json)
- [src/core/config/scripts/newMinorVersion.mjs](src/core/config/scripts/newMinorVersion.mjs)
- [src/core/operations/GetTime.mjs](src/core/operations/GetTime.mjs)
- [src/core/operations/RandomizeColourPalette.mjs](src/core/operations/RandomizeColourPalette.mjs)
- [tests/node/tests/operations.mjs](tests/node/tests/operations.mjs)
- [tests/operations/index.mjs](tests/operations/index.mjs)
- [webpack.config.js](webpack.config.js)

</details>



This document covers CyberChef's build system, development workflow, and deployment processes. It explains how the codebase is compiled from source into deployable artifacts for web browsers, Node.js, and Docker containers. For information about the application architecture and core components, see [Core Architecture](#2). For testing procedures, see [Testing Architecture](#5).

## Build System Architecture

CyberChef uses a multi-layered build system orchestrated by Grunt, with Webpack handling module bundling and Babel providing JavaScript transpilation. The build process supports multiple output targets: web applications, Node.js modules, and standalone packages.

### Build Tool Chain

```mermaid
graph TB
    subgraph "Build_Orchestration"
        Grunt["Grunt_Task_Runner"]
        Scripts["NPM_Scripts"]
    end
    
    subgraph "Compilation_Pipeline"
        Webpack["Webpack_Bundler"]
        Babel["Babel_Transpiler"]
        PostCSS["PostCSS_Processor"]
    end
    
    subgraph "Code_Generation"
        ConfigGen["generateConfig"]
        NodeIndex["generateNodeIndex"]
    end
    
    subgraph "Quality_Tools"
        ESLint["ESLint_Linter"]
        Tests["Test_Runners"]
    end
    
    subgraph "Output_Artifacts"
        WebBuild["Web_Application"]
        NodeBuild["Node.js_Module"]
        StandaloneBuild["Standalone_ZIP"]
        DockerImage["Docker_Image"]
    end
    
    Scripts --> Grunt
    Grunt --> ConfigGen
    Grunt --> Webpack
    Grunt --> ESLint
    
    ConfigGen --> NodeIndex
    
    Webpack --> Babel
    Webpack --> PostCSS
    
    Webpack --> WebBuild
    Webpack --> NodeBuild
    Webpack --> StandaloneBuild
    
    DockerImage --> WebBuild
    
    Grunt --> Tests
    Tests --> WebBuild
```

Sources: [Gruntfile.js:19-58](), [webpack.config.js:40-116](), [package.json:195-212]()

### Core Build Configuration

The build system is configured through several key files:

| File | Purpose | Key Responsibilities |
|------|---------|---------------------|
| `Gruntfile.js` | Main build orchestration | Task definition, workflow coordination [Gruntfile.js:19-58]() |
| `webpack.config.js` | Module bundling configuration | Asset processing, code splitting [webpack.config.js:40-116]() |
| `package.json` | Project configuration | Dependencies, scripts, engine requirements [package.json:1-216]() |

The `Gruntfile.js` defines several primary tasks accessed through npm scripts:

- **`dev`**: A persistent task for development builds with file watching [Gruntfile.js:24-26]().
- **`prod`**: Creates an optimized production-ready build, including linting, zipping, and hashing [Gruntfile.js:28-33]().
- **`node`**: Compiles CyberChef into a single Node.js module [Gruntfile.js:35-39]().
- **`configTests`**: Configures config files in preparation for tests [Gruntfile.js:41-45]().

Sources: [Gruntfile.js:24-59](), [webpack.config.js:40-242](), [package.json:195-212]()

## Development Workflow

### Configuration Generation System

CyberChef employs an automated configuration generation system that scans the operations directory and creates necessary configuration files and module indices. This is critical for maintaining synchronization between operation implementations and the UI/API.

```mermaid
graph LR
    subgraph "Source_Scanning"
        OpFiles["src/core/operations/*.mjs"]
    end
    
    subgraph "Config_Generation"
        ConfigScript["generateConfig"]
        NodeScript["generateNodeIndex"]
    end
    
    subgraph "Generated_Artifacts"
        OpConfig["OperationConfig.json"]
        Categories["Categories.json"]
        OpModules["OpModules.mjs"]
        NodeIndexFile["src/node/index.mjs"]
    end
    
    OpFiles --> ConfigScript
    ConfigScript --> OpConfig
    ConfigScript --> OpModules
    
    OpFiles --> NodeScript
    NodeScript --> NodeIndexFile
    
    Categories --> ConfigScript
```

The configuration generation process runs via `grunt exec` tasks. For example, `exec:generateConfig` and `exec:generateNodeIndex` are standard prerequisites for most build targets [Gruntfile.js:26-45]().

Sources: [Gruntfile.js:24-45](), [src/core/config/Categories.json:1-249]()

### Development Commands

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `npm start` | Start development workflow | `npx grunt dev` [package.json:196]() |
| `npm run build` | Production build | `npx grunt prod` [package.json:197]() |
| `npm test` | Run all tests | `npx grunt configTests` + Node test runners [package.json:200]() |
| `npm run lint` | Code quality check | `npx grunt lint` [package.json:204]() |
| `npm run newop` | Scaffold new operation | `node src/core/config/scripts/newOperation.mjs` [package.json:207]() |

Sources: [package.json:195-212](), [Gruntfile.js:24-59]()

## Module and Dependency Management

### Webpack Configuration Structure

The Webpack configuration handles complex module resolution and asset processing. CyberChef relies on dynamic module loading for operations to keep the initial bundle size manageable.

Key Webpack features:
- **ProvidePlugin**: Polyfills Node.js globals like `Buffer` and `process` for the browser [webpack.config.js:47-56]().
- **Dynamic Entries**: Grunt dynamically identifies module entry points via `listEntryModules()` and updates Webpack config [Gruntfile.js:61-72]().
- **Asset Processing**: Handles WebAssembly (Wasm) and worker scripts for libraries like Tesseract and Node-forge [webpack.config.js:84-104]().
- **Compression**: Generates Gzip and Brotli versions of assets [webpack.config.js:69-83]().

Sources: [webpack.config.js:40-138](), [Gruntfile.js:61-72](), [Gruntfile.js:157-167]()

### Dependency Management

CyberChef has an extensive dependency tree, requiring specific Node.js versions (`>=24 <25`) [package.json:213-215]().

- **Post-install Fixes**: The `postinstall` script runs `fixCryptoApiImports` and `fixSnackbarMarkup` to resolve third-party library issues [package.json:206]().
- **Environment Handling**: Webpack uses `fallback` to provide browser-compatible versions of Node modules like `crypto`, `stream`, and `zlib` [webpack.config.js:122-137]().

Sources: [package.json:96-194](), [package.json:206](), [webpack.config.js:122-137]()

## CI/CD and Deployment

CyberChef uses GitHub Actions for automated validation and deployment. For deep technical details on the pipeline, see [CI/CD and Deployment](#3.2).

### Workflow Implementation Overview

1. **Pull Requests** [.github/workflows/pull_requests.yml:1-75](): Validates changes by running linting, unit tests, a production build, and UI tests using Chrome [pull_requests.yml:48-61]().
2. **Master Branch** [.github/workflows/master.yml:1-73](): Upon merging to master, the site is built, a sitemap is generated [master.yml:45](), and the result is deployed to GitHub Pages [master.yml:65-72]().
3. **Releases** [.github/workflows/releases.yml:1-129](): Triggered by version tags. It publishes the Node.js API to NPM [releases.yml:106-128](), pushes Docker images to GHCR [releases.yml:86-94](), and uploads standalone ZIP artifacts to GitHub [releases.yml:95-104]().

### Docker Deployment

The project provides a Dockerized environment, now using `nginx-unprivileged` for improved security and Kubernetes support [CHANGELOG.md:22](). The container exposes port `8080` [README.md:39]().

Sources: [.github/workflows/pull_requests.yml:1-75](), [.github/workflows/master.yml:1-73](), [.github/workflows/releases.yml:1-129](), [README.md:31-53]()

---

For more detailed information, see the following child pages:
- [Build System and Configuration](#3.1)
- [CI/CD and Deployment](#3.2)

---

