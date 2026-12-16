<!-- source: DeepWiki mcp.deepwiki.com · repo chatboxai/chatbox · page 8 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.erb/scripts/check-native-dep.cjs](.erb/scripts/check-native-dep.cjs)
- [.erb/scripts/check-native-dep.js](.erb/scripts/check-native-dep.js)
- [.erb/scripts/electron-rebuild.cjs](.erb/scripts/electron-rebuild.cjs)
- [.erb/scripts/link-modules.cjs](.erb/scripts/link-modules.cjs)
- [.erb/scripts/postinstall.cjs](.erb/scripts/postinstall.cjs)
- [.npmrc](.npmrc)
- [README.md](README.md)
- [package.json](package.json)
- [patches/libsql@0.5.22.patch](patches/libsql@0.5.22.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This document provides a comprehensive guide for developers who want to contribute to or extend Chatbox. It covers setting up the development environment, understanding the project structure, build processes, and development workflows.

For platform-specific architecture details, see [Cross-Platform Abstractions](#3.6). For information about implementing new AI providers, see [Provider Implementation System](#4.2). For translation contributions, see [Internationalization for Developers](#8.5).

---

## Prerequisites and System Requirements

Chatbox requires specific Node.js and pnpm versions to build and run correctly. The project uses `pnpm` as the primary package manager.

| Requirement | Version Range | Notes |
|-------------|---------------|-------|
| Node.js | `>=20.0.0 <23.0.0` | Enforced by `engine-strict` [package.json:6-8]() |
| pnpm | `>=10.17.0` | Enforced by `engine-strict` [package.json:7-8]() |
| Git | Latest stable | For version control |

The project uses `engine-strict=true` [.npmrc:10]() to enforce these version requirements. Using versions outside this range will cause installation failures.

**Platform-specific requirements:**
- **Desktop development**: Windows 10+, macOS 11+, or Ubuntu 20.04+ [README.md:83-88]()
- **Web development**: Standard web browser for testing
- **Mobile development**: 
  - iOS: macOS with Xcode installed
  - Android: Android Studio with SDK tools

Sources: [README.md:83-88](), [package.json:5-8](), [.npmrc:10]()

---

## Quick Start for Contributors

### Initial Setup

```bash
# 1. Clone the repository
git clone https://github.com/chatboxai/chatbox.git
cd chatbox

# 2. Install dependencies
pnpm install

# 3. Start development server
pnpm run dev
```

The development server will start with:
- Main process: Electron with hot reload via `electron-vite` [package.json:35]()
- Renderer process: Vite dev server
- Preload script: Auto-rebuilding on changes

**First-time setup notes:**
- The `postinstall` script runs automatically after `pnpm install` [.erb/scripts/postinstall.cjs:1-28]()
- It checks native dependencies to ensure they are correctly placed in `./release/app` [.erb/scripts/check-native-dep.cjs:137-141]()
- This process ensures compatibility with Electron's architecture.

Sources: [package.json:31-35](), [.erb/scripts/postinstall.cjs:1-28](), [.erb/scripts/check-native-dep.cjs:137-141]()

---

## Development Workflow Diagram

### From Command Line to Running App
This diagram maps developer commands to the underlying scripts and tools that execute the build and run logic.

```mermaid
graph TB
    subgraph "Developer Commands"
        DevCmd["pnpm run dev"]
        BuildCmd["pnpm run build"]
        PackCmd["pnpm run package"]
        TestCmd["pnpm run test"]
    end

    subgraph "Execution Logic (package.json)"
        ViteDev["electron-vite dev"]
        ViteBuild["electron-vite build"]
        Builder["electron-builder build"]
        Vitest["vitest run"]
    end

    subgraph "System Entities"
        MainProc["out/main/main.js"]
        Renderer["out/renderer/"]
        AppRelease["release/app/"]
    end

    DevCmd --> ViteDev
    ViteDev --> MainProc
    ViteDev --> Renderer

    BuildCmd --> ViteBuild
    ViteBuild --> MainProc
    ViteBuild --> Renderer

    PackCmd --> Builder
    Builder --> AppRelease

    TestCmd --> Vitest
```
Sources: [package.json:11-40]()

---

## Project Structure Overview

### High-Level Directory Organization

```
chatbox/
├── src/
│   ├── main/              # Electron main process (Node.js)
│   ├── renderer/          # React application (Vite/Browser)
│   └── shared/            # Shared types and utilities
├── .erb/                  # Electron React Boilerplate scripts
│   └── scripts/           # Native dependency & postinstall scripts
├── ios/                   # iOS/Capacitor mobile app
├── android/               # Android/Capacitor mobile app
├── team-sharing/          # Team sharing server (Docker/Caddy)
├── release/               # Build output directory
│   └── app/               # Native dependencies & packaged app root
└── out/                   # Compiled files from electron-vite
```

### Source Code Organization

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `src/main/` | Electron main process | Entry point: `main.ts` [package.json:11]() |
| `src/renderer/` | React renderer process | Components, pages, stores |
| `src/shared/` | Cross-process code | Type definitions, constants |
| `release/app/` | Production app root | Packaged app structure [pnpm-workspace.yaml:3]() |
| `team-sharing/` | Team proxy server | Docker/Caddy setup [team-sharing/README.md:28-32]() |

Sources: [package.json:11](), [pnpm-workspace.yaml:1-3](), [team-sharing/README.md:28-32]()

---

## Build System Architecture

The build system uses `electron-vite` for fast compilation and `electron-builder` for packaging.

```mermaid
graph TB
    subgraph "Source Space"
        S_Main["src/main/"]
        S_Ren["src/renderer/"]
        S_Pre["src/preload/"]
    end

    subgraph "Build Engine (electron-vite)"
        B_Main["build:main"]
        B_Ren["build:renderer"]
        B_Pre["build:preload"]
    end

    subgraph "Output Space (out/)"
        O_Main["out/main/main.js"]
        O_Ren["out/renderer/index.html"]
        O_Pre["out/preload/index.js"]
    end

    subgraph "Packaging (electron-builder)"
        P_Win["--win"]
        P_Mac["--mac"]
        P_Lin["--linux"]
    end

    S_Main --> B_Main --> O_Main
    S_Ren --> B_Ren --> O_Ren
    S_Pre --> B_Pre --> O_Pre

    O_Main --> P_Win
    O_Ren --> P_Win
    O_Pre --> P_Win
    
    O_Main --> P_Mac
    O_Ren --> P_Mac
    
    O_Main --> P_Lin
    O_Ren --> P_Lin
```

### Build Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `CHATBOX_BUILD_PLATFORM` | Target platform | `web`, `ios`, `android` [package.json:18, 54]() |
| `CHATBOX_BUILD_TARGET` | Build target type | `mobile_app` [package.json:54]() |
| `DEV_WEB_ONLY` | Web-only dev mode | `true` [package.json:33]() |
| `USE_LOCAL_API` | Use local API proxy | `true` [package.json:32]() |
| `MAIN_ARGS` | Main process arguments | `--inspect=5858` [package.json:34]() |

Sources: [package.json:18-54]()

---

## Platform-Specific Development

### Web-Only Development

To develop only the web version without Electron:

```bash
pnpm run dev:web
```

This sets `DEV_WEB_ONLY=true` and `CHATBOX_BUILD_PLATFORM=web` [package.json:33](). Useful for faster iteration on UI components.

To serve the built web application:

```bash
pnpm run build:web
pnpm run serve:web  # Serves from ./release/app/dist/renderer
```

Sources: [package.json:33-39]()

### Mobile Development Workflow

Mobile development uses Capacitor to wrap the web application:

```bash
# iOS development
pnpm run mobile:ios         # Syncs and opens Xcode

# Android development
pnpm run mobile:android     # Syncs and opens Android Studio
```

**Mobile sync process:**
1. Sets environment: `CHATBOX_BUILD_TARGET=mobile_app CHATBOX_BUILD_PLATFORM=ios|android` [package.json:54-55]()
2. Builds via `electron-vite build`
3. Runs `npx cap sync` to update native projects.

Sources: [package.json:53-58]()

---

## Dependency Management & Native Modules

Chatbox handles native dependencies (like SQLite/libsql) specifically for Electron compatibility.

### Native Module Rules
- Native dependencies must be installed in `./release/app/package.json` rather than the root [.erb/scripts/check-native-dep.cjs:137-141]().
- Rebuilding native modules is handled by `electron-rebuild` in the `release/app` directory [package.json:30]().
- A patch is applied to `libsql` to handle missing native targets gracefully [patches/libsql@0.5.22.patch:10-20]().

### Scripts for Native Deps
- `pnpm run rebuild`: Triggers `electron-rebuild` for modules in `release/app` [package.json:30]().
- `postinstall`: Runs a native dependency check to prevent Webpack/Vite bundling issues with `.node` files [.erb/scripts/postinstall.cjs:17-25]().

Sources: [.erb/scripts/check-native-dep.cjs:137-141](), [patches/libsql@0.5.22.patch:10-20](), [package.json:30](), [.erb/scripts/postinstall.cjs:17-25]()

---

## Code Quality and Validation

| Command | Tool | Purpose |
|---------|------|---------|
| `pnpm run lint` | Biome | Fast linting [package.json:47]() |
| `pnpm run format` | Biome | Code formatting [package.json:50]() |
| `pnpm run check` | TSC | Type checking without emit [package.json:49]() |
| `pnpm run test` | Vitest | Unit and integration tests [package.json:40]() |

The project uses **Biome** for linting and formatting, providing a significantly faster workflow than traditional ESLint/Prettier setups.

Sources: [package.json:47-52]()

---

## Contribution Workflow

1. **Fork and clone** the repository.
2. **Set up environment**: `pnpm install`.
3. **Make changes** and test locally: `pnpm run dev`.
4. **Run quality checks**:
   ```bash
   pnpm run lint:fix  # Fix lint errors
   pnpm run format    # Format code
   pnpm run check     # Verify types
   pnpm run test      # Run tests
   ```
5. **Commit changes** and open a Pull Request.

### Sync with Upstream
The project regularly syncs code between the Pro and Community editions [README.md:10](). Contributors should keep their forks updated with the `main` branch of `chatboxai/chatbox`.

Sources: [README.md:10](), [package.json:40-50]()

---

## Child Pages Reference

For detailed guides on specific development topics, refer to:
- [Development Environment Setup](#8.1) - Detailed environment configuration.
- [Building from Source](#8.2) - In-depth build instructions.
- [Project Structure and Conventions](#8.3) - Codebase organization.
- [Adding New AI Providers](#8.4) - Extending AI model support.
- [Internationalization for Developers](#8.5) - Adding translations using `pnpm run translate` [package.json:60]().
- [Testing and Debugging](#8.6) - Using Vitest and debug modes [package.json:34, 40]().
- [Contributing Guidelines](#8.7) - Community standards and PR process.

---

