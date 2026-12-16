<!-- source: DeepWiki mcp.deepwiki.com · repo web-infra-dev/midscene · page 3 Monorepo Structure and Package Organization · fetched 2026-11-13 -->

# Monorepo Structure and Package Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/android-playground/package.json](apps/android-playground/package.json)
- [apps/android-playground/rsbuild.config.ts](apps/android-playground/rsbuild.config.ts)
- [apps/chrome-extension/package.json](apps/chrome-extension/package.json)
- [apps/chrome-extension/rsbuild.config.ts](apps/chrome-extension/rsbuild.config.ts)
- [apps/chrome-extension/static/manifest.json](apps/chrome-extension/static/manifest.json)
- [apps/playground/package.json](apps/playground/package.json)
- [apps/playground/rsbuild.config.ts](apps/playground/rsbuild.config.ts)
- [apps/recorder-form/package.json](apps/recorder-form/package.json)
- [apps/recorder-form/rsbuild.config.ts](apps/recorder-form/rsbuild.config.ts)
- [apps/report/package.json](apps/report/package.json)
- [apps/report/rsbuild.config.ts](apps/report/rsbuild.config.ts)
- [apps/site/docs/en/awesome-midscene.md](apps/site/docs/en/awesome-midscene.md)
- [apps/site/docs/en/changelog.mdx](apps/site/docs/en/changelog.mdx)
- [apps/site/docs/en/index.mdx](apps/site/docs/en/index.mdx)
- [apps/site/docs/zh/awesome-midscene.md](apps/site/docs/zh/awesome-midscene.md)
- [apps/site/docs/zh/changelog.mdx](apps/site/docs/zh/changelog.mdx)
- [apps/site/docs/zh/index.mdx](apps/site/docs/zh/index.mdx)
- [apps/site/package.json](apps/site/package.json)
- [apps/site/rspress.config.ts](apps/site/rspress.config.ts)
- [apps/site/rstest.config.ts](apps/site/rstest.config.ts)
- [apps/site/scripts/github-stars.ts](apps/site/scripts/github-stars.ts)
- [apps/site/tests/github-stars.test.ts](apps/site/tests/github-stars.test.ts)
- [biome.json](biome.json)
- [package.json](package.json)
- [packages/android-playground/package.json](packages/android-playground/package.json)
- [packages/android-playground/rstest.config.ts](packages/android-playground/rstest.config.ts)
- [packages/android/package.json](packages/android/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/tests/unit-test/process-cache-config.test.ts](packages/cli/tests/unit-test/process-cache-config.test.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/rslib.config.ts](packages/core/rslib.config.ts)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/shared/src/index.ts](packages/shared/src/index.ts)
- [packages/visualizer/package.json](packages/visualizer/package.json)
- [packages/web-integration/package.json](packages/web-integration/package.json)
- [packages/web-integration/tests/unit-test/playwright-ai-fixture-cache.test.ts](packages/web-integration/tests/unit-test/playwright-ai-fixture-cache.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>





This document describes the physical organization of the Midscene codebase as a pnpm-based monorepo. It covers the workspace structure, package categorization, dependency relationships, and build configurations.

## Purpose and Scope

The Midscene codebase is organized as a monorepo containing all packages, applications, and tools required to deliver AI-driven UI automation across multiple platforms. This document explains:

- Physical package layout in the `packages/` and `apps/` directories.
- Package categorization by architectural layer (foundation, platform SDKs, tools).
- Dependency relationships between packages.
- Build system configuration and module export patterns.
- Workspace management with pnpm and Nx.

## Workspace Structure

The repository uses pnpm workspaces with the following top-level organization:

```mermaid
graph TB
    root["midscene (root)"]
    
    subgraph "packages/"
        shared["@midscene/shared"]
        core["@midscene/core"]
        web["@midscene/web"]
        android["@midscene/android"]
        ios["@midscene/ios"]
        computer["@midscene/computer"]
        harmony["@midscene/harmony"]
        cli["@midscene/cli"]
        visualizer["@midscene/visualizer"]
        playground["@midscene/playground"]
        recorder["@midscene/recorder-ui"]
        webdriver["@midscene/webdriver"]
    end
    
    subgraph "apps/"
        chrome_ext["chrome-extension"]
        android_pg["android-playground"]
        ios_pg["ios-playground"]
        computer_pg["computer-playground"]
        harmony_pg["harmony-playground"]
        site["site"]
        studio["studio (Electron)"]
    end
    
    root --> packages
    root --> apps
    
    style shared stroke-dasharray: 5 5
    style core stroke-width:4px
```

**Sources:** [package.json:1-77](), [packages/web-integration/package.json:109-122](), [packages/cli/package.json:21-33](), [packages/android/package.json:44-46]()

## Package Categories and Architectural Layers

Packages are organized into distinct architectural layers with clear dependency directions. The system flows from low-level shared utilities up to platform-specific implementations and user-facing tools.

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between the natural language concepts used in the documentation and the actual code entities within the monorepo structure.

```mermaid
graph LR
    subgraph "Natural Language Space"
        intent["Automation Intent"]
        plan["Action Planning"]
        execute["Platform Execution"]
    end

    subgraph "Code Entity Space"
        Agent["class Agent (@midscene/core/agent)"]
        TaskExecutor["class TaskExecutor (@midscene/core)"]
        AbstractInterface["abstract class AbstractInterface (@midscene/core/device)"]
        
        WebPage["class Page (@midscene/web)"]
        AndroidDev["class AndroidDevice (@midscene/android)"]
        IOSDev["class IOSDevice (@midscene/ios)"]
        ComputerDev["class ComputerDevice (@midscene/computer)"]
        HarmonyDev["class HarmonyDevice (@midscene/harmony)"]
    end

    intent --> Agent
    plan --> TaskExecutor
    execute --> AbstractInterface
    AbstractInterface -.-> WebPage
    AbstractInterface -.-> AndroidDev
    AbstractInterface -.-> IOSDev
    AbstractInterface -.-> ComputerDev
    AbstractInterface -.-> HarmonyDev
```

**Sources:** [packages/core/package.json:32-36](), [packages/core/package.json:47-51](), [packages/web-integration/package.json:78-82](), [packages/android/package.json:44-46]()

### Dependency Graph

The dependency flow is strictly unidirectional, ensuring the core engine remains platform-agnostic while SDKs provide the necessary implementations for the `AbstractInterface`.

```mermaid
graph TB
    subgraph "Foundation Layer"
        shared["@midscene/shared<br/>constants, types, utils<br/>image processing"]
        core["@midscene/core<br/>Agent, AI models, task execution<br/>device abstractions, YAML system"]
    end
    
    subgraph "Platform SDK Layer"
        web["@midscene/web<br/>Puppeteer, Playwright<br/>Bridge Mode, Chrome Extension"]
        android["@midscene/android<br/>ADB, Scrcpy<br/>AndroidDevice"]
        ios["@midscene/ios<br/>WebDriverAgent integration<br/>IOSDevice"]
        computer["@midscene/computer<br/>Desktop automation"]
        harmony["@midscene/harmony<br/>HDC, HarmonyDevice"]
    end
    
    subgraph "CLI and Orchestration"
        cli["@midscene/cli<br/>YAML runner<br/>cross-platform CLI"]
    end
    
    subgraph "Support Tools"
        visualizer["@midscene/visualizer<br/>report viewer"]
        playground["@midscene/playground<br/>UI components for playgrounds"]
        recorder["@midscene/recorder-ui<br/>Action recording logic"]
    end
    
    subgraph "User Applications"
        chrome["apps/chrome-extension"]
        android_pg["apps/android-playground"]
        ios_pg["apps/ios-playground"]
        computer_pg["apps/computer-playground"]
        harmony_pg["apps/harmony-playground"]
        site["apps/site"]
    end
    
    core --> shared

    web --> core
    web --> shared
    android --> core
    android --> shared
    ios --> core
    ios --> shared
    computer --> core
    computer --> shared
    harmony --> core
    harmony --> shared
    
    cli --> web
    cli --> android
    cli --> ios
    cli --> computer
    cli --> harmony
    cli --> core
    cli --> shared
    
    visualizer --> core
    visualizer --> shared
    visualizer --> web
    visualizer --> playground
    
    playground --> shared
    recorder --> shared
    
    android_pg --> android
    android_pg --> core
    android_pg --> playground
    android_pg --> shared

    chrome --> web
    chrome --> visualizer
    chrome --> recorder
    chrome --> core
    chrome --> shared
    chrome --> playground
```

**Sources:** [packages/web-integration/package.json:109-112](), [packages/core/package.json:92-93](), [packages/cli/package.json:21-28](), [packages/android/package.json:44-46](), [packages/visualizer/package.json:63-72](), [packages/android-playground/package.json:35-40]()

## Foundation Layer Packages

### @midscene/shared

The `@midscene/shared` package provides common utilities and types used across all other packages. It is designed to be environment-agnostic where possible.

| Export Path | Purpose |
|-------------|---------|
| `.` | Main exports: types, utilities, constants [packages/shared/package.json:10-14]() |
| `./constants` | Shared constants (model names, defaults) [packages/shared/package.json:15-19]() |
| `./extractor` | Element extraction utilities [packages/shared/package.json:20-24]() |
| `./img` | Image processing utilities [packages/shared/package.json:25-29]() |
| `./node` | Node.js-specific utilities [packages/shared/package.json:30-34]() |
| `./types` | TypeScript type definitions [packages/shared/package.json:35-39]() |
| `./env` | Environment variable management [packages/shared/package.json:40-44]() |
| `./agent-tools` | Tools for AI agent orchestration [packages/shared/package.json:60-64]() |
| `./cli` | CLI related utilities [packages/shared/package.json:70-74]() |
| `./recorder` | Action recording utilities [packages/shared/package.json:75-79]() |
| `./logger` | Logging infrastructure [packages/shared/package.json:80-84]() |

**Key Dependencies:**
- `@silvia-odwyer/photon`: Image processing [packages/shared/package.json:103]()
- `sharp`: High-performance image operations [packages/shared/package.json:106]()
- `debug`: Debug logging [packages/shared/package.json:104]()
- `zod`: Schema validation [packages/shared/package.json:109]()

**Sources:** [packages/shared/package.json:1-127]()

### @midscene/core

The `@midscene/core` package contains the AI automation engine, agent orchestration, and device abstractions.

| Export Path | Purpose |
|-------------|---------|
| `.` | Main exports: Agent, task execution [packages/core/package.json:12-16]() |
| `./ai-model` | AI model integration layer [packages/core/package.json:22-26]() |
| `./tree` | Element tree structures [packages/core/package.json:27-31]() |
| `./device` | Device abstraction interfaces [packages/core/package.json:32-36]() |
| `./agent` | Agent class and orchestration [packages/core/package.json:47-51]() |
| `./yaml` | YAML script parsing and execution [packages/core/package.json:52-56]() |
| `./report` | Report generation [packages/core/package.json:57-61]() |
| `./skill` | AI Skill definitions and management [packages/core/package.json:62-66]() |

**Key Dependencies:**
- `@midscene/shared` (workspace): Shared utilities [packages/core/package.json:93]()
- `openai`: OpenAI SDK for model calls [packages/core/package.json:102]()
- `@ui-tars/action-parser`: UI-TARS action parsing [packages/core/package.json:94]()
- `js-yaml`: YAML parsing [packages/core/package.json:98]()
- `jsonrepair`: JSON repair for model outputs [packages/core/package.json:99]()

**Sources:** [packages/core/package.json:1-126]()

## Platform SDK Packages

Each platform SDK implements the device contract from `@midscene/core` and provides platform-specific automation capabilities.

### @midscene/web

The web platform package provides browser automation through multiple integration modes (Puppeteer, Playwright, Bridge Mode).

| Export Path | Purpose |
|-------------|---------|
| `.` | Main exports: Web Agent and common utilities [packages/web-integration/package.json:18-22]() |
| `./bridge-mode` | Bridge mode server implementation [packages/web-integration/package.json:23-27]() |
| `./puppeteer` | Puppeteer-specific integration [packages/web-integration/package.json:43-47]() |
| `./playwright` | Playwright-specific integration [packages/web-integration/package.json:53-57]() |
| `./chrome-extension` | Chrome Extension bridge [packages/web-integration/package.json:68-72]() |
| `./yaml` | YAML execution for web [packages/web-integration/package.json:73-77]() |

**Binary Exports:**
- `midscene-web`: Web CLI entry point [packages/web-integration/package.json:106]()

**Sources:** [packages/web-integration/package.json:17-107]()

### @midscene/android

Provides Android device automation through ADB and Scrcpy.

| Component | Purpose |
|-----------|---------|
| `AndroidDevice` | Main device interface implementation |
| ADB integration | Uses `@yume-chan/adb` for device commands [packages/android/package.json:47]() |
| Scrcpy adapter | Fast screenshot capture via `@yume-chan/scrcpy` [packages/android/package.json:50]() |
| Appium ADB | Node.js bridge for ADB via `appium-adb` [packages/android/package.json:52]() |

**Binary Exports:**
- `midscene-android`: Android CLI entry point [packages/android/package.json:21]()

**Sources:** [packages/android/package.json:1-70]()

### @midscene/ios

Provides iOS device automation, primarily through WebDriverAgent.

| Component | Purpose |
|-----------|---------|
| `IOSDevice` | Main device interface implementation |
| WDA Manager | Lifecycle management for WebDriverAgent |

**Binary Exports:**
- `midscene-ios`: iOS CLI entry point (referenced in CLI package dependencies) [packages/cli/package.json:26]()

**Sources:** [packages/cli/package.json:26]()

## Support and Tooling Packages

### @midscene/visualizer

Interactive report viewer with playback capabilities. It provides React components for report rendering.

**Key Dependencies:**
- `antd`: UI components [packages/visualizer/package.json:69]()
- `zustand`: State management [packages/visualizer/package.json:60]()
- `@midscene/core`, `@midscene/shared`, `@midscene/web` [packages/visualizer/package.json:65-68]()

**Sources:** [packages/visualizer/package.json:1-74]()

### @midscene/cli

Cross-platform CLI orchestrator for YAML script execution.

**Key Dependencies:**
- All platform SDKs: `@midscene/android`, `@midscene/computer`, `@midscene/harmony`, `@midscene/ios`, `@midscene/web` [packages/cli/package.json:22-28]()
- `@rstest/core`: Script runner engine [packages/cli/package.json:29]()

**Binary Exports:**
- `midscene`: Main CLI entry point [packages/cli/package.json:10]()

**Sources:** [packages/cli/package.json:1-61]()

### @midscene/recorder-ui

This package encapsulates the UI components for recording user actions, used by tools like the Chrome Extension.

**Key Dependencies:**
- `react`, `react-dom`: UI framework (peer dependencies) [pnpm-lock.yaml:174-179]()
- `@midscene/shared`: Workspace utility dependency [pnpm-lock.yaml:145-147]()

**Sources:** [pnpm-lock.yaml:139-140]()

## Application Packages

### apps/chrome-extension

The Chrome Extension provides a browser-based UI for recording and playing back automation flows. It utilizes `debugger` and `activeTab` permissions to control the browser [apps/chrome-extension/static/manifest.json:6-10]().

**Key Dependencies:**
- `@midscene/core`, `@midscene/shared`, `@midscene/web`, `@midscene/visualizer`, `@midscene/recorder-ui`, `@midscene/playground` [pnpm-lock.yaml:132-152]()
- `antd`: UI components [pnpm-lock.yaml:156-158]()
- `zustand`: State management [pnpm-lock.yaml:183-185]()

**Sources:** [apps/chrome-extension/static/manifest.json:1-45](), [pnpm-lock.yaml:127-238]()

### apps/android-playground

A playground application for Android automation, providing a UI for interacting with Android devices.

**Key Dependencies:**
- `@midscene/android`, `@midscene/core`, `@midscene/playground`, `@midscene/shared` [packages/android-playground/package.json:37-40]()
- `express`, `socket.io`: For server-side communication [packages/android-playground/package.json:47-49]()

**Binary Exports:**
- `midscene-android-playground`: CLI entry point for the Android playground [packages/android-playground/package.json:23-24]()

**Sources:** [packages/android-playground/package.json:1-60]()

## Build System and Package Management

### Workspace Configuration

The monorepo uses **pnpm workspaces** with **Nx** for task orchestration.

- **Package Manager:** pnpm 9.3.0 [package.json:50]()
- **Node.js Version:** >=20.19.0 [package.json:48]()
- **Task Orchestration:** Nx 22.1.3 [package.json:69]()

**Sources:** [package.json:1-77]()

### Build Tool: Rslib

All publishable packages use **rslib** for building multiple formats:

- **CommonJS (`dist/lib/`)**: For Node.js compatibility [packages/web-integration/package.json:20]().
- **ESM (`dist/es/`)**: For modern bundlers [packages/web-integration/package.json:21]().
- **TypeScript declarations (`dist/types/`)**: For type safety [packages/web-integration/package.json:19]().

**Sources:** [packages/core/package.json:84](), [packages/shared/package.json:95](), [packages/web-integration/package.json:92](), [packages/visualizer/package.json:31]()

### Development Scripts

Root-level scripts coordinate workspace operations:

| Script | Purpose |
|--------|---------|
| `dev` | Parallel build:watch for all packages using Nx [package.json:6]() |
| `build` | Build all packages except documentation [package.json:7]() |
| `test` | Run unit tests across the workspace [package.json:11]() |
| `test:ai` | Run AI integration tests [package.json:13]() |
| `clean` | Remove all build artifacts and caches [package.json:28]() |

**Sources:** [package.json:5-29]()

---

