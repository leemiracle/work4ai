<!-- source: DeepWiki mcp.deepwiki.com · repo nextai-translator/nextai-translator · page 7 Build and Release · fetched 2026-11-19 -->

# Build and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/test-build.yaml](.github/workflows/test-build.yaml)
- [.github/workflows/unit-test.yaml](.github/workflows/unit-test.yaml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document describes the build system and release automation for nextai-translator. It covers the build targets (desktop applications, browser extensions, userscripts), the CI/CD pipeline, and the multi-platform release process. For information about setting up the development environment, see [Development Setup](#7.1). For details on the release workflow and distribution channels, see [Release Process](#7.2).

## Build Targets and Outputs

The nextai-translator codebase compiles to several distinct distribution formats from a shared TypeScript/React frontend and Rust/Tauri backend. The build system uses Vite with platform-specific configurations to produce different artifacts.

### Build Target Matrix

| Target | Build Command | Configuration | Output Format | Distribution |
|--------|--------------|---------------|---------------|--------------|
| Desktop (Windows) | `build-tauri` | `vite.config.tauri.ts` | `.exe`, `.msi`, `.nsis` | GitHub Releases, WinGet |
| Desktop (macOS) | `build-tauri` | `vite.config.tauri.ts` | `.dmg`, `.app` | GitHub Releases, Intel + ARM64 |
| Desktop (Linux) | `build-tauri` | `vite.config.tauri.ts` | `.AppImage`, `.deb` | GitHub Releases |
| Browser Extension (Chrome) | `build-browser-extension` | `vite.config.chromium.ts` | `chromium.zip` | Chrome Web Store |
| Browser Extension (Firefox) | `build-browser-extension` | `vite.config.firefox.ts` | `firefox.zip` | Firefox Add-ons |
| Userscript | `build-userscript` | `vite.config.userscript.ts` | `.user.js` | GitHub Releases |
| PopClip Extension | `build-popclip-extension` | `Makefile` | `.popclipextz` | GitHub Releases |
| SnipDo Extension | `build-snipdo-extension` | `Makefile` | `.pbar` | GitHub Releases |

**Sources:** [package.json:9-16](), [Makefile:12-29]()

### Build System Architecture

```mermaid
graph TB
    subgraph "Source Code"
        TS["TypeScript/React Frontend<br/>src/**/*.tsx"]
        Rust["Rust Backend<br/>src-tauri/**/*.rs"]
        Config["Build Configurations"]
    end
    
    subgraph "Build Tools"
        PNPM["pnpm<br/>Package Manager"]
        Vite["Vite<br/>Frontend Bundler"]
        TauriCLI["tauri-cli<br/>Desktop Builder"]
        Cargo["Cargo<br/>Rust Toolchain"]
        Make["Makefile<br/>Build Orchestration"]
    end
    
    subgraph "Build Scripts"
        BuildTauriRenderer["build-tauri-renderer<br/>tsc && vite build"]
        BuildTauri["build-tauri<br/>tauri build"]
        BuildBrowser["build-browser-extension<br/>make build-browser-extension"]
        BuildUserscript["build-userscript<br/>make build-userscript"]
    end
    
    subgraph "Vite Configurations"
        ViteTauri["vite.config.tauri.ts<br/>Desktop target"]
        ViteChromium["vite.config.chromium.ts<br/>Chromium extension"]
        ViteFirefox["vite.config.firefox.ts<br/>Firefox extension"]
    end
    
    subgraph "Output Artifacts"
        TauriDist["dist/tauri/<br/>Compiled frontend"]
        TauriApps["src-tauri/target/release/<br/>Desktop apps"]
        BrowserDist["dist/browser-extension/<br/>chromium.zip, firefox.zip"]
        UserscriptDist["dist/<br/>*.user.js"]
    end
    
    TS --> Vite
    Config --> Vite
    PNPM --> Vite
    
    BuildTauriRenderer --> ViteTauri
    BuildBrowser --> ViteChromium
    BuildBrowser --> ViteFirefox
    
    ViteTauri --> TauriDist
    ViteChromium --> BrowserDist
    ViteFirefox --> BrowserDist
    
    TauriDist --> BuildTauri
    Rust --> BuildTauri
    
    BuildTauri --> TauriCLI
    BuildTauri --> Cargo
    
    TauriCLI --> TauriApps
    
    Make --> BuildUserscript
    BuildUserscript --> UserscriptDist
    
    Make --> BuildBrowser
```

**Diagram: Build System Data Flow**

The build system follows a two-stage process for desktop applications: first, the frontend is compiled with Vite via the `build-tauri-renderer` script, then the Tauri CLI bundles the frontend with the Rust backend via `build-tauri`. Browser extensions and userscripts are built independently using platform-specific Vite configurations managed by a `Makefile`.

**Sources:** [package.json:9-16](), [.github/workflows/release.yaml:82-88](), [.github/workflows/release.yaml:172-193](), [Makefile:12-20]()

## Build Commands and Scripts

The `package.json` file defines all build commands used in development and CI/CD. These scripts orchestrate the various build tools and configurations.

### Core Build Scripts

```mermaid
graph LR
    subgraph "package.json scripts"
        BuildTauriRenderer["build-tauri-renderer<br/>tsc && vite build -c vite.config.tauri.ts"]
        BuildTauri["build-tauri<br/>build-tauri-renderer && tauri build"]
        DevTauri["dev-tauri<br/>tauri dev"]
        BuildBrowser["build-browser-extension<br/>tsc && make build-browser-extension"]
        BuildUserscript["build-userscript<br/>make build-userscript"]
        DevChromium["dev-chromium<br/>vite -c vite.config.chromium.ts"]
        DevFirefox["dev-firefox<br/>vite build -c vite.config.firefox.ts --watch"]
    end
    
    BuildTauri --> BuildTauriRenderer
    BuildTauriRenderer --> TSC["TypeScript Compiler"]
    BuildTauriRenderer --> ViteTauri["Vite Build<br/>Tauri Config"]
    
    BuildBrowser --> TSC2["TypeScript Compiler"]
    BuildBrowser --> MakeBrowser["make build-browser-extension"]
    
    BuildUserscript --> MakeUserscript["make build-userscript"]
```

**Diagram: Build Command Dependencies**

**Sources:** [package.json:7-22]()

### TypeScript Compilation

All build processes begin with TypeScript compilation (`tsc`) to ensure type safety before bundling. The TypeScript compiler checks the entire codebase. Vite handles the actual transpilation and bundling.

**Sources:** [package.json:9](), [package.json:15](), [.github/workflows/lint.yaml:75]()

### Platform-Specific Build Requirements

The build system requires different dependencies based on the target platform:

**Linux (Ubuntu 22.04):**
- GTK 3 development libraries (`libgtk-3-dev`)
- WebKit2GTK (`libwebkit2gtk-4.1-dev` or `4.0`)
- libappindicator3
- X11 development libraries (`libx11-dev`, `libxdo-dev`)
- GStreamer (for media support)

**macOS:**
- Xcode Command Line Tools
- Rust target: `aarch64-apple-darwin` (for Apple Silicon) and `x86_64-apple-darwin`

**Windows:**
- MSVC toolchain (included with Rust)
- Windows SDK

**Sources:** [.github/workflows/release.yaml:140-145](), [.github/workflows/release.yaml:147-150](), [.github/workflows/test-build.yaml:31-40]()

## CI/CD Pipeline Architecture

The project uses GitHub Actions for continuous integration and automated releases. The pipeline consists of several workflows that run on different triggers.

### GitHub Actions Workflows

```mermaid
graph TB
    subgraph "Triggers"
        PushMain["Push to main"]
        PullRequest["Pull Request"]
        TagPush["Tag Push<br/>v*.*.*"]
        ManualDispatch["Manual Dispatch"]
    end
    
    subgraph "Workflows"
        Lint[".github/workflows/lint.yaml<br/>Code Quality Checks"]
        UnitTest[".github/workflows/unit-test.yaml<br/>Test Execution"]
        TestBuild[".github/workflows/test-build.yaml<br/>Test Builds"]
        Release[".github/workflows/release.yaml<br/>Production Release"]
        Playwright[".github/workflows/playwright.yml<br/>E2E Tests"]
    end
    
    subgraph "Lint Jobs"
        TyposCheck["typos-check<br/>Spell checking"]
        Clippy["clippy<br/>Rust linting"]
        Rustfmt["rustfmt<br/>Rust formatting"]
        ESLint["eslint<br/>TS/React linting"]
    end
    
    subgraph "Release Jobs"
        CreateRelease["create-release<br/>Draft GitHub Release"]
        BuildTauriRenderer["build-tauri-renderer<br/>Compile frontend"]
        BuildTauri["build-tauri<br/>Build desktop apps"]
        BuildClipExt["build-clip-extension<br/>PopClip/SnipDo"]
        BuildBrowserExt["build-browser-extension<br/>Chrome/Firefox/Userscript"]
        PublishRelease["publish-release<br/>Publish release"]
    end
    
    PushMain --> Lint
    PushMain --> UnitTest
    PullRequest --> Lint
    PullRequest --> UnitTest
    TagPush --> Release
    ManualDispatch --> TestBuild
    
    Lint --> TyposCheck
    Lint --> Clippy
    Lint --> Rustfmt
    Lint --> ESLint
    
    Release --> CreateRelease
    CreateRelease --> BuildTauriRenderer
    CreateRelease --> BuildClipExt
    CreateRelease --> BuildBrowserExt
    
    BuildTauriRenderer --> BuildTauri
    
    BuildTauri --> PublishRelease
    BuildClipExt --> PublishRelease
    BuildBrowserExt --> PublishRelease
```

**Diagram: CI/CD Workflow Architecture**

**Sources:** [.github/workflows/lint.yaml:1-78](), [.github/workflows/unit-test.yaml:1-31](), [.github/workflows/test-build.yaml:1-93](), [.github/workflows/release.yaml:1-341](), [.github/workflows/playwright.yml:1-37]()

### Lint Workflow

The lint workflow ensures code quality through four parallel checks:

1. **Typos Check**: Uses `crate-ci/typos` to detect spelling errors in source code and documentation.
2. **Clippy**: Rust linter that catches common mistakes and enforces best practices in `src-tauri`.
3. **Rustfmt**: Ensures consistent Rust code formatting.
4. **ESLint**: Lints TypeScript/React code and runs type checks via `pnpm tsc`.

**Sources:** [.github/workflows/lint.yaml:12-78]()

### Unit and E2E Test Workflows

- **Unit Test**: Runs the project's test suite using Vitest via `pnpm test`.
- **Playwright Tests**: Executes end-to-end tests for the browser extension target. It builds the Chromium extension and runs tests against it.

**Sources:** [.github/workflows/unit-test.yaml:12-31](), [.github/workflows/playwright.yml:30-37]()

## Release Process

The release process is triggered by pushing a version tag matching the pattern `v*.*.*`. The workflow creates a draft release, builds all artifacts in parallel, and publishes them.

### Release Workflow Jobs

The `release.yaml` workflow uses a matrix strategy for desktop builds to handle multiple operating systems and architectures simultaneously.

**Platform Matrix:**

| OS | Architecture | Rust Target |
|----|--------------|-------------|
| `ubuntu-latest` | x86_64 | `x86_64-unknown-linux-gnu` |
| `macos-latest` | x86_64 | `x86_64-apple-darwin` |
| `macos-latest` | aarch64 | `aarch64-apple-darwin` |
| `windows-latest` | x86_64 | `x86_64-pc-windows-msvc` |

**Sources:** [.github/workflows/release.yaml:97-110]()

### Build and Versioning

1. **Version Synchronization**: The workflow updates version strings in `tauri.conf.json` and `package.json` using `make change-version change-package-version`.
2. **Frontend Compilation**: `build-tauri-renderer` generates the static assets in `dist/tauri/`.
3. **Desktop Bundling**: `tauri-action` consumes the renderer assets and compiles the Rust backend into native binaries.
4. **Extension Packaging**: The `Makefile` orchestrates the creation of `.popclipextz` and `.pbar` files by zipping extension source directories.

**Sources:** [.github/workflows/release.yaml:76-83](), [.github/workflows/release.yaml:155-180](), [Makefile:6-29]()

## Build Environment Requirements

### Tool Versions

| Tool | CI Version | Purpose |
|------|---------|---------|
| pnpm | 8.6.0 | Package manager (CI) |
| Node.js | 18 | JavaScript runtime |
| Rust | nightly | Tauri backend compilation |
| Tauri CLI | 2.8.4 | Desktop app builder |

**Sources:** [.github/workflows/release.yaml:54-68](), [.github/workflows/release.yaml:163](), [package.json:5]()

For more details on setting up these tools locally, see [Development Setup](#7.1). For a deep dive into the GitHub Actions pipeline steps, see [Release Process](#7.2).

---

