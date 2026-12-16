<!-- source: DeepWiki mcp.deepwiki.com · repo nexmoe/VidBee · page 6 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



VidBee's build system produces distributable artifacts for three distinct application targets: the Electron desktop application, the browser extension, and containerized web/API services. Each target uses a specialized build toolchain optimized for its deployment environment.

This page provides an overview of all build systems. For detailed information on specific build processes:

- **Desktop builds**: See pages 6.1-6.4 for workflow details, platform-specific packaging, binary management, and macOS signing
- **Web and API builds**: See page 6.5 for Vite bundling and Docker multi-stage builds  
- **Extension builds**: See page 6.6 for wxt-based packaging

## Build Target Overview

**Figure: Build targets and their outputs**

```mermaid
graph TB
    subgraph "Build Targets"
        DESKTOP["Desktop Application<br/>(apps/desktop)"]
        WEB["Web Client<br/>(apps/web)"]
        API["API Server<br/>(apps/api)"]
        EXT["Browser Extension<br/>(apps/extension)"]
    end
    
    subgraph "Build Tools"
        EV["electron-vite<br/>Source bundling"]
        EB["electron-builder<br/>Platform packaging"]
        VITE["Vite<br/>Web bundling"]
        DOCKER["Docker<br/>Multi-stage builds"]
        WXT["wxt<br/>Extension bundling"]
    end
    
    subgraph "Output Artifacts"
        WIN["Windows<br/>.exe, .zip"]
        MAC["macOS<br/>.dmg (signed+notarized)"]
        LINUX["Linux<br/>.AppImage, .deb, .rpm, .snap"]
        WEB_IMG["Web Image<br/>ghcr.io/nexmoe/vidbee-web"]
        API_IMG["API Image<br/>ghcr.io/nexmoe/vidbee-api"]
        EXT_ZIP["Extension Package<br/>*-chrome.zip"]
    end
    
    DESKTOP --> EV
    DESKTOP --> EB
    WEB --> VITE
    WEB --> DOCKER
    API --> DOCKER
    EXT --> WXT
    
    EV --> EB
    EB --> WIN
    EB --> MAC
    EB --> LINUX
    
    VITE --> WEB_IMG
    DOCKER --> WEB_IMG
    DOCKER --> API_IMG
    
    WXT --> EXT_ZIP
```

Sources: [.github/workflows/build.yml:1-268](), [.github/workflows/extension-build.yml:1-48]()

---

## Build Toolchain

The desktop application uses two tools to go from TypeScript source to a distributable installer:

| Tool | Role |
|---|---|
| **electron-vite** | Compiles and bundles the main process, preload script, and renderer process; provides hot-reload during development |
| **electron-builder** | Packages the compiled output into platform-specific installers (`.exe`, `.dmg`, `.AppImage`, etc.) |

The top-level build commands are defined as pnpm scripts inside `apps/desktop`:

| Script | What it does |
|---|---|
| `pnpm build` | Runs type checks, then builds for the current platform |
| `pnpm build:win` | Produces Windows distributables (NSIS installer, `.exe`) |
| `pnpm build:mac` | Produces macOS distributables (`.dmg`) |
| `pnpm build:linux` | Produces Linux distributables (`.AppImage`, `.deb`, `.snap`, `.rpm`) |
| `pnpm build:unpack` | Produces unpacked output directories under `apps/desktop/dist/` for local inspection |

