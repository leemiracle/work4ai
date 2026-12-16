<!-- source: DeepWiki mcp.deepwiki.com · repo lutzroeder/netron · page 6 Build and Deployment System · fetched 2026-11-19 -->

# Build and Deployment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package-lock.json](package-lock.json)
- [package.js](package.js)
- [package.json](package.json)

</details>



This document describes Netron's comprehensive build and deployment infrastructure, which orchestrates multi-platform builds, automated testing, and publication across various distribution channels. The system handles desktop applications (Electron), web deployments, Python packages, and integration with package managers like Homebrew and Windows Package Manager.

For information about testing frameworks and validation processes, see [Testing System](#7).

## Build Orchestration Architecture

Netron's build system is centered around a custom Node.js orchestration script that coordinates all build, test, and deployment activities. The system supports multiple target platforms and deployment channels through a unified interface.

```mermaid
graph TB
    subgraph "Entry Points"
        PACKAGE_JSON["package.json<br/>NPM Scripts"]
        PACKAGE_JS["package.js<br/>Main Orchestrator"]
        MAKEFILE["Makefile<br/>Build Targets"]
    end
    
    subgraph "Build Targets"
        BUILD_WEB["build('web')<br/>Static Web App"]
        BUILD_ELECTRON["build('electron')<br/>Desktop Apps"]
        BUILD_PYTHON["build('python')<br/>PyPI Package"]
    end
    
    subgraph "Publishing Channels"
        PUB_WEB["publish('web')<br/>GitHub Pages"]
        PUB_ELECTRON["publish('electron')<br/>App Stores"]
        PUB_PYTHON["publish('python')<br/>PyPI"]
        PUB_CASK["publish('cask')<br/>Homebrew"]
        PUB_WINGET["publish('winget')<br/>Windows Package Manager"]
    end
    
    subgraph "Development Tools"
        LINT["lint()<br/>ESLint + Ruff"]
        TEST["test()<br/>Playwright + Models"]
        UPDATE["update()<br/>Dependencies + Schemas"]
        ANALYZE["analyze()<br/>CodeQL Security"]
    end
    
    PACKAGE_JSON --> PACKAGE_JS
    PACKAGE_JS --> BUILD_WEB
    PACKAGE_JS --> BUILD_ELECTRON
    PACKAGE_JS --> BUILD_PYTHON
    
    PACKAGE_JS --> PUB_WEB
    PACKAGE_JS --> PUB_ELECTRON
    PACKAGE_JS --> PUB_PYTHON
    PACKAGE_JS --> PUB_CASK
    PACKAGE_JS --> PUB_WINGET
    
    PACKAGE_JS --> LINT
    PACKAGE_JS --> TEST
    PACKAGE_JS --> UPDATE
    PACKAGE_JS --> ANALYZE
```

Sources: [package.json:16-32](), [package.js:247-312](), [package.js:314-505]()

## Build Process Components

The build system implements distinct build processes for each deployment target, with specialized handling for web applications, desktop applications, and Python packages.

### Web Application Build

The web build process creates a static application suitable for deployment to GitHub Pages or other web hosting services.

```mermaid
flowchart TD
    START["build('web')"] --> CLEAN["rm('dist/web')"]
    CLEAN --> MKDIR["mkdir('dist/web')"]
    MKDIR --> COPY["copy(source, dist/web)<br/>Filter: html,css,js,json,ico,png"]
    COPY --> REMOVE["Remove: app.js, node.js, desktop.mjs"]
    REMOVE --> UPDATE_HTML["Update index.html<br/>version + date metadata"]
    UPDATE_HTML --> COMPLETE["Web Build Complete"]
```

Sources: [package.js:249-270]()

### Desktop Application Build  

The desktop build leverages Electron Builder to create native applications for multiple platforms and architectures.

```mermaid
flowchart TD
    START["build('electron')"] --> INSTALL_DEPS["npx electron-builder install-app-deps"]
    INSTALL_DEPS --> PLATFORM_DECISION{"Platform Target?"}
    
    PLATFORM_DECISION -->|mac| MAC["npx electron-builder --mac --universal<br/>--publish never -c.mac.identity=null"]
    PLATFORM_DECISION -->|windows| WIN["npx electron-builder --win --x64 --arm64<br/>--publish never"]
    PLATFORM_DECISION -->|linux appimage| LINUX_APP["npx electron-builder --linux appimage --x64<br/>--publish never"]
    PLATFORM_DECISION -->|linux snap| LINUX_SNAP["npx electron-builder --linux snap --x64<br/>--publish never"]
    PLATFORM_DECISION -->|all| ALL_PLATFORMS["Execute all platform builds sequentially"]
    
    MAC --> COMPLETE["Electron Build Complete"]
    WIN --> COMPLETE
    LINUX_APP --> COMPLETE
    LINUX_SNAP --> COMPLETE
    ALL_PLATFORMS --> COMPLETE
```

Sources: [package.js:272-291]()

### Python Package Build

The Python build process creates wheel packages for PyPI distribution, with optional local installation.

```mermaid
flowchart TD
    START["build('python')"] --> PYTHON_BUILD["python package.py build version"]
    PYTHON_BUILD --> INSTALL_TOOLS["python -m pip install build wheel"]
    INSTALL_TOOLS --> BUILD_WHEEL["python -m build --wheel<br/>--outdir dist/pypi dist/pypi"]
    BUILD_WHEEL --> CHECK_INSTALL{"install flag?"}
    CHECK_INSTALL -->|yes| LOCAL_INSTALL["python -m pip install<br/>--force-reinstall dist/pypi/*.whl"]
    CHECK_INSTALL -->|no| COMPLETE["Python Build Complete"]
    LOCAL_INSTALL --> COMPLETE
```

Sources: [package.js:292-301]()

## Publishing and Distribution

The publishing system automates deployment to multiple distribution channels, each with specialized workflows for their respective platforms.

### Distribution Channel Matrix

| Target | Command | Destination | Authentication |
|--------|---------|-------------|----------------|
| Web | `publish('web')` | GitHub Pages | `GITHUB_TOKEN` |
| Desktop | `publish('electron')` | App Stores | Electron Builder Config |
| Python | `publish('python')` | PyPI | Twine Config |
| Homebrew | `publish('cask')` | homebrew-cask | `GITHUB_TOKEN` |
| Windows | `publish('winget')` | winget-pkgs | `WINGET_TOKEN` |

Sources: [package.js:314-505]()

### Package Manager Integration Flow

The system includes sophisticated integration with external package managers through automated pull request workflows.

```mermaid
sequenceDiagram
    participant PJS as "package.js"
    participant GH as "GitHub API"
    participant FORK as "Forked Repository"
    participant UPSTREAM as "Upstream Repository"
    
    Note over PJS,UPSTREAM: Homebrew Cask Example
    
    PJS->>GH: fork('Homebrew', 'homebrew-cask')
    GH->>FORK: Create fork repository
    PJS->>FORK: git clone forked repo
    PJS->>PJS: hash(release_url, 'sha256')
    PJS->>FORK: Generate netron.rb manifest
    PJS->>FORK: git commit + push changes
    PJS->>GH: pullrequest() to upstream
    GH->>UPSTREAM: Create pull request
    PJS->>PJS: rm('dist/homebrew-cask')
```

Sources: [package.js:351-393](), [package.js:394-492](), [package.js:160-194]()

## Development Workflow Integration

The build system provides comprehensive development tools including linting, testing, dependency management, and security analysis.

### Quality Assurance Pipeline

```mermaid
graph TB
    subgraph "Code Quality"
        ESLINT["npx eslint --cache"]
        RUFF["python -m ruff check"]
    end
    
    subgraph "Testing"
        PLAYWRIGHT_DESKTOP["playwright test --project=desktop"]
        PLAYWRIGHT_BROWSER["playwright test --project=browser"]
        MODEL_VALIDATION["node test/models.js"]
    end
    
    subgraph "Security Analysis"
        CODEQL_DB["codeql database create"]
        CODEQL_ANALYZE["codeql database analyze"]
    end
    
    subgraph "Dependency Management"
        NPM_UPDATE["npm install package@latest"]
        SCHEMA_UPDATE["tools/*/schema"]
        METADATA_UPDATE["tools/*/metadata"]
    end
    
    LINT_CMD["lint()"] --> ESLINT
    LINT_CMD --> RUFF
    
    TEST_CMD["test()"] --> PLAYWRIGHT_DESKTOP
    TEST_CMD --> PLAYWRIGHT_BROWSER
    TEST_CMD --> MODEL_VALIDATION
    
    ANALYZE_CMD["analyze()"] --> CODEQL_DB
    CODEQL_DB --> CODEQL_ANALYZE
    
    UPDATE_CMD["update()"] --> NPM_UPDATE
    UPDATE_CMD --> SCHEMA_UPDATE
    UPDATE_CMD --> METADATA_UPDATE
```

Sources: [package.js:507-513](), [package.js:515-544](), [package.js:672-683](), [package.js:557-605]()

## Script Interface and Commands

The build system exposes its functionality through both npm scripts and direct invocation patterns.

### NPM Script Mappings

The `package.json` defines standardized npm scripts that delegate to the main orchestrator:

```mermaid
graph LR
    subgraph "NPM Scripts (package.json)"
        NPM_START["npm start"]
        NPM_BUILD["npm run build"]
        NPM_TEST["npm test"]
        NPM_LINT["npm run lint"]
    end
    
    subgraph "Package.js Commands"
        PKG_START["node package.js start"]
        PKG_BUILD["node package.js build"]
        PKG_TEST["node package.js test"]
        PKG_LINT["node package.js lint"]
    end
    
    NPM_START --> PKG_START
    NPM_BUILD --> PKG_BUILD
    NPM_TEST --> PKG_TEST
    NPM_LINT --> PKG_LINT
```

### Command Execution Flow

The main orchestrator implements a command dispatcher pattern that handles task execution with error handling and environment setup:

```mermaid
flowchart TD
    MAIN["main()"] --> LOAD["load()<br/>Parse package.json"]
    LOAD --> READ_TASK["read()<br/>Get command argument"]
    READ_TASK --> DISPATCH{"Task Dispatcher"}
    
    DISPATCH -->|start| TASK_START["start()"]
    DISPATCH -->|build| TASK_BUILD["build()"]
    DISPATCH -->|publish| TASK_PUBLISH["publish()"]
    DISPATCH -->|test| TASK_TEST["test()"]
    DISPATCH -->|lint| TASK_LINT["lint()"]
    DISPATCH -->|update| TASK_UPDATE["update()"]
    
    TASK_START --> INSTALL["install()"]
    INSTALL --> ELECTRON_START["npx electron ."]
    
    DISPATCH -->|unknown| ERROR["throw Error"]
    ERROR --> EXIT["process.exit(1)"]
```

Sources: [package.js:708-738](), [package.js:26-30](), [package.js:11-16]()

## Build Configuration and Dependencies

The system manages complex dependency relationships and build configurations across multiple platforms and environments.

### Key Dependencies and Tools

| Category | Tools | Purpose |
|----------|--------|---------|
| Build | `electron-builder`, `electron` | Desktop app packaging |
| Testing | `@playwright/test` | UI and integration testing |
| Code Quality | `eslint`, `ruff` | JavaScript and Python linting |
| Security | `@electron/notarize` | macOS app notarization |
| Packaging | `electron-updater` | Auto-update functionality |

Sources: [package.json:33-42]()

The build system represents a sophisticated multi-target build and deployment infrastructure that automates the entire software delivery lifecycle for Netron across web, desktop, and Python package distributions.

---

