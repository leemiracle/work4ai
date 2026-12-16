<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 8 Build System and Development · fetched 2026-11-25 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-notarize.yml](.github/workflows/build-and-notarize.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [electron-builder.json](electron-builder.json)
- [test/helpers/noteCloudUpsertGuard.test.js](test/helpers/noteCloudUpsertGuard.test.js)
- [test/helpers/snippetsDatabase.test.js](test/helpers/snippetsDatabase.test.js)
- [test/helpers/translationHistory.test.js](test/helpers/translationHistory.test.js)

</details>



This page documents OpenWhispr's build system, development workflow, and CI/CD pipeline. It covers local development setup, npm scripts, native binary compilation, Electron packaging configuration, GitHub Actions workflows, and the auto-update mechanism.

For information about specific native binaries and their integration, see [Native Binary Integration](#8.2). For details on the project structure and dependencies, see [Project Structure and Dependencies](#1.1).

---

## Development Environment

OpenWhispr uses a modern JavaScript build toolchain with Electron, Vite, and React. The development environment supports hot-reloading for the renderer process while requiring restarts for main process changes.

### Prerequisites

The project requires:
- **Node.js**: Version 24 or higher is required and pinned [package.json:7-9]().
- **npm**: Comes with Node.js.
- **Platform-specific build tools**:
  - **macOS**: Xcode Command Line Tools for Swift compilation.
  - **Windows**: Visual Studio Build Tools for C++ compilation.
  - **Linux**: gcc, g++, make, and libraries like `libx11-dev`, `libxtst-dev`, `libatspi2.0-dev`, `libglib2.0-dev` [.github/workflows/build-and-notarize.yml:114-115]().

### Project Structure

```
openwhispr/
├── main.js                    # Electron main process entry point
├── preload.js                 # Secure IPC bridge
├── src/                       # Renderer process source
│   ├── App.jsx               # React application root
│   ├── components/           # UI components
│   ├── hooks/                # React hooks
│   └── vite.config.ts        # Vite bundler configuration
├── resources/                 # Native source and binary storage
│   ├── bin/                  # Downloaded/Compiled native binaries
│   ├── mac/                  # macOS entitlements and plists
│   └── linux/                # Linux install/remove scripts
├── scripts/                   # Build and download scripts
│   ├── build-globe-listener.js
│   ├── download-whisper-cpp.js
│   ├── download-llama-server.js
│   └── download-sherpa-onnx.js
├── electron-builder.json     # Packaging configuration
└── package.json              # Dependencies and scripts
```

Sources: [package.json:1-100](), [CLAUDE.md:39-115]()

### Development Scripts

The primary development commands are defined in [package.json:10-77]():

| Script | Purpose | Lifecycle |
|--------|---------|-----------|
| `npm run dev` | Start development mode | Runs `predev` → concurrent renderer + main |
| `npm run dev:renderer` | Vite dev server only | Hot-reloads React UI via Vite |
| `npm run dev:main` | Electron main process | Runs `scripts/run-electron.js --dev` |
| `npm run compile:native` | Build native helpers | Compiles Swift/C source in `resources/` |
| `npm run build` | Full production build | Vite build → electron-builder |

**Development Mode Workflow:**

```mermaid
graph TB
    DevCmd["npm run dev"]
    Predev["predev hook"]
    CompileNative["compile:native"]
    CompileGlobe["compile:globe<br/>(macOS Swift binary)"]
    CompileWinkeys["compile:winkeys<br/>(Windows C binary)"]
    Downloads["Download Tasks<br/>(Qdrant, Embeddings, VAD)"]
    Concurrent["concurrently -k -r"]
    DevRenderer["dev:renderer<br/>Vite dev server"]
    DevMain["dev:main<br/>run-electron.js --dev"]
    
    DevCmd --> Predev
    Predev --> CompileNative
    Predev --> Downloads
    CompileNative --> CompileGlobe
    CompileNative --> CompileWinkeys
    Downloads --> Concurrent
    CompileNative --> Concurrent
    Concurrent --> DevRenderer
    Concurrent --> DevMain
    
    DevRenderer -.->|Hot Module Replacement| DevMain
```

Sources: [package.json:22-29]()

The development environment uses `concurrently` to run both the Vite dev server (renderer) and Electron main process simultaneously. The main process connects to the dev server via `scripts/run-electron.js` which sets `NODE_ENV=development` [package.json:28]().

---

## Native Binary Integration

OpenWhispr integrates several native components that are either compiled locally or downloaded from GitHub releases to support features like push-to-talk, fast-pasting, and local AI inference.

### Compilation vs. Download
- **Compiled Locally**: macOS Globe listener, fast-paste helpers, and mic listeners are compiled from Swift/C source in `resources/` using scripts like `scripts/build-globe-listener.js` [package.json:11-22]().
- **Downloaded**: Heavyweight binaries like `whisper-cpp`, `llama-server`, and `sherpa-onnx` are fetched via download scripts [package.json:51-67]().

For detailed information on architecture detection and binary resolution, see [Native Binary Integration](#8.2).

Sources: [package.json:11-22,51-67](), [CLAUDE.md:44-51]()

---

## Build Lifecycle

The production build process follows a multi-stage pipeline with prebuild hooks, renderer compilation, and Electron packaging.

```mermaid
graph TB
    BuildCmd["npm run build"]
    Prebuild["prebuild hook"]
    
    subgraph "Native Prep"
        Compile["compile:native"]
        DL_Whisper["download:whisper-cpp"]
        DL_Llama["download:llama-server"]
        DL_Sherpa["download:sherpa-onnx"]
        DL_Models["download:diarization-models"]
    end
    
    ViteBuild["npm run build:renderer<br/>(vite build)"]
    ElectronBuilder["electron-builder"]
    
    BuildCmd --> Prebuild
    Prebuild --> Compile & DL_Whisper & DL_Llama & DL_Sherpa & DL_Models
    Compile & DL_Whisper & DL_Llama & DL_Sherpa & DL_Models --> ViteBuild
    ViteBuild --> ElectronBuilder
```

Sources: [package.json:30-31]()

### Prebuild Phase
The `prebuild` hook [package.json:30]() ensures all native dependencies are ready. It downloads binaries for the `--current` platform to optimize CI time, but also supports `--all` for multi-platform distribution. It also prepares local AI models such as `diarization-models` and `whisper-vad-model` [package.json:66-67]().

---

## Electron Builder Configuration

The [electron-builder.json]() file defines how the application is packaged. It uses `asarUnpack` for native modules that require direct filesystem access and `extraResources` for external binaries.

### Key Packaging Directives
- **ASAR Unpacking**: Modules like `ffmpeg-static`, `better-sqlite3`, `onnxruntime-node`, and `@napi-rs/keyring` are unpacked from the ASAR archive to ensure they function correctly [electron-builder.json:90-95]().
- **Extra Resources**: The `resources/bin/` directory is mapped to `bin/` in the final package, including all platform-specific AI servers and hotkey listeners [electron-builder.json:98-135]().
- **macOS Notarization**: Configured with `hardenedRuntime: true` and specific entitlements for microphone and accessibility access [electron-builder.json:151-170]().

For configuration details, see [Electron Builder Configuration](#8.3).

Sources: [electron-builder.json:90-170]()

---

## CI/CD and Release Process

OpenWhispr uses GitHub Actions for automated building, signing, and notarization across Windows, macOS (x64/arm64), and Linux.

### Workflow Integration

```mermaid
graph LR
    Push["Git Push / Tag"]
    subgraph "GitHub Actions"
        Tests["tests.yml"]
        BuildAndNotarize["build-and-notarize.yml"]
        Release["release.yml"]
    end
    
    subgraph "Build Matrix"
        Win["Windows (Azure Sign)"]
        Mac["macOS (Notarize)"]
        Lin["Linux (AppImage/deb)"]
    end
    
    Push --> Tests
    Tests --> BuildAndNotarize
    Push -->|v*.*.* tag| Release
    BuildAndNotarize & Release --> Win & Mac & Lin
```

Sources: [.github/workflows/build-and-notarize.yml:1-16](), [.github/workflows/release.yml:1-6](), [.github/workflows/tests.yml:1-5]()

The CI pipeline handles complex tasks such as **macOS Notarization** and **Windows Azure Code Signing** [electron-builder.json:173-179](). It also manages binary caching to speed up build times [.github/workflows/build-and-notarize.yml:72-75](). The `tests.yml` workflow runs quality checks, translation checks, dependency audits, and unit tests on pull requests [.github/workflows/tests.yml:7-38](). The `build-and-notarize.yml` workflow performs similar quality checks and builds for `main` and `develop` branches [.github/workflows/build-and-notarize.yml:19-52](). The `release.yml` workflow is triggered on version tags and publishes artifacts [.github/workflows/release.yml:4-6,137-143]().

For details on the release pipeline, see [CI/CD and Release Process](#8.4).

---

## Auto-Update System

OpenWhispr includes an integrated auto-update system using `electron-updater`. The system tracks update status and provides a UI for downloading and installing new versions.

- **Tracking**: The `useUpdater` hook handles update detection and progress tracking in the UI.
- **UI**: Update notifications are integrated into the `TitleBar` and `ControlPanel`.
- **Security**: Updates are verified against signatures during the download process. The `src/updater.js` file contains the core logic for update checks and installation [electron-builder.json:33]().

For the update flow and integration details, see [Auto-Update System](#8.5).

Sources: [electron-builder.json:33](), [package.json:46](), [CHANGELOG.md:56]()

---

**Sources:**
- [package.json:1-100]()
- [electron-builder.json:1-240]()
- [.github/workflows/build-and-notarize.yml:1-220]()
- [.github/workflows/release.yml:1-210]()
- [.github/workflows/tests.yml:1-38]()
- [CLAUDE.md:1-120]()
- [CHANGELOG.md:10-60]()
- [package-lock.json:1-100]()

---

