<!-- source: DeepWiki mcp.deepwiki.com · repo Zackriya-Solutions/meetily · page 8 Build and Deployment · fetched 2026-11-19 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ACCELERATION_GUIDE.md](.github/workflows/ACCELERATION_GUIDE.md)
- [.github/workflows/README_DEVTEST.md](.github/workflows/README_DEVTEST.md)
- [.github/workflows/WORKFLOWS_OVERVIEW.md](.github/workflows/WORKFLOWS_OVERVIEW.md)
- [.github/workflows/build-devtest.yml](.github/workflows/build-devtest.yml)
- [.github/workflows/build-linux.yml](.github/workflows/build-linux.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/build-windows.yml](.github/workflows/build-windows.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pr-main-check.yml](.github/workflows/pr-main-check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [frontend/build-gpu.sh](frontend/build-gpu.sh)
- [frontend/dev-gpu.sh](frontend/dev-gpu.sh)
- [frontend/scripts/tauri-auto.js](frontend/scripts/tauri-auto.js)
- [frontend/src-tauri/src/summary/summary_engine/sidecar.rs](frontend/src-tauri/src/summary/summary_engine/sidecar.rs)

</details>



This page covers how Meetily is compiled, packaged, signed, and distributed for macOS, Windows, and Linux. It describes the Tauri build system, the two-step process of building the `llama-helper` sidecar before the main application, GPU feature selection per platform, and the GitHub Actions workflow structure that produces signed release artifacts. For details on what the CI/CD workflows do step-by-step, see [CI/CD Workflows](#8.1). For the GPU feature flags and auto-detection scripts specifically, see [GPU-Accelerated Builds](#8.2).

---

## Build System Overview

Meetily's build output is a single cross-platform Tauri desktop application. The build is composed of three sequential compilation phases that must happen in order:

1. **`llama-helper` sidecar** — a standalone Rust binary compiled separately with optional GPU feature flags, then copied into `frontend/src-tauri/binaries/` with a platform target-triple suffix.
2. **FFmpeg binary** — downloaded or cached at build time by `frontend/src-tauri/build.rs` / `frontend/src-tauri/build/ffmpeg.rs` and placed alongside the sidecar in `binaries/`.
3. **Tauri application** — the Next.js frontend bundled together with the Rust backend via `tauri-apps/tauri-action`, which produces the final platform installer(s).

**Build phases diagram**

```mermaid
flowchart TD
    subgraph "Phase 1"
        LH["cargo build -p llama-helper"]
        LH --> LHB["target/release/llama-helper"]
        LHB --> |"cp with target triple"| BIN["frontend/src-tauri/binaries/\nllama-helper-{triple}"]
    end

    subgraph "Phase 2"
        FFB["build.rs → ffmpeg.rs\n(download/cache)"]
        FFB --> FFBIN["frontend/src-tauri/binaries/\nffmpeg-{triple}"]
    end

    subgraph "Phase 3"
        PNPM["pnpm install (frontend)"]
        PNPM --> TAURI["tauri-action\n(Next.js build + cargo build frontend/src-tauri)"]
        BIN --> TAURI
        FFBIN --> TAURI
        TAURI --> PKG["Platform installers\n(.dmg / .msi / .exe / .deb / .AppImage / .rpm)"]
    end
```

Sources: [.github/workflows/build.yml:508-561](), [.github/workflows/build-macos.yml:138-155](), [.github/workflows/build-windows.yml:640-662]()

---

## Platform Targets and GPU Features

Each platform uses a different GPU acceleration backend. This affects the `--features` flag passed to the `tauri build` command for the Rust backend (which includes `whisper-rs`), and the features used when compiling `llama-helper`.

| Platform | Rust Target Triple | Whisper Feature | llama-helper Feature | Installer Formats |
|---|---|---|---|---|
| macOS (Apple Silicon) | `aarch64-apple-darwin` | Metal (default) | `--features metal` | `.dmg`, `.app.tar.gz` |
| Windows x64 | `x86_64-pc-windows-msvc` | `--features vulkan` | `--features vulkan` | `.msi`, `.exe` (NSIS) |
| Linux x64 (Ubuntu 22.04) | `x86_64-unknown-linux-gnu` | `--features openblas` | CPU-only | `.deb` |
| Linux x64 (Ubuntu 24.04) | `x86_64-unknown-linux-gnu` | `--features openblas` | CPU-only | `.AppImage`, `.rpm` |

The `llama-helper` Cargo features are declared in [llama-helper/Cargo.toml:13-17]():

```toml
[features]
default = []
metal  = ["llama-cpp-2/metal"]
cuda   = ["llama-cpp-2/cuda"]
vulkan = ["llama-cpp-2/vulkan"]
```

Sources: [.github/workflows/ACCELERATION_GUIDE.md:9-13](), [.github/workflows/build.yml:102-131](), [.github/workflows/build-macos.yml:138-148](), [llama-helper/Cargo.toml:13-17]()

---

## Local Developer Build Scripts

For local development and production builds outside of CI, several convenience scripts are provided. They all follow the same three-phase process: detect GPU, build `llama-helper`, copy binary, then run Tauri.

| Script | Platform | Mode |
|---|---|---|
| `frontend/build-gpu.sh` | macOS / Linux | Release |
| `frontend/dev-gpu.sh` | macOS / Linux | Dev (debug) |
| `frontend/build-gpu.bat` | Windows | Release |
| `frontend/dev-gpu.bat` | Windows | Dev (debug) |

GPU auto-detection is performed by `frontend/scripts/auto-detect-gpu.js`, invoked by the shell scripts and by `frontend/scripts/tauri-auto.js`. The detected feature is stored in the `TAURI_GPU_FEATURE` environment variable and can be overridden by setting it manually.

**Local build flow diagram**

```mermaid
flowchart LR
    A["dev-gpu.sh /\nbuild-gpu.sh"]
    A --> B["node scripts/auto-detect-gpu.js"]
    B --> C{"TAURI_GPU_FEATURE"}
    C -->|"metal / coreml"| D["cargo build -p llama-helper\n--features metal"]
    C -->|"cuda"| E["cargo build -p llama-helper\n--features cuda"]
    C -->|"vulkan"| EV["cargo build -p llama-helper\n--features vulkan"]
    C -->|"none / empty"| F["cargo build -p llama-helper\n(CPU only)"]
    D & E & EV & F --> G["cp target/debug|release/llama-helper\n→ src-tauri/binaries/llama-helper-{triple}"]
    G --> H["pnpm run tauri:dev\nor tauri:build"]
```

Sources: [frontend/build-gpu.sh:1-189](), [frontend/dev-gpu.sh:1-171](), [frontend/scripts/tauri-auto.js:1-65]()

---

## GitHub Actions Workflow Structure

All workflows are triggered by manual dispatch only (`workflow_dispatch`). There are no automatic push or PR triggers.

**Workflow dependency diagram**

```mermaid
graph TD
    R["release.yml\n(production release)"] --> B["build.yml\n(reusable)"]
    BT["build-test.yml\n(multi-platform signed test)"] --> B
    BM["build-macos.yml\n(macOS standalone)"]
    BW["build-windows.yml\n(Windows standalone)"]
    BL["build-linux.yml\n(Linux standalone)"]
    BD["build-devtest.yml\n(all platforms, fast)"]
    PC["pr-main-check.yml\n(validation only, no build)"]
```

| Workflow | Signing Default | Artifact Retention | Platforms | Use Case |
|---|---|---|---|---|
| `build-devtest.yml` | OFF | 14 days | All | Routine development |
| `build-macos.yml` | Optional | 30 days | macOS | macOS-specific work |
| `build-windows.yml` | Optional | 30 days | Windows | Windows-specific work |
| `build-linux.yml` | Optional | 30 days | Linux | Linux package testing |
| `build-test.yml` | ON | 30 days | All | Pre-release validation |
| `release.yml` | Required | Permanent | macOS + Windows | Production release |

Sources: [.github/workflows/WORKFLOWS_OVERVIEW.md:1-260](), [.github/workflows/release.yml:1-113](), [.github/workflows/build-test.yml:1-35]()

---

## The Reusable `build.yml` Workflow

[.github/workflows/build.yml]() is a `workflow_call` workflow that accepts parameterized inputs and is invoked by both `release.yml` and `build-test.yml`. Its key steps in order are:

1. Checkout repository.
2. Read version from `frontend/src-tauri/tauri.conf.json` [frontend/src-tauri/tauri.conf.json:1-10]().
3. Set up pnpm (v8) and Node.js (v20) [.github/workflows/build.yml:80-90]().
4. Install Rust stable toolchain with appropriate targets [.github/workflows/build.yml:104-109]().
5. Restore Rust and pnpm caches [.github/workflows/build.yml:96-115]().
6. Install platform-specific system libraries (Ubuntu: `libwebkit2gtk-4.1-dev`, `libasound2-dev`, `libopenblas-dev`, etc.) [.github/workflows/build.yml:116-132]().
7. Install Vulkan SDK (Windows) [.github/workflows/build.yml:134-140]().
8. Copy Vulkan runtime `vulkan-1.dll` for bundling on Windows [.github/workflows/build.yml:188-220]().
9. Import Apple Developer Certificate into a temporary keychain (macOS when signing enabled).
10. Import DigiCert KeyLocker certificate and sync to Windows Certificate Store (Windows when signing enabled) [.github/workflows/build.yml:256-310]().
11. Determine build features (`--features vulkan` / `--features openblas` / empty for macOS) [.github/workflows/build.yml:483-506]().
12. Build `llama-helper` sidecar and copy to `frontend/src-tauri/binaries/` [.github/workflows/build.yml:508-561]().
13. Cache FFmpeg binary keyed on `build.rs` + `build/ffmpeg.rs` hashes [.github/workflows/build.yml:563-567]().
14. Run `tauri-apps/tauri-action@v0` with computed args and release ID [.github/workflows/build.yml:569-635]().
15. Upload artifacts [.github/workflows/build.yml:666-681]().

Sources: [.github/workflows/build.yml:47-681]()

---

## Code Signing

### macOS

macOS builds use an Apple Developer ID Application certificate for code signing and Apple's notarization service to pass Gatekeeper. The certificate is base64-encoded and stored in the `APPLE_CERTIFICATE` secret. During CI, it is decoded into a temporary keychain named `build.keychain` [.github/workflows/build-macos.yml:116-121]().

| Variable | Purpose |
|---|---|
| `APPLE_ID` | Apple ID email for notarization |
| `APPLE_PASSWORD` | App-specific password |
| `APPLE_TEAM_ID` | Developer team ID |
| `APPLE_SIGNING_IDENTITY` | Resolved `Developer ID Application: ...` string |

Sources: [.github/workflows/build-macos.yml:109-131](), [.github/workflows/build.yml:440-462]()

### Windows

Windows signing uses DigiCert KeyLocker, a cloud Hardware Security Module (HSM). The flow is:

1. `digicert/ssm-code-signing@v1.1.1` action installs the `smctl` tool [.github/workflows/build-windows.yml:119]().
2. PKCS12 client certificate is decoded from `SM_CLIENT_CERT_FILE_B64` and saved to `D:\Certificate_pkcs12.p12` [.github/workflows/build-windows.yml:85-115]().
3. `smctl windows certsync` syncs the signing certificate to the Windows Certificate Store [.github/workflows/build-windows.yml:150]().
4. `tauri-action` uses a `signCommand` to call `signtool.exe` for each built artifact [.github/workflows/build.yml:593]().

Sources: [.github/workflows/build-windows.yml:74-196](), [.github/workflows/build.yml:241-366]()

---

## Release Workflow

The `release.yml` workflow produces a production release in three sequential jobs:

**Release pipeline diagram**

```mermaid
flowchart TD
    Dispatch["workflow_dispatch\n(manual trigger)"]
    Dispatch --> CR["create-release job\n(ubuntu-latest)"]
    CR --> |"Read tauri.conf.json version\nAuto-increment if tag exists"| TAG["Create GitHub draft release\ngithub.rest.repos.createRelease"]
    TAG --> |"release-id output"| PA["build-all-platforms job\n(matrix: macos-latest, windows-latest)"]
    PA --> |"calls"| BW2["build.yml\nsign-binaries=true"]
    BW2 --> |"tauri-action uploads directly"| GHR["GitHub Release assets\n.dmg / .app.tar.gz / .app.tar.gz.sig\n.msi / .msi.sig / .exe / .exe.sig\nlatest.json"]
    GHR --> SUM["release-summary job\n(list assets, show latest.json)"]
```

**Version auto-increment behavior:** If `tauri.conf.json` reports version `0.1.1` but the tag `v0.1.1` already exists, the workflow iterates through `v0.1.1.1`, `v0.1.1.2`, … up to `v0.1.1.100` [.github/workflows/release.yml:37-64]().

Sources: [.github/workflows/release.yml:1-198]()

---

## `llama-helper` Binary Placement

Tauri requires sidecar binaries to be named with the Rust target triple suffix so it can locate them at runtime. The CI workflows determine the triple and copy accordingly:

- **macOS:** `llama-helper-aarch64-apple-darwin` [.github/workflows/build-macos.yml:145]()
- **Windows:** `llama-helper-x86_64-pc-windows-msvc.exe` [.github/workflows/build-windows.yml:658]()
- **Linux:** `llama-helper-x86_64-unknown-linux-gnu` [.github/workflows/build-linux.yml:197]()

The `SidecarManager::resolve_helper_binary()` function in [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:108-259]() searches for the binary at runtime using strategies like `MEETILY_LLAMA_HELPER` env var override, path relative to the executable, and fuzzy matching in the executable directory.

Sources: [.github/workflows/build.yml:508-561](), [frontend/src-tauri/src/summary/summary_engine/sidecar.rs:108-259]()

---

