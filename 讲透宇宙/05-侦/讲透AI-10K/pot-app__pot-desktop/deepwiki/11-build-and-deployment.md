<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 11 Build and Deployment · fetched 2026-11-19 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/actions/build-for-linux/action.yml](.github/actions/build-for-linux/action.yml)
- [.github/workflows/package.yml](.github/workflows/package.yml)
- [.prettierignore](.prettierignore)
- [.prettierrc.json](.prettierrc.json)
- [postcss.config.js](postcss.config.js)
- [updater/updater.mjs](updater/updater.mjs)
- [vite.config.js](vite.config.js)

</details>



This document describes the build system, CI/CD pipeline, artifact generation, and deployment process for Pot Desktop. It covers how source code is transformed into distributable installers for macOS, Windows, and Linux, as well as how updates are packaged and distributed to end users.

For information about the auto-update mechanism from the user perspective, see [Update System](#10). For cross-platform build configurations specific to Tauri, see [Tauri Configuration](#3.1).

## Overview

The build and deployment process is fully automated through GitHub Actions. A single git tag push triggers the entire workflow, which compiles native binaries for multiple architectures, generates platform-specific installers, signs update packages, publishes releases, and updates external package managers.

### Build Trigger Workflow

```mermaid
graph LR
    subgraph "Trigger"
        Tag["git tag push<br/>(non-'updater')"]
    end
    
    subgraph "Version Extraction"
        GitDescribe["git describe --tags"]
        SedFilter["sed 's/-[0-9]*-.*//g'"]
        VersionOutput["VERSION output variable"]
    end
    
    subgraph "File Updates"
        PackageJSON["package.json"]
        TauriConf["src-tauri/tauri.conf.json"]
        CargoToml["src-tauri/Cargo.toml"]
    end
    
    subgraph "Artifact Creation"
        SourceArtifact["'source' artifact<br/>all files including hidden"]
    end
    
    subgraph "Parallel Jobs"
        MacOS["build-for-macos<br/>2 architectures"]
        Windows["build-for-windows<br/>3 architectures"]
        WindowsFix["build-for-windows-fix-runtime<br/>3 architectures"]
        Linux["build-for-linux<br/>4 architectures"]
        Extension["build-extension<br/>PopClip + SnipDo"]
    end
    
    Tag --> GitDescribe
    GitDescribe --> SedFilter
    SedFilter --> VersionOutput
    VersionOutput --> PackageJSON
    VersionOutput --> TauriConf
    VersionOutput --> CargoToml
    PackageJSON --> SourceArtifact
    TauriConf --> SourceArtifact
    CargoToml --> SourceArtifact
    
    SourceArtifact --> MacOS
    SourceArtifact --> Windows
    SourceArtifact --> WindowsFix
    SourceArtifact --> Linux
    Tag --> Extension
```

**Sources:** [.github/workflows/package.yml:1-43]()

## Version Management

The `change-version` job is the first step in the build pipeline. It extracts the version number from git tags and updates all configuration files to ensure consistency across the build.

### Version Extraction Process

The version is extracted using the following command pattern:

```bash
git describe --tags | sed 's/-[0-9]*-.*//g'
```

This command retrieves the most recent tag and removes any commit-count suffixes, producing a clean semantic version string (e.g., `2.0.0`).

**Sources:** [.github/workflows/package.yml:24-25](), [.github/workflows/package.yml:406-408]()

### Configuration File Updates

The extracted version is written to three critical files:

| File | Update Pattern | Line Reference |
|------|---------------|----------------|
| `package.json` | `"version": "X.Y.Z",` | [.github/workflows/package.yml:28]() |
| `src-tauri/tauri.conf.json` | `"version": "X.Y.Z"` | [.github/workflows/package.yml:30]() |
| `src-tauri/Cargo.toml` | `version = "X.Y.Z"` | [.github/workflows/package.yml:32]() |

All updated files are uploaded as the `source` artifact, which subsequent build jobs download to ensure they compile with consistent version metadata.

**Sources:** [.github/workflows/package.yml:26-42]()

## Platform-Specific Build Jobs

For a deep dive into platform-specific configurations, Docker environments, and signing details, see [Cross-Platform Builds](#11.2).

### macOS Build Job

```mermaid
graph TB
    subgraph "Build Matrix"
        Matrix["platform: macos-latest<br/>targets:<br/>- aarch64-apple-darwin<br/>- x86_64-apple-darwin"]
    end
    
    subgraph "Environment Setup"
        DownloadSource["Download 'source' artifact"]
        Node21["Setup Node.js 21"]
        RustStable["Install Rust stable toolchain"]
        AddTarget["rustup target add"]
        PNPM9["Setup pnpm 9"]
        PNPMInstall["pnpm install"]
        Prettier["pnpm prettier --write ."]
    end
    
    subgraph "Build Secrets"
        TAURI_PRIVATE_KEY["TAURI_PRIVATE_KEY"]
        TAURI_KEY_PASSWORD["TAURI_KEY_PASSWORD"]
        AppleSecrets["APPLE_SIGNING_IDENTITY<br/>APPLE_CERTIFICATE<br/>APPLE_CERTIFICATE_PASSWORD<br/>APPLE_TEAM_ID<br/>APPLE_API_ISSUER<br/>APPLE_API_KEY<br/>APPLE_ID<br/>APPLE_PASSWORD"]
    end
    
    subgraph "Build Command"
        TauriBuild["pnpm tauri build<br/>--target TARGET"]
        ChmodResources["chmod +x src-tauri/resources/*"]
    end
    
    subgraph "Output Artifacts"
        DMG["*.dmg installer"]
        AppTarGz["pot_VERSION_ARCH.app.tar.gz"]
        Signature["pot_VERSION_ARCH.app.tar.gz.sig"]
    end
    
    Matrix --> DownloadSource
    DownloadSource --> Node21
    Node21 --> RustStable
    RustStable --> AddTarget
    AddTarget --> PNPM9
    PNPM9 --> PNPMInstall
    PNPMInstall --> Prettier
    Prettier --> TauriBuild
    
    TAURI_PRIVATE_KEY --> TauriBuild
    TAURI_KEY_PASSWORD --> TauriBuild
    AppleSecrets --> TauriBuild
    
    TauriBuild --> ChmodResources
    ChmodResources --> DMG
    ChmodResources --> AppTarGz
    ChmodResources --> Signature
```

The macOS build produces DMG installers and signed update bundles for both Intel and Apple Silicon architectures.

**Sources:** [.github/workflows/package.yml:88-168]()

### Windows Build Jobs

Windows builds are split into standard and fix-runtime variants. The "fix-runtime" version bundles the Microsoft WebView2 runtime directly into the installer.

**Sources:** [.github/workflows/package.yml:170-298]()

### Linux Build Job

Linux builds use a custom Docker-based build action to handle cross-compilation for `x86_64`, `i686`, `aarch64`, and `armv7`. It produces `.deb`, `.rpm`, and `.AppImage` packages.

**Sources:** [.github/workflows/package.yml:300-378](), [.github/actions/build-for-linux/action.yml:1-18]()

### Extension Build Job

Extensions for PopClip and SnipDo are built using dedicated scripts and uploaded as standalone release assets.

**Sources:** [.github/workflows/package.yml:44-86]()

## CI/CD Pipeline

The CI/CD pipeline manages the lifecycle from code push to artifact distribution. For a detailed breakdown of the workflow logic, parallelization, and release automation, see [CI/CD Pipeline](#11.1).

### Update Manifest Generation

The `updater/updater.mjs` script generates the `update.json` manifest used by the Tauri updater. It fetches the latest release data from GitHub and constructs a JSON object containing download URLs and signatures.

```mermaid
graph TD
    ResolveUpdater["updater.mjs: resolveUpdater()"]
    GetVer["getVersion()"]
    GetLog["getChangeLog()"]
    GetSig["getSignature()"]
    WriteJSON["fs.writeFile('./update.json')"]

    ResolveUpdater --> GetVer
    ResolveUpdater --> GetLog
    ResolveUpdater --> GetSig
    GetVer --> WriteJSON
    GetLog --> WriteJSON
    GetSig --> WriteJSON
```

**Sources:** [updater/updater.mjs:4-45]()

## Distribution Channel Integration

Pot Desktop is distributed through several channels, with automated updates for Homebrew and WinGet.

| Channel | Method | Reference |
|---------|--------|-----------|
| GitHub Releases | `softprops/action-gh-release` | [.github/workflows/package.yml:155-168]() |
| Homebrew Cask | `brew bump-cask-pr` | [.github/workflows/package.yml:431-458]() |
| WinGet | `winget-releaser` | [.github/workflows/package.yml:460-487]() |

## Build Configuration

The frontend build is managed by Vite, configured to support Tauri's requirements.

```javascript
// vite.config.js
export default defineConfig(async () => ({
    server: {
        port: 1420,
        strictPort: true,
    },
    build: {
        rollupOptions: {
            input: {
                index: resolve(__dirname, 'index.html'),
                daemon: resolve(__dirname, 'daemon.html'),
            },
        },
        target: process.env.TAURI_PLATFORM == 'windows' ? 'chrome105' : 'safari11',
    },
}));
```

**Sources:** [vite.config.js:1-34]()

---