Before any platform build is run, the external `yt-dlp` and `ffmpeg`/`ffprobe` binaries must be present under `apps/desktop/resources/`. In CI this is done by the build workflow; locally it is done via a setup script (see [External Binary Management](#6.3)).

Sources: [CONTRIBUTING.md:22-29](), [CONTRIBUTING.md:56-61]()

---

## Reusable Build Workflow

The canonical build process is defined in a single reusable GitHub Actions workflow:

**`.github/workflows/build.yml`** — declared with `workflow_call`, meaning it can be triggered by other workflows rather than directly by git events.

It accepts one input and a set of secrets:

| Parameter | Type | Purpose |
|---|---|---|
| `upload_artifacts` | boolean (default `false`) | Whether to upload dist files as GitHub Actions artifacts |
| `MAC_CERT_P12_BASE64` | secret | Base64-encoded P12 signing certificate |
| `MAC_CERT_P12_PASSWORD` | secret | Password for the P12 certificate |
| `APPLE_API_KEY_ID` | secret | Apple API key ID for notarytool |
| `APPLE_API_ISSUER` | secret | Apple API issuer UUID |
| `APPLE_API_KEY_P8_BASE64` | secret | Base64-encoded `.p8` API key |

Two workflows call into it:

- **`.github/workflows/ci.yml`** — triggered on pull requests to `main`, always uploads artifacts
- **`.github/workflows/release.yml`** — triggered on version tag pushes or manual dispatch, uploads artifacts and then creates a GitHub Release

Sources: [.github/workflows/build.yml:1-20](), [.github/workflows/ci.yml:1-12]()

---

## High-Level Build Pipeline

**Figure: Build pipeline stages in `build.yml`**

```mermaid
flowchart TD
    CHECKOUT["actions/checkout@v4"]
    NODE["actions/setup-node@v4\n(Node.js 20)"]
    PNPM["pnpm/action-setup@v4\n(pnpm 8)"]
    DEPS["pnpm install --filter ./apps/desktop..."]
    FFMPEG["Download ffmpeg + ffprobe\ninto apps/desktop/resources/ffmpeg/"]
    YTDLP["Download yt-dlp binary\ninto apps/desktop/resources/"]
    LINT["pnpm run check && pnpm run typecheck"]
    MACSIGN["Setup macOS signing\n(keychain import, CSC_KEYCHAIN env)"]
    BUILD["matrix.build_script\n(build:win / build:mac / build:linux)"]
    VERIFY["Verify codesign + notarization\n(macOS only, if SIGNING_AVAILABLE=true)"]
    UPLOAD["actions/upload-artifact@v4\n(name: dist-matrix.os)"]

    CHECKOUT --> NODE --> PNPM --> DEPS
    DEPS --> FFMPEG
    DEPS --> YTDLP
    FFMPEG --> LINT
    YTDLP --> LINT
    LINT --> MACSIGN
    MACSIGN --> BUILD
    LINT --> BUILD
    BUILD --> VERIFY
    BUILD --> UPLOAD
    VERIFY --> UPLOAD
```

Sources: [.github/workflows/build.yml:54-268]()

---

## Build Matrix

The build job runs across three platforms in parallel using a GitHub Actions strategy matrix. Each matrix entry defines the runner OS, build script, and platform-specific binary asset names.

**Figure: Matrix entries and their key fields**

```mermaid
graph TD
    MATRIX["strategy.matrix"]

    MATRIX --> WIN["platform: windows\nos: windows-latest\nbuild_script: pnpm run build:win\nytdlp_asset: yt-dlp.exe\nffmpeg_url: ffmpeg-master-latest-win64-gpl.zip"]
    MATRIX --> MAC["platform: macos\nos: macos-latest\nbuild_script: pnpm run build:mac\nytdlp_asset: yt-dlp_macos\nffmpeg_arm_url: ffmpeg-arm64-96e8f3b8cc.zip\nffmpeg_x86_url: ffmpeg-x86_64-96e8f3b8cc.zip"]
    MATRIX --> LIN["platform: linux\nos: ubuntu-latest\nbuild_script: pnpm run build:linux\nytdlp_asset: yt-dlp\nffmpeg_url: ffmpeg-master-latest-linux64-gpl.tar.xz"]

    WIN -->|"produces"| WINOUT["apps/desktop/dist/\n.exe  .yml  .blockmap"]
    MAC -->|"produces"| MACOUT["apps/desktop/dist/\n.dmg  .zip  .yml  .blockmap"]
    LIN -->|"produces"| LINOUT["apps/desktop/dist/\n.AppImage  .snap\n.deb  .rpm  .tar.gz  .yml"]
```

Sources: [.github/workflows/build.yml:27-53](), [.github/workflows/build.yml:252-268]()

---

## Binary Placement Before Build

Before `electron-builder` runs, two external binaries must be present on disk. The build workflow downloads them and places them at specific paths that `electron-builder` then bundles into the application's resources directory.

| Binary | Destination path (CI) |
|---|---|
| `yt-dlp` (Windows) | `apps/desktop/resources/yt-dlp.exe` |
| `yt-dlp` (macOS) | `apps/desktop/resources/yt-dlp_macos` |
| `yt-dlp` (Linux) | `apps/desktop/resources/yt-dlp_linux` |
| `ffmpeg` / `ffprobe` (all) | `apps/desktop/resources/ffmpeg/ffmpeg[.exe]` and `ffprobe[.exe]` |

On macOS, the workflow downloads separate arm64 and x86_64 builds and combines them into universal binaries using `lipo` before placing them into the resources directory. See [External Binary Management](#6.3) for details.

Sources: [.github/workflows/build.yml:71-167]()

---

## macOS Signing

When the macOS signing secrets are available, the workflow sets up a temporary keychain with the P12 certificate and exports the necessary environment variables (`CSC_KEYCHAIN`, `CSC_KEY_PASSWORD`, `APPLE_API_KEY`, `APPLE_API_KEY_ID`, `APPLE_API_ISSUER`) before running `pnpm run build:mac`. `electron-builder` picks these variables up automatically to sign the application during packaging.

After the build, the workflow verifies signing and notarization using `codesign`, `spctl`, `xcrun notarytool`, and `xcrun stapler`. See [macOS Code Signing and Notarization](#6.4) for the full procedure.

Sources: [.github/workflows/build.yml:172-250]()

---

## Artifact Upload

When `upload_artifacts` is `true`, each matrix job uploads its `apps/desktop/dist/` output as a named artifact:

- `dist-windows-latest`
- `dist-macos-latest`
- `dist-ubuntu-latest`

Artifacts are retained for **1 day**. The release workflow downloads these artifacts and attaches them to a GitHub Release. See [Build Artifacts](#8.2) for details on what each artifact contains.

Sources: [.github/workflows/build.yml:252-268]()

---

