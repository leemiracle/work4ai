<!-- source: DeepWiki mcp.deepwiki.com · repo contentauth/c2pa-rs · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [README.md](README.md)
- [c2pa_c_ffi/CHANGELOG.md](c2pa_c_ffi/CHANGELOG.md)
- [c2pa_c_ffi/Cargo.toml](c2pa_c_ffi/Cargo.toml)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/Cargo.toml](cli/Cargo.toml)
- [export_schema/Cargo.toml](export_schema/Cargo.toml)
- [macros/CHANGELOG.md](macros/CHANGELOG.md)
- [make_test_images/Cargo.toml](make_test_images/Cargo.toml)
- [sdk/Cargo.toml](sdk/Cargo.toml)

</details>



## Purpose and Scope

The **c2pa-rs** repository provides a comprehensive Rust implementation of the [C2PA (Coalition for Content Provenance and Authenticity)](https://c2pa.org) technical specification. This repository contains three primary deliverables organized as a Cargo workspace:

1. **c2pa SDK** - Core Rust library for creating and validating C2PA manifests
2. **c2patool** - Command-line tool for end-user interaction with C2PA manifests  
3. **c2pa-c-ffi** - C language FFI bindings enabling integration with C/C++ applications

This document provides a high-level overview of the repository structure, component relationships, and development infrastructure. For detailed information on specific subsystems, see:

- Architecture details: [Architecture](#1.1)
- Workspace organization: [Workspace Structure](#1.2)
- Platform support: [Platform Support](#1.3)
- SDK functionality: [Core SDK](#2)
- CLI tool usage: [Command Line Tool](#3)
- C bindings: [C FFI Interface](#4)

**Sources:** [README.md:1-126](), [Cargo.toml:1-24](), [sdk/Cargo.toml:1-315]()

---

## Repository Organization

The c2pa-rs repository is structured as a Cargo workspace with six member crates. The workspace configuration centralizes dependency management and enables shared versioning across all components.

### Workspace Member Crates

```mermaid
graph TB
    subgraph "Cargo Workspace"
        SDK["c2pa<br/>(sdk/)<br/>Core library<br/>v0.78.2"]
        CLI["c2patool<br/>(cli/)<br/>CLI tool<br/>v0.26.37"]
        FFI["c2pa-c-ffi<br/>(c2pa_c_ffi/)<br/>C bindings<br/>v0.78.2"]
        Macros["c2pa_macros<br/>(macros/)<br/>Proc macros"]
        Export["export_schema<br/>(export_schema/)<br/>Schema generator"]
        MakeTest["make_test_images<br/>(make_test_images/)<br/>Test fixtures"]
    end
    
    CLI -->|depends on| SDK
    FFI -->|depends on| SDK
    Export -->|depends on| SDK
    MakeTest -->|depends on| SDK
    SDK -->|uses| Macros
    
    subgraph "Published to crates.io"
        PubSDK["c2pa"]
        PubCLI["c2patool"]
        PubFFI["c2pa-c-ffi"]
    end
    
    SDK -.->|published as| PubSDK
    CLI -.->|published as| PubCLI
    FFI -.->|published as| PubFFI
```

**Workspace Configuration:**

The workspace is defined in the root [Cargo.toml:1-24]() and uses resolver version 3. All members share a common version number (0.78.2) through `[workspace.package]` section, and release profile settings are centralized with `strip = true`, `opt-level = 3`, and `lto = "thin"`.

**Primary Components:**

- **sdk/** - The `c2pa` crate, published to crates.io as the primary SDK library
- **cli/** - The `c2patool` crate, providing command-line manifest operations
- **c2pa_c_ffi/** - The `c2pa-c-ffi` crate, exposing C-compatible API surface

**Utility Components:**

- **macros/** - Procedural macros used by the SDK (unpublished)
- **export_schema/** - JSON schema export utility (unpublished)
- **make_test_images/** - Test fixture generation utility (unpublished)

**Sources:** [Cargo.toml:1-24](), [sdk/Cargo.toml:1-23](), [cli/Cargo.toml:1-17](), [c2pa_c_ffi/Cargo.toml:1-15]()

---

## Component Architecture

### Dependency Flow and API Layers

```mermaid
graph LR
    subgraph "External Consumers"
        RustApp["Rust Application<br/>uses c2pa crate"]
        CApp["C/C++ Application<br/>uses libc2pa_c"]
        CLI_User["Command-line User<br/>runs c2patool"]
    end
    
    subgraph "Public APIs"
        Builder["Builder API<br/>c2pa::Builder"]
        Reader["Reader API<br/>c2pa::Reader"]
        Context["Context API<br/>c2pa::Context"]
        FFI_API["C FFI API<br/>c2pa_c.h"]
        CLI_Commands["CLI Commands<br/>c2patool subcommands"]
    end
    
    subgraph "Core SDK Implementation"
        Store["Store/Claim<br/>sdk/src/store.rs"]
        AssetIO["Asset Handlers<br/>sdk/src/asset_io/"]
        COSE["COSE Signing<br/>sdk/src/cose/"]
        Assertions["Assertions<br/>sdk/src/assertions/"]
    end
    
    RustApp --> Builder
    RustApp --> Reader
    RustApp --> Context
    
    CApp --> FFI_API
    FFI_API --> Builder
    FFI_API --> Reader
    
    CLI_User --> CLI_Commands
    CLI_Commands --> Builder
    CLI_Commands --> Reader
    
    Builder --> Store
    Reader --> Store
    Context --> Store
    
    Store --> AssetIO
    Store --> COSE
    Store --> Assertions
```

**SDK Core (c2pa crate):**

The SDK provides two primary API entry points: `Builder` for creating signed C2PA manifests and `Reader` for validating existing manifests [sdk/Cargo.toml:2-3](). Both interact with a central `Store` component that manages claims and manifest data. The SDK supports file I/O operations, HTTP manifest fetching, and thumbnail generation through feature flags [sdk/Cargo.toml:30-58]().

**CLI Layer (c2patool):**

The command-line tool [cli/Cargo.toml:1-17]() depends on the SDK with features `fetch_remote_manifests`, `file_io`, `add_thumbnails`, and `pdf` enabled [cli/Cargo.toml:31-36](). It exposes manifest operations through subcommands and uses the SDK's `Builder` and `Reader` APIs.

**C FFI Layer (c2pa-c-ffi):**

The C FFI wrapper [c2pa_c_ffi/Cargo.toml:1-52]() produces library artifacts (`cdylib`, `staticlib`, `rlib`) that expose C-compatible functions via cbindgen-generated headers [c2pa_c_ffi/Cargo.toml:51](). It wraps the Rust SDK's Builder and Reader APIs with C-safe memory management using a `PointerRegistry` pattern.

**Sources:** [sdk/Cargo.toml:1-315](), [cli/Cargo.toml:1-65](), [c2pa_c_ffi/Cargo.toml:1-52](), [README.md:38-50]()

---

## SDK Feature Flags

The c2pa SDK uses Cargo feature flags to enable optional functionality and select cryptographic backends. Understanding these features is essential for configuring builds across different platforms.

### Feature Categories

| Category | Features | Purpose |
|----------|----------|---------|
| **Cryptography** | `openssl` (default), `rust_native_crypto` | Select between OpenSSL bindings or pure-Rust crypto implementations |
| **I/O Operations** | `file_io`, `http_reqwest`, `http_ureq`, `http_wasi`, `http_wstd` | Enable filesystem and network operations |
| **Content Processing** | `add_thumbnails`, `pdf` | Enable thumbnail generation and PDF support |
| **Networking** | `default_http`, `http_reqwest_blocking` | Configure HTTP client implementations |
| **Advanced** | `fetch_remote_manifests`, `json_schema`, `diagnostics` | Enable remote manifest fetching, schema export, and timing diagnostics |

**Default Features:**

The SDK enables `openssl` and `default_http` by default [sdk/Cargo.toml:31](). The `default_http` feature activates multiple HTTP client implementations: `http_reqwest`, `http_ureq`, `http_wasi`, and `http_wstd` [sdk/Cargo.toml:53]().

**Platform-Specific Configuration:**

- **WASM builds** always use `rust_native_crypto` [sdk/Cargo.toml:218-231]()
- **Non-WASM builds** can select `openssl` or `rust_native_crypto`
- **WASI builds** require `http_wasi` and `http_wstd` features
- **Android/iOS** builds typically use the C FFI with native crypto

**Sources:** [sdk/Cargo.toml:30-62](), [sdk/Cargo.toml:192-231](), [c2pa_c_ffi/Cargo.toml:20-28]()

---

## Supported Asset Formats

The SDK implements format-specific handlers for embedding and extracting C2PA manifests across multiple media types. Each handler implements the `AssetIO` trait to provide format-specific operations.

### Format Handler Implementation

```mermaid
graph TB
    subgraph "Asset I/O Abstraction"
        AssetIO["AssetIO trait<br/>asset_io.rs"]
    end
    
    subgraph "Format Handlers"
        BMFF["BMFF Handler<br/>bmff_io.rs<br/>MP4, MOV, HEIC, AVIF"]
        JPEG["JPEG Handler<br/>jpeg_io.rs<br/>APP11 segments"]
        PNG["PNG Handler<br/>png_io.rs<br/>caBX chunks"]
        TIFF["TIFF Handler<br/>tiff_io.rs<br/>IFD tags"]
        RIFF["RIFF Handler<br/>riff_io.rs<br/>WebP, AVI chunks"]
        SVG["SVG Handler<br/>svg_io.rs<br/>XML metadata"]
        MP3["MP3 Handler<br/>mp3_io.rs<br/>ID3 GEOB frames"]
        PDF["PDF Handler<br/>pdf_io.rs<br/>XMP packet"]
    end
    
    AssetIO --> BMFF
    AssetIO --> JPEG
    AssetIO --> PNG
    AssetIO --> TIFF
    AssetIO --> RIFF
    AssetIO --> SVG
    AssetIO --> MP3
    AssetIO --> PDF
    
    BMFF --> Registry["jumbf_io registry"]
    JPEG --> Registry
    PNG --> Registry
    TIFF --> Registry
    RIFF --> Registry
    SVG --> Registry
    MP3 --> Registry
    PDF --> Registry
```

**Supported Formats:**

The SDK supports 10+ file formats through specialized handlers that understand each format's container structure:

- **BMFF family**: MP4, MOV, HEIC, AVIF - uses UUID boxes with Merkle trees for fragmented media
- **Image formats**: JPEG (APP11), PNG (caBX chunks), TIFF/DNG (IFD tags), WebP, GIF, SVG
- **Audio formats**: MP3 (ID3 GEOB frames), RIFF/WAV
- **Document formats**: PDF (via XMP packet, requires `pdf` feature)

Each handler is registered in the `jumbf_io` module's format dispatcher, which routes assets based on MIME type or file signature detection.

**Sources:** [README.md:44](), [sdk/Cargo.toml:39](), [sdk/Cargo.toml:132]()

---

## Development Infrastructure

### Build and Release Automation

The repository implements a comprehensive CI/CD pipeline with tiered testing and automated releases managed by `release-plz`.

**CI/CD Workflows:**

```mermaid
graph LR
    subgraph "Triggers"
        Push["Push to main"]
        PR["Pull Request"]
        Tag["Git Tag<br/>c2pa-v*"]
    end
    
    subgraph "Validation Tiers"
        T1A["Tier 1A Tests<br/>.github/workflows/tier-1a.yml<br/>Every commit<br/>Ubuntu, WASM"]
        T1B["Tier 1B Tests<br/>.github/workflows/tier-1b.yml<br/>Release readiness<br/>Multi-OS, MSRV"]
        T2["Tier 2 Builds<br/>.github/workflows/tier-2.yml<br/>iOS, Android<br/>Build-only"]
    end
    
    subgraph "Release Automation"
        ReleasePLZ["release-plz<br/>Version bump<br/>Changelog gen"]
    end
    
    subgraph "Outputs"
        CratesIO["crates.io"]
        GitHubRel["GitHub Releases<br/>Binaries + SBOM"]
    end
    
    Push --> T1A
    PR --> T1A
    PR --> T1B
    
    Tag --> ReleasePLZ
    ReleasePLZ --> CratesIO
    ReleasePLZ --> GitHubRel
    
    T1A --> T1B
    T1B --> T2
```

**Testing Strategy:**

The project uses a tiered approach to balance CI resource usage with platform coverage:

- **Tier 1A**: Runs on every commit/PR, validates core functionality on Ubuntu x86_64, Windows ARM64, and WASM targets
- **Tier 1B**: Runs when `check-release` label is added to PR, validates all supported platforms including MSRV (Minimum Supported Rust Version 1.88.0)
- **Tier 2**: Build-only verification for experimental platforms (iOS, Android)

**Release Process:**

Releases are automated via `release-plz`, which:
1. Analyzes commits since last release using Conventional Commits
2. Determines version bumps per semver rules
3. Generates changelog entries in [CHANGELOG.md:1-700+]()
4. Creates release PRs with version bumps
5. Upon merge, publishes to crates.io and creates GitHub releases with binaries

**Build Targets:**

The Makefile [Makefile:1-74]() provides development commands:
- `make test` - Full local validation including format, docs, clippy, unit tests, and WASM tests
- `make test-wasi` - WASI-specific testing using wasmtime runner
- `make release` - Build release artifacts for the C FFI library
- `make images` - Generate test fixtures using `make_test_images`
- `make schema` - Export JSON schemas using `export_schema`

**Sources:** [Makefile:1-74](), [CHANGELOG.md:1-700](), [README.md:3-5](), [cli/CHANGELOG.md:1-100]()

---

## Version and Compatibility

The c2pa-rs project follows semantic versioning and is currently in beta (0.x.x releases). Breaking API changes increment the minor version (0.x.0), while new features and bug fixes increment the patch version (0.x.y).

**Current State:**

- **Version**: 0.78.2 (shared across SDK, CLI, and C FFI)
- **MSRV**: Rust 1.88.0 [sdk/Cargo.toml:23]()
- **C2PA Specification**: Implements v2.2 claims by default
- **Stability**: Beta - API may change frequently

**C2PA Version Support:**

The SDK generates v2 claims by default and does not support creating deprecated v1 claims [README.md:56-57](). However, it can read and validate both v1 and v2 claims for backwards compatibility. The v2 claim format includes enhanced metadata structures and improved assertion handling.

**Sources:** [README.md:54-58](), [sdk/Cargo.toml:23](), [Cargo.toml:14-15](), [CHANGELOG.md:8]()

---

