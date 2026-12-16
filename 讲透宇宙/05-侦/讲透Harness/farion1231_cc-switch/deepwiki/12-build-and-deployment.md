<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 12 Build and Deployment · fetched 2026-11-13 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/components/providers/forms/KimiProviderForm.tsx](src/components/providers/forms/KimiProviderForm.tsx)
- [src/components/providers/forms/McodeProviderForm.tsx](src/components/providers/forms/McodeProviderForm.tsx)
- [src/components/providers/forms/PiProviderForm.tsx](src/components/providers/forms/PiProviderForm.tsx)
- [src/components/providers/forms/helpers/kimiToml.ts](src/components/providers/forms/helpers/kimiToml.ts)
- [src/components/providers/forms/helpers/yamlNode.ts](src/components/providers/forms/helpers/yamlNode.ts)
- [src/components/providers/forms/shared/NativeConfigEditor.tsx](src/components/providers/forms/shared/NativeConfigEditor.tsx)
- [src/components/providers/forms/shared/index.ts](src/components/providers/forms/shared/index.ts)
- [src/hooks/useNativeConfigPath.ts](src/hooks/useNativeConfigPath.ts)

</details>



This page provides an overview of the build system, release pipeline, and deployment mechanisms for CC Switch. It covers the development build workflow, production release process across Windows, macOS, and Linux, platform-specific packaging formats, the Tauri auto-update system, and the GitHub Actions CI/CD pipeline.

As a parent page, this document keeps descriptions high-level. For details on the development environment and tooling setup, see [Development Build System](#12.1). For information on CI/CD release matrix builds and asset preparation, see [Release Pipeline](#12.2). For signature verification and manifest generation, see [Auto-Update System](#12.3). For platform-specific packaging formats, see [Platform-Specific Distribution](#12.4).

---

## Build System Architecture

CC Switch uses a dual-layer build system: **Vite** for the React frontend and **Cargo** for the Rust backend, orchestrated by the **Tauri CLI** (`@tauri-apps/cli`). The build process compiles TypeScript, bundles frontend assets, compiles Rust to native binaries, and packages everything into platform-specific installers.

### Build Pipeline Overview

```mermaid
graph TB
    subgraph "Source_Code"
        TS[""TypeScript/React (src/)""]
        RS[""Rust Backend (src-tauri/src/)""]
        CFG[""Configuration tauri.conf.json, Cargo.toml, package.json""]
    end
    
    subgraph "Development_Build"
        ViteDev[""Vite Dev Server :3000 (Hot Module Reload)""]
        CargoDebug[""cargo build (debug mode)""]
        TauriDev[""tauri dev Spawns app window""]
    end
    
    subgraph "Production_Build"
        ViteBuild[""vite build -> dist/""]
        CargoBuild[""cargo build --release (LTO + strip)""]
        TauriBuild[""tauri build Creates bundles""]
    end
    
    subgraph "Platform_Bundles"
        Windows[""MSI Installer & Portable ZIP""]
        MacOS[""Universal Binary & .app""]
        Linux[""AppImage, deb, rpm, flatpak""]
    end
    
    subgraph "Artifacts"
        Signed[""Signed Bundles (.sig files)""]
        UpdateJSON[""latest.json Update manifest""]
    end
    
    TS --> ViteDev
    TS --> ViteBuild
    RS --> CargoDebug
    RS --> CargoBuild
    CFG --> ViteDev
    CFG --> ViteBuild
    
    ViteDev --> TauriDev
    CargoDebug --> TauriDev
    
    ViteBuild --> TauriBuild
    CargoBuild --> TauriBuild
    
    TauriBuild --> Windows
    TauriBuild --> MacOS
    TauriBuild --> Linux
    
    Windows --> Signed
    MacOS --> Signed
    Linux --> Signed
    
    Signed --> UpdateJSON
```

**Sources:** [package.json:6-17](), [src-tauri/Cargo.toml:130-139](), [src-tauri/tauri.conf.json:6-11]()

### Build Configuration Files

| File | Purpose | Key Settings |
|------|---------|--------------|
| `package.json` | Frontend build scripts, dependencies | `pnpm dev`, `pnpm build`, `pnpm tauri` commands [package.json:6-9]() |
| `src-tauri/Cargo.toml` | Rust dependencies, release profile | `opt-level = "s"`, `lto = "thin"`, `strip = "symbols"` [src-tauri/Cargo.toml:130-139]() |
| `src-tauri/tauri.conf.json` | Tauri app configuration | Window size, bundle targets, updater config, identifier [src-tauri/tauri.conf.json:3-70]() |
| `.github/workflows/release.yml` | CI/CD Release pipeline | Matrix builds, signing logic, asset upload [.github/workflows/release.yml:73-87]() |

**Sources:** [package.json:1-93](), [src-tauri/Cargo.toml:1-144](), [src-tauri/tauri.conf.json:1-72](), [.github/workflows/release.yml:1-201]()

---

## Release Profile Optimization

The Rust release profile configured in `src-tauri/Cargo.toml` balances binary footprint reduction and compilation throughput [src-tauri/Cargo.toml:130-139]():

```toml
[profile.release]
codegen-units = 16
lto = "thin"
opt-level = "s"
panic = "unwind"
strip = "symbols"
```

- **Codegen Units** (`codegen-units = 16`): Balances parallel compilation speed and optimizations [src-tauri/Cargo.toml:133-133]().
- **Thin LTO** (`lto = "thin"`): Link-time optimization balancing build duration and runtime performance [src-tauri/Cargo.toml:134-134]().
- **Size Optimization** (`opt-level = "s"`): Minimizes binary and installer size for distribution [src-tauri/Cargo.toml:135-135]().
- **Panic Strategy** (`panic = "unwind"`): Retains stack unwinding to allow panic hooks to record diagnostics [src-tauri/Cargo.toml:137-137]().
- **Symbol Stripping** (`strip = "symbols"`): Removes debug symbols from release builds [src-tauri/Cargo.toml:138-138]().

**Sources:** [src-tauri/Cargo.toml:130-139]()

---

## GitHub Actions Release Pipeline

The release workflow triggers automatically on version tags (`v*`) or via manual dispatch, executing matrix builds across supported operating systems [.github/workflows/release.yml:1-16]().

### Release Workflow Matrix

```mermaid
graph LR
    subgraph "Trigger"
        TAG[""git push --tags v4.0.26""]
    end
    
    subgraph "Matrix_Jobs_Parallel"
        WIN[""windows-2022 -> MSI + Portable ZIP""]
        WIN_ARM[""windows-11-arm -> ARM64 MSI""]
        MAC[""macos-14 -> Universal .app + tar.gz""]
        LIN_X64[""ubuntu-22.04 -> AppImage/deb/rpm/flatpak""]
        LIN_ARM[""ubuntu-22.04-arm -> AppImage/deb/rpm""]
    end
    
    subgraph "Artifacts"
        ASSETS[""release-assets/ Signed bundles""]
    end
    
    subgraph "GitHub_Release"
        RELEASE[""GitHub Release v4.0.26""]
    end
    
    TAG --> WIN
    TAG --> WIN_ARM
    TAG --> MAC
    TAG --> LIN_X64
    TAG --> LIN_ARM
    
    WIN --> ASSETS
    WIN_ARM --> ASSETS
    MAC --> ASSETS
    LIN_X64 --> ASSETS
    LIN_ARM --> ASSETS
    
    ASSETS --> RELEASE
```

**Sources:** [.github/workflows/release.yml:73-87]()

For detailed information on CI checks, see [Release Pipeline](#12.2).

---

## Build Artifacts and Signatures

CC Switch leverages the Tauri updater plugin [src-tauri/tauri.conf.json:64-70]() and Minisign-based signing keys to verify production update packages.

### Signature Generation Flow

```mermaid
sequenceDiagram
    participant GH as GitHub Secrets
    participant GHA as GitHub Actions
    participant Sign as Tauri CLI (Signer)
    participant Artifact as Bundle File
    participant SigFile as .sig File
    
    GH->>GHA: TAURI_SIGNING_PRIVATE_KEY
    GHA->>Sign: Inject as Base64 Env Var
    Sign->>Artifact: Build MSI/AppImage/tar.gz
    Sign->>SigFile: Generate Minisign signature
    Note over Artifact,SigFile: Uploaded to Release Assets
```

**Sources:** [.github/workflows/release.yml:188-193](), [src-tauri/tauri.conf.json:64-70]()

---

## Platform-Specific Build Outputs

- **Windows**: MSI Installer (via WiX templates) and portable ZIP archives [src-tauri/tauri.conf.json:49-53]().
- **macOS**: Universal application binary supporting `aarch64` and `x86_64` targets [src-tauri/tauri.conf.json:54-56]().
- **Linux**: Native AppImage, `.deb`, `.rpm` packages, and Flatpak builds [.github/workflows/release.yml:116-147]().

**Sources:** [src-tauri/tauri.conf.json:38-57](), [.github/workflows/release.yml:116-147]()

For platform packaging details, see [Platform-Specific Distribution](#12.4).

---

## Build Command Reference

### Development Commands

| Command | Description |
|---------|-------------|
| `pnpm dev` | Start Vite dev server and Tauri dev window [package.json:7-7]() |
| `pnpm typecheck` | Run TypeScript type checking [package.json:12-12]() |
| `pnpm test:unit` | Execute Vitest unit test suites [package.json:15-15]() |
| `cargo clippy` | Run Rust linter across backend crates |
| `cargo test` | Execute Rust unit and integration tests |

### Production Build Commands

| Command | Description |
|---------|-------------|
| `pnpm build` | Compile production bundles for the host platform [package.json:8-8]() |
| `pnpm build:renderer` | Build Vite frontend assets exclusively [package.json:11-11]() |

**Sources:** [package.json:6-17]()

---

## Related Documentation

For deep technical dives into individual build and deployment stages, refer to the following child pages:
- [Development Build System](#12.1)
- [Release Pipeline](#12.2)
- [Auto-Update System](#12.3)
- [Platform-Specific Distribution](#12.4)

---

