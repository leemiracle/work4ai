# Page: Overview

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

# Page: Architecture

# Architecture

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
- [sdk/src/builder.rs](sdk/src/builder.rs)
- [sdk/src/claim.rs](sdk/src/claim.rs)
- [sdk/src/ingredient.rs](sdk/src/ingredient.rs)
- [sdk/src/lib.rs](sdk/src/lib.rs)
- [sdk/src/manifest.rs](sdk/src/manifest.rs)
- [sdk/src/manifest_store_report.rs](sdk/src/manifest_store_report.rs)
- [sdk/src/reader.rs](sdk/src/reader.rs)
- [sdk/src/resource_store.rs](sdk/src/resource_store.rs)
- [sdk/src/store.rs](sdk/src/store.rs)
- [sdk/src/validation_status.rs](sdk/src/validation_status.rs)
- [sdk/tests/test_builder.rs](sdk/tests/test_builder.rs)

</details>



This document explains the overall system architecture of the c2pa-rs codebase, covering the core components, their relationships, and design principles that enable C2PA (Coalition for Content Provenance and Authenticity) functionality across multiple interfaces and asset types.

For information about specific API usage patterns, see [Getting Started](#2.1). For details about the workspace structure and individual crates, see [Workspace Structure](#1.2).

## System Overview

The c2pa-rs repository is organized as a Cargo workspace containing multiple crates that provide C2PA functionality across different platforms and programming languages. The architecture follows a layered design with the core SDK at the center, bindings and tools built on top, and a comprehensive CI/CD infrastructure ensuring multi-platform support.

### Repository Structure

```mermaid
graph TB
    subgraph workspace["Cargo Workspace"]
        subgraph crates["Member Crates"]
            sdk["c2pa<br/>sdk/"]
            cli["c2patool<br/>cli/"]
            ffi["c2pa-c-ffi<br/>c2pa_c_ffi/"]
            macros["c2pa_macros<br/>macros/"]
            export["export_schema<br/>export_schema/"]
            test_imgs["make_test_images<br/>make_test_images/"]
        end
        
        subgraph config["Workspace Config"]
            cargo_toml["Cargo.toml<br/>workspace settings"]
            cargo_lock["Cargo.lock<br/>dependency resolution"]
        end
    end
    
    subgraph sdk_core["SDK Core (c2pa)"]
        store["Store<br/>store.rs"]
        builder["Builder<br/>builder.rs"]
        reader["Reader<br/>reader.rs"]
        manifest["Manifest<br/>manifest.rs"]
        claim["Claim<br/>claim.rs"]
    end
    
    subgraph bindings["Language Bindings"]
        ffi_api["c2pa_c API<br/>lib.rs"]
        wasm["WASM support<br/>wasm32 target"]
        wasi["WASI support<br/>wasm32-wasip2"]
    end
    
    cli --> sdk
    ffi --> sdk
    export --> sdk
    test_imgs --> sdk
    
    sdk --> store
    sdk --> builder
    sdk --> reader
    sdk --> manifest
    sdk --> claim
    
    ffi --> ffi_api
    sdk --> wasm
    sdk --> wasi
```

**Sources:** [Cargo.toml:1-24](), [sdk/Cargo.toml:1-315](), [cli/Cargo.toml:1-65](), [c2pa_c_ffi/Cargo.toml:1-52]()

## Core Component Architecture

The SDK's core architecture consists of five primary modules that work together to provide C2PA functionality. The central `Store` manages collections of `Claim` objects, while `Builder` and `Reader` provide high-level APIs for creating and validating manifests.

### Component Interaction and Data Flow

```mermaid
graph TB
    subgraph input["Input Layer"]
        file_io["file_io<br/>feature-gated"]
        stream_io["CAIRead/CAIReadWrite<br/>stream traits"]
        json_def["ManifestDefinition<br/>builder.rs"]
        settings_ctx["Context + Settings<br/>context.rs + settings/"]
    end
    
    subgraph api["Public API Layer"]
        builder_api["Builder<br/>builder.rs::Builder"]
        reader_api["Reader<br/>reader.rs::Reader"]
    end
    
    subgraph core["Core Data Management"]
        store_mgr["Store<br/>store.rs::Store"]
        claim_mgr["Claim<br/>claim.rs::Claim"]
        manifest_view["Manifest<br/>manifest.rs::Manifest"]
    end
    
    subgraph crypto_layer["Cryptography Layer"]
        signer_trait["Signer/AsyncSigner<br/>signer.rs"]
        cose_sign["cose_sign()<br/>cose_sign.rs"]
        cose_validate["verify_cose()<br/>cose_validator.rs"]
        trust_policy["CertificateTrustPolicy<br/>crypto/cose.rs"]
    end
    
    subgraph asset_layer["Asset I/O Layer"]
        jumbf_io["jumbf_io module<br/>jumbf_io.rs"]
        asset_handlers["AssetIO handlers<br/>asset_handlers/"]
        formats["BMFF, JPEG, PNG,<br/>TIFF, PDF, etc."]
    end
    
    file_io --> builder_api
    stream_io --> builder_api
    json_def --> builder_api
    settings_ctx --> builder_api
    settings_ctx --> reader_api
    
    builder_api --> store_mgr
    reader_api --> store_mgr
    
    store_mgr --> claim_mgr
    store_mgr --> manifest_view
    
    builder_api --> signer_trait
    signer_trait --> cose_sign
    reader_api --> cose_validate
    cose_validate --> trust_policy
    
    store_mgr --> jumbf_io
    jumbf_io --> asset_handlers
    asset_handlers --> formats
```

**Sources:** [sdk/src/store.rs:113-177](), [sdk/src/builder.rs:114-303](), [sdk/src/reader.rs:75-104](), [sdk/src/manifest.rs:55-141](), [sdk/src/claim.rs:1-127]()

## Feature Gate System

The architecture extensively uses Rust's feature system to enable conditional compilation and minimize dependencies:

| Feature | Purpose | Dependencies |
|---------|---------|--------------|
| `openssl` | Default crypto backend | OpenSSL library |
| `rust_native_crypto` | Pure Rust crypto | Native Rust crypto crates |
| `file_io` | File system operations | Standard library I/O |
| `add_thumbnails` | Image thumbnail generation | `image` crate |
| `fetch_remote_manifests` | Remote manifest fetching | `wasi`, `reqwest` |
| `pdf` | PDF file support | `lopdf` crate |
| `json_schema` | JSON schema generation | `schemars` crate |

**Sources:** [sdk/Cargo.toml:42-69](), [sdk/src/lib.rs:206-214]()

## Data Model Architecture

The data model implements a two-tier architecture: an internal tier (`Store` and `Claim`) optimized for processing and validation, and a user-facing tier (`Manifest` and related structures) designed for ease of use. The `Store` converts between these representations.

### Core Data Structures Hierarchy

```mermaid
graph TD
    subgraph store_layer["Store Layer (Internal)"]
        Store["Store<br/>store.rs::Store<br/>---<br/>claims_map: HashMap&lt;String, Claim&gt;<br/>claims: Vec&lt;String&gt;<br/>provenance_path: Option&lt;String&gt;<br/>ctp: CertificateTrustPolicy<br/>remote_url: Option&lt;String&gt;"]
    end
    
    subgraph claim_layer["Claim Layer (Internal)"]
        Claim["Claim<br/>claim.rs::Claim<br/>---<br/>assertion_store: Vec&lt;ClaimAssertion&gt;<br/>claim_assertion_store: Vec&lt;ClaimAssertion&gt;<br/>redactions: Vec&lt;String&gt;<br/>signature_val: Vec&lt;u8&gt;<br/>update_manifest: bool"]
        
        ClaimAssertion["ClaimAssertion<br/>claim.rs::ClaimAssertion<br/>---<br/>assertion: Assertion<br/>assertion_kind: ClaimAssertionType<br/>instance: usize"]
    end
    
    subgraph manifest_layer["Manifest Layer (User-Facing)"]
        Manifest["Manifest<br/>manifest.rs::Manifest<br/>---<br/>ingredients: Vec&lt;Ingredient&gt;<br/>assertions: Vec&lt;ManifestAssertion&gt;<br/>resources: ResourceStore<br/>signature_info: Option&lt;SignatureInfo&gt;"]
        
        ManifestAssertion["ManifestAssertion<br/>manifest_assertion.rs<br/>---<br/>label: String<br/>kind: ManifestAssertionKind<br/>data: Value"]
        
        Ingredient["Ingredient<br/>ingredient.rs::Ingredient<br/>---<br/>title: Option&lt;String&gt;<br/>format: Option&lt;String&gt;<br/>manifest: Option&lt;Box&lt;Manifest&gt;&gt;<br/>validation_status: Vec&lt;ValidationStatus&gt;"]
    end
    
    Store -->|"claims()"| Claim
    Store -.->|"to_manifest()"| Manifest
    Claim -->|"claim_assertion_store"| ClaimAssertion
    Manifest -->|"ingredients"| Ingredient
    Manifest -->|"assertions"| ManifestAssertion
    Ingredient -.->|"nested"| Manifest
```

**Sources:** [sdk/src/store.rs:117-126](), [sdk/src/claim.rs:123-325](), [sdk/src/manifest.rs:57-141](), [sdk/src/ingredient.rs:55-153]()

## Asset Handler System

The SDK supports over 10 file formats through a plugin architecture. The `jumbf_io` module dispatches operations to format-specific handlers that implement the `AssetIO` trait for reading and writing C2PA data.

### Asset I/O Architecture and Format Routing

```mermaid
graph TD
    subgraph jumbf_io["jumbf_io Module (jumbf_io.rs)"]
        get_handler["get_assetio_handler()<br/>MIME-based dispatch"]
        load_jumbf["load_jumbf_from_stream()<br/>Extract JUMBF"]
        save_jumbf["save_jumbf_to_stream()<br/>Embed JUMBF"]
    end
    
    subgraph handlers["Format Handlers (asset_handlers/)"]
        bmff["bmff_io.rs<br/>AssetIO for BMFF<br/>---<br/>MP4, MOV, M4V,<br/>HEIC, HEIF, AVIF"]
        jpeg["jpeg_io.rs<br/>AssetIO for JPEG<br/>---<br/>APP11 segments"]
        png["png_io.rs<br/>AssetIO for PNG<br/>---<br/>caBX chunks"]
        tiff["tiff_io.rs<br/>AssetIO for TIFF<br/>---<br/>IFD tags, DNG"]
        pdf["pdf_io.rs<br/>AssetIO for PDF<br/>---<br/>feature = pdf"]
        others["Other handlers:<br/>gif_io.rs, svg_io.rs,<br/>mp3_io.rs, riff_io.rs,<br/>webp_io.rs"]
    end
    
    subgraph traits["AssetIO Trait (asset_io.rs)"]
        asset_io["AssetIO<br/>---<br/>read_cai()<br/>save_cai_store()<br/>get_object_locations()<br/>asset_patch_ref()"]
    end
    
    get_handler -->|"MIME routing"| bmff
    get_handler --> jpeg
    get_handler --> png
    get_handler --> tiff
    get_handler --> pdf
    get_handler --> others
    
    load_jumbf --> get_handler
    save_jumbf --> get_handler
    
    bmff -.->|implements| asset_io
    jpeg -.->|implements| asset_io
    png -.->|implements| asset_io
    tiff -.->|implements| asset_io
```

**Sources:** [sdk/src/jumbf_io.rs:70-98](), [sdk/src/asset_io.rs:1-50](), [sdk/src/asset_handlers/bmff_io.rs:1-50](), [sdk/src/asset_handlers/jpeg_io.rs:1-50]()

## Cryptographic Architecture

The SDK provides a dual-backend cryptographic system with abstract signing interfaces and pluggable implementations. The `Signer` and `AsyncSigner` traits allow custom signing implementations, while built-in backends support both OpenSSL and pure Rust cryptography.

### Signing and Validation Pipeline

```mermaid
graph TB
    subgraph signer_traits["Signer Abstractions (signer.rs)"]
        signer["Signer trait<br/>---<br/>sign(data) -> Vec&lt;u8&gt;<br/>alg() -> SigningAlg<br/>certs() -> Vec&lt;Vec&lt;u8&gt;&gt;<br/>time_authority_url()"]
        async_signer["AsyncSigner trait<br/>---<br/>async sign(data)<br/>async alg()<br/>async certs()"]
        ephemeral["EphemeralSigner<br/>---<br/>Self-signed temp certs"]
    end
    
    subgraph signing["Signing Operations"]
        cose_sign_fn["cose_sign()<br/>cose_sign.rs<br/>---<br/>Creates CoseSign1"]
        cose_sign_async["cose_sign_async()<br/>cose_sign.rs<br/>---<br/>Async variant"]
    end
    
    subgraph backends["Cryptographic Backends"]
        openssl_impl["OpenSSL<br/>feature = openssl<br/>---<br/>crypto/openssl/"]
        rust_crypto["Rust Native<br/>feature = rust_native_crypto<br/>---<br/>crypto/rust_native/"]
    end
    
    subgraph validation["Validation Operations"]
        verify_cose_fn["verify_cose()<br/>cose_validator.rs<br/>---<br/>Validates CoseSign1"]
        cert_trust["CertificateTrustPolicy<br/>crypto/cose.rs<br/>---<br/>add_trust_anchors()<br/>check_certificate()"]
        ocsp_check["OCSP validation<br/>crypto/ocsp.rs<br/>---<br/>OcspResponse"]
    end
    
    signer --> cose_sign_fn
    async_signer --> cose_sign_async
    ephemeral -.->|implements| signer
    
    cose_sign_fn --> openssl_impl
    cose_sign_fn --> rust_crypto
    
    verify_cose_fn --> cert_trust
    verify_cose_fn --> ocsp_check
    cert_trust --> openssl_impl
    cert_trust --> rust_crypto
```

**Sources:** [sdk/src/signer.rs:1-100](), [sdk/src/cose_sign.rs:1-50](), [sdk/src/cose_validator.rs:1-50](), [sdk/Cargo.toml:36-50]()

## Processing Flows

The SDK supports two primary workflows: manifest creation via `Builder` and manifest validation via `Reader`. Both flows use the same underlying `Store` and asset handler infrastructure but follow different code paths.

### Builder Flow: Creating and Signing Manifests

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Ctx as "Context<br/>(context.rs)"
    participant Bldr as "Builder<br/>(builder.rs)"
    participant Def as "ManifestDefinition<br/>(builder.rs)"
    participant Store as "Store<br/>(store.rs)"
    participant Sign as "Signer/AsyncSigner<br/>(signer.rs)"
    participant IO as "AssetIO handler<br/>(jumbf_io.rs)"
    
    App->>Ctx: Context::new().with_settings()
    App->>Bldr: Builder::from_context(ctx)
    App->>Bldr: with_definition(json)
    Bldr->>Def: parse ManifestDefinition
    App->>Bldr: add_assertion(label, data)
    App->>Bldr: add_ingredient_from_stream()
    App->>Bldr: sign_to_stream(format, source, dest)
    
    Bldr->>Store: commit_claim(claim)
    Store->>Store: build() - validate structure
    Bldr->>Sign: sign(claim_bytes)
    Sign-->>Bldr: signature Vec<u8>
    Bldr->>Store: set signature_val
    Bldr->>IO: save_jumbf_to_stream()
    IO-->>App: signed asset with embedded manifest
```

### Reader Flow: Loading and Validating Manifests

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Ctx as "Context<br/>(context.rs)"
    participant Rdr as "Reader<br/>(reader.rs)"
    participant IO as "AssetIO handler<br/>(jumbf_io.rs)"
    participant Store as "Store<br/>(store.rs)"
    participant Valid as "verify_cose()<br/>(cose_validator.rs)"
    participant Trust as "CertificateTrustPolicy<br/>(crypto/cose.rs)"
    
    App->>Ctx: Context::new().with_settings()
    App->>Rdr: Reader::from_context(ctx)
    App->>Rdr: with_stream(format, stream)
    Rdr->>IO: load_jumbf_from_stream()
    IO-->>Rdr: JUMBF boxes (Vec<u8>)
    Rdr->>Store: Store::from_jumbf(boxes)
    
    Store->>Valid: verify_cose(cose_bytes, claim)
    Valid->>Trust: check_certificate(cert_chain)
    Trust-->>Valid: ValidationStatus
    Valid-->>Store: verification result
    Store-->>Rdr: validated Store
    Rdr->>Rdr: to_manifest(claim)
    Rdr-->>App: Manifest + ValidationResults
```

**Sources:** [sdk/src/builder.rs:472-614](), [sdk/src/reader.rs:109-259](), [sdk/src/store.rs:535-614](), [sdk/src/context.rs:1-50]()

## Configuration System

The SDK uses a `Context` structure to hold configuration and share it efficiently across operations. `Context` wraps `Settings` in an `Arc` for thread-safe sharing and automatic signer creation.

### Context and Settings Architecture

```mermaid
graph TB
    subgraph context_layer["Context Layer (context.rs)"]
        Context["Context<br/>---<br/>settings: Arc&lt;Settings&gt;<br/>---<br/>new()<br/>with_settings()<br/>into_shared() -> Arc&lt;Context&gt;"]
    end
    
    subgraph settings_layer["Settings Layer (settings/)"]
        Settings["Settings<br/>settings/mod.rs<br/>---<br/>trust: TrustSettings<br/>verify: VerifySettings<br/>builder: BuilderSettings"]
        
        TrustSettings["TrustSettings<br/>settings/trust.rs<br/>---<br/>trust_anchors: PEM bundle<br/>allowed_list<br/>trust_config"]
        
        BuilderSettings["BuilderSettings<br/>settings/builder.rs<br/>---<br/>signer: SignerSettings<br/>timestamp_fetch_scope<br/>ocsp_fetch_scope"]
        
        VerifySettings["VerifySettings<br/>settings/verify.rs<br/>---<br/>verify_after_sign<br/>verify_trust"]
    end
    
    subgraph signer_cfg["Signer Configuration"]
        SignerSettings["SignerSettings<br/>settings/builder.rs<br/>---<br/>cert_path, key_path<br/>signing_alg<br/>timestamp_url"]
        Signer["Signer implementation<br/>---<br/>Created from SignerSettings<br/>when needed"]
    end
    
    Context -->|"Arc&lt;Settings&gt;"| Settings
    Settings --> TrustSettings
    Settings --> BuilderSettings
    Settings --> VerifySettings
    BuilderSettings --> SignerSettings
    SignerSettings -.->|"auto-creates"| Signer
```

**Sources:** [sdk/src/context.rs:1-100](), [sdk/src/settings/mod.rs:1-50](), [sdk/src/settings/builder.rs:1-50](), [sdk/src/settings/trust.rs:1-50]()

## Resource Management

Binary resources (thumbnails, embedded data, remote manifests) are managed through a `ResourceStore` that supports both in-memory and file-based storage via the `ResourceResolver` trait.

### Resource Storage System

```mermaid
graph TB
    subgraph refs["Resource References"]
        ResourceRef["ResourceRef<br/>resource_store.rs<br/>---<br/>identifier: String<br/>format: String (MIME)<br/>hash: Option&lt;String&gt;"]
        
        UriOrResource["UriOrResource enum<br/>---<br/>ResourceRef(ResourceRef)<br/>HashedUri(HashedUri)"]
    end
    
    subgraph store["Resource Storage"]
        ResourceStore["ResourceStore<br/>resource_store.rs<br/>---<br/>resources: HashMap&lt;String, Vec&lt;u8&gt;&gt;<br/>resolver: Option&lt;ResourceResolver&gt;<br/>---<br/>get(id) -> Cow&lt;Vec&lt;u8&gt;&gt;<br/>insert(id, data)"]
        
        ResourceResolver["ResourceResolver trait<br/>---<br/>resolve(id) -> Result&lt;Vec&lt;u8&gt;&gt;<br/>---<br/>File system resolver<br/>URL resolver"]
    end
    
    subgraph usage["Used By"]
        Manifest["Manifest<br/>---<br/>thumbnail: ResourceRef<br/>resources: ResourceStore"]
        
        Ingredient["Ingredient<br/>---<br/>thumbnail: ResourceRef<br/>uses parent ResourceStore"]
    end
    
    ResourceRef --> ResourceStore
    UriOrResource --> ResourceRef
    ResourceStore -->|"optional"| ResourceResolver
    Manifest --> ResourceStore
    Ingredient --> ResourceRef
```

**Sources:** [sdk/src/resource_store.rs:43-172](), [sdk/src/manifest.rs:139-141](), [sdk/src/ingredient.rs:84-87]()

This architecture enables the c2pa-rs system to provide comprehensive C2PA functionality while maintaining flexibility, performance, and cross-platform compatibility across different use cases and deployment scenarios.

---

# Page: Workspace Structure

# Workspace Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [c2pa_c_ffi/CHANGELOG.md](c2pa_c_ffi/CHANGELOG.md)
- [c2pa_c_ffi/Cargo.toml](c2pa_c_ffi/Cargo.toml)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/Cargo.toml](cli/Cargo.toml)
- [macros/CHANGELOG.md](macros/CHANGELOG.md)

</details>



This page documents the Cargo workspace organization of the c2pa-rs repository, including member crates, shared dependencies, versioning strategy, and how the workspace configuration coordinates builds across all components.

For information about platform-specific build configurations and cross-compilation, see [Platform Support](#1.3). For details about the overall architecture and how components interact, see [Architecture](#1.1).

## Workspace Overview

The c2pa-rs repository is organized as a Cargo workspace, which allows multiple related packages to share dependencies, build configurations, and release processes. The workspace contains six member crates that serve different purposes within the C2PA ecosystem.

### Workspace Members

```mermaid
graph TB
    Root["Cargo.toml<br/>(workspace root)"]
    
    SDK["sdk/<br/>c2pa crate<br/>Core Rust library"]
    CLI["cli/<br/>c2patool crate<br/>Command-line tool"]
    FFI["c2pa_c_ffi/<br/>c2pa-c-ffi crate<br/>C bindings"]
    Macros["macros/<br/>c2pa_macros crate<br/>Proc macros"]
    Export["export_schema/<br/>Binary utility"]
    MakeTest["make_test_images/<br/>Binary utility"]
    
    Root -->|"members"| SDK
    Root -->|"members"| CLI
    Root -->|"members"| FFI
    Root -->|"members"| Macros
    Root -->|"members"| Export
    Root -->|"members"| MakeTest
    
    CLI -->|"depends on"| SDK
    FFI -->|"depends on"| SDK
    Export -->|"depends on"| SDK
    MakeTest -->|"depends on"| SDK
```

**Sources:** [Cargo.toml:1-24]()

The workspace is defined in the root `Cargo.toml` with the following members:

| Member | Package Name | Type | Purpose |
|--------|-------------|------|---------|
| `sdk` | `c2pa` | Library | Core C2PA implementation in Rust |
| `cli` | `c2patool` | Binary | Command-line tool for C2PA operations |
| `c2pa_c_ffi` | `c2pa-c-ffi` | Library (cdylib/staticlib) | C/C++ language bindings |
| `macros` | `c2pa_macros` | Proc-macro | Procedural macros used by the SDK |
| `export_schema` | `export_schema` | Binary | Utility to export JSON schemas |
| `make_test_images` | `make_test_images` | Binary | Utility to generate test fixtures |

**Sources:** [Cargo.toml:4-11](), [cli/Cargo.toml:2](), [c2pa_c_ffi/Cargo.toml:2]()

## Versioning Strategy

### Workspace Version Sharing

The workspace uses Cargo's workspace version inheritance feature to maintain consistent versioning across publishable crates:

```mermaid
graph LR
    WorkspacePackage["[workspace.package]<br/>version = '0.78.2'"]
    
    C2PA["c2pa crate<br/>version = 0.78.2"]
    C2PATOOL["c2patool crate<br/>version = 0.26.37"]
    FFI["c2pa-c-ffi crate<br/>version = 0.78.2"]
    MACROS["c2pa_macros crate<br/>version = 0.78.2"]
    
    WorkspacePackage -.->|"workspace = true"| C2PA
    WorkspacePackage -.->|"workspace = true"| FFI
    WorkspacePackage -.->|"workspace = true"| MACROS
    
    C2PATOOL -->|"independent versioning"| C2PATOOL
```

**Sources:** [Cargo.toml:14-15](), [c2pa_c_ffi/Cargo.toml:4]()

The workspace defines a shared version setting at `[workspace.package]`:

```toml
[workspace.package]
version = "0.78.2"
```

Member crates can inherit this version by specifying:

```toml
version.workspace = true
```

This approach ensures that `c2pa`, `c2pa-c-ffi`, and `c2pa_macros` maintain synchronized version numbers. The `c2patool` CLI uses independent versioning (currently `0.26.37`) as it follows a different release cadence focused on user-facing features rather than API compatibility.

**Sources:** [Cargo.toml:14-15](), [cli/Cargo.toml:4]()

### Semantic Versioning Policy

All crates follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html) with one exception common in the Rust ecosystem: the minimum supported Rust version (MSRV) may be increased without a major version bump.

**Sources:** [cli/CHANGELOG.md:264-265](), [c2pa_c_ffi/CHANGELOG.md:307-308]()

## Dependency Management

### Workspace Dependencies

The workspace defines shared dependency configurations that member crates can reference:

```toml
[workspace.dependencies]
c2pa = { path = "sdk", default-features = false }
```

This allows member crates to depend on the SDK without duplicating configuration:

```toml
# In cli/Cargo.toml
[dependencies]
c2pa = { path = "../sdk", version = "0.78.2", features = [...] }

# In c2pa_c_ffi/Cargo.toml
[dependencies]
c2pa = { path = "../sdk", version = "0.78.2", default-features = false, features = [...] }
```

**Sources:** [Cargo.toml:17-18](), [cli/Cargo.toml:31-36](), [c2pa_c_ffi/Cargo.toml:31-35]()

### Dependency Lock File

The workspace maintains a single `Cargo.lock` file at the root that locks all dependencies for all member crates. This ensures reproducible builds and consistent dependency resolution across the entire workspace.

```mermaid
graph TD
    CargoLock["Cargo.lock<br/>(319.02 importance)"]
    
    SDKDeps["SDK dependencies<br/>~150 direct + transitive"]
    CLIDeps["CLI dependencies<br/>anyhow, clap, serde, etc."]
    FFIDeps["C FFI dependencies<br/>cbindgen, scopeguard, etc."]
    
    CargoLock -->|"locks versions for"| SDKDeps
    CargoLock -->|"locks versions for"| CLIDeps
    CargoLock -->|"locks versions for"| FFIDeps
    
    SDKDeps -->|"shared with"| CLIDeps
    SDKDeps -->|"shared with"| FFIDeps
```

**Sources:** [Cargo.lock:1-3]()

The lock file is version-controlled and uses format version 4. Key dependencies include:

| Category | Examples | Purpose |
|----------|----------|---------|
| Cryptography | `openssl`, `p256`, `p384`, `rsa`, `ed25519-dalek` | Signing and validation |
| Serialization | `serde`, `serde_json`, `ciborium` (CBOR) | Data encoding/decoding |
| Image Processing | `image`, `png_pong`, `img-parts` | Asset manipulation |
| HTTP | `reqwest`, `ureq` | Network operations |
| CLI | `clap` | Command-line parsing (c2patool only) |
| FFI | `cbindgen` | C header generation (c2pa-c-ffi only) |

**Sources:** [Cargo.lock:443-543]() (c2pa dependencies), [cli/Cargo.toml:28-48](), [c2pa_c_ffi/Cargo.toml:30-51]()

## Build Configuration

### Shared Build Profiles

The workspace defines release build optimizations that apply to all member crates:

```toml
[profile.release]
strip = true  # Automatically strip symbols from the binary.
opt-level = 3
lto = "thin"  # Link time optimization.
```

These settings:
- **strip = true**: Removes debug symbols to reduce binary size
- **opt-level = 3**: Maximum optimization for performance
- **lto = "thin"**: Enables thin link-time optimization for faster builds than full LTO while maintaining good performance

**Sources:** [Cargo.toml:20-23]()

### Cargo Resolver

The workspace uses Cargo resolver version 3:

```toml
[workspace]
resolver = "3"
```

This resolver version provides improved dependency resolution, particularly for handling target-specific dependencies and feature unification.

**Sources:** [Cargo.toml:2]()

## Directory Structure

### Workspace Layout

```mermaid
graph TD
    Root["/"]
    
    SDK["sdk/<br/>c2pa library"]
    CLI["cli/<br/>c2patool binary"]
    FFI["c2pa_c_ffi/<br/>C bindings"]
    Macros["macros/<br/>proc macros"]
    Export["export_schema/"]
    MakeTest["make_test_images/"]
    
    CargoToml["Cargo.toml<br/>(workspace)"]
    CargoLock["Cargo.lock"]
    Makefile["Makefile"]
    
    Root --> SDK
    Root --> CLI
    Root --> FFI
    Root --> Macros
    Root --> Export
    Root --> MakeTest
    Root --> CargoToml
    Root --> CargoLock
    Root --> Makefile
    
    SDK --> SDKCargoToml["Cargo.toml"]
    SDK --> SDKSrc["src/"]
    SDK --> SDKTests["tests/"]
    
    CLI --> CLICargoToml["Cargo.toml"]
    CLI --> CLISrc["src/"]
    CLI --> CLIChangelog["CHANGELOG.md"]
    
    FFI --> FFICargoToml["Cargo.toml"]
    FFI --> FFISrc["src/"]
    FFI --> FFIChangelog["CHANGELOG.md"]
```

**Sources:** [Cargo.toml:4-11]()

Each member crate follows standard Rust project structure:

```
<member>/
├── Cargo.toml          # Crate manifest
├── CHANGELOG.md        # Version history (for published crates)
├── src/                # Source code
│   ├── lib.rs or main.rs
│   └── ...
├── tests/              # Integration tests
└── benches/            # Benchmarks (if applicable)
```

### Release Artifacts

Member crates that are published to crates.io maintain individual CHANGELOGs:

- **c2patool**: [cli/CHANGELOG.md]() - 130.10 importance
- **c2pa-c-ffi**: [c2pa_c_ffi/CHANGELOG.md]() - 71.22 importance  
- **c2pa_macros**: [macros/CHANGELOG.md]() - 1.16 importance

The `c2pa` SDK's changelog is maintained separately in the sdk directory.

**Sources:** [cli/CHANGELOG.md:1-6](), [c2pa_c_ffi/CHANGELOG.md:1-6](), [macros/CHANGELOG.md:1-6]()

## Development Tooling

### Makefile Targets

The workspace includes a Makefile for common development tasks:

| Target | Purpose | Workspace Scope |
|--------|---------|-----------------|
| `check-format` | Verify code formatting | All members |
| `check-docs` | Build documentation | All members with `--workspace` |
| `clippy` | Run linter | All members with `--all-targets` |
| `test-local` | Run tests | All members with `--all-targets` |
| `test-wasm` | WASM tests | SDK only |
| `test-wasi` | WASI tests | SDK only |
| `fmt` | Auto-format code | All members |
| `schema` | Export JSON schemas | Runs `export_schema` binary |
| `images` | Generate test images | Runs `make_test_images` binary |

**Sources:** [Makefile:16-62]()

The Makefile uses platform detection to handle OS-specific differences:

```makefile
ifeq ($(OS),Windows_NT)
	PLATFORM := win
else
	UNAME := $(shell uname)
	ifeq ($(UNAME),Linux)
		PLATFORM := linux
	endif
	ifeq ($(UNAME),Darwin)
		PLATFORM := mac
	endif
endif
```

**Sources:** [Makefile:4-14]()

### Workspace vs Member Commands

When working with the workspace:

```bash
# Run commands for all members
cargo test --workspace
cargo clippy --workspace

# Run commands for specific member
cargo test -p c2pa
cargo build -p c2patool

# Run from member directory
cd cli && cargo test
```

The workspace configuration ensures that shared dependencies are built once and reused across all members, significantly improving build times.

**Sources:** [Makefile:20-44]()

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/beta-preflight.yml](.github/workflows/beta-preflight.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tier-1a.yml](.github/workflows/tier-1a.yml)
- [.github/workflows/tier-1b.yml](.github/workflows/tier-1b.yml)
- [.gitignore](.gitignore)
- [docs/support-tiers.md](docs/support-tiers.md)

</details>



The c2pa-rs repository implements a tiered platform support system that defines testing requirements and guarantees for different build configurations. This system ensures that critical platforms receive comprehensive testing while managing CI resource usage efficiently.

This page documents the support tier definitions, platform targets, and the CI/CD workflows that enforce these requirements. For information about the overall repository structure, see [Workspace Structure](#1.2). For details about building the codebase for specific platforms, see [Build System](#5.3).

## Overview of the Tiered Support System

The c2pa-rs project defines four support tiers (1A, 1B, 2, and 3) that specify testing requirements and stability guarantees for different platform configurations. This approach is inspired by the Rust language project's [Target Tier Policy](https://doc.rust-lang.org/rustc/target-tier-policy.html).

Each tier defines:
- **When** tests run (every commit, every release, or on-demand)
- **What** is tested (full test suite, build-only, or selective tests)
- **Quality guarantees** (blocking vs. advisory status)
- **Artifact publication** (whether binaries are published for releases)

**Tiered Testing Strategy**

```mermaid
graph TD
    Commit["Git Commit / PR"]
    
    subgraph "Immediate Validation"
        T1A["Tier 1A Tests"]
        T1A_Platforms["Ubuntu x86_64<br/>Windows ARM64<br/>Wasm<br/>WASI"]
        T1A_Status{{"All Pass?"}}
    end
    
    subgraph "Release Validation"
        Label["PR Label: check-release"]
        T1B["Tier 1B Tests"]
        T1B_Platforms["MacOS (Intel + ARM)<br/>Windows x86_64<br/>Ubuntu ARM64<br/>MSRV validation"]
        T2["Tier 2 Builds"]
        T2_Platforms["iOS<br/>Android<br/>Emscripten"]
        T1B_Status{{"All Pass?"}}
    end
    
    Release["Release Approved"]
    Publish["Publish Binaries"]
    
    Commit --> T1A
    T1A --> T1A_Platforms
    T1A_Platforms --> T1A_Status
    T1A_Status -->|"No"| Block1["❌ PR Blocked"]
    T1A_Status -->|"Yes"| Mergeable["✓ PR Can Merge"]
    
    Mergeable -.->|"Optional"| Label
    Label --> T1B
    T1B --> T1B_Platforms
    T1B --> T2
    T2 --> T2_Platforms
    T1B_Platforms --> T1B_Status
    T2_Platforms --> T1B_Status
    T1B_Status -->|"No"| Block2["❌ Release Blocked"]
    T1B_Status -->|"Yes"| Release
    
    Release --> Publish
```

Sources: [docs/support-tiers.md:1-124](), [.github/workflows/tier-1a.yml:1-635](), [.github/workflows/tier-1b.yml:1-203]()

## Build Configuration Components

A **build configuration** in c2pa-rs specifies multiple dimensions that affect how the code is compiled and tested:

| Component | Description | Example Values |
|-----------|-------------|----------------|
| **Rust Target Triple** | Platform architecture and ABI | `x86_64-unknown-linux-gnu`, `aarch64-apple-darwin`, `wasm32-unknown-unknown` |
| **Rust Version** | Compiler version | `stable` (latest stable), `MSRV` (minimum supported: 1.88.0) |
| **Feature Flags** | Cargo features enabled | `all`, `openssl`, `rust_native_crypto`, `file_io`, `fetch_remote_manifests` |
| **Crypto Library** | Cryptography implementation | `openssl` (system OpenSSL), `rust_native_crypto` (pure Rust) |
| **C Library** | System C library (Linux only) | `glibc`, `musl` |
| **Runner Image** | GitHub-hosted runner | `ubuntu-latest`, `macos-latest`, `windows-latest`, `windows-11-arm` |

**Feature Flag Extraction from Metadata**

The CI workflows dynamically extract feature flags from the `c2pa` crate's `Cargo.toml` metadata, then separate them into OpenSSL and Rust native crypto variants:

```mermaid
graph LR
    Metadata["cargo metadata"]
    Extract["Extract c2pa features"]
    
    OpenSSL["OPENSSL_FEATURES<br/>all features except rust_native_crypto"]
    RustNative["RUST_NATIVE_FEATURES<br/>all features except openssl"]
    
    Metadata --> Extract
    Extract --> OpenSSL
    Extract --> RustNative
    
    OpenSSL --> JobsOpenSSL["OpenSSL Test Jobs"]
    RustNative --> JobsRustNative["Rust Native Crypto Test Jobs"]
```

Sources: [.github/workflows/tier-1a.yml:29-50](), [.github/workflows/tier-1b.yml:20-44]()

## Tier 1A: Continuous Validation

**Tier 1A** configurations receive the most rigorous testing, running on **every commit** to `main` or `v1_api` branches and on every pull request.

### Requirements

- Tests run automatically on every commit and PR
- Full test suite must pass (unit tests, integration tests, doc tests)
- Code coverage is collected and reported to Codecov
- **PR is blocked** if any test fails
- Tests run with both `openssl` and `rust_native_crypto` feature sets where applicable

### Tier 1A Platform Matrix

| Component | Platform Target | Rust Version | Features | Crypto | Notes |
|-----------|----------------|--------------|----------|--------|-------|
| **c2pa SDK** | `x86_64-unknown-linux-gnu` | `stable` | `all` | `openssl` + `rust_native_crypto` | Ubuntu runner, glibc |
| **c2pa SDK** | `aarch64-pc-windows-msvc` | `stable` | `all` | `openssl` + `rust_native_crypto` | Windows ARM runner |
| **c2pa SDK** | `wasm32-unknown-unknown` | `stable` | `fetch_remote_manifests` | `rust_native_crypto` | Browser-based tests |
| **c2pa SDK** | `wasm32-wasip2` | `nightly-2026-01-16` | `all` | `rust_native_crypto` | WASI preview 2 |
| **c2pa-c-ffi** | `x86_64-unknown-linux-gnu` | `stable` | `all` | `openssl` + `rust_native_crypto` | Ubuntu runner, glibc |
| **c2pa-c-ffi** | `aarch64-pc-windows-msvc` | `stable` | `all` | `openssl` + `rust_native_crypto` | Windows ARM runner |
| **c2patool** | `x86_64-unknown-linux-gnu` | `stable` | `all` | `openssl` + `rust_native_crypto` | Ubuntu runner, glibc |
| **c2patool** | `aarch64-pc-windows-msvc` | `stable` | `all` | `openssl` + `rust_native_crypto` | Windows ARM runner |

**Tier 1A Workflow Jobs**

```mermaid
graph TB
    subgraph "tier-1a.yml Workflow"
        GetFeatures["get-features<br/>Extract feature sets"]
        
        TestsOpenSSL["tests-openssl<br/>Ubuntu + OpenSSL<br/>Code coverage"]
        TestsRustNative["tests-rust-native-crypto<br/>Ubuntu + Rust crypto<br/>Code coverage"]
        TestsCLI["tests-cli<br/>c2patool tests<br/>Code coverage"]
        
        TestsWinARM_OpenSSL["tests-windows-arm-openssl<br/>Windows ARM + OpenSSL"]
        TestsWinARM_Rust["tests-windows-arm-rust-native-crypto<br/>Windows ARM + Rust crypto"]
        
        TestsWasm["tests-wasm<br/>wasm32-unknown-unknown<br/>Chrome + wasm-bindgen-test-runner"]
        TestsWasi["tests-wasi<br/>wasm32-wasip2<br/>Wasmtime runner"]
        
        Docs["docs_rs<br/>Preflight docs.rs build"]
        DocTests["doc-tests<br/>Run documentation tests"]
        
        Check["cargo-check<br/>Default features build"]
        Lock["cargo-lock<br/>Verify Cargo.lock is up to date"]
        
        Clippy["clippy_check<br/>Lint with Clippy"]
        Fmt["cargo_fmt<br/>Code formatting check"]
        Deny["cargo-deny<br/>License and security audit"]
        
        Benchmarks["benchmarks<br/>CodSpeed performance tracking"]
        
        GetFeatures --> TestsOpenSSL
        GetFeatures --> TestsRustNative
        GetFeatures --> TestsCLI
        GetFeatures --> TestsWinARM_OpenSSL
        GetFeatures --> TestsWinARM_Rust
        GetFeatures --> TestsWasm
        GetFeatures --> TestsWasi
        GetFeatures --> DocTests
        GetFeatures --> Clippy
    end
    
    Codecov["Codecov Upload<br/>Coverage reporting"]
    
    TestsOpenSSL --> Codecov
    TestsRustNative --> Codecov
    TestsCLI --> Codecov
```

Sources: [.github/workflows/tier-1a.yml:28-635](), [docs/support-tiers.md:22-50]()

### Specialized Tier 1A Tests

#### WASM Browser Testing

The `tests-wasm` job validates WebAssembly compatibility using Chrome and the `wasm-bindgen-test-runner`:

- Target: `wasm32-unknown-unknown`
- Runner: `wasm-bindgen-test-runner` with Chrome 144
- Features: `rust_native_crypto,fetch_remote_manifests,http_reqwest`
- Timeout: 60 seconds per test

Sources: [.github/workflows/tier-1a.yml:424-471]()

#### WASI Preview 2 Testing

The `tests-wasi` job validates WASI preview 2 compatibility using Wasmtime:

- Target: `wasm32-wasip2`
- Rust: `nightly-2026-01-16` (required for WASI stdlib APIs)
- Runner: Wasmtime with CLI and HTTP support
- Environment: `RUST_MIN_STACK=16777216` (increased stack size)

Sources: [.github/workflows/tier-1a.yml:510-558]()

#### Windows ARM Native Testing

Unlike other platforms that use emulation or cross-compilation, Windows ARM tests run natively on `windows-11-arm` runners:

- Platform: `aarch64-pc-windows-msvc`
- Runner: `windows-11-arm` (native ARM64 execution)
- Tests both `openssl` and `rust_native_crypto` feature sets

Sources: [.github/workflows/tier-1a.yml:214-273]()

## Tier 1B: Release Validation

**Tier 1B** configurations are tested when preparing releases or when explicitly requested via PR labels. These represent platforms with high confidence but less frequent validation needs.

### Requirements

- Tests run on releases or when PR has `check-release` label
- Same comprehensive test suite as Tier 1A
- **Release is blocked** if any test fails
- Tests run with both `openssl` and `rust_native_crypto` where applicable
- Tests run against both `stable` and `MSRV` (Minimum Supported Rust Version: 1.88.0)

### Triggering Tier 1B Tests

To run Tier 1B tests on a pull request, add the `check-release` label:

```mermaid
graph LR
    PR["Pull Request"]
    Label["Add 'check-release' label"]
    Trigger["Tier 1B Workflow Triggered"]
    Matrix["Multi-OS Matrix Build"]
    
    PR --> Label
    Label --> Trigger
    Trigger --> Matrix
    
    Matrix --> MacOS["macOS Tests<br/>stable + MSRV"]
    Matrix --> Windows["Windows x86_64 Tests<br/>stable + MSRV"]
    Matrix --> Ubuntu["Ubuntu x86_64 Tests<br/>MSRV only"]
    Matrix --> UbuntuARM["Ubuntu ARM64 Tests<br/>stable + MSRV<br/>(cross-compiled)"]
```

Sources: [.github/workflows/tier-1b.yml:11-23](), [docs/support-tiers.md:52-86]()

### Tier 1B Platform Matrix

| Component | Platform Target | Rust Versions | Features | Crypto | Notes |
|-----------|----------------|---------------|----------|--------|-------|
| **c2pa SDK** | `x86_64-unknown-linux-gnu` | `MSRV` (1.88.0) | `all` | `openssl` + `rust_native_crypto` | glibc |
| **c2pa SDK** | `aarch64-unknown-linux-gnu` | `stable` + `MSRV` | `all` | `openssl` + `rust_native_crypto` | Cross-compiled |
| **c2pa SDK** | `aarch64-apple-darwin` | `stable` + `MSRV` | `all` | `openssl` + `rust_native_crypto` | macOS ARM |
| **c2pa SDK** | `x86_64-pc-windows-msvc` | `stable` + `MSRV` | `all` | `openssl` + `rust_native_crypto` | Windows x64 |
| **c2pa-c-ffi** | Same as SDK | Same as SDK | Same as SDK | Same as SDK | Same configurations |
| **c2patool** | Same as SDK | Same as SDK | Same as SDK | Same as SDK | Same configurations |

**Tier 1B Workflow Structure**

```mermaid
graph TB
    subgraph "tier-1b.yml Workflow"
        Condition{{"PR labeled<br/>check-release?"}}
        
        GetFeatures["get-features<br/>Extract feature sets"]
        
        TestsOpenSSL["tests-openssl<br/>Matrix: 3 OS × 2 Rust versions"]
        TestsRustNative["tests-rust-native-crypto<br/>Matrix: 3 OS × 2 Rust versions"]
        
        TestsCross["tests-cross<br/>aarch64-unknown-linux-gnu<br/>Cross-compilation<br/>2 Rust versions"]
        
        MinVersions["test-direct-minimal-versions<br/>Test with minimum dependency versions<br/>nightly-2025-12-06<br/>3 OS"]
        
        UnusedDeps["unused_deps<br/>cargo-udeps<br/>Detect unused dependencies<br/>nightly-2025-12-06"]
    end
    
    Condition -->|"Yes"| GetFeatures
    Condition -->|"No"| Skip["Workflow Skipped"]
    
    GetFeatures --> TestsOpenSSL
    GetFeatures --> TestsRustNative
    GetFeatures --> TestsCross
    GetFeatures --> MinVersions
    GetFeatures --> UnusedDeps
```

Sources: [.github/workflows/tier-1b.yml:19-203]()

### Cross-Compilation Testing

The `tests-cross` job validates ARM64 Linux builds using the `cross` tool:

- Target: `aarch64-unknown-linux-gnu`
- Tool: `cross` (cross-compilation framework)
- Tests: Library and binary tests only (integration tests excluded)
- Rationale: Native execution not available in CI environment

Sources: [.github/workflows/tier-1b.yml:108-144]()

### Minimum Dependency Versions

The `test-direct-minimal-versions` job ensures compatibility with the oldest allowed versions of direct dependencies:

- Rust version: `nightly-2025-12-06` (requires `-Z direct-minimal-versions`)
- Purpose: Validates that minimum version constraints in `Cargo.toml` are accurate
- Platforms: Windows, macOS, Ubuntu

Sources: [.github/workflows/tier-1b.yml:145-173]()

## Tier 2: Build-Only Validation

**Tier 2** configurations have builds validated but may not have full test suites running. This tier is typically used for platforms where native execution is not available in CI.

### Requirements

- Builds must succeed for releases (blocking)
- May be triggered by `release-readiness` label on PRs (advisory)
- Subset of test suite may run if execution environment is available
- Build artifacts published to GitHub Releases for selected configurations

### Tier 2 Platform Matrix

| Component | Platform Target | Features | Crypto | Artifacts Published |
|-----------|----------------|----------|--------|---------------------|
| **c2pa SDK** | `x86_64-unknown-linux-gnu` | `none` | `openssl` | No |
| **c2pa SDK** | iOS: `aarch64-apple-ios`, `x86_64-apple-ios`, `aarch64-apple-ios-sim` | `file_io` | `rust_native_crypto` | No |
| **c2pa SDK** | Android: `aarch64-linux-android`, `armv7-linux-androideabi`, `i686-linux-android`, `x86_64-linux-android` | `file_io` | `rust_native_crypto` | No |
| **c2pa-c-ffi** | `x86_64-unknown-linux-gnu` | `file_io` | `rust_native_crypto` | **Yes** |
| **c2pa-c-ffi** | `aarch64-apple-darwin` | `file_io` | `rust_native_crypto` | **Yes** |
| **c2pa-c-ffi** | `x86_64-pc-windows-msvc` | `file_io` | `rust_native_crypto` | **Yes** |
| **c2pa-c-ffi** | `wasm32-unknown-emscripten` | `file_io`, `fetch_remote_manifests` | `rust_native_crypto` | **Yes** |
| **c2pa-c-ffi** | iOS: `aarch64-apple-ios`, `x86_64-apple-ios`, `aarch64-apple-ios-sim` | `file_io` | `rust_native_crypto` | **Yes** |
| **c2pa-c-ffi** | Android: All Android targets | `file_io` | `rust_native_crypto` | **Yes** |

Sources: [docs/support-tiers.md:87-118]()

### Mobile Platform Builds

Tier 2 includes iOS and Android builds, which are compiled but not executed natively in CI:

**iOS Targets:**
- Device: `aarch64-apple-ios`
- Simulator (Intel): `x86_64-apple-ios`
- Simulator (ARM): `aarch64-apple-ios-sim`

**Android Targets:**
- ARM64: `aarch64-linux-android`
- ARMv7: `armv7-linux-androideabi`
- x86: `i686-linux-android`
- x86_64: `x86_64-linux-android`

### Emscripten WebAssembly

The `wasm32-unknown-emscripten` target produces WASM modules with Emscripten runtime:

- Features: `file_io`, `fetch_remote_manifests`
- Crypto: `rust_native_crypto` only (OpenSSL not available)
- Build flags: `-pthread`, `-sSIDE_MODULE` for threading support

Sources: [docs/support-tiers.md:102-118]()

## Tier 3: Experimental

**Tier 3** configurations are experimental and minimally supported. They have been shown to work at one time but receive no ongoing validation.

There are currently **no Tier 3 configurations** actively maintained in c2pa-rs.

Sources: [docs/support-tiers.md:119-124]()

## Release Binary Publication

When a release is tagged, the `release.yml` workflow publishes pre-built binaries for `c2patool` and `c2pa-c-ffi`.

### c2patool Binary Publication

The `publish-c2patool-binaries` job builds universal binaries for three platforms:

```mermaid
graph TB
    ReleaseTag["Git tag: c2patool-vX.Y.Z"]
    
    subgraph "Build Matrix"
        MacOS["macOS-latest<br/>Universal Binary<br/>(Intel + ARM)"]
        Ubuntu["ubuntu-latest<br/>x86_64-unknown-linux-gnu"]
        Windows["windows-latest<br/>x86_64-pc-windows-msvc"]
    end
    
    subgraph "Artifacts Generated"
        MacBin["c2patool_mac_universal.zip"]
        LinuxBin["c2patool_linux_intel.tar.gz"]
        WinBin["c2patool_win_intel.zip"]
        
        MacSBOM["SPDX SBOM (macOS)"]
        LinuxSBOM["SPDX SBOM (Linux)"]
        WinSBOM["SPDX SBOM (Windows)"]
    end
    
    GitHubRelease["GitHub Release Page<br/>Binaries + SBOMs attached"]
    
    ReleaseTag --> MacOS
    ReleaseTag --> Ubuntu
    ReleaseTag --> Windows
    
    MacOS --> MacBin
    Ubuntu --> LinuxBin
    Windows --> WinBin
    
    MacOS --> MacSBOM
    Ubuntu --> LinuxSBOM
    Windows --> WinSBOM
    
    MacBin --> GitHubRelease
    LinuxBin --> GitHubRelease
    WinBin --> GitHubRelease
    MacSBOM --> GitHubRelease
    LinuxSBOM --> GitHubRelease
    WinSBOM --> GitHubRelease
```

Sources: [.github/workflows/release.yml:173-248]()

### c2pa-c-ffi Binary Publication

The Tier 2 workflow builds and publishes C FFI binaries for multiple platforms. These are published to GitHub Releases when a `c2pa-c-ffi-vX.Y.Z` tag is created.

**Published Artifacts:**
- Desktop: Linux (x86_64), macOS (universal), Windows (x86_64)
- Mobile: iOS (device + simulators), Android (all architectures)
- Web: Emscripten WASM module

Sources: [docs/support-tiers.md:108-118]()

## Quality Gates and Checks

All Tier 1A tests include several quality gates that must pass:

### Code Quality Checks

| Check | Tool | Purpose | Blocking |
|-------|------|---------|----------|
| **Linting** | `clippy` | Catch common mistakes and enforce idioms | Yes |
| **Formatting** | `rustfmt` | Ensure consistent code style | Yes |
| **License Audit** | `cargo-deny` | Check license compatibility | Yes |
| **Security Audit** | `cargo-deny` | Check for known vulnerabilities | Yes |
| **API Stability** | `cargo-semver-checks` | Verify semantic versioning compliance | Yes (in release-plz) |
| **Unused Dependencies** | `cargo-udeps` | Detect unused dependencies | Advisory (Tier 1B only) |
| **Code Coverage** | `cargo-llvm-cov` + Codecov | Track test coverage | Advisory |

**Quality Gate Workflow**

```mermaid
graph LR
    PR["Pull Request"]
    
    subgraph "Automated Quality Checks"
        Clippy["clippy_check<br/>Lint code"]
        Fmt["cargo_fmt<br/>Check formatting"]
        Deny["cargo-deny<br/>License + security audit"]
        Lock["cargo-lock<br/>Verify lockfile"]
    end
    
    AllPass{{"All Pass?"}}
    
    PR --> Clippy
    PR --> Fmt
    PR --> Deny
    PR --> Lock
    
    Clippy --> AllPass
    Fmt --> AllPass
    Deny --> AllPass
    Lock --> AllPass
    
    AllPass -->|"Yes"| Merge["✓ Can Merge"]
    AllPass -->|"No"| Block["❌ PR Blocked"]
```

Sources: [.github/workflows/tier-1a.yml:559-635]()

### Clippy Configuration

The `clippy_check` job runs with `-Dwarnings` to treat all warnings as errors:

```bash
cargo clippy --features "$FEATURES" --all-targets -- -Dwarnings
```

Sources: [.github/workflows/tier-1a.yml:584-589]()

### Code Formatting

The `cargo_fmt` job uses a pinned nightly version for consistent formatting:

```bash
cargo +nightly-2026-01-16 fmt --all -- --check
```

Sources: [.github/workflows/tier-1a.yml:612-613]()

## MSRV Policy

The c2pa-rs project maintains a **Minimum Supported Rust Version (MSRV)** of **1.88.0**. This is validated in Tier 1B tests.

**MSRV Validation Strategy:**

1. Tier 1A tests run with `stable` only for fast feedback
2. Tier 1B tests run with both `stable` and `MSRV` (1.88.0)
3. Release is blocked if MSRV tests fail
4. MSRV bumps require at least a minor version bump

Sources: [.github/workflows/tier-1b.yml:56-107](), [docs/support-tiers.md:17-18]()

## Beta Preflight Testing

The `beta-preflight.yml` workflow tests compatibility with upcoming Rust releases:

- Triggered manually via workflow dispatch
- Runs same test suite as Tier 1A but with `beta` Rust toolchain
- Purpose: Identify compatibility issues before stable release
- Advisory only (does not block PRs or releases)

Sources: [.github/workflows/beta-preflight.yml:1-249]()

## Platform-Specific Notes

### macOS Universal Binaries

For `c2patool` releases, macOS builds create universal binaries containing both Intel and ARM code:

- Target: `universal-apple-darwin`
- Artifact: `c2patool_mac_universal.zip`
- Contains: x86_64 + aarch64 code in single binary

Sources: [.github/workflows/release.yml:185-188]()

### Windows ARM Support

Windows ARM testing uses native ARM64 runners (`windows-11-arm`), not emulation:

- Runner: `windows-11-arm`
- Target: `aarch64-pc-windows-msvc`
- Tests: Both OpenSSL and Rust native crypto
- Tier: 1A (highest confidence)

Sources: [.github/workflows/tier-1a.yml:225-273](), [docs/support-tiers.md:38-45]()

### Linux ARM Cross-Compilation

Linux ARM builds use the `cross` tool for cross-compilation:

- Target: `aarch64-unknown-linux-gnu`
- Tool: `cross` (provides cross-compilation toolchain)
- Limitation: Integration tests skipped (requires native execution)

Sources: [.github/workflows/tier-1b.yml:108-144]()

## Summary

The tiered platform support system in c2pa-rs balances comprehensive testing with CI resource efficiency:

- **Tier 1A**: 4 critical platforms tested on every commit (blocking)
- **Tier 1B**: 4 additional platforms tested on releases or with labels (blocking)
- **Tier 2**: 10+ additional platforms with build validation (blocking builds, optional tests)
- **Tier 3**: Experimental platforms (no guarantees)

This system ensures that the most commonly used platforms receive immediate feedback, while less common platforms are validated before releases without slowing down development velocity.

Sources: [docs/support-tiers.md:1-124](), [.github/workflows/tier-1a.yml:1-635](), [.github/workflows/tier-1b.yml:1-203]()

---

# Page: Core SDK

# Core SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [export_schema/Cargo.toml](export_schema/Cargo.toml)
- [make_test_images/Cargo.toml](make_test_images/Cargo.toml)
- [sdk/Cargo.toml](sdk/Cargo.toml)

</details>



The Core SDK is the primary Rust library (`c2pa` crate, version 0.78.2 as of March 2026) that implements the [C2PA 2.2 technical specification](https://c2pa.org/specifications/specifications/2.2/specs/C2PA_Specification.html) and [CAWG identity assertion specification](https://cawg.io/identity). The crate is published at [crates.io/crates/c2pa](https://crates.io/crates/c2pa) with API documentation at [docs.rs/c2pa](https://docs.rs/c2pa/).

**Current Status**: Beta release (0.x.x series). Minor version increments (0.x.0) indicate breaking API changes. MSRV is Rust 1.88.0.

**Key Capabilities**:
- Create and sign C2PA v2 claims and manifests (v1 claims deprecated)
- Embed manifests in 10+ media formats (JPEG, PNG, MP4, PDF, etc.)
- Validate manifests including signature verification and certificate trust chains
- Support CAWG X.509 identity assertions
- Thread-safe configuration via `Arc<Context>` for multi-threaded applications

This page provides an overview of the SDK architecture, feature flags, supported formats, and core subsystems. For implementation details, see child pages: [Getting Started](#2.1), [Data Model](#2.2), [Builder API](#2.3), [Reader API](#2.4), [Assertions](#2.5), [Asset Handlers](#2.6), [Cryptography](#2.7), [Configuration and Trust](#2.8), and [Hashing and Integrity](#2.9).

Sources: [sdk/Cargo.toml:1-23](), [README.md:38-58](), [CHANGELOG.md:1-8]()

## Package Structure and Crate Organization

The `c2pa` crate is organized as a workspace member located at `sdk/` within the c2pa-rs repository. The crate type is `lib` with extensive module organization for different functionality areas.

**Crate Metadata**:
| Property | Value |
|----------|-------|
| Crate name | `c2pa` |
| Version | 0.78.2 (as of March 2026) |
| MSRV | 1.88.0 |
| License | MIT OR Apache-2.0 |
| Documentation | https://docs.rs/c2pa |
| Repository | https://github.com/contentauth/c2pa-rs |

### Core Module Organization

```mermaid
graph TB
    subgraph "Public API Modules"
        BuilderMod["builder.rs<br/>Builder struct + APIs"]
        ReaderMod["reader.rs<br/>Reader struct + APIs"]
        ManifestMod["manifest.rs<br/>Manifest struct"]
        AssertionsMod["assertions/<br/>Standard assertions"]
        UtilsMod["utils/<br/>Utilities"]
    end
    
    subgraph "Internal Modules"
        StoreMod["store.rs<br/>Store struct (internal)"]
        ClaimMod["claim.rs<br/>Claim struct"]
        JumbfMod["jumbf_io.rs<br/>JUMBF container I/O"]
        AssetIOMod["asset_io.rs<br/>AssetIO trait"]
    end
    
    subgraph "Format Handlers"
        JpegIO["jpeg_io.rs"]
        PngIO["png_io.rs"]
        BmffIO["bmff_io.rs"]
        Others["pdf_io.rs<br/>tiff_io.rs<br/>gif_io.rs<br/>etc."]
    end
    
    subgraph "Cryptography"
        CoseMod["cose/<br/>COSE Sign1 ops"]
        SignerMod["signer.rs<br/>Signer trait"]
        ValidatorMod["validator/<br/>Validation logic"]
    end
    
    BuilderMod --> StoreMod
    ReaderMod --> StoreMod
    StoreMod --> ClaimMod
    StoreMod --> JumbfMod
    BuilderMod --> SignerMod
    ReaderMod --> ValidatorMod
    StoreMod --> AssetIOMod
    AssetIOMod --> JpegIO
    AssetIOMod --> PngIO
    AssetIOMod --> BmffIO
    AssetIOMod --> Others
    BuilderMod --> CoseMod
    ReaderMod --> CoseMod
```

Sources: [sdk/Cargo.toml:1-91](), [README.md:38-50]()

### SDK Position in Workspace Hierarchy

```mermaid
graph TB
    subgraph "c2pa-rs Workspace"
        SDK["c2pa crate<br/>(sdk/)<br/>Core library"]
        CLI["c2patool crate<br/>(cli/)<br/>Command-line tool"]
        FFI["c2pa-c-ffi crate<br/>(c2pa-c/)<br/>C bindings"]
        Macros["c2pa_macros<br/>(macros/)<br/>Proc macros"]
        MakeTest["make_test_images<br/>Test utilities"]
        ExportSchema["export_schema<br/>JSON schema gen"]
    end
    
    subgraph "External Consumers"
        RustApps["Rust Applications"]
        CApps["C/C++ Applications"]
        WASMApps["Browser/Node.js"]
    end
    
    CLI --> SDK
    FFI --> SDK
    MakeTest --> SDK
    ExportSchema --> SDK
    
    RustApps --> SDK
    CApps --> FFI
    WASMApps --> SDK
    
    style SDK fill:#f9f9f9
```

Sources: [sdk/Cargo.toml:1-23](), [make_test_images/Cargo.toml:15-21](), [export_schema/Cargo.toml:15]()

### Dual API Pattern: Builder and Reader

The SDK provides two primary public APIs implemented as separate structs with distinct responsibilities:

**Creation Path (Builder API)**:
```mermaid
graph LR
    Input["Application Code"] --> BuilderNew["Builder::new()"]
    BuilderNew --> AddDef["Builder::from_json()"]
    AddDef --> AddIngredient["Builder::add_ingredient()"]
    AddIngredient --> Sign["Builder::sign()<br/>or sign_async()"]
    Sign --> StoreInternal["Store (internal)<br/>claim.rs"]
    StoreInternal --> COSESign["cose::sign()"]
    COSESign --> AssetEmbed["AssetIO::write()"]
    AssetEmbed --> Output["Signed Asset File"]
```

**Validation Path (Reader API)**:
```mermaid
graph LR
    Input["Signed Asset File"] --> ReaderNew["Reader::from_file()<br/>or from_stream()"]
    ReaderNew --> AssetRead["AssetIO::read()"]
    AssetRead --> StoreLoad["Store::from_jumbf()"]
    StoreLoad --> COSEVerify["cose::verify()"]
    COSEVerify --> Validate["validator::validate()"]
    Validate --> ManifestPub["Manifest (public)"]
    ManifestPub --> Output["Application Code"]
```

**Key Structs and Traits**:
| Entity | Module | Purpose |
|--------|--------|---------|
| `Builder` | `builder.rs` | Manifest creation API |
| `Reader` | `reader.rs` | Manifest validation API |
| `Store` | `store.rs` | Internal claim storage |
| `Manifest` | `manifest.rs` | Public manifest representation |
| `Signer` (trait) | `signer.rs` | Signing abstraction |
| `AssetIO` (trait) | `asset_io.rs` | Format handler abstraction |
| `Context` | `context.rs` | Thread-safe configuration |

Sources: [sdk/Cargo.toml:68-89](), [CHANGELOG.md:43-50](), [CHANGELOG.md:258-264]()

## Feature Flags

The SDK uses Cargo feature flags to enable optional functionality. Applications can select only the features they need to minimize binary size and dependencies.

### Core Features

| Feature Flag | Enabled By Default | Purpose | Key Dependencies |
|--------------|-------------------|---------|------------------|
| `default` | ✓ | Includes `openssl` and `default_http` | - |
| `openssl` | ✓ (via default) | OpenSSL cryptographic backend | `openssl = "0.10.72"` |
| `rust_native_crypto` | ✗ | Pure Rust crypto (WASM compatible) | `p256`, `p384`, `p521`, `rsa`, `ecdsa` |
| `file_io` | ✗ | Enable file system operations | None (enables path-based APIs) |
| `add_thumbnails` | ✗ | Auto-generate ingredient thumbnails | `image = "0.25.6"` |
| `pdf` | ✗ | PDF format support | `lopdf = "0.39.0"` |
| `json_schema` | ✗ | JSON schema generation for types | `schemars = "1.0.4"` |
| `fetch_remote_manifests` | ✗ | HTTP retrieval of external manifests | `wasi = "0.14.3"` (WASI only) |

### HTTP Client Features

The SDK supports multiple HTTP client implementations for different deployment scenarios:

| Feature Flag | Purpose | Backend |
|--------------|---------|---------|
| `default_http` | All HTTP clients (default) | Enables all below |
| `http_reqwest` | Async HTTP via reqwest | `reqwest = "0.12.23"` |
| `http_reqwest_blocking` | Blocking HTTP via reqwest | `reqwest` with blocking feature |
| `http_ureq` | Sync HTTP (non-WASM) | `ureq = "3.1.0"` |
| `http_wasi` | WASI HTTP support | `wasi = "0.14.3"` |
| `http_wstd` | WASI standard library HTTP | `wstd = "0.5.4"` |

### Platform-Specific Crypto Configuration

**WASM targets** (`target_arch = "wasm32"`):
- Always use `rust_native_crypto` dependencies (OpenSSL unavailable)
- See [sdk/Cargo.toml:218-231]() for WASM-specific crypto dependencies

**Non-WASM targets**:
- Default to `openssl` feature with vendored OpenSSL
- Can opt into `rust_native_crypto` for pure Rust builds
- macOS ARM64 gets optimized SHA-2 via `asm` feature: [sdk/Cargo.toml:192-193]()

### Feature Dependency Graph

```mermaid
graph TB
    Default["default feature"] --> OpenSSL["openssl"]
    Default --> DefaultHTTP["default_http"]
    DefaultHTTP --> HTTPReqwest["http_reqwest"]
    DefaultHTTP --> HTTPUreq["http_ureq"]
    DefaultHTTP --> HTTPWasi["http_wasi"]
    DefaultHTTP --> HTTPWstd["http_wstd"]
    
    AddThumbs["add_thumbnails"] --> ImageCrate["image crate"]
    PDF["pdf"] --> Lopdf["lopdf crate"]
    JsonSchema["json_schema"] --> Schemars["schemars crate"]
    
    FetchRemote["fetch_remote_manifests"] --> WasiDep["wasi crate"]
    
    RustCrypto["rust_native_crypto"] --> P256["p256"]
    RustCrypto --> P384["p384"]
    RustCrypto --> P521["p521"]
    RustCrypto --> RSA["rsa"]
    RustCrypto --> ECDSA["ecdsa"]
```

### Removed Features

The following features have been removed in recent versions:
- `v1_api` - Removed in 0.63.0 (v1 claims deprecated)
- `no_interleaved_io` - Removed in 0.66.0
- `serialize_thumbnails` - Removed in 0.68.0

Sources: [sdk/Cargo.toml:30-62](), [sdk/Cargo.toml:192-231](), [CHANGELOG.md:546-547](), [CHANGELOG.md:464](), [CHANGELOG.md:509]()

## Primary Public APIs

The SDK exposes two main entry points for C2PA operations, implemented as separate structs with distinct responsibilities.

### Builder API - Manifest Creation

The `Builder` struct ([builder.rs]()) provides the authoring interface:

**Key Constructor Methods**:
- `Builder::new()` - Create empty builder
- `Builder::from_json(manifest_json)` - Initialize from manifest definition JSON
- `Builder::from_archive(archive_path)` - Load from C2PA archive file

**Configuration Methods**:
- `add_ingredient(ingredient)` - Add source material
- `add_assertion(assertion)` - Add custom assertion
- `add_resource(uri, bytes)` - Add embedded resource (thumbnail, etc.)
- `set_thumbnail(uri, format)` - Set claim thumbnail
- `set_no_embed()` - Generate external manifest instead of embedding

**Signing Methods**:
- `sign(signer, source, dest)` - Synchronous signing with file I/O
- `sign_async(signer, source, dest)` - Async signing for network operations
- `sign_stream(signer, format, source, dest)` - Stream-based signing

**Return Types**: Produces signed asset files or `ManifestStore` objects containing the C2PA data.

### Reader API - Manifest Validation

The `Reader` struct ([reader.rs]()) provides the validation interface:

**Key Constructor Methods**:
- `Reader::from_file(path)` - Read from file (requires `file_io` feature)
- `Reader::from_stream(format, stream)` - Read from in-memory stream
- `Reader::from_manifest_data(manifest_bytes)` - Parse raw manifest data

**Validation Methods**:
- `validation_status()` - Get overall validation result
- `active_manifest()` - Get primary (most recent) manifest
- `post_validate(context)` - Perform additional CAWG identity validation

**Access Methods**:
- `manifest_store()` - Get complete store with all manifests
- `resource_to_stream(uri)` - Extract embedded resources
- `to_archive(path)` - Export to portable C2PA archive

**Return Types**: Returns `Manifest` and `ManifestStore` objects with validation metadata.

### Context-Based Configuration

Both APIs now support thread-safe configuration via `Context`:

```
use c2pa::Context;
use std::sync::Arc;

// Create context with settings
let context = Arc::new(Context::from_settings_json(settings_json)?);

// Share context across threads
let builder = Builder::from_json_with_context(manifest_json, context.clone())?;
let reader = Reader::from_file_with_context(path, context)?;
```

Sources: [CHANGELOG.md:43-50](), [CHANGELOG.md:258-264](), [CHANGELOG.md:286-293](), [README.md:64-72]()

## Supported File Formats

The SDK supports 10+ media formats through a pluggable asset handler system. Each format has a dedicated I/O module implementing the `AssetIO` trait.

### Format Support Matrix

| Format | Extension(s) | MIME Type | Handler Module | Read | Write | Notes |
|--------|-------------|-----------|----------------|------|-------|-------|
| JPEG | .jpg, .jpeg | image/jpeg | `jpeg_io.rs` | ✓ | ✓ | APP11 segment storage |
| PNG | .png | image/png | `png_io.rs` | ✓ | ✓ | caBX chunk storage |
| TIFF | .tif, .tiff | image/tiff | `tiff_io.rs` | ✓ | ✓ | IFD tag storage |
| DNG | .dng | image/x-adobe-dng | `tiff_io.rs` | ✓ | ✓ | Adobe DNG (TIFF-based) |
| GIF | .gif | image/gif | `gif_io.rs` | ✓ | ✓ | Extension block storage |
| SVG | .svg | image/svg+xml | `svg_io.rs` | ✓ | ✓ | XML metadata element |
| WebP | .webp | image/webp | `riff_io.rs` | ✓ | ✓ | RIFF chunk storage |
| MP4 | .mp4, .m4a, .m4v | video/mp4 | `bmff_io.rs` | ✓ | ✓ | UUID box storage |
| MOV | .mov | video/quicktime | `bmff_io.rs` | ✓ | ✓ | QuickTime (BMFF-based) |
| HEIC | .heic, .heif | image/heic | `bmff_io.rs` | ✓ | ✓ | HEIF format (BMFF-based) |
| AVIF | .avif | image/avif | `bmff_io.rs` | ✓ | ✓ | AV1 Image (BMFF-based) |
| WAV | .wav | audio/wav | `riff_io.rs` | ✓ | ✓ | RIFF chunk storage |
| AVI | .avi | video/avi | `riff_io.rs` | ✓ | ✓ | Multi-RIFF (AVIX) support |
| MP3 | .mp3 | audio/mpeg | `mp3_io.rs` | ✓ | ✓ | ID3v2 GEOB frame |
| PDF | .pdf | application/pdf | `pdf_io.rs` | ✓ | ✗ | Read-only (XMP metadata) |

### Asset Handler Architecture

```mermaid
graph TB
    subgraph "Public API"
        Builder["Builder API"]
        Reader["Reader API"]
    end
    
    subgraph "Asset I/O Layer"
        AssetIO["AssetIO trait<br/>asset_io.rs"]
        JumbfIO["jumbf_io.rs<br/>Format dispatcher"]
    end
    
    subgraph "Format Handlers (Implement AssetIO)"
        JPEG["jpeg_io.rs<br/>JpegIO"]
        PNG["png_io.rs<br/>PngIO"]
        BMFF["bmff_io.rs<br/>BmffIO<br/>(MP4/MOV/HEIC)"]
        TIFF["tiff_io.rs<br/>TiffIO"]
        RIFF["riff_io.rs<br/>RiffIO<br/>(WAV/WebP/AVI)"]
        GIF["gif_io.rs<br/>GifIO"]
        SVG["svg_io.rs<br/>SvgIO"]
        MP3["mp3_io.rs<br/>Mp3IO"]
        PDF["pdf_io.rs<br/>PdfIO"]
    end
    
    Builder --> AssetIO
    Reader --> AssetIO
    AssetIO --> JumbfIO
    JumbfIO --> JPEG
    JumbfIO --> PNG
    JumbfIO --> BMFF
    JumbfIO --> TIFF
    JumbfIO --> RIFF
    JumbfIO --> GIF
    JumbfIO --> SVG
    JumbfIO --> MP3
    JumbfIO --> PDF
```

### Format-Specific Storage Methods

**JPEG** (`jpeg_io.rs`): Stores C2PA data in APP11 application segments. Multiple segments used for data exceeding 65KB.

**PNG** (`png_io.rs`): Uses caBX (C2PA Box) chunks following PNG specification extensions.

**BMFF** (`bmff_io.rs`): Inserts UUID boxes with C2PA identifier. Supports fragmented video via Merkle tree hashing.

**TIFF** (`tiff_io.rs`): Uses custom IFD (Image File Directory) tags. Updated to support latest TIFF 6.0 standard.

**RIFF** (`riff_io.rs`): Adds C2PA chunks to RIFF container. Supports multi-RIFF files (AVIX for large AVI).

**GIF** (`gif_io.rs`): Uses Application Extension blocks with C2PA identifier.

**SVG** (`svg_io.rs`): Embeds as XML metadata element within SVG structure. Also supports XMP.

**MP3** (`mp3_io.rs`): Uses ID3v2 GEOB (General Encapsulated Object) frames with MIME type.

**PDF** (`pdf_io.rs`): Read-only support via XMP metadata extraction.

Sources: [sdk/Cargo.toml:127-132](), [CHANGELOG.md:207-208](), [CHANGELOG.md:264-265](), [CHANGELOG.md:183-184]()

## Core Data Structures

The SDK organizes C2PA data into several layers, from low-level storage to high-level APIs.

### Internal vs. Public Structures

```mermaid
graph TB
    subgraph "Public API Structs (User-Facing)"
        ManifestDef["ManifestDefinition<br/>JSON input for Builder"]
        ManifestPub["Manifest<br/>User-friendly view"]
        IngredientPub["Ingredient<br/>Source material"]
        AssertionsPub["Assertion types<br/>Actions, Metadata, etc."]
    end
    
    subgraph "Internal Storage (Private)"
        Store["Store<br/>Complete manifest store"]
        Claim["Claim<br/>Low-level C2PA claim"]
        ClaimAssertion["ClaimAssertion<br/>Internal assertion storage"]
    end
    
    subgraph "Serialization Layer"
        JUMBF["JUMBF boxes<br/>Binary container format"]
        CBOR["CBOR encoding<br/>c2pa_cbor crate"]
        JSON["JSON serialization<br/>serde_json"]
    end
    
    ManifestDef --> Store
    Store --> Claim
    Claim --> ClaimAssertion
    Store --> ManifestPub
    ManifestPub --> IngredientPub
    ManifestPub --> AssertionsPub
    
    Store --> JUMBF
    Claim --> CBOR
    ManifestPub --> JSON
```

### Key Struct Definitions

**`Store`** (internal, `store.rs`):
- Contains collection of `Claim` objects
- Manages JUMBF container structure
- Handles provenance chain relationships
- Not directly exposed to public API

**`Claim`** (internal, `claim.rs`):
- Low-level C2PA claim representation
- V2 claim structure (default since 0.x.x)
- Contains assertions, signature, and metadata
- CBOR-serialized for storage

**`Manifest`** (public, `manifest.rs`):
- User-friendly wrapper around `Claim`
- Provides structured access to assertions
- Includes validation status
- Implements JSON serialization via serde

**`Ingredient`** (public, `assertions/ingredient.rs`):
- Represents source materials
- Contains nested manifests (provenance chain)
- Supports both embedded and remote manifests
- Includes optional thumbnail and metadata

**`ManifestDefinition`** (public):
- JSON-serializable input format
- Used with `Builder::from_json()`
- Defines claims, assertions, and ingredients
- See manifest.json schema documentation

### Assertion Types

The SDK provides structured types for standard C2PA assertions (located in `assertions/` module):

| Assertion Type | Label | Module | Purpose |
|---------------|-------|--------|---------|
| `Actions` | `c2pa.actions` | `actions.rs` | Edit history |
| `Ingredient` | `c2pa.ingredient` | `ingredient.rs` | Source materials |
| `Thumbnail` | `c2pa.thumbnail.*` | `thumbnail.rs` | Preview images |
| `CreativeWork` | `stds.schema-org.CreativeWork` | `creative_work.rs` | Schema.org metadata (deprecated) |
| `AssertionMetadata` | `cawg.metadata` | `metadata.rs` | CAWG metadata |
| `SoftBinding` | `c2pa.soft-binding` | `soft_binding.rs` | Non-cryptographic binding |
| `BoxHash` | `c2pa.hash.boxes` | `box_hash.rs` | Structural integrity |
| `BmffHash` | `c2pa.hash.bmff` | `bmff_hash.rs` | BMFF Merkle trees |

Sources: [sdk/Cargo.toml:104](), [CHANGELOG.md:244-245](), [CHANGELOG.md:622-638]()

## Cryptographic Subsystems

The SDK implements cryptographic operations through modular backends with support for multiple signature algorithms and trust validation.

### Cryptographic Backend Selection

The SDK supports two mutually-exclusive crypto backends selected via feature flags:

**OpenSSL Backend** (default):
- Feature flag: `openssl`
- Library: OpenSSL 0.10.72 (vendored)
- Platforms: Linux, macOS, Windows (not WASM)
- Production-ready with hardware acceleration support
- Configuration: [sdk/Cargo.toml:36-38]()

**Rust Native Crypto Backend**:
- Feature flag: `rust_native_crypto`
- Libraries: RustCrypto crates (`p256`, `p384`, `p521`, `rsa`, `ecdsa`)
- Platforms: All (including WASM)
- Pure Rust, no C dependencies
- Required for WASM builds: [sdk/Cargo.toml:218-231]()

### Supported Signature Algorithms

| Algorithm | Type | Key Size | Backend Support | Notes |
|-----------|------|----------|-----------------|-------|
| ES256 | ECDSA | P-256 | Both | SHA-256 hash |
| ES384 | ECDSA | P-384 | Both | SHA-384 hash |
| ES512 | ECDSA | P-521 | Both | SHA-512 hash |
| PS256 | RSA-PSS | 2048+ bits | Both | SHA-256 hash |
| PS384 | RSA-PSS | 2048+ bits | Both | SHA-384 hash |
| PS512 | RSA-PSS | 2048+ bits | Both | SHA-512 hash |
| Ed25519 | EdDSA | 256 bits | Both | Curve25519 |

### COSE Operations Module Structure

```mermaid
graph TB
    subgraph "Public Signing Interface"
        SignerTrait["Signer trait<br/>signer.rs"]
        SigningTime["Signing time<br/>timestamp extraction"]
    end
    
    subgraph "COSE Operations (cose/ module)"
        COSESign["cose::sign()<br/>Create COSE_Sign1"]
        COSEVerify["cose::verify()<br/>Validate signature"]
        COSETimestamp["cose::timestamp<br/>RFC 3161 TSA"]
    end
    
    subgraph "Backend Implementations"
        OpenSSLImpl["OpenSSL backend<br/>(feature = openssl)"]
        RustCryptoImpl["RustCrypto backend<br/>(feature = rust_native_crypto)"]
    end
    
    subgraph "Certificate Validation"
        CertChain["Certificate chain<br/>extraction"]
        TrustPolicy["CertificateTrustPolicy<br/>trust anchor validation"]
        OCSP["OCSP validation<br/>revocation checking"]
    end
    
    SignerTrait --> COSESign
    COSESign --> OpenSSLImpl
    COSESign --> RustCryptoImpl
    COSEVerify --> OpenSSLImpl
    COSEVerify --> RustCryptoImpl
    COSEVerify --> CertChain
    CertChain --> TrustPolicy
    TrustPolicy --> OCSP
    COSESign --> COSETimestamp
```

### Time-Stamp Authority (TSA) Support

The SDK supports RFC 3161 time-stamping for trusted signing time:

- **TimeStamp Provider Trait**: Abstract interface for TSA services
- **Validation**: Verifies timestamp token signatures and certificate chains
- **Grace Period**: Configurable tolerance for timestamp validation
- **Embedded Timestamps**: Stored as assertions in the manifest

Configuration: Timestamps are optional but recommended for production use.

### Certificate Trust Validation

The SDK performs comprehensive X.509 certificate validation:

1. **Chain Validation**: Verifies certificate chain to trusted root
2. **Trust Anchors**: Configurable via `CertificateTrustPolicy`
3. **OCSP Checking**: Online Certificate Status Protocol for revocation
4. **CRL Support**: Certificate Revocation List validation
5. **CAWG Identity**: Extended validation for CAWG identity assertions

**Trust Configuration**:
- Default: Trust checking enabled
- Customizable via `Settings` and `Context`
- See [Configuration and Trust](#2.8) for details

Sources: [sdk/Cargo.toml:36-50](), [sdk/Cargo.toml:218-231](), [CHANGELOG.md:731-735](), [CHANGELOG.md:1001-1020]()

## Integration Points

The Core SDK serves as the foundation for multiple integration patterns:

1. **Direct Rust integration**: Applications directly using the `c2pa` crate
2. **CLI tool integration**: `c2patool` command-line interface
3. **C/C++ integration**: Through the `c2pa_c_ffi` bindings
4. **WebAssembly integration**: Browser and Node.js deployment
5. **Language bindings**: Python, JavaScript, and other language wrappers

Sources: [sdk/Cargo.toml:1-285](), [README.md:1-103](), [docs/usage.md:1-106]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [export_schema/Cargo.toml](export_schema/Cargo.toml)
- [make_test_images/Cargo.toml](make_test_images/Cargo.toml)
- [sdk/Cargo.toml](sdk/Cargo.toml)
- [sdk/src/builder.rs](sdk/src/builder.rs)
- [sdk/src/claim.rs](sdk/src/claim.rs)
- [sdk/src/ingredient.rs](sdk/src/ingredient.rs)
- [sdk/src/lib.rs](sdk/src/lib.rs)
- [sdk/src/manifest.rs](sdk/src/manifest.rs)
- [sdk/src/manifest_store_report.rs](sdk/src/manifest_store_report.rs)
- [sdk/src/reader.rs](sdk/src/reader.rs)
- [sdk/src/resource_store.rs](sdk/src/resource_store.rs)
- [sdk/src/store.rs](sdk/src/store.rs)
- [sdk/src/validation_status.rs](sdk/src/validation_status.rs)
- [sdk/tests/test_builder.rs](sdk/tests/test_builder.rs)

</details>



This page provides a quick start guide for using the c2pa Rust SDK to read and create C2PA manifests. It covers basic installation, reading manifests from assets, and creating signed manifests with the `Builder` and `Reader` APIs.

For detailed information about the data structures used by the SDK, see [Data Model](#2.2). For comprehensive API documentation, see [Builder API](#2.3) and [Reader API](#2.4).

---

## Installation

Add the `c2pa` crate to your `Cargo.toml`:

```toml
[dependencies]
c2pa = "0.78"  # Use the latest version
```

The SDK requires Rust 1.88.0 or newer.

### Feature Flags

The SDK provides several optional features controlled via Cargo feature flags:

| Feature | Description | Default |
|---------|-------------|---------|
| `openssl` | Use OpenSSL for cryptographic operations | ✓ |
| `rust_native_crypto` | Use pure Rust cryptography instead of OpenSSL | |
| `file_io` | Enable file-based I/O APIs | |
| `add_thumbnails` | Auto-generate thumbnails for ingredients | |
| `fetch_remote_manifests` | Fetch remote manifests over HTTP | |
| `default_http` | Enable default HTTP resolver support | ✓ |

**Note**: Either `openssl` or `rust_native_crypto` must be enabled. If both are enabled, `rust_native_crypto` takes precedence.

**Sources:** [sdk/Cargo.toml:30-59](), [README.md:74-91]()

---

## Key Components Overview

The SDK centers around three main types that work together to read and create C2PA data:

```mermaid
graph LR
    Reader["Reader<br/>(Read & Validate)"]
    Builder["Builder<br/>(Create & Sign)"]
    Context["Context<br/>(Configuration)"]
    
    Reader -->|"uses"| Context
    Builder -->|"uses"| Context
    
    Reader -->|"produces"| Manifest["Manifest<br/>(Validated Data)"]
    Builder -->|"creates"| Store["Store<br/>(Claims Collection)"]
```

### Core Types

- **`Reader`**: Reads and validates C2PA manifests from assets, producing a `Manifest` structure
- **`Builder`**: Creates new manifests with assertions and signs them with a `Signer`
- **`Context`**: Thread-safe configuration container for settings, trust anchors, and signers
- **`Manifest`**: Represents a validated C2PA manifest with claims, assertions, and ingredients
- **`Signer`**: Trait for cryptographic signing operations (various implementations available)

**Sources:** [sdk/src/reader.rs:89-121](), [sdk/src/builder.rs:369-446](), [sdk/src/context.rs](), [sdk/src/manifest.rs:56-141]()

---

## Reading a Manifest

The `Reader` API validates and extracts C2PA data from signed assets.

### Basic Reading from Stream

```rust
use c2pa::{Reader, Result};
use std::fs::File;

fn read_manifest() -> Result<()> {
    // Open the asset as a stream
    let stream = File::open("tests/fixtures/C.jpg")?;
    
    // Create a Reader and parse the manifest
    let reader = Reader::from_stream("image/jpeg", stream)?;
    
    // Access the active (most recent) manifest
    if let Some(manifest) = reader.active_manifest() {
        println!("Title: {:?}", manifest.title());
        println!("Format: {:?}", manifest.format());
    }
    
    // Get validation results
    println!("Validation state: {:?}", reader.validation_state());
    
    Ok(())
}
```

### Reading Specific Assertions

Use `Manifest::find_assertion()` to extract typed assertions from the manifest:

```rust
use c2pa::{assertions::Actions, Reader, Result};

fn read_actions() -> Result<()> {
    let stream = std::fs::File::open("tests/fixtures/C.jpg")?;
    let reader = Reader::from_stream("image/jpeg", stream)?;
    
    if let Some(manifest) = reader.active_manifest() {
        // Extract the Actions assertion
        let actions: Actions = manifest.find_assertion(Actions::LABEL)?;
        
        for action in actions.actions {
            println!("Action: {}", action.action());
        }
    }
    
    Ok(())
}
```

### Reading with Custom Configuration

Use `Context` to configure validation behavior:

```rust
use c2pa::{Context, Reader, Result, Settings};

fn read_with_config() -> Result<()> {
    // Create settings with custom trust anchors
    let settings = Settings::new()
        .with_value("verify.verify_after_reading", true)?;
    
    // Create a context with these settings
    let context = Context::new().with_settings(settings)?;
    
    // Create reader with the context
    let stream = std::fs::File::open("tests/fixtures/C.jpg")?;
    let reader = Reader::from_context(context)
        .with_stream("image/jpeg", stream)?;
    
    println!("{}", reader.json());
    
    Ok(())
}
```

### Reader Data Flow

```mermaid
graph TD
    Asset["Asset<br/>(JPEG, PNG, MP4, etc.)"]
    Stream["CAIRead Stream"]
    Reader["Reader::from_stream()"]
    Store["Store<br/>(Internal)"]
    Manifest["Manifest<br/>(User-facing)"]
    Validation["ValidationResults"]
    
    Asset -->|"Read + Seek"| Stream
    Stream -->|"format + stream"| Reader
    Reader -->|"parses JUMBF"| Store
    Store -->|"converts to"| Manifest
    Reader -->|"validates"| Validation
    
    Reader -->|".active_manifest()"| Manifest
    Reader -->|".validation_results()"| Validation
```

**Sources:** [sdk/src/reader.rs:189-240](), [sdk/src/lib.rs:31-51](), [sdk/src/manifest.rs:273-307]()

---

## Creating a Manifest

The `Builder` API creates new C2PA manifests and embeds them into assets.

### Basic Manifest Creation

```rust
use c2pa::{Builder, BuilderIntent, Context, Result};
use serde_json::json;
use std::fs::File;
use std::io::Cursor;

fn create_manifest() -> Result<()> {
    // Create context with signer configuration
    let context = Context::new()
        .with_settings(include_str!("../tests/fixtures/test_settings.toml"))?;
    
    // Create a builder with a manifest definition
    let mut builder = Builder::from_context(context)
        .with_definition(json!({
            "title": "My Photo",
            "format": "image/jpeg"
        }))?;
    
    // Set the intent (Create, Edit, or Update)
    builder.set_intent(BuilderIntent::Edit);
    
    // Sign and embed the manifest
    let mut source = File::open("tests/fixtures/C.jpg")?;
    let mut dest = Cursor::new(Vec::new());
    
    builder.save_to_stream("image/jpeg", &mut source, &mut dest)?;
    
    Ok(())
}
```

### Adding Assertions

Add standard or custom assertions to the manifest:

```rust
use c2pa::{assertions::Action, Builder, Result};
use serde::Serialize;
use serde_json::json;

#[derive(Serialize)]
struct MyCustomData {
    my_field: String,
}

fn add_assertions() -> Result<()> {
    let mut builder = Builder::new()
        .with_definition(json!({"title": "Test"}))?;
    
    // Add a standard Action assertion
    builder.add_action(Action::new("c2pa.edited"))?;
    
    // Add a custom assertion with typed data
    builder.add_assertion("org.example.custom", &MyCustomData {
        my_field: "value".to_string(),
    })?;
    
    // Add an assertion from JSON
    builder.add_assertion_from_json(
        "org.example.json",
        json!({"key": "value"})
    )?;
    
    Ok(())
}
```

### Adding Ingredients

Include parent or component ingredients in the manifest:

```rust
use c2pa::{Builder, BuilderIntent, DigitalSourceType, Result};
use serde_json::json;
use std::fs::File;

fn add_ingredients() -> Result<()> {
    let mut builder = Builder::new()
        .with_definition(json!({"title": "Composite"}))?;
    
    // Use Create intent with a digital source type
    builder.set_intent(BuilderIntent::Create(
        DigitalSourceType::DigitalCapture
    ));
    
    // Add a component ingredient
    let ingredient_json = json!({
        "title": "Background Photo",
        "relationship": "componentOf"
    }).to_string();
    
    let mut ingredient_stream = File::open("tests/fixtures/sample1.png")?;
    builder.add_ingredient_from_stream(
        ingredient_json,
        "image/png",
        &mut ingredient_stream
    )?;
    
    Ok(())
}
```

### Builder Flow with Context

```mermaid
graph TD
    Settings["Settings<br/>(TOML/JSON config)"]
    Context["Context::new()<br/>.with_settings()"]
    Signer["Signer<br/>(from settings)"]
    Builder["Builder::from_context()"]
    Definition["ManifestDefinition<br/>(JSON)"]
    Actions["add_action()<br/>add_assertion()"]
    Intent["BuilderIntent<br/>(Create/Edit/Update)"]
    Sign["save_to_stream()"]
    Output["Signed Asset"]
    
    Settings -->|"configures"| Context
    Context -->|"creates"| Signer
    Context -->|"provides to"| Builder
    Definition -->|"with_definition()"| Builder
    Actions -->|"adds to"| Builder
    Intent -->|"set_intent()"| Builder
    Builder -->|"uses signer"| Sign
    Sign -->|"writes"| Output
```

**Sources:** [sdk/src/builder.rs:455-600](), [sdk/src/lib.rs:81-113](), [sdk/tests/test_builder.rs:30-68]()

---

## Configuration with Context

The `Context` structure provides thread-safe configuration for SDK operations.

### Creating and Sharing Context

```rust
use c2pa::{Context, Builder, Reader, Result, Settings};
use std::sync::Arc;

fn shared_context_example() -> Result<()> {
    // Create a context once with custom settings
    let settings = Settings::new()
        .with_value("verify.verify_after_sign", true)?;
    
    let context = Context::new()
        .with_settings(settings)?
        .into_shared();  // Converts to Arc<Context>
    
    // Share across multiple builders and readers
    let builder1 = Builder::from_shared_context(&context);
    let builder2 = Builder::from_shared_context(&context);
    let reader = Reader::from_shared_context(&context);
    
    Ok(())
}
```

### Context Configuration Sources

The `Context` can be configured from multiple sources:

| Method | Input Format | Use Case |
|--------|-------------|----------|
| `with_settings(Settings)` | `Settings` struct | Programmatic configuration |
| `with_settings(str)` | JSON or TOML string | Inline configuration |
| `with_settings(path)` | File path | External config file |

```rust
use c2pa::{Context, Result};

fn config_sources() -> Result<()> {
    // From TOML string
    let ctx1 = Context::new()
        .with_settings(r#"
            [verify]
            verify_after_sign = true
        "#)?;
    
    // From JSON string
    let ctx2 = Context::new()
        .with_settings(r#"
            {"verify": {"verify_after_sign": true}}
        "#)?;
    
    Ok(())
}
```

### Context Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        JSON["JSON String"]
        TOML["TOML String"]
        File["Config File"]
    end
    
    subgraph "Context Lifecycle"
        Settings["Settings<br/>(Builder, Verify, Trust)"]
        Context["Context<br/>(Arc-wrapped)"]
        Signer["Signer<br/>(created on demand)"]
    end
    
    subgraph "Consumers"
        Builder["Builder::from_context()"]
        Reader["Reader::from_context()"]
        MultiThread["Multiple Threads<br/>(Arc::clone)"]
    end
    
    JSON --> Settings
    TOML --> Settings
    File --> Settings
    Settings --> Context
    Context --> Signer
    Context --> Builder
    Context --> Reader
    Context --> MultiThread
```

**Sources:** [sdk/src/context.rs](), [sdk/src/builder.rs:469-547](), [sdk/src/reader.rs:123-187]()

---

## Format Support

The SDK supports reading and writing C2PA manifests in multiple file formats:

### Supported Formats

| Format | MIME Type | Extension | Read | Write |
|--------|-----------|-----------|------|-------|
| JPEG | `image/jpeg` | `.jpg`, `.jpeg` | ✓ | ✓ |
| PNG | `image/png` | `.png` | ✓ | ✓ |
| HEIC/HEIF | `image/heic` | `.heic`, `.heif` | ✓ | ✓ |
| MP4 | `video/mp4` | `.mp4` | ✓ | ✓ |
| MOV | `video/quicktime` | `.mov` | ✓ | ✓ |
| AVIF | `image/avif` | `.avif` | ✓ | ✓ |
| WebP | `image/webp` | `.webp` | ✓ | ✓ |
| WAV | `audio/wav` | `.wav` | ✓ | ✓ |
| PDF | `application/pdf` | `.pdf` | ✓* | |

*Requires the `pdf` feature flag.

### Format Identification

The SDK accepts either MIME types or file extensions:

```rust
use c2pa::{Reader, Result};

fn format_examples() -> Result<()> {
    // Using MIME type
    let reader1 = Reader::from_stream("image/jpeg", stream)?;
    
    // Using file extension
    let reader2 = Reader::from_stream("jpg", stream)?;
    
    // For files, the format can be auto-detected
    #[cfg(feature = "file_io")]
    let reader3 = Reader::from_file("photo.jpg")?;
    
    Ok(())
}
```

**Sources:** [sdk/src/jumbf_io.rs](), [sdk/src/asset_handlers]()

---

## Common Patterns

### Pattern: Read-Modify-Write

Read an existing manifest, modify it, and write it back:

```rust
use c2pa::{Builder, Context, Reader, Result};
use std::io::Cursor;

fn modify_manifest() -> Result<()> {
    let context = Context::new()
        .with_settings(include_str!("test_settings.toml"))?;
    
    // Read existing manifest
    let mut source = std::fs::File::open("input.jpg")?;
    let reader = Reader::from_context(context.clone())
        .with_stream("image/jpeg", &mut source)?;
    
    // Convert to builder to modify
    let mut builder: Builder = reader.try_into()?;
    
    // Add new assertion
    builder.add_action(c2pa::assertions::Action::new("c2pa.edited"))?;
    
    // Write modified manifest
    source.rewind()?;
    let mut dest = Cursor::new(Vec::new());
    builder.save_to_stream("image/jpeg", &mut source, &mut dest)?;
    
    Ok(())
}
```

### Pattern: Ingredient from Parent

Automatically create a parent ingredient when editing an asset:

```rust
use c2pa::{Builder, BuilderIntent, Result};

fn auto_parent_ingredient() -> Result<()> {
    let mut builder = Builder::new();
    
    // Edit intent automatically extracts parent ingredient from source
    builder.set_intent(BuilderIntent::Edit);
    
    // The source stream will be analyzed and added as a parent ingredient
    // No need to manually call add_ingredient_from_stream()
    
    Ok(())
}
```

**Sources:** [sdk/src/builder.rs:550-580](), [sdk/tests/test_builder.rs:177-199]()

---

## Next Steps

Now that you understand the basics of reading and creating C2PA manifests, explore these related topics:

- **[Data Model](#2.2)**: Learn about `Store`, `Claim`, `Manifest`, and their relationships
- **[Builder API](#2.3)**: Detailed documentation of manifest creation and configuration
- **[Reader API](#2.4)**: Comprehensive guide to reading and validating manifests
- **[Assertions](#2.5)**: Working with standard C2PA assertion types
- **[Configuration and Trust](#2.8)**: Detailed settings and trust anchor configuration
- **[Cryptography](#2.7)**: Understanding signing, validation, and certificate handling

For API reference documentation, see [docs.rs/c2pa](https://docs.rs/c2pa/).

**Sources:** [README.md:1-126](), [sdk/src/lib.rs:1-306]()

---

# Page: Data Model

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/src/builder.rs](sdk/src/builder.rs)
- [sdk/src/claim.rs](sdk/src/claim.rs)
- [sdk/src/ingredient.rs](sdk/src/ingredient.rs)
- [sdk/src/lib.rs](sdk/src/lib.rs)
- [sdk/src/manifest.rs](sdk/src/manifest.rs)
- [sdk/src/manifest_store_report.rs](sdk/src/manifest_store_report.rs)
- [sdk/src/reader.rs](sdk/src/reader.rs)
- [sdk/src/resource_store.rs](sdk/src/resource_store.rs)
- [sdk/src/store.rs](sdk/src/store.rs)
- [sdk/src/validation_status.rs](sdk/src/validation_status.rs)
- [sdk/tests/test_builder.rs](sdk/tests/test_builder.rs)

</details>



This page documents the core data structures and their relationships in the C2PA Rust SDK. The data model defines how C2PA manifest information is structured, stored, and accessed throughout the system.

For information about creating manifests using these data structures, see [Builder API](#2.3). For reading and validating existing manifests, see [Reader API](#2.4).

## Core Architecture

The C2PA data model is built around a hierarchical structure where assets contain manifest stores, which contain claims, which contain assertions about the asset's provenance and authenticity.

### Primary Data Flow

```mermaid
graph TD
    AssetFile["Asset File"] --> Store["Store"]
    Store --> Claim1["Claim 1"]
    Store --> Claim2["Claim 2"]
    Store --> ClaimN["Claim N"]
    
    Claim1 --> Assertion1["Assertion"]
    Claim1 --> Assertion2["Assertion"]
    Claim1 --> Ingredient1["Ingredient"]
    
    Claim2 --> Assertion3["Assertion"]
    Claim2 --> Ingredient2["Ingredient"]
    
    Store --> Manifest1["Manifest 1"]
    Store --> Manifest2["Manifest 2"]
    Store --> ManifestN["Manifest N"]
    
    Manifest1 --> ResourceStore["ResourceStore"]
    ResourceStore --> Thumbnails["Thumbnails"]
    ResourceStore --> BinaryData["Binary Data"]
```

Sources: [sdk/src/store.rs:121-134](), [sdk/src/claim.rs:252-325](), [sdk/src/manifest.rs:66-138]()

## Store - The Top-Level Container

The `Store` struct (defined in [sdk/src/store.rs:117-126]()) is the primary container that maintains all C2PA claims for an asset. It serves as the authoritative source for manifest data and manages the claim hierarchy.

```rust
pub struct Store {
    claims_map: HashMap<String, Claim>,
    claims: Vec<String>, // maintains order of claims
    manifest_box_hash_cache: HashMap<String, (Vec<u8>, Vec<u8>)>,
    label: String,
    provenance_path: Option<String>,
    ctp: CertificateTrustPolicy,
    remote_url: Option<String>,
    embedded: bool,
}
```

### Store Key Methods

The `Store` provides methods for claim management, validation, and JUMBF serialization:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `new()` | Create empty store with default settings | `Store` |
| `from_context(context: &Context)` | Create store with settings from Context | `Store` |
| `commit_claim(claim: Claim)` | Add a signed claim to the store | `Result<String>` |
| `get_claim(label: &str)` | Retrieve a claim by label | `Option<&Claim>` |
| `provenance_claim()` | Get the active provenance claim | `Option<&Claim>` |
| `claims()` | Get all claims in order | `Vec<&Claim>` |
| `to_jumbf_internal(reserve_size: usize)` | Serialize to JUMBF format | `Result<Vec<u8>>` |

### Store Characteristics

| Property | Description | Type |
|----------|-------------|------|
| `claims_map` | HashMap of claim labels to Claim objects | `HashMap<String, Claim>` |
| `claims` | Ordered list of claim labels preserves insertion order | `Vec<String>` |
| `provenance_path` | URI path to the current provenance (active) claim | `Option<String>` |
| `ctp` | Certificate trust policy for validation | `CertificateTrustPolicy` |
| `manifest_box_hash_cache` | Cache for JUMBF manifest box hashes (spec 1.2/2.x) | `HashMap<String, (Vec<u8>, Vec<u8>)>` |
| `remote_url` | URL for remote manifest if this store was fetched remotely | `Option<String>` |
| `embedded` | Whether this store came from embedded manifest data | `bool` |

### Store-Claim-Assertion Relationships

```mermaid
classDiagram
    class Store {
        -HashMap~String, Claim~ claims_map
        -Vec~String~ claims
        -Option~String~ provenance_path
        -CertificateTrustPolicy ctp
        +new() Store
        +from_context(context: &Context) Store
        +commit_claim(claim: Claim) Result~String~
        +get_claim(label: &str) Option~&Claim~
        +provenance_claim() Option~&Claim~
        +claims() Vec~&Claim~
        +to_jumbf_internal(reserve_size: usize) Result~Vec~u8~~
    }
    
    class Claim {
        -String label
        -Vec~ClaimAssertion~ assertion_store
        -HashMap~String, Claim~ ingredients_store
        -Vec~String~ ingredients_list
        -Vec~u8~ signature_val
        -usize claim_version
        -Option~String~ alg
        +new(generator: String, vendor: Option&str, version: usize) Self
        +add_assertion(assertion: &Assertion) Result~HashedUri~
        +add_ingredient_claim(claim: Claim) Result~()~
        +build() Result~()~
        +data() Result~Vec~u8~~
    }
    
    class ClaimAssertion {
        -Assertion assertion
        -usize instance
        -Vec~u8~ hash_val
        -String hash_alg
        -Option~Vec~u8~~ salt
        -ClaimAssertionType typ
        +new(assertion, instance, hashval, alg, salt, typ) ClaimAssertion
        +label() String
        +assertion() &Assertion
        +hash() &[u8]
    }
    
    class Assertion {
        -String label
        -AssertionData data
        -Vec~u8~ hash
        +from_data_cbor(label: &str, data: &[u8]) Assertion
        +from_data_json(label: &str, data: &[u8]) Result~Assertion~
        +decode_data() AssertionData
    }
    
    Store "1" --> "*" Claim : claims_map
    Claim "1" --> "*" ClaimAssertion : assertion_store
    Claim "1" --> "*" Claim : ingredients_store
    ClaimAssertion "1" --> "1" Assertion : wraps
```

Sources: [sdk/src/store.rs:117-126](), [sdk/src/claim.rs:263-334](), [sdk/src/claim.rs:134-227](), [sdk/src/assertion.rs:98-125]()

## Claim - Provenance Records

A `Claim` (defined in [sdk/src/claim.rs:263-334]()) represents a single actor's attestations about an asset at a specific point in time. Claims contain assertions and may reference previous claims through ingredients, forming a provenance chain.

### Claim Structure Overview

The `Claim` struct contains numerous fields organized into several categories:

**Identity & Metadata:**
- `label: String` - Unique identifier (V1: `{vendor}:urn:uuid:{uuid}`, V2: `urn:c2pa:{uuid}:{vendor}`)
- `title: Option<String>` - Human-readable title, often the filename
- `format: Option<String>` - MIME type of the asset
- `instance_id: String` - Instance identifier for XMP compatibility
- `claim_version: usize` - Claim specification version (1 or 2+)

**Assertion Storage:**
- `assertion_store: Vec<ClaimAssertion>` - Internal list of all assertions
- `assertions: Vec<C2PAAssertion>` - Hashed URIs for V1 assertions or V2 gathered+created assertions
- `created_assertions: Vec<C2PAAssertion>` - V2 created (user-authored) assertion references
- `gathered_assertions: Option<Vec<C2PAAssertion>>` - V2 machine-generated assertion references

**Ingredient Management:**
- `ingredients_store: HashMap<String, Claim>` - Nested claims for ingredient provenance
- `ingredients_list: Vec<String>` - Maintains ingredient order

**Signing & Validation:**
- `signature_val: Vec<u8>` - The cryptographic signature bytes
- `signature: String` - Link to signature box in JUMBF
- `alg: Option<String>` - Hashing algorithm (default: "sha256")
- `alg_soft: Option<String>` - Algorithm for soft bindings

**Additional Features:**
- `claim_generator: Option<String>` - V1 generator string (deprecated in V2)
- `claim_generator_info: Option<Vec<ClaimGeneratorInfo>>` - V2 detailed generator info
- `redacted_assertions: Option<Vec<String>>` - List of redacted assertion URIs
- `metadata: Option<Vec<AssertionMetadata>>` - Associated metadata assertions
- `remote_manifest: RemoteManifest` - External manifest configuration
- `update_manifest: bool` - Whether this is an update manifest

### Claim Data Flow

```mermaid
graph TD
    subgraph "Claim Construction"
        ClaimNew["Claim::new(generator, vendor, version)"]
        AddAssertion["add_assertion(assertion)"]
        AddIngredient["add_ingredient(claim)"]
        Build["build()"]
    end
    
    subgraph "Assertion Types"
        Actions["Actions<br/>(c2pa.actions)"]
        DataHash["DataHash<br/>(c2pa.hash.data)"]
        BmffHash["BmffHash<br/>(c2pa.hash.bmff)"]
        Thumbnail["Thumbnail<br/>(c2pa.thumbnail.claim)"]
        CustomAssertion["Custom Assertions"]
    end
    
    subgraph "Serialization"
        ClaimData["data() -> Vec&lt;u8&gt;"]
        ToJumbf["to_jumbf_boxes()"]
        Sign["Store::sign_claim()"]
    end
    
    ClaimNew --> AddAssertion
    AddAssertion --> AddIngredient
    AddIngredient --> Build
    
    AddAssertion --> Actions
    AddAssertion --> DataHash
    AddAssertion --> BmffHash
    AddAssertion --> Thumbnail
    AddAssertion --> CustomAssertion
    
    Build --> ClaimData
    ClaimData --> ToJumbf
    ToJumbf --> Sign
```

### Claim Lifecycle States

| State | Description | Key Methods |
|-------|-------------|-------------|
| **Created** | New claim with basic metadata | `Claim::new(claim_generator, vendor, version)` |
| **Populated** | Assertions and ingredients added | `add_assertion()`, `add_ingredient_claim()` |
| **Built** | Validated and ready for signing | `build()` validates structure and generates hashes |
| **Signed** | Cryptographically signed and committed | `Store::commit_claim()` adds signature |
| **Serialized** | Converted to JUMBF binary format | `to_jumbf_boxes()` creates JUMBF superboxes |

Sources: [sdk/src/claim.rs:263-334](), [sdk/src/claim.rs:377-458](), [sdk/src/claim.rs:134-227]()

## Manifest - User-Friendly Interface

The `Manifest` struct (defined in [sdk/src/manifest.rs:57-141]()) provides a simplified, JSON-serializable view of claim data optimized for developer consumption and API responses. It converts the internal `Claim` representation into a more accessible format.

### Manifest Structure

The `Manifest` struct contains all the information needed to present C2PA data to users:

**Claim Identity:**
- `label: Option<String>` - The claim's label in the manifest store
- `vendor: Option<String>` - Optional vendor prefix from the claim label
- `claim_version: Option<u8>` - Claim spec version (1, 2, etc.)

**Generator Information:**
- `claim_generator: Option<String>` - V1 user agent string
- `claim_generator_info: Option<Vec<ClaimGeneratorInfo>>` - V2+ structured generator info

**Asset Metadata:**
- `title: Option<String>` - User-displayable title (often filename)
- `format: Option<String>` - MIME type of the asset
- `instance_id: String` - XMP instance identifier
- `thumbnail: Option<ResourceRef>` - Thumbnail image reference

**Provenance Data:**
- `ingredients: Vec<Ingredient>` - List of source assets with their manifests
- `assertions: Vec<ManifestAssertion>` - All assertions in user-friendly format
- `assertion_references: Vec<HashedUri>` - Raw hashed URIs for assertions
- `redactions: Option<Vec<String>>` - List of redacted assertion URIs

**Validation & Signing:**
- `signature_info: Option<SignatureInfo>` - Parsed signature information
- `signature: Option<Vec<u8>>` - Raw signature bytes from COSE_Sign1
- `credentials: Option<Vec<Value>>` - Verifiable credentials
- `metadata: Option<Vec<AssertionMetadata>>` - Additional metadata

**Resources:**
- `resources: ResourceStore` - Container for binary data (thumbnails, etc.)
- `remote_manifest: Option<RemoteManifest>` - Remote manifest configuration

### Manifest Composition

```mermaid
classDiagram
    class Manifest {
        -Option~String~ vendor
        -Option~String~ claim_generator
        -Option~Vec~ClaimGeneratorInfo~~ claim_generator_info
        -Option~String~ title
        -Option~String~ format
        -String instance_id
        -Vec~Ingredient~ ingredients
        -Vec~ManifestAssertion~ assertions
        -ResourceStore resources
        -Option~SignatureInfo~ signature_info
        +new(claim_generator: String) Self
        +from_store(store, label, options, log, settings) Result~Self~
        +add_ingredient(ingredient: Ingredient) &mut Self
        +find_assertion~T~(label: &str) Result~T~
        +parent() Option~&Ingredient~
    }
    
    class Ingredient {
        -Option~String~ title
        -Option~String~ format
        -Option~String~ instance_id
        -Relationship relationship
        -Option~ResourceRef~ thumbnail
        -Option~String~ active_manifest
        -Option~Vec~ValidationStatus~~ validation_status
        -Option~ValidationResults~ validation_results
        -ResourceStore resources
        +new(title, format, instance_id) Self
        +new_v2(title, format) Self
        +set_is_parent() &mut Self
        +is_parent() bool
        +from_ingredient_uri(store, label, uri, path) Result~Self~
    }
    
    class ManifestAssertion {
        -String label
        -Value data
        -usize instance
        -Option~ManifestAssertionKind~ kind
        -bool created
        +new(label: String, data: Value) Self
        +from_assertion~T~(assertion: &T) Result~Self~
        +to_assertion~T~() Result~T~
        +set_instance(instance: usize) Self
        +set_created(created: bool) Self
    }
    
    class ResourceStore {
        -HashMap~String, Vec~u8~~ resources
        -Option~PathBuf~ base_path
        -Option~String~ label
        +new() Self
        +add(id: String, value: Vec~u8~) Result~&mut Self~
        +get(id: &str) Result~Cow~Vec~u8~~~
        +add_with(key, format, value) Result~ResourceRef~
        +set_base_path(path: PathBuf)
    }
    
    class SignatureInfo {
        -Option~String~ alg
        -Option~String~ issuer
        -Option~String~ common_name
        -Option~String~ time
        -Option~String~ cert_serial_number
        -String cert_chain
        -Option~bool~ revocation_status
    }
    
    Manifest "1" --> "*" Ingredient : ingredients
    Manifest "1" --> "*" ManifestAssertion : assertions
    Manifest "1" --> "1" ResourceStore : resources
    Manifest "1" --> "0..1" SignatureInfo : signature_info
```

### Manifest Generation from Store

The primary way to create a `Manifest` is from a `Store` and claim label:

```rust
// Signature: pub(crate) fn from_store(
//     store: &Store,
//     manifest_label: &str,
//     options: &mut StoreOptions,
//     validation_log: &mut StatusTracker,
//     settings: &Settings,
// ) -> Result<Self>
```

This method in [sdk/src/manifest.rs:379-670]():
1. Retrieves the `Claim` from the `Store`
2. Converts claim fields to manifest fields
3. Processes assertions into `ManifestAssertion` objects
4. Extracts ingredients and converts them to `Ingredient` objects
5. Populates the `ResourceStore` with binary data
6. Gathers signature information

Sources: [sdk/src/manifest.rs:57-141](), [sdk/src/ingredient.rs:55-153](), [sdk/src/manifest_assertion.rs](), [sdk/src/resource_store.rs:163-174](), [sdk/src/manifest.rs:379-670]()

## Assertions - Structured Claims Data

Assertions are typed data structures that make specific claims about an asset. They form the core content of C2PA manifests.

### Assertion Hierarchy

```mermaid
graph TD
    subgraph "Assertion Base"
        AssertionTrait["AssertionBase Trait"]
        AssertionStruct["Assertion Struct"]
    end
    
    subgraph "Assertion Types"
        Actions["Actions"]
        CreativeWork["CreativeWork"] 
        Exif["Exif"]
        Metadata["Metadata"]
        DataHash["DataHash"]
        BmffHash["BmffHash"]
        Thumbnail["Thumbnail"]
        UserDefined["User-Defined"]
    end
    
    subgraph "Data Formats"
        JSON["JSON Data"]
        CBOR["CBOR Data"]
        Binary["Binary Data"]
        UUID["UUID Data"]
    end
    
    AssertionTrait --> AssertionStruct
    AssertionStruct --> Actions
    AssertionStruct --> CreativeWork
    AssertionStruct --> Exif
    AssertionStruct --> Metadata
    AssertionStruct --> DataHash
    AssertionStruct --> BmffHash
    AssertionStruct --> Thumbnail
    AssertionStruct --> UserDefined
    
    Actions --> JSON
    CreativeWork --> CBOR
    DataHash --> CBOR
    Thumbnail --> Binary
    UserDefined --> UUID
```

### AssertionData Variants

```rust
pub enum AssertionData {
    Json(String),          // JSON-encoded data
    Binary(Vec<u8>),       // Binary data
    Cbor(Vec<u8>),         // CBOR-encoded data
    Uuid(String, Vec<u8>), // User-defined content
}
```

Sources: [sdk/src/assertion.rs:176-186](), [sdk/src/assertion.rs:98-125](), [sdk/src/assertion.rs:228-244]()

## Data Flow and Transformations

The system provides multiple ways to interact with the same underlying data, with automatic conversions between representations.

### Store ↔ Manifest Conversion

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Reader as "Reader"
    participant Store as "Store"
    participant Manifest as "Manifest"
    
    App->>Reader: from_stream(format, stream)
    Reader->>Store: Store::from_stream()
    Store->>Store: Load and validate claims
    Reader->>Manifest: Manifest::from_store()
    Manifest->>Manifest: Convert claims to user-friendly format
    Reader-->>App: Reader with manifests
    
    App->>Reader: active_manifest()
    Reader-->>App: &Manifest
    
    App->>Manifest: find_assertion::<Actions>()
    Manifest-->>App: Actions struct
```

### Builder → Store → Asset Pipeline

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Builder as "Builder"
    participant ManifestDef as "ManifestDefinition"
    participant Claim as "Claim"
    participant Store as "Store"
    participant Signer as "Signer"
    participant AssetIO as "AssetIO"
    
    App->>Builder: Builder::new()
    App->>Builder: add_assertion(label, data)
    App->>Builder: add_ingredient(ingredient)
    
    Builder->>ManifestDef: Store in definition
    
    App->>Builder: sign(signer, format, source, dest)
    Note over Builder: Convert definition to Claim
    Builder->>Claim: to_claim(&definition, &settings)
    
    loop For each assertion
        Claim->>Claim: add_assertion(&assertion)
    end
    
    loop For each ingredient
        Claim->>Claim: add_ingredient_claim(claim)
    end
    
    Builder->>Claim: build()
    Note over Claim: Validate structure, compute hashes
    
    Builder->>Store: commit_claim(claim)
    Store->>Store: Validate and store claim
    
    Builder->>Store: sign_claim(claim, signer, box_size, settings)
    Store->>Signer: sign(claim_bytes)
    Signer-->>Store: signature_bytes
    
    Builder->>Store: to_jumbf_internal(reserve_size)
    Store-->>Builder: jumbf_bytes
    
    Builder->>AssetIO: save_jumbf_to_stream(format, stream, jumbf)
    AssetIO-->>App: Signed asset with embedded manifest
```

Sources: [sdk/src/builder.rs:400-446](), [sdk/src/builder.rs:1268-1387](), [sdk/src/store.rs:270-302](), [sdk/src/store.rs:544-629](), [sdk/src/store.rs:962-983]()

## Validation and Trust

The data model includes comprehensive validation mechanisms that operate at multiple levels.

### Validation Architecture

```mermaid
graph TD
    subgraph "Input Validation"
        StreamValidation["Stream Format"]
        JUMBFValidation["JUMBF Structure"]
        ManifestValidation["Manifest Structure"]
    end
    
    subgraph "Cryptographic Validation"
        SignatureValidation["Signature Verification"]
        CertificateValidation["Certificate Chain"]
        TimestampValidation["Timestamp Verification"]
        OCSPValidation["OCSP Status"]
    end
    
    subgraph "Content Validation"
        AssertionValidation["Assertion Validation"]
        HashValidation["Data Hash Verification"]
        IngredientValidation["Ingredient Validation"]
    end
    
    subgraph "Trust Policy"
        CertificateTrustPolicy["CertificateTrustPolicy"]
        TrustAnchors["Trust Anchors"]
        AllowedList["Allowed List"]
    end
    
    subgraph "Results"
        ValidationResults["ValidationResults"]
        ValidationStatus["ValidationStatus"]
        ValidationState["ValidationState"]
    end
    
    StreamValidation --> ManifestValidation
    JUMBFValidation --> ManifestValidation
    ManifestValidation --> AssertionValidation
    
    SignatureValidation --> CertificateValidation
    CertificateValidation --> TimestampValidation
    TimestampValidation --> OCSPValidation
    
    AssertionValidation --> HashValidation
    HashValidation --> IngredientValidation
    
    CertificateTrustPolicy --> TrustAnchors
    CertificateTrustPolicy --> AllowedList
    
    SignatureValidation --> ValidationResults
    ContentValidation --> ValidationResults
    ValidationResults --> ValidationStatus
    ValidationResults --> ValidationState
```

Sources: [sdk/src/store.rs:108-119](), [sdk/src/validation_results.rs](), [sdk/src/validation_status.rs]()

## Resource Management

Binary resources like thumbnails and embedded files are managed separately from the JSON-serializable manifest data.

### ResourceStore Operations

| Operation | Purpose | Input | Output |
|-----------|---------|-------|--------|
| `add()` | Store binary data | `id: String, data: Vec<u8>` | `&mut Self` |
| `get()` | Retrieve data | `id: &str` | `Cow<Vec<u8>>` |
| `add_with()` | Generate ID and store | `key: &str, format: &str, data` | `ResourceRef` |
| `write_stream()` | Stream data to writer | `id: &str, stream: impl Write` | `u64` |

### File vs Memory Storage

```mermaid
graph LR
    subgraph "Storage Modes"
        MemoryMode["Memory Storage"]
        FileMode["File Storage"]
    end
    
    subgraph "Memory Mode Details"
        HashMap["HashMap<String, Vec<u8>>"]
        InMemory["All data in RAM"]
    end
    
    subgraph "File Mode Details" 
        BasePath["base_path: PathBuf"]
        FileSystem["Files on disk"]
        LazyLoad["Lazy loading"]
    end
    
    MemoryMode --> HashMap
    MemoryMode --> InMemory
    
    FileMode --> BasePath
    FileMode --> FileSystem
    FileMode --> LazyLoad
    
    ResourceStore --> MemoryMode
    ResourceStore --> FileMode
```

Sources: [sdk/src/resource_store.rs:184-220](), [sdk/src/resource_store.rs:294-354]()

---

# Page: Builder API

# Builder API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [make_test_images/src/make_test_images.rs](make_test_images/src/make_test_images.rs)
- [sdk/examples/client/client.rs](sdk/examples/client/client.rs)
- [sdk/src/assertions/actions.rs](sdk/src/assertions/actions.rs)
- [sdk/src/assertions/ingredient.rs](sdk/src/assertions/ingredient.rs)
- [sdk/src/assertions/labels.rs](sdk/src/assertions/labels.rs)
- [sdk/src/assertions/metadata.rs](sdk/src/assertions/metadata.rs)
- [sdk/src/assertions/mod.rs](sdk/src/assertions/mod.rs)
- [sdk/src/builder.rs](sdk/src/builder.rs)
- [sdk/src/claim.rs](sdk/src/claim.rs)
- [sdk/src/ingredient.rs](sdk/src/ingredient.rs)
- [sdk/src/lib.rs](sdk/src/lib.rs)
- [sdk/src/manifest.rs](sdk/src/manifest.rs)
- [sdk/src/manifest_store_report.rs](sdk/src/manifest_store_report.rs)
- [sdk/src/reader.rs](sdk/src/reader.rs)
- [sdk/src/resource_store.rs](sdk/src/resource_store.rs)
- [sdk/src/settings/builder.rs](sdk/src/settings/builder.rs)
- [sdk/src/store.rs](sdk/src/store.rs)
- [sdk/src/validation_status.rs](sdk/src/validation_status.rs)
- [sdk/tests/integration.rs](sdk/tests/integration.rs)
- [sdk/tests/test_builder.rs](sdk/tests/test_builder.rs)
- [sdk/tests/v2_api_integration.rs](sdk/tests/v2_api_integration.rs)

</details>



The Builder API provides the primary interface for creating, configuring, and signing C2PA manifests. It implements a fluent interface pattern that allows users to construct manifests by adding ingredients, assertions, and metadata, then sign them with cryptographic certificates to produce verifiable digital assets.

For information about reading and validating existing manifests, see [Reader API](#2.4). For details about the underlying data structures, see [Data Model](#2.2).

## Purpose and Scope

The Builder API is designed to:
- Create new C2PA manifests from scratch or modify existing ones
- Add ingredients (source materials) and assertions (metadata claims) to manifests
- Support various asset formats (JPEG, PNG, MP4, etc.)
- Handle cryptographic signing with multiple signature algorithms
- Provide flexible output options (embedded, sidecar, or remote manifests)
- Enable both synchronous and asynchronous operations

## Core Architecture

### Builder API Components

```mermaid
graph TB
    subgraph "User Interface"
        Builder["Builder"]
        ManifestDef["ManifestDefinition"]
        AssertionDef["AssertionDefinition"]
    end
    
    subgraph "Internal Processing"
        Store["Store"]
        Claim["Claim"]
        Signer["Signer/AsyncSigner"]
    end
    
    subgraph "Data Structures"
        Ingredient["Ingredient"]
        Assertion["Assertion"]
        ResourceStore["ResourceStore"]
    end
    
    subgraph "Output"
        SignedAsset["Signed Asset"]
        SidecarFile["Sidecar .c2pa File"]
        RemoteManifest["Remote Manifest"]
    end
    
    Builder --> ManifestDef
    ManifestDef --> AssertionDef
    ManifestDef --> Ingredient
    Builder --> Store
    Store --> Claim
    Builder --> Signer
    Builder --> ResourceStore
    
    Signer --> SignedAsset
    Builder --> SidecarFile
    Builder --> RemoteManifest
    
    Assertion --> AssertionDef
    ResourceStore --> Ingredient
```

Sources: [sdk/src/builder.rs:265-287](), [sdk/src/builder.rs:64-108](), [sdk/src/store.rs:124-134]()

### Builder Intent and Workflow Types

The Builder API supports three primary workflow types through the `BuilderIntent` enum:

```mermaid
graph LR
    subgraph "Builder Intent Types"
        Create["Create(DigitalSourceType)"]
        Edit["Edit"]
        Update["Update"]
    end
    
    subgraph "Create Workflow"
        CreateNew["New Digital Creation"] --> NoParent["No Parent Ingredient"]
        NoParent --> CreatedAction["c2pa.created Action"]
    end
    
    subgraph "Edit Workflow"
        EditExisting["Edit Existing Asset"] --> ParentRequired["Parent Ingredient Required"]
        ParentRequired --> OpenedAction["c2pa.opened Action"]
    end
    
    subgraph "Update Workflow"
        UpdateRestricted["Restricted Changes"] --> SingleParent["Only One Parent"]
        SingleParent --> LimitedActions["Limited Action Types"]
    end
    
    Create --> CreateNew
    Edit --> EditExisting
    Update --> UpdateRestricted
```

Sources: [sdk/src/builder.rs:177-200](), [sdk/src/builder.rs:314-345]()

## Key Components

### Builder Struct

The `Builder` struct serves as the main entry point and contains:

| Field | Type | Purpose |
|-------|------|---------|
| `definition` | `ManifestDefinition` | Core manifest content and structure |
| `remote_url` | `Option<String>` | URL for remote manifest hosting |
| `no_embed` | `bool` | Flag to disable manifest embedding |
| `base_path` | `Option<PathBuf>` | Base directory for resource files |
| `intent` | `Option<BuilderIntent>` | Workflow type (create/edit/update) |
| `resources` | `ResourceStore` | Container for binary assets |

Sources: [sdk/src/builder.rs:265-287]()

### ManifestDefinition Structure

The `ManifestDefinition` defines the content of a C2PA manifest:

```mermaid
graph TB
    ManifestDef["ManifestDefinition"]
    
    subgraph "Identity"
        Vendor["vendor: Option&lt;String&gt;"]
        ClaimGenInfo["claim_generator_info: Vec&lt;ClaimGeneratorInfo&gt;"]
        Title["title: Option&lt;String&gt;"]
        Format["format: String"]
        InstanceID["instance_id: String"]
    end
    
    subgraph "Content"
        Ingredients["ingredients: Vec&lt;Ingredient&gt;"]
        Assertions["assertions: Vec&lt;AssertionDefinition&gt;"]
        Thumbnail["thumbnail: Option&lt;ResourceRef&gt;"]
        Redactions["redactions: Option&lt;Vec&lt;String&gt;&gt;"]
    end
    
    subgraph "Configuration"
        ClaimVersion["claim_version: Option&lt;u8&gt;"]
        Metadata["metadata: Option&lt;Vec&lt;AssertionMetadata&gt;&gt;"]
        Label["label: Option&lt;String&gt;"]
    end
    
    ManifestDef --> Identity
    ManifestDef --> Content
    ManifestDef --> Configuration
```

Sources: [sdk/src/builder.rs:64-108]()

## Builder Creation and Configuration

### Factory Methods

The Builder API provides several factory methods for different use cases:

```mermaid
graph LR
    subgraph "Factory Methods"
        NewBuilder["Builder::new()"]
        CreateBuilder["Builder::create(source_type)"]
        EditBuilder["Builder::edit()"]
        FromJSON["Builder::from_json(json)"]
    end
    
    subgraph "Configuration Methods"
        SetFormat["set_format()"]
        SetRemoteURL["set_remote_url()"]
        SetNoEmbed["set_no_embed()"]
        SetBasePath["set_base_path()"]
    end
    
    NewBuilder --> SetFormat
    CreateBuilder --> SetFormat
    EditBuilder --> SetFormat
    FromJSON --> SetFormat
    
    SetFormat --> SetRemoteURL
    SetRemoteURL --> SetNoEmbed
    SetNoEmbed --> SetBasePath
```

Sources: [sdk/src/builder.rs:296-438]()

### Content Addition Methods

```mermaid
graph TB
    Builder["Builder Instance"]
    
    subgraph "Assertion Methods"
        AddAssertion["add_assertion(label, data)"]
        AddAssertionJSON["add_assertion_json(label, data)"]
        AddAction["add_action(action)"]
    end
    
    subgraph "Ingredient Methods"
        AddIngredient["add_ingredient(ingredient)"]
        AddIngredientFromStream["add_ingredient_from_stream()"]
    end
    
    subgraph "Resource Methods"
        AddResource["add_resource(id, stream)"]
        SetThumbnail["set_thumbnail(format, stream)"]
    end
    
    Builder --> AddAssertion
    Builder --> AddAssertionJSON
    Builder --> AddAction
    Builder --> AddIngredient
    Builder --> AddIngredientFromStream
    Builder --> AddResource
    Builder --> SetThumbnail
```

Sources: [sdk/src/builder.rs:478-626]()

## Signing Process

### Signing Workflow

The signing process transforms a configured Builder into a signed asset:

```mermaid
sequenceDiagram
    participant User
    participant Builder
    participant Store
    participant Signer
    participant Asset
    
    User->>Builder: configure manifest
    User->>Builder: sign_file() / sign_stream()
    Builder->>Builder: to_claim()
    Builder->>Store: commit_claim()
    Store->>Store: build manifest JUMBF
    Builder->>Signer: sign_claim()
    Signer-->>Builder: signature bytes
    Builder->>Asset: embed manifest
    Builder-->>User: signed asset
```

Sources: [sdk/src/builder.rs:815-889](), [sdk/src/store.rs:285-317]()

### Signing Method Types

The Builder provides multiple signing methods for different scenarios:

| Method | Purpose | Input | Output |
|--------|---------|--------|--------|
| `sign_file()` | Sign file to file | Source path, dest path | Signed file |
| `sign_stream()` | Sign stream to stream | Input stream, output stream | Signed stream |
| `sign_data_hashed_embeddable()` | Custom hash signing | DataHash, format | Manifest bytes |
| `data_hashed_placeholder()` | Placeholder for custom signing | Reserve size, format | Placeholder bytes |

Sources: [sdk/src/builder.rs:815-1247]()

### Advanced Signing Features

```mermaid
graph TB
    subgraph "Signing Options"
        StandardSign["Standard Signing"]
        DataHashSign["Data Hash Signing"]
        RemoteSigning["Remote Signing"]
        AsyncSigning["Async Signing"]
    end
    
    subgraph "Output Types"
        EmbeddedManifest["Embedded Manifest"]
        SidecarManifest["Sidecar .c2pa File"]
        RemoteManifest["Remote Manifest"]
        HybridManifest["Embedded + Remote"]
    end
    
    StandardSign --> EmbeddedManifest
    DataHashSign --> EmbeddedManifest
    RemoteSigning --> RemoteManifest
    AsyncSigning --> EmbeddedManifest
    
    StandardSign --> SidecarManifest
    RemoteSigning --> SidecarManifest
    StandardSign --> HybridManifest
```

Sources: [sdk/src/builder.rs:891-1150](), [sdk/src/claim.rs:337-343]()

## Data Flow and Processing

### Manifest Construction Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        JSON["JSON Definition"]
        Ingredients["Ingredient Files"]
        Resources["Resource Streams"]
    end
    
    subgraph "Builder Processing"
        Parse["Parse & Validate"]
        Combine["Combine Components"]
        Transform["Transform to Claim"]
    end
    
    subgraph "Store Processing"
        BuildJUMBF["Build JUMBF Structure"]
        CalcHashes["Calculate Hashes"]
        PrepareSign["Prepare for Signing"]
    end
    
    subgraph "Signing"
        CreateSig["Create Signature"]
        EmbedSig["Embed Signature"]
        FinalizeAsset["Finalize Asset"]
    end
    
    JSON --> Parse
    Ingredients --> Parse
    Resources --> Parse
    
    Parse --> Combine
    Combine --> Transform
    Transform --> BuildJUMBF
    BuildJUMBF --> CalcHashes
    CalcHashes --> PrepareSign
    PrepareSign --> CreateSig
    CreateSig --> EmbedSig
    EmbedSig --> FinalizeAsset
```

Sources: [sdk/src/builder.rs:1275-1400](), [sdk/src/manifest.rs:833-890](), [sdk/src/store.rs:951-972]()

## Error Handling and Validation

The Builder API implements comprehensive error handling throughout the manifest creation process:

### Validation Points

| Stage | Validation | Error Types |
|-------|------------|-------------|
| Builder Creation | JSON syntax, required fields | `Error::JsonError` |
| Content Addition | Assertion format, resource availability | `Error::AssertionEncoding` |
| Claim Building | Manifest completeness, ingredient conflicts | `Error::ClaimInvalidContent` |
| Signing | Certificate validity, cryptographic operations | `Error::CoseInvalidCert` |

Sources: [sdk/src/builder.rs:356-361](), [sdk/src/error.rs](), [sdk/src/store.rs:285-317]()

## Integration with Core SDK

The Builder API integrates tightly with other core SDK components:

```mermaid
graph TB
    Builder["Builder"]
    
    subgraph "Core Dependencies"
        Store["Store (Claim Management)"]
        Signer["Signer (Cryptography)"]
        AssetHandlers["Asset Handlers (Format Support)"]
        JUMBFStructure["JUMBF (Binary Format)"]
    end
    
    subgraph "Data Models"
        Manifest["Manifest"]
        Ingredient["Ingredient"] 
        Assertion["Assertion"]
        ResourceStore["ResourceStore"]
    end
    
    Builder --> Store
    Builder --> Signer
    Builder --> AssetHandlers
    Store --> JUMBFStructure
    
    Builder --> Manifest
    Builder --> Ingredient
    Builder --> Assertion
    Builder --> ResourceStore
    
    Store --> Manifest
    Store --> Assertion
```

Sources: [sdk/src/builder.rs:1-52](), [sdk/src/lib.rs:136-170](), [sdk/src/store.rs:1-102]()

---

# Page: Reader API

# Reader API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/src/builder.rs](sdk/src/builder.rs)
- [sdk/src/claim.rs](sdk/src/claim.rs)
- [sdk/src/ingredient.rs](sdk/src/ingredient.rs)
- [sdk/src/lib.rs](sdk/src/lib.rs)
- [sdk/src/manifest.rs](sdk/src/manifest.rs)
- [sdk/src/manifest_store_report.rs](sdk/src/manifest_store_report.rs)
- [sdk/src/reader.rs](sdk/src/reader.rs)
- [sdk/src/resource_store.rs](sdk/src/resource_store.rs)
- [sdk/src/store.rs](sdk/src/store.rs)
- [sdk/src/validation_status.rs](sdk/src/validation_status.rs)
- [sdk/tests/test_builder.rs](sdk/tests/test_builder.rs)

</details>



The Reader API provides the primary interface for reading, parsing, and validating C2PA manifests from digital assets. It extracts embedded or remote manifest stores, performs cryptographic validation, and provides structured access to claims, assertions, and ingredients.

For information about creating manifests, see [Builder API](#2.3). For the underlying data structures, see [Data Model](#2.2).

## Overview

The `Reader` struct is the main entry point for consuming C2PA data. It automatically:

- Extracts manifest stores from assets (embedded, sidecar, or remote)
- Validates cryptographic signatures and certificate chains
- Verifies asset hashes and structural integrity
- Parses claims and assertions into structured types
- Builds a complete ingredient hierarchy

**Sources:** [sdk/src/reader.rs:1-50]()

## Core Architecture

### Reader Data Flow

```mermaid
graph TB
    Input["Asset Input<br/>(File/Stream/Data)"]
    Reader["Reader"]
    Store["Store<br/>(Internal)"]
    Manifests["HashMap&lt;String, Manifest&gt;"]
    ValidationResults["ValidationResults"]
    
    Input -->|"from_file()<br/>from_stream()<br/>from_manifest_data()"| Reader
    Reader -->|"Parses JUMBF<br/>Validates signatures"| Store
    Store -->|"Manifest::from_store()"| Manifests
    Store -->|"validation_log"| ValidationResults
    
    Reader -->|"Contains"| Store
    Reader -->|"Contains"| Manifests
    Reader -->|"Contains"| ValidationResults
    
    User["User Code"]
    User -->|"active_manifest()"| Manifests
    User -->|"get_manifest()"| Manifests
    User -->|"validation_results()"| ValidationResults
    User -->|"json()"| Reader
    
    style Reader fill:#f9f9f9
    style Store fill:#e8e8e8
```

**Title:** Reader Data Flow and Component Interaction

The Reader acts as a facade over the internal `Store`, which handles low-level JUMBF parsing and validation. The Store is then converted into user-facing `Manifest` objects.

**Sources:** [sdk/src/reader.rs:90-121](), [sdk/src/store.rs:113-152]()

### Internal Validation Pipeline

```mermaid
graph LR
    Asset["Asset Stream"]
    JUMBF["jumbf_io::load_jumbf_from_stream()"]
    Store["Store::from_stream()"]
    Validate["Validation Pipeline"]
    StatusTracker["StatusTracker"]
    
    Asset --> JUMBF
    JUMBF -->|"JUMBF boxes"| Store
    Store --> Validate
    
    subgraph Validate
        CoseSig["verify_cose()<br/>Signature validation"]
        Cert["Certificate chain<br/>trust validation"]
        Hash["Hash verification<br/>DataHash/BmffHash"]
        Struct["Structural checks<br/>claim integrity"]
    end
    
    Validate --> StatusTracker
    StatusTracker -->|"to ValidationResults"| Results["validation_results"]
    
    Store -->|"with_store()"| Reader
    Results --> Reader
```

**Title:** Reader Validation Pipeline

Validation occurs automatically during manifest extraction. The `StatusTracker` collects validation events and converts them into structured `ValidationResults`.

**Sources:** [sdk/src/reader.rs:195-215](), [sdk/src/store.rs:1555-1686](), [sdk/src/status_tracker.rs:1-100]()

## Creating a Reader

### Basic Construction

The Reader can be created with default settings or with custom configuration:

```rust
// Using default (thread-local) settings
let reader = Reader::from_file("path/to/asset.jpg")?;

// Using custom Context and Settings
let settings = Settings::new()
    .with_value("trust.trust_anchors", trust_pem)?;
let context = Context::new().with_settings(settings)?;
let reader = Reader::from_context(context)
    .with_file("path/to/asset.jpg")?;
```

**Sources:** [sdk/src/reader.rs:123-187](), [sdk/src/reader.rs:352-365]()

### Context Sharing

For applications that need multiple Readers with shared configuration:

| Method | Use Case | Context Ownership |
|--------|----------|-------------------|
| `from_context(Context)` | Single-use context | Consumes and wraps in `Arc` |
| `from_shared_context(&Arc<Context>)` | Shared across multiple readers/builders | Clones the `Arc` |
| Default constructor | Legacy thread-local settings | Creates new context internally |

**Sources:** [sdk/src/reader.rs:123-187]()

### Construction Methods by Input Type

```mermaid
graph TD
    Reader["Reader"]
    
    subgraph "Input Methods"
        File["from_file(path)"]
        Stream["from_stream(format, stream)"]
        ManifestData["from_manifest_data_and_stream(data, format, stream)"]
        JSON["from_json(json)"]
    end
    
    File -->|"Reads file + sidecar"| Reader
    Stream -->|"Parses stream"| Reader
    ManifestData -->|"Uses external .c2pa"| Reader
    JSON -->|"Deserializes existing"| Reader
    
    subgraph "Builder Pattern"
        Context["from_context(ctx)"]
        SharedCtx["from_shared_context(&arc)"]
        WithFile["with_file(path)"]
        WithStream["with_stream(format, stream)"]
    end
    
    Context --> WithFile
    Context --> WithStream
    SharedCtx --> WithFile
    SharedCtx --> WithStream
    WithFile --> Reader
    WithStream --> Reader
```

**Title:** Reader Construction Methods

**Sources:** [sdk/src/reader.rs:217-365]()

## Reading from Different Sources

### File-based Reading

```rust
// Reads embedded manifest, checks for sidecar (.c2pa) if not found
let reader = Reader::from_file("asset.jpg")?;

// With context
let reader = Reader::from_context(context)
    .with_file("asset.jpg")?;
```

The file reader automatically:
1. Attempts to read embedded manifest
2. Falls back to `asset.c2pa` sidecar if no embedded manifest found
3. Validates the manifest store

**Sources:** [sdk/src/reader.rs:268-328]()

### Stream-based Reading

```rust
let mut file = File::open("asset.jpg")?;
let reader = Reader::from_stream("image/jpeg", &mut file)?;

// Async version
let reader = Reader::from_stream_async("image/jpeg", stream).await?;
```

Stream reading requires:
- Format specification (MIME type or file extension)
- Stream that implements `Read + Seek`
- `MaybeSend` trait (which is `Send` except on WASM)

**Sources:** [sdk/src/reader.rs:189-240]()

### Manifest Data with Stream

For sidecar or remote manifests:

```rust
// External manifest data
let manifest_bytes = std::fs::read("asset.c2pa")?;
let mut asset = File::open("asset.jpg")?;

let reader = Reader::from_manifest_data_and_stream(
    &manifest_bytes,
    "image/jpeg", 
    &mut asset
)?;
```

**Sources:** [sdk/src/reader.rs:445-475]()

### Fragmented Media

For BMFF fragmented files (DASH/HLS):

```rust
let init_segment = File::open("init.mp4")?;
let fragment = File::open("segment1.m4s")?;
let reader = Reader::from_fragment("video/mp4", init_segment, fragment)?;

// Multiple fragments
let fragments = vec![
    PathBuf::from("seg1.m4s"),
    PathBuf::from("seg2.m4s"),
];
let reader = Reader::from_fragmented_files(&init_path, &fragments)?;
```

**Sources:** [sdk/src/reader.rs:523-594]()

## Accessing Manifest Data

### Active Manifest

The active manifest is the most recent (provenance) manifest:

```rust
if let Some(manifest) = reader.active_manifest() {
    println!("Title: {:?}", manifest.title());
    println!("Format: {:?}", manifest.format());
    
    // Find specific assertions
    let actions: Actions = manifest.find_assertion(Actions::LABEL)?;
    for action in actions.actions() {
        println!("Action: {}", action.action());
    }
}
```

**Sources:** [sdk/src/reader.rs:689-695](), [sdk/src/manifest.rs:277-307]()

### All Manifests

Access the complete manifest hierarchy:

```rust
for (label, manifest) in reader.manifests() {
    println!("Manifest: {}", label);
    
    // Access ingredients recursively
    for ingredient in manifest.ingredients() {
        println!("  Ingredient: {:?}", ingredient.title());
    }
}
```

**Sources:** [sdk/src/reader.rs:697-702]()

### Manifest Label Navigation

```mermaid
graph TB
    Reader["Reader"]
    ActiveLabel["active_label(): Option&lt;&str&gt;"]
    Manifests["manifests(): &HashMap&lt;String, Manifest&gt;"]
    GetManifest["get_manifest(label): Option&lt;&Manifest&gt;"]
    
    Reader --> ActiveLabel
    Reader --> Manifests
    Reader --> GetManifest
    
    ActiveLabel -->|"e.g. 'urn:c2pa:abc...'"| Label["Manifest Label"]
    Label -->|"Use as key"| GetManifest
    GetManifest --> Manifest["Manifest"]
    
    Manifests -->|"Iterate all"| ManifestMap["Map&lt;Label, Manifest&gt;"]
    
    Manifest --> Ingredients["ingredients()"]
    Manifest --> Assertions["assertions()"]
    Ingredients -->|"Each has"| ActiveManifest["active_manifest label"]
```

**Title:** Manifest Label Navigation Pattern

**Sources:** [sdk/src/reader.rs:689-718]()

## Validation Results

### Validation State

The Reader provides three levels of validation information:

| Field | Type | Purpose | Status |
|-------|------|---------|--------|
| `validation_state` | `ValidationState` | High-level pass/fail | Current (2.x) |
| `validation_results` | `ValidationResults` | Detailed results by manifest | Current (2.x) |
| `validation_status` | `Vec<ValidationStatus>` | Flat list of issues | Deprecated (1.x) |

**Sources:** [sdk/src/reader.rs:90-121](), [sdk/src/validation_results.rs:1-100]()

### ValidationState Enum

```rust
pub enum ValidationState {
    Trusted,        // All validations passed with trusted signer
    Verified,       // All validations passed but signer not in trust list
    Untrusted,      // Validation passed but trust failed
    Informational,  // Informational issues found
    Failed,         // One or more validations failed
}

// Usage
match reader.validation_state() {
    ValidationState::Trusted => println!("Fully validated!"),
    ValidationState::Failed => println!("Validation failed"),
    _ => println!("See validation_results for details"),
}
```

**Sources:** [sdk/src/validation_results.rs:42-91]()

### Accessing Validation Details

```rust
if let Some(results) = reader.validation_results() {
    // Check active manifest validation
    if let Some(active_result) = results.active_manifest() {
        for issue in &active_result.failure {
            println!("Error: {} - {}", issue.code(), issue.explanation());
        }
        for info in &active_result.informational {
            println!("Info: {}", info.code());
        }
    }
    
    // Check ingredient validations
    for ingredient_result in results.ingredient_validations() {
        println!("Ingredient: {}", ingredient_result.manifest_label());
    }
}
```

**Sources:** [sdk/src/validation_results.rs:133-234]()

### Validation Result Structure

```mermaid
graph TB
    ValidationResults["ValidationResults"]
    
    ValidationResults --> State["validation_state: ValidationState"]
    ValidationResults --> Active["active_manifest: Option&lt;ManifestValidation&gt;"]
    ValidationResults --> Ingredients["ingredient_validations: Vec&lt;ManifestValidation&gt;"]
    
    subgraph ManifestValidation
        Label["manifest_label: String"]
        Success["success: Vec&lt;ValidationStatus&gt;"]
        Failure["failure: Vec&lt;ValidationStatus&gt;"]
        Informational["informational: Vec&lt;ValidationStatus&gt;"]
    end
    
    Active --> ManifestValidation
    Ingredients --> ManifestValidation
    
    subgraph ValidationStatus
        Code["code: String"]
        URL["url: Option&lt;String&gt;"]
        Explanation["explanation: Option&lt;String&gt;"]
    end
    
    Success --> ValidationStatus
    Failure --> ValidationStatus
    Informational --> ValidationStatus
```

**Title:** ValidationResults Data Structure

**Sources:** [sdk/src/validation_results.rs:93-234](), [sdk/src/validation_status.rs:36-57]()

## Post-Validation

For assertions that require async validation (like CAWG identity assertions):

```rust
use c2pa::identity::validator::CawgValidator;

// Read without validation
let settings = Settings::new()
    .with_value("verify.verify_after_reading", false)?;
let context = Context::new().with_settings(settings)?;

let mut reader = Reader::from_context(context)
    .with_file("asset.jpg")?;

// Post-validate asynchronously
reader.post_validate_async(&CawgValidator {}).await?;

// Now validation_results includes CAWG results
```

**Sources:** [sdk/src/reader.rs:595-680]()

### PostValidator Trait

Custom validators implement either `PostValidator` (sync) or `AsyncPostValidator`:

```rust
pub trait AsyncPostValidator {
    async fn validate(
        &self,
        label: &str,
        assertion: &ManifestAssertion,
        uri: &str,
        preliminary_claim: &PartialClaim,
        tracker: &mut StatusTracker,
    ) -> Result<Option<Value>>;
}
```

**Sources:** [sdk/src/reader.rs:64-87]()

## JSON Serialization

### Complete JSON Output

```rust
let reader = Reader::from_file("asset.jpg")?;

// Get complete JSON representation
let json_string = reader.json();
println!("{}", json_string);

// Get as serde_json::Value
let json_value = reader.to_json_value()?;
```

**Sources:** [sdk/src/reader.rs:720-751]()

### JSON Structure

The JSON output includes:
- `active_manifest`: Label of active manifest
- `manifests`: Map of all manifests with their assertions and ingredients
- `validation_results`: Complete validation information (if `include_validation` is true)

**Sources:** [sdk/src/reader.rs:720-751]()

## Resource Access

### Reading Resource Streams

Resources (thumbnails, data, manifest data) can be streamed:

```rust
let resource_ref = manifest.thumbnail_ref().unwrap();
let mut output = File::create("thumbnail.jpg")?;
reader.resource_to_stream(&resource_ref, &mut output)?;

// Or get bytes directly
let bytes = manifest.thumbnail();
```

**Sources:** [sdk/src/reader.rs:753-799](), [sdk/src/resource_store.rs:331-355]()

### Resource Types

Resources are referenced via `ResourceRef` structures:

```rust
pub struct ResourceRef {
    pub format: String,        // MIME type
    pub identifier: String,    // URI or path
    pub data_types: Option<Vec<AssetType>>,
    pub alg: Option<String>,   // Hash algorithm
    pub hash: Option<String>,  // Hash value
}
```

**Sources:** [sdk/src/resource_store.rs:121-160]()

## Advanced Features

### Remote Manifests

When the `fetch_remote_manifests` feature is enabled and settings allow:

```rust
let settings = Settings::new()
    .with_value("verify.remote_manifest_fetch", true)?;
let context = Context::new().with_settings(settings)?;

let reader = Reader::from_context(context)
    .with_file("asset.jpg")?;

// If manifest contains remote URL, Reader fetches it automatically
```

**Sources:** [sdk/src/store.rs:1687-1802]()

### Sidecar Detection

File-based readers automatically check for sidecar files:

1. Try embedded manifest in asset
2. If `Error::JumbfNotFound`, check for `{asset}.c2pa` file
3. Load sidecar if it exists

**Sources:** [sdk/src/reader.rs:268-328]()

### Store Access

For low-level access to the internal Store:

```rust
// Access the underlying Store (not recommended for typical use)
let store: &Store = &reader.store;

// Get detailed report
let report = reader.to_report()?;
let json = serde_json::to_string_pretty(&report)?;
```

**Sources:** [sdk/src/reader.rs:801-816](), [sdk/src/manifest_store_report.rs:25-74]()

## Integration Patterns

### Reader to Builder Conversion

Extract a manifest and modify it:

```rust
let reader = Reader::from_file("original.jpg")?;
let builder: Builder = reader.try_into()?;

// Modify and re-sign
builder.add_action(Action::new("c2pa.edited"))?;
// ... sign and save
```

**Sources:** [sdk/src/reader.rs:818-944]()

### Error Handling

```rust
use c2pa::{Error, Reader};

match Reader::from_file("asset.jpg") {
    Ok(reader) => {
        // Check validation even on success
        match reader.validation_state() {
            ValidationState::Failed => {
                // Examine validation_results
            }
            _ => println!("Valid manifest"),
        }
    }
    Err(Error::JumbfNotFound) => println!("No manifest found"),
    Err(Error::UnsupportedType) => println!("Unsupported format"),
    Err(Error::RemoteManifestUrl(url)) => {
        println!("Remote manifest at: {}", url)
    }
    Err(e) => eprintln!("Error: {}", e),
}
```

**Sources:** [sdk/src/error.rs:1-200](), [sdk/src/reader.rs:268-328]()

### Async vs Sync

Most Reader methods have both sync and async versions using the `async_generic` macro:

```rust
// Sync
let reader = Reader::from_file("asset.jpg")?;

// Async
let reader = Reader::from_file_async("asset.jpg").await?;

// Stream reading
let reader = Reader::from_stream("image/jpeg", stream)?;
let reader_async = Reader::from_stream_async("image/jpeg", stream).await?;
```

**Sources:** [sdk/src/reader.rs:189-240](), [sdk/src/reader.rs:268-328]()

### Feature Flags

Reader behavior varies by feature:

| Feature | Impact |
|---------|--------|
| `file_io` | Enables `from_file`, `with_file`, sidecar detection |
| `fetch_remote_manifests` | Enables automatic remote manifest fetching |
| `json_schema` | Adds JSON schema derivation to structures |

**Sources:** [sdk/src/lib.rs:151-189]()

## Implementation Architecture

### Reader Internal Components

```mermaid
graph TB
    Reader["Reader Struct"]
    
    subgraph "Reader Fields (sdk/src/reader.rs:90-121)"
        ActiveLabel["active_manifest: Option&lt;String&gt;"]
        Manifests["manifests: HashMap&lt;String, Manifest&gt;"]
        ValStatus["validation_status: Option&lt;Vec&lt;ValidationStatus&gt;&gt;"]
        ValResults["validation_results: Option&lt;ValidationResults&gt;"]
        ValState["validation_state: Option&lt;ValidationState&gt;"]
        Store["store: Store"]
        AssertionVals["assertion_values: HashMap&lt;String, Value&gt;"]
        Context["context: Arc&lt;Context&gt;"]
    end
    
    Reader --> ActiveLabel
    Reader --> Manifests
    Reader --> ValStatus
    Reader --> ValResults
    Reader --> ValState
    Reader --> Store
    Reader --> AssertionVals
    Reader --> Context
    
    Store -->|"from_stream()"| JumbfIO["jumbf_io module"]
    Store -->|"Claim parsing"| Claims["Vec&lt;Claim&gt;"]
    Claims -->|"Manifest::from_store()"| Manifests
    
    Context -->|"settings()"| Settings["Settings"]
    Settings -->|"trust anchors,<br/>verify options"| Store
```

**Title:** Reader Internal Architecture and Field Relationships

**Sources:** [sdk/src/reader.rs:90-121](), [sdk/src/store.rs:113-177]()

### Store to Manifest Conversion Flow

```mermaid
sequenceDiagram
    participant Reader
    participant Store
    participant Claim
    participant Manifest
    participant StatusTracker
    
    Reader->>Store: from_stream(format, stream, validation_log, context)
    Store->>Store: load_jumbf_from_stream()
    Store->>Store: validate signatures & hashes
    Store->>StatusTracker: log validation events
    Store-->>Reader: Store with claims
    
    Reader->>Store: claims()
    Store-->>Reader: Vec<&Claim>
    
    loop For each claim
        Reader->>Manifest: from_store(store, label, options, log, settings)
        Manifest->>Claim: get assertions, ingredients, metadata
        Manifest->>Manifest: Convert ClaimAssertions to ManifestAssertions
        Manifest->>Manifest: Build ingredient hierarchy
        Manifest-->>Reader: Manifest
    end
    
    Reader->>StatusTracker: convert to ValidationResults
    StatusTracker-->>Reader: ValidationResults
```

**Title:** Store to Manifest Conversion Sequence

**Sources:** [sdk/src/reader.rs:210-214](), [sdk/src/store.rs:1555-1686](), [sdk/src/manifest.rs:379-670]()

## Supported Formats

The Reader supports all formats handled by `jumbf_io`:

| Format | MIME Type | Notes |
|--------|-----------|-------|
| JPEG | `image/jpeg` | APP11 segments |
| PNG | `image/png` | caBX chunks |
| BMFF | `video/mp4`, `image/heic`, etc. | UUID boxes, supports fragmentation |
| TIFF/DNG | `image/tiff` | IFD tags |
| WebP | `image/webp` | RIFF chunks |
| AVIF | `image/avif` | BMFF-based |
| GIF | `image/gif` | Extension blocks |
| SVG | `image/svg+xml` | XML metadata |
| PDF | `application/pdf` | Requires `pdf` feature |

**Sources:** [sdk/src/jumbf_io.rs:1-100](), [sdk/src/asset_handlers/]()

---

**Primary Sources:**
- [sdk/src/reader.rs:1-944]() - Main Reader implementation
- [sdk/src/store.rs:113-1802]() - Internal Store logic
- [sdk/src/manifest.rs:1-670]() - Manifest generation from Store
- [sdk/src/validation_results.rs:1-300]() - Validation result structures
- [sdk/src/validation_status.rs:1-218]() - ValidationStatus details
- [sdk/src/resource_store.rs:1-427]() - Resource management
- [sdk/src/claim.rs:1-600]() - Claim structure and methods
- [sdk/src/context.rs:1-200]() - Context configuration

---

# Page: Assertions

# Assertions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [make_test_images/src/make_test_images.rs](make_test_images/src/make_test_images.rs)
- [sdk/examples/client/client.rs](sdk/examples/client/client.rs)
- [sdk/src/assertions/actions.rs](sdk/src/assertions/actions.rs)
- [sdk/src/assertions/ingredient.rs](sdk/src/assertions/ingredient.rs)
- [sdk/src/assertions/labels.rs](sdk/src/assertions/labels.rs)
- [sdk/src/assertions/metadata.rs](sdk/src/assertions/metadata.rs)
- [sdk/src/assertions/mod.rs](sdk/src/assertions/mod.rs)
- [sdk/src/settings/builder.rs](sdk/src/settings/builder.rs)
- [sdk/tests/integration.rs](sdk/tests/integration.rs)
- [sdk/tests/v2_api_integration.rs](sdk/tests/v2_api_integration.rs)

</details>



Assertions are structured data units within a C2PA manifest that make verifiable claims about a digital asset. Each assertion contains specific information such as actions performed on the asset, ingredients used, metadata, or cryptographic hashes for integrity verification. Assertions form the core building blocks of content credentials and are cryptographically bound to the asset through the manifest's signature.

For information about the overall data model structure that contains assertions, see [Data Model](#2.2). For creating assertions, see [Builder API](#2.3), and for reading them, see [Reader API](#2.4).

## Assertion Architecture

All assertions implement the `AssertionBase` trait and are stored within a manifest's assertion collection. Each assertion has a unique label that identifies its type and may include version and instance numbers.

```mermaid
graph TB
    subgraph "Assertion System"
        AssertionBase["AssertionBase trait"]
        AssertionCbor["AssertionCbor trait<br/>CBOR serialization"]
        AssertionJson["AssertionJson trait<br/>JSON serialization"]
        
        AssertionBase --> AssertionCbor
        AssertionBase --> AssertionJson
    end
    
    subgraph "Core Assertion Types"
        Actions["Actions<br/>c2pa.actions"]
        Ingredient["Ingredient<br/>c2pa.ingredient"]
        Metadata["Metadata<br/>c2pa.metadata"]
        DataHash["DataHash<br/>c2pa.hash.data"]
        BoxHash["BoxHash<br/>c2pa.hash.boxes"]
        BmffHash["BmffHash<br/>c2pa.hash.bmff"]
    end
    
    subgraph "Supporting Assertions"
        Thumbnail["Thumbnail<br/>c2pa.thumbnail.*"]
        TimeStamp["TimeStamp<br/>c2pa.time-stamp"]
        AssetReference["AssetReference<br/>c2pa.asset-ref"]
        SoftBinding["SoftBinding<br/>c2pa.soft-binding"]
    end
    
    AssertionBase -.implements.-> Actions
    AssertionBase -.implements.-> Ingredient
    AssertionBase -.implements.-> Metadata
    AssertionBase -.implements.-> DataHash
    AssertionBase -.implements.-> BoxHash
    AssertionBase -.implements.-> BmffHash
    AssertionBase -.implements.-> Thumbnail
    AssertionBase -.implements.-> TimeStamp
    AssertionBase -.implements.-> AssetReference
    AssertionBase -.implements.-> SoftBinding
```

**Sources:** [sdk/src/assertions/mod.rs:1-92](), [sdk/src/assertion.rs](), [sdk/src/assertions/labels.rs:1-380]()

## Assertion Labels

Each assertion type is identified by a label following a namespace pattern. Labels may include version suffixes (`.v2`, `.v3`) for schema evolution and instance suffixes (`__1`, `__2`) for multiple instances of the same type.

| Base Label | Constant | Purpose |
|------------|----------|---------|
| `c2pa.actions` | `ACTIONS` | Records actions taken on the asset |
| `c2pa.ingredient` | `INGREDIENT` | References source materials or parent assets |
| `c2pa.metadata` | `METADATA` | Structured metadata using JSON-LD |
| `c2pa.hash.data` | `DATA_HASH` | Cryptographic hash of asset data |
| `c2pa.hash.boxes` | `BOX_HASH` | Hash of specific structural elements |
| `c2pa.hash.bmff` | `BMFF_HASH` | BMFF-specific hash with Merkle trees |
| `c2pa.thumbnail.*` | `THUMBNAIL` | Visual preview images |
| `c2pa.time-stamp` | `TIMESTAMP` | Trusted timestamp from TSA |
| `c2pa.asset-ref` | `ASSET_REFERENCE` | References to external asset locations |
| `c2pa.soft-binding` | `SOFT_BINDING` | Perceptual hash for soft binding |

**Sources:** [sdk/src/assertions/labels.rs:16-214](), [sdk/src/assertions/mod.rs:16-92]()

### Label Parsing

The SDK provides functions to parse assertion labels into components:

```mermaid
graph LR
    Label["Label String<br/>'c2pa.ingredient.v3__2'"]
    
    Base["Base Label<br/>'c2pa.ingredient'<br/>labels::base()"]
    Version["Version<br/>3<br/>labels::version()"]
    Instance["Instance<br/>2<br/>labels::instance()"]
    
    Label --> Base
    Label --> Version
    Label --> Instance
    
    Parse["labels::parse_label()<br/>Returns (base, version, instance)"]
    Label --> Parse
```

**Sources:** [sdk/src/assertions/labels.rs:232-345]()

## Actions Assertion

The `Actions` assertion tracks the provenance chain by recording operations performed on an asset. It is one of the most critical assertions for establishing content authenticity.

```mermaid
graph TB
    subgraph "Actions Structure"
        ActionsAssertion["Actions<br/>c2pa.actions"]
        
        ActionsList["actions: Vec&lt;Action&gt;<br/>Ordered list of actions"]
        SoftwareAgents["software_agents: Option&lt;Vec&lt;ClaimGeneratorInfo&gt;&gt;<br/>Shared agent list"]
        AllActionsIncluded["all_actions_included: Option&lt;bool&gt;<br/>Completeness indicator"]
        Templates["templates: Option&lt;Vec&lt;ActionTemplate&gt;&gt;<br/>Reusable action templates"]
        
        ActionsAssertion --> ActionsList
        ActionsAssertion --> SoftwareAgents
        ActionsAssertion --> AllActionsIncluded
        ActionsAssertion --> Templates
    end
    
    subgraph "Individual Action"
        Action["Action"]
        
        ActionLabel["action: String<br/>e.g., c2pa.created"]
        When["when: Option&lt;DateT&gt;<br/>ISO-8601 timestamp"]
        SoftwareAgent["software_agent: Option&lt;SoftwareAgent&gt;"]
        Parameters["parameters: Option&lt;ActionParameters&gt;"]
        SourceType["source_type: Option&lt;DigitalSourceType&gt;"]
        Changes["changes: Option&lt;Vec&lt;RegionOfInterest&gt;&gt;"]
        Related["related: Option&lt;Vec&lt;Action&gt;&gt;"]
        
        Action --> ActionLabel
        Action --> When
        Action --> SoftwareAgent
        Action --> Parameters
        Action --> SourceType
        Action --> Changes
        Action --> Related
    end
    
    ActionsList -.contains.-> Action
```

**Sources:** [sdk/src/assertions/actions.rs:740-928](), [sdk/src/assertions/actions.rs:328-700]()

### Standard Action Types

The C2PA specification defines standard action types in the `c2pa_action` module:

| Action Constant | Label | Description |
|----------------|-------|-------------|
| `CREATED` | `c2pa.created` | Asset was first created (origin) |
| `OPENED` | `c2pa.opened` | Existing asset was opened as parent |
| `EDITED` | `c2pa.edited` | Generalized editorial changes |
| `PLACED` | `c2pa.placed` | Component ingredient was added |
| `CROPPED` | `c2pa.cropped` | Editorial content was cropped |
| `FILTERED` | `c2pa.filtered` | Appearance filters applied |
| `DRAWING` | `c2pa.drawing` | Drawing tools used |
| `COLOR_ADJUSTMENTS` | `c2pa.color_adjustments` | Tone/saturation changes |
| `ORIENTATION` | `c2pa.orientation` | Direction/position changes |
| `RESIZED` | `c2pa.resized` | Dimensions/file size changed |
| `CONVERTED` | `c2pa.converted` | Format conversion |
| `TRANSCODED` | `c2pa.transcoded` | Encoding conversion |
| `REPACKAGED` | `c2pa.repackaged` | Container format change |
| `PUBLISHED` | `c2pa.published` | Released to wider audience |
| `REDACTED` | `c2pa.redacted` | Content was removed/obscured |

**Sources:** [sdk/src/assertions/actions.rs:193-250]()

### Digital Source Types

The `DigitalSourceType` enum categorizes the origin of digital content:

```mermaid
graph TB
    subgraph "Capture-Based Sources"
        DigitalCapture["DigitalCapture<br/>Real-life digital camera capture"]
        ComputationalCapture["ComputationalCapture<br/>Multi-frame merge (HDR)"]
        ScreenCapture["ScreenCapture<br/>Screen recording"]
    end
    
    subgraph "Digitization Sources"
        NegativeFilm["NegativeFilm<br/>Scanned from negative"]
        PositiveFilm["PositiveFilm<br/>Scanned from transparency"]
        Print["Print<br/>Scanned from print"]
    end
    
    subgraph "Generative Sources"
        TrainedAlgorithmicMedia["TrainedAlgorithmicMedia<br/>AI/ML generated"]
        AlgorithmicMedia["AlgorithmicMedia<br/>Pure algorithmic (no training)"]
        DataDrivenMedia["DataDrivenMedia<br/>Programmatic visualization"]
    end
    
    subgraph "Composite Sources"
        Composite["Composite<br/>Mix of elements"]
        CompositeCapture["CompositeCapture<br/>All captured elements"]
        CompositeSynthetic["CompositeSynthetic<br/>Contains generative AI"]
        CompositeWithTrainedAlgorithmicMedia["CompositeWithTrainedAlgorithmicMedia<br/>Edited with generative AI"]
    end
    
    subgraph "Editing Sources"
        HumanEdits["HumanEdits<br/>Non-generative human edits"]
        AlgorithmicallyEnhanced["AlgorithmicallyEnhanced<br/>Algorithmic enhancement"]
        DigitalCreation["DigitalCreation<br/>Human digital creation"]
    end
```

**Sources:** [sdk/src/assertions/actions.rs:36-184]()

### Action Parameters

The `ActionParameters` structure contains additional context for specific actions:

```mermaid
graph LR
    ActionParameters["ActionParameters"]
    
    Ingredient["ingredient: Option&lt;HashedUri&gt;<br/>V1 single ingredient ref"]
    Ingredients["ingredients: Option&lt;Vec&lt;HashedUri&gt;&gt;<br/>V2 multiple ingredient refs"]
    Description["description: Option&lt;String&gt;<br/>Action description"]
    Redacted["redacted: Option&lt;String&gt;<br/>URI to redacted assertion"]
    SourceLang["source_language: Option&lt;String&gt;<br/>BCP-47 source language"]
    TargetLang["target_language: Option&lt;String&gt;<br/>BCP-47 target language"]
    MultipleInstances["multiple_instances: Option&lt;bool&gt;<br/>Performed multiple times"]
    Common["common: HashMap&lt;String, Value&gt;<br/>Custom parameters"]
    
    ActionParameters --> Ingredient
    ActionParameters --> Ingredients
    ActionParameters --> Description
    ActionParameters --> Redacted
    ActionParameters --> SourceLang
    ActionParameters --> TargetLang
    ActionParameters --> MultipleInstances
    ActionParameters --> Common
```

**Sources:** [sdk/src/assertions/actions.rs:284-319]()

## Ingredient Assertion

The `Ingredient` assertion describes source materials that contributed to the current asset. It supports three versions with different schemas.

```mermaid
graph TB
    subgraph "Ingredient Versions"
        V1["Version 1<br/>Title, format, instanceID required"]
        V2["Version 2<br/>Title, format required<br/>Added data, data_types"]
        V3["Version 3<br/>Relationship required<br/>ValidationResults, activeManifest"]
        
        V1 -.evolved to.-> V2
        V2 -.evolved to.-> V3
    end
    
    subgraph "Ingredient V3 Structure"
        Ing3["Ingredient (v3)"]
        
        Title["title: Option&lt;String&gt;"]
        Format["format: Option&lt;String&gt;"]
        Relationship["relationship: Relationship<br/>parentOf | componentOf | inputTo"]
        ValidationResults["validation_results: Option&lt;ValidationResults&gt;"]
        InstanceID["instance_id: Option&lt;String&gt;"]
        ActiveManifest["active_manifest: Option&lt;HashedUri&gt;"]
        ClaimSignature["claim_signature: Option&lt;HashedUri&gt;"]
        Thumbnail["thumbnail: Option&lt;HashedUri&gt;"]
        Data["data: Option&lt;HashedUri&gt;"]
        DataTypes["data_types: Option&lt;Vec&lt;AssetType&gt;&gt;"]
        
        Ing3 --> Title
        Ing3 --> Format
        Ing3 --> Relationship
        Ing3 --> ValidationResults
        Ing3 --> InstanceID
        Ing3 --> ActiveManifest
        Ing3 --> ClaimSignature
        Ing3 --> Thumbnail
        Ing3 --> Data
        Ing3 --> DataTypes
    end
```

**Sources:** [sdk/src/assertions/ingredient.rs:38-176]()

### Ingredient Relationships

```mermaid
graph LR
    Asset["Current Asset"]
    
    Parent["Parent Ingredient<br/>Relationship::ParentOf<br/>Asset derived from this"]
    Component["Component Ingredient<br/>Relationship::ComponentOf<br/>Part of this asset"]
    Input["Input Ingredient<br/>Relationship::InputTo<br/>Used in computation"]
    
    Parent --> Asset
    Component --> Asset
    Input --> Asset
```

**Sources:** [sdk/src/assertions/ingredient.rs:38-53]()

## Metadata Assertion

The `Metadata` assertion provides structured metadata using JSON-LD format. For C2PA standard metadata (`c2pa.metadata`), only specific schemas are allowed. Custom metadata can use any schema with appropriate namespaces.

```mermaid
graph TB
    subgraph "Metadata Structure"
        Meta["Metadata"]
        
        Context["context: HashMap&lt;String, String&gt;<br/>JSON-LD @context namespace mappings"]
        Value["value: HashMap&lt;String, Value&gt;<br/>Metadata fields with prefixes"]
        CustomLabel["custom_metadata_label: Option&lt;String&gt;<br/>For custom metadata types"]
        
        Meta --> Context
        Meta --> Value
        Meta --> CustomLabel
    end
    
    subgraph "Allowed Schemas (c2pa.metadata)"
        EXIF["exif: http://ns.adobe.com/exif/1.0/"]
        XMP["xmp: http://ns.adobe.com/xap/1.0/"]
        IPTC["Iptc4xmpExt: http://iptc.org/std/Iptc4xmpExt/2008-02-29/"]
        Photoshop["photoshop: http://ns.adobe.com/photoshop/1.0/"]
        TIFF["tiff: http://ns.adobe.com/tiff/1.0/"]
        DC["dc: http://purl.org/dc/elements/1.1/"]
        
        Context -.allows.-> EXIF
        Context -.allows.-> XMP
        Context -.allows.-> IPTC
        Context -.allows.-> Photoshop
        Context -.allows.-> TIFF
        Context -.allows.-> DC
    end
```

**Sources:** [sdk/src/assertions/metadata.rs:28-145](), [sdk/src/assertions/metadata.rs:147-175]()

### Allowed Metadata Fields

The `c2pa.metadata` assertion restricts fields to a whitelist of 292 approved fields from various schemas including:

- **EXIF:** GPS coordinates, camera settings, exposure data
- **IPTC:** Digital source type, event IDs, location data
- **Photoshop:** Creation date, color mode, document ancestors
- **TIFF:** Image dimensions, compression, device info
- **XMP:** Creation date, creator tool, ratings
- **DynamicMedia:** Audio/video technical metadata

**Sources:** [sdk/src/assertions/metadata.rs:180-486]()

## Hash Assertions

Hash assertions provide cryptographic integrity verification for different parts of the asset.

```mermaid
graph TB
    subgraph "Hash Assertion Types"
        DataHash["DataHash<br/>c2pa.hash.data<br/>SHA-256/384/512 of asset data"]
        BoxHash["BoxHash<br/>c2pa.hash.boxes<br/>Hash of structural elements"]
        BmffHash["BmffHash<br/>c2pa.hash.bmff<br/>Merkle tree for video fragments"]
    end
    
    subgraph "DataHash Structure"
        DH["DataHash"]
        Name["name: String<br/>Hash algorithm"]
        Value["value: Vec&lt;u8&gt;<br/>Hash value"]
        Pad["pad: Vec&lt;u8&gt;<br/>Padding for alignment"]
        
        DH --> Name
        DH --> Value
        DH --> Pad
    end
    
    subgraph "BoxHash Structure"
        BH["BoxHash"]
        Alg["alg: String"]
        Hash["hash: Vec&lt;u8&gt;"]
        Boxes["boxes: Vec&lt;BoxMap&gt;<br/>Per-box hashes"]
        
        BH --> Alg
        BH --> Hash
        BH --> Boxes
    end
    
    subgraph "BmffHash Structure"
        BMFF["BmffHash"]
        MerkleMap["merkle: MerkleMap<br/>Merkle tree structure"]
        Exclusions["exclusions: ExclusionsMap<br/>Excluded regions"]
        DataMap["data: DataMap<br/>Hashed data ranges"]
        
        BMFF --> MerkleMap
        BMFF --> Exclusions
        BMFF --> DataMap
    end
```

**Sources:** [sdk/src/assertions/data_hash.rs](), [sdk/src/assertions/box_hash.rs](), [sdk/src/assertions/bmff_hash.rs]()

## Working with Assertions

### Creating Assertions with Builder

Assertions are added to a manifest using the `Builder` API:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Builder as "Builder"
    participant Actions as "Actions"
    participant Action as "Action"
    participant Store as "Store"
    
    App->>Builder: Builder::new()
    App->>Actions: Actions::new()
    App->>Action: Action::new("c2pa.edited")
    App->>Action: set_when("2024-01-01T12:00:00Z")
    App->>Action: set_software_agent("MyApp")
    App->>Actions: add_action(action)
    App->>Builder: add_assertion(Actions::LABEL, &actions)
    Builder->>Store: store assertion
    App->>Builder: sign_file(signer, source, dest)
```

**Sources:** [sdk/tests/integration.rs:52-131](), [sdk/src/builder.rs]()

### Reading Assertions with Reader

Assertions are read from a manifest using the `Reader` API:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Reader as "Reader"
    participant Manifest as "Manifest"
    participant Assertion as "Assertion"
    participant Actions as "Actions"
    
    App->>Reader: Reader::from_file(path)
    App->>Reader: active_manifest()
    Reader-->>Manifest: Returns Manifest
    App->>Manifest: assertions()
    Manifest-->>App: Vec&lt;AssertionData&gt;
    App->>Assertion: find by label
    App->>Assertion: to_assertion::&lt;Actions&gt;()
    Assertion-->>Actions: Deserialized Actions
    App->>Actions: actions()
    Actions-->>App: &[Action]
```

**Sources:** [sdk/examples/client/client.rs:30-92](), [sdk/src/reader.rs]()

## Assertion Creation and Validation Flow

```mermaid
graph TB
    subgraph "Creation Flow"
        Create1["Create assertion struct<br/>(Actions, Ingredient, etc.)"]
        Create2["Set required fields"]
        Create3["Add to Builder via<br/>Builder::add_assertion()"]
        Create4["Builder serializes to CBOR/JSON<br/>via AssertionBase::to_assertion()"]
        Create5["Store in Claim"]
        Create6["Sign with COSE signature"]
        
        Create1 --> Create2
        Create2 --> Create3
        Create3 --> Create4
        Create4 --> Create5
        Create5 --> Create6
    end
    
    subgraph "Validation Flow"
        Val1["Reader extracts JUMBF"]
        Val2["Verify COSE signature"]
        Val3["Parse assertion CBOR/JSON"]
        Val4["Deserialize via<br/>AssertionBase::from_assertion()"]
        Val5["Validate assertion schema"]
        Val6["Verify hashes if applicable"]
        Val7["Return ValidationStatus"]
        
        Val1 --> Val2
        Val2 --> Val3
        Val3 --> Val4
        Val4 --> Val5
        Val5 --> Val6
        Val6 --> Val7
    end
    
    Create6 -.stored.-> Val1
```

**Sources:** [sdk/src/builder.rs](), [sdk/src/reader.rs](), [sdk/src/assertion.rs](), [sdk/src/store.rs]()

## Version Compatibility

Assertions support versioning to allow schema evolution while maintaining backward compatibility:

| Assertion | Versions | Key Differences |
|-----------|----------|-----------------|
| `c2pa.ingredient` | v1, v2, v3 | v1: requires instanceID; v2: adds data fields; v3: adds validationResults |
| `c2pa.actions` | v1, v2 | v2: adds related actions, reason field, templates |
| `c2pa.metadata` | v1 | Stable schema with validated field list |
| `c2pa.hash.bmff` | v1, v2 | v2: enhanced Merkle tree structure |

**Sources:** [sdk/src/assertions/ingredient.rs:38-176](), [sdk/src/assertions/actions.rs:776-777]()

## Custom Assertions

Custom assertions can be created by implementing the `AssertionBase` trait. Custom metadata assertions must follow the label pattern `<entity>.<namespace>.metadata`:

```mermaid
graph TB
    subgraph "Custom Assertion Requirements"
        Label["Label must match pattern:<br/>'entity.namespace.metadata'<br/>Validated by METADATA_LABEL_REGEX"]
        Schema["Define JSON-LD @context<br/>with namespace mappings"]
        Fields["All fields must have<br/>namespace prefixes"]
        Impl["Implement AssertionBase trait"]
        
        Label --> Schema
        Schema --> Fields
        Fields --> Impl
    end
    
    subgraph "Implementation"
        Base["AssertionBase::LABEL"]
        Version["AssertionBase::VERSION"]
        ToAssertion["to_assertion() method"]
        FromAssertion["from_assertion() method"]
        
        Impl --> Base
        Impl --> Version
        Impl --> ToAssertion
        Impl --> FromAssertion
    end
```

**Sources:** [sdk/src/assertions/metadata.rs:49-114](), [sdk/src/assertions/labels.rs:222-230](), [sdk/src/assertion.rs]()

---

# Page: Asset Handlers

# Asset Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/src/asset_handlers/bmff_io.rs](sdk/src/asset_handlers/bmff_io.rs)
- [sdk/src/asset_handlers/gif_io.rs](sdk/src/asset_handlers/gif_io.rs)
- [sdk/src/asset_handlers/jpeg_io.rs](sdk/src/asset_handlers/jpeg_io.rs)
- [sdk/src/asset_handlers/mp3_io.rs](sdk/src/asset_handlers/mp3_io.rs)
- [sdk/src/asset_handlers/png_io.rs](sdk/src/asset_handlers/png_io.rs)
- [sdk/src/asset_handlers/riff_io.rs](sdk/src/asset_handlers/riff_io.rs)
- [sdk/src/asset_handlers/svg_io.rs](sdk/src/asset_handlers/svg_io.rs)
- [sdk/src/asset_handlers/tiff_io.rs](sdk/src/asset_handlers/tiff_io.rs)
- [sdk/src/asset_io.rs](sdk/src/asset_io.rs)
- [sdk/src/error.rs](sdk/src/error.rs)
- [sdk/src/jumbf_io.rs](sdk/src/jumbf_io.rs)
- [sdk/src/utils/xmp_inmemory_utils.rs](sdk/src/utils/xmp_inmemory_utils.rs)

</details>



## Purpose and Scope

Asset Handlers provide format-specific implementations for reading, writing, and manipulating C2PA manifest data across different media file types. They abstract the complexities of various file formats (JPEG, PNG, MP4, TIFF, etc.) behind common interfaces, enabling the C2PA SDK to work seamlessly with diverse media assets.

This document covers the asset handler architecture, core traits, implementation patterns, and format-specific handlers. For information about the overall Builder and Reader APIs that utilize these handlers, see [Builder API](#2.3) and [Reader API](#2.4). For cryptographic operations and signing, see [Cryptography](#2.7).

## Asset Handler Architecture

### Core Trait Hierarchy

```mermaid
graph TB
    subgraph "Core Traits"
        CAIReader["CAIReader<br/>Read C2PA data"]
        CAIWriter["CAIWriter<br/>Write C2PA data"] 
        AssetIO["AssetIO<br/>Main handler interface"]
    end
    
    subgraph "Optional Traits"
        AssetPatch["AssetPatch<br/>Patch existing manifests"]
        RemoteRefEmbed["RemoteRefEmbed<br/>Embed remote references"]
        AssetBoxHash["AssetBoxHash<br/>Box hashing support"]
        ComposedManifestRef["ComposedManifestRef<br/>Composed data support"]
    end
    
    AssetIO --> CAIReader
    AssetIO --> CAIWriter
    AssetIO -.-> AssetPatch
    AssetIO -.-> RemoteRefEmbed
    AssetIO -.-> AssetBoxHash
    AssetIO -.-> ComposedManifestRef
```

Sources: [sdk/src/asset_io.rs:115-211]()

### Handler Registration System

```mermaid
graph LR
    subgraph "Handler Registry"
        CAI_READERS["CAI_READERS<br/>HashMap<String, Box<dyn AssetIO>>"]
        CAI_WRITERS["CAI_WRITERS<br/>HashMap<String, Box<dyn CAIWriter>>"]
    end
    
    subgraph "Handler Implementations"
        JpegIO["JpegIO"]
        PngIO["PngIO"]
        BmffIO["BmffIO"]
        TiffIO["TiffIO"]
        RiffIO["RiffIO"]
        SvgIO["SvgIO"]
        Mp3IO["Mp3IO"]
        GifIO["GifIO"]
        C2paIO["C2paIO"]
        PdfIO["PdfIO"]
    end
    
    JpegIO --> CAI_READERS
    PngIO --> CAI_READERS
    BmffIO --> CAI_READERS
    TiffIO --> CAI_READERS
    RiffIO --> CAI_READERS
    SvgIO --> CAI_READERS
    Mp3IO --> CAI_READERS
    GifIO --> CAI_READERS
    C2paIO --> CAI_READERS
    PdfIO --> CAI_READERS
    
    JpegIO --> CAI_WRITERS
    PngIO --> CAI_WRITERS
    BmffIO --> CAI_WRITERS
    RiffIO --> CAI_WRITERS
    SvgIO --> CAI_WRITERS
    Mp3IO --> CAI_WRITERS
    GifIO --> CAI_WRITERS
    C2paIO --> CAI_WRITERS
```

Sources: [sdk/src/jumbf_io.rs:38-96]()

## Core Interfaces

### CAIReader Trait

The `CAIReader` trait defines the interface for reading C2PA data from assets:

| Method | Purpose | Returns |
|--------|---------|---------|
| `read_cai()` | Extract C2PA manifest store | `Result<Vec<u8>>` |
| `read_xmp()` | Extract XMP metadata | `Option<String>` |

Sources: [sdk/src/asset_io.rs:117-124]()

### CAIWriter Trait

The `CAIWriter` trait handles writing C2PA data to assets:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `write_cai()` | Embed C2PA manifest store | `input_stream`, `output_stream`, `store_bytes` |
| `get_object_locations_from_stream()` | Find C2PA placement locations | `input_stream` |
| `remove_cai_store_from_stream()` | Remove existing C2PA data | `input_stream`, `output_stream` |

Sources: [sdk/src/asset_io.rs:126-147]()

### AssetIO Trait

The main `AssetIO` trait combines reader/writer functionality with file operations:

```mermaid
graph TB
    AssetIO["AssetIO"]
    
    subgraph "Core Methods"
        new["new(asset_type)"]
        get_handler["get_handler(asset_type)"]
        get_reader["get_reader()"]
        get_writer["get_writer(asset_type)"]
        supported_types["supported_types()"]
    end
    
    subgraph "File Operations"
        read_cai_store["read_cai_store(path)"]
        save_cai_store["save_cai_store(path, bytes)"]
        get_object_locations["get_object_locations(path)"]
        remove_cai_store["remove_cai_store(path)"]
    end
    
    subgraph "Optional Capabilities"
        asset_patch_ref["asset_patch_ref()"]
        remote_ref_writer_ref["remote_ref_writer_ref()"]
        asset_box_hash_ref["asset_box_hash_ref()"]
        composed_data_ref["composed_data_ref()"]
    end
    
    AssetIO --> new
    AssetIO --> get_handler
    AssetIO --> get_reader
    AssetIO --> get_writer
    AssetIO --> supported_types
    AssetIO --> read_cai_store
    AssetIO --> save_cai_store
    AssetIO --> get_object_locations
    AssetIO --> remove_cai_store
    AssetIO -.-> asset_patch_ref
    AssetIO -.-> remote_ref_writer_ref
    AssetIO -.-> asset_box_hash_ref
    AssetIO -.-> composed_data_ref
```

Sources: [sdk/src/asset_io.rs:150-211]()

## Format-Specific Handlers

### JPEG Handler (JpegIO)

Handles JPEG files using APP11 segments for C2PA data storage:

| Feature | Implementation |
|---------|----------------|
| **C2PA Storage** | APP11 segments with JPEG XT markers |
| **XMP Storage** | APP1 segments with XMP signature |
| **Supported Types** | `jpg`, `jpeg`, `image/jpeg` |
| **Special Features** | Multi-segment support for large manifests |

Key implementation details:
- Uses `img_parts` crate for JPEG parsing
- Stores C2PA data in APP11 segments with JPEG XT headers
- Supports segmentation for manifests larger than 64KB
- Implements box hashing for JPEG structure analysis

Sources: [sdk/src/asset_handlers/jpeg_io.rs:45-561]()

### PNG Handler (PngIO)

Manages PNG files using custom chunks:

| Feature | Implementation |
|---------|----------------|
| **C2PA Storage** | Custom `caBX` chunks |
| **XMP Storage** | iTXt chunks with XMP key |
| **Supported Types** | `png`, `image/png` |
| **Special Features** | Chunk position management |

Implementation uses `png_pong` crate for chunk manipulation and places C2PA data after the IHDR chunk.

Sources: [sdk/src/asset_handlers/png_io.rs:47-561]()

### BMFF Handler (BmffIO)

Handles ISO Base Media File Format containers (MP4, MOV, HEIF, AVIF):

| Feature | Implementation |
|---------|----------------|
| **C2PA Storage** | UUID boxes with C2PA identifier |
| **XMP Storage** | UUID boxes with XMP identifier |
| **Supported Types** | `mp4`, `mov`, `heif`, `heic`, `avif`, `m4a`, `m4v` |
| **Special Features** | Box tree navigation, offset adjustment |

The BMFF handler is the most complex, supporting:
- Box tree parsing and manipulation
- Offset adjustment for existing references
- Merkle tree generation for box hashing
- Multiple manifest placement strategies

Sources: [sdk/src/asset_handlers/bmff_io.rs:73-89](), [sdk/src/asset_handlers/bmff_io.rs:1456-1500]()

### TIFF Handler (TiffIO)

Manages TIFF and DNG files using IFD tags:

| Feature | Implementation |
|---------|----------------|
| **C2PA Storage** | Custom IFD tag 0xcd41 |
| **XMP Storage** | IFD tag 0x02bc |
| **Supported Types** | `tif`, `tiff`, `dng`, `arw`, `nef` |
| **Special Features** | Endianness handling, BigTIFF support |

The TIFF handler includes sophisticated IFD parsing and supports both little-endian and big-endian formats.

Sources: [sdk/src/asset_handlers/tiff_io.rs:57-78]()

### Additional Handlers

| Handler | Formats | Storage Method |
|---------|---------|----------------|
| **RiffIO** | AVI, WAV, WebP | RIFF chunks |
| **SvgIO** | SVG, XML | XML metadata elements |
| **Mp3IO** | MP3 | ID3v2 GEOB frames |
| **GifIO** | GIF | Application extension blocks |
| **C2paIO** | C2PA | Direct manifest files |

Sources: [sdk/src/asset_handlers/riff_io.rs:38-51](), [sdk/src/asset_handlers/svg_io.rs:50-59](), [sdk/src/asset_handlers/mp3_io.rs:41]()

## Handler Discovery and Usage

### Format Detection

```mermaid
graph LR
    subgraph "Input"
        file_path["File Path"]
        mime_type["MIME Type"]
        extension["File Extension"]
    end
    
    subgraph "Discovery Functions"
        get_file_extension["get_file_extension()"]
        get_assetio_handler["get_assetio_handler()"]
        get_cailoader_handler["get_cailoader_handler()"]
        get_caiwriter_handler["get_caiwriter_handler()"]
    end
    
    subgraph "Handler Maps"
        CAI_READERS_map["CAI_READERS"]
        CAI_WRITERS_map["CAI_WRITERS"]
    end
    
    file_path --> get_file_extension
    get_file_extension --> get_assetio_handler
    mime_type --> get_assetio_handler
    extension --> get_assetio_handler
    
    get_assetio_handler --> CAI_READERS_map
    get_cailoader_handler --> CAI_READERS_map
    get_caiwriter_handler --> CAI_WRITERS_map
```

Sources: [sdk/src/jumbf_io.rs:152-174]()

### Usage Patterns

Handlers are typically used through high-level functions:

```mermaid
sequenceDiagram
    participant Client
    participant jumbf_io
    participant Handler
    participant FileSystem
    
    Client->>jumbf_io: load_jumbf_from_file(path)
    jumbf_io->>jumbf_io: get_file_extension(path)
    jumbf_io->>jumbf_io: get_assetio_handler(ext)
    jumbf_io->>Handler: read_cai_store(path)
    Handler->>FileSystem: open(path)
    Handler->>Handler: parse format structure
    Handler->>Handler: extract C2PA data
    Handler-->>jumbf_io: manifest bytes
    jumbf_io-->>Client: Result<Vec<u8>>
```

Sources: [sdk/src/jumbf_io.rs:285-293]()

## Advanced Features

### Object Location Detection

Handlers implement `get_object_locations_from_stream()` to identify where different data objects (C2PA, XMP, other) are located within files. This is crucial for hash calculations:

```mermaid
graph TB
    subgraph "HashObjectPositions"
        offset["offset: usize"]
        length["length: usize"] 
        htype["htype: HashBlockObjectType"]
    end
    
    subgraph "HashBlockObjectType"
        Cai["Cai"]
        Xmp["Xmp"]
        Other["Other"]
    end
    
    htype --> Cai
    htype --> Xmp
    htype --> Other
```

Sources: [sdk/src/asset_io.rs:24-41]()

### Remote Reference Embedding

The `RemoteRefEmbed` trait enables embedding references to external manifests:

| Embed Type | Description | Supported Formats |
|------------|-------------|-------------------|
| `Xmp(String)` | XMP-based reference | JPEG, PNG, TIFF, MP4, WebP |
| `StegoS(String)` | Steganographic (future) | Limited |
| `StegoB(Vec<u8>)` | Binary steganographic (future) | Limited |
| `Watermark(String)` | Watermark-based (future) | Limited |

Sources: [sdk/src/asset_io.rs:236-243]()

### Asset Patching

The `AssetPatch` trait allows efficient updates of existing manifest stores without rewriting entire files, provided the new manifest is the same size as the existing one.

Sources: [sdk/src/asset_io.rs:214-223]()

## Error Handling

Asset handlers use the common `Error` enum for consistent error reporting:

| Error Type | Description | Common Causes |
|------------|-------------|---------------|
| `UnsupportedType` | Format not supported | Unrecognized file extension |
| `InvalidAsset` | Malformed file | Corrupted file structure |
| `JumbfNotFound` | No C2PA data found | Clean file or removed manifest |
| `TooManyManifestStores` | Multiple C2PA stores | Invalid file state |
| `EmbeddingError` | Write operation failed | File permissions, disk space |

Sources: [sdk/src/error.rs:225-238]()

---

# Page: Cryptography

# Cryptography

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/src/callback_signer.rs](sdk/src/callback_signer.rs)
- [sdk/src/cose_sign.rs](sdk/src/cose_sign.rs)
- [sdk/src/cose_validator.rs](sdk/src/cose_validator.rs)
- [sdk/src/signer.rs](sdk/src/signer.rs)
- [sdk/src/utils/test_signer.rs](sdk/src/utils/test_signer.rs)

</details>



## Purpose and Scope

This document describes the cryptographic subsystems in the c2pa-rs SDK, covering:
- Digital signature generation and verification using COSE (CBOR Object Signing and Encryption)
- Certificate handling, validation, and trust policies
- Time stamping support via RFC 3161
- OCSP stapling for revocation checking

For hash-based integrity verification (BoxHash, BmffHash, Merkle trees), see [Hashing and Integrity](#2.9). For trust policy configuration, see [Configuration and Trust](#2.8).

## Overview

The cryptography system provides a trait-based signing abstraction that supports multiple implementations, cryptographic algorithms, and integration points. The core operations are:
- **Signing**: Generate COSE_Sign1 signatures over C2PA claims
- **Verification**: Validate COSE signatures and certificate chains
- **Time stamping**: Prove when signatures were created using RFC 3161 timestamps
- **Revocation checking**: Verify certificate status via OCSP or CRL

## Signing Architecture

### Signer Traits

The SDK defines two primary signing interfaces:

**`Signer` trait** ([sdk/src/signer.rs:48-145]()) - Synchronous signing interface:
- `sign(&self, data: &[u8]) -> Result<Vec<u8>>` - Generate signature over data
- `alg(&self) -> SigningAlg` - Return signing algorithm identifier
- `certs(&self) -> Result<Vec<Vec<u8>>>` - Return certificate chain (DER-encoded)
- `reserve_size(&self) -> usize` - Maximum signature size for buffer allocation
- `time_authority_url(&self) -> Option<String>` - Optional Time Stamp Authority URL
- `ocsp_val(&self) -> Option<Vec<u8>>` - Pre-fetched OCSP response for stapling
- `send_timestamp_request(&self, message: &[u8])` - Request RFC 3161 timestamp

**`AsyncSigner` trait** ([sdk/src/signer.rs:173-277]()) - Asynchronous variant with same interface but async methods.

### Supported Algorithms

The `SigningAlg` enum defines supported signing algorithms:
- **RSA-PSS**: `Ps256`, `Ps384`, `Ps512` (RSA-PSS with SHA-256/384/512)
- **ECDSA**: `Es256`, `Es384`, `Es512` (ECDSA with SHA-256/384/512)
- **EdDSA**: `Ed25519` (Edwards-curve signature)

Sources: [sdk/src/signer.rs:48-277](), [sdk/src/crypto/raw_signature.rs]()

### Signer Trait Architecture

```mermaid
graph TB
    subgraph "Public Signing Traits"
        Signer["Signer<br/>sdk/src/signer.rs:48-145<br/><br/>sign(data) -> Vec<u8><br/>alg() -> SigningAlg<br/>certs() -> Vec<Vec<u8>><br/>reserve_size() -> usize<br/>time_authority_url()<br/>ocsp_val()"]
        AsyncSigner["AsyncSigner<br/>sdk/src/signer.rs:173-277<br/><br/>async sign(data) -> Vec<u8><br/>alg() -> SigningAlg<br/>certs() -> Vec<Vec<u8>><br/>reserve_size() -> usize<br/>async ocsp_val()"]
    end
    
    subgraph "Lower-Level Traits"
        RawSigner["RawSigner<br/>crypto::raw_signature<br/><br/>sign(data)<br/>alg()<br/>cert_chain()<br/>ocsp_response()"]
        AsyncRawSigner["AsyncRawSigner<br/>crypto::raw_signature<br/><br/>async sign(data)<br/>alg()<br/>cert_chain()<br/>async ocsp_response()"]
        TimeStampProvider["TimeStampProvider<br/>crypto::time_stamp<br/><br/>time_stamp_service_url()<br/>time_stamp_request_body()<br/>send_time_stamp_request()"]
    end
    
    subgraph "Implementations"
        CallbackSigner["CallbackSigner<br/>sdk/src/callback_signer.rs:33-51<br/><br/>context: *const ()<br/>callback: Box<CallbackFunc><br/>alg: SigningAlg<br/>certs: Vec<u8>"]
        RawSignerWrapper["RawSignerWrapper<br/>sdk/src/signer.rs:435-481<br/><br/>wraps Box<dyn RawSigner>"]
        TestSigner["test_signer()<br/>utils/test_signer.rs:28-34<br/><br/>creates RawSignerWrapper<br/>with test fixtures"]
    end
    
    subgraph "Algorithm Enum"
        SigningAlg["SigningAlg<br/>crypto::raw_signature<br/><br/>Ps256, Ps384, Ps512<br/>Es256, Es384, Es512<br/>Ed25519"]
    end
    
    Signer -->|"returns"| SigningAlg
    AsyncSigner -->|"returns"| SigningAlg
    CallbackSigner -->|"implements"| Signer
    CallbackSigner -->|"implements"| AsyncSigner
    RawSignerWrapper -->|"implements"| Signer
    RawSignerWrapper -->|"wraps"| RawSigner
    TestSigner -->|"creates"| RawSignerWrapper
    
    Signer -.->|"optional raw_signer()"| RawSigner
    AsyncSigner -.->|"optional async_raw_signer()"| AsyncRawSigner
    Signer -->|"extends"| TimeStampProvider
```

Sources: [sdk/src/signer.rs:48-481](), [sdk/src/callback_signer.rs:33-51](), [sdk/src/utils/test_signer.rs:28-34]()

### Signer Implementations

**CallbackSigner** ([sdk/src/callback_signer.rs:33-51]()) - Callback-based signer for custom implementations:

| Field | Type | Purpose |
|-------|------|---------|
| `context` | `*const ()` | Opaque pointer for callback state |
| `callback` | `Box<CallbackFunc>` | Function that performs signing |
| `alg` | `SigningAlg` | Signing algorithm identifier |
| `certs` | `Vec<u8>` | PEM-encoded certificate chain |
| `reserve_size` | `usize` | Maximum signature buffer size |
| `tsa_url` | `Option<String>` | Optional timestamp authority URL |

The callback function signature: `Fn(*const (), &[u8]) -> Result<Vec<u8>>`

Example from [sdk/src/callback_signer.rs:98-107]():
```rust
let ed_signer = |_context: *const _, data: &[u8]| 
    CallbackSigner::ed25519_sign(data, PRIVATE_KEY);
let signer = CallbackSigner::new(ed_signer, SigningAlg::Ed25519, CERTS);
```

**RawSignerWrapper** ([sdk/src/signer.rs:435-481]()) - Adapts `RawSigner` implementations to `Signer` trait, handling timestamp provider integration and OCSP response forwarding.

Sources: [sdk/src/callback_signer.rs:33-186](), [sdk/src/signer.rs:435-481]()

## COSE Signing

### Sign Claim Entry Point

The primary API for signature generation is `sign_claim`:

**Function**: [sdk/src/cose_sign.rs:54-110]() - `sign_claim`

Parameters:
- `claim_bytes: &[u8]` - Serialized C2PA claim data
- `signer: &dyn Signer` - Signer implementation
- `box_size: usize` - Reserved space for signature in JUMBF manifest
- `settings: &Settings` - Configuration including trust settings

Returns: `Result<Vec<u8>>` - Padded COSE_Sign1 signature bytes

**Process**:
1. Validate input is valid C2PA `Claim` via `Claim::from_data`
2. Determine timestamp storage format based on claim version:
   - V1: `TimeStampStorage::V1_sigTst`
   - V2: `TimeStampStorage::V2_sigTst2_CTT`
3. Call `cose_sign` to generate COSE_Sign1 structure
4. Verify generated signature via `verify_cose` (sanity check)
5. Return signature bytes padded to `box_size`

Async variant `sign_claim_async` available at same location.

Sources: [sdk/src/cose_sign.rs:54-110]()

### COSE Signature Generation Flow

```mermaid
graph TD
    SignClaim["sign_claim<br/>cose_sign.rs:54-110"]
    ValidateClaim["Claim::from_data<br/>Validate claim structure"]
    DetermineTSS["Determine TimeStampStorage<br/>claim.version() > 1?<br/>V2_sigTst2_CTT : V1_sigTst"]
    CoseSign["cose_sign<br/>cose_sign.rs:114-155"]
    
    subgraph "Certificate Validation"
        GetCerts["signer.certs()<br/>Extract certificate chain"]
        ValidateCert["signing_cert_valid<br/>cose_sign.rs:157-178"]
        CheckProfile["check_end_entity_certificate_profile<br/>crypto::cose"]
        CheckEKU["Validate Extended Key Usage<br/>Apply trust_config if present"]
    end
    
    subgraph "Generate COSE_Sign1"
        ExtractRawSigner["signer.raw_signer()<br/>or wrap in SignerWrapper"]
        CallSign["crypto::cose::sign<br/>or sign_async"]
        PadSignature["Pad to box_size"]
    end
    
    VerifyCose["verify_cose<br/>Sanity check signature<br/>cose_validator.rs:48-120"]
    ReturnBytes["Return Vec<u8><br/>COSE_Sign1 bytes"]
    
    SignClaim --> ValidateClaim
    ValidateClaim --> DetermineTSS
    DetermineTSS --> CoseSign
    CoseSign --> GetCerts
    GetCerts --> ValidateCert
    ValidateCert --> CheckProfile
    CheckProfile --> CheckEKU
    CheckEKU --> ExtractRawSigner
    ExtractRawSigner --> CallSign
    CallSign --> PadSignature
    PadSignature --> VerifyCose
    VerifyCose --> ReturnBytes
```

Sources: [sdk/src/cose_sign.rs:54-155](), [sdk/src/cose_validator.rs:48-120]()

### Internal Signing Implementation

[sdk/src/cose_sign.rs:114-155]() - **`cose_sign`** internal function:

1. **Certificate validation**: Calls `signing_cert_valid` on first certificate in chain
2. **Signer extraction**: Attempts to get `RawSigner` via `signer.raw_signer()`, otherwise wraps `Signer` in `SignerWrapper`
3. **COSE generation**: Calls `crypto::cose::sign` (or `sign_async`) which:
   - Creates COSE_Sign1 protected header with algorithm
   - Adds unprotected header with certificate chain (`x5chain`)
   - Optionally requests and embeds RFC 3161 timestamp
   - Optionally includes OCSP response in `rVals/ocspVals`
   - Generates signature over protected header + payload
   - Pads signature to `box_size`

[sdk/src/cose_sign.rs:157-178]() - **`signing_cert_valid`** validates signing certificate:
- Creates `CertificateTrustPolicy` with trust configuration
- Applies custom EKUs from `settings.trust.trust_config` if provided
- Calls `check_end_entity_certificate_profile` to verify:
  - Key usage extensions
  - Extended key usage for document signing
  - Basic constraints
  - Certificate policies

Sources: [sdk/src/cose_sign.rs:114-178]()

### COSE_Sign1 Structure

The generated COSE_Sign1 structure contains:

| Component | Location | Content |
|-----------|----------|---------|
| Protected Header | `CoseSign1.protected` | Algorithm identifier (e.g., PS256) |
| Unprotected Header | `CoseSign1.unprotected` | Certificate chain (`x5chain`), OCSP responses (`rVals/ocspVals`), Timestamps (`sigTst`) |
| Payload | `CoseSign1.payload` | Claim data bytes |
| Signature | `CoseSign1.signature` | Cryptographic signature |

OCSP stapling example from [sdk/src/cose_validator.rs:373-406]():
```
rVals: {
  ocspVals: [
    <DER-encoded OCSP response>
  ]
}
```

Sources: [sdk/src/cose_sign.rs](), [sdk/src/cose_validator.rs:373-406]()

## COSE Validation

### Verify COSE Function

[sdk/src/cose_validator.rs:48-120]() - **`verify_cose`** validates COSE_Sign1 signatures:

**Parameters**:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `cose_bytes` | `&[u8]` | Serialized COSE_Sign1 structure |
| `data` | `&[u8]` | Original claim data that was signed |
| `additional_data` | `&[u8]` | Optional additional authenticated data |
| `cert_check` | `bool` | Whether to perform certificate validation |
| `ctp` | `&CertificateTrustPolicy` | Trust policy configuration |
| `tst_info` | `Option<&TstInfo>` | Optional timestamp override |
| `validation_log` | `&mut StatusTracker` | Tracks validation issues |
| `settings` | `&Settings` | Configuration settings |

**Returns**: `Result<CertificateInfo>` - Certificate metadata and validation status

**Validation Process**:

1. **Parse COSE**: `parse_cose_sign1` extracts and validates COSE_Sign1 structure
2. **Timestamp validation**: 
   - If `tst_info` provided, use it
   - Otherwise call `validate_cose_tst_info` (or async variant)
   - Timestamp failures are non-fatal per C2PA spec ([sdk/src/cose_validator.rs:72-75]())
3. **Select verifier** based on settings:
   - `VerifyTrustPolicy` - Full trust and profile validation
   - `VerifyCertificateProfileOnly` - Profile check only, skip trust validation
   - `IgnoreProfileAndTrustPolicy` - Signature verification only
4. **Verify signature**: `verifier.verify_signature` performs cryptographic and certificate validation

Sources: [sdk/src/cose_validator.rs:48-120]()

### Validation Architecture

```mermaid
graph TB
    VerifyCose["verify_cose<br/>cose_validator.rs:48-120"]
    ParseCose["parse_cose_sign1<br/>crypto::cose<br/><br/>Parse CBOR structure<br/>Extract protected/unprotected headers"]
    
    subgraph "Timestamp Handling"
        CheckTSTOverride{"tst_info<br/>provided?"}
        UseTST["Use provided TstInfo"]
        ValidateTST["validate_cose_tst_info<br/>or validate_cose_tst_info_async<br/><br/>Extract timestamp from COSE<br/>Verify TSA signature<br/>Check message digest"]
        LogTSTFailure["Log timestamp failures<br/>Non-fatal per C2PA spec"]
    end
    
    subgraph "Verifier Selection"
        CheckSettings{"cert_check &&<br/>verify_trust?"}
        VTP["Verifier::VerifyTrustPolicy<br/>Full validation"]
        VPO["Verifier::VerifyCertificateProfileOnly<br/>Profile check only"]
        IGN["Verifier::IgnoreProfileAndTrustPolicy<br/>Signature only"]
    end
    
    subgraph "Signature Verification"
        VerifySignature["verifier.verify_signature<br/>or verify_signature_async"]
        ExtractCerts["cert_chain_from_sign1<br/>Extract x5chain"]
        VerifySig["Verify COSE signature<br/>data + additional_data<br/>using cert public key"]
        CheckCertProfile["check_end_entity_certificate_profile<br/>Key usage, EKU, constraints"]
        CheckTrust["Verify trust chain<br/>to trust anchors"]
        CheckRevocation["Check revocation<br/>OCSP/CRL"]
    end
    
    ReturnCertInfo["Return CertificateInfo<br/>issuer_org, date, alg<br/>validated, cert_chain<br/>revocation_status"]
    
    VerifyCose --> ParseCose
    ParseCose --> CheckTSTOverride
    CheckTSTOverride -->|"Yes"| UseTST
    CheckTSTOverride -->|"No"| ValidateTST
    ValidateTST -->|"Failure"| LogTSTFailure
    LogTSTFailure --> CheckSettings
    UseTST --> CheckSettings
    ValidateTST -->|"Success"| CheckSettings
    
    CheckSettings -->|"Both true"| VTP
    CheckSettings -->|"cert_check only"| VPO
    CheckSettings -->|"Neither"| IGN
    
    VTP --> VerifySignature
    VPO --> VerifySignature
    IGN --> VerifySignature
    
    VerifySignature --> ExtractCerts
    VerifySignature --> VerifySig
    ExtractCerts --> CheckCertProfile
    CheckCertProfile --> CheckTrust
    CheckTrust --> CheckRevocation
    VerifySig --> ReturnCertInfo
    CheckRevocation --> ReturnCertInfo
```

Sources: [sdk/src/cose_validator.rs:48-120]()

### Certificate Information Extraction

[sdk/src/cose_validator.rs:194-253]() - **`get_signing_info`** extracts certificate data from COSE:

**Extracted Information**:
- `date: Option<SystemTime>` - Signing time from signature or timestamp
- `issuer_org: Option<String>` - Organization from certificate subject
- `common_name: Option<String>` - Common name from certificate subject
- `alg: Option<SigningAlg>` - Signing algorithm used
- `cert_serial_number: Option<BigUint>` - Certificate serial number
- `cert_chain: Vec<u8>` - PEM-encoded certificate chain
- `validated: bool` - Always false (this is info extraction only)

**Helper Functions**:

| Function | Location | Purpose |
|----------|----------|---------|
| `get_sign_cert` | [sdk/src/cose_validator.rs:36-40]() | Extract signing cert (element 0 of chain) |
| `extract_subject_from_cert` | [sdk/src/cose_validator.rs:158-167]() | Get organization from subject DN |
| `extract_common_name_from_cert` | [sdk/src/cose_validator.rs:169-178]() | Get common name from subject DN |
| `extract_serial_from_cert` | [sdk/src/cose_validator.rs:181-183]() | Get certificate serial number |
| `get_signing_cert_serial_num` | [sdk/src/cose_validator.rs:186-191]() | Get serial from `CoseSign1` |
| `dump_cert_chain` | [sdk/src/cose_validator.rs:123-156]() | Convert DER certs to PEM format |

Sources: [sdk/src/cose_validator.rs:36-253]()

## Time Stamping

### RFC 3161 Integration

The SDK supports RFC 3161 time stamp tokens to prove when signatures were created.

**`TimeStampProvider` trait** methods in `Signer`:

| Method | Location | Purpose |
|--------|----------|---------|
| `time_authority_url()` | [sdk/src/signer.rs:67-69]() | Returns TSA URL if configured |
| `timestamp_request_headers()` | [sdk/src/signer.rs:75-77]() | Optional HTTP headers for TSA request |
| `timestamp_request_body(message)` | [sdk/src/signer.rs:79-81]() | Creates RFC 3161 request from message hash |
| `send_timestamp_request(message)` | [sdk/src/signer.rs:90-108]() | Sends HTTP request to TSA, returns token |

**Default Implementation** ([sdk/src/signer.rs:90-108]()):
```rust
fn send_timestamp_request(&self, message: &[u8]) -> Option<Result<Vec<u8>>> {
    if let Some(url) = self.time_authority_url() {
        if let Ok(body) = self.timestamp_request_body(message) {
            let headers = self.timestamp_request_headers();
            return Some(
                crypto::time_stamp::default_rfc3161_request(
                    &url, headers, &body, message, &SyncGenericResolver::new()
                ).map_err(|e| e.into())
            );
        }
    }
    None
}
```

Sources: [sdk/src/signer.rs:67-108]()

### Timestamp Storage Formats

[sdk/src/cose_sign.rs:70-74]() - Timestamp storage location depends on claim version:

| Claim Version | Storage Type | COSE Location |
|---------------|--------------|---------------|
| V1 (version 1) | `TimeStampStorage::V1_sigTst` | Unprotected header `sigTst` field |
| V2 (version > 1) | `TimeStampStorage::V2_sigTst2_CTT` | Countersignature timestamp |

```rust
let tss = if claim.version() > 1 {
    TimeStampStorage::V2_sigTst2_CTT
} else {
    TimeStampStorage::V1_sigTst
};
```

### Timestamp Validation

Timestamp validation occurs during COSE verification ([sdk/src/cose_validator.rs:75-99]()):

**Process**:
1. Check if timestamp override provided via `tst_info` parameter
2. If not, call `validate_cose_tst_info` (or async variant):
   - Extract timestamp token from COSE unprotected header
   - Verify timestamp signature using TSA certificate
   - Optionally check TSA certificate trust (if `verify_timestamp_trust` enabled)
   - Verify timestamp message digest matches signed data hash
   - Return `TstInfo` structure with timestamp details
3. **Timestamp failures are non-fatal** per C2PA specification
4. Validation continues with logged warnings in `StatusTracker`

Example timestamp failure handling:
```rust
None => {
    validate_cose_tst_info(
        &sign1, data, ctp, validation_log,
        settings.verify.verify_timestamp_trust
    ).ok()  // Convert error to None, continue validation
}
```

Sources: [sdk/src/cose_sign.rs:70-74](), [sdk/src/cose_validator.rs:75-99]()

## Certificate Handling

### Certificate Chain Structure

COSE signatures embed X.509 certificate chains in the `x5chain` unprotected header field:

| Position | Certificate Type | Inclusion |
|----------|------------------|-----------|
| Element 0 | End-entity (signing) certificate | Required |
| Element 1+ | Intermediate CA certificates | Required (if applicable) |
| Root CA | Trust anchor | Not included (in trust store) |

[sdk/src/cose_validator.rs:36-40]() - `get_sign_cert` extracts element 0 (signing certificate).

### Certificate Information Structure

**`CertificateInfo`** contains extracted certificate metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `issuer_org` | `Option<String>` | Organization from subject DN |
| `common_name` | `Option<String>` | Common name from subject DN |
| `date` | `Option<SystemTime>` | Signing time (from sig or timestamp) |
| `alg` | `Option<SigningAlg>` | Signing algorithm |
| `validated` | `bool` | Signature verification result |
| `cert_chain` | `Vec<u8>` | PEM-encoded certificate chain |
| `cert_serial_number` | `Option<BigUint>` | Certificate serial number |
| `revocation_status` | `Option<RevocationStatus>` | OCSP/CRL check result |

### Certificate Validation Layers

```mermaid
graph TB
    subgraph "Certificate Chain Extraction"
        CoseSign1["COSE_Sign1<br/>unprotected.x5chain"]
        CertChainFrom["cert_chain_from_sign1<br/>crypto::cose<br/><br/>Returns Vec<Vec<u8>><br/>DER-encoded certificates"]
        Element0["Element 0<br/>End-entity cert"]
        Intermediates["Elements 1+<br/>Intermediate CAs"]
    end
    
    subgraph "Certificate Parsing"
        ParseX509["X509Certificate::from_der<br/>x509_parser crate<br/><br/>Parse DER to X509Certificate"]
        ExtractSubject["extract_subject_from_cert<br/>cose_validator.rs:158-167<br/><br/>iter_organization()<br/>from subject DN"]
        ExtractCN["extract_common_name_from_cert<br/>cose_validator.rs:169-178<br/><br/>iter_common_name()<br/>from subject DN"]
        ExtractSerial["extract_serial_from_cert<br/>cose_validator.rs:181-183<br/><br/>cert.serial<br/>BigUint"]
        DumpChain["dump_cert_chain<br/>cose_validator.rs:123-156<br/><br/>Convert DER to PEM<br/>Base64 + headers"]
    end
    
    subgraph "Profile Validation"
        CheckProfile["check_end_entity_certificate_profile<br/>crypto::cose"]
        CheckKU["Validate Key Usage<br/>digitalSignature required"]
        CheckEKU["Validate Extended Key Usage<br/>Document signing OID<br/>or custom EKUs from config"]
        CheckBC["Validate Basic Constraints<br/>CA=false for end-entity"]
        CheckPolicies["Validate Certificate Policies"]
    end
    
    subgraph "Trust Chain Validation"
        CTP["CertificateTrustPolicy<br/>Trust anchors + allowed EKUs"]
        BuildPath["Build certification path<br/>End-entity -> Intermediates -> Root"]
        VerifyChain["Verify signature chain<br/>Each cert signed by next"]
        CheckValidity["Check validity periods<br/>notBefore/notAfter<br/>or timestamp if present"]
    end
    
    subgraph "Revocation Checking"
        CheckOCSPStapled["Check stapled OCSP<br/>rVals/ocspVals in COSE"]
        QueryOCSP["Query OCSP responder<br/>from cert AIA extension"]
        CheckCRL["Check CRL<br/>from cert CDP extension<br/>(fallback)"]
        RevStatus["RevocationStatus<br/>Good/Revoked/Unknown"]
    end
    
    CoseSign1 --> CertChainFrom
    CertChainFrom --> Element0
    CertChainFrom --> Intermediates
    
    Element0 --> ParseX509
    ParseX509 --> ExtractSubject
    ParseX509 --> ExtractCN
    ParseX509 --> ExtractSerial
    CertChainFrom --> DumpChain
    
    Element0 --> CheckProfile
    CheckProfile --> CheckKU
    CheckProfile --> CheckEKU
    CheckProfile --> CheckBC
    CheckProfile --> CheckPolicies
    
    CheckProfile --> CTP
    CTP --> BuildPath
    CertChainFrom --> BuildPath
    BuildPath --> VerifyChain
    VerifyChain --> CheckValidity
    
    CheckValidity --> CheckOCSPStapled
    CheckOCSPStapled -->|"Not found"| QueryOCSP
    QueryOCSP -->|"Failure"| CheckCRL
    CheckOCSPStapled -->|"Found"| RevStatus
    QueryOCSP -->|"Success"| RevStatus
    CheckCRL --> RevStatus
```

Sources: [sdk/src/cose_validator.rs:36-253](), [sdk/src/cose_sign.rs:157-178]()

### Profile Validation

Certificate profile validation ([sdk/src/cose_sign.rs:172-177]()) checks C2PA/CAWG requirements:

**Required Extensions**:
- **Key Usage**: `digitalSignature` bit must be set
- **Extended Key Usage**: Must include document signing OID or custom EKUs from trust config
- **Basic Constraints**: `CA` must be `false` for end-entity certificates

**Trust Configuration Integration**:
```rust
if let Some(trust_config) = &settings.trust.trust_config {
    let trust_config = trust_config.to_owned().replace("\\n", "\n").into_bytes();
    passthrough_cap.add_valid_ekus(&trust_config);
}
```

Allows custom EKU OIDs to be specified via `settings.trust.trust_config` (PEM-encoded).

### OCSP Stapling

[sdk/src/cose_validator.rs:301-406]() demonstrates OCSP response stapling:

**Benefits**:
- Reduces load on Certificate Authority OCSP responders
- Provides revocation status without real-time network calls
- Recommended by C2PA specification

**Implementation**:
1. Signer pre-fetches OCSP response for signing certificate
2. Returns response via `Signer::ocsp_val()` method
3. COSE signing embeds response in unprotected header:
   ```
   rVals: {
       ocspVals: [<DER-encoded OCSP response>]
   }
   ```
4. Validator extracts and verifies stapled response

**Test Example** ([sdk/src/cose_validator.rs:326-356]()):
```rust
struct OcspSigner {
    pub raw_signer: Box<dyn RawSigner>,
    pub ocsp_rsp: Vec<u8>,
}

impl Signer for OcspSigner {
    fn ocsp_val(&self) -> Option<Vec<u8>> {
        Some(self.ocsp_rsp.clone())
    }
    // ... other methods
}
```

Sources: [sdk/src/cose_sign.rs:157-178](), [sdk/src/cose_validator.rs:301-406]()

## Configuration

### Verification Settings

Cryptographic behavior controlled via `Settings` structure:

| Setting | Type | Purpose |
|---------|------|---------|
| `settings.verify.verify_trust` | `bool` | Enable trust anchor validation |
| `settings.verify.verify_timestamp_trust` | `bool` | Enable timestamp certificate trust validation |

### Trust Configuration

| Setting | Type | Purpose |
|---------|------|---------|
| `settings.trust.trust_config` | `Option<String>` | PEM-encoded trust anchors and custom EKUs |

Trust configuration format supports:
- Root CA certificates in PEM format
- Custom Extended Key Usage (EKU) OIDs
- JSON-encoded strings with escaped newlines (`\n`)

[sdk/src/cose_sign.rs:165-170]() shows processing:
```rust
let trust_config = trust_config.to_owned().replace("\\n", "\n").into_bytes();
passthrough_cap.add_valid_ekus(&trust_config);
```

Sources: [sdk/src/cose_sign.rs:157-178](), [sdk/src/cose_validator.rs:60-68]()

## Testing Utilities

### Test Signer Creation

[sdk/src/utils/test_signer.rs:28-34]() - **`test_signer`** creates test signers:

```rust
pub(crate) fn test_signer(alg: SigningAlg) -> BoxedSigner
```

Uses test fixtures from `sdk/tests/fixtures/certs/`:

| Algorithm | Certificate | Private Key |
|-----------|-------------|-------------|
| `Ps256` | `ps256.pub` | `ps256.pem` |
| `Ps384` | `ps384.pub` | `ps384.pem` |
| `Ps512` | `ps512.pub` | `ps512.pem` |
| `Es256` | `es256.pub` | `es256.pem` |
| `Es384` | `es384.pub` | `es384.pem` |
| `Es512` | `es512.pub` | `es512.pem` |
| `Ed25519` | `ed25519.pub` | `ed25519.pem` |

[sdk/src/utils/test_signer.rs:70-109]() - `cert_chain_and_private_key_for_alg` selects fixtures.

### Test Examples

Key test cases demonstrating cryptographic operations:

| Test | Location | Purpose |
|------|----------|---------|
| `test_sign_claim` | [sdk/src/cose_sign.rs:302-323]() | Basic sign and verify flow |
| `test_sign_claim_async` | [sdk/src/cose_sign.rs:325-350]() | Async signing |
| `test_bogus_signer` | [sdk/src/cose_sign.rs:385-401]() | Verify invalid signatures rejected |
| `test_no_timestamp` | [sdk/src/cose_validator.rs:271-299]() | Signature without timestamp |
| `test_stapled_ocsp` | [sdk/src/cose_validator.rs:301-371]() | OCSP response stapling |

Sources: [sdk/src/utils/test_signer.rs:28-109](), [sdk/src/cose_sign.rs:285-402](), [sdk/src/cose_validator.rs:258-407]()

## Key Code Entities Reference

### Primary Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `sign_claim` | [sdk/src/cose_sign.rs:54-110]() | Generate COSE signature for claim |
| `sign_claim_async` | [sdk/src/cose_sign.rs:54-110]() | Async variant of `sign_claim` |
| `cose_sign` | [sdk/src/cose_sign.rs:114-155]() | Internal COSE signing implementation |
| `verify_cose` | [sdk/src/cose_validator.rs:48-120]() | Validate COSE signature |
| `verify_cose_async` | [sdk/src/cose_validator.rs:48-120]() | Async variant of `verify_cose` |
| `get_signing_info` | [sdk/src/cose_validator.rs:194-253]() | Extract certificate info from COSE |
| `signing_cert_valid` | [sdk/src/cose_sign.rs:157-178]() | Validate signing certificate profile |

### Traits

| Trait | Location | Purpose |
|-------|----------|---------|
| `Signer` | [sdk/src/signer.rs:48-145]() | Synchronous signing interface |
| `AsyncSigner` | [sdk/src/signer.rs:173-277]() | Asynchronous signing interface |
| `RawSigner` | `sdk/src/crypto/raw_signature.rs` | Lower-level sync signing |
| `AsyncRawSigner` | `sdk/src/crypto/raw_signature.rs` | Lower-level async signing |
| `TimeStampProvider` | `sdk/src/crypto/time_stamp.rs` | RFC 3161 timestamp integration |

### Structures

| Structure | Location | Purpose |
|-----------|----------|---------|
| `CallbackSigner` | [sdk/src/callback_signer.rs:33-51]() | Callback-based signer |
| `RawSignerWrapper` | [sdk/src/signer.rs:435-481]() | Wraps `RawSigner` as `Signer` |
| `SigningAlg` | `sdk/src/crypto/raw_signature.rs` | Signing algorithm enum |
| `CertificateInfo` | `sdk/src/crypto/cose.rs` | Certificate metadata |
| `CertificateTrustPolicy` | `sdk/src/crypto/cose.rs` | Trust validation config |

### Helper Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `get_sign_cert` | [sdk/src/cose_validator.rs:36-40]() | Extract signing certificate |
| `extract_subject_from_cert` | [sdk/src/cose_validator.rs:158-167]() | Get organization from cert |
| `extract_common_name_from_cert` | [sdk/src/cose_validator.rs:169-178]() | Get common name from cert |
| `extract_serial_from_cert` | [sdk/src/cose_validator.rs:181-183]() | Get serial number from cert |
| `dump_cert_chain` | [sdk/src/cose_validator.rs:123-156]() | Convert DER to PEM format |
| `test_signer` | [sdk/src/utils/test_signer.rs:28-34]() | Create test signer |

Sources: [sdk/src/cose_sign.rs](), [sdk/src/cose_validator.rs](), [sdk/src/signer.rs](), [sdk/src/callback_signer.rs]()

## Error Handling

Cryptographic operations return `Result<T>` with these error types:

| Error | Condition |
|-------|-----------|
| `Error::CoseSignature` | Signature validation failed |
| `Error::CoseInvalidCert` | Invalid certificate format |
| `Error::CoseNoCerts` | No certificates provided |
| `Error::InvalidSigningKey` | Invalid private key format |
| `Error::ClaimDecoding` | Invalid claim structure |
| `Error::TimeStamp` | Timestamp operation failed |

**Non-Fatal Errors**: Timestamp validation failures are logged to `StatusTracker` but do not fail overall validation per C2PA specification ([sdk/src/cose_validator.rs:72-99]()).

Sources: [sdk/src/error.rs](), [sdk/src/cose_validator.rs:72-99]()

---

# Page: Configuration and Trust

# Configuration and Trust

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/src/assertions/bmff_hash.rs](sdk/src/assertions/bmff_hash.rs)
- [sdk/src/assertions/box_hash.rs](sdk/src/assertions/box_hash.rs)
- [sdk/src/builder.rs](sdk/src/builder.rs)
- [sdk/src/claim.rs](sdk/src/claim.rs)
- [sdk/src/ingredient.rs](sdk/src/ingredient.rs)
- [sdk/src/lib.rs](sdk/src/lib.rs)
- [sdk/src/manifest.rs](sdk/src/manifest.rs)
- [sdk/src/manifest_store_report.rs](sdk/src/manifest_store_report.rs)
- [sdk/src/reader.rs](sdk/src/reader.rs)
- [sdk/src/resource_store.rs](sdk/src/resource_store.rs)
- [sdk/src/settings/mod.rs](sdk/src/settings/mod.rs)
- [sdk/src/store.rs](sdk/src/store.rs)
- [sdk/src/utils/hash_utils.rs](sdk/src/utils/hash_utils.rs)
- [sdk/src/utils/test.rs](sdk/src/utils/test.rs)
- [sdk/src/validation_status.rs](sdk/src/validation_status.rs)
- [sdk/tests/test_builder.rs](sdk/tests/test_builder.rs)

</details>



This document describes the configuration system and trust management in the c2pa-rs SDK. It covers how to configure trust anchors, certificate validation policies, and other settings that control signing and verification behavior.

For cryptographic signing and signature validation implementation details, see [Cryptography](#2.7). For specific validation result codes and statuses, see the `validation_results` and `validation_status` modules.

## Overview

The c2pa-rs SDK uses a three-tier configuration architecture:

1. **Settings** - Structured configuration data for trust, verification, and builder options
2. **Context** - Thread-safe container that holds Settings and provides them to SDK components
3. **CertificateTrustPolicy** - Runtime enforcement of trust decisions during cryptographic operations

Configuration can be loaded from TOML, JSON, or constructed programmatically. The `Context` system allows sharing configuration across multiple `Builder` and `Reader` instances, including across threads via `Arc<Context>`.

Sources: [sdk/src/settings/mod.rs:1-600](), [sdk/src/context.rs:1-200](), [sdk/src/store.rs:155-177]()

## Settings Structure

### Settings Hierarchy

The `Settings` struct is the root configuration object, containing specialized sub-configurations:

```mermaid
graph TD
    Settings["Settings"]
    Settings --> Trust["trust: Trust"]
    Settings --> Verify["verify: Verify"]
    Settings --> Core["core: Core"]
    Settings --> Builder["builder: BuilderSettings"]
    Settings --> Signer["signer: SignerSettings"]
    
    Trust --> TA["trust_anchors: Option<String>"]
    Trust --> UA["user_anchors: Option<String>"]
    Trust --> TC["trust_config: Option<String>"]
    Trust --> AL["allowed_list: Option<String>"]
    Trust --> VT["verify_trust_list: bool"]
    
    Verify --> VAS["verify_after_sign: bool"]
    Verify --> VAR["verify_after_reading: bool"]
    Verify --> VT2["verify_trust: bool"]
    Verify --> VTS["verify_timestamp_trust: bool"]
    
    Core --> MTC["merkle_tree_chunk_size_in_kb"]
    Core --> MTP["merkle_tree_max_proofs"]
    Core --> BST["backing_store_memory_threshold_in_mb"]
    Core --> DIA["decode_identity_assertions"]
    
    Builder --> Intent["intent: Option<BuilderIntent>"]
    Builder --> CertFetch["certificate_status_fetch"]
    Builder --> TSFetch["timestamp_fetch"]
```

Sources: [sdk/src/settings/mod.rs:385-450](), [sdk/src/settings/mod.rs:56-79](), [sdk/src/settings/mod.rs:195-233](), [sdk/src/settings/mod.rs:285-332]()

### Trust Configuration Fields

| Field | Type | Purpose |
|-------|------|---------|
| `trust_anchors` | `Option<String>` | Official C2PA trust anchor certificates as PEM bundle |
| `user_anchors` | `Option<String>` | Additional user-provided trust anchors as PEM bundle |
| `trust_config` | `Option<String>` | Allowed Extended Key Usage (EKU) OIDs |
| `allowed_list` | `Option<String>` | Explicitly allowed certificates as PEM bundle |
| `verify_trust_list` | `bool` | Whether to verify certificates against trust lists (default: true) |

Sources: [sdk/src/settings/mod.rs:56-79]()

### Configuration Loading

```mermaid
graph LR
    TOML["TOML String"]
    JSON["JSON String"]
    Struct["Settings Struct"]
    
    TOML -->|"Settings::new().with_toml()"| Config["Config Builder"]
    JSON -->|"Settings::new().with_json()"| Config
    Struct -->|"Settings::new()"| Config
    
    Config -->|TryFrom| Settings["Settings"]
    Settings -->|validate| Valid["Validated Settings"]
    
    Valid --> Context["Context::new().with_settings()"]
    Context --> Arc["Arc<Context>"]
    
    Arc --> Builder["Builder::from_shared_context()"]
    Arc --> Reader["Reader::from_shared_context()"]
```

Sources: [sdk/src/settings/mod.rs:385-530](), [sdk/src/context.rs:1-200]()

## Context System

### Context Structure and Usage

The `Context` wraps `Settings` in a thread-safe `Arc` and provides them to SDK components. It enables sharing configuration across multiple operations.

```mermaid
graph TD
    subgraph "Context Creation"
        SettingsLoad["Settings::new().with_toml(toml_str)?"]
        ContextCreate["Context::new().with_settings(settings)?"]
        SettingsLoad --> ContextCreate
        ContextCreate --> ContextInstance["Context"]
    end
    
    subgraph "Single Use Pattern"
        ContextInstance --> B1["Builder::from_context(context)"]
        ContextInstance --> R1["Reader::from_context(context)"]
    end
    
    subgraph "Shared Use Pattern"
        ContextInstance --> ArcWrap["context.into_shared()"]
        ArcWrap --> ArcContext["Arc<Context>"]
        ArcContext --> B2["Builder::from_shared_context(&arc)"]
        ArcContext --> R2["Reader::from_shared_context(&arc)"]
        ArcContext --> B3["Builder::from_shared_context(&arc)"]
    end
```

Sources: [sdk/src/context.rs:1-200](), [sdk/src/builder.rs:469-526](), [sdk/src/reader.rs:123-187]()

### Context in Store Operations

When a `Store` is created, it extracts trust configuration from the `Context`:

```mermaid
graph LR
    Context["Context"] --> Settings["context.settings()"]
    Settings --> Trust["settings.trust"]
    
    Store["Store::from_context(&context)"]
    Trust --> TA["trust.trust_anchors"]
    Trust --> UA["trust.user_anchors"]
    Trust --> TC["trust.trust_config"]
    Trust --> AL["trust.allowed_list"]
    
    TA -->|"store.add_trust()"| CTP["CertificateTrustPolicy"]
    UA -->|"store.add_user_trust_anchors()"| CTP
    TC -->|"store.add_trust_config()"| CTP
    AL -->|"store.add_trust_allowed_list()"| CTP
    
    Store --> CTP
```

Sources: [sdk/src/store.rs:155-177](), [sdk/src/store.rs:204-222]()

## Trust Validation Flow

### Certificate Trust Policy

The `CertificateTrustPolicy` is the runtime component that enforces trust decisions during COSE signature validation.

```mermaid
graph TD
    subgraph "Trust Policy Creation"
        Store["Store"] --> CTP["CertificateTrustPolicy"]
        TrustAnchors["Trust Anchors PEM"] -->|"add_trust_anchors()"| CTP
        UserAnchors["User Anchors PEM"] -->|"add_user_trust_anchors()"| CTP
        TrustConfig["EKU Config"] -->|"add_valid_ekus()"| CTP
        AllowedList["Allowed List"] -->|"add_end_entity_credentials()"| CTP
    end
    
    subgraph "Signature Validation"
        CoseSign["COSE Sign1"] --> Parse["parse_cose_sign1()"]
        Parse --> Cert["Extract Certificate Chain"]
        Cert --> Validate["verify_cose()"]
        CTP --> Validate
        Validate --> CheckTrust["Check Against Trust Anchors"]
        CheckTrust --> CheckEKU["Check EKU Requirements"]
        CheckEKU --> CheckAllowed["Check Allowed List"]
        CheckAllowed --> Result["Validation Result"]
    end
    
    Store -.->|provides| Validate
```

Sources: [sdk/src/store.rs:204-222](), [sdk/src/cose_validator.rs:1-500]()

### Trust Verification During Reading

When reading manifests, trust is validated at multiple levels:

```mermaid
graph TD
    Reader["Reader::from_stream()"] --> LoadStore["Store::from_stream()"]
    LoadStore --> ParseManifest["Parse Manifest JUMBF"]
    ParseManifest --> ExtractSig["Extract Signature Box"]
    
    ExtractSig --> VerifyCose["verify_cose()"]
    Settings["Settings.verify"] --> VerifyFlags{{"Check verify_trust"}}
    
    VerifyFlags -->|true| UseCTP["Use CertificateTrustPolicy"]
    VerifyFlags -->|false| SkipTrust["Skip Trust Verification"]
    
    UseCTP --> ValidateCert["Validate Certificate Chain"]
    ValidateCert --> CheckAnchors["Check Against Trust Anchors"]
    CheckAnchors --> CheckEKU["Verify EKU Requirements"]
    CheckEKU --> OCSPCheck{{"Settings.verify_ocsp"}}
    
    OCSPCheck -->|true| FetchOCSP["Fetch OCSP Response"]
    OCSPCheck -->|false| SkipOCSP["Skip OCSP"]
    
    FetchOCSP --> ValidationStatus["ValidationStatus"]
    SkipOCSP --> ValidationStatus
    SkipTrust --> ValidationStatus
```

Sources: [sdk/src/reader.rs:196-240](), [sdk/src/store.rs:1500-2000](), [sdk/src/cose_validator.rs:1-500]()

## Configuration Options

### Verification Settings

The `Verify` struct controls validation behavior:

| Setting | Type | Default | Purpose |
|---------|------|---------|---------|
| `verify_after_sign` | `bool` | `false` | Validate signature immediately after signing |
| `verify_after_reading` | `bool` | `true` | Validate signature when reading manifests |
| `verify_trust` | `bool` | `true` | Enforce certificate trust validation |
| `verify_timestamp_trust` | `bool` | `true` | Validate timestamp authority certificates |
| `verify_ocsp` | `bool` | `false` | Fetch and check OCSP revocation status |
| `verify_remote_manifests` | `bool` | `false` | Follow and validate remote manifest URLs |
| `verify_after_trust_update` | `bool` | `false` | Re-validate after trust anchors change |

Sources: [sdk/src/settings/mod.rs:285-332]()

### Builder Settings

The `BuilderSettings` control manifest creation behavior:

| Setting | Type | Purpose |
|---------|------|---------|
| `intent` | `Option<BuilderIntent>` | Default intent (Create/Edit/Update) |
| `certificate_status_fetch` | `Option<OcspFetchScope>` | When to fetch OCSP responses (All/Active/None) |
| `certificate_status_should_override` | `Option<bool>` | Whether to override existing OCSP responses |
| `timestamp_fetch` | `Option<TimeStampFetchScope>` | When to fetch timestamps (All/Active/None) |
| `timestamp_should_override` | `Option<bool>` | Whether to override existing timestamps |

Sources: [sdk/src/settings/builder.rs:1-300]()

### Core Settings

The `Core` struct controls fundamental SDK behavior:

| Setting | Type | Default | Purpose |
|---------|------|---------|---------|
| `merkle_tree_chunk_size_in_kb` | `Option<usize>` | None | Fixed chunk size for BmffHash Merkle trees |
| `merkle_tree_max_proofs` | `usize` | 5 | Maximum Merkle proofs when validating |
| `backing_store_memory_threshold_in_mb` | `usize` | 512 | Memory threshold before using temp files |
| `decode_identity_assertions` | `bool` | `true` | Whether to decode CAWG identity assertions |
| `allowed_http_hosts` | `Option<Vec<String>>` | None | Host patterns for allowed network requests |

Sources: [sdk/src/settings/mod.rs:195-264]()

## Practical Configuration Examples

### Loading Trust Anchors

```mermaid
graph TD
    subgraph "TOML Configuration"
        TOML["[trust]<br/>trust_anchors = '''<br/>-----BEGIN CERTIFICATE-----<br/>...<br/>-----END CERTIFICATE-----<br/>'''"]
    end
    
    subgraph "Programmatic Configuration"
        PEM["let pem = std::fs::read_to_string(path)?;"]
        Settings["let settings = Settings::new()"]
        WithValue["settings.with_value('trust.trust_anchors', pem)?"]
    end
    
    subgraph "Application"
        TOML --> Context1["Context::new().with_settings(settings)?"]
        WithValue --> Context2["Context::new().with_settings(settings)?"]
        
        Context1 --> Builder["Builder::from_context(context)"]
        Context2 --> Reader["Reader::from_context(context)"]
    end
```

Sources: [sdk/src/settings/mod.rs:385-530](), [sdk/tests/test_builder.rs:28-68]()

### OCSP Fetching Configuration

During signing, the `Builder` can automatically fetch OCSP responses:

```mermaid
graph LR
    Settings["Settings"] --> BuilderSettings["settings.builder"]
    BuilderSettings --> Fetch["certificate_status_fetch"]
    
    Fetch -->|OcspFetchScope::All| FetchAll["Fetch for all manifests"]
    Fetch -->|OcspFetchScope::Active| FetchActive["Fetch for active manifest only"]
    Fetch -->|None| NoFetch["No automatic fetching"]
    
    FetchAll --> Store["Store::get_manifest_labels_for_ocsp()"]
    FetchActive --> Store
    
    Store --> Labels["Vec<String> of manifest labels"]
    Labels --> Iterate["For each label"]
    Iterate --> GetClaim["store.get_claim(label)"]
    GetClaim --> ExtractCert["Extract certificate from signature"]
    ExtractCert --> FetchOCSP["fetch_and_check_ocsp_response()"]
    FetchOCSP --> AddAssertion["Add CertificateStatus assertion"]
```

Sources: [sdk/src/store.rs:632-664](), [sdk/src/settings/builder.rs:1-150]()

### Trust Validation Override

For development or testing, trust validation can be disabled:

| Configuration | Effect |
|---------------|--------|
| `verify.verify_trust = false` | Skips certificate trust anchor validation |
| `trust.verify_trust_list = false` | Disables trust list verification (CAWG only) |
| `verify.verify_timestamp_trust = false` | Skips timestamp authority validation |

⚠️ **Warning**: Disabling trust verification is NOT C2PA-compliant and should only be used for development or testing.

Sources: [sdk/src/settings/mod.rs:56-79](), [sdk/src/settings/mod.rs:285-332]()

## Thread-Local Settings (Legacy)

The SDK maintains thread-local settings for backward compatibility:

```mermaid
graph TD
    ThreadLocal["thread_local! SETTINGS"]
    
    SetGlobal["Settings::set_global(settings)"] --> ThreadLocal
    GetGlobal["Settings::get_global()"] --> ThreadLocal
    
    Builder["Builder::new()"] --> GetGlobal
    Reader["Reader::from_file()"] --> GetGlobal
    
    Note["⚠️ Deprecated<br/>Use Context instead"]
```

**Deprecation Notice**: Direct use of `Settings::set_global()` and `Settings::get_global()` is deprecated. Use `Context` instead for explicit configuration management.

Sources: [sdk/src/settings/mod.rs:37-40](), [sdk/src/builder.rs:454-467](), [sdk/src/reader.rs:228-240]()

## Settings Validation

Settings are validated when loaded to ensure they are well-formed:

```mermaid
graph TD
    Load["Settings::from_toml()"] --> Parse["Parse TOML/JSON"]
    Parse --> Deserialize["Deserialize to Settings"]
    Deserialize --> Validate["settings.validate()"]
    
    Validate --> ValidateTrust["Trust::validate()"]
    ValidateTrust --> CheckPEM["Verify PEM format"]
    CheckPEM --> CheckBase64["Verify base64 hashes"]
    
    Validate --> ValidateBuilder["BuilderSettings::validate()"]
    ValidateBuilder --> CheckIntent["Check intent compatibility"]
    
    Validate --> ValidateSigner["SignerSettings::validate()"]
    ValidateSigner --> CheckCerts["Verify certificate files exist"]
    
    CheckPEM -->|Error| Fail["Err(Error::CoseInvalidCert)"]
    CheckIntent -->|Error| Fail2["Err(Error::BadParam)"]
    CheckCerts -->|Error| Fail3["Err(Error::NotFound)"]
    
    CheckBase64 --> Success["Ok(Settings)"]
```

Sources: [sdk/src/settings/mod.rs:42-48](), [sdk/src/settings/mod.rs:176-192]()

## Configuration Source Precedence

When multiple configuration sources are used, they merge with specific precedence:

1. **Programmatic** - `Settings::new().with_value()` (highest priority)
2. **JSON** - `Settings::new().with_json()`
3. **TOML** - `Settings::new().with_toml()`
4. **Defaults** - `Settings::default()` (lowest priority)

Chained calls merge together, with later calls overriding earlier ones:

```rust
let settings = Settings::new()
    .with_toml(base_config)?    // Base configuration
    .with_json(overrides)?      // Override some values
    .with_value("verify.verify_trust", false)?;  // Override specific value
```

Sources: [sdk/src/settings/mod.rs:385-530]()

---

# Page: Hashing and Integrity

# Hashing and Integrity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/src/assertions/bmff_hash.rs](sdk/src/assertions/bmff_hash.rs)
- [sdk/src/assertions/box_hash.rs](sdk/src/assertions/box_hash.rs)
- [sdk/src/settings/mod.rs](sdk/src/settings/mod.rs)
- [sdk/src/utils/hash_utils.rs](sdk/src/utils/hash_utils.rs)
- [sdk/src/utils/test.rs](sdk/src/utils/test.rs)

</details>



The hashing and integrity system in c2pa-rs ensures that digital assets can be cryptographically verified to detect any modifications. This system provides multiple hashing strategies optimized for different file formats and use cases, including structural hashing for format-aware verification and Merkle tree proofs for large or fragmented media files.

For information about cryptographic signing and COSE validation, see [Cryptography](#2.7). For general asset handling, see [Asset Handlers](#2.6).

## Hash Algorithms

The SDK supports three SHA-2 hash algorithms implemented through the `Hasher` enum.

**Supported Algorithms**

| Algorithm | Output Size | Primary Use Case |
|-----------|-------------|------------------|
| `sha256` | 32 bytes | Default for most operations |
| `sha384` | 48 bytes | Enhanced security |
| `sha512` | 64 bytes | Maximum security |

The `Hasher` enum provides a unified interface for all three algorithms:

```mermaid
graph TD
    Hasher["Hasher enum"]
    SHA256["SHA256(Sha256)"]
    SHA384["SHA384(Sha384)"]
    SHA512["SHA512(Sha512)"]
    
    Hasher --> SHA256
    Hasher --> SHA384
    Hasher --> SHA512
    
    Methods["Common Methods"]
    Update["update(&mut self, data)"]
    Finalize["finalize(hasher) -> Vec<u8>"]
    FinalizeReset["finalize_reset(&mut self) -> Vec<u8>"]
    New["new(alg: &str) -> Result<Hasher>"]
    
    Hasher --> Methods
    Methods --> Update
    Methods --> Finalize
    Methods --> FinalizeReset
    Methods --> New
```

**Sources:** [sdk/src/utils/hash_utils.rs:89-144]()

The hash algorithm selection is configured through the `Settings` system and stored in assertion structures like `BoxHash` and `BmffHash`:

```mermaid
graph LR
    SettingsCore["Settings::core"]
    Assertions["Hash Assertions"]
    BoxHash["BoxHash::alg"]
    BmffHash["BmffHash::alg"]
    
    SettingsCore -.->|"influences"| Assertions
    Assertions --> BoxHash
    Assertions --> BmffHash
    
    BoxHash --> HasherNew["Hasher::new(alg)"]
    BmffHash --> HasherNew
```

**Sources:** [sdk/src/assertions/box_hash.rs:42-86](), [sdk/src/assertions/bmff_hash.rs:336-367]()

## HashRange and Exclusion-Based Hashing

The `HashRange` struct defines byte ranges within an asset to include or exclude from hash calculations. This is essential for C2PA because manifest data is embedded within the asset itself and must be excluded to avoid circular dependencies.

**HashRange Structure**

```mermaid
graph TD
    HR["HashRange"]
    Start["start: u64<br/>Starting byte offset"]
    Length["length: u64<br/>Number of bytes"]
    BmffOffset["bmff_offset: Option<u64><br/>For BMFF v2 offset hashing"]
    
    HR --> Start
    HR --> Length
    HR --> BmffOffset
```

**Sources:** [sdk/src/utils/hash_utils.rs:31-79]()

### Hash Computation Process

The `hash_stream_by_alg` function handles complex hashing scenarios including exclusions, inclusions, and BMFF v2 offset hashing:

```mermaid
flowchart TD
    Start["hash_stream_by_alg(alg, data, hash_range, is_exclusion)"]
    CheckRanges{"hash_range present?"}
    FullHash["Hash entire stream"]
    BuildRanges["Build inclusion ranges"]
    
    Start --> CheckRanges
    CheckRanges -->|No| FullHash
    CheckRanges -->|Yes| BuildRanges
    
    IsExclusion{"is_exclusion?"}
    BuildRanges --> IsExclusion
    
    InvertRanges["Invert ranges<br/>Use RangeSet to calculate<br/>non-excluded regions"]
    UseDirectly["Use ranges directly<br/>as inclusion set"]
    
    IsExclusion -->|Yes| InvertRanges
    IsExclusion -->|No| UseDirectly
    
    SplitBmff{"BMFF v2 offsets?"}
    InvertRanges --> SplitBmff
    UseDirectly --> SplitBmff
    
    SplitRanges["Split ranges at offset markers<br/>Insert offset value ranges"]
    Continue["Continue with ranges"]
    
    SplitBmff -->|Yes| SplitRanges
    SplitBmff -->|No| Continue
    
    SplitRanges --> HashLoop
    Continue --> HashLoop
    FullHash --> HashLoop
    
    HashLoop["For each range:<br/>- Seek to start<br/>- Read in chunks<br/>- Update hasher<br/>- Handle offset markers"]
    
    FinalizeHash["Hasher::finalize()"]
    Return["Return hash Vec<u8>"]
    
    HashLoop --> FinalizeHash
    FinalizeHash --> Return
```

**Sources:** [sdk/src/utils/hash_utils.rs:180-461]()

### Exclusion Hash Example

When hashing a JPEG with an embedded C2PA manifest in APP11 segments:

```mermaid
sequenceDiagram
    participant Client
    participant hash_stream_by_alg
    participant RangeSet
    participant Hasher
    
    Client->>hash_stream_by_alg: alg="sha256"<br/>exclusions=[APP11 segment range]<br/>is_exclusion=true
    
    hash_stream_by_alg->>RangeSet: Create RangeSet(0..file_end)
    hash_stream_by_alg->>RangeSet: remove_range(APP11_range)
    RangeSet-->>hash_stream_by_alg: Remaining ranges
    
    loop For each inclusion range
        hash_stream_by_alg->>hash_stream_by_alg: Seek to range start
        hash_stream_by_alg->>hash_stream_by_alg: Read chunk (up to 256MB)
        hash_stream_by_alg->>Hasher: update(chunk)
    end
    
    hash_stream_by_alg->>Hasher: finalize()
    Hasher-->>hash_stream_by_alg: hash bytes
    hash_stream_by_alg-->>Client: hash Vec<u8>
```

**Sources:** [sdk/src/utils/hash_utils.rs:265-344]()

## Structural Hashing with BoxHash

The `BoxHash` assertion provides format-aware hashing by dividing assets into logical "boxes" (format-specific structures like JPEG segments, PNG chunks, or BMFF boxes). This allows verification that respects the asset's internal structure.

### BoxHash Data Model

```mermaid
classDiagram
    class BoxHash {
        +Vec~BoxMap~ boxes
        +verify_stream_hash()
        +generate_box_hash_from_stream()
    }
    
    class BoxMap {
        +Vec~String~ names
        +Option~String~ alg
        +ByteBuf hash
        +Option~bool~ excluded
        +ByteBuf pad
        +u64 range_start
        +u64 range_len
    }
    
    class AssetBoxHash~trait~ {
        +get_box_map() Vec~BoxMap~
    }
    
    BoxHash "1" --> "*" BoxMap
    AssetBoxHash ..> BoxMap : provides
    BoxHash ..> AssetBoxHash : uses
```

**Sources:** [sdk/src/assertions/box_hash.rs:42-86](), [sdk/src/assertions/box_hash.rs:82-352]()

### BoxHash Generation Process

```mermaid
flowchart TD
    Start["generate_box_hash_from_stream(reader, alg, bhp, minimal_form)"]
    GetBoxMap["bhp.get_box_map(reader)<br/>Get format-specific box list"]
    
    Start --> GetBoxMap
    
    Minimal{"minimal_form?"}
    GetBoxMap --> Minimal
    
    CollapseBoxes["Collapse boxes into 3 groups:<br/>- before_c2pa<br/>- c2pa_box<br/>- after_c2pa"]
    IterateBoxes["Iterate all boxes individually"]
    
    Minimal -->|Yes| CollapseBoxes
    Minimal -->|No| IterateBoxes
    
    SkipC2PA["Skip C2PA box<br/>(not hashed)"]
    
    CollapseBoxes --> HashGroups["Hash each group"]
    IterateBoxes --> CheckBox{"Box is C2PA?"}
    
    CheckBox -->|Yes| SkipC2PA
    CheckBox -->|No| HashBox["hash_stream_by_alg<br/>with inclusion range"]
    
    HashGroups --> StoreHash["Store hash in BoxMap"]
    HashBox --> StoreHash
    SkipC2PA --> Continue["Continue to next box"]
    StoreHash --> Continue
```

**Sources:** [sdk/src/assertions/box_hash.rs:214-351]()

### BoxHash Verification

During verification, `BoxHash` matches its stored box structure against the actual asset:

```mermaid
sequenceDiagram
    participant Client
    participant BoxHash
    participant AssetBoxHash
    participant hash_stream
    
    Client->>BoxHash: verify_stream_hash(reader, alg, bhp)
    
    BoxHash->>AssetBoxHash: get_box_map(reader)
    AssetBoxHash-->>BoxHash: source_bms Vec<BoxMap>
    
    loop For each stored BoxMap
        BoxHash->>BoxHash: Build inclusion from names
        BoxHash->>BoxHash: Match against source_bms
        
        alt Box is C2PA or excluded
            BoxHash->>BoxHash: Skip hashing
        else Normal box
            BoxHash->>hash_stream: verify_stream_by_alg(alg, hash, reader, inclusions)
            hash_stream-->>BoxHash: boolean result
            
            alt Hash mismatch
                BoxHash-->>Client: Error::HashMismatch
            end
        end
    end
    
    BoxHash-->>Client: Ok(())
```

**Sources:** [sdk/src/assertions/box_hash.rs:112-212]()

## BMFF Hashing and Merkle Trees

`BmffHash` provides specialized hashing for BMFF-based formats (MP4, MOV, HEIC, AVIF) with support for Merkle tree proofs for fragmented or large media files.

### BmffHash Architecture

```mermaid
graph TD
    BmffHash["BmffHash"]
    
    Exclusions["exclusions: Vec&lt;ExclusionsMap&gt;<br/>Boxes to exclude from hash"]
    Alg["alg: Option&lt;String&gt;<br/>Hash algorithm"]
    Hash["hash: Option&lt;ByteBuf&gt;<br/>Flat file hash"]
    Merkle["merkle: Option&lt;Vec&lt;MerkleMap&gt;&gt;<br/>Merkle tree proofs"]
    Name["name: Option&lt;String&gt;"]
    
    BmffHash --> Exclusions
    BmffHash --> Alg
    BmffHash --> Hash
    BmffHash --> Merkle
    BmffHash --> Name
    
    ExclusionsMap["ExclusionsMap"]
    XPath["xpath: String<br/>Box path like '/uuid' or '/mdat'"]
    Length["length: Option&lt;u64&gt;"]
    Data["data: Option&lt;Vec&lt;DataMap&gt;&gt;<br/>Match specific byte patterns"]
    Subset["subset: Option&lt;Vec&lt;SubsetMap&gt;&gt;<br/>Partial box exclusions"]
    
    Exclusions --> ExclusionsMap
    ExclusionsMap --> XPath
    ExclusionsMap --> Length
    ExclusionsMap --> Data
    ExclusionsMap --> Subset
```

**Sources:** [sdk/src/assertions/bmff_hash.rs:336-366](), [sdk/src/assertions/bmff_hash.rs:65-88]()

### Default BMFF Exclusions

`BmffHash::set_default_exclusions()` adds standard exclusion patterns for BMFF assets:

| XPath | Purpose |
|-------|---------|
| `/uuid` with C2PA UUID | Excludes C2PA manifest container |
| `/ftyp` | File type box (varies by distribution) |
| `/mfra` | Movie fragment random access box |
| `/free` | Free space (not semantically meaningful) |
| `/skip` | Skip box (not semantically meaningful) |

**Sources:** [sdk/src/assertions/bmff_hash.rs:605-704]()

### Merkle Tree Structures

```mermaid
classDiagram
    class MerkleMap {
        +usize unique_id
        +usize local_id
        +usize count
        +Option~String~ alg
        +Option~ByteBuf~ init_hash
        +VecByteBuf hashes
        +Option~u64~ fixed_block_size
        +Option~Vec~u64~~ variable_block_sizes
        +check_merkle_tree()
        +hash_check()
    }
    
    class BmffMerkleMap {
        +usize unique_id
        +usize local_id
        +usize location
        +Option~VecByteBuf~ hashes
    }
    
    class C2PAMerkleTree {
        +Vec~MerkleNode~ leaves
        +Vec~Vec~MerkleNode~~ layers
        +from_leaves()
        +get_proof_by_index()
    }
    
    MerkleMap ..> C2PAMerkleTree : builds
    BmffMerkleMap ..> MerkleMap : proves against
```

**Sources:** [sdk/src/assertions/bmff_hash.rs:147-307](), [sdk/src/assertions/bmff_hash.rs:309-321]()

### Merkle Tree Verification Flow

For BMFF assets with Merkle proofs:

```mermaid
flowchart TD
    Start["BmffHash::verify_stream_hash()"]
    ReadBoxes["read_bmff_c2pa_boxes()<br/>Extract C2PA boxes and structure"]
    
    Start --> ReadBoxes
    
    CheckFragmented{"Fragmented?<br/>(has moof boxes)"}
    ReadBoxes --> CheckFragmented
    
    FragmentedPath["Verify fragmented media"]
    CheckFixedBlock{"Has fixed_block_size<br/>or variable_block_sizes?"}
    
    CheckFragmented -->|Yes| FragmentedPath
    CheckFragmented -->|No| CheckFixedBlock
    
    MdatValidation["validate_merkle_maps_mdat_boxes()"]
    CheckFixedBlock -->|Yes| MdatValidation
    
    CheckTimed{"Has moov box<br/>with BmffMerkleMap?"}
    CheckFixedBlock -->|No| CheckTimed
    
    TimedMedia["Verify timed media<br/>by track chunks"]
    CheckTimed -->|Yes| TimedMedia
    CheckTimed -->|No| MdatValidation
    
    subgraph "validate_merkle_maps_mdat_boxes"
        FindMdats["Find all mdat boxes"]
        CalcRanges["Calculate hash ranges<br/>based on block sizes"]
        
        CheckUUID{"Has BmffMerkleMap<br/>UUID boxes?"}
        
        FindMdats --> CalcRanges
        CalcRanges --> CheckUUID
        
        DirectVerify["Verify leaves directly<br/>against MerkleMap.hashes"]
        ProofVerify["Verify each chunk<br/>using BmffMerkleMap proofs<br/>MerkleMap.check_merkle_tree()"]
        
        CheckUUID -->|No| DirectVerify
        CheckUUID -->|Yes| ProofVerify
        
        CheckRoot{"Root-only storage?<br/>(hashes.len == 1)"}
        DirectVerify --> CheckRoot
        
        RebuildTree["Rebuild full Merkle tree<br/>from all chunk hashes<br/>Compare computed root"]
        VerifyLeaves["Verify each leaf hash<br/>against MerkleMap"]
        
        CheckRoot -->|Yes| RebuildTree
        CheckRoot -->|No| VerifyLeaves
    end
    
    MdatValidation --> ValidResult
    FragmentedPath --> ValidResult
    TimedMedia --> ValidResult
    
    ValidResult["Verification Result"]
```

**Sources:** [sdk/src/assertions/bmff_hash.rs:1118-1376](), [sdk/src/assertions/bmff_hash.rs:1989-2172]()

### Merkle Tree Creation for mdat Boxes

When creating a `BmffHash` with Merkle trees:

```mermaid
sequenceDiagram
    participant Builder
    participant BmffHash
    participant read_bmff_c2pa_boxes
    participant create_merkle_map
    participant C2PAMerkleTree
    
    Builder->>BmffHash: add_merkle_map_for_mdats(asset_stream, chunk_size, max_proofs)
    
    BmffHash->>BmffHash: Add /mdat exclusion
    BmffHash->>read_bmff_c2pa_boxes: Extract BMFF structure
    read_bmff_c2pa_boxes-->>BmffHash: C2PABmffBoxes
    
    BmffHash->>BmffHash: Filter for mdat boxes
    
    loop For each mdat box
        BmffHash->>create_merkle_map: create_merkle_map_for_mdat_box(mdat, merkle_map, max_proofs)
        
        create_merkle_map->>create_merkle_map: Split mdat into chunks<br/>(based on fixed_block_size)
        create_merkle_map->>create_merkle_map: Hash each chunk
        
        create_merkle_map->>C2PAMerkleTree: from_leaves(leaf_hashes, alg)
        C2PAMerkleTree-->>create_merkle_map: Merkle tree
        
        create_merkle_map->>C2PAMerkleTree: Select layer (min(max_proofs, layers-1))
        C2PAMerkleTree-->>create_merkle_map: Layer hashes
        
        alt max_proofs > 0
            loop For each leaf
                create_merkle_map->>C2PAMerkleTree: get_proof_by_index(location, max_proofs)
                C2PAMerkleTree-->>create_merkle_map: Proof hashes
                create_merkle_map->>create_merkle_map: Build BmffMerkleMap
                create_merkle_map->>create_merkle_map: Serialize to UUID box
            end
            create_merkle_map-->>BmffHash: Vec<UUID boxes>
        else
            create_merkle_map-->>BmffHash: Empty vec (root-only)
        end
        
        BmffHash->>BmffHash: Append UUID boxes
    end
    
    BmffHash->>BmffHash: Set merkle_uuid_boxes_insertion_point<br/>(after last mdat)
    BmffHash-->>Builder: Ok(())
```

**Sources:** [sdk/src/assertions/bmff_hash.rs:386-463](), [sdk/src/assertions/bmff_hash.rs:1899-1986]()

### Merkle Placeholder for Streaming

For streaming scenarios where mdat content isn't available during placeholder generation:

```mermaid
flowchart LR
    Placeholder["BmffHash::add_merkle_placeholder(chunk_size_kb)"]
    
    CreateMaps["Create up to 4 MerkleMap placeholders<br/>with sentinel count = u32::MAX"]
    
    SetBlockSize["Set fixed_block_size<br/>or None for variable"]
    
    OneRootHash["Each map: 1 root hash<br/>(hash_len bytes of zeros)"]
    
    Placeholder --> CreateMaps
    CreateMaps --> SetBlockSize
    SetBlockSize --> OneRootHash
    
    SignTime["At sign time:<br/>add_mdat_leaf_hashes(leaf_hashes, chunk_size_kb)"]
    
    OneRootHash -.-> SignTime
    
    RealTree["Build C2PAMerkleTree<br/>from leaf hashes"]
    StoreRoot["Store only Merkle root<br/>(1 hash per mdat)"]
    NoPad["Pad CBOR with zeros<br/>if needed"]
    
    SignTime --> RealTree
    RealTree --> StoreRoot
    StoreRoot --> NoPad
```

**Sources:** [sdk/src/assertions/bmff_hash.rs:480-521](), [sdk/src/assertions/bmff_hash.rs:537-590]()

This approach ensures the placeholder CBOR is always large enough to accommodate the real Merkle maps, avoiding the need to restructure the JUMBF manifest during signing.

## Verification Process

The verification process combines multiple hash assertions to validate asset integrity:

```mermaid
flowchart TD
    Start["Asset Verification"]
    
    DetectFormat["Detect asset format<br/>via jumbf_io registry"]
    ReadManifest["Extract C2PA manifest"]
    
    Start --> DetectFormat
    DetectFormat --> ReadManifest
    
    ParseStore["Parse Store from JUMBF"]
    GetClaim["Get provenance claim"]
    
    ReadManifest --> ParseStore
    ParseStore --> GetClaim
    
    GetHashAssertions["claim.hash_assertions()"]
    GetClaim --> GetHashAssertions
    
    IterateAssertions["For each hash assertion"]
    GetHashAssertions --> IterateAssertions
    
    CheckLabel{"assertion.label_root()?"}
    IterateAssertions --> CheckLabel
    
    BoxHashLabel["c2pa.hash.boxes"]
    BmffHashLabel["c2pa.hash.bmff"]
    OtherLabel["Other hash type"]
    
    CheckLabel --> BoxHashLabel
    CheckLabel --> BmffHashLabel
    CheckLabel --> OtherLabel
    
    BoxHashVerify["BoxHash::from_assertion()<br/>verify_stream_hash()"]
    BmffHashVerify["BmffHash::from_assertion()<br/>verify_stream_hash()"]
    
    BoxHashLabel --> BoxHashVerify
    BmffHashLabel --> BmffHashVerify
    
    CheckResult{"Verification passed?"}
    
    BoxHashVerify --> CheckResult
    BmffHashVerify --> CheckResult
    OtherLabel --> CheckResult
    
    AddValidation["Add validation status"]
    RecordError["Record hash mismatch error"]
    
    CheckResult -->|Yes| AddValidation
    CheckResult -->|No| RecordError
    
    MoreAssertions{"More assertions?"}
    
    AddValidation --> MoreAssertions
    RecordError --> MoreAssertions
    
    MoreAssertions -->|Yes| IterateAssertions
    MoreAssertions -->|No| Complete["Return validation results"]
```

**Sources:** [sdk/src/assertions/box_hash.rs:112-212](), [sdk/src/assertions/bmff_hash.rs:1118-1376]()

## Configuration

Hash-related settings are configured through the `Settings::core` structure:

```mermaid
graph TD
    Settings["Settings"]
    Core["core: Core"]
    
    Settings --> Core
    
    ChunkSize["merkle_tree_chunk_size_in_kb: Option&lt;usize&gt;<br/>Default: None<br/>Chunk size for BMFF Merkle trees"]
    
    MaxProofs["merkle_tree_max_proofs: usize<br/>Default: 5<br/>Maximum Merkle tree depth for proofs"]
    
    BackingStore["backing_store_memory_threshold_in_mb: usize<br/>Default: 512<br/>Memory limit before using temp files"]
    
    Core --> ChunkSize
    Core --> MaxProofs
    Core --> BackingStore
```

**Sources:** [sdk/src/settings/mod.rs:194-296]()

### Merkle Configuration Details

| Setting | Purpose | Effect |
|---------|---------|--------|
| `merkle_tree_chunk_size_in_kb` | Controls fixed block size for BMFF Merkle trees | If `Some(n)`, splits mdat boxes into `n KB` chunks. If `None`, uses variable block sizes or single leaf per mdat. |
| `merkle_tree_max_proofs` | Limits proof complexity | Determines which Merkle tree layer to store. Higher values mean more complete proofs but larger manifests. Value of 0 means root-only storage. |

**Configuration Example:**

```toml
[core]
merkle_tree_chunk_size_in_kb = 1024  # 1MB chunks
merkle_tree_max_proofs = 3           # Store up to layer 3
```

**Sources:** [sdk/src/settings/mod.rs:202-220]()

## Hash Utility Functions

Key utility functions for hash operations:

| Function | Purpose | Location |
|----------|---------|----------|
| `hash_by_alg(alg, data, exclusions)` | Hash byte slice with exclusions | [sdk/src/utils/hash_utils.rs:146-151]() |
| `hash_stream_by_alg(alg, reader, hash_range, is_exclusion)` | Hash stream with range control | [sdk/src/utils/hash_utils.rs:219-461]() |
| `verify_stream_by_alg(alg, hash, reader, hash_range, is_exclusion)` | Verify hash against stream | [sdk/src/utils/hash_utils.rs:490-505]() |
| `concat_and_hash(alg, left, right)` | Merkle tree pair-wise hash | [sdk/src/utils/hash_utils.rs:508-516]() |
| `vec_compare(va, vb)` | Constant-time hash comparison | [sdk/src/utils/hash_utils.rs:82-87]() |

**Sources:** [sdk/src/utils/hash_utils.rs:146-516]()

### Memory Management for Large Files

The hashing system uses chunked reading to handle large files efficiently:

- **Chunk Size:** `MAX_HASH_BUF = 256 * 1024 * 1024` (256MB)
- **Strategy:** Read and hash data in chunks to limit memory usage
- **Threading:** Non-WASM platforms use background threads to overlap I/O and hashing

**Sources:** [sdk/src/utils/hash_utils.rs:29](), [sdk/src/utils/hash_utils.rs:407-457]()

---

# Page: Command Line Tool

# Command Line Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [c2pa_c_ffi/CHANGELOG.md](c2pa_c_ffi/CHANGELOG.md)
- [c2pa_c_ffi/Cargo.toml](c2pa_c_ffi/Cargo.toml)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/Cargo.toml](cli/Cargo.toml)
- [cli/README.md](cli/README.md)
- [cli/src/info.rs](cli/src/info.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/signer.rs](cli/src/signer.rs)
- [cli/src/tree.rs](cli/src/tree.rs)
- [cli/tests/fixtures/verify.jpeg](cli/tests/fixtures/verify.jpeg)
- [cli/tests/integration.rs](cli/tests/integration.rs)
- [macros/CHANGELOG.md](macros/CHANGELOG.md)

</details>



The Command Line Tool, `c2patool`, is an executable binary that provides a command-line interface for working with C2PA manifests and media assets. It enables users to read, validate, create, and embed C2PA manifests in supported file formats without writing code.

This page provides an architectural overview of c2patool's design and implementation. For installation instructions, see [Installation](#3.1). For detailed usage examples and command reference, see [Usage Guide](#3.2).

## Purpose and Capabilities

The c2patool binary serves as both a demonstration of the SDK's capabilities and a production-ready tool for C2PA operations. It provides functionality to:

- **Read and validate** existing C2PA manifests from media files
- **Create and embed** new manifests into media assets
- **Generate reports** in JSON format for programmatic consumption
- **Extract ingredients** from manifests with associated assets
- **Handle remote manifests** via URL references
- **Configure trust settings** for certificate validation
- **Process fragmented BMFF** content (video streams)

The tool is implemented in Rust and compiles to standalone binaries for macOS, Windows, and Linux platforms.

Sources: [cli/README.md:1-24](), [cli/Cargo.toml:1-17]()

## Architecture Overview

```mermaid
graph TB
    subgraph "c2patool Binary"
        Main["main.rs<br/>CLI Entry Point"]
        Args["CliArgs<br/>clap Parser"]
        Commands["Commands Enum<br/>Trust, Fragment"]
        
        Main --> Args
        Args --> Commands
    end
    
    subgraph "Operation Modules"
        Info["info.rs<br/>info()"]
        Tree["tree.rs<br/>tree()"]
        Signer["signer.rs<br/>SignConfig"]
        CallbackSigner["callback_signer.rs<br/>CallbackSigner"]
    end
    
    subgraph "C2PA SDK"
        Builder["Builder API"]
        Reader["Reader API"]
        SDKSigner["Signer Trait"]
        Settings["Settings API"]
    end
    
    subgraph "File System"
        Input["Input Asset<br/>Source File"]
        Output["Output Asset<br/>Signed File"]
        Manifest["Manifest JSON<br/>Definition"]
        ConfigFile["Settings File<br/>TOML/JSON"]
    end
    
    Main --> Info
    Main --> Tree
    Main --> Signer
    Main --> CallbackSigner
    
    Info --> Reader
    Tree --> Reader
    Main --> Builder
    Main --> Reader
    Main --> Settings
    
    Signer --> SDKSigner
    CallbackSigner --> SDKSigner
    
    Input --> Main
    Manifest --> Main
    ConfigFile --> Settings
    Main --> Output
    
    style Main fill:#FFB6C1
    style Builder fill:#90EE90
    style Reader fill:#DDA0DD
```

**Architecture Diagram**: c2patool command processing flow and SDK integration

The tool is structured around a central entry point in `main.rs` that coordinates between command-line argument parsing, SDK operations, and file I/O. The architecture separates concerns into:

1. **Command parsing layer**: Uses `clap` to define and parse command-line arguments
2. **Operation modules**: Specialized functionality for specific tasks
3. **SDK integration**: Calls to the c2pa SDK's Builder and Reader APIs
4. **Configuration management**: Settings and signer configuration

Sources: [cli/src/main.rs:1-56](), [cli/Cargo.toml:28-44]()

## Command Structure

```mermaid
graph LR
    subgraph "CliArgs Struct"
        ArgPath["path: PathBuf<br/>Asset to process"]
        ArgManifest["manifest: Option<PathBuf><br/>Definition JSON"]
        ArgOutput["output: Option<PathBuf><br/>Output file/folder"]
        ArgParent["parent: Option<PathBuf><br/>Parent file"]
        ArgConfig["config: Option<String><br/>JSON string"]
        ArgDetailed["detailed: bool<br/>--detailed flag"]
        ArgForce["force: bool<br/>--force flag"]
        ArgRemote["remote: Option<String><br/>--remote URL"]
        ArgSidecar["sidecar: bool<br/>--sidecar flag"]
        ArgIngredient["ingredient: bool<br/>--ingredient flag"]
        ArgTree["tree: bool<br/>--tree flag"]
        ArgCerts["cert_chain: bool<br/>--certs flag"]
        ArgInfo["info: bool<br/>--info flag"]
        ArgSignerPath["signer_path: Option<PathBuf><br/>External signer"]
        ArgSettings["settings: PathBuf<br/>Config file path"]
        ArgCommand["command: Option<Commands><br/>Subcommand"]
    end
    
    subgraph "Commands Enum"
        Trust["Trust<br/>trust_anchors<br/>allowed_list<br/>trust_config"]
        Fragment["Fragment<br/>fragments_glob"]
    end
    
    ArgCommand --> Trust
    ArgCommand --> Fragment
```

**Command Structure Diagram**: CliArgs field layout and Commands subcommands

The command-line interface is defined through two main structures:

### CliArgs Structure

The `CliArgs` struct at [cli/src/main.rs:58-161]() uses `clap` derives to define all command-line arguments. Key argument categories include:

| Category | Arguments | Purpose |
|----------|-----------|---------|
| **Input** | `path`, `parent`, `external_manifest` | Specify source assets |
| **Output** | `output`, `force`, `sidecar` | Control output location and format |
| **Manifest** | `manifest`, `config` | Define manifest content (mutually exclusive) |
| **Display** | `detailed`, `info`, `tree`, `cert_chain`, `ingredient` | Control output formatting |
| **Signing** | `signer_path`, `reserve_size`, `no_signing_verify` | Configure signing behavior |
| **Configuration** | `settings`, `command` | Global settings and subcommands |

### Commands Enum

The `Commands` enum at [cli/src/main.rs:189-221]() defines subcommands with their own argument sets:

- **Trust**: Configure certificate trust settings via `trust_anchors`, `allowed_list`, and `trust_config` parameters
- **Fragment**: Process fragmented BMFF content with `fragments_glob` pattern matching

Sources: [cli/src/main.rs:58-221]()

## Operation Flow

```mermaid
flowchart TD
    Start["Parse CLI Arguments<br/>CliArgs::parse()"]
    
    ConfigSDK["configure_sdk()<br/>Load settings file<br/>Apply trust options"]
    
    CheckInfo{"--info<br/>flag set?"}
    InfoOp["info::info(path)<br/>Display asset info"]
    
    CheckTree{"--tree<br/>flag set?"}
    TreeOp["tree::tree(path)<br/>Display manifest tree"]
    
    CheckManifest{"manifest or<br/>config present?"}
    
    ReadOp["Read Operation<br/>Reader::from_file()"]
    ReportGen["Generate Report<br/>manifest_store.json<br/>detailed.json"]
    
    SignOp["Sign Operation<br/>Build + Sign"]
    LoadManifest["Load ManifestDef<br/>from file or string"]
    LoadIngredients["Load ingredients<br/>from paths"]
    ConfigSigner["Configure Signer<br/>SignConfig or<br/>CallbackSigner"]
    CreateBuilder["Builder::from_manifest()"]
    CheckFragments{"Fragment<br/>subcommand?"}
    SignFragmented["sign_fragmented()<br/>Process init + frags"]
    SignNormal["builder.sign()<br/>to output file"]
    VerifyAfter["Verify result<br/>if !no_signing_verify"]
    
    Start --> ConfigSDK
    ConfigSDK --> CheckInfo
    CheckInfo -->|Yes| InfoOp
    CheckInfo -->|No| CheckTree
    CheckTree -->|Yes| TreeOp
    CheckTree -->|No| CheckManifest
    
    CheckManifest -->|No| ReadOp
    ReadOp --> ReportGen
    
    CheckManifest -->|Yes| SignOp
    SignOp --> LoadManifest
    LoadManifest --> LoadIngredients
    LoadIngredients --> ConfigSigner
    ConfigSigner --> CreateBuilder
    CreateBuilder --> CheckFragments
    CheckFragments -->|Yes| SignFragmented
    CheckFragments -->|No| SignNormal
    SignFragmented --> VerifyAfter
    SignNormal --> VerifyAfter
    
    InfoOp --> End["Exit"]
    TreeOp --> End
    ReportGen --> End
    VerifyAfter --> End
```

**Operation Flow Diagram**: Main execution paths through c2patool

The tool executes one of several operation modes based on the provided arguments:

### Read and Validate Mode

When no manifest definition is provided, the tool reads and validates existing manifests:

1. **Load asset**: `Reader::from_file(path)` at [cli/src/main.rs:715-721]()
2. **Generate report**: Creates JSON output with manifest data and validation results
3. **Output handling**: Writes to stdout or specified output directory
4. **Optional displays**: `--detailed`, `--tree`, `--certs`, `--ingredient` flags modify output

### Sign and Embed Mode

When a manifest definition is provided via `--manifest` or `--config`:

1. **Parse manifest**: `ManifestDef::from_json()` extracts `ManifestDefinition` and optional `ingredient_paths`
2. **Load ingredients**: Calls `load_ingredient()` at [cli/src/main.rs:259-278]() for each ingredient path
3. **Configure signer**: Either `SignConfig::signer()` or `CallbackSigner` if `--signer-path` is provided
4. **Build**: `Builder::from_manifest()` creates builder instance
5. **Sign**: Either `builder.sign()` for normal files or `sign_fragmented()` for BMFF fragments
6. **Verify**: Optional post-sign verification unless `--no_signing_verify` is set
7. **Output**: Write to output path, creating sidecar `.c2pa` if `--sidecar` is set

Sources: [cli/src/main.rs:689-853]()

## Manifest Definition Processing

The tool extends the standard `ManifestDefinition` with additional fields:

```rust
struct ManifestDef {
    #[serde(flatten)]
    manifest: ManifestDefinition,
    ingredient_paths: Option<Vec<PathBuf>>,
}
```

This structure at [cli/src/main.rs:223-230]() allows users to specify ingredient file paths directly in the manifest JSON, which the tool resolves by:

1. Reading each path with `load_ingredient()` at [cli/src/main.rs:259-278]()
2. Supporting both direct file paths and `ingredient.json` files in directories
3. Adding resolved ingredients to the `Builder` via `builder.add_ingredient()`

The ingredient loader handles two formats:
- **Asset files**: Calls `Ingredient::from_file(path)` for media assets
- **JSON ingredients**: Parses serialized `Ingredient` objects with proper base path resolution

Sources: [cli/src/main.rs:223-278]()

## Signer Configuration

The tool supports three signing mechanisms:

### Built-in Signer

The `SignConfig` struct at [cli/src/signer.rs:30-43]() defines signing configuration:

| Field | Type | Purpose |
|-------|------|---------|
| `alg` | `Option<String>` | Signing algorithm (ps256, es256, ed25519, etc.) |
| `private_key` | `Option<PathBuf>` | Path to private key file |
| `sign_cert` | `Option<PathBuf>` | Path to certificate chain |
| `ta_url` | `Option<String>` | Timestamp Authority URL |

Configuration is loaded from:
1. Manifest definition fields
2. Environment variables `C2PA_PRIVATE_KEY`, `C2PA_SIGN_CERT`, `C2PA_TA_URL`
3. Default embedded credentials for development at [cli/src/signer.rs:23-25]()

The `SignConfig::signer()` method at [cli/src/signer.rs:65-112]() creates a `Box<dyn Signer>` using `create_signer::from_keys()`.

### External Process Signer

When `--signer-path` is provided, the `CallbackSigner` at [cli/src/callback_signer.rs]() enables external signing processes:

1. **Reserve space**: The `--reserve-size` parameter allocates space for the signature
2. **Extract claim bytes**: Builder generates unsigned claim data
3. **Call external process**: `ExternalProcessRunner` executes the signer binary
4. **Insert signature**: Returned signature bytes are embedded in the manifest

This allows integration with Hardware Security Modules (HSMs) or custom signing infrastructure.

Sources: [cli/src/signer.rs:1-152](), [cli/src/main.rs:125-149]()

## Settings and Trust Configuration

### Settings File Loading

The tool loads settings from a configuration file specified by:
1. `--settings` command-line argument
2. `C2PATOOL_SETTINGS` environment variable
3. Default path: `$XDG_CONFIG_HOME/c2pa/c2pa.toml` at [cli/src/main.rs:163-169]()

Settings are applied via `Settings::from_file()` at [cli/src/main.rs:392-394]() before any SDK operations.

### Trust Subcommand

The `Trust` subcommand at [cli/src/main.rs:192-204]() configures certificate trust settings:

```toml
[trust]
trust_anchors = "<PEM data>"
allowed_list = "<PEM data>"
trust_config = "<EKU config>"
```

Each trust resource can be loaded from:
- **File path**: Local PEM file via `TrustResource::File(PathBuf)`
- **URL**: Remote resource via `TrustResource::Url(Url)`

The `load_trust_resource()` function at [cli/src/main.rs:280-299]() fetches the data and applies it via `Settings::from_toml()`.

When any trust setting is provided, the tool automatically enables trust verification by setting `verify.verify_trust = true` at [cli/src/main.rs:453-460]().

Sources: [cli/src/main.rs:163-474]()

## Specialized Operations

### Info Command

The `--info` flag triggers the `info()` function at [cli/src/info.rs:19-77]() which displays:

- Asset title and provenance URI
- Manifest store size (bytes and percentage of file size)
- Validation status and issue codes
- Manifest count (number of manifests in the store)
- Cloud vs. embedded manifest detection

Implementation uses `Ingredient::from_file_with_options()` to avoid generating thumbnails during inspection.

### Tree Command

The `--tree` flag triggers the `tree()` function at [cli/src/tree.rs:75-94]() which:

1. Creates an `Arena<String>` tree structure from the `atree` crate
2. Recursively walks the manifest store via `populate_node()` at [cli/src/tree.rs:19-56]()
3. Displays assertions and ingredient relationships in a hierarchical format
4. Uses the `treeline` crate for pretty-printed output

The tree shows:
- Asset name and manifest label at each level
- Assertions with their full labels
- Ingredient relationships with nesting

### Fragment Processing

The `Fragment` subcommand at [cli/src/main.rs:206-220]() processes fragmented BMFF video content:

1. **Glob init segments**: Processes `path` argument as a glob pattern to find initialization segments
2. **Match fragments**: For each init segment, applies `fragments_glob` pattern in the same directory
3. **Sign fragmented**: Calls `sign_fragmented()` at [cli/src/main.rs:476-523]() which:
   - Generates manifests for each init/fragments set
   - Outputs to corresponding paths in the output directory
   - Preserves directory structure from the glob pattern

This enables batch processing of entire directories of fragmented video content.

Sources: [cli/src/info.rs:1-92](), [cli/src/tree.rs:1-108](), [cli/src/main.rs:476-523]()

## Report Generation

The tool generates several output formats depending on arguments:

### Standard Manifest Report

Default output creates `manifest_store.json` with:
- Active manifest label
- Complete manifest store structure
- Ingredient data
- Assertion contents

Generated via `Reader::from_file()` at [cli/src/main.rs:715-721]() and serialized with `serde_json`.

### Detailed Report

When `--detailed` is set, generates `detailed.json` with:
- Low-level C2PA data structures
- JUMBF box layouts
- Validation results with full error details
- Raw assertion data

### Ingredient Export

When `--ingredient` is set, creates a directory with:
- `ingredient.json`: Serialized `Ingredient` object with embedded manifest data
- Asset files: Thumbnail and validation thumbnails
- Allows re-using the exported ingredient in subsequent manifest creation

Generated at [cli/src/main.rs:747-757]() by calling `ingredient.save_to_folder()`.

Sources: [cli/src/main.rs:689-782]()

## Error Handling

The tool converts SDK errors to user-friendly messages via `special_errs()` at [cli/src/main.rs:233-241]():

| SDK Error | Tool Message |
|-----------|--------------|
| `Error::JumbfNotFound` | "No claim found" |
| `Error::FileNotFound(name)` | "File not found: {name}" |
| `Error::UnsupportedType` | "Unsupported file type" |
| `Error::PrereleaseError` | "Prerelease claim found" |

Other errors are propagated with their original messages using `anyhow::Error` for context.

Sources: [cli/src/main.rs:233-241]()

## Integration Points

```mermaid
graph TB
    subgraph "External Integration"
        UserScript["User Scripts<br/>Automation"]
        ServerApp["Server Apps<br/>Node.js example"]
        CICD["CI/CD Pipelines"]
    end
    
    subgraph "c2patool"
        CLI["Command Line<br/>Interface"]
        JSON["JSON I/O<br/>manifest.json<br/>ingredient.json"]
        ExitCodes["Exit Codes<br/>0=success<br/>non-zero=error"]
    end
    
    subgraph "File System"
        Assets["Media Assets"]
        Manifests["Manifest Definitions"]
        Reports["Report Output"]
        Settings["Config Files"]
    end
    
    UserScript --> CLI
    ServerApp --> CLI
    CICD --> CLI
    
    CLI --> JSON
    CLI --> ExitCodes
    
    Assets --> CLI
    Manifests --> CLI
    Settings --> CLI
    CLI --> Reports
```

**Integration Points Diagram**: How external systems interact with c2patool

The tool is designed for integration into automated workflows:

1. **Scripting**: Can be called from shell scripts with glob patterns for batch processing
2. **Server applications**: Example at [github.com/contentauth/c2patool-service-example](https://github.com/contentauth/c2patool-service-example) shows Node.js integration
3. **CI/CD**: Exit codes indicate success/failure for build pipeline integration
4. **JSON I/O**: Manifest definitions and reports use JSON for machine readability

Sources: [cli/README.md:11-12](), [cli/src/main.rs:1-13]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/beta-preflight.yml](.github/workflows/beta-preflight.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tier-1a.yml](.github/workflows/tier-1a.yml)
- [.github/workflows/tier-1b.yml](.github/workflows/tier-1b.yml)
- [cli/README.md](cli/README.md)
- [cli/src/info.rs](cli/src/info.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/signer.rs](cli/src/signer.rs)
- [cli/src/tree.rs](cli/src/tree.rs)
- [cli/tests/fixtures/verify.jpeg](cli/tests/fixtures/verify.jpeg)
- [cli/tests/integration.rs](cli/tests/integration.rs)
- [docs/support-tiers.md](docs/support-tiers.md)

</details>



This document covers installation methods for **c2patool**, the command-line interface tool for working with C2PA manifests. For information about integrating the c2pa Rust SDK into your own project, see [Getting Started](#2.1). For information about the C FFI bindings, see [Platform Builds](#4.3).

## Overview

The c2patool binary is distributed through multiple channels to support various platforms and use cases. Users can install via package managers, download prebuilt binaries, or build from source. The tool supports Windows, macOS, and Linux on both x86_64 and ARM64 architectures.

**Sources:** [cli/README.md:1-70]()

## Installation Methods

```mermaid
graph TB
    User["User"]
    
    subgraph "Installation Channels"
        Homebrew["Homebrew<br/>(macOS)"]
        Binary["Prebuilt Binaries<br/>(GitHub Releases)"]
        Source["Build from Source<br/>(cargo install)"]
    end
    
    subgraph "Binary Artifacts"
        MacBin["c2patool-universal-apple-darwin.zip<br/>Universal macOS binary"]
        WinBin["c2patool-x86_64-pc-windows-msvc.zip<br/>Windows x64 binary"]
        LinuxBin["c2patool-x86_64-unknown-linux-gnu.tar.gz<br/>Linux x64 binary"]
        SBOM["*-sbom.json<br/>Software Bill of Materials"]
    end
    
    subgraph "Build Pipeline"
        ReleasePLZ["release-plz workflow"]
        Matrix["publish-c2patool-binaries job<br/>Matrix: [macos-latest, ubuntu-latest, windows-latest]"]
        MakeRelease["make release<br/>cli/Makefile"]
    end
    
    User --> Homebrew
    User --> Binary
    User --> Source
    
    Homebrew --> MacBin
    Binary --> MacBin
    Binary --> WinBin
    Binary --> LinuxBin
    Binary --> SBOM
    
    ReleasePLZ --> Matrix
    Matrix --> MakeRelease
    MakeRelease --> MacBin
    MakeRelease --> WinBin
    MakeRelease --> LinuxBin
    MakeRelease --> SBOM
```

**Sources:** [cli/README.md:25-53](), [.github/workflows/release.yml:173-247]()

### Package Manager Installation

#### Homebrew (macOS)

The simplest installation method for macOS users is via Homebrew:

```bash
brew install c2patool
```

This automatically installs the universal binary that supports both Intel and Apple Silicon Macs.

**Sources:** [cli/README.md:27-33]()

### Prebuilt Binaries

Prebuilt binaries are available from the GitHub Releases page for each versioned release. The naming convention follows the pattern `c2patool-v{VERSION}-{TARGET}.{EXTENSION}`.

#### Binary Download Process

1. Navigate to the [releases page](https://github.com/contentauth/c2pa-rs/releases?q=c2patool) filtered for c2patool releases
2. Locate the desired version
3. Download the appropriate archive for your platform:

| Platform | Archive Name | Target Triple |
|----------|--------------|---------------|
| macOS (Universal) | `c2patool-v*-universal-apple-darwin.zip` | `universal-apple-darwin` |
| Windows x64 | `c2patool-v*-x86_64-pc-windows-msvc.zip` | `x86_64-pc-windows-msvc` |
| Linux x64 | `c2patool-v*-x86_64-unknown-linux-gnu.tar.gz` | `x86_64-unknown-linux-gnu` |

4. Extract the archive
5. Copy the `c2patool` executable to a location on your `PATH`

**Platform-Specific Considerations:**

- **macOS:** Binaries may require granting execution permission and bypassing Gatekeeper for unsigned/unnotarized applications. See [Apple Support documentation](https://support.apple.com/en-us/102445#openanyway) for instructions.
- **Linux:** Ensure the extracted binary has execute permissions (`chmod +x c2patool`)
- **Windows:** No special considerations; the executable can be placed in any directory in your `PATH`

**Sources:** [cli/README.md:35-53](), [.github/workflows/release.yml:184-196]()

### Building from Source

Building from source requires the Rust toolchain and provides the most flexibility for customization.

#### Prerequisites

- Rust toolchain (stable channel recommended, MSRV 1.88.0)
- Git
- Platform-specific build tools:
  - **Linux:** `gcc`, `g++`, `make`
  - **macOS:** Xcode Command Line Tools
  - **Windows:** MSVC Build Tools

#### Build Steps

```bash
# Clone the repository
git clone https://github.com/contentauth/c2pa-rs.git
cd c2pa-rs

# Build the release binary
cargo build --release -p c2patool

# The binary will be located at:
# target/release/c2patool (Linux/macOS)
# target/release/c2patool.exe (Windows)
```

For development builds with additional tooling:

```bash
cd cli
make release
```

The `make release` target [cli/Makefile]() produces platform-specific archives and generates an SBOM using `cargo-sbom`.

**Sources:** [cli/README.md:55-57](), [.github/workflows/release.yml:221-247]()

## Release Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger"
        Tag["Git tag: c2patool-v*"]
    end
    
    subgraph "Release Automation"
        ReleasePLZ["release-plz release job<br/>Ubuntu runner"]
        OutputCheck["sniff-c2patool-release-tag step<br/>Filters tags with: git tag --contains HEAD | grep '^c2patool-'"]
        SetOutput["Sets c2patool-release-tag output"]
    end
    
    subgraph "Build Matrix"
        MacOS["macos-latest<br/>Rust stable + llvm-tools-preview"]
        Ubuntu["ubuntu-latest<br/>Rust stable + llvm-tools-preview"]
        Windows["windows-latest<br/>Rust stable + llvm-tools-preview"]
    end
    
    subgraph "Build Process"
        MakeRelease["make release<br/>cli/Makefile target"]
        CargoSBOM["cargo-sbom v0.9.1<br/>Generates SPDX SBOM"]
    end
    
    subgraph "Artifacts"
        MacArtifact["c2patool_mac_universal.zip"]
        LinuxArtifact["c2patool_linux_intel.tar.gz"]
        WinArtifact["c2patool_win_intel.zip"]
        MacSBOM["*-universal-apple-darwin-sbom.json"]
        LinuxSBOM["*-x86_64-unknown-linux-gnu-sbom.json"]
        WinSBOM["*-x86_64-pc-windows-msvc-sbom.json"]
    end
    
    subgraph "Upload"
        GHRelease["GitHub Release<br/>svenstaro/upload-release-action@2.11.4"]
    end
    
    Tag --> ReleasePLZ
    ReleasePLZ --> OutputCheck
    OutputCheck --> SetOutput
    SetOutput -->|if tag exists| MacOS
    SetOutput -->|if tag exists| Ubuntu
    SetOutput -->|if tag exists| Windows
    
    MacOS --> MakeRelease
    Ubuntu --> MakeRelease
    Windows --> MakeRelease
    
    MakeRelease --> MacArtifact
    MakeRelease --> LinuxArtifact
    MakeRelease --> WinArtifact
    
    MacOS --> CargoSBOM
    Ubuntu --> CargoSBOM
    Windows --> CargoSBOM
    
    CargoSBOM --> MacSBOM
    CargoSBOM --> LinuxSBOM
    CargoSBOM --> WinSBOM
    
    MacArtifact --> GHRelease
    LinuxArtifact --> GHRelease
    WinArtifact --> GHRelease
    MacSBOM --> GHRelease
    LinuxSBOM --> GHRelease
    WinSBOM --> GHRelease
```

**Sources:** [.github/workflows/release.yml:164-247]()

## Platform Support

The c2patool binary follows a tiered support model aligned with the overall c2pa-rs project. Support tiers determine testing frequency and release guarantees.

### Tier 1A: Continuous Testing

Tested on every commit to `main` branch:

| Platform | Target | Crypto | Test Workflow |
|----------|--------|--------|---------------|
| Ubuntu x64 | `x86_64-unknown-linux-gnu` | OpenSSL + Rust native | `tier-1a.yml:tests-openssl`, `tier-1a.yml:tests-rust-native-crypto` |
| Windows ARM64 | `aarch64-pc-windows-msvc` | OpenSSL + Rust native | `tier-1a.yml:tests-windows-arm-openssl`, `tier-1a.yml:tests-windows-arm-rust-native-crypto` |

### Tier 1B: Release Testing

Tested on release preparation (via `check-release` PR label):

| Platform | Target | Rust Version | Test Workflow |
|----------|--------|--------------|---------------|
| Ubuntu x64 | `x86_64-unknown-linux-gnu` | Stable + MSRV (1.88.0) | `tier-1b.yml:tests-openssl` |
| Ubuntu ARM64 | `aarch64-unknown-linux-gnu` | Stable + MSRV | `tier-1b.yml:tests-cross` |
| macOS Universal | `aarch64-apple-darwin` | Stable + MSRV | `tier-1b.yml:tests-openssl` |
| Windows x64 | `x86_64-pc-windows-msvc` | Stable + MSRV | `tier-1b.yml:tests-openssl` |

**Binary artifacts are produced for:**
- macOS Universal (Intel + Apple Silicon)
- Linux x64
- Windows x64

**Sources:** [docs/support-tiers.md:47-85](), [.github/workflows/tier-1a.yml:164-212](), [.github/workflows/tier-1b.yml:46-143]()

## Verification

After installation, verify the tool is correctly installed:

```bash
# Check version
c2patool -V

# View help
c2patool -h
```

The version command (`-V`) displays the installed version number. Compare this with the [latest release](https://github.com/contentauth/c2pa-rs/releases?q=c2patool) to ensure you have the desired version.

**Sources:** [cli/README.md:46-49](), [cli/README.md:62-69]()

## Upgrading

To upgrade to a newer version, simply reinstall using your chosen method:

- **Homebrew:** `brew upgrade c2patool`
- **Prebuilt binary:** Download and replace the existing binary
- **From source:** Pull the latest code and rebuild

The tool does not include auto-update functionality; users must manually upgrade.

**Sources:** [cli/README.md:59-69]()

## Environment Variables

The c2patool CLI respects several environment variables for configuration:

| Variable | Purpose | Referenced In |
|----------|---------|---------------|
| `RUST_LOG` | Controls logging verbosity (e.g., `debug`, `error`) | [cli/src/main.rs:626-630]() |
| `C2PATOOL_SETTINGS` | Path to settings file (overrides default) | [cli/src/main.rs:157-159]() |
| `C2PATOOL_TRUST_ANCHORS` | URL or path to trust anchors PEM file | [cli/src/main.rs:194]() |
| `C2PATOOL_ALLOWED_LIST` | URL or path to allowed certificates PEM file | [cli/src/main.rs:198]() |
| `C2PATOOL_TRUST_CONFIG` | URL or path to trust config file | [cli/src/main.rs:202]() |
| `C2PA_PRIVATE_KEY` | Private key for signing (alternative to file) | [cli/src/signer.rs:79-82]() |
| `C2PA_SIGN_CERT` | Signing certificate (alternative to file) | [cli/src/signer.rs:89-93]() |
| `C2PA_TA_URL` | Time Authority URL for timestamping | [cli/src/signer.rs:27-29]() |

**Sources:** [cli/src/main.rs:155-161](), [cli/src/main.rs:194-203](), [cli/src/signer.rs:27-29](), [cli/src/signer.rs:79-93]()

## Accessing Sample Files

The repository includes sample files in the `sample/` directory that can be useful for testing. To access these:

```bash
git clone https://github.com/contentauth/c2pa-rs.git
cd c2pa-rs/sample
```

Sample files include:
- Test images
- Manifest definition examples
- Test signing keys and certificates

**Note:** The default signing keys/certificates included in the repository are for development purposes only and should not be used in production.

**Sources:** [cli/README.md:53](), [cli/src/signer.rs:24-25](), [cli/src/signer.rs:103-106]()

## Troubleshooting

### macOS Security Warning

When running a downloaded binary on macOS, you may encounter a security warning about an unverified developer. To resolve:

1. Attempt to run the binary
2. Open **System Settings** → **Privacy & Security**
3. Click **"Open Anyway"** next to the security warning
4. Alternatively, use: `xattr -d com.apple.quarantine /path/to/c2patool`

**Sources:** [cli/README.md:51]()

### Missing Dependencies

If the binary fails to run with shared library errors:

- **Linux:** Install `libc6` and `libssl` development packages
- **Windows:** Install Visual C++ Redistributable if needed
- **macOS:** Ensure system is updated to supported macOS version

### Build Failures

When building from source:

1. Verify Rust version: `rustc --version` (must be ≥ 1.88.0)
2. Ensure OpenSSL development headers are installed (if using OpenSSL features)
3. Check for platform-specific build tool requirements
4. Review error messages for missing system dependencies

**Sources:** [.github/workflows/tier-1b.yml:56-75](), [docs/support-tiers.md:82-85]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/README.md](cli/README.md)
- [cli/src/info.rs](cli/src/info.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/signer.rs](cli/src/signer.rs)
- [cli/src/tree.rs](cli/src/tree.rs)
- [cli/tests/fixtures/verify.jpeg](cli/tests/fixtures/verify.jpeg)
- [cli/tests/integration.rs](cli/tests/integration.rs)

</details>



This document provides detailed usage instructions for the c2patool command line interface. It covers common operations for reading C2PA manifests, creating and signing new manifests, and advanced features like trust configuration and fragmented media handling.

For installation instructions, see [Installation](#3.1). For SDK-level integration details, refer to [Core SDK](#2).

---

## Overview of c2patool Operations

The c2patool command line tool operates in two primary modes based on the arguments provided:

**Read Mode**: When only a file path is provided, c2patool reads and validates existing C2PA manifests from the asset.

**Sign Mode**: When a manifest definition (`-m` or `-c`) and output path (`-o`) are provided, c2patool creates and embeds a new C2PA manifest into the asset.

```mermaid
graph TD
    CLI["c2patool execution"]
    
    CLI --> CheckArgs{"Arguments provided"}
    
    CheckArgs -->|"path only"| ReadMode["Read Mode"]
    CheckArgs -->|"path + manifest + output"| SignMode["Sign Mode"]
    CheckArgs -->|"path + output only"| ExportMode["Export Mode"]
    CheckArgs -->|"special flags"| UtilityMode["Utility Mode"]
    
    ReadMode --> ParseReader["Reader::from_file()"]
    ParseReader --> ValidateCawg["validate_cawg()"]
    ValidateCawg --> PrintJSON["print_reader()"]
    
    SignMode --> LoadManifest["Load ManifestDef"]
    LoadManifest --> CreateBuilder["Builder::from_json()"]
    CreateBuilder --> ConfigureSigner["SignConfig::signer()"]
    ConfigureSigner --> Sign["builder.sign_file()"]
    Sign --> ValidateOutput["Read and validate output"]
    
    ExportMode --> CheckFlag{"Export type"}
    CheckFlag -->|"--ingredient"| ExportIngredient["Ingredient::from_file_with_folder()"]
    CheckFlag -->|"default"| ExportManifest["reader.to_folder()"]
    
    UtilityMode --> CheckUtility{"Utility type"}
    CheckUtility -->|"--info"| InfoCmd["info()"]
    CheckUtility -->|"--tree"| TreeCmd["tree()"]
    CheckUtility -->|"--certs"| CertsCmd["Extract cert chain"]
```

Sources: [cli/src/main.rs:623-922]()

---

## Reading and Inspecting Manifests

### Basic Manifest Reading

To read and validate a C2PA manifest from a file, provide only the file path:

```bash
c2patool image.jpg
```

This outputs a JSON summary report containing:
- Active manifest information
- Assertions (actions, metadata, thumbnails, etc.)
- Ingredients and their relationships
- Validation status
- Certificate chain information

**Example output structure**:
```json
{
  "active_manifest": "contentauth:urn:uuid:...",
  "manifests": {
    "contentauth:urn:uuid:...": {
      "title": "Image Title",
      "assertions": [...],
      "ingredients": [...]
    }
  },
  "validation_status": [...]
}
```

Sources: [cli/src/main.rs:916-919](), [cli/src/main.rs:607-621]()

### Detailed Manifest Report

For low-level CBOR structure and internal manifest details, use the `--detailed` flag:

```bash
c2patool image.jpg --detailed
```

This includes:
- Full assertion store data
- CBOR structure details
- Internal validation results
- Signature verification details

Sources: [cli/src/main.rs:607-621](), [cli/tests/integration.rs:131-153]()

### Manifest Statistics

The `--info` flag provides quick statistics without full JSON output:

```bash
c2patool image.jpg --info
```

Output includes:
- Provenance URI
- Manifest store size (bytes and percentage of file size)
- Validation status
- Number of manifests

Sources: [cli/src/info.rs:19-77](), [cli/tests/integration.rs:73-85]()

### Tree Visualization

Display the hierarchical structure of manifests and ingredients:

```bash
c2patool image.jpg --tree
```

This shows the asset dependency tree with assertions and ingredients in a text-based tree format.

Sources: [cli/src/tree.rs:75-94](), [cli/tests/integration.rs:576-586]()

### Certificate Extraction

Extract the signing certificate chain:

```bash
c2patool image.jpg --certs
```

This outputs the complete certificate chain in PEM format.

Sources: [cli/src/main.rs:638-649]()

---

## Creating and Signing Manifests

### Basic Signing Workflow

```mermaid
graph LR
    subgraph "Input Files"
        Asset["Asset file<br/>(source.jpg)"]
        ManifestDef["Manifest definition<br/>(manifest.json)"]
        SignCerts["Signing credentials<br/>(cert.pem, key.pem)"]
    end
    
    subgraph "c2patool Processing"
        Parse["Parse ManifestDef"]
        BuilderCreate["Builder::from_json()"]
        SignConfig["SignConfig::from_json()"]
        AddIngredients["Add ingredients"]
        SetParent["Set parent if present"]
        CreateSigner["create_signer::from_keys()"]
        Sign["builder.sign_file()"]
    end
    
    subgraph "Output"
        SignedAsset["Signed asset<br/>(output.jpg)"]
        Sidecar["Optional sidecar<br/>(output.c2pa)"]
        Report["Validation report<br/>(JSON)"]
    end
    
    Asset --> Parse
    ManifestDef --> Parse
    SignCerts --> SignConfig
    
    Parse --> BuilderCreate
    Parse --> SignConfig
    BuilderCreate --> AddIngredients
    AddIngredients --> SetParent
    SignConfig --> CreateSigner
    SetParent --> Sign
    CreateSigner --> Sign
    
    Sign --> SignedAsset
    Sign --> Sidecar
    Sign --> Report
```

Sources: [cli/src/main.rs:684-858]()

### Manifest Definition File

Create a manifest using a JSON definition file:

```bash
c2patool source.jpg -m manifest.json -o output.jpg
```

The manifest definition file structure:

| Field | Type | Description |
|-------|------|-------------|
| `title` | string | Manifest title |
| `claim_generator` | string | Generator identifier |
| `assertions` | array | List of assertion objects |
| `ingredients` | array | Embedded ingredient definitions |
| `ingredient_paths` | array | File paths to ingredient assets |
| `alg` | string | Signing algorithm (es256, ps256, etc.) |
| `private_key` | string | Path to private key file |
| `sign_cert` | string | Path to signing certificate |
| `ta_url` | string | Timestamp authority URL |

Sources: [cli/src/main.rs:223-230](), [cli/src/signer.rs:30-43]()

**Example manifest.json**:
```json
{
  "alg": "es256",
  "private_key": "private.key",
  "sign_cert": "cert.pem",
  "ta_url": "http://timestamp.digicert.com",
  "assertions": [
    {
      "label": "c2pa.actions",
      "data": {
        "actions": [
          {
            "action": "c2pa.edited"
          }
        ]
      }
    }
  ],
  "ingredient_paths": ["parent.jpg"]
}
```

Sources: [cli/src/main.rs:703-736](), [cli/tests/integration.rs:933-944]()

### Inline Configuration

For simple cases, provide the manifest definition as a JSON string:

```bash
c2patool source.jpg -c '{"alg":"es256","private_key":"key.pem","sign_cert":"cert.pem"}' -o output.jpg
```

Sources: [cli/src/main.rs:74-75](), [cli/src/main.rs:693-696]()

### Force Overwrite

By default, c2patool refuses to overwrite existing files. Use `-f` to override:

```bash
c2patool source.jpg -m manifest.json -o output.jpg -f
```

Sources: [cli/src/main.rs:82-83](), [cli/src/main.rs:800-806]()

### In-Place Signing

Sign a file in-place by using the same path for input and output:

```bash
c2patool source.jpg -m manifest.json -o source.jpg -f
```

This uses a temporary file internally to ensure atomic updates.

Sources: [cli/src/main.rs:814-845](), [cli/tests/integration.rs:303-322]()

---

## Managing Ingredients and Parents

### Adding Parent Ingredients

Specify a parent ingredient using the `-p` flag:

```bash
c2patool new_edit.jpg -m manifest.json -p original.jpg -o signed.jpg
```

The parent can be:
- A file path to an asset (automatically creates an `Ingredient`)
- A path to a folder containing `ingredient.json`
- A path to an `ingredient.json` file directly

Sources: [cli/src/main.rs:738-742](), [cli/src/main.rs:259-278]()

### Ingredient Paths in Manifest

Alternatively, specify ingredients in the manifest definition:

```json
{
  "ingredient_paths": [
    "ingredient1.jpg",
    "folder_with_ingredient_json",
    "ingredient3.json"
  ]
}
```

Sources: [cli/src/main.rs:724-736]()

### Automatic Parent Detection

If the source file contains a manifest and no parent is explicitly specified, c2patool automatically treats the source as a parent ingredient:

```mermaid
graph TD
    CheckParent{"Parent specified<br/>with -p?"}
    CheckParent -->|Yes| UseSpecified["Use specified parent"]
    CheckParent -->|No| CheckSource{"Source has<br/>manifest?"}
    CheckSource -->|Yes| AutoParent["Set source as parent"]
    CheckSource -->|No| NoParent["No parent ingredient"]
    
    UseSpecified --> AddIngredient["builder.add_ingredient()"]
    AutoParent --> SetIsParent["ingredient.set_is_parent()"]
    SetIsParent --> AddIngredient
```

Sources: [cli/src/main.rs:746-753]()

---

## Exporting Manifest Data

### Export to Folder

Export manifest data and resources to a folder:

```bash
c2patool image.jpg -o output_folder
```

Creates:
- `manifest_store.json` - Complete manifest report
- Thumbnail images (if present)
- Resource files referenced by assertions

With `--detailed` flag, also creates:
- `detailed.json` - Low-level CBOR structure

Sources: [cli/src/main.rs:883-895](), [cli/tests/integration.rs:104-129]()

### Export Ingredient Report

Generate an ingredient representation with all resources:

```bash
c2patool image.jpg -o ingredient_folder --ingredient
```

Creates:
- `ingredient.json` - Ingredient definition
- `manifest_data` binary file (if manifest exists)
- Thumbnail and resource files

The resulting `ingredient.json` can be used as a parent in subsequent signing operations.

Sources: [cli/src/main.rs:876-881](), [cli/tests/integration.rs:192-208]()

---

## Sidecar Manifests

### Creating Sidecar Manifests

Generate a detached `.c2pa` manifest file:

```bash
c2patool source.jpg -m manifest.json -o output.jpg --sidecar
```

This creates:
- `output.jpg` - Asset without embedded manifest
- `output.c2pa` - Detached manifest file

Sources: [cli/src/main.rs:98-100](), [cli/src/main.rs:847-852]()

### Remote Manifests

Create a manifest with a remote URL reference:

```bash
c2patool source.jpg -m manifest.json -o output.jpg --remote https://example.com/manifest.c2pa
```

The asset contains only a reference to the remote manifest URL. Combine with `--sidecar` to also generate the manifest file locally.

Sources: [cli/src/main.rs:88-90](), [cli/src/main.rs:755-764]()

### Validating External Manifests

Validate an asset using a separate manifest file:

```bash
c2patool image.jpg --external_manifest manifest.c2pa
```

This overrides any embedded or remote manifest reference in the asset.

Sources: [cli/src/main.rs:92-96](), [cli/src/main.rs:587-603]()

---

## Trust Configuration

### Trust Subcommand Overview

The `trust` subcommand configures certificate trust settings for validation:

```bash
c2patool image.jpg trust [OPTIONS]
```

Trust options can be provided as:
- File paths to local PEM/config files
- URLs to remotely hosted trust configurations
- Environment variables

Sources: [cli/src/main.rs:191-204]()

### Trust Anchors

Specify root CA certificates to trust:

```bash
# From file
c2patool image.jpg trust --trust_anchors anchors.pem

# From URL
c2patool image.jpg trust --trust_anchors https://example.com/anchors.pem

# From environment variable
export C2PATOOL_TRUST_ANCHORS=/path/to/anchors.pem
c2patool image.jpg trust
```

Sources: [cli/src/main.rs:194-195](), [cli/src/main.rs:404-417](), [cli/tests/integration.rs:433-446]()

### Allowed List

Specify individual signing certificates to implicitly trust:

```bash
c2patool image.jpg trust --allowed_list allowed_certs.pem
```

Sources: [cli/src/main.rs:198-199](), [cli/src/main.rs:419-432]()

### Trust Configuration

Provide EKU (Extended Key Usage) and other trust policy settings:

```bash
c2patool image.jpg trust --trust_config store.cfg
```

Sources: [cli/src/main.rs:201-203](), [cli/src/main.rs:434-447]()

### Trust Settings Structure

```mermaid
graph TD
    TrustCmd["trust subcommand"]
    
    TrustCmd --> LoadAnchors["load_trust_resource()"]
    TrustCmd --> LoadAllowed["load_trust_resource()"]
    TrustCmd --> LoadConfig["load_trust_resource()"]
    
    LoadAnchors --> ApplyAnchors["Settings::from_toml()<br/>trust.trust_anchors"]
    LoadAllowed --> ApplyAllowed["Settings::from_toml()<br/>trust.allowed_list"]
    LoadConfig --> ApplyConfig["Settings::from_toml()<br/>trust.trust_config"]
    
    ApplyAnchors --> EnableChecks["Settings::from_toml()<br/>verify.verify_trust = true"]
    ApplyAllowed --> EnableChecks
    ApplyConfig --> EnableChecks
    
    EnableChecks --> Validate["Reader validation<br/>with trust checks"]
```

Sources: [cli/src/main.rs:398-473]()

---

## Fragmented Media Handling

### Fragmented BMFF Workflow

For fragmented MP4/MOV content (DASH, HLS), use the `fragment` subcommand:

```bash
c2patool init.mp4 -m manifest.json -o output_folder fragment --fragments_glob "segment*.m4s"
```

**Parameters**:
- Input path: Can be a glob pattern matching multiple init segments
- Output: Must be a directory (not a file)
- `--fragments_glob`: Pattern matching fragment file names (relative to init segment directory)

Sources: [cli/src/main.rs:205-220](), [cli/src/main.rs:786-795]()

### Batch Processing

Process multiple renditions at once using glob patterns:

```bash
c2patool "/renditions/**/init.mp4" -m manifest.json -o /output fragment --fragments_glob "frag_*.m4s"
```

**Important**: Quote the glob patterns to prevent shell expansion.

Sources: [cli/src/main.rs:476-520]()

### Fragment Signing Process

```mermaid
graph TD
    InitPattern["Init segment pattern<br/>(glob)"]
    FragPattern["Fragment pattern<br/>(--fragments_glob)"]
    
    InitPattern --> GlobInit["glob::glob()<br/>Find init segments"]
    GlobInit --> Loop["For each init segment"]
    
    Loop --> GetDir["init.parent()<br/>Get segment directory"]
    GetDir --> GlobFrags["glob::glob()<br/>Find fragments"]
    
    FragPattern --> GlobFrags
    
    GlobFrags --> SignFragmented["builder.sign_fragmented_files()"]
    SignFragmented --> BmffHash["Create BmffHash<br/>Merkle tree"]
    BmffHash --> WriteInit["Write signed init"]
    WriteInit --> CopyFrags["Copy fragments"]
```

Sources: [cli/src/main.rs:476-520]()

### Verifying Fragmented Content

Validate fragmented content without signing:

```bash
c2patool "init.mp4" fragment --fragments_glob "segment*.m4s"
```

This reads and validates the manifest across all fragments.

Sources: [cli/src/main.rs:522-571](), [cli/src/main.rs:901-914]()

---

## Advanced Signing Options

### External Signing Process

Use an external executable for signing operations:

```bash
c2patool source.jpg -m manifest.json -o output.jpg \
  --signer-path ./external_signer \
  --reserve-size 20000
```

**How it works**:
1. c2patool creates claim bytes and reserves space
2. Calls the external process with claim bytes on stdin
3. Expects signature bytes on stdout
4. Embeds the signature into the manifest

Sources: [cli/src/main.rs:126-149](), [cli/src/main.rs:766-782]()

### Reserve Size

When using external signers, specify the reserve size (in bytes):

```bash
--reserve-size 20000
```

Calculate as: `1024 + sign_cert.len() + (tsa_signature.len() if using TSA)`

Default is 20,000 bytes if not specified.

Sources: [cli/src/main.rs:129-149]()

### Disable Post-Sign Verification

Skip validation after signing (not recommended):

```bash
c2patool source.jpg -m manifest.json -o output.jpg --no_signing_verify
```

Sources: [cli/src/main.rs:114-116](), [cli/src/main.rs:463-471]()

---

## Settings File Configuration

### Settings File Location

Provide a settings file for SDK configuration:

```bash
c2patool image.jpg --settings /path/to/settings.toml
```

Default location: `$XDG_CONFIG_HOME/c2pa/c2pa.toml`

Environment variable: `C2PATOOL_SETTINGS`

Sources: [cli/src/main.rs:152-160](), [cli/src/main.rs:391-394]()

### Settings File Structure

The settings file uses TOML format:

```toml
[trust]
trust_anchors = """
-----BEGIN CERTIFICATE-----
...
-----END CERTIFICATE-----
"""

[verify]
verify_trust = true
verify_after_sign = true

[core]
# Additional SDK settings
```

Sources: [cli/src/main.rs:408-414](), [cli/tests/integration.rs:590-601]()

---

## Error Handling

### Common Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| `No claim found` | Asset has no C2PA manifest | Use sign mode to add a manifest |
| `File not found: {path}` | Input file doesn't exist | Check file path |
| `Unsupported file type` | File format not supported | See supported formats documentation |
| `Output type must match source type` | Different file extensions | Ensure input and output have same extension |
| `Output already exists` | Output file exists | Use `-f` flag to overwrite |
| `Prerelease claim found` | Manifest uses prerelease features | Update to release version |

Sources: [cli/src/main.rs:233-241]()

### Extension Normalization

c2patool normalizes file extensions for comparison:
- `jpeg` → `jpg`
- `tiff` → `tif`
- Case-insensitive matching

Sources: [cli/src/main.rs:243-256](), [cli/tests/integration.rs:273-286]()

---

## Environment Variables

### Signing Credentials

Provide signing credentials via environment variables:

```bash
export C2PA_PRIVATE_KEY="$(cat private.key)"
export C2PA_SIGN_CERT="$(cat cert.pem)"
export C2PA_TA_URL="http://timestamp.digicert.com"

c2patool source.jpg -c '{"alg":"es256"}' -o output.jpg
```

Sources: [cli/src/signer.rs:78-93]()

### Trust Configuration

```bash
export C2PATOOL_TRUST_ANCHORS=/path/to/anchors.pem
export C2PATOOL_ALLOWED_LIST=/path/to/allowed.pem
export C2PATOOL_TRUST_CONFIG=/path/to/config.cfg
export C2PATOOL_SETTINGS=/path/to/settings.toml
```

Sources: [cli/src/main.rs:194-203]()

### Debug Logging

Enable detailed logging:

```bash
export RUST_LOG=debug
c2patool image.jpg
```

Sources: [cli/src/main.rs:626-630]()

---

## Command Reference Summary

### Core Arguments

| Argument | Short | Type | Description |
|----------|-------|------|-------------|
| `path` | - | Required | Asset file path |
| `--manifest` | `-m` | Path | Manifest definition JSON file |
| `--output` | `-o` | Path | Output file or folder |
| `--config` | `-c` | String | Inline manifest JSON |
| `--parent` | `-p` | Path | Parent ingredient |
| `--force` | `-f` | Flag | Overwrite existing output |
| `--detailed` | `-d` | Flag | Detailed CBOR output |

Sources: [cli/src/main.rs:58-87]()

### Special Modes

| Flag | Description |
|------|-------------|
| `--info` | Display manifest statistics |
| `--tree` | Show manifest tree structure |
| `--certs` | Extract certificate chain |
| `--sidecar` | Generate .c2pa sidecar file |
| `--ingredient` | Export as ingredient |
| `--remote` | Set remote manifest URL |
| `--external_manifest` | Use external manifest for validation |

Sources: [cli/src/main.rs:88-112]()

### Advanced Options

| Option | Description |
|--------|-------------|
| `--signer_path` | External signing executable |
| `--reserve_size` | Reserve size for external signer |
| `--no_signing_verify` | Skip post-sign validation |
| `--settings` | Settings file path |

Sources: [cli/src/main.rs:114-160]()

### Subcommands

```bash
# Trust configuration
c2patool PATH trust [--trust_anchors PATH|URL] [--allowed_list PATH|URL] [--trust_config PATH|URL]

# Fragmented media
c2patool PATH -m MANIFEST -o OUTPUT fragment --fragments_glob PATTERN
```

Sources: [cli/src/main.rs:189-221]()

---

# Page: C FFI Interface

# C FFI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/library-release.yml](.github/workflows/library-release.yml)
- [.github/workflows/tier-2.yml](.github/workflows/tier-2.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [c2pa_c_ffi/CHANGELOG.md](c2pa_c_ffi/CHANGELOG.md)
- [c2pa_c_ffi/Cargo.toml](c2pa_c_ffi/Cargo.toml)
- [c2pa_c_ffi/Makefile](c2pa_c_ffi/Makefile)
- [c2pa_c_ffi/src/c_api.rs](c2pa_c_ffi/src/c_api.rs)
- [c2pa_c_ffi/src/cimpl/utils.rs](c2pa_c_ffi/src/cimpl/utils.rs)
- [c2pa_c_ffi/src/json_api.rs](c2pa_c_ffi/src/json_api.rs)
- [c2pa_c_ffi/src/lib.rs](c2pa_c_ffi/src/lib.rs)
- [c2pa_c_ffi/src/maybe_send_sync.rs](c2pa_c_ffi/src/maybe_send_sync.rs)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/Cargo.toml](cli/Cargo.toml)
- [macros/CHANGELOG.md](macros/CHANGELOG.md)
- [make_release.ps1](make_release.ps1)
- [sdk/tests/test_reader.rs](sdk/tests/test_reader.rs)

</details>



## Purpose and Scope

The C FFI (Foreign Function Interface) provides C-compatible bindings to the c2pa Rust SDK, enabling integration with C, C++, Objective-C, Swift, and other languages that can interoperate with C ABIs. This interface exposes core SDK functionality including manifest creation, validation, signing, and reading through a safe, cross-platform API.

For information about using the Rust SDK directly, see [Core SDK](#2). For command-line usage, see [Command Line Tool](#3). For detailed API function reference, see [API Reference](#4.1).

**Sources:** [c2pa_c_ffi/Cargo.toml:1-52](), [c2pa_c_ffi/src/lib.rs:1-35]()

---

## Architecture Overview

### Component Layering

```mermaid
graph TB
    subgraph "C/C++ Application Layer"
        CApp["C/C++ Application"]
    end
    
    subgraph "C FFI Interface (c2pa-c-ffi)"
        CApi["c_api.rs<br/>C Function Exports"]
        JsonApi["json_api.rs<br/>File-based JSON API"]
        Stream["C2paStream<br/>I/O Abstraction"]
        Registry["PointerRegistry<br/>Memory Tracking"]
        SignerInfo["SignerInfo<br/>Signer Config"]
    end
    
    subgraph "Rust SDK Core"
        Builder["Builder"]
        Reader["Reader"]
        Context["Context"]
        Settings["Settings"]
    end
    
    CApp -->|"c2pa_builder_new()"| CApi
    CApp -->|"c2pa_sign_file()"| JsonApi
    CApi -->|"Box::into_raw()"| Registry
    CApi --> Stream
    CApi --> SignerInfo
    CApi --> Builder
    CApi --> Reader
    CApi --> Context
    CApi --> Settings
    JsonApi --> Builder
    JsonApi --> Reader
```

**Description:** The C FFI sits between C/C++ applications and the Rust SDK core. The `c_api.rs` module exports C-compatible functions that wrap Rust types using raw pointers. The `PointerRegistry` tracks all allocated pointers to prevent memory leaks. `C2paStream` provides platform-agnostic I/O. The `json_api.rs` module offers simplified file-based operations for common use cases.

**Sources:** [c2pa_c_ffi/src/c_api.rs:1-50](), [c2pa_c_ffi/src/lib.rs:13-35](), [c2pa_c_ffi/src/json_api.rs:1-50]()

---

### Type Mapping: Rust to C

```mermaid
graph LR
    subgraph "Rust Types"
        RBuilder["Builder"]
        RReader["Reader"]
        RContext["Arc<Context>"]
        RSettings["Settings"]
    end
    
    subgraph "C Opaque Types"
        CBuilder["C2paBuilder*"]
        CReader["C2paReader*"]
        CContext["C2paContext*"]
        CSettings["C2paSettings*"]
    end
    
    subgraph "Conversion Layer"
        BoxIntoRaw["Box::into_raw()"]
        ArcIntoRaw["Arc::into_raw()"]
        Registry["PointerRegistry<br/>track_box()<br/>track_arc()"]
    end
    
    RBuilder -->|"box_tracked!()"| BoxIntoRaw
    RReader -->|"box_tracked!()"| BoxIntoRaw
    RContext -->|"track_arc()"| ArcIntoRaw
    RSettings -->|"box_tracked!()"| BoxIntoRaw
    
    BoxIntoRaw --> Registry
    ArcIntoRaw --> Registry
    
    Registry --> CBuilder
    Registry --> CReader
    Registry --> CContext
    Registry --> CSettings
```

**Description:** Rust types are converted to C-compatible opaque pointers using `Box::into_raw()` for owned types and `Arc::into_raw()` for shared types. The `PointerRegistry` tracks each pointer with its type ID and cleanup function. The `box_tracked!()` and `track_arc()` macros combine allocation and registration in one step. C code sees these as opaque `struct` pointers defined in `c2pa.h`.

**Sources:** [c2pa_c_ffi/src/c_api.rs:70-95](), [c2pa_c_ffi/src/cimpl/utils.rs:176-240]()

---

## Memory Management System

### PointerRegistry Architecture

The `PointerRegistry` implements automatic memory leak detection and type-safe pointer management:

```mermaid
graph TB
    subgraph "Allocation Flow"
        Alloc["box_tracked!(value)"]
        Track["PointerRegistry::track()"]
        Store["HashMap<usize, TypeId, CleanupFn>"]
        Return["Return *mut T to C"]
        
        Alloc --> Track
        Track --> Store
        Track --> Return
    end
    
    subgraph "Validation Flow"
        Deref["deref_or_return!(ptr)"]
        Validate["PointerRegistry::validate()"]
        TypeCheck["TypeId == expected?"]
        
        Deref --> Validate
        Validate --> TypeCheck
        TypeCheck -->|"Yes"| Safe["Safe to use"]
        TypeCheck -->|"No"| Error["CimplError::wrong_pointer_type"]
    end
    
    subgraph "Cleanup Flow"
        Free["cimpl_free(ptr)"]
        Remove["HashMap::remove(ptr)"]
        Cleanup["cleanup()"]
        Drop["Box::from_raw() or Arc::from_raw()"]
        
        Free --> Remove
        Remove --> Cleanup
        Cleanup --> Drop
    end
    
    subgraph "Leak Detection"
        Shutdown["Program Exit"]
        DropRegistry["PointerRegistry::drop()"]
        CheckLeaks["HashMap.is_empty()?"]
        WarnLeaks["⚠️  WARNING: N pointers not freed"]
        
        Shutdown --> DropRegistry
        DropRegistry --> CheckLeaks
        CheckLeaks -->|"No"| WarnLeaks
    end
```

**Description:** When Rust allocates a pointer via `box_tracked!()`, it registers the pointer address, type ID, and a cleanup closure in a global `HashMap`. Before dereferencing, macros like `deref_or_return!()` call `validate()` to ensure the pointer exists and has the correct type. When `cimpl_free()` is called, the registry removes the entry and runs the cleanup function to call `Box::from_raw()` or `Arc::from_raw()`. At program shutdown, the registry's `Drop` implementation warns about any remaining pointers, indicating memory leaks in C code.

**Sources:** [c2pa_c_ffi/src/cimpl/utils.rs:29-175](), [c2pa_c_ffi/src/cimpl/utils.rs:176-249]()

---

### Tracking Function Reference

| Function | Purpose | Cleanup Method | Use Case |
|----------|---------|----------------|----------|
| `track_box<T>()` | Track `Box<T>` pointer | `Box::from_raw()` | Single-ownership types (Builder, Reader) |
| `track_arc<T>()` | Track `Arc<T>` pointer | `Arc::from_raw()` | Shared-ownership types (Context) |
| `track_arc_mutex<T>()` | Track `Arc<Mutex<T>>` | `Arc::from_raw()` | Thread-safe mutable shared state |

**Sources:** [c2pa_c_ffi/src/cimpl/utils.rs:176-240]()

---

### Untracking Pattern

For functions that consume ownership (move pointer back from C to Rust):

```mermaid
sequenceDiagram
    participant C as C Code
    participant FFI as FFI Function
    participant Registry as PointerRegistry
    participant Rust as Rust SDK
    
    C->>FFI: c2pa_context_builder_build(builder)
    FFI->>Registry: untrack(builder_ptr, TypeId)
    Registry-->>FFI: Ok(())
    FFI->>Rust: Box::from_raw(builder_ptr)
    Rust->>Rust: builder.build()
    Rust-->>FFI: Arc<Context>
    FFI->>Registry: track_arc(context_ptr)
    FFI-->>C: C2paContext*
```

**Description:** When an FFI function takes ownership of a tracked pointer (e.g., `c2pa_context_builder_build` consumes the builder), it must call `untrack()` before `Box::from_raw()`. This prevents the registry from holding a stale entry that would cause a double-free if `cimpl_free()` were called on the consumed pointer. The pattern is: validate → untrack → take ownership → track new pointer (if any).

**Sources:** [c2pa_c_ffi/src/cimpl/utils.rs:79-115](), [c2pa_c_ffi/src/c_api.rs:430-465]()

---

## Platform Build Configuration

### Supported Target Platforms

```mermaid
graph TB
    subgraph "Desktop Platforms"
        MacUniversal["universal-apple-darwin<br/>Universal Binary"]
        MacARM["aarch64-apple-darwin<br/>Apple Silicon"]
        MacX86["x86_64-apple-darwin<br/>Intel Mac"]
        WinX86["x86_64-pc-windows-msvc<br/>Windows x64"]
        WinARM["aarch64-pc-windows-msvc<br/>Windows ARM64"]
        LinuxX86["x86_64-unknown-linux-gnu<br/>Linux x64"]
        LinuxARM["aarch64-unknown-linux-gnu<br/>Linux ARM64"]
    end
    
    subgraph "Mobile Platforms - iOS"
        IOSDevice["aarch64-apple-ios<br/>iPhone/iPad"]
        IOSSimX86["x86_64-apple-ios<br/>Simulator (Intel)"]
        IOSSimARM["aarch64-apple-ios-sim<br/>Simulator (Apple Silicon)"]
    end
    
    subgraph "Mobile Platforms - Android"
        AndroidARM64["aarch64-linux-android<br/>64-bit devices"]
        AndroidARMv7["armv7-linux-androideabi<br/>32-bit devices"]
        AndroidX86["i686-linux-android<br/>32-bit emulators"]
        AndroidX86_64["x86_64-linux-android<br/>64-bit emulators"]
    end
    
    subgraph "Web Platform"
        WASM["wasm32-unknown-emscripten<br/>Side Module (.wasm + .a)"]
    end
    
    subgraph "Build Tools"
        Cargo["cargo build"]
        Cross["cross (Android)"]
        Xcode["Xcode SDK (iOS)"]
        Emscripten["emcc (WASM)"]
    end
    
    MacUniversal --> Cargo
    MacARM --> Cargo
    MacX86 --> Cargo
    WinX86 --> Cargo
    WinARM --> Cargo
    LinuxX86 --> Cargo
    LinuxARM --> Cargo
    
    IOSDevice --> Xcode
    IOSSimX86 --> Xcode
    IOSSimARM --> Xcode
    
    AndroidARM64 --> Cross
    AndroidARMv7 --> Cross
    AndroidX86 --> Cross
    AndroidX86_64 --> Cross
    
    WASM --> Emscripten
```

**Description:** The C FFI supports 15+ platform targets across desktop, mobile, and web. Desktop targets use standard `cargo build`. Android targets require the `cross` tool which runs compilation inside Docker containers with the Android NDK. iOS targets use the Xcode SDK via `SDKROOT` environment variable. Emscripten targets compile to WebAssembly using `emcc` with threading support (`-pthread -sUSE_PTHREADS=1 -sSIDE_MODULE=1`).

**Sources:** [c2pa_c_ffi/Makefile:1-254](), [.github/workflows/library-release.yml:1-168]()

---

### Build Artifact Structure

Each platform build produces a zip file with the following structure:

| Path | Contents | Platforms |
|------|----------|-----------|
| `include/c2pa.h` | C header file with function declarations | All |
| `lib/libc2pa_c.so` | Shared library | Linux |
| `lib/libc2pa_c.dylib` | Dynamic library | macOS |
| `lib/c2pa_c.dll` | Dynamic library | Windows |
| `lib/libc2pa_c.a` | Static library | iOS, Android, WASM |
| `lib/c2pa_c.wasm` | WebAssembly side module | Emscripten only |

**Sources:** [c2pa_c_ffi/Makefile:33-68](), [.github/workflows/library-release.yml:113-165]()

---

### Platform-Specific Build Flags

```mermaid
graph LR
    subgraph "Android"
        AndroidFlags["RUSTFLAGS<br/>-C link-arg=-Wl,-z,max-page-size=16384"]
        AndroidReason["16KB page size alignment<br/>requirement"]
        AndroidFlags --> AndroidReason
    end
    
    subgraph "Emscripten"
        WasmFlags["RUSTFLAGS<br/>-C target-feature=+atomics,+bulk-memory<br/>-C link-arg=-pthread<br/>-C link-arg=-sUSE_PTHREADS=1<br/>-C link-arg=-sSIDE_MODULE=1"]
        WasmReason["Enable threading<br/>Side module for dynamic loading"]
        WasmFlags --> WasmReason
    end
    
    subgraph "iOS"
        IOSFlags["IPHONEOS_DEPLOYMENT_TARGET=15.0<br/>SDKROOT=xcrun -sdk iphoneos"]
        IOSReason["Minimum iOS version<br/>SDK path"]
        IOSFlags --> IOSReason
    end
    
    subgraph "macOS"
        MacFlags["install_name_tool -id @rpath/libc2pa_c.dylib"]
        MacReason["Set runtime search path<br/>for dynamic linking"]
        MacFlags --> MacReason
    end
```

**Description:** Android builds require 16KB page alignment for modern Android versions. Emscripten builds enable atomics and bulk-memory WebAssembly features plus pthread support to create thread-safe side modules. iOS builds specify minimum deployment target and SDK path via environment variables. macOS builds use `install_name_tool` to set the `@rpath` ID for proper dynamic library loading.

**Sources:** [c2pa_c_ffi/Makefile:21-31](), [.github/workflows/tier-2.yml:104-108](), [c2pa_c_ffi/Makefile:98-161]()

---

## C API Patterns

### Context and Settings Flow

```mermaid
sequenceDiagram
    participant App as C Application
    participant API as C API
    participant Settings as C2paSettings
    participant Builder as C2paContextBuilder
    participant Context as C2paContext
    
    App->>API: c2pa_settings_new()
    API-->>App: C2paSettings*
    
    App->>API: c2pa_settings_set_value(settings, "verify.verify_after_sign", "true")
    API->>Settings: settings.set_value(path, value)
    
    App->>API: c2pa_context_builder_new()
    API-->>App: C2paContextBuilder*
    
    App->>API: c2pa_context_builder_set_settings(builder, settings)
    API->>Builder: builder.set_settings(settings)
    
    App->>API: c2pa_context_builder_build(builder)
    API->>Builder: untrack(builder_ptr)
    API->>Builder: Box::from_raw(builder)
    API->>Context: builder.build() → Arc<Context>
    API->>Context: track_arc(context_ptr)
    API-->>App: C2paContext*
    
    Note over App,Context: Context is immutable and shareable<br/>Can be used by multiple Builder/Reader instances
```

**Description:** The pattern starts by creating mutable `C2paSettings` and `C2paContextBuilder` objects. Settings are configured via `c2pa_settings_set_value()` using dot-notation paths (e.g., `"verify.verify_after_sign"`). The builder is configured with settings, then `c2pa_context_builder_build()` consumes the builder (untracking it) and produces an immutable, shareable `Arc<Context>`. This context can then be passed to `c2pa_reader_from_context()` or `c2pa_builder_from_context()` to create configured instances.

**Sources:** [c2pa_c_ffi/src/c_api.rs:296-463](), [sdk/tests/test_reader.rs:110-148]()

---

### Stream-Based I/O

The `C2paStream` trait abstracts platform-specific I/O:

```mermaid
graph TB
    subgraph "C Application"
        CStream["Custom stream<br/>(file, memory, network)"]
        ReadCallback["read_callback(context, buffer, size)"]
        WriteCallback["write_callback(context, buffer, size)"]
        SeekCallback["seek_callback(context, offset, whence)"]
    end
    
    subgraph "C FFI Layer"
        StreamStruct["C2paStream {<br/>  context: *const (),<br/>  read: ReadCallback,<br/>  write: WriteCallback,<br/>  seek: SeekCallback<br/>}"]
    end
    
    subgraph "Rust Traits"
        ReadImpl["impl Read for C2paStream"]
        WriteImpl["impl Write for C2paStream"]
        SeekImpl["impl Seek for C2paStream"]
    end
    
    CStream --> ReadCallback
    CStream --> WriteCallback
    CStream --> SeekCallback
    ReadCallback --> StreamStruct
    WriteCallback --> StreamStruct
    SeekCallback --> StreamStruct
    StreamStruct --> ReadImpl
    StreamStruct --> WriteImpl
    StreamStruct --> SeekImpl
    
    ReadImpl -->|"used by"| ReaderAPI["Reader::from_stream()"]
    WriteImpl -->|"used by"| BuilderAPI["Builder::sign()"]
    SeekImpl -->|"used by"| Both["Both Reader and Builder"]
```

**Description:** C applications provide callback functions for read/write/seek operations along with a context pointer (e.g., `FILE*` or custom struct). The `C2paStream` struct wraps these callbacks and implements Rust's `Read`, `Write`, and `Seek` traits. This allows the Rust SDK to work with any I/O source the C application provides, whether files, memory buffers, network streams, or custom implementations.

**Sources:** [c2pa_c_ffi/src/c2pa_stream.rs:1-100]() (file not shown but referenced), [c2pa_c_ffi/src/c_api.rs:207-218]()

---

### Callback-Based Signing

```mermaid
sequenceDiagram
    participant App as C Application
    participant API as C FFI
    participant Signer as CallbackSigner
    participant SDK as C2PA SDK
    
    App->>API: c2pa_signer_create(callback, context, alg, certs, time_authority_url)
    API->>Signer: CallbackSigner::new(callback, alg, certs)
    API-->>App: C2paSigner*
    
    App->>API: c2pa_builder_new()
    API-->>App: C2paBuilder*
    
    App->>API: c2pa_builder_sign(builder, signer, format, source, dest)
    API->>SDK: builder.sign(signer, format, source, dest)
    SDK->>Signer: signer.sign(data)
    Signer->>App: callback(context, data, len, signed_bytes, signed_len)
    App-->>Signer: isize (signed_len or -1)
    Signer-->>SDK: Result<Vec<u8>>
    SDK-->>API: Result<Vec<u8>> (manifest_data)
    API-->>App: c_uchar* (manifest bytes)
```

**Description:** The application provides a `SignerCallback` function that implements the actual signing operation (e.g., using a hardware token or key management service). When `c2pa_builder_sign()` is called, the SDK invokes this callback with the data to be signed. The callback writes the signature to a pre-allocated buffer and returns the signature length, or -1 on error. This pattern allows C applications to control the signing process while the SDK handles manifest generation and embedding.

**Sources:** [c2pa_c_ffi/src/c_api.rs:203-218](), [c2pa_c_ffi/src/c_api.rs:900-1050]() (approximate location)

---

### Error Handling Pattern

All C API functions follow a consistent error handling pattern:

| Return Type | Success Value | Error Value | Error Retrieval |
|-------------|---------------|-------------|-----------------|
| `*mut T` | Non-NULL pointer | `NULL` | `c2pa_error()` |
| `c_int` | `0` | `-1` | `c2pa_error()` |
| `*mut c_char` | Non-NULL string | `NULL` or empty string | `c2pa_error()` |

**Example Flow:**
1. C calls `c2pa_builder_new()`
2. If allocation fails, returns `NULL`
3. C calls `c2pa_error()` to get error message
4. C calls `c2pa_release_string()` to free error message

**Sources:** [c2pa_c_ffi/src/c_api.rs:235-271](), [c2pa_c_ffi/src/error.rs:1-100]() (file not fully shown)

---

## Feature Flags and Conditional Compilation

The C FFI supports multiple feature configurations:

```mermaid
graph TB
    subgraph "Crypto Backends"
        OpenSSL["openssl<br/>(default)"]
        RustCrypto["rust_native_crypto"]
    end
    
    subgraph "Network Features"
        HTTP["http<br/>(reqwest blocking + async)"]
        NoHTTP["No HTTP<br/>(for WASM -Z build-std)"]
    end
    
    subgraph "I/O Features"
        FileIO["file_io<br/>(std::fs operations)"]
        StreamOnly["Stream-only<br/>(C2paStream)"]
    end
    
    subgraph "Optional Features"
        Thumbnails["add_thumbnails<br/>(image processing)"]
        PDF["pdf<br/>(PDF support)"]
    end
    
    subgraph "Platform-Specific"
        Desktop["Desktop Build<br/>openssl + http + file_io + thumbnails"]
        WASM["WASM Build<br/>rust_native_crypto (no http, no thumbnails)"]
    end
    
    OpenSSL --> Desktop
    HTTP --> Desktop
    FileIO --> Desktop
    Thumbnails --> Desktop
    
    RustCrypto --> WASM
    StreamOnly --> WASM
```

**Description:** The default feature set includes OpenSSL for cryptography, HTTP support via `reqwest`, file I/O, and thumbnail generation. For WASM builds (especially with `-Z build-std=panic_abort`), HTTP and thumbnails are disabled because `wasm-bindgen-futures` conflicts with `panic_abort`. The `rust_native_crypto` feature uses pure-Rust cryptography instead of OpenSSL, useful for platforms where OpenSSL is unavailable or undesirable.

**Sources:** [c2pa_c_ffi/Cargo.toml:20-28](), [c2pa_c_ffi/Makefile:20-21]()

---

## Build Automation

### Release Workflow

```mermaid
graph TB
    subgraph "Trigger"
        Tag["Git Tag: c2pa-v*"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Build Matrix (15 targets)"
        Desktop["Desktop<br/>Mac/Win/Linux"]
        Mobile["Mobile<br/>iOS/Android"]
        Web["Web<br/>Emscripten"]
    end
    
    subgraph "Build Process"
        Checkout["Checkout code"]
        Toolchain["Install Rust toolchain"]
        Cache["Cache dependencies"]
        Make["make release TARGET=..."]
        Zip["Create zip:<br/>c2pa-vX.Y.Z-PLATFORM.zip"]
    end
    
    subgraph "Artifacts"
        Upload["Upload to workflow artifacts"]
        Release["Create GitHub Release"]
        Attach["Attach all zips"]
    end
    
    Tag --> Desktop
    Tag --> Mobile
    Tag --> Web
    Manual --> Desktop
    Manual --> Mobile
    Manual --> Web
    
    Desktop --> Checkout
    Mobile --> Checkout
    Web --> Checkout
    
    Checkout --> Toolchain
    Toolchain --> Cache
    Cache --> Make
    Make --> Zip
    Zip --> Upload
    Upload --> Release
    Release --> Attach
```

**Description:** When a tag matching `c2pa-v*` is pushed, GitHub Actions triggers 15 parallel build jobs (one per platform). Each job installs the appropriate toolchain, caches dependencies, runs `make release` with the target platform, and creates a versioned zip file. All artifacts are uploaded to the workflow, then a release job collects them and creates a GitHub release with all platform binaries attached.

**Sources:** [.github/workflows/library-release.yml:1-168](), [.github/workflows/tier-2.yml:1-109]()

---

### Platform-Specific Build Steps

**macOS Universal Binary:**
```
1. Build aarch64-apple-darwin (Apple Silicon)
2. Build x86_64-apple-darwin (Intel)
3. Use lipo to create universal binary
4. Run install_name_tool to set @rpath
5. Generate debug symbols with dsymutil
6. Strip binary
7. Zip: include/ lib/ libc2pa_c.dylib.dSYM.zip
```

**Windows (MSVC):**
```
1. Detect Visual Studio installation via vswhere.exe
2. Run vcvars64.bat to set up MSVC environment
3. Add cl.exe and clang to PATH
4. Build with target aarch64-pc-windows-msvc or x86_64-pc-windows-msvc
5. Zip: include/ lib/ (c2pa_c.dll + c2pa_c.lib)
```

**Android (cross):**
```
1. Install cross tool (Docker-based cross-compilation)
2. Set RUSTFLAGS with 16KB page alignment
3. Use separate target directory to avoid glibc conflicts
4. cross build --target=<android-target>
5. Zip: include/ lib/ (libc2pa_c.so)
```

**iOS:**
```
1. Set SDKROOT via xcrun -sdk iphoneos|iphonesimulator
2. Set IPHONEOS_DEPLOYMENT_TARGET=15.0
3. cargo build --target=<ios-target>
4. Zip: include/ lib/ (libc2pa_c.a static library)
```

**Emscripten:**
```
1. Install Emscripten SDK (emsdk)
2. Activate latest emsdk version
3. Install Rust nightly + rust-src component
4. Set RUSTFLAGS with threading and side-module flags
5. cargo +nightly build -Z build-std=std,panic_unwind
6. Zip: include/ lib/ (libc2pa_c.a + c2pa_c.wasm)
```

**Sources:** [c2pa_c_ffi/Makefile:98-230](), [make_release.ps1:1-125](), [.github/workflows/library-release.yml:65-108]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/library-release.yml](.github/workflows/library-release.yml)
- [.github/workflows/tier-2.yml](.github/workflows/tier-2.yml)
- [c2pa_c_ffi/Makefile](c2pa_c_ffi/Makefile)
- [c2pa_c_ffi/src/c_api.rs](c2pa_c_ffi/src/c_api.rs)
- [c2pa_c_ffi/src/cimpl/utils.rs](c2pa_c_ffi/src/cimpl/utils.rs)
- [c2pa_c_ffi/src/json_api.rs](c2pa_c_ffi/src/json_api.rs)
- [c2pa_c_ffi/src/lib.rs](c2pa_c_ffi/src/lib.rs)
- [c2pa_c_ffi/src/maybe_send_sync.rs](c2pa_c_ffi/src/maybe_send_sync.rs)
- [make_release.ps1](make_release.ps1)
- [sdk/tests/test_reader.rs](sdk/tests/test_reader.rs)

</details>



This page documents the C API functions, types, and structures exposed by the `c2pa-c-ffi` library. The C API provides a complete interface to C2PA functionality for C and C++ applications, wrapping the Rust SDK with a C-compatible ABI.

For information about memory management patterns and safety guarantees, see [Memory Management](#4.2). For platform-specific build instructions, see [Platform Builds](#4.3).

## API Design

The C API is defined in [c2pa_c_ffi/src/c_api.rs]() and exposed through a generated C header file `c2pa.h` (via `cbindgen`). It follows these design principles:

- **Opaque pointers**: All SDK types are exposed as opaque pointers to prevent ABI issues
- **Error handling**: Functions return integer status codes (0 for success, -1 for error) with detailed error messages retrievable via `c2pa_error()`
- **Resource tracking**: All allocated memory is tracked via `PointerRegistry` for safe cleanup
- **Null safety**: NULL pointers are validated and return appropriate error codes

**C API to Rust SDK Type Mapping**

```mermaid
graph TB
    subgraph "C API Types"
        CContext["C2paContext*<br/>(opaque pointer)"]
        CContextBuilder["C2paContextBuilder*<br/>(opaque pointer)"]
        CSettings["C2paSettings*<br/>(opaque pointer)"]
        CReader["C2paReader*<br/>(opaque pointer)"]
        CBuilder["C2paBuilder*<br/>(opaque pointer)"]
        CSigner["C2paSigner*<br/>(opaque pointer)"]
        CStream["C2paStream*<br/>(opaque pointer)"]
    end
    
    subgraph "Rust SDK Types"
        Context["Arc&lt;Context&gt;"]
        ContextBuilder["Context"]
        Settings["Settings"]
        Reader["Reader"]
        Builder["Builder"]
        Signer["Box&lt;dyn Signer&gt;"]
        Stream["C2paStream"]
    end
    
    CContext -.->|"wraps"| Context
    CContextBuilder -.->|"wraps"| ContextBuilder
    CSettings -.->|"wraps"| Settings
    CReader -.->|"wraps"| Reader
    CBuilder -.->|"wraps"| Builder
    CSigner -.->|"wraps"| Signer
    CStream -.->|"wraps"| Stream
```

Sources: [c2pa_c_ffi/src/c_api.rs:70-95]()

## Core Types

### Context and Settings

The `C2paContext` provides shared, immutable configuration for Readers and Builders. It is built from a `C2paContextBuilder` which can be configured with `C2paSettings`.

```mermaid
graph LR
    subgraph "Context Creation Flow"
        CSettings["C2paSettings*<br/>c2pa_settings_new()"]
        CBuilder["C2paContextBuilder*<br/>c2pa_context_builder_new()"]
        CContext["C2paContext*<br/>c2pa_context_builder_build()"]
        
        CSettings -->|"c2pa_context_builder_set_settings()"| CBuilder
        CBuilder -->|"consumes builder"| CContext
    end
    
    subgraph "Direct Creation"
        Direct["c2pa_context_new()"]
        Direct -->|"default settings"| CContext
    end
    
    CContext -->|"shared by"| Reader["C2paReader*"]
    CContext -->|"shared by"| Builder["C2paBuilder*"]
```

**Key Functions:**

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `c2pa_settings_new()` | Creates a new Settings object with defaults | `C2paSettings*` or NULL |
| `c2pa_settings_update_from_string()` | Updates settings from JSON/TOML string | 0 on success, -1 on error |
| `c2pa_settings_set_value()` | Sets a specific configuration value using dot notation | 0 on success, -1 on error |
| `c2pa_context_builder_new()` | Creates a new context builder | `C2paContextBuilder*` or NULL |
| `c2pa_context_builder_set_settings()` | Configures builder with settings | 0 on success, -1 on error |
| `c2pa_context_builder_set_signer()` | Sets a signer into the builder | 0 on success, -1 on error |
| `c2pa_context_builder_build()` | Builds immutable context (consumes builder) | `C2paContext*` or NULL |
| `c2pa_context_new()` | Creates context with default settings | `C2paContext*` or NULL |

Sources: [c2pa_c_ffi/src/c_api.rs:304-543]()

### Reader

The `C2paReader` validates and extracts C2PA manifests from assets. Readers can be created from files (with `file_io` feature) or from streams.

```mermaid
graph TB
    subgraph "Reader Creation Paths"
        NewReader["c2pa_reader_new()<br/>(default context)"]
        FromContext["c2pa_reader_from_context()<br/>(shared context)"]
        FromFile["c2pa_reader_from_file()<br/>(file path)"]
        FromStream["c2pa_reader_from_stream()<br/>(format + stream)"]
        FromManifest["c2pa_reader_from_manifest_data_and_stream()<br/>(manifest bytes + stream)"]
    end
    
    subgraph "Reader Configuration"
        WithStream["c2pa_reader_with_stream()<br/>(consumes reader)"]
        WithFragment["c2pa_reader_with_fragment()<br/>(BMFF fragments)"]
        WithManifestStream["c2pa_reader_with_manifest_data_and_stream()<br/>(manifest + stream)"]
    end
    
    NewReader --> Reader["C2paReader*"]
    FromContext --> Reader
    FromFile --> Reader
    FromStream --> Reader
    FromManifest --> Reader
    
    Reader --> WithStream --> NewReader2["New C2paReader*<br/>(old reader invalid)"]
    Reader --> WithFragment --> NewReader3["New C2paReader*<br/>(old reader invalid)"]
    Reader --> WithManifestStream --> NewReader4["New C2paReader*<br/>(old reader invalid)"]
```

**Key Functions:**

| Function | Purpose | Consumes Input | Return Value |
|----------|---------|----------------|--------------|
| `c2pa_reader_new()` | Creates reader with default context | No | `C2paReader*` or NULL |
| `c2pa_reader_from_context()` | Creates reader with shared context | No | `C2paReader*` or NULL |
| `c2pa_reader_from_file()` | Creates reader from file path | No | `C2paReader*` or NULL |
| `c2pa_reader_from_stream()` | Creates reader from stream | No | `C2paReader*` or NULL |
| `c2pa_reader_with_stream()` | Configures reader with stream | Yes (reader) | New `C2paReader*` or NULL |
| `c2pa_reader_with_fragment()` | Configures reader for BMFF fragments | Yes (reader) | New `C2paReader*` or NULL |
| `c2pa_reader_json()` | Extracts manifest as JSON string | No | `char*` or NULL |
| `c2pa_reader_free()` | Frees reader (deprecated, use `c2pa_free`) | Yes | void |

Sources: [c2pa_c_ffi/src/c_api.rs:780-1041]()

### Builder

The `C2paBuilder` creates and signs C2PA manifests. Builders are configured with manifest definitions (JSON) and can embed manifests into assets or return manifest bytes for cloud storage.

```mermaid
graph TB
    subgraph "Builder Creation"
        NewBuilder["c2pa_builder_new()<br/>(default context)"]
        FromContext["c2pa_builder_from_context()<br/>(shared context)"]
        FromJSON["c2pa_builder_from_json()<br/>(manifest definition)"]
    end
    
    subgraph "Builder Configuration"
        WithIntent["c2pa_builder_with_intent()"]
        WithSource["c2pa_builder_with_digital_source_type()"]
        WithDefinition["c2pa_builder_with_definition()"]
        AddIngredient["c2pa_builder_add_ingredient()"]
        AddAction["c2pa_builder_add_action()"]
    end
    
    subgraph "Signing Operations"
        Sign["c2pa_builder_sign()<br/>(to stream)"]
        SignFile["c2pa_builder_sign_file()<br/>(file I/O)"]
    end
    
    NewBuilder --> Builder["C2paBuilder*"]
    FromContext --> Builder
    FromJSON --> Builder
    
    Builder --> WithIntent --> Builder
    Builder --> WithSource --> Builder
    Builder --> WithDefinition --> NewBuilder2["New C2paBuilder*"]
    Builder --> AddIngredient --> Builder
    Builder --> AddAction --> Builder
    
    Builder --> Sign --> ManifestBytes["Manifest bytes"]
    Builder --> SignFile --> ManifestBytes
```

**Key Functions:**

| Function | Purpose | Consumes Input | Return Value |
|----------|---------|----------------|--------------|
| `c2pa_builder_new()` | Creates builder with default context | No | `C2paBuilder*` or NULL |
| `c2pa_builder_from_context()` | Creates builder with shared context | No | `C2paBuilder*` or NULL |
| `c2pa_builder_from_json()` | Creates builder from manifest JSON | No | `C2paBuilder*` or NULL |
| `c2pa_builder_with_intent()` | Sets builder intent (Create/Edit/Update) | Yes (builder) | New `C2paBuilder*` or NULL |
| `c2pa_builder_with_digital_source_type()` | Sets digital source type | Yes (builder) | New `C2paBuilder*` or NULL |
| `c2pa_builder_with_definition()` | Updates manifest definition | Yes (builder) | New `C2paBuilder*` or NULL |
| `c2pa_builder_add_ingredient()` | Adds ingredient to manifest | No | 0 on success, -1 on error |
| `c2pa_builder_add_action()` | Adds action assertion | No | 0 on success, -1 on error |
| `c2pa_builder_sign()` | Signs manifest to stream | No | Manifest bytes or NULL |
| `c2pa_builder_sign_file()` | Signs manifest to file | No | Manifest bytes or NULL |
| `c2pa_builder_free()` | Frees builder (deprecated, use `c2pa_free`) | Yes | void |

Sources: [c2pa_c_ffi/src/c_api.rs:1043-1600]()

### Signer

The `C2paSigner` provides cryptographic signing. Signers can be created from certificate/key information or via a callback mechanism.

```mermaid
graph LR
    subgraph "Signer Creation"
        FromInfo["c2pa_signer_from_info()<br/>(cert + key + alg)"]
        FromCallback["c2pa_signer_create()<br/>(callback function)"]
    end
    
    subgraph "Signer Usage"
        SetInContext["c2pa_context_builder_set_signer()<br/>(into context)"]
        SignOp["c2pa_builder_sign()<br/>(uses context signer)"]
    end
    
    FromInfo --> Signer["C2paSigner*"]
    FromCallback --> Signer
    
    Signer --> SetInContext
    SetInContext --> SignOp
```

**Signer Info Structure:**

The `C2paSignerInfo` struct defines signing configuration:

```c
typedef struct {
    const char* alg;         // Signing algorithm (e.g., "es256", "ps256")
    const char* sign_cert;   // Public certificate chain in PEM format
    const char* private_key; // Private key in PEM format
    const char* ta_url;      // Timestamp authority URL (optional, NULL allowed)
} C2paSignerInfo;
```

**Key Functions:**

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `c2pa_signer_from_info()` | Creates signer from certificate/key info | `C2paSigner*` or NULL |
| `c2pa_signer_create()` | Creates signer with callback | `C2paSigner*` or NULL |
| `c2pa_signer_free()` | Frees signer (deprecated, use `c2pa_free`) | void |

Sources: [c2pa_c_ffi/src/c_api.rs:204-218](), [c2pa_c_ffi/src/c_api.rs:596-609]()

## Enumerations

### C2paSigningAlg

Supported signing algorithms mapped from C to Rust `SigningAlg`:

```mermaid
graph LR
    subgraph "C Enum Values"
        Es256["C2paSigningAlg::Es256"]
        Es384["C2paSigningAlg::Es384"]
        Es512["C2paSigningAlg::Es512"]
        Ps256["C2paSigningAlg::Ps256"]
        Ps384["C2paSigningAlg::Ps384"]
        Ps512["C2paSigningAlg::Ps512"]
        Ed25519["C2paSigningAlg::Ed25519"]
    end
    
    subgraph "Rust Enum Values"
        REs256["SigningAlg::Es256"]
        REs384["SigningAlg::Es384"]
        REs512["SigningAlg::Es512"]
        RPs256["SigningAlg::Ps256"]
        RPs384["SigningAlg::Ps384"]
        RPs512["SigningAlg::Ps512"]
        REd25519["SigningAlg::Ed25519"]
    end
    
    Es256 --> REs256
    Es384 --> REs384
    Es512 --> REs512
    Ps256 --> RPs256
    Ps384 --> RPs384
    Ps512 --> RPs512
    Ed25519 --> REd25519
```

Sources: [c2pa_c_ffi/src/c_api.rs:96-120]()

### C2paDigitalSourceType

Digital source types indicating the origin of content:

| C Enum Value | Meaning |
|--------------|---------|
| `Empty` | No digital source specified |
| `TrainedAlgorithmicData` | Training data for AI/ML |
| `DigitalCapture` | Captured by digital sensor (camera, microphone) |
| `ComputationalCapture` | Generated by computation (3D render, simulation) |
| `NegativeFilm` | Scanned from film negative |
| `PositiveFilm` | Scanned from film positive/slide |
| `Print` | Scanned from physical print |
| `HumanEdits` | Created/edited by human |
| `CompositeWithTrainedAlgorithmicMedia` | Composite including AI-generated content |
| `AlgorithmicallyEnhanced` | Enhanced by algorithms |
| `DigitalCreation` | Created digitally |
| `DataDrivenMedia` | Generated from data |
| `TrainedAlgorithmicMedia` | Generated by trained AI model |
| `AlgorithmicMedia` | Generated by algorithm |
| `ScreenCapture` | Screen recording/screenshot |
| `VirtualRecording` | Recorded in virtual environment |
| `Composite` | Composite of multiple sources |
| `CompositeCapture` | Composite of captured sources |
| `CompositeSynthetic` | Composite of synthetic sources |

Sources: [c2pa_c_ffi/src/c_api.rs:122-182]()

### C2paBuilderIntent

Specifies the intent when creating a manifest:

| Intent | Description | Parent Ingredient Required |
|--------|-------------|---------------------------|
| `Create` | New digital creation | No (must not have parent) |
| `Edit` | Edit of existing asset | Yes (auto-generated if missing) |
| `Update` | Non-editorial update | Yes (exactly one parent, no content changes) |

Sources: [c2pa_c_ffi/src/c_api.rs:184-201]()

## Global Functions

### Version and Error Handling

```mermaid
graph LR
    subgraph "Error Flow"
        APICall["C API Function"]
        SetError["CimplError::set_last()"]
        GetError["c2pa_error()"]
        ClearError["Error cleared by next call"]
    end
    
    APICall -->|"on error"| SetError
    SetError --> GetError
    GetError --> ClearError
```

**Functions:**

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `c2pa_version()` | Returns version string | `char*` (must free) |
| `c2pa_error()` | Returns last error message | `char*` (must free) |
| `c2pa_error_set_last()` | Sets error message (for callbacks) | 0 on success, -1 on error |

Sources: [c2pa_c_ffi/src/c_api.rs:236-271]()

### Settings Management

Legacy thread-local settings (deprecated in favor of Context):

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `c2pa_load_settings()` | Loads thread-local settings from string | 0 on success, -1 on error |

Sources: [c2pa_c_ffi/src/c_api.rs:273-293]()

### Memory Management

```mermaid
graph TB
    subgraph "Allocation"
        Create["C API allocates<br/>(box_tracked! macro)"]
        Track["PointerRegistry::track()"]
        Create --> Track
    end
    
    subgraph "Usage"
        Track --> CCode["C code uses pointer"]
    end
    
    subgraph "Deallocation"
        CCode --> Free["c2pa_free(ptr)"]
        Free --> Cleanup["PointerRegistry::free()<br/>(runs cleanup function)"]
    end
    
    subgraph "Error Cases"
        DoubleUse["Double free attempt"]
        WrongType["Wrong type"]
        Untracked["Untracked pointer"]
        
        DoubleUse --> Error["-1 returned"]
        WrongType --> Error
        Untracked --> Error
    end
```

**Universal Free Function:**

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `c2pa_free()` | Frees any tracked pointer | 0 on success, -1 on error |
| `c2pa_release_string()` | Legacy, use `c2pa_free()` | void |
| `c2pa_string_free()` | Legacy, use `c2pa_free()` | void |
| `c2pa_reader_free()` | Legacy, use `c2pa_free()` | void |
| `c2pa_builder_free()` | Legacy, use `c2pa_free()` | void |
| `c2pa_signer_free()` | Legacy, use `c2pa_free()` | void |
| `c2pa_free_string_array()` | Frees array of strings | void |

The recommended approach is to use `c2pa_free()` for all allocations. It validates pointer types and provides error codes.

Sources: [c2pa_c_ffi/src/c_api.rs:647-754]()

## Stream I/O

The `C2paStream` structure provides an abstraction for asset I/O without requiring file system access. This enables the C API to work with in-memory buffers, network streams, or custom I/O implementations.

**Stream Structure:**

```c
typedef struct {
    void* context;                    // User-provided context
    C2paReadCallback read;            // Read function pointer
    C2paSeekCallback seek;            // Seek function pointer  
    C2paWriteCallback write;          // Write function pointer (optional)
    size_t (*len_fn)(void* context);  // Length function pointer (optional)
} C2paStream;
```

**Callback Signatures:**

```c
typedef size_t (*C2paReadCallback)(void* context, uint8_t* buffer, size_t len);
typedef int64_t (*C2paSeekCallback)(void* context, int64_t offset, int whence);
typedef size_t (*C2paWriteCallback)(void* context, const uint8_t* buffer, size_t len);
```

Sources: [c2pa_c_ffi/src/c2pa_stream.rs]()

## Complete Reader Workflow

```mermaid
graph TB
    Start["Application Start"]
    
    subgraph "1. Create Context (Optional)"
        Settings["settings = c2pa_settings_new()"]
        ConfigSettings["c2pa_settings_set_value(settings, path, value)"]
        ContextBuilder["builder = c2pa_context_builder_new()"]
        SetSettings["c2pa_context_builder_set_settings(builder, settings)"]
        BuildContext["context = c2pa_context_builder_build(builder)"]
        
        Settings --> ConfigSettings
        ConfigSettings --> ContextBuilder
        ContextBuilder --> SetSettings
        SetSettings --> BuildContext
    end
    
    subgraph "2. Create Reader"
        CreateReader["reader = c2pa_reader_from_context(context)"]
        ConfigStream["stream = create_stream()"]
        WithStream["reader = c2pa_reader_with_stream(reader, format, stream)"]
        
        CreateReader --> ConfigStream
        ConfigStream --> WithStream
    end
    
    subgraph "3. Extract Data"
        GetJSON["json = c2pa_reader_json(reader)"]
        UseJSON["Process JSON manifest"]
        
        WithStream --> GetJSON
        GetJSON --> UseJSON
    end
    
    subgraph "4. Cleanup"
        FreeJSON["c2pa_free(json)"]
        FreeReader["c2pa_free(reader)"]
        FreeContext["c2pa_free(context)"]
        FreeSettings["c2pa_free(settings)"]
        
        UseJSON --> FreeJSON
        FreeJSON --> FreeReader
        FreeReader --> FreeContext
        FreeContext --> FreeSettings
    end
    
    Start --> Settings
    FreeSettings --> End["Application End"]
```

Sources: [c2pa_c_ffi/src/c_api.rs:780-1041]()

## Complete Builder Workflow

```mermaid
graph TB
    Start["Application Start"]
    
    subgraph "1. Create Context with Signer"
        ContextBuilder["builder = c2pa_context_builder_new()"]
        CreateSigner["signer = c2pa_signer_from_info(&signer_info)"]
        SetSigner["c2pa_context_builder_set_signer(builder, signer)"]
        BuildContext["context = c2pa_context_builder_build(builder)"]
        
        ContextBuilder --> CreateSigner
        CreateSigner --> SetSigner
        SetSigner --> BuildContext
    end
    
    subgraph "2. Create and Configure Builder"
        FromJSON["builder = c2pa_builder_from_json(manifest_json)"]
        FromContext["builder = c2pa_builder_from_context(context)"]
        AddIngredient["c2pa_builder_add_ingredient(builder, ingredient_json)"]
        AddAction["c2pa_builder_add_action(builder, action_json)"]
        
        FromJSON --> AddIngredient
        FromContext --> AddAction
    end
    
    subgraph "3. Sign Asset"
        CreateStreams["source_stream = create_stream()<br/>dest_stream = create_stream()"]
        Sign["manifest_bytes = c2pa_builder_sign(<br/>  builder, format,<br/>  source_stream, dest_stream)"]
        
        AddIngredient --> CreateStreams
        AddAction --> CreateStreams
        CreateStreams --> Sign
    end
    
    subgraph "4. Cleanup"
        FreeManifest["c2pa_free(manifest_bytes)"]
        FreeBuilder["c2pa_free(builder)"]
        FreeContext["c2pa_free(context)"]
        
        Sign --> FreeManifest
        FreeManifest --> FreeBuilder
        FreeBuilder --> FreeContext
    end
    
    Start --> ContextBuilder
    FreeContext --> End["Application End"]
```

Sources: [c2pa_c_ffi/src/c_api.rs:1043-1600]()

## Function Call Validation

All C API functions follow a consistent validation pattern:

```mermaid
graph TB
    Entry["C Function Called"]
    
    subgraph "Parameter Validation"
        CheckNull["Check NULL pointers<br/>(cstr_or_return_null! macro)"]
        CheckType["Validate pointer type<br/>(deref_or_return_null! macro)"]
        CheckBuffer["Validate buffer sizes<br/>(bytes_or_return_null! macro)"]
    end
    
    subgraph "Execution"
        CallRust["Call Rust SDK function"]
        CheckResult["Check Result<br/>(ok_or_return_null! macro)"]
    end
    
    subgraph "Return"
        Success["Return value<br/>(tracked pointer)"]
        ErrorSet["Set error via CimplError::set_last()"]
        ErrorReturn["Return NULL or -1"]
    end
    
    Entry --> CheckNull
    CheckNull -->|"NULL found"| ErrorSet
    CheckNull -->|"valid"| CheckType
    CheckType -->|"wrong type"| ErrorSet
    CheckType -->|"valid"| CheckBuffer
    CheckBuffer -->|"invalid"| ErrorSet
    CheckBuffer -->|"valid"| CallRust
    
    CallRust --> CheckResult
    CheckResult -->|"Ok"| Success
    CheckResult -->|"Err"| ErrorSet
    ErrorSet --> ErrorReturn
```

Sources: [c2pa_c_ffi/src/cimpl/macros.rs]()

## Advanced Features

### File I/O (Optional Feature)

When compiled with the `file_io` feature, additional convenience functions are available:

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `c2pa_read_file()` | Reads manifest from file path | JSON string or NULL |
| `c2pa_read_ingredient_file()` | Reads ingredient from file path | JSON string or NULL |
| `c2pa_sign_file()` | Signs file with manifest | Empty string or NULL |

Sources: [c2pa_c_ffi/src/c_api.rs:554-645]()

### Async Validation

The C API performs automatic CAWG (Coalition for Content Provenance and Authenticity Working Group) post-validation asynchronously using a Tokio runtime:

```mermaid
graph LR
    ReadOp["Reader Creation"]
    SyncValidate["Synchronous COSE<br/>validation"]
    PostValidate["post_validate()<br/>(async runtime)"]
    CAWGCheck["CawgValidator::validate()<br/>(identity checks)"]
    Return["Return validated Reader"]
    
    ReadOp --> SyncValidate
    SyncValidate --> PostValidate
    PostValidate --> CAWGCheck
    CAWGCheck --> Return
```

The runtime is created per validation operation and uses either `new_current_thread()` (WASM) or `new_multi_thread()` (native platforms).

Sources: [c2pa_c_ffi/src/c_api.rs:756-778]()

### Callback Signer

The `C2paSigner` can be created with a callback function for external signing implementations:

```c
typedef isize (*SignerCallback)(
    const void* context,
    const uint8_t* data,
    size_t len,
    uint8_t* signed_bytes,
    size_t signed_len
);
```

The callback receives data to sign and must write the signature to `signed_bytes` buffer, returning the number of bytes written or -1 on error.

Sources: [c2pa_c_ffi/src/c_api.rs:208-218]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/library-release.yml](.github/workflows/library-release.yml)
- [.github/workflows/tier-2.yml](.github/workflows/tier-2.yml)
- [c2pa_c_ffi/Makefile](c2pa_c_ffi/Makefile)
- [c2pa_c_ffi/src/c_api.rs](c2pa_c_ffi/src/c_api.rs)
- [c2pa_c_ffi/src/cimpl/utils.rs](c2pa_c_ffi/src/cimpl/utils.rs)
- [c2pa_c_ffi/src/json_api.rs](c2pa_c_ffi/src/json_api.rs)
- [c2pa_c_ffi/src/lib.rs](c2pa_c_ffi/src/lib.rs)
- [c2pa_c_ffi/src/maybe_send_sync.rs](c2pa_c_ffi/src/maybe_send_sync.rs)
- [make_release.ps1](make_release.ps1)
- [sdk/tests/test_reader.rs](sdk/tests/test_reader.rs)

</details>



This page documents the memory management system used in the C FFI bindings to ensure safe allocation, tracking, and deallocation of Rust objects exposed to C code. This system prevents common FFI memory safety issues including double-frees, use-after-free, and memory leaks.

For information about the C API functions themselves, see [API Reference](#4.1). For platform-specific build considerations, see [Platform Builds](#4.3).

---

## Overview

The C FFI layer manages memory across the Rust/C boundary using a **pointer registry system** that tracks every allocation with its type information and cleanup function. This enables:

- **Type-safe validation**: Pointers are validated against their expected type before use
- **Universal freeing**: A single `c2pa_free()` function works for all pointer types
- **Double-free prevention**: Tracked pointers can only be freed once
- **Automatic leak detection**: Unfreed pointers are reported at program shutdown
- **Safe ownership transfer**: Explicit untracking when Rust reclaims ownership

The system is implemented primarily in [c2pa_c_ffi/src/cimpl/utils.rs]() with macros defined in [c2pa_c_ffi/src/cimpl/macros.rs]() and used throughout [c2pa_c_ffi/src/c_api.rs]().

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:1-594](), [c2pa_c_ffi/src/c_api.rs:1-100](), [c2pa_c_ffi/src/lib.rs:13-35]()

---

## Pointer Registry Architecture

### Core Components

```mermaid
graph TB
    subgraph "Rust FFI Layer"
        Registry["PointerRegistry<br/>(Global Singleton)"]
        Tracked["HashMap&lt;usize, (TypeId, CleanupFn)&gt;<br/>Protected by Mutex"]
        Registry --> Tracked
    end
    
    subgraph "Allocation Functions"
        BoxTracked["box_tracked! macro<br/>Allocates and tracks Box&lt;T&gt;"]
        TrackBox["track_box(ptr)<br/>Tracks existing Box pointer"]
        TrackArc["track_arc(ptr)<br/>Tracks Arc&lt;T&gt; pointer"]
        TrackArcMutex["track_arc_mutex(ptr)<br/>Tracks Arc&lt;Mutex&lt;T&gt;&gt;"]
        ToCString["to_c_string(s)<br/>Converts String to tracked *c_char"]
        ToCBytes["to_c_bytes(vec)<br/>Converts Vec&lt;u8&gt; to tracked *c_uchar"]
    end
    
    subgraph "Validation Functions"
        Validate["validate_pointer&lt;T&gt;(ptr)<br/>Checks type and tracking"]
        Untrack["untrack_pointer&lt;T&gt;(ptr)<br/>Removes from registry"]
    end
    
    subgraph "Free Function"
        CimplFree["cimpl_free(ptr)<br/>Universal free function"]
        C2paFree["c2pa_free(ptr)<br/>C API wrapper"]
    end
    
    BoxTracked -->|"registers"| Registry
    TrackBox -->|"registers"| Registry
    TrackArc -->|"registers"| Registry
    TrackArcMutex -->|"registers"| Registry
    ToCString -->|"registers"| Registry
    ToCBytes -->|"registers"| Registry
    
    Validate -->|"queries"| Registry
    Untrack -->|"removes from"| Registry
    CimplFree -->|"removes and runs cleanup"| Registry
    C2paFree --> CimplFree
    
    subgraph "C Code"
        CCode["C Application"]
    end
    
    CCode -->|"calls"| C2paFree
    CCode -->|"receives"| BoxTracked
```

**PointerRegistry Structure**

The `PointerRegistry` maintains a thread-safe mapping of pointer addresses to their metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `tracked` | `Mutex<HashMap<usize, (TypeId, CleanupFn)>>` | Maps pointer address to (type ID, cleanup function) |

Each tracked pointer stores:
- **TypeId**: Runtime type information for validation
- **CleanupFn**: Closure that knows how to properly deallocate the pointer (e.g., `Box::from_raw`, `Arc::from_raw`)

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:33-48](), [c2pa_c_ffi/src/cimpl/utils.rs:169-173]()

---

### Tracking Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Allocated: "box_tracked! or track_*"
    Allocated --> Tracked: "Registry records (ptr, TypeId, cleanup)"
    
    Tracked --> Validated: "validate_pointer()"
    Validated --> Tracked: "Validation passes"
    Validated --> Error: "Wrong type / not tracked"
    
    Tracked --> Untracked: "untrack_pointer()<br/>(ownership transfer)"
    Untracked --> RustOwned: "Box::from_raw()"
    RustOwned --> Dropped: "Rust drops value"
    
    Tracked --> Freed: "cimpl_free()<br/>(C initiates)"
    Freed --> CleanupRun: "cleanup() called"
    CleanupRun --> [*]
    
    Error --> [*]
    Dropped --> [*]
    
    note right of Tracked
        Pointer is in registry
        C code can use it
        cimpl_free() will work
    end note
    
    note right of Untracked
        Pointer removed from registry
        cimpl_free() will fail
        Rust owns the value
    end note
```

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:50-136](), [c2pa_c_ffi/src/cimpl/utils.rs:191-240]()

---

## Allocation and Tracking

### Box-Based Allocation

Most C API functions return `Box<T>`-wrapped pointers tracked using the `box_tracked!` macro:

```mermaid
graph LR
    Value["Rust Value<br/>(e.g., C2paReader)"]
    Box["Box::new(value)"]
    Raw["Box::into_raw(box)<br/>*mut T"]
    Track["track_box(ptr)<br/>Registers in PointerRegistry"]
    Return["Return to C<br/>*mut T"]
    
    Value --> Box
    Box --> Raw
    Raw --> Track
    Track --> Return
    
    subgraph "Cleanup Function Stored"
        Cleanup["move || unsafe {<br/>  drop(Box::from_raw(ptr))<br/>}"]
    end
    
    Track -.->|"stores"| Cleanup
```

**Example Usage**:
```rust
// From c2pa_c_ffi/src/c_api.rs:790-792
#[no_mangle]
pub unsafe extern "C" fn c2pa_reader_new() -> *mut C2paReader {
    box_tracked!(C2paReader::from_context(Context::default()))
}
```

The `box_tracked!` macro expands to:
1. Allocate: `Box::new(value)`
2. Convert to raw pointer: `Box::into_raw(box)`
3. Track: `track_box(ptr)` which registers it in the global `PointerRegistry`
4. Return the raw pointer to C

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:180-198](), [c2pa_c_ffi/src/c_api.rs:790-792]()

---

### Arc-Based Allocation

Shared contexts and other reference-counted types use `Arc` tracking:

```mermaid
graph LR
    Context["Context::new()"]
    Shared["context.into_shared()<br/>Arc&lt;Context&gt;"]
    Raw["Arc::into_raw(arc)<br/>*mut Context"]
    Track["track_arc(ptr)"]
    Return["Return to C<br/>*mut C2paContext"]
    
    Context --> Shared
    Shared --> Raw
    Raw --> Track
    Track --> Return
    
    subgraph "Cleanup Function"
        Cleanup["move || unsafe {<br/>  drop(Arc::from_raw(ptr))<br/>}"]
    end
    
    Track -.->|"stores"| Cleanup
```

**Example Usage**:
```rust
// From c2pa_c_ffi/src/c_api.rs:541-543
pub unsafe extern "C" fn c2pa_context_new() -> *mut C2paContext {
    box_tracked!(Context::new().into_shared())
}
```

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:200-219](), [c2pa_c_ffi/src/c_api.rs:541-543]()

---

### String and Byte Array Allocation

Special tracking functions handle common C data types:

| Function | Input | Output | Cleanup Method |
|----------|-------|--------|----------------|
| `to_c_string(String)` | Rust `String` | `*mut c_char` | `CString::from_raw()` |
| `to_c_bytes(Vec<u8>)` | Rust `Vec<u8>` | `*const c_uchar` | `Box::from_raw(slice)` |

**String Conversion**:
```rust
// From c2pa_c_ffi/src/cimpl/utils.rs:431-448
pub fn to_c_string(s: String) -> *mut std::os::raw::c_char {
    match CString::new(s) {
        Ok(c_str) => {
            let ptr = c_str.into_raw();
            // Track with CString cleanup function
            get_registry().track(ptr as usize, TypeId::of::<CString>(), 
                Box::new(move || unsafe {
                    drop(CString::from_raw(ptr as *mut std::os::raw::c_char))
                }));
            ptr
        }
        Err(_) => std::ptr::null_mut(),
    }
}
```

**Byte Array Conversion**:
```rust
// From c2pa_c_ffi/src/cimpl/utils.rs:464-486
pub fn to_c_bytes(bytes: Vec<u8>) -> *const c_uchar {
    let len = bytes.len();
    if len == 0 {
        return std::ptr::null();
    }
    let ptr = Box::into_raw(bytes.into_boxed_slice()) as *const c_uchar;
    // Track with Box<[u8]> cleanup function
    get_registry().track(ptr as usize, TypeId::of::<Box<[u8]>>(),
        Box::new(move || unsafe {
            drop(Box::from_raw(std::ptr::slice_from_raw_parts_mut(
                ptr as *mut u8, len)))
        }));
    ptr
}
```

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:419-486]()

---

## Pointer Validation

Before dereferencing any pointer received from C, the FFI layer validates it using the registry:

### Validation Process

```mermaid
graph TD
    Start["Pointer received from C"]
    NullCheck{"ptr == NULL?"}
    TrackedCheck{"ptr in registry?"}
    TypeCheck{"TypeId matches<br/>expected type?"}
    Success["Return Ok(())"]
    ErrorNull["Error: NullParameter"]
    ErrorUntracked["Error: UntrackedPointer"]
    ErrorWrongType["Error: WrongPointerType"]
    
    Start --> NullCheck
    NullCheck -->|"Yes"| ErrorNull
    NullCheck -->|"No"| TrackedCheck
    TrackedCheck -->|"No"| ErrorUntracked
    TrackedCheck -->|"Yes"| TypeCheck
    TypeCheck -->|"No"| ErrorWrongType
    TypeCheck -->|"Yes"| Success
    
    ErrorNull --> SetError["CimplError::set_last()"]
    ErrorUntracked --> SetError
    ErrorWrongType --> SetError
    SetError --> Return["Return to C with error code"]
```

**Validation Implementation**:
```rust
// From c2pa_c_ffi/src/cimpl/utils.rs:60-75
pub fn validate(&self, ptr: usize, expected_type: TypeId) -> Result<(), Error> {
    if ptr == 0 {
        return Err(Error::from(CimplError::null_parameter("pointer")));
    }
    
    let tracked = self.tracked.lock()
        .map_err(|_| Error::from(CimplError::mutex_poisoned()))?;
    match tracked.get(&ptr) {
        Some((actual_type, _)) if *actual_type == expected_type => Ok(()),
        Some(_) => Err(Error::from(CimplError::wrong_pointer_type(ptr as u64))),
        None => Err(Error::from(CimplError::untracked_pointer(ptr as u64))),
    }
}
```

**Usage in API Functions**:

FFI functions use validation macros that automatically check pointers and return errors:

```rust
// From c2pa_c_ffi/src/c_api.rs:458-463
pub unsafe extern "C" fn c2pa_context_builder_set_settings(
    builder: *mut C2paContextBuilder,
    settings: *mut C2paSettings,
) -> c_int {
    let builder = deref_mut_or_return_int!(builder, C2paContextBuilder);
    let settings = deref_or_return_int!(settings, C2paSettings);
    // ... use validated references
}
```

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:60-75](), [c2pa_c_ffi/src/cimpl/utils.rs:242-245]()

---

## Ownership Transfer and Untracking

### When Ownership Returns to Rust

Some FFI functions **consume** pointers by taking ownership back into Rust. This requires untracking the pointer **before** calling `Box::from_raw()` to prevent the registry from holding a stale entry:

```mermaid
sequenceDiagram
    participant C as C Code
    participant FFI as FFI Function
    participant Registry as PointerRegistry
    participant Rust as Rust Code
    
    C->>FFI: c2pa_context_builder_build(builder_ptr)
    Note over FFI: Validate inputs first
    FFI->>Registry: untrack_pointer(builder_ptr)
    Registry-->>FFI: Ok(())
    Note over Registry: Pointer removed from tracking
    FFI->>FFI: Box::from_raw(builder_ptr)
    Note over FFI: Rust now owns the value
    FFI->>Rust: consume builder, create context
    Rust-->>FFI: Arc<Context>
    FFI->>Registry: track_arc(context_ptr)
    Registry-->>FFI: Ok(())
    FFI-->>C: Return context_ptr
    Note over C: Old builder_ptr is INVALID<br/>New context_ptr is tracked
```

**Example: Builder Consumption**:
```rust
// From c2pa_c_ffi/src/c_api.rs:514-520
pub unsafe extern "C" fn c2pa_context_builder_build(
    builder: *mut C2paContextBuilder,
) -> *mut C2paContext {
    // Untrack BEFORE taking ownership
    untrack_or_return_null!(builder, C2paContextBuilder);
    let context = Box::from_raw(builder);
    // Builder is consumed, return new Arc<Context>
    box_tracked!((*context).into_shared())
}
```

**Why Untracking is Critical**:

1. **Without untracking**: Registry holds a stale entry. If C calls `c2pa_free(builder_ptr)` later, it would run the cleanup function on already-dropped memory → **double-free crash**

2. **With untracking**: Registry has no entry. If C calls `c2pa_free(builder_ptr)`, it returns an error → **safe failure**

3. **At shutdown**: Leak detector won't falsely report the consumed pointer as a leak

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:77-114](), [c2pa_c_ffi/src/c_api.rs:514-520](), [c2pa_c_ffi/src/c_api.rs:484-496]()

---

### Untracking Pattern

Functions that consume tracked pointers follow this pattern:

```mermaid
graph TD
    Receive["FFI function receives<br/>tracked pointer"]
    ValidateInputs["Validate other inputs first<br/>(strings, other pointers)"]
    Untrack["untrack_or_return_*!<br/>Remove from registry"]
    TakeOwnership["Box::from_raw(ptr)"]
    Consume["Consume value<br/>(move into builder, convert, etc.)"]
    CreateNew["Create new return value"]
    TrackNew["box_tracked!<br/>Register new pointer"]
    ReturnNew["Return new pointer to C"]
    
    Receive --> ValidateInputs
    ValidateInputs -->|"All valid"| Untrack
    ValidateInputs -->|"Invalid"| ErrorReturn["Return error<br/>(ptr still tracked)"]
    Untrack --> TakeOwnership
    TakeOwnership --> Consume
    Consume --> CreateNew
    CreateNew --> TrackNew
    TrackNew --> ReturnNew
    
    style Untrack fill:#f9f,stroke:#333
    style TakeOwnership fill:#f9f,stroke:#333
```

**Common Consumption Scenarios**:

| Function | Consumes | Produces | Untracking Line |
|----------|----------|----------|-----------------|
| `c2pa_context_builder_build()` | `C2paContextBuilder` | `C2paContext` | [c2pa_c_ffi/src/c_api.rs:517]() |
| `c2pa_context_builder_set_signer()` | `C2paSigner` | Modified builder | [c2pa_c_ffi/src/c_api.rs:491]() |
| `c2pa_reader_with_stream()` | `C2paReader` | New `C2paReader` | [c2pa_c_ffi/src/c_api.rs:864]() |
| `c2pa_reader_with_fragment()` | `C2paReader` | New `C2paReader` | [c2pa_c_ffi/src/c_api.rs:950]() |

**Sources**: [c2pa_c_ffi/src/c_api.rs:484-520](), [c2pa_c_ffi/src/c_api.rs:854-869](), [c2pa_c_ffi/src/c_api.rs:938-955]()

---

## Deallocation

### Universal Free Function

The `cimpl_free()` function can free **any** tracked pointer, regardless of its underlying type or wrapper (Box, Arc, CString, etc.):

```mermaid
graph TD
    CCall["C calls c2pa_free(ptr)"]
    Wrapper["c2pa_free() wrapper<br/>(for C API)"]
    CimplFree["cimpl_free(ptr)"]
    NullCheck{"ptr == NULL?"}
    LookupPtr["Lookup ptr in registry"]
    Found{"Found?"}
    RemoveEntry["Remove (TypeId, cleanup) from map"]
    ReleaseLock["Release mutex lock"]
    RunCleanup["Execute cleanup()"]
    Success["Return 0"]
    SafeReturn["Return 0<br/>(NULL is safe)"]
    ErrorReturn["Set CimplError::UntrackedPointer<br/>Return -1"]
    
    CCall --> Wrapper
    Wrapper --> CimplFree
    CimplFree --> NullCheck
    NullCheck -->|"Yes"| SafeReturn
    NullCheck -->|"No"| LookupPtr
    LookupPtr --> Found
    Found -->|"No"| ErrorReturn
    Found -->|"Yes"| RemoveEntry
    RemoveEntry --> ReleaseLock
    ReleaseLock --> RunCleanup
    RunCleanup --> Success
    
    subgraph "Cleanup Examples"
        CleanupBox["Box::from_raw(ptr)"]
        CleanupArc["Arc::from_raw(ptr)"]
        CleanupCStr["CString::from_raw(ptr)"]
    end
    
    RunCleanup -.->|"might be"| CleanupBox
    RunCleanup -.->|"might be"| CleanupArc
    RunCleanup -.->|"might be"| CleanupCStr
    
    style RunCleanup fill:#f9f,stroke:#333
```

**Implementation**:
```rust
// From c2pa_c_ffi/src/cimpl/utils.rs:116-135
pub fn free(&self, ptr: usize) -> Result<(), Error> {
    if ptr == 0 {
        return Ok(()); // NULL is always safe
    }
    
    let mut cleanup = {
        let mut tracked = self.tracked.lock()
            .map_err(|_| Error::from(CimplError::mutex_poisoned()))?;
        match tracked.remove(&ptr) {
            Some((_, cleanup)) => cleanup,
            None => return Err(Error::from(CimplError::untracked_pointer(ptr as u64))),
        }
    }; // Release lock before cleanup
    
    cleanup(); // Run the cleanup function
    Ok(())
}
```

**C API Wrapper**:
```rust
// From c2pa_c_ffi/src/c_api.rs:710-713
#[no_mangle]
pub unsafe extern "C" fn c2pa_free(ptr: *const c_void) -> c_int {
    cimpl_free!(ptr as *mut c_void)
}
```

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:116-135](), [c2pa_c_ffi/src/cimpl/utils.rs:319-345](), [c2pa_c_ffi/src/c_api.rs:710-713]()

---

### Memory Safety Guarantees

| Scenario | Behavior | Return Value |
|----------|----------|--------------|
| Free NULL pointer | Safe no-op | `0` (success) |
| Free tracked pointer (first time) | Run cleanup, remove from registry | `0` (success) |
| Free same pointer twice | Error, no cleanup runs | `-1` (error) |
| Free untracked pointer | Error, no action | `-1` (error) |
| Free wrong type cast | Prevented by tracking (caught earlier) | N/A |

**Double-Free Prevention Example**:
```c
C2paReader* reader = c2pa_reader_new();
char* json = c2pa_reader_json(reader);

c2pa_free(json);   // Returns 0 (success)
c2pa_free(json);   // Returns -1 (error: untracked pointer)
c2pa_free(reader); // Returns 0 (success)
```

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:319-345]()

---

## Leak Detection

### Automatic Shutdown Reporting

The `PointerRegistry` implements `Drop` to detect memory leaks at program shutdown:

```mermaid
graph TD
    Shutdown["Program shutdown initiated"]
    RegistryDrop["PointerRegistry::drop() called"]
    LockRegistry["Lock tracked HashMap"]
    CheckEmpty{"tracked.is_empty()?"}
    NoLeaks["Silent shutdown"]
    ReportLeaks["Print warning to stderr:<br/>⚠️ WARNING: N pointer(s) not freed"]
    Details["List each pointer address<br/>and type information"]
    
    Shutdown --> RegistryDrop
    RegistryDrop --> LockRegistry
    LockRegistry --> CheckEmpty
    CheckEmpty -->|"Yes"| NoLeaks
    CheckEmpty -->|"No"| ReportLeaks
    ReportLeaks --> Details
    
    style ReportLeaks fill:#fcc,stroke:#333
```

**Implementation**:
```rust
// From c2pa_c_ffi/src/cimpl/utils.rs:154-166
impl Drop for PointerRegistry {
    fn drop(&mut self) {
        let tracked = self.tracked.lock().unwrap_or_else(|e| e.into_inner());
        if !tracked.is_empty() {
            eprintln!(
                "\n⚠️  WARNING: {} pointer(s) were not freed at shutdown!",
                tracked.len()
            );
            eprintln!("This indicates C code did not properly free all allocated pointers.");
            eprintln!("Each pointer should be freed exactly once with cimpl_free().\n");
        }
    }
}
```

**Example Output**:
```
⚠️  WARNING: 3 pointer(s) were not freed at shutdown!
This indicates C code did not properly free all allocated pointers.
Each pointer should be freed exactly once with cimpl_free().
```

**When Leak Detection Runs**:
- All builds (debug, release, test)
- At program exit, even on abnormal termination
- Works in all platforms including WASM

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:138-166]()

---

## Buffer Safety

### Size Validation

The FFI layer validates buffer sizes to prevent integer overflow and pointer arithmetic issues:

```mermaid
graph TD
    ReceiveBuffer["Receive buffer:<br/>(ptr, len)"]
    CheckNull{"ptr == NULL?"}
    CheckZero{"len == 0?"}
    CheckMax{"len > isize::MAX?"}
    CheckWrap{"ptr + len < ptr?<br/>(address wraparound)"}
    CreateSlice["std::slice::from_raw_parts"]
    ErrorNull["Error: NullParameter"]
    ErrorSize["Error: InvalidBufferSize"]
    
    ReceiveBuffer --> CheckNull
    CheckNull -->|"Yes"| ErrorNull
    CheckNull -->|"No"| CheckZero
    CheckZero -->|"Yes"| ErrorSize
    CheckZero -->|"No"| CheckMax
    CheckMax -->|"Yes"| ErrorSize
    CheckMax -->|"No"| CheckWrap
    CheckWrap -->|"Yes"| ErrorSize
    CheckWrap -->|"No"| CreateSlice
    
    style CheckMax fill:#fcc,stroke:#333
    style CheckWrap fill:#fcc,stroke:#333
```

**Implementation**:
```rust
// From c2pa_c_ffi/src/cimpl/utils.rs:366-381
pub unsafe fn is_safe_buffer_size(size: usize, ptr: *const c_uchar) -> bool {
    // Combined checks for early return
    if size == 0 || size > isize::MAX as usize {
        return false;
    }
    
    // Check if buffer would extend beyond address space
    if !ptr.is_null() {
        let end_ptr = ptr.add(size);
        if end_ptr < ptr {
            return false; // Wrapped around
        }
    }
    
    true
}
```

**Safe Slice Creation**:
```rust
// From c2pa_c_ffi/src/cimpl/utils.rs:400-416
pub unsafe fn safe_slice_from_raw_parts(
    ptr: *const c_uchar,
    len: usize,
    param_name: &str,
) -> Result<&[u8], Error> {
    if ptr.is_null() {
        return Err(Error::from(CimplError::null_parameter(param_name)));
    }
    
    if !is_safe_buffer_size(len, ptr) {
        return Err(Error::from(CimplError::invalid_buffer_size(len, param_name)));
    }
    
    Ok(std::slice::from_raw_parts(ptr, len))
}
```

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:351-416](), [c2pa_c_ffi/src/c_api.rs:42-68]()

---

## Platform-Specific Considerations

### WASM Compatibility

The memory management system handles platform differences through conditional traits:

```mermaid
graph TD
    subgraph "Standard Platforms"
        SendSync["Pointers must be:<br/>Send + Sync"]
        ThreadSafe["Thread-safe registry<br/>using Mutex"]
    end
    
    subgraph "WASM Platform"
        NoSendSync["MaybeSend/MaybeSync traits<br/>(no-op on wasm32)"]
        SingleThread["Single-threaded execution"]
    end
    
    Registry["PointerRegistry"]
    Cleanup["CleanupFn = Box&lt;dyn FnMut() + Send&gt;"]
    
    Registry --> ThreadSafe
    Registry --> SingleThread
    Cleanup --> SendSync
    Cleanup --> NoSendSync
    
    ThreadSafe -.->|"cfg(not(target_arch = wasm32))"| SendSync
    SingleThread -.->|"cfg(target_arch = wasm32)"| NoSendSync
```

**Conditional Trait Definitions**:
```rust
// From c2pa_c_ffi/src/maybe_send_sync.rs:8-30
#[cfg(not(target_arch = "wasm32"))]
pub trait MaybeSend: Send {}

#[cfg(target_arch = "wasm32")]
pub trait MaybeSend {}

#[cfg(not(target_arch = "wasm32"))]
impl<T: Send + ?Sized> MaybeSend for T {}

#[cfg(target_arch = "wasm32")]
impl<T: ?Sized> MaybeSend for T {}
```

**Impact on Memory Management**:
- **Non-WASM**: All pointers and cleanup functions must be `Send` for thread safety
- **WASM**: Single-threaded execution removes `Send` requirement
- **Both**: Same tracking and validation logic, different trait bounds

**Sources**: [c2pa_c_ffi/src/maybe_send_sync.rs:1-36](), [c2pa_c_ffi/src/cimpl/utils.rs:28-34]()

---

### Mobile and Embedded Platforms

Android builds require special linker flags for 16KB page alignment:

```makefile
# From c2pa_c_ffi/Makefile:30-31
# Android 16KB page size alignment requirement
ANDROID_LINKER_FLAGS = -C link-arg=-Wl,-z,max-page-size=16384
```

This is set in the build environment:
```makefile
# From c2pa_c_ffi/Makefile:164-167
release-android-arm64:
    $(CROSS_INSTALL_RUSTFLAGS) cargo install cross --git https://github.com/cross-rs/cross
    RUSTFLAGS="$${RUSTFLAGS} $(ANDROID_LINKER_FLAGS)" cross build --target=aarch64-linux-android $(CARGO_BUILD_FLAGS)
```

**Impact**: Ensures proper memory alignment for Android's larger page sizes, preventing crashes on devices with 16KB pages.

**Sources**: [c2pa_c_ffi/Makefile:30-167](), [.github/workflows/library-release.yml:59-63]()

---

## Memory Management Macros

The FFI layer provides convenience macros that combine allocation, validation, and error handling:

### Allocation Macros

| Macro | Purpose | Example |
|-------|---------|---------|
| `box_tracked!($expr)` | Allocate and track `Box<T>` | `box_tracked!(Reader::new())` |
| `arc_tracked!($expr)` | Allocate and track `Arc<T>` | `arc_tracked!(Context::new())` |

### Validation Macros

| Macro | Purpose | Returns on Error |
|-------|---------|------------------|
| `deref_or_return_null!($ptr, $type)` | Validate and deref, return NULL on error | `std::ptr::null_mut()` |
| `deref_or_return_int!($ptr, $type)` | Validate and deref, return -1 on error | `-1` |
| `deref_mut_or_return_null!($ptr, $type)` | Validate and deref mutably | `std::ptr::null_mut()` |
| `deref_mut_or_return_int!($ptr, $type)` | Validate and deref mutably | `-1` |

### Ownership Transfer Macros

| Macro | Purpose | Returns on Error |
|-------|---------|------------------|
| `untrack_or_return_null!($ptr, $type)` | Untrack pointer, return NULL on error | `std::ptr::null_mut()` |
| `untrack_or_return_int!($ptr, $type)` | Untrack pointer, return -1 on error | `-1` |

### String Handling Macros

| Macro | Purpose |
|-------|---------|
| `cstr_or_return_null!($ptr)` | Convert `*const c_char` to `&str`, return NULL on error |
| `cstr_or_return_int!($ptr)` | Convert `*const c_char` to `&str`, return -1 on error |
| `cstr_option!($ptr)` | Convert to `Option<String>` |

### Byte Buffer Macros

| Macro | Purpose |
|-------|---------|
| `bytes_or_return_null!($ptr, $len, $name)` | Create safe slice, return NULL on error |
| `bytes_or_return_int!($ptr, $len, $name)` | Create safe slice, return -1 on error |

**Usage Pattern**:
```rust
// From c2pa_c_ffi/src/c_api.rs:898-906
pub unsafe extern "C" fn c2pa_reader_with_manifest_data_and_stream(
    reader: *mut C2paReader,
    format: *const c_char,
    stream: *mut C2paStream,
    manifest_data: *const c_uchar,
    manifest_size: usize,
) -> *mut C2paReader {
    let format = cstr_or_return_null!(format);
    let stream = deref_mut_or_return_null!(stream, C2paStream);
    let manifest_bytes = bytes_or_return_null!(manifest_data, manifest_size, "manifest_data");
    
    untrack_or_return_null!(reader, C2paReader);
    let reader = Box::from_raw(reader);
    // ... use validated inputs
}
```

**Sources**: [c2pa_c_ffi/src/cimpl/macros.rs]() (referenced but not in provided files), [c2pa_c_ffi/src/c_api.rs:34-40]()

---

## Best Practices

### For FFI Function Authors

1. **Always validate before untracking**: Check other parameters first so the original pointer stays tracked if validation fails
   ```rust
   // ✅ Correct: validate streams first
   let stream = deref_mut_or_return_null!(stream, C2paStream);
   untrack_or_return_null!(reader, C2paReader);
   
   // ❌ Wrong: untrack before validation
   untrack_or_return_null!(reader, C2paReader);
   let stream = deref_mut_or_return_null!(stream, C2paStream); // If this fails, reader is untracked!
   ```

2. **Use `box_tracked!` for new allocations**: Automatically handles tracking
   ```rust
   // ✅ Correct: automatic tracking
   box_tracked!(Context::new())
   
   // ❌ Verbose: manual tracking
   track_box(Box::into_raw(Box::new(Context::new())))
   ```

3. **Document ownership transfer**: Use clear comments when functions consume pointers
   ```rust
   /// Builds an immutable context from the builder.
   /// The builder is consumed and becomes INVALID after this call.
   pub unsafe extern "C" fn c2pa_context_builder_build(...)
   ```

### For C Code Authors

1. **Always check return values**: Both for allocations and `c2pa_free()`
   ```c
   C2paReader* reader = c2pa_reader_new();
   if (reader == NULL) {
       // Handle allocation failure
       char* error = c2pa_error();
       fprintf(stderr, "Error: %s\n", error);
       c2pa_free(error);
       return -1;
   }
   ```

2. **Free everything exactly once**: Every allocation requires exactly one `c2pa_free()`
   ```c
   char* json = c2pa_reader_json(reader);
   // Use json...
   c2pa_free(json);  // Required
   c2pa_free(reader); // Required
   ```

3. **Don't use consumed pointers**: After passing to consuming functions, pointers are INVALID
   ```c
   C2paContextBuilder* builder = c2pa_context_builder_new();
   C2paContext* ctx = c2pa_context_builder_build(builder);
   // builder is now INVALID - do not use or free it
   c2pa_free(ctx); // Only free the new context
   ```

4. **Check for errors on free**: Production code should handle free errors
   ```c
   if (c2pa_free(ptr) != 0) {
       char* error = c2pa_error();
       // Log or handle the error
       c2pa_free(error);
   }
   ```

**Sources**: [c2pa_c_ffi/src/c_api.rs:417-430](), [c2pa_c_ffi/src/c_api.rs:697-709]()

---

## Testing Memory Safety

The codebase includes comprehensive tests for memory management:

### Test Coverage

```mermaid
graph TD
    subgraph "Allocation Tests"
        TestAlloc["test_to_c_string_basic<br/>test_to_c_bytes_basic"]
    end
    
    subgraph "Double-Free Tests"
        TestDoubleFree["test_allocation_tracking_double_free_string"]
    end
    
    subgraph "Untracking Tests"
        TestUntrack["test_untrack_pointer_removes_from_registry<br/>test_untrack_wrong_type_fails<br/>test_untrack_null_pointer_fails"]
    end
    
    subgraph "Error Cases"
        TestErrors["test_to_c_string_with_null_byte<br/>test_untrack_unregistered_pointer_fails"]
    end
    
    TestAlloc --> Validates["Validates:<br/>- Successful allocation<br/>- Non-null pointers<br/>- Proper cleanup"]
    TestDoubleFree --> Validates2["Validates:<br/>- First free succeeds (0)<br/>- Second free fails (-1)<br/>- Error set correctly"]
    TestUntrack --> Validates3["Validates:<br/>- Untracking removes entry<br/>- Subsequent free fails<br/>- Type checking works"]
    TestErrors --> Validates4["Validates:<br/>- Null handling<br/>- Invalid inputs<br/>- Error propagation"]
```

**Key Test Cases**:
```rust
// From c2pa_c_ffi/src/cimpl/utils.rs:492-508
#[test]
fn test_allocation_tracking_double_free_string() {
    let c_string = to_c_string("test".to_string());
    assert!(!c_string.is_null());
    
    let result1 = cimpl_free(c_string as *mut std::ffi::c_void);
    assert_eq!(result1, 0); // First free succeeds
    
    let result2 = cimpl_free(c_string as *mut std::ffi::c_void);
    assert_eq!(result2, -1); // Second free fails
}
```

**Sources**: [c2pa_c_ffi/src/cimpl/utils.rs:488-593]()

---

## Error Handling

All memory management errors are reported through the `CimplError` system:

### Error Types

| Error Type | When It Occurs | Example |
|------------|----------------|---------|
| `NullParameter` | NULL pointer passed to function | `validate_pointer(NULL)` |
| `UntrackedPointer` | Pointer not in registry | `cimpl_free(untracked_ptr)` |
| `WrongPointerType` | Type mismatch during validation | `validate_pointer::<u64>(i32_ptr)` |
| `InvalidBufferSize` | Buffer size exceeds limits | `len > isize::MAX` |
| `MutexPoisoned` | Registry lock poisoned | Panic in cleanup function |

### Error Retrieval in C

```c
// Error handling pattern
C2paReader* reader = c2pa_reader_from_file("nonexistent.jpg");
if (reader == NULL) {
    char* error_msg = c2pa_error();
    fprintf(stderr, "Failed to read file: %s\n", error_msg);
    c2pa_free(error_msg);
    return -1;
}
```

**Error Storage**:
- Thread-local storage using `std::thread_local!`
- Automatically set by validation macros
- Retrieved with `c2pa_error()` function
- Must be freed after use

**Sources**: [c2pa_c_ffi/src/error.rs]() (referenced), [c2pa_c_ffi/src/c_api.rs:247-255]()

---

# Page: Platform Builds

# Platform Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/beta-preflight.yml](.github/workflows/beta-preflight.yml)
- [.github/workflows/library-release.yml](.github/workflows/library-release.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tier-1a.yml](.github/workflows/tier-1a.yml)
- [.github/workflows/tier-1b.yml](.github/workflows/tier-1b.yml)
- [.github/workflows/tier-2.yml](.github/workflows/tier-2.yml)
- [c2pa_c_ffi/Makefile](c2pa_c_ffi/Makefile)
- [c2pa_c_ffi/src/c_api.rs](c2pa_c_ffi/src/c_api.rs)
- [c2pa_c_ffi/src/cimpl/utils.rs](c2pa_c_ffi/src/cimpl/utils.rs)
- [c2pa_c_ffi/src/json_api.rs](c2pa_c_ffi/src/json_api.rs)
- [c2pa_c_ffi/src/lib.rs](c2pa_c_ffi/src/lib.rs)
- [c2pa_c_ffi/src/maybe_send_sync.rs](c2pa_c_ffi/src/maybe_send_sync.rs)
- [docs/support-tiers.md](docs/support-tiers.md)
- [make_release.ps1](make_release.ps1)
- [sdk/tests/test_reader.rs](sdk/tests/test_reader.rs)

</details>



This document explains how to build the C2PA C FFI library (`c2pa-c-ffi`) for different platforms and how to integrate the resulting binaries into your applications. For information about the C API itself, see [API Reference](#4.1). For information about memory management patterns, see [Memory Management](#4.2).

## Purpose and Scope

The `c2pa-c-ffi` crate compiles to native libraries for 15+ platform targets across desktop, mobile, and web environments. This page documents:

- Supported platform targets and their tier classifications
- Build procedures using the Makefile and GitHub Actions
- Platform-specific compiler flags and toolchain requirements
- Integration instructions for consuming the built artifacts

## Supported Platform Matrix

The C FFI supports three tiers of platform configurations, as defined in [docs/support-tiers.md:87-118]():

```mermaid
graph TB
    subgraph "Tier 1A - Every Commit"
        T1A_Ubuntu["Ubuntu x86_64<br/>x86_64-unknown-linux-gnu"]
        T1A_WinArm["Windows ARM64<br/>aarch64-pc-windows-msvc"]
    end
    
    subgraph "Tier 1B - Release Labels"
        T1B_Ubuntu["Ubuntu x86_64 MSRV<br/>x86_64-unknown-linux-gnu"]
        T1B_UbuntuArm["Ubuntu ARM64<br/>aarch64-unknown-linux-gnu"]
        T1B_Mac["macOS Universal<br/>universal-apple-darwin"]
        T1B_Win["Windows x86_64<br/>x86_64-pc-windows-msvc"]
    end
    
    subgraph "Tier 2 - Release Only"
        T2_iOS["iOS<br/>aarch64-apple-ios<br/>x86_64-apple-ios<br/>aarch64-apple-ios-sim"]
        T2_Android["Android<br/>aarch64-linux-android<br/>armv7-linux-androideabi<br/>i686-linux-android<br/>x86_64-linux-android"]
        T2_WASM["Emscripten WASM<br/>wasm32-unknown-emscripten"]
    end
    
    T1A_Ubuntu -.->|"on every commit"| CI1A[Tier 1A CI]
    T1A_WinArm -.->|"on every commit"| CI1A
    
    T1B_Ubuntu -.->|"on release labels"| CI1B[Tier 1B CI]
    T1B_UbuntuArm -.->|"on release labels"| CI1B
    T1B_Mac -.->|"on release labels"| CI1B
    T1B_Win -.->|"on release labels"| CI1B
    
    T2_iOS -.->|"on release only"| CI2[Tier 2 CI]
    T2_Android -.->|"on release only"| CI2
    T2_WASM -.->|"on release only"| CI2
    
    CI2 -->|"artifacts"| Release[GitHub Release]
```

**Sources:** [docs/support-tiers.md:108-118](), [.github/workflows/library-release.yml:16-46]()

### Feature Flags by Platform

All Tier 2 builds use a restricted feature set optimized for their environments:

| Feature | Desktop | iOS/Android | Emscripten |
|---------|---------|-------------|------------|
| `rust_native_crypto` | ✓ | ✓ | ✓ |
| `file_io` | ✓ | ✓ | ✓ |
| `http` | ✓ | ✓ | - |
| `add_thumbnails` | ✓ | ✓ | - |

**Sources:** [c2pa_c_ffi/Makefile:20-21]()

## Build System Architecture

```mermaid
graph LR
    subgraph "Build Entry Points"
        Make["Makefile"]
        PS1["make_release.ps1"]
        GHA["GitHub Actions"]
    end
    
    subgraph "Build Tools"
        Cargo["cargo build"]
        Cross["cross (Docker)"]
        Emcc["emcc (Emscripten)"]
        Xcode["Xcode SDK"]
    end
    
    subgraph "Outputs"
        SO[".so (Linux)"]
        DYLIB[".dylib (macOS)"]
        DLL[".dll (Windows)"]
        A[".a (Static iOS/Android)"]
        WASM[".wasm + .a (Emscripten)"]
    end
    
    subgraph "Packaging"
        ZIP["ZIP archives"]
        Header["c2pa.h (cbindgen)"]
    end
    
    Make -->|"Linux/macOS"| Cargo
    Make -->|"Android"| Cross
    Make -->|"iOS"| Xcode
    Make -->|"Emscripten"| Emcc
    PS1 -->|"Windows"| Cargo
    GHA -->|"orchestrates"| Make
    GHA -->|"orchestrates"| PS1
    
    Cargo --> SO
    Cargo --> DYLIB
    Cargo --> DLL
    Cargo --> A
    Cross --> A
    Xcode --> A
    Emcc --> WASM
    
    SO --> ZIP
    DYLIB --> ZIP
    DLL --> ZIP
    A --> ZIP
    WASM --> ZIP
    Header --> ZIP
```

**Sources:** [c2pa_c_ffi/Makefile:1-254](), [make_release.ps1:1-125](), [.github/workflows/library-release.yml:1-168]()

The build system consists of:

1. **Makefile** - Main build orchestrator for Unix platforms, defines targets for each platform triple
2. **make_release.ps1** - PowerShell script for Windows builds with MSVC setup
3. **GitHub Actions** - Automated release pipeline that invokes the above on multiple runners

### Makefile Target Pattern

Each platform has a corresponding make target following the pattern `release-{os}-{arch}`:

```make
release-mac-universal: release-mac-arm release-mac-x86
	rm -rf $(TARGET_DIR)/universal-apple-darwin
	mkdir -p $(TARGET_DIR)/universal-apple-darwin/release
	lipo -create -output $(TARGET_DIR)/universal-apple-darwin/release/libc2pa_c.dylib ...
```

**Sources:** [c2pa_c_ffi/Makefile:112-127]()

## Desktop Platform Builds

### macOS Builds

macOS produces three build variants:

| Target | Architecture | Min OS | Runner |
|--------|--------------|--------|--------|
| `aarch64-apple-darwin` | Apple Silicon | 11.1 | macos-latest |
| `x86_64-apple-darwin` | Intel | 10.15 | macos-latest |
| `universal-apple-darwin` | Universal | 11.1 | macos-latest |

```mermaid
graph LR
    ARM["release-mac-arm<br/>aarch64-apple-darwin"]
    X86["release-mac-x86<br/>x86_64-apple-darwin"]
    Universal["release-mac-universal"]
    
    ARM -->|"cargo build<br/>MACOSX_DEPLOYMENT_TARGET=11.1"| ARM_LIB["libc2pa_c.dylib<br/>(ARM64)"]
    X86 -->|"cargo build<br/>MACOSX_DEPLOYMENT_TARGET=10.15"| X86_LIB["libc2pa_c.dylib<br/>(x86_64)"]
    
    ARM_LIB --> Lipo["lipo -create"]
    X86_LIB --> Lipo
    Lipo --> Universal_LIB["libc2pa_c.dylib<br/>(Universal)"]
    
    Universal_LIB -->|"install_name_tool<br/>-id @rpath/libc2pa_c.dylib"| RPath["Install Name Fixed"]
    RPath -->|"strip -x"| Stripped["Symbols Stripped"]
    Stripped -->|"dsymutil"| DSYM["Debug Symbols<br/>libc2pa_c.dylib.dSYM"]
```

**Sources:** [c2pa_c_ffi/Makefile:98-127]()

The universal build process:

1. Builds ARM64 binary with `MACOSX_DEPLOYMENT_TARGET=11.1`
2. Builds x86_64 binary with `MACOSX_DEPLOYMENT_TARGET=10.15`
3. Combines with `lipo -create` into a universal binary
4. Fixes install name with `install_name_tool -id @rpath/libc2pa_c.dylib`
5. Extracts debug symbols with `dsymutil`
6. Strips release binary with `strip -x`

**Sources:** [c2pa_c_ffi/Makefile:98-127]()

### Windows Builds

Windows builds use the MSVC toolchain with Clang support:

| Target | Architecture | Toolchain | Runner |
|--------|--------------|-----------|--------|
| `x86_64-pc-windows-msvc` | x64 | MSVC + Clang | windows-latest |
| `aarch64-pc-windows-msvc` | ARM64 | MSVC + Clang | windows-11-arm |

```mermaid
graph TB
    PS1["make_release.ps1"]
    
    PS1 -->|"Detect arch"| Arch{Architecture?}
    Arch -->|"env:TARGET_ARCH<br/>or CPU detection"| ArchSet["$arch = x86_64 | aarch64"]
    
    ArchSet --> VSWhere["vswhere.exe<br/>Locate Visual Studio"]
    VSWhere --> VCVars["vcvars64.bat<br/>Setup MSVC environment"]
    
    VCVars --> Tools["Add to PATH:<br/>- MSVC (cl.exe, link.exe)<br/>- LLVM/Clang"]
    
    Tools --> Build["cargo build<br/>--target=$arch-pc-windows-msvc<br/>--release<br/>--no-default-features<br/>--features rust_native_crypto,file_io,http,add_thumbnails"]
    
    Build --> Artifacts["target/$arch-pc-windows-msvc/release/<br/>- c2pa_c.dll<br/>- c2pa_c.lib<br/>- c2pa.h"]
    
    Artifacts --> Package["Compress-Archive<br/>c2pa-v{version}-{platform}.zip"]
```

**Sources:** [make_release.ps1:1-125]()

The Windows build script [make_release.ps1:1-125]():

1. Detects or reads `TARGET_ARCH` environment variable
2. Locates Visual Studio installation with `vswhere.exe`
3. Runs `vcvars64.bat` to set up MSVC environment
4. Adds MSVC and LLVM/Clang to PATH
5. Builds with `cargo build --target=...`
6. Packages DLL, import library, and header into ZIP

**Sources:** [make_release.ps1:1-125]()

### Linux Builds

Linux builds support both glibc (standard) and musl (static) variants:

| Target | Architecture | Libc | Runner |
|--------|--------------|------|--------|
| `x86_64-unknown-linux-gnu` | x64 | glibc | ubuntu-latest |
| `aarch64-unknown-linux-gnu` | ARM64 | glibc | ubuntu-latest + cross |

The ARM64 build uses cross-compilation:

```bash
sudo apt-get install -y gcc-aarch64-linux-gnu libc6-dev-arm64-cross
CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=aarch64-linux-gnu-gcc \
  cargo build --target=aarch64-unknown-linux-gnu $(CARGO_BUILD_FLAGS)
```

**Sources:** [c2pa_c_ffi/Makefile:133-137]()

## Mobile Platform Builds

### iOS Builds

iOS requires three separate targets for devices and simulators:

| Target | Architecture | Environment | SDK |
|--------|--------------|-------------|-----|
| `aarch64-apple-ios` | ARM64 | Physical devices | iphoneos |
| `x86_64-apple-ios` | x64 | Intel Mac simulators | iphonesimulator |
| `aarch64-apple-ios-sim` | ARM64 | Apple Silicon Mac simulators | iphonesimulator |

```mermaid
graph TB
    subgraph "iOS Physical Devices"
        Device["aarch64-apple-ios"]
        Device -->|"SDKROOT=$(xcrun -sdk iphoneos)<br/>IPHONEOS_DEPLOYMENT_TARGET=15.0"| DeviceBuild["cargo build --target=aarch64-apple-ios"]
        DeviceBuild --> DeviceLib["libc2pa_c.a<br/>(static library)"]
    end
    
    subgraph "iOS Simulators"
        SimX86["x86_64-apple-ios"]
        SimARM["aarch64-apple-ios-sim"]
        
        SimX86 -->|"SDKROOT=$(xcrun -sdk iphonesimulator)"| SimX86Build["cargo build"]
        SimARM -->|"SDKROOT=$(xcrun -sdk iphonesimulator)"| SimARMBuild["cargo build"]
        
        SimX86Build --> SimX86Lib["libc2pa_c.a<br/>(Intel sim)"]
        SimARMBuild --> SimARMLib["libc2pa_c.a<br/>(ARM sim)"]
    end
    
    DeviceLib --> ZIP["c2pa-v{version}-aarch64-apple-ios.zip"]
    SimX86Lib --> ZIP2["c2pa-v{version}-x86_64-apple-ios.zip"]
    SimARMLib --> ZIP3["c2pa-v{version}-aarch64-apple-ios-sim.zip"]
```

**Sources:** [c2pa_c_ffi/Makefile:140-161]()

The iOS build process [c2pa_c_ffi/Makefile:140-161]():

1. Uses `xcrun -sdk iphoneos` or `iphonesimulator` to locate SDK paths
2. Sets `SDKROOT` to the appropriate SDK path
3. Sets `IPHONEOS_DEPLOYMENT_TARGET=15.0` (minimum iOS version)
4. Builds static libraries (`.a`) since iOS doesn't support dynamic linking for third-party code
5. Packages each target separately

**Sources:** [c2pa_c_ffi/Makefile:140-161]()

### Android Builds

Android builds use the `cross` tool with Docker containers to provide the NDK toolchain:

| Target | Architecture | API Level | Notes |
|--------|--------------|-----------|-------|
| `aarch64-linux-android` | ARM64 | 21+ | Modern devices |
| `armv7-linux-androideabi` | ARMv7 | 16+ | Legacy 32-bit |
| `i686-linux-android` | x86 | 16+ | Emulator |
| `x86_64-linux-android` | x64 | 21+ | Emulator |

```mermaid
graph TB
    subgraph "Android Cross-Compilation"
        Install["cargo install cross<br/>--git https://github.com/cross-rs/cross"]
        
        Install --> Build["cross build<br/>--target={android-target}<br/>$(CARGO_BUILD_FLAGS)"]
        
        Build --> Flags["RUSTFLAGS:<br/>-C link-arg=-Wl,-z,max-page-size=16384"]
        
        Flags --> Docker["Docker container with:<br/>- Android NDK<br/>- Clang toolchain<br/>- Target sysroot"]
        
        Docker --> Output["libc2pa_c.so<br/>(shared library)"]
    end
    
    Output --> Separate["target-${{TARGET}}<br/>(separate directory)"]
    Separate --> Package["c2pa-v{version}-{target}.zip"]
```

**Sources:** [c2pa_c_ffi/Makefile:164-185](), [.github/workflows/library-release.yml:59-62]()

Critical Android-specific configurations:

1. **16KB Page Size Alignment** - Required for newer Android versions:
   ```make
   ANDROID_LINKER_FLAGS = -C link-arg=-Wl,-z,max-page-size=16384
   ```
   **Sources:** [c2pa_c_ffi/Makefile:31]()

2. **Separate Target Directory** - Prevents glibc version mismatches:
   ```yaml
   CARGO_TARGET_DIR: ${{ github.workspace }}/target-${{ matrix.target }}
   ```
   This avoids build script conflicts when cross-compiling. **Sources:** [.github/workflows/library-release.yml:59-62]()

3. **Cross Installation Workaround** - Clears RUSTFLAGS to avoid static-mut-refs warning:
   ```make
   CROSS_INSTALL_RUSTFLAGS = RUSTFLAGS=""
   ```
   **Sources:** [c2pa_c_ffi/Makefile:26-28]()

## Web Platform Builds

### Emscripten/WASM

The Emscripten target produces a WASM side module for use in web environments:

```mermaid
graph TB
    subgraph "Emscripten Setup"
        Clone["git clone<br/>emscripten-core/emsdk"]
        Install["./emsdk install latest<br/>./emsdk activate latest"]
        Clone --> Install
        Install --> Env["source ./emsdk_env.sh"]
    end
    
    subgraph "Rust Nightly Setup"
        RustNightly["rustup install nightly<br/>rustup component add rust-src<br/>rustup target add wasm32-unknown-emscripten"]
    end
    
    subgraph "Build Configuration"
        Flags["RUSTFLAGS:<br/>-C target-feature=+atomics,+bulk-memory<br/>-C link-arg=-pthread<br/>-C link-arg=-sUSE_PTHREADS=1<br/>-C link-arg=-sSIDE_MODULE=1<br/>-C link-arg=-flto"]
    end
    
    Env --> Build["cargo +nightly build<br/>-Z build-std=std,panic_unwind<br/>--target=wasm32-unknown-emscripten<br/>--release<br/>--no-default-features<br/>--features rust_native_crypto"]
    RustNightly --> Build
    Flags --> Build
    
    Build --> Output["target/wasm32-unknown-emscripten/release/<br/>- c2pa_c.wasm (side module)<br/>- libc2pa_c.a (static archive)"]
```

**Sources:** [c2pa_c_ffi/Makefile:187-190](), [.github/workflows/library-release.yml:65-78](), [.github/workflows/tier-2.yml:104-108]()

Key Emscripten build features:

1. **Nightly Rust Required** - Uses unstable `-Z build-std` flag to rebuild std library
2. **SIDE_MODULE=1** - Creates a dynamically loadable WASM module (not a standalone app)
3. **pthread Support** - Enables `+atomics` and `-pthread` for multi-threading
4. **LTO Optimization** - Uses `-flto` for link-time optimization
5. **Restricted Features** - Only `rust_native_crypto` feature, no `http` or `add_thumbnails`

**Sources:** [c2pa_c_ffi/Makefile:20](), [.github/workflows/tier-2.yml:106]()

## Build Artifacts and Packaging

### Artifact Structure

Each platform build produces a ZIP archive with this structure:

```
c2pa-v{version}-{target}.zip
├── include/
│   └── c2pa.h         # C header file (generated by cbindgen)
└── lib/
    └── libc2pa_c.*    # Platform-specific library
```

The library extension varies by platform:
- `.so` - Linux shared library
- `.dylib` - macOS dynamic library  
- `.dll` + `.lib` - Windows DLL and import library
- `.a` - iOS/Android static library
- `.wasm` + `.a` - Emscripten WASM module and static archive

**Sources:** [c2pa_c_ffi/Makefile:33-51](), [c2pa_c_ffi/Makefile:53-68]()

### Version Extraction

The build system extracts the version number from the generated header file:

```bash
VERSION=$(grep '^// Version:' target/.../release/c2pa.h | sed 's/^\/\/ Version: //')
```

This version is embedded in the ZIP filename: `c2pa-v{version}-{target}.zip`

**Sources:** [c2pa_c_ffi/Makefile:36-41]()

### Header Generation

The `c2pa.h` header is automatically generated by `cbindgen` during the build process. It contains:

- Function declarations for all exported C API functions
- Type definitions for enums and structs (via `#[repr(C)]`)
- Version information in comments
- Documentation comments from Rust source

**Sources:** [c2pa_c_ffi/src/c_api.rs:1-245]()

## Release Automation

### GitHub Actions Workflow

The release process is fully automated via [.github/workflows/library-release.yml]():

```mermaid
graph TB
    Tag["Git Tag: c2pa-v*"]
    
    Tag --> Matrix["Matrix Strategy:<br/>15 platform × runner combinations"]
    
    Matrix --> Build1["macos-latest<br/>- universal-apple-darwin<br/>- aarch64-apple-darwin<br/>- x86_64-apple-darwin<br/>- iOS targets (3)"]
    Matrix --> Build2["ubuntu-latest<br/>- x86_64-unknown-linux-gnu<br/>- aarch64-unknown-linux-gnu<br/>- Android targets (4)<br/>- wasm32-unknown-emscripten"]
    Matrix --> Build3["windows-latest<br/>- x86_64-pc-windows-msvc"]
    Matrix --> Build4["windows-11-arm<br/>- aarch64-pc-windows-msvc"]
    
    Build1 --> Artifacts1["Upload Artifacts"]
    Build2 --> Artifacts2["Upload Artifacts"]
    Build3 --> Artifacts3["Upload Artifacts"]
    Build4 --> Artifacts4["Upload Artifacts"]
    
    Artifacts1 --> Download["Download All Artifacts"]
    Artifacts2 --> Download
    Artifacts3 --> Download
    Artifacts4 --> Download
    
    Download --> Extract["Extract tag_name from ZIP filename"]
    Extract --> Release["Create GitHub Release<br/>with all ZIPs attached"]
```

**Sources:** [.github/workflows/library-release.yml:10-168]()

### Conditional Target Building

The Makefile uses conditional logic to select the appropriate build target:

```make
ifdef TARGET
ifeq ($(TARGET),x86_64-pc-windows-msvc)
release: release-win-x86_64
else ifeq ($(TARGET),aarch64-apple-ios)
release: release-ios-arm64
# ... etc
endif
endif
```

This allows both:
- **Explicit target builds**: `make release TARGET=aarch64-apple-ios`
- **Platform-detected builds**: `make release` (detects from `uname`)

**Sources:** [c2pa_c_ffi/Makefile:196-253]()

## Integration Guide

### Linking on macOS

macOS builds use `@rpath` for flexible linking:

```c
// Compile with:
clang myapp.c -L./lib -lc2pa_c -Wl,-rpath,@loader_path -o myapp

// Or set DYLD_LIBRARY_PATH at runtime:
export DYLD_LIBRARY_PATH=./lib:$DYLD_LIBRARY_PATH
./myapp
```

The `install_name_tool` command in the build process sets the install name to `@rpath/libc2pa_c.dylib`, allowing the library to be relocated.

**Sources:** [c2pa_c_ffi/Makefile:101](), [c2pa_c_ffi/Makefile:108](), [c2pa_c_ffi/Makefile:117]()

### Linking on Linux

```c
// Compile with:
gcc myapp.c -L./lib -lc2pa_c -Wl,-rpath,'$ORIGIN' -o myapp

// Or use LD_LIBRARY_PATH:
export LD_LIBRARY_PATH=./lib:$LD_LIBRARY_PATH
./myapp
```

### Linking on Windows

```c
// Compile with MSVC:
cl myapp.c /I.\include .\lib\c2pa_c.lib

// Ensure c2pa_c.dll is in PATH or same directory as .exe
```

### iOS Integration

iOS uses static linking and requires all three targets for universal support:

```swift
// In Xcode, add to "Link Binary With Libraries":
// - libc2pa_c.a (for device: aarch64-apple-ios)
// - libc2pa_c.a (for simulator: x86_64-apple-ios or aarch64-apple-ios-sim)

// Add to "Header Search Paths":
// - $(PROJECT_DIR)/c2pa/include

// In Swift bridging header:
#import "c2pa.h"
```

### Android Integration

Android uses JNI to load the native library:

```java
// In your Android app:
static {
    System.loadLibrary("c2pa_c");
}

// In your CMakeLists.txt or build.gradle:
// Add the .so file for each ABI:
// - jniLibs/arm64-v8a/libc2pa_c.so     (aarch64-linux-android)
// - jniLibs/armeabi-v7a/libc2pa_c.so   (armv7-linux-androideabi)
// - jniLibs/x86/libc2pa_c.so           (i686-linux-android)
// - jniLibs/x86_64/libc2pa_c.so        (x86_64-linux-android)
```

### Emscripten Integration

Emscripten requires loading the WASM side module:

```javascript
// Load with Emscripten runtime:
const Module = {
  preRun: [],
  postRun: [],
  print: function(text) { console.log(text); },
  printErr: function(text) { console.error(text); }
};

// Load the side module
Module.dynamicLibraries = ['c2pa_c.wasm'];

// Then call functions:
const version = Module._c2pa_version();
```

## Platform-Specific Considerations

### Memory Management Across Platforms

All platforms use the same `PointerRegistry` system for memory safety (see [Memory Management](#4.2)), but platform differences affect usage:

- **Desktop**: Full `Send + Sync` support for multi-threading
- **iOS/Android**: Full `Send + Sync` support
- **WASM**: No `Send + Sync` required (single-threaded execution)

The `MaybeSend` and `MaybeSync` traits handle this automatically via conditional compilation:

**Sources:** [c2pa_c_ffi/src/maybe_send_sync.rs:1-36]()

### Threading and Async

The async runtime configuration varies by platform:

```rust
#[cfg(target_arch = "wasm32")]
let runtime = Builder::new_current_thread().enable_all().build();

#[cfg(not(target_arch = "wasm32"))]
let runtime = Builder::new_multi_thread().enable_all().build();
```

WASM uses a single-threaded runtime while other platforms use multi-threaded.

**Sources:** [c2pa_c_ffi/src/c_api.rs:760-764]()

### Feature Flag Differences

| Feature | Desktop | Mobile | WASM | Reason |
|---------|---------|--------|------|--------|
| `file_io` | ✓ | ✓ | ✓ | All platforms support file operations |
| `http` | ✓ | ✓ | - | WASM uses browser fetch APIs instead |
| `add_thumbnails` | ✓ | ✓ | - | Image processing too heavy for WASM |
| `rust_native_crypto` | ✓ | ✓ | ✓ | Pure Rust crypto works everywhere |
| `openssl` | ✓ | - | - | Not available on mobile/web |

**Sources:** [c2pa_c_ffi/Makefile:20-21]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)

</details>



This guide provides comprehensive information for contributors working with the c2pa-rs codebase. It covers development environment setup, code quality standards, workflow processes, and the automated tooling infrastructure that maintains the project.

## Related Documentation

For specific development topics, refer to these sections:

- **[Examples and Tutorials](#5.1)** - Code examples demonstrating SDK features and common patterns
- **[Testing](#5.2)** - Testing infrastructure, fixtures, and how to run tests
- **[Build System](#5.3)** - Makefile targets, cross-compilation, and platform-specific builds
- **[Release Process](#5.4)** - Automated release workflow and versioning strategy
- **[Contributing](#5.5)** - CI/CD workflows, code quality checks, and PR requirements

## Development Environment Setup

### Prerequisites

To develop on c2pa-rs, you need:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Rust toolchain | 1.74.0 (MSRV) | Core development language |
| Cargo | (bundled with Rust) | Build system and package manager |
| Git | Any recent version | Version control |
| Make | (optional) | Convenience build commands |
| OpenSSL | 1.1.1 or 3.x | Default cryptography backend (unless using `rust_native_crypto`) |

### Initial Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/contentauth/c2pa-rs.git
   cd c2pa-rs
   ```

2. Build the workspace:
   ```bash
   cargo build --workspace
   ```

3. Run tests to verify setup:
   ```bash
   cargo test --workspace
   ```

4. (Optional) Install development tools:
   ```bash
   cargo install cargo-deny
   cargo install cargo-semver-checks
   cargo install commitlint-rs
   ```

### IDE Configuration

The repository includes `.gitignore` patterns for common IDEs but does not commit IDE-specific configurations. Excluded directories include:

- `.vscode/` - VS Code settings
- `.idea/` - JetBrains IDEs
- `.cargo/config.toml` - Local Cargo configuration

This allows developers to maintain their own IDE preferences without affecting the shared codebase.

**Sources:** [.gitignore:7-9]()

### Feature Flags

The SDK supports multiple feature flags that affect the build. Key flags include:

- `openssl` (default) - Use OpenSSL for cryptography
- `rust_native_crypto` - Use pure Rust cryptography (alternative to OpenSSL)
- `file_io` - Enable file system operations
- `http` - Enable HTTP client functionality
- `add_thumbnails` - Support automatic thumbnail generation

For detailed feature flag documentation, see [Core SDK](#2).

## Code Quality Standards and Tools

The project maintains code quality through automated tooling integrated into the development workflow. The following diagram shows how these tools are organized:

### Code Quality Tool Integration

```mermaid
graph TB
    subgraph "Local Development"
        Dev["Developer"]
        PreCommit["Pre-commit Checks<br/>(optional)"]
        Dev --> PreCommit
    end
    
    subgraph "Pull Request Validation"
        PRTitle[".github/workflows/pr_title.yml"]
        T1A[".github/workflows/tier1a.yml"]
        
        PRTitle --> CommitlintRS["commitlint-rs"]
        T1A --> Clippy["cargo clippy"]
        T1A --> Fmt["cargo fmt --check"]
        T1A --> Deny["cargo deny check"]
        T1A --> SemVer["cargo-semver-checks"]
        T1A --> Tests["cargo test"]
    end
    
    subgraph "Dependency Management"
        Dependabot[".github/dependabot.yml"]
        Dependabot --> CargoDeps["Cargo dependencies<br/>(daily)"]
        Dependabot --> ActionDeps["GitHub Actions<br/>(weekly)"]
    end
    
    subgraph "Configuration Files"
        CommitlintConfig[".commitlintrc.yml"]
        GitIgnore[".gitignore"]
        
        CommitlintRS --> CommitlintConfig
    end
    
    PreCommit -.->|"triggers"| PRTitle
    PreCommit -.->|"triggers"| T1A
    
    CargoDeps --> AutoPR["Auto-generated PRs<br/>with 'update' prefix"]
    ActionDeps --> AutoPR2["Auto-generated PRs<br/>with 'chore' prefix"]
```

**Sources:** [.github/dependabot.yml:1-23](), [.gitignore:1-17]()

### Linting and Formatting

The project enforces strict linting and formatting rules:

#### Clippy Configuration

All code must pass `cargo clippy` with no warnings. The CI enforces this on every pull request through the Tier 1A workflow.

#### Rustfmt Standards

Code formatting is enforced via `cargo fmt --check`. All code must be formatted according to the default Rustfmt configuration.

### Dependency Auditing

The project uses `cargo-deny` to audit dependencies for:

- **License compliance** - Ensures all dependencies use approved licenses
- **Security vulnerabilities** - Checks against the RustSec advisory database
- **Duplicate dependencies** - Identifies version conflicts

### Semantic Versioning Checks

The `cargo-semver-checks` tool validates API changes to ensure they follow semantic versioning rules. This prevents accidental breaking changes in patch releases.

### Dependency Update Automation

Dependabot is configured to automatically create pull requests for dependency updates:

| Package Ecosystem | Update Frequency | Commit Prefix | Cooldown Period |
|------------------|------------------|---------------|-----------------|
| Cargo (Rust dependencies) | Daily | `update` | 7 days |
| GitHub Actions | Weekly | `chore` | 7 days |

The cooldown period prevents excessive PRs for frequently-updated dependencies.

**Sources:** [.github/dependabot.yml:6-22]()

## Development Workflow

The c2pa-rs project uses a pull request-based workflow with automated quality gates and release management. The following diagram shows the complete process from code changes to published releases:

### Development Lifecycle

```mermaid
graph TD
    subgraph "Development"
        Code["Write Code"]
        LocalTest["Local Testing<br/>cargo test"]
        Commit["Commit Changes<br/>(Conventional Commits)"]
        
        Code --> LocalTest
        LocalTest --> Commit
    end
    
    subgraph "Pull Request"
        PR["Open PR"]
        PRTitleCheck[".github/workflows/pr_title.yml<br/>Validate PR title"]
        T1AChecks[".github/workflows/tier1a.yml<br/>Run quality checks"]
        Review["Code Review"]
        
        Commit --> PR
        PR --> PRTitleCheck
        PR --> T1AChecks
        PRTitleCheck --> Review
        T1AChecks --> Review
    end
    
    subgraph "Optional Extended Validation"
        Label["Add 'check-release' label"]
        T1BChecks[".github/workflows/tier1b.yml<br/>Extended platform tests"]
        
        PR -.->|"optional"| Label
        Label --> T1BChecks
    end
    
    subgraph "Merge and Release"
        Merge["Merge to main"]
        ReleasePRGen["release-plz release-pr<br/>Generate release PR"]
        ReleasePRMerge["Merge release PR"]
        PublishFlow["release-plz release<br/>Publish to crates.io"]
        GitHubRelease["Create GitHub Release<br/>Build binaries"]
        
        Review --> Merge
        Merge --> ReleasePRGen
        ReleasePRGen --> ReleasePRMerge
        ReleasePRMerge --> PublishFlow
        PublishFlow --> GitHubRelease
    end
```

**Sources:** [.github/workflows/pr_title.yml:1-112](), [release-plz.toml:1-72]()

### Conventional Commit Requirements

All commits and PR titles must follow the Conventional Commits specification. This is enforced through `commitlint-rs` in the PR title validation workflow.

#### Commit Type Mapping

| Type | Version Impact | Usage | Included in Changelog |
|------|---------------|-------|----------------------|
| `feat` | Minor bump | New features or API additions | Yes (Added section) |
| `fix` | Patch bump | Bug fixes | Yes (Fixed section) |
| `docs` | Patch bump | Documentation updates | Yes (Documentation section) |
| `perf` | Patch bump | Performance improvements | Yes (Performance section) |
| `refactor` | Patch bump | Code refactoring | Yes (Refactored section) |
| `test` | Patch bump | Test additions/changes | Yes (Testing section) |
| `update` | Patch bump | Dependency updates (Dependabot) | No |
| `chore` | No release | Maintenance work | No |
| `revert` | Patch bump | Revert previous changes | Yes (Reverted section) |

#### Valid Scopes

Commits may optionally include a scope from this list:

- `sdk` - Changes to the c2pa core library
- `c2patool` - Changes to the CLI tool
- `export_schema` - Changes to the schema export utility
- `make_test_images` - Changes to the test image generator

#### Commit Format Examples

Valid commit messages:
```
feat(sdk): add support for WebP format
fix(c2patool): correct thumbnail generation on Windows
docs: update installation instructions
chore: update CI configuration
```

Invalid commit messages (will be rejected):
```
Add new feature  # Missing type
feat add feature  # Missing colon
feat(invalid): new feature  # Invalid scope
```

**Sources:** [.commitlintrc.yml:1-49](), [.github/workflows/pr_title.yml:1-112]()

### Build Artifact Management

The `.gitignore` configuration ensures clean repositories by excluding generated files and platform-specific artifacts:

#### Ignored Patterns

| Pattern | Purpose |
|---------|---------|
| `/target/` | Primary Rust build output directory |
| `**/*.rs.bk` | Rustfmt backup files |
| `**/*.tmp*` | Temporary files from any tool |
| `.DS_Store` | macOS file system metadata |
| `.idea/` | JetBrains IDE configurations |
| `.vscode/` | VS Code configurations |
| `.secrets/` | Local development secrets |
| `.cargo/config.toml` | Local Cargo configuration overrides |
| `cli/target/` | CLI-specific test outputs |
| `/semver-checks/target/` | Semver check tool artifacts |

The repository only commits source code and essential configuration files. All IDE settings, build artifacts, and local development configurations remain untracked.

**Sources:** [.gitignore:1-17]()

## Workspace Organization

The c2pa-rs repository is structured as a Rust workspace containing multiple related crates:

### Publishable Crates

| Crate | Purpose | Version Group | Special Configuration |
|-------|---------|---------------|----------------------|
| `c2pa` | Core SDK library | `c2pa-rs` | Main crate, changelog in repo root |
| `c2patool` | Command-line tool | Independent | Includes binary builds |
| `c2pa-c-ffi` | C language bindings | `c2pa-rs` | Publishes with `rust_native_crypto` feature |

### Development-Only Crates

| Crate | Purpose | Publishing |
|-------|---------|------------|
| `c2pa_macros` | Internal macros | Disabled (`publish = false`) |
| `export_schema` | Schema generation utility | Disabled (`publish = false`) |
| `make_test_images` | Test asset generation | Disabled (`publish = false`) |

The version group system ensures that `c2pa` and `c2pa-c-ffi` maintain synchronized version numbers, as they represent different interfaces to the same core functionality.

**Sources:** [release-plz.toml:42-71]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [make_test_images/src/make_test_images.rs](make_test_images/src/make_test_images.rs)
- [sdk/examples/client/client.rs](sdk/examples/client/client.rs)
- [sdk/src/assertions/actions.rs](sdk/src/assertions/actions.rs)
- [sdk/src/assertions/ingredient.rs](sdk/src/assertions/ingredient.rs)
- [sdk/src/assertions/labels.rs](sdk/src/assertions/labels.rs)
- [sdk/src/assertions/metadata.rs](sdk/src/assertions/metadata.rs)
- [sdk/src/assertions/mod.rs](sdk/src/assertions/mod.rs)
- [sdk/src/builder.rs](sdk/src/builder.rs)
- [sdk/src/claim.rs](sdk/src/claim.rs)
- [sdk/src/ingredient.rs](sdk/src/ingredient.rs)
- [sdk/src/lib.rs](sdk/src/lib.rs)
- [sdk/src/manifest.rs](sdk/src/manifest.rs)
- [sdk/src/manifest_store_report.rs](sdk/src/manifest_store_report.rs)
- [sdk/src/reader.rs](sdk/src/reader.rs)
- [sdk/src/resource_store.rs](sdk/src/resource_store.rs)
- [sdk/src/settings/builder.rs](sdk/src/settings/builder.rs)
- [sdk/src/store.rs](sdk/src/store.rs)
- [sdk/src/validation_status.rs](sdk/src/validation_status.rs)
- [sdk/tests/integration.rs](sdk/tests/integration.rs)
- [sdk/tests/test_builder.rs](sdk/tests/test_builder.rs)
- [sdk/tests/v2_api_integration.rs](sdk/tests/v2_api_integration.rs)

</details>



This page provides detailed walkthroughs of the SDK examples and demonstrates common C2PA integration patterns. The examples show practical implementations of the core SDK concepts covered in the [Core SDK](#2) section, with focus on real code usage patterns.

For basic SDK usage without examples, see [Getting Started](#2.1). For testing the examples and validation approaches, see [Testing](#5.2).

## Overview

The c2pa-rs repository includes comprehensive examples that demonstrate both basic and advanced usage patterns. These examples serve as practical templates for integrating C2PA functionality into applications.

### Example Organization

```mermaid
graph TB
    Examples["sdk/examples/"]
    ClientExample["client/client.rs<br/>Complete Workflow"]
    DataHashExample["data_hash.rs<br/>Advanced Hashing"]
    
    Examples --> ClientExample
    Examples --> DataHashExample
    
    ClientExample --> BuilderAPI["Builder API<br/>Manifest Creation"]
    ClientExample --> ReaderAPI["Reader API<br/>Validation & Reading"]
    ClientExample --> Assertions["Multiple Assertion Types"]
    
    DataHashExample --> UserHashing["User-Controlled Hashing"]
    DataHashExample --> SDKEmbedding["SDK-Controlled Embedding"]
    DataHashExample --> DataHashStruct["DataHash Structure"]
```

**Sources**: [sdk/examples/client/client.rs:1-182](), [sdk/examples/data_hash.rs:1-219](), [docs/usage.md:103-106]()

## Basic Client Example Walkthrough

The primary example at [sdk/examples/client/client.rs]() demonstrates a complete C2PA workflow including manifest creation, signing, and validation.

### Example Code Structure

```mermaid
graph TD
    MainFunction["main()<br/>Entry Point"]
    IngredientCreation["Ingredient::from_file()<br/>Parent Asset Loading"]
    ManifestBuilding["Builder<br/>Manifest Construction"]
    AssertionCreation["Assertion Creation<br/>Actions, CreativeWork, Exif"]
    Signing["create_signer::from_files()<br/>Certificate-based Signing"]
    Embedding["builder.sign_file()<br/>Manifest Embedding"]
    Reading["Reader::from_file()<br/>Validation & Parsing"]
    Display["show_manifest()<br/>Recursive Display"]
    
    MainFunction --> IngredientCreation
    IngredientCreation --> ManifestBuilding
    ManifestBuilding --> AssertionCreation
    AssertionCreation --> Signing
    Signing --> Embedding
    Embedding --> Reading
    Reading --> Display
```

**Sources**: [sdk/examples/client/client.rs:94-181]()

### Ingredient and Manifest Creation

The example demonstrates creating a parent ingredient and building a manifest:

| Code Symbol | Purpose | Location |
|-------------|---------|----------|
| `Ingredient::from_file()` | Creates ingredient from file path | [sdk/examples/client/client.rs:108]() |
| `parent.set_relationship()` | Sets `Relationship::ParentOf` | [sdk/examples/client/client.rs:109]() |
| `Builder::new()` | Creates new manifest builder | [sdk/examples/client/client.rs:143]() |
| `ClaimGeneratorInfo::new()` | Sets claim generator metadata | [sdk/examples/client/client.rs:145-147]() |

**Sources**: [sdk/examples/client/client.rs:105-147]()

### Assertion Creation Pattern

The example creates multiple assertion types following a consistent pattern:

```mermaid
graph LR
    ActionsAssertion["Actions Assertion<br/>c2pa_action::OPENED"]
    CreativeWorkAssertion["CreativeWork Assertion<br/>Author Information"]
    ExifAssertion["Exif Assertion<br/>GPS Metadata"]
    
    BuilderAdd["builder.add_assertion()"]
    
    ActionsAssertion --> BuilderAdd
    CreativeWorkAssertion --> BuilderAdd  
    ExifAssertion --> BuilderAdd
    
    BuilderAdd --> ManifestStore["Complete Manifest Store"]
```

Key assertion creation patterns:

- **Actions**: Uses `Action::new(c2pa_action::OPENED)` with ingredient parameters [sdk/examples/client/client.rs:117-120]()
- **CreativeWork**: Uses `SchemaDotOrgPerson::new().set_name()` for authorship [sdk/examples/client/client.rs:125-126]()
- **Exif**: Uses `Exif::from_json_str()` for metadata [sdk/examples/client/client.rs:128-140]()

**Sources**: [sdk/examples/client/client.rs:116-153]()

### Signing and Embedding

The signing process uses certificate-based authentication:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Certificate Path | `"sdk/tests/fixtures/certs/es256.pub"` | Public certificate |
| Private Key Path | `"sdk/tests/fixtures/certs/es256.pem"` | Private signing key |
| Algorithm | `SigningAlg::Es256` | ECDSA P-256 signing |
| Signer Creation | `create_signer::from_files()` | Combines cert and key |
| Embedding | `builder.sign_file()` | Signs and embeds manifest |

**Sources**: [sdk/examples/client/client.rs:156-161]()

### Manifest Reading and Validation

The reading phase demonstrates validation and recursive traversal:

```mermaid
graph TD
    ReaderCreation["Reader::from_file(&dest)<br/>Load and Validate"]
    ActiveManifest["reader.active_label()<br/>Get Active Manifest"]
    ShowManifest["show_manifest()<br/>Recursive Display"]
    ValidationCheck["reader.validation_status()<br/>Security Validation"]
    
    ReaderCreation --> ActiveManifest
    ActiveManifest --> ShowManifest
    ReaderCreation --> ValidationCheck
    
    ShowManifest --> ManifestContent["manifest.title()<br/>manifest.format()<br/>manifest.instance_id()"]
    ShowManifest --> AssertionIteration["manifest.assertions().iter()"]
    ShowManifest --> IngredientIteration["manifest.ingredients().iter()"]
    
    AssertionIteration --> AssertionParsing["assertion.to_assertion::<T>()"]
    IngredientIteration --> RecursiveCall["show_manifest(ingredient.active_manifest())"]
```

**Sources**: [sdk/examples/client/client.rs:162-180](), [sdk/examples/client/client.rs:31-92]()

## Advanced Data Hashing Examples

The [sdk/examples/data_hash.rs]() file demonstrates advanced scenarios where applications need control over the hashing and embedding process.

### Data Hashing Workflow Patterns

```mermaid
graph TD
    SDKHashing["user_data_hash_with_sdk_hashing()<br/>SDK Controls Hashing"]
    UserHashing["user_data_hash_with_user_hashing()<br/>User Controls Everything"]
    
    CommonBuilder["builder_from_source()<br/>Shared Builder Creation"]
    
    SDKHashing --> PlaceholderManifest["builder.data_hashed_placeholder()"]
    SDKHashing --> FileConstruction["Manual File Assembly"]
    SDKHashing --> HashStream["hash_stream_by_alg()"]
    SDKHashing --> SignEmbeddable["builder.sign_data_hashed_embeddable()"]
    
    UserHashing --> PlaceholderManifest2["builder.data_hashed_placeholder()"]
    UserHashing --> UserFileOps["User File Operations"]
    UserHashing --> UserHashCalc["User Hash Calculation"]
    UserHashing --> SignEmbeddable2["builder.sign_data_hashed_embeddable()"]
    
    CommonBuilder --> SDKHashing
    CommonBuilder --> UserHashing
```

**Sources**: [sdk/examples/data_hash.rs:93-150](), [sdk/examples/data_hash.rs:153-218]()

### DataHash Structure Usage

The `DataHash` structure enables precise control over what content gets hashed:

| Component | Purpose | Code Example |
|-----------|---------|--------------|
| `DataHash::new()` | Creates hash definition | `DataHash::new("my_manifest", "sha265")` |
| `HashRange::new()` | Defines exclusion range | `HashRange::new(manifest_pos, length)` |
| `dh.add_exclusion()` | Excludes manifest bytes | `dh.add_exclusion(hr.clone())` |
| `hash_stream_by_alg()` | Calculates hash with exclusions | With `Some([hr].to_vec())` parameter |
| `dh.set_hash()` | Sets calculated hash | `dh.set_hash(hash)` |

**Sources**: [sdk/examples/data_hash.rs:123-132](), [sdk/examples/data_hash.rs:181-194]()

### Embedding Control Patterns

Two distinct patterns for embedding control:

#### SDK-Controlled Embedding
- Uses `Cursor<Vec<u8>>` for in-memory manipulation [sdk/examples/data_hash.rs:120]()
- Employs `output_stream.seek()` and `output_stream.write_all()` [sdk/examples/data_hash.rs:137-140]()
- Validates with `Reader::from_stream()` [sdk/examples/data_hash.rs:144]()

#### User-Controlled Embedding  
- Uses `std::fs::OpenOptions` for direct file operations [sdk/examples/data_hash.rs:165-172]()
- Manual byte-by-byte assembly with `read_exact()` and `write_all()` [sdk/examples/data_hash.rs:197-208]()
- File-based validation with `Reader::from_stream()` [sdk/examples/data_hash.rs:212]()

**Sources**: [sdk/examples/data_hash.rs:108-149](), [sdk/examples/data_hash.rs:165-217]()

## Common Integration Patterns

### Builder Configuration Pattern

Most examples follow this builder configuration sequence:

```mermaid
graph LR
    BuilderDefault["Builder::default()"]
    ClaimGenerator["ClaimGeneratorInfo::new()"]
    IngredientAdd["add_ingredient()"]
    AssertionAdd["add_assertion()"]
    SignerConfig["Signer Configuration"]
    
    BuilderDefault --> ClaimGenerator
    ClaimGenerator --> IngredientAdd
    IngredientAdd --> AssertionAdd
    AssertionAdd --> SignerConfig
    
    AssertionAdd --> ActionsLabel["ACTIONS"]
    AssertionAdd --> CreativeWorkLabel["CREATIVE_WORK"] 
    AssertionAdd --> ExifLabel["EXIF"]
```

**Sources**: [sdk/examples/data_hash.rs:77-89](), [sdk/examples/client/client.rs:143-153]()

### Assertion Type Patterns

| Assertion Type | Creation Pattern | Common Usage |
|----------------|------------------|--------------|
| `Actions` | `Actions::new().add_action()` | Document editing operations |
| `CreativeWork` | `CreativeWork::new().add_author()` | Authorship attribution |
| `Exif` | `Exif::from_json_str()` | Technical metadata |
| `SchemaDotOrg` | `SchemaDotOrg::new(type)` | Generic structured data |

**Sources**: [sdk/examples/client/client.rs:117-140](), [sdk/examples/data_hash.rs:52-75]()

### Validation and Error Handling

Examples demonstrate comprehensive validation patterns:

```mermaid
graph TD
    ReaderValidation["reader.validation_status()"]
    IngredientValidation["ingredient.validation_status()"]
    StatusIteration["for status in validation_status"]
    
    ReaderValidation --> StatusIteration
    IngredientValidation --> StatusIteration
    
    StatusIteration --> StatusCode["status.code()"]
    StatusIteration --> StatusExplanation["status.explanation()"]
    
    StatusCode --> ValidationDisplay["Console Output"]
    StatusExplanation --> ValidationDisplay
```

**Sources**: [sdk/examples/client/client.rs:171-179](), [sdk/examples/client/client.rs:77-85]()

### File Format Support

Examples work with multiple asset formats through consistent APIs:

| Format | MIME Type | Handler Pattern |
|--------|-----------|-----------------|
| JPEG | `"image/jpeg"` | Automatic detection |
| PNG | `"image/png"` | Extension-based |
| MP4 | `"video/mp4"` | BMFF handler |

All examples use the same `Reader::from_file()` and `Builder::sign_file()` interfaces regardless of format.

**Sources**: [sdk/examples/client/client.rs:99-102](), [sdk/examples/data_hash.rs:106](), [docs/usage.md:37-45]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [sdk/src/assertions/bmff_hash.rs](sdk/src/assertions/bmff_hash.rs)
- [sdk/src/assertions/box_hash.rs](sdk/src/assertions/box_hash.rs)
- [sdk/src/settings/mod.rs](sdk/src/settings/mod.rs)
- [sdk/src/utils/hash_utils.rs](sdk/src/utils/hash_utils.rs)
- [sdk/src/utils/test.rs](sdk/src/utils/test.rs)

</details>



This document covers the testing infrastructure, validation methods, and test utilities available in the c2pa-rs SDK. It describes the different types of tests, how to run them, and the validation frameworks used to ensure C2PA compliance and correctness.

For information about the release process and CI/CD pipelines, see [Release Process](#5.3). For development setup and contribution guidelines, see [Contributing](#5.4).

## Test Infrastructure Overview

The c2pa-rs codebase employs a comprehensive testing strategy with multiple test types and specialized utilities defined in `sdk/src/utils/test.rs`:

```mermaid
graph TB
    subgraph "Test Types"
        UT["Unit Tests"]
        IT["Integration Tests"]
        AT["Async Tests"]
        WT["WASM Tests"]
    end
    
    subgraph "Test Utilities (utils/test.rs)"
        FR["EMBEDDED_FIXTURES<br/>LazyLock registry"]
        TS["test_settings()"]
        TC["test_context()"]
        TFS["TestFileSetup"]
        TSG["temp_signer_file()"]
        CC["create_test_claim()"]
    end
    
    subgraph "Mock Infrastructure"
        MO["mockall::mock!"]
        MockMABH["MockMABH<br/>AssetBoxHash mock"]
        TestGoodSigner["TestGoodSigner<br/>Signer mock"]
    end
    
    subgraph "Test Execution"
        CR["cargo test"]
        WB["wasm-bindgen-test"]
    end
    
    UT --> FR
    IT --> FR
    UT --> TC
    IT --> TC
    UT --> MO
    
    TC --> TS
    TFS --> FR
    
    MO --> MockMABH
    MO --> TestGoodSigner
    
    CR --> UT
    CR --> IT
    WB --> WT
```

**Sources:** [sdk/src/utils/test.rs:1-806](), [sdk/src/assertions/box_hash.rs:529-534](), [sdk/src/utils/test.rs:746-797]()

## Unit Tests

Unit tests verify individual components in isolation, often using mock objects to eliminate external dependencies.

### Mock Objects and Testing Patterns

The codebase uses `mockall` for creating mock implementations of traits. Mock objects are defined inline within test modules.

#### AssetBoxHash Mock Pattern

```mermaid
graph TB
    subgraph "Mock Definition"
        MM["mockall::mock! macro"]
        MockMABH["MockMABH struct"]
        ABH["AssetBoxHash trait impl"]
    end
    
    subgraph "Test Setup"
        EXP["expect_get_box_map()"]
        RET["returning() closure"]
        BM["Returns Vec&lt;BoxMap&gt;"]
    end
    
    subgraph "Test Execution"
        GBH["generate_box_hash_from_stream()"]
        VBH["verify_stream_hash()"]
        ASS["assert! checks"]
    end
    
    MM --> MockMABH
    MockMABH --> ABH
    ABH --> EXP
    EXP --> RET
    RET --> BM
    
    BM --> GBH
    BM --> VBH
    GBH --> ASS
    VBH --> ASS
```

Example mock implementation from `box_hash.rs`:

The `MockMABH` mock is defined at [sdk/src/assertions/box_hash.rs:529-534]() and used in tests like:
- `test_with_no_box_hashes_after_c2pa` [sdk/src/assertions/box_hash.rs:537-581]()
- `test_with_no_box_hashes_before_c2pa` [sdk/src/assertions/box_hash.rs:584-628]()
- `test_with_no_box_hashes_before_and_after_c2pa` [sdk/src/assertions/box_hash.rs:631-685]()

#### Signer Mock Pattern

Test signers are defined in `sdk/src/utils/test.rs`:

```mermaid
graph LR
    subgraph "Signer Mocks"
        TGS["TestGoodSigner"]
        ATGS["AsyncTestGoodSigner"]
    end
    
    subgraph "Signer Trait Methods"
        SIG["sign() -> Vec&lt;u8&gt;"]
        ALG["alg() -> SigningAlg"]
        CRT["certs() -> Vec&lt;Vec&lt;u8&gt;&gt;"]
        RSV["reserve_size() -> usize"]
        TST["send_timestamp_request()"]
    end
    
    TGS --> SIG
    TGS --> ALG
    TGS --> CRT
    TGS --> RSV
    TGS --> TST
    
    ATGS --> SIG
    ATGS --> ALG
    ATGS --> CRT
    ATGS --> RSV
    ATGS --> TST
```

Both `TestGoodSigner` [sdk/src/utils/test.rs:746-768]() and `AsyncTestGoodSigner` [sdk/src/utils/test.rs:770-797]() provide mock implementations that return placeholder values for testing without real cryptographic operations.

**Sources:** [sdk/src/assertions/box_hash.rs:529-685](), [sdk/src/utils/test.rs:746-797]()

### Test Utilities and Fixtures

The SDK provides comprehensive test utilities in `sdk/src/utils/test.rs`:

#### Embedded Fixture Registry

Test fixtures are embedded at compile time using a macro-based registry system:

```mermaid
graph LR
    subgraph "Fixture Registry System"
        DFM["define_fixtures! macro<br/>(lines 80-103)"]
        EF["EMBEDDED_FIXTURES<br/>LazyLock&lt;HashMap&gt;"]
        GR["get_registry()<br/>accessor function"]
    end
    
    subgraph "Fixture Types"
        JPEG["SMALL_JPEG, C_JPEG,<br/>CA_JPEG, XCA_JPEG"]
        IMG["SAMPLE_PNG, SAMPLE_WEBP,<br/>SAMPLE_TIFF, SAMPLE_AVIF"]
        VID["SAMPLE_MP4, LEGACY_MP4,<br/>NO_MANIFEST_MP4"]
        AUD["SAMPLE_WAV"]
    end
    
    DFM --> EF
    EF --> GR
    GR --> JPEG
    GR --> IMG
    GR --> VID
    GR --> AUD
```

The registry maps filenames to `(&'static [u8], &'static str)` tuples containing file data and MIME type. Example fixtures include:
- `SMALL_JPEG` ("earth_apollo17.jpg", "image/jpeg")
- `SAMPLE_PNG` ("libpng-test.png", "image/png")
- `SAMPLE_MP4` ("video1.mp4", "video/mp4")
- `LEGACY_INGREDIENT_HASH` ("legacy_ingredient_hash.jpg", "image/jpeg")

#### Test Helper Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `test_settings()` | Returns Settings with test trust anchors | `Settings` |
| `test_context()` | Creates Context with test settings | `Context` |
| `test_certificate_acceptance_policy()` | Loads test certificate trust bundles | `CertificateTrustPolicy` |
| `temp_signer_file()` | Creates test signer with PS256 credentials | `Box<dyn Signer>` |
| `create_test_claim()` | Creates v2 claim with assertions | `Result<Claim>` |
| `create_test_claim_v1()` | Creates v1 claim with assertions | `Result<Claim>` |
| `create_test_store()` | Creates Store with unsigned claim | `Result<Store>` |

#### Stream and File Test Utilities

```mermaid
graph TB
    subgraph "Test Stream Utilities"
        CTS["create_test_streams()<br/>In-memory cursors"]
        TFS["TestFileSetup<br/>File-based testing"]
        RTF["run_file_test()<br/>Test helper"]
    end
    
    subgraph "TestFileSetup Fields"
        TD["temp_dir: TempDir"]
        IP["input_path: PathBuf"]
        OP["output_path: PathBuf"]
        FMT["format: String"]
    end
    
    subgraph "Helper Methods"
        SC["sidecar_path()"]
        SU["sidecar_url()"]
        IS["input_stream()"]
        OS["output_stream()"]
    end
    
    CTS --> |embedded fixtures| TD
    TFS --> TD
    TFS --> IP
    TFS --> OP
    TFS --> FMT
    
    TFS --> SC
    TFS --> SU
    TFS --> IS
    TFS --> OS
    
    RTF --> TFS
```

**Sources:** [sdk/src/utils/test.rs:79-133](), [sdk/src/utils/test.rs:142-199](), [sdk/src/utils/test.rs:219-385](), [sdk/src/utils/test.rs:469-577](), [sdk/src/utils/test.rs:606-631]()

## Integration Tests

Integration tests verify complete workflows including building, signing, and validating C2PA manifests. They use the test utilities from `sdk/src/utils/test.rs`.

### Test Settings and Context

Tests use pre-configured settings loaded from `tests/fixtures/test_settings.toml`:

```mermaid
graph TB
    subgraph "Test Configuration"
        TS["test_settings()<br/>loads test_settings.toml"]
        TC["test_context()<br/>Context with test settings"]
        TCTP["test_certificate_acceptance_policy()<br/>loads trust bundle"]
    end
    
    subgraph "Settings Components"
        TR["Trust anchors<br/>test_cert_root_bundle.pem"]
        SG["Signer config"]
        VR["Verify settings"]
    end
    
    subgraph "Context Usage"
        BLD["Builder::from_context()"]
        RDR["Reader::from_context()"]
        STR["Store::from_context()"]
    end
    
    TS --> TC
    TS --> TR
    TS --> SG
    TS --> VR
    
    TC --> BLD
    TC --> RDR
    TC --> STR
    
    TCTP --> TR
```

The `test_settings()` function [sdk/src/utils/test.rs:142-170]() loads settings from the embedded `test_settings.toml` file, which includes:
- Trust anchor certificates for test certificate chains
- Signer configuration for test signing operations
- Verification settings appropriate for testing

The `test_context()` function [sdk/src/utils/test.rs:172-199]() creates a `Context` with these settings applied, ready for use in tests.

### Test Claim Creation

Standard test claims are created using helper functions:

```mermaid
graph LR
    subgraph "Claim Helpers"
        CMC["create_min_test_claim()"]
        CTC["create_test_claim()"]
        CTC1["create_test_claim_v1()"]
    end
    
    subgraph "Claim Components"
        CGI["ClaimGeneratorInfo"]
        ACT["Actions assertion"]
        ING["Ingredient assertions"]
        THM["Thumbnail assertions"]
        ICN["Icon EmbeddedData"]
    end
    
    subgraph "Store Creation"
        CTS["create_test_store()"]
        CTS1["create_test_store_v1()"]
    end
    
    CMC --> CGI
    CMC --> ACT
    
    CTC --> CGI
    CTC --> ACT
    CTC --> ING
    CTC --> THM
    CTC --> ICN
    
    CTC1 --> ACT
    CTC1 --> ING
    CTC1 --> THM
    
    CTC --> CTS
    CTC1 --> CTS1
```

- `create_min_test_claim()` [sdk/src/utils/test.rs:219-232](): Minimal v2 claim with ClaimGeneratorInfo and c2pa.created action
- `create_test_claim()` [sdk/src/utils/test.rs:234-292](): Full v2 claim with ingredients, thumbnails, and icons
- `create_test_claim_v1()` [sdk/src/utils/test.rs:294-385](): v1 claim with legacy assertion formats
- `create_test_store()` / `create_test_store_v1()` [sdk/src/utils/test.rs:387-405](): Creates Store with uncommitted test claim

### Stream-Based Testing

Tests can operate on either in-memory streams or real files:

```mermaid
graph TB
    subgraph "Stream Testing Approaches"
        CTS["create_test_streams()<br/>In-memory Cursor"]
        TFS["TestFileSetup<br/>Real file I/O"]
        RFT["run_file_test()<br/>Managed lifecycle"]
    end
    
    subgraph "create_test_streams Flow"
        FR["EMBEDDED_FIXTURES registry"]
        IC["input: Cursor&lt;Vec&lt;u8&gt;&gt;"]
        OC["output: Cursor&lt;Vec&lt;u8&gt;&gt;"]
    end
    
    subgraph "TestFileSetup Flow"
        FP["fixture_path()"]
        TD["TempDir creation"]
        IF["input_stream()"]
        OF["output_stream()"]
    end
    
    CTS --> FR
    FR --> IC
    FR --> OC
    
    TFS --> FP
    TFS --> TD
    TFS --> IF
    TFS --> OF
    
    RFT --> TFS
```

- `create_test_streams()` [sdk/src/utils/test.rs:420-466](): Creates in-memory streams from embedded fixtures, returning `(format, input_cursor, output_cursor)`
- `TestFileSetup` [sdk/src/utils/test.rs:469-564](): Manages temporary directory and file paths for real file I/O testing
- `run_file_test()` [sdk/src/utils/test.rs:566-577](): Helper that manages `TestFileSetup` lifecycle and cleanup

**Sources:** [sdk/src/utils/test.rs:142-577](), [sdk/src/settings/mod.rs:134-174]()

## Hash and Integrity Testing

The SDK includes specialized testing for hash and integrity verification across different asset formats.

### BoxHash Testing

The `BoxHash` assertion tests verify structural hashing for formats like JPEG and PNG:

```mermaid
graph TB
    subgraph "BoxHash Test Pattern"
        GBH["generate_box_hash_from_stream()<br/>Creates box hashes"]
        VBH["verify_stream_hash()<br/>Validates hashes"]
        BHP["AssetBoxHash provider"]
    end
    
    subgraph "Test Scenarios"
        THV["test_hash_verify_jpg<br/>Full box list"]
        THVR["test_hash_verify_jpg_reduced<br/>Minimal form"]
        THVP["test_hash_verify_png<br/>PNG chunks"]
        THVNP["test_hash_verify_no_pngh<br/>Skip PNGh"]
    end
    
    subgraph "Serialization Tests"
        TJR["test_json_round_trop<br/>JSON encoding"]
        TCR["test_cbor_round_trop<br/>CBOR encoding"]
    end
    
    GBH --> VBH
    BHP --> GBH
    BHP --> VBH
    
    GBH --> THV
    GBH --> THVR
    GBH --> THVP
    GBH --> THVNP
    
    VBH --> TJR
    VBH --> TCR
```

Key test methods from `sdk/src/assertions/box_hash.rs`:
- `test_hash_verify_jpg` [line 381](): Generates and verifies box hashes for JPEG format with full box list
- `test_hash_verify_jpg_reduced` [line 403](): Tests minimal box hash representation
- `test_hash_verify_png` [line 425](): Tests PNG chunk hashing including PNGh header
- `test_hash_verify_no_pngh` [line 447](): Validates behavior when PNGh chunk is excluded
- `test_json_round_trop` [line 471](): Tests JSON serialization round-trip
- `test_cbor_round_trop` [line 500](): Tests CBOR serialization round-trip

### Hash Utility Testing

Hash utilities support testing with exclusion and inclusion ranges:

```mermaid
graph LR
    subgraph "Hash Functions"
        HBA["hash_by_alg()"]
        HBAWI["hash_by_alg_with_inclusions()"]
        HSA["hash_stream_by_alg()"]
    end
    
    subgraph "HashRange System"
        HR["HashRange struct"]
        HRS["start, length fields"]
        HRBO["bmff_offset field<br/>for BMFF V2"]
    end
    
    subgraph "Verification"
        VBA["verify_by_alg()"]
        VABA["verify_asset_by_alg()"]
        VSA["verify_stream_by_alg()"]
    end
    
    HR --> HRS
    HR --> HRBO
    
    HSA --> HR
    HBAWI --> HR
    
    HBA --> VBA
    HBAWI --> VBA
    HSA --> VSA
```

The `HashRange` struct [sdk/src/utils/hash_utils.rs:31-79]() defines byte ranges to include or exclude from hashing:
- `start`, `length`: Define the byte range
- `bmff_offset`: Optional field for BMFF V2 offset hashing

Hash functions support:
- `hash_by_alg()` [sdk/src/utils/hash_utils.rs:147-151](): Hash with exclusion ranges
- `hash_by_alg_with_inclusions()` [sdk/src/utils/hash_utils.rs:154-158](): Hash only specified ranges
- `hash_stream_by_alg()` [sdk/src/utils/hash_utils.rs:219-461](): Stream-based hashing with complex range support

### BMFF Placeholder Testing

Test utilities support creating BMFF test assets with placeholder manifests:

```mermaid
graph TB
    subgraph "BMFF Test Utilities"
        WBPS["write_bmff_placeholder_stream()"]
        WJPS["write_jpeg_placeholder_stream()"]
    end
    
    subgraph "Placeholder Insertion"
        FTYP["Read ftyp box"]
        INS["Insert placeholder<br/>after ftyp"]
        REST["Copy remainder"]
    end
    
    subgraph "Hash Testing"
        PH["Placeholder bytes"]
        OFF["Returns offset"]
        VER["Verify hash calculation"]
    end
    
    WBPS --> FTYP
    FTYP --> INS
    INS --> REST
    
    WJPS --> PH
    
    PH --> OFF
    OFF --> VER
```

- `write_bmff_placeholder_stream()` [sdk/src/utils/test.rs:701-744](): Inserts C2PA UUID box placeholder after ftyp box for BMFF formats
- `write_jpeg_placeholder_stream()` [sdk/src/utils/test.rs:645-689](): Inserts placeholder at appropriate JPEG segment location

**Sources:** [sdk/src/assertions/box_hash.rs:372-711](), [sdk/src/utils/hash_utils.rs:31-461](), [sdk/src/utils/test.rs:634-744]()

## Test Configuration and Settings

Tests use specialized configuration to ensure consistent, isolated test environments.

### Test Settings System

```mermaid
graph TB
    subgraph "Test Settings (utils/test.rs)"
        TSF["test_settings.toml<br/>embedded at compile time"]
        TS["test_settings() fn<br/>Returns Settings"]
        TC["test_context() fn<br/>Returns Context"]
    end
    
    subgraph "Settings Components"
        TRA["Trust anchors<br/>test_cert_root_bundle.pem"]
        TRC["Trust config<br/>store.cfg"]
        VER["Verify settings<br/>verify_timestamp_trust=false"]
    end
    
    subgraph "Certificate Trust"
        TCAP["test_certificate_acceptance_policy()"]
        CTP["CertificateTrustPolicy"]
        ATT["add_trust_anchors()"]
    end
    
    TSF --> TS
    TS --> TC
    
    TS --> TRA
    TS --> TRC
    TS --> VER
    
    TCAP --> CTP
    CTP --> ATT
    ATT --> TRA
```

The test settings are defined in [sdk/src/utils/test.rs:142-199]():

- `test_settings()`: Loads `tests/fixtures/test_settings.toml` with test-specific configuration
  - Includes test certificate trust anchors
  - Disables timestamp trust verification in test mode
  - Configures appropriate hash algorithms and verification settings

- `test_context()`: Creates a `Context` initialized with test settings
  - Equivalent to `Context::new().with_settings(test_settings())`
  - Used as the starting point for most test scenarios
  - Can be shared across multiple operations via `into_shared()`

- `test_certificate_acceptance_policy()` [sdk/src/utils/test.rs:624-631](): Creates `CertificateTrustPolicy` with test certificate bundles loaded from `tests/fixtures/certs/trust/test_cert_root_bundle.pem`

### Settings During Tests

The `Settings` struct [sdk/src/settings/mod.rs:410-434]() provides different configuration modes:

```mermaid
graph LR
    subgraph "Settings Defaults"
        PROD["Production Default"]
        TEST["Test Default<br/>(when compiled with test)"]
    end
    
    subgraph "Test-Specific Overrides"
        TRUST["trust.user_anchors<br/>test cert bundle"]
        TCONF["trust.trust_config<br/>store.cfg"]
        VTS["verify.verify_timestamp_trust<br/>false in tests"]
    end
    
    TEST --> TRUST
    TEST --> TCONF
    TEST --> VTS
```

The default `Trust` settings [sdk/src/settings/mod.rs:134-174]() automatically load test certificates when compiled with `#[cfg(test)]`:
- Trust anchors from `tests/fixtures/certs/trust/test_cert_root_bundle.pem`
- Trust config from `tests/fixtures/certs/trust/store.cfg`
- Timestamp trust verification disabled (`verify_timestamp_trust = false`)

**Sources:** [sdk/src/utils/test.rs:142-199](), [sdk/src/utils/test.rs:624-631](), [sdk/src/settings/mod.rs:134-174](), [sdk/src/settings/mod.rs:384-397]()

## Logging and Debugging Tests

### Test Logger Setup

The test infrastructure provides consistent logging across test runs:

```mermaid
graph LR
    subgraph "Logger Initialization"
        SL["setup_logger()"]
        ONCE["std::sync::Once"]
        EL["env_logger::builder()"]
    end
    
    subgraph "Configuration"
        IT["is_test(true)"]
        TRY["try_init()"]
        SAFE["Thread-safe init"]
    end
    
    SL --> ONCE
    ONCE --> EL
    EL --> IT
    IT --> TRY
    TRY --> SAFE
```

The `setup_logger()` function [sdk/src/utils/test.rs:135-140]() ensures logging is initialized exactly once per test run using `std::sync::Once`. It configures `env_logger` with `is_test(true)` to enable test-friendly output.

Tests can call `setup_logger()` to enable logging output:
```rust
#[test]
fn my_test() {
    setup_logger();
    // Test code with log output enabled
}
```

### Diagnostic Utilities

Test utilities include diagnostic helpers for debugging hash mismatches and box structures:

```mermaid
graph TB
    subgraph "BoxMap Diagnostics"
        DB["dump_box()"]
        PRINT["Prints box names"]
        HASH["Calculates hash"]
        HEX["Hexlify output"]
    end
    
    subgraph "Hash Debugging"
        HU["Hasher utilities"]
        COMP["vec_compare()"]
        VERIFY["verify_stream_by_alg()"]
    end
    
    DB --> PRINT
    DB --> HASH
    HASH --> HEX
    
    VERIFY --> COMP
```

The `BoxMap::dump_box()` method [sdk/src/assertions/box_hash.rs:65-78]() provides diagnostic output showing:
- Box names in the map
- Data length being hashed
- Hexadecimal hash output

**Sources:** [sdk/src/utils/test.rs:135-140](), [sdk/src/assertions/box_hash.rs:65-78](), [sdk/src/utils/hash_utils.rs:82-87]()

## Running Tests

### Basic Test Execution

```bash
# Run all tests
cargo test

# Run tests with specific features
cargo test --features "file_io,add_thumbnails"

# Run tests in a specific crate
cargo test -p c2pa

# Run specific test module
cargo test box_hash

# Run with logging enabled
RUST_LOG=debug cargo test

# Run tests with backtrace
RUST_BACKTRACE=1 cargo test
```

### Feature-Gated Tests

Many tests require specific features to be enabled:

| Feature Flag | Required For | Example Tests |
|--------------|--------------|---------------|
| `file_io` | File-based operations | `temp_signer_file()`, `TestFileSetup` |
| `add_thumbnails` | Thumbnail generation | Thumbnail assertion tests |
| `fetch_remote_manifests` | Remote manifest tests | Remote ingredient tests |
| No features | Core functionality | WASM-compatible tests |

Tests conditionally compile based on features using `#[cfg(feature = "...")]`.

### WASM Testing

For WebAssembly targets, tests use `wasm-bindgen-test`:

```bash
# Install wasm-pack
cargo install wasm-pack

# Run WASM tests in headless browser
wasm-pack test --headless --firefox sdk

# Run WASM tests in Node.js
wasm-pack test --node sdk

# Run with specific features
wasm-pack test --headless --chrome --features "json_schema" sdk
```

WASM tests are identified by `#[cfg(target_arch = "wasm32")]` guards and use different execution paths for file I/O operations.

### Test Organization

| Test Location | Contents | Run Command |
|---------------|----------|-------------|
| `sdk/src/**/*.rs` | Unit tests in `#[cfg(test)] mod tests` | `cargo test -p c2pa` |
| `sdk/tests/*.rs` | Integration tests | `cargo test -p c2pa` |
| `c2patool/tests/*.rs` | CLI integration tests | `cargo test -p c2patool` |
| Doc comments | Documentation examples | `cargo test --doc` |

**Sources:** [sdk/src/utils/test.rs:606-619](), [sdk/src/assertions/box_hash.rs:371-374](), [sdk/src/utils/test.rs:411-466]()

## Test Fixtures and Data

### Embedded Fixture System

Test fixtures are embedded at compile time using the `define_fixtures!` macro:

```mermaid
graph TB
    subgraph "Fixture Definition (test.rs:80-133)"
        MACRO["define_fixtures! macro"]
        CONST["Public constants<br/>SMALL_JPEG, CA_JPEG, etc."]
        REG["EMBEDDED_FIXTURES<br/>LazyLock&lt;HashMap&gt;"]
    end
    
    subgraph "Fixture Registry Contents"
        JPEG["Image fixtures<br/>10 JPEG files"]
        PNG["PNG fixture<br/>libpng-test.png"]
        VID["Video fixtures<br/>MP4, AVIF, HEIC, HEIF"]
        AUD["Audio fixtures<br/>WAV, AVI"]
        MISC["Other formats<br/>WebP, TIFF, PSD"]
    end
    
    MACRO --> CONST
    MACRO --> REG
    
    REG --> JPEG
    REG --> PNG
    REG --> VID
    REG --> AUD
    REG --> MISC
```

Complete fixture list from [sdk/src/utils/test.rs:107-133]():

| Constant | Filename | MIME Type | Purpose |
|----------|----------|-----------|---------|
| `SMALL_JPEG` | "earth_apollo17.jpg" | image/jpeg | Basic JPEG tests |
| `C_JPEG` | "C.jpg" | image/jpeg | Single claim tests |
| `CA_JPEG` | "CA.jpg" | image/jpeg | Claim chain tests |
| `XCA_JPEG` | "XCA.jpg" | image/jpeg | Complex claim tests |
| `SAMPLE_PNG` | "libpng-test.png" | image/png | PNG format tests |
| `SAMPLE_WAV` | "sample1.wav" | audio/wav | Audio format tests |
| `SAMPLE_WEBP` | "sample1.webp" | image/webp | WebP format tests |
| `SAMPLE_MP4` | "video1.mp4" | video/mp4 | BMFF format tests |
| `LEGACY_MP4` | "legacy.mp4" | video/mp4 | Legacy format tests |
| `NO_MANIFEST` | "no_manifest.jpg" | image/jpeg | Missing manifest tests |
| `SAMPLE_BAD_SIGNATURE` | "CIE-sig-CA.jpg" | image/jpeg | Invalid signature tests |

### Certificate Fixtures

Test certificates are located in `tests/fixtures/certs/`:

```mermaid
graph TB
    subgraph "Certificate Structure"
        CERTS["tests/fixtures/certs/"]
        TRUST["trust/ directory"]
        PS256["ps256.pub, ps256.pem"]
    end
    
    subgraph "Trust Bundles"
        ROOT["test_cert_root_bundle.pem"]
        CFG["store.cfg"]
    end
    
    subgraph "Usage in Tests"
        TSF["temp_signer_file()"]
        TCAP["test_certificate_acceptance_policy()"]
        TS["test_settings()"]
    end
    
    CERTS --> TRUST
    CERTS --> PS256
    
    TRUST --> ROOT
    TRUST --> CFG
    
    PS256 --> TSF
    ROOT --> TCAP
    ROOT --> TS
    CFG --> TS
```

- `temp_signer_file()` [sdk/src/utils/test.rs:606-619](): Creates signer using PS256 certificate and private key from `tests/fixtures/certs/ps256.*`
- Trust bundles loaded by `test_certificate_acceptance_policy()` [sdk/src/utils/test.rs:624-631]()
- Test settings reference trust bundles via `test_settings()` [sdk/src/utils/test.rs:142-170]()

### Fixture Access Patterns

Two patterns for accessing fixtures:

1. **Embedded Access** (no `file_io` feature required):
```rust
let (format, input, output) = create_test_streams("earth_apollo17.jpg");
// Returns in-memory Cursor<Vec<u8>> streams
```

2. **File-based Access** (requires `file_io` feature):
```rust
let setup = TestFileSetup::new("earth_apollo17.jpg");
let input = setup.input_stream();  // Real File handle
let output = setup.output_stream(); // Real File handle
```

**Sources:** [sdk/src/utils/test.rs:79-133](), [sdk/src/utils/test.rs:407-466](), [sdk/src/utils/test.rs:469-564](), [sdk/src/utils/test.rs:606-631]()

## Test Organization and Best Practices

### Test Module Structure

```mermaid
graph TB
    subgraph "Test Organization"
        UT["Unit Tests (in src/)"]
        IT["Integration Tests (tests/)"]
        DT["Doc Tests (in comments)"]
        BT["Benchmark Tests (benches/)"]
    end
    
    subgraph "Test Categories"
        CT["Core Tests"]
        AT["Asset Handler Tests"]
        VT["Validation Tests"]
        IT2["Identity Tests"]
        CT2["Crypto Tests"]
    end
    
    UT --> CT
    UT --> AT
    UT --> VT
    IT --> IT2
    IT --> CT2
```

### Test Naming Conventions

Tests follow consistent naming patterns:
- `test_` prefix for test functions
- Descriptive names indicating the scenario being tested
- Module organization by feature area
- Async tests use `async` suffix when needed

**Sources:** [sdk/tests/test_builder.rs:23-316](), [sdk/src/assertions/box_hash.rs:344-649](), [sdk/src/identity/tests/validation_method/continue_when_possible.rs:36-424]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/library-release.yml](.github/workflows/library-release.yml)
- [.github/workflows/tier-2.yml](.github/workflows/tier-2.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [c2pa_c_ffi/CHANGELOG.md](c2pa_c_ffi/CHANGELOG.md)
- [c2pa_c_ffi/Cargo.toml](c2pa_c_ffi/Cargo.toml)
- [c2pa_c_ffi/Makefile](c2pa_c_ffi/Makefile)
- [c2pa_c_ffi/src/c_api.rs](c2pa_c_ffi/src/c_api.rs)
- [c2pa_c_ffi/src/cimpl/utils.rs](c2pa_c_ffi/src/cimpl/utils.rs)
- [c2pa_c_ffi/src/json_api.rs](c2pa_c_ffi/src/json_api.rs)
- [c2pa_c_ffi/src/lib.rs](c2pa_c_ffi/src/lib.rs)
- [c2pa_c_ffi/src/maybe_send_sync.rs](c2pa_c_ffi/src/maybe_send_sync.rs)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/Cargo.toml](cli/Cargo.toml)
- [macros/CHANGELOG.md](macros/CHANGELOG.md)
- [make_release.ps1](make_release.ps1)
- [sdk/tests/test_reader.rs](sdk/tests/test_reader.rs)

</details>



This page documents the build system infrastructure for c2pa-rs, including Makefiles, cross-compilation tooling, feature flags, platform-specific build configurations, and release packaging. For information about the CI/CD workflows and quality gates, see [Contributing](#5.5). For details about the release automation process, see [Release Process](#5.4).

## Overview

The c2pa-rs build system supports compilation for 15+ platform targets spanning desktop (Windows, macOS, Linux), mobile (iOS, Android), and web (WASM/Emscripten). The system is structured around:

- **Workspace-level Makefile** for development tasks and SDK builds
- **C FFI Makefile** for cross-platform library builds with conditional compilation
- **PowerShell build script** for Windows-specific MSVC/Clang toolchain setup
- **GitHub Actions workflows** for automated multi-platform releases
- **Feature flag system** for optional dependencies (OpenSSL vs rust-native-crypto, HTTP, file I/O)

Sources: [Cargo.toml:1-24](), [Makefile:1-74](), [c2pa_c_ffi/Makefile:1-254]()

---

## Build System Architecture

```mermaid
graph TB
    subgraph "Build Entry Points"
        DevMake["Makefile<br/>(workspace root)"]
        FFIMake["c2pa_c_ffi/Makefile<br/>(platform-specific)"]
        WinScript["make_release.ps1<br/>(Windows MSVC)"]
        GHActions[".github/workflows/<br/>library-release.yml"]
    end
    
    subgraph "Build Targets"
        SDK["SDK Builds<br/>cargo build -p c2pa"]
        CLI["CLI Builds<br/>cargo build -p c2patool"]
        FFILib["C FFI Library<br/>cargo build -p c2pa-c-ffi"]
    end
    
    subgraph "Toolchains"
        RustStd["rustup/cargo<br/>(standard targets)"]
        Cross["cross-rs<br/>(Android/Linux ARM)"]
        XcodeSdk["Xcode SDK<br/>(iOS targets)"]
        MSVC["MSVC + vcvars64.bat<br/>(Windows)"]
        Emscripten["emsdk + nightly<br/>(WASM)"]
    end
    
    subgraph "Artifacts"
        RustLibs[".rlib files"]
        SharedLibs[".so/.dylib/.dll"]
        StaticLibs[".a files"]
        Headers["c2pa.h (cbindgen)"]
        ZipPkgs["Versioned ZIP packages"]
    end
    
    DevMake -->|test/fmt/clippy| SDK
    DevMake -->|images/schema| SDK
    DevMake --> FFIMake
    
    FFIMake -->|platform targets| FFILib
    WinScript -->|x86_64/aarch64-pc-windows-msvc| FFILib
    GHActions --> FFIMake
    GHActions --> WinScript
    
    SDK --> RustStd
    CLI --> RustStd
    FFILib --> RustStd
    FFILib --> Cross
    FFILib --> XcodeSdk
    FFILib --> MSVC
    FFILib --> Emscripten
    
    FFILib --> SharedLibs
    FFILib --> StaticLibs
    FFILib --> Headers
    
    SharedLibs --> ZipPkgs
    StaticLibs --> ZipPkgs
    Headers --> ZipPkgs
    
    style FFIMake fill:#f9f9f9
    style FFILib fill:#f9f9f9
```

**Build System Component Hierarchy**

The build system has two primary entry points:

1. **Workspace Makefile** ([Makefile:1-74]()) provides development-focused targets like `test`, `fmt`, `clippy`, and utility builds (`images`, `schema`)
2. **C FFI Makefile** ([c2pa_c_ffi/Makefile:1-254]()) handles cross-platform release builds for the C library with platform-specific targets

Sources: [Makefile:1-74](), [c2pa_c_ffi/Makefile:1-254](), [make_release.ps1:1-125](), [.github/workflows/library-release.yml:1-168]()

---

## Development Makefile Targets

The workspace root Makefile provides targets for local development and validation:

| Target | Purpose | Command |
|--------|---------|---------|
| `check-format` | Verify code formatting (nightly rustfmt) | `cargo +nightly fmt -- --check` |
| `fmt` | Auto-format code | `cargo +nightly fmt` |
| `clippy` | Run linter with warnings as errors | `cargo clippy --features="file_io" --all-targets -- -D warnings` |
| `test-local` | Run all tests with common features | `cargo test --features="file_io, fetch_remote_manifests, add_thumbnails"` |
| `test-wasm` | WASM node tests (rust-native-crypto) | `wasm-pack test --node` |
| `test-wasm-web` | WASM browser tests (headless Chrome) | `wasm-pack test --chrome --headless` |
| `test-wasi` | WASI tests (requires wasmtime + nightly) | `cargo +nightly test --target wasm32-wasip2` |
| `test` | Full validation suite | Runs `check-format`, `check-docs`, `clippy`, `test-local`, `test-wasm` |
| `doc` | Build and open documentation | `cargo doc --no-deps --open` |
| `images` | Generate test images | `cargo run --release --bin make_test_images` |
| `schema` | Export JSON schema files | `cargo run --release --bin export_schema` |
| `release` | Build C FFI release | Delegates to `c2pa_c_ffi/Makefile` |

The WASI target requires specific setup:

- Upstream LLVM clang (not XCode): `/opt/homebrew/opt/llvm/bin/clang` on macOS
- Wasmtime runtime configured with CLI and HTTP permissions
- Nightly toolchain with `wasm32-wasip2` target and `rust-src` component

Sources: [Makefile:16-74]()

---

## Platform Target Matrix

```mermaid
graph LR
    subgraph "Desktop Platforms"
        MacUniversal["universal-apple-darwin<br/>(Fat binary: x86_64 + arm64)"]
        MacArm["aarch64-apple-darwin<br/>(M1/M2/M3 Macs)"]
        MacX86["x86_64-apple-darwin<br/>(Intel Macs)"]
        WinX86["x86_64-pc-windows-msvc<br/>(Windows x64)"]
        WinArm["aarch64-pc-windows-msvc<br/>(Windows ARM)"]
        LinuxX86["x86_64-unknown-linux-gnu<br/>(Linux x64)"]
        LinuxArm["aarch64-unknown-linux-gnu<br/>(Linux ARM64)"]
    end
    
    subgraph "Mobile Platforms"
        iOSDevice["aarch64-apple-ios<br/>(iPhone/iPad)"]
        iOSSimX86["x86_64-apple-ios<br/>(Intel Mac simulators)"]
        iOSSimArm["aarch64-apple-ios-sim<br/>(M-series Mac simulators)"]
        AndroidArm64["aarch64-linux-android<br/>(64-bit devices)"]
        AndroidArmv7["armv7-linux-androideabi<br/>(32-bit devices)"]
        AndroidX86["i686-linux-android<br/>(32-bit emulators)"]
        AndroidX86_64["x86_64-linux-android<br/>(64-bit emulators)"]
    end
    
    subgraph "Web Platforms"
        Emscripten["wasm32-unknown-emscripten<br/>(pthread + side module)"]
    end
    
    subgraph "Toolchains Required"
        MacUniversal -.->|lipo| T1["XCode Command Line Tools"]
        MacArm -.->|MACOSX_DEPLOYMENT_TARGET=11.1| T1
        MacX86 -.->|MACOSX_DEPLOYMENT_TARGET=10.15| T1
        WinX86 -.->|vcvars64.bat| T2["MSVC 2022 + LLVM/Clang"]
        WinArm -.->|vcvars64.bat| T2
        LinuxArm -.->|aarch64-linux-gnu-gcc| T3["GNU cross toolchain"]
        iOSDevice -.->|xcrun -sdk iphoneos| T4["Xcode iOS SDK"]
        iOSSimX86 -.->|xcrun -sdk iphonesimulator| T4
        iOSSimArm -.->|xcrun -sdk iphonesimulator| T4
        AndroidArm64 -.->|cross-rs| T5["Android NDK via cross"]
        AndroidArmv7 -.->|cross-rs| T5
        AndroidX86 -.->|cross-rs| T5
        AndroidX86_64 -.->|cross-rs| T5
        Emscripten -.->|emsdk| T6["Emscripten + nightly rust-src"]
    end
```

**Platform Target Dependencies and Toolchain Requirements**

Each platform target requires specific toolchain configuration defined in the Makefile targets. The C FFI Makefile detects the host platform and architecture to select the appropriate default build target when `TARGET` is not explicitly set.

Sources: [c2pa_c_ffi/Makefile:3-16](), [c2pa_c_ffi/Makefile:196-253]()

---

## Feature Flags System

The C FFI library uses Cargo feature flags to conditionally compile dependencies based on platform capabilities:

```mermaid
graph TB
    subgraph "Default Features"
        Default["default"]
        Default --> OpenSSL["c2pa/openssl"]
        Default --> HTTP["http"]
        Default --> Thumbnails["add_thumbnails"]
    end
    
    subgraph "Cryptography Backend"
        OpenSSL
        RustCrypto["rust_native_crypto"]
        
        OpenSSL -.->|conflicts with| RustCrypto
        RustCrypto -->|enables| C2paRustCrypto["c2pa/rust_native_crypto"]
    end
    
    subgraph "Networking"
        HTTP --> ReqwestBlocking["c2pa/http_reqwest_blocking"]
        HTTP --> Reqwest["c2pa/http_reqwest"]
        
        ReqwestBlocking -.->|pulls in| WasmBindgenFutures["wasm-bindgen-futures"]
        Reqwest -.->|pulls in| WasmBindgenFutures
    end
    
    subgraph "Optional Features"
        FileIO["file_io"]
        Thumbnails
        
        FileIO --> C2paFileIO["c2pa/file_io"]
        Thumbnails --> C2paThumbnails["c2pa/add_thumbnails"]
        Thumbnails -.->|requires| HTTP
    end
    
    subgraph "Platform Constraints"
        Emscripten["wasm32-unknown-emscripten<br/>-Z build-std=panic_abort"]
        
        Emscripten -.->|incompatible| WasmBindgenFutures
        EmscriptenBuild["Emscripten builds"]
        EmscriptenBuild -->|disable| HTTP
        EmscriptenBuild -->|disable| Thumbnails
        EmscriptenBuild -->|enable| RustCrypto
    end
```

**Feature Flag Dependencies and Platform Constraints**

The feature flag system is defined in [c2pa_c_ffi/Cargo.toml:20-28](). Key considerations:

- **OpenSSL vs rust-native-crypto**: Mutually exclusive cryptography backends. OpenSSL is default for native platforms, rust-native-crypto for WASM/embedded
- **HTTP dependencies**: Disabled for Emscripten builds due to `wasm-bindgen-futures` incompatibility with `-Z build-std=panic_abort`
- **Thumbnails**: Requires HTTP (for `reqwest` dependency), so also disabled on Emscripten

Build flags are defined per target:

- **Desktop/mobile**: `CARGO_BUILD_FLAGS` = `--release -p c2pa-c-ffi --no-default-features --features "rust_native_crypto, add_thumbnails, http, file_io"`
- **Emscripten**: `CARGO_BUILD_FLAGS_EMSCRIPTEN` = `--release -p c2pa-c-ffi --no-default-features --features "rust_native_crypto"`

Sources: [c2pa_c_ffi/Cargo.toml:20-28](), [c2pa_c_ffi/Makefile:20-21]()

---

## Cross-Platform Build Configurations

### macOS Universal Binaries

macOS builds produce three variants: ARM64, x86_64, and universal (fat) binaries:

```bash
# ARM64 (M-series Macs, deployment target 11.1)
MACOSX_DEPLOYMENT_TARGET=11.1 cargo build --target=aarch64-apple-darwin

# x86_64 (Intel Macs, deployment target 10.15)
MACOSX_DEPLOYMENT_TARGET=10.15 cargo build --target=x86_64-apple-darwin

# Universal binary via lipo
lipo -create -output universal/libc2pa_c.dylib \
  aarch64/libc2pa_c.dylib x86_64/libc2pa_c.dylib
```

Post-processing steps:
1. **Install name adjustment**: `install_name_tool -id @rpath/libc2pa_c.dylib` sets the dynamic library identifier for runtime loading
2. **Symbol stripping**: `strip -x` removes debugging symbols to reduce file size
3. **Debug symbols**: `dsymutil` generates `.dSYM` bundle for debugging, then compressed to `.dSYM.zip`

Sources: [c2pa_c_ffi/Makefile:98-126]()

### iOS Builds

iOS builds produce static libraries (`.a`) for three targets:

- **aarch64-apple-ios**: Physical devices (iPhone, iPad)
- **x86_64-apple-ios**: Simulators on Intel Macs
- **aarch64-apple-ios-sim**: Simulators on Apple Silicon Macs

Configuration uses `SDKROOT` from `xcrun`:

```bash
SDKROOT=$(xcrun -sdk iphoneos --show-sdk-path) \
IPHONEOS_DEPLOYMENT_TARGET=15.0 \
cargo build --target=aarch64-apple-ios
```

The `IPHONEOS_DEPLOYMENT_TARGET` defaults to 15.0 but can be overridden via environment variable.

Sources: [c2pa_c_ffi/Makefile:23](), [c2pa_c_ffi/Makefile:140-161]()

### Android Builds

Android builds use the `cross-rs` tool for cross-compilation inside Docker containers. Four targets are supported:

| Target | Architecture | Device Type |
|--------|--------------|-------------|
| `aarch64-linux-android` | ARM64 | Modern 64-bit devices |
| `armv7-linux-androideabi` | ARMv7 | Legacy 32-bit devices |
| `i686-linux-android` | x86 | 32-bit emulators |
| `x86_64-linux-android` | x86_64 | 64-bit emulators |

Android requires 16KB page size alignment for modern devices:

```bash
ANDROID_LINKER_FLAGS="-C link-arg=-Wl,-z,max-page-size=16384"
RUSTFLAGS="${RUSTFLAGS} ${ANDROID_LINKER_FLAGS}" \
  cross build --target=aarch64-linux-android
```

**Cross installation workaround**: The Makefile clears `RUSTFLAGS` during `cross` installation to avoid conflicts with the `-D warnings` setting:

```bash
CROSS_INSTALL_RUSTFLAGS = RUSTFLAGS=""
$(CROSS_INSTALL_RUSTFLAGS) cargo install cross --git https://github.com/cross-rs/cross
```

**Separate target directory**: Android builds use a separate target directory (`target-${{ matrix.target }}`) to prevent glibc version mismatches when host build scripts are reused inside the cross Docker container.

Sources: [c2pa_c_ffi/Makefile:26-31](), [c2pa_c_ffi/Makefile:164-185](), [.github/workflows/library-release.yml:59-63]()

### Windows MSVC Builds

Windows builds use a PowerShell script that configures the MSVC and Clang toolchains:

1. **Detect architecture**: Defaults to `$env:PROCESSOR_ARCHITECTURE` (AMD64 or ARM64), overridable via `TARGET_ARCH` environment variable
2. **Locate Visual Studio**: Uses `vswhere.exe` to find the latest VS installation with C++ tools
3. **Setup environment**: Executes `vcvars64.bat` and imports environment variables into PowerShell
4. **Add MSVC to PATH**: Locates `cl.exe` and `link.exe` from detected VS installation
5. **Add Clang to PATH**: Prefers system LLVM (`C:\Program Files\LLVM\bin`), falls back to VS LLVM

Build command:

```powershell
rustup update stable-$arch-pc-windows-msvc
rustup target add $arch-pc-windows-msvc
cargo build --target="$arch-pc-windows-msvc" -p c2pa-c-ffi --release \
  --no-default-features --features "rust_native_crypto, file_io, http, add_thumbnails"
```

Sources: [make_release.ps1:1-125]()

### Linux Builds

Linux x86_64 uses the standard toolchain, while ARM64 requires cross-compilation:

```bash
# x86_64 - native build
rustup target add x86_64-unknown-linux-gnu
cargo build --target=x86_64-unknown-linux-gnu

# ARM64 - cross-compile with GCC
sudo apt-get install gcc-aarch64-linux-gnu libc6-dev-arm64-cross
CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=aarch64-linux-gnu-gcc \
  cargo build --target=aarch64-unknown-linux-gnu
```

Sources: [c2pa_c_ffi/Makefile:128-137]()

### Emscripten/WASM Builds

Emscripten builds produce a WASM side module with pthread support:

```bash
# Install emsdk and activate
./emsdk install latest && ./emsdk activate latest
source ./emsdk_env.sh

# Add nightly target and rust-src
rustup install nightly
rustup component add rust-src --toolchain nightly
rustup target add --toolchain nightly wasm32-unknown-emscripten

# Build with special flags
RUSTFLAGS="-C target-feature=+atomics,+bulk-memory \
  -C link-arg=-pthread \
  -C link-arg=-sUSE_PTHREADS=1 \
  -C link-arg=-sSIDE_MODULE=1 \
  -C link-arg=-flto" \
cargo +nightly build -Z build-std=std,panic_unwind \
  --target=wasm32-unknown-emscripten \
  --no-default-features --features "rust_native_crypto"
```

Key flags:
- `+atomics,+bulk-memory`: Enable WebAssembly threading features
- `-pthread`: Enable pthread support in Emscripten
- `-sSIDE_MODULE=1`: Generate a dynamically loadable WASM module
- `-flto`: Link-time optimization
- `-Z build-std=std,panic_unwind`: Build standard library from source (nightly-only)

Emscripten builds produce both `libc2pa_c.a` (static archive) and `c2pa_c.wasm` (WASM module).

Sources: [c2pa_c_ffi/Makefile:187-190](), [.github/workflows/tier-2.yml:104-108]()

---

## Release Packaging

Release packages are created as versioned ZIP files containing the compiled library and C header:

```
c2pa-v0.78.2-aarch64-apple-darwin.zip
├── include/
│   └── c2pa.h          # Generated by cbindgen
└── lib/
    └── libc2pa_c.dylib # or .so/.dll/.a depending on platform
```

### Version Extraction

The version is extracted from the generated C header file:

```bash
# Shell (Unix-like)
VERSION=$(grep '^// Version:' c2pa.h | sed 's/^\/\/ Version: //')

# PowerShell (Windows)
$version = (Select-String -Path "c2pa.h" -Pattern "^// Version:").Line `
  -replace "^// Version:\s*", ""
```

The version string is embedded by `cbindgen` during the build process based on `CARGO_PKG_VERSION`.

Sources: [c2pa_c_ffi/Makefile:36-50](), [make_release.ps1:99-108]()

### Makefile Helper Functions

The Makefile defines two helper functions for packaging:

```make
define make_zip
    VERSION=$$(grep '^// Version:' $(1)/c2pa.h | sed 's/^\/\/ Version: //');
    mkdir -p $(TARGET_DIR)/artifacts $(1)/include $(1)/lib;
    cp $(1)/c2pa.h $(1)/include/;
    find $(1) -name "libc2pa_c.*" ! -name "*.a" ! -path "*/deps/*" -exec cp {} $(1)/lib/ \;
    (cd $(1) && zip -9 -r ../../artifacts/c2pa-v$${VERSION}-$(2).zip include lib);
endef

define make_zip_emscripten
    # Similar but includes .a and .wasm files
    cp $(1)/libc2pa_c.a $(1)/lib/;
    cp $(1)/c2pa_c.wasm $(1)/lib/ 2>/dev/null || true;
endef
```

Platform-specific notes:
- **iOS targets**: Include only static libraries (`.a`)
- **Desktop targets**: Include shared libraries (`.so`/`.dylib`/`.dll`) but exclude `.a` files
- **Emscripten**: Include both static library and WASM module

Sources: [c2pa_c_ffi/Makefile:33-68]()

---

## CI/CD Integration

The `library-release.yml` workflow automates multi-platform builds and publishes releases:

```mermaid
graph TB
    subgraph "Trigger Conditions"
        TagPush["Git tag: c2pa-v*"]
        ManualDispatch["workflow_dispatch"]
    end
    
    subgraph "Build Matrix (15 targets)"
        Desktop["Desktop<br/>6 targets"]
        Mobile["Mobile<br/>7 targets"]
        Web["Web<br/>1 target"]
        WASM["WASM<br/>1 target"]
    end
    
    subgraph "Build Job Steps"
        Checkout["Checkout code"]
        RustInstall["Install Rust toolchain"]
        Cache["Cache dependencies<br/>(Swatinem/rust-cache)"]
        SetupEmscripten["Setup Emscripten<br/>(if wasm32-unknown-emscripten)"]
        AndroidTargetDir["Set CARGO_TARGET_DIR<br/>(if android)"]
        RunBuild["Run platform build<br/>(make release or .ps1)"]
        Upload["Upload artifacts"]
    end
    
    subgraph "Release Job"
        DownloadAll["Download all artifacts"]
        ExtractTag["Extract version from ZIP filename"]
        CreateRelease["Create GitHub release<br/>(softprops/action-gh-release)"]
    end
    
    TagPush --> Checkout
    ManualDispatch --> Checkout
    
    Checkout --> RustInstall
    RustInstall --> Cache
    Cache --> SetupEmscripten
    Cache --> AndroidTargetDir
    SetupEmscripten --> RunBuild
    AndroidTargetDir --> RunBuild
    RunBuild --> Upload
    
    Desktop --> RunBuild
    Mobile --> RunBuild
    Web --> RunBuild
    WASM --> RunBuild
    
    Upload -->|"release-artifacts-*"| DownloadAll
    DownloadAll --> ExtractTag
    ExtractTag --> CreateRelease
    
    CreateRelease -->|"Prerelease + notes"| GitHubRelease["GitHub Release Page"]
```

**CI/CD Release Pipeline Flow**

Key workflow features:

1. **Matrix strategy**: 15 platform targets built in parallel with `fail-fast: false` to complete all builds even if one fails
2. **Conditional caching**: Emscripten SDK cached separately (`emsdk-${{ runner.os }}-latest`)
3. **Artifact naming**: `release-artifacts-${{ matrix.os }}-${{ matrix.target }}` for unique identification
4. **Artifact merging**: `merge-multiple: true` in download step consolidates all platform artifacts
5. **Version detection**: Extracts version from ZIP filename using regex: `c2pa-v([0-9]+\.[0-9]+\.[0-9]+)-.*\.zip`
6. **Release creation**: Uses `softprops/action-gh-release@v2` with:
   - `draft: false` - Published immediately
   - `prerelease: true` - Marked as pre-release
   - `generate_release_notes: true` - Auto-generates notes from commits

Sources: [.github/workflows/library-release.yml:1-168]()

---

## Build Configuration Flow

```mermaid
graph TB
    subgraph "Configuration Sources"
        CargoToml["Cargo.toml<br/>(workspace)"]
        FFICargoToml["c2pa_c_ffi/Cargo.toml<br/>(features)"]
        Makefile["c2pa_c_ffi/Makefile<br/>(targets)"]
        EnvVars["Environment Variables<br/>(TARGET, RUSTFLAGS, etc.)"]
    end
    
    subgraph "Build Decision Logic"
        DetectPlatform["Detect Platform<br/>(uname, OS var)"]
        DetectArch["Detect Architecture<br/>(uname -m, PROCESSOR_ARCHITECTURE)"]
        CheckTarget["TARGET env var set?"]
        
        DetectPlatform -->|"mac/linux/win"| PlatformBranch
        DetectArch -->|"x86_64/aarch64"| PlatformBranch
        CheckTarget -->|"yes"| ExplicitTarget["Use TARGET"]
        CheckTarget -->|"no"| PlatformBranch["Platform-specific default"]
    end
    
    subgraph "Toolchain Selection"
        ExplicitTarget --> SelectToolchain
        PlatformBranch --> SelectToolchain
        
        SelectToolchain -->|"*-apple-*"| XcodeTools["Xcode toolchain<br/>xcrun, lipo, install_name_tool"]
        SelectToolchain -->|"*-windows-*"| MSVCTools["MSVC toolchain<br/>vcvars64.bat, cl.exe"]
        SelectToolchain -->|"*-linux-*"| GNUTools["GNU toolchain<br/>gcc, aarch64-linux-gnu-gcc"]
        SelectToolchain -->|"*-android"| CrossTool["cross-rs<br/>Docker + Android NDK"]
        SelectToolchain -->|"wasm32-*"| EmscriptenTool["Emscripten<br/>emsdk + nightly rust-src"]
    end
    
    subgraph "Feature Configuration"
        FFICargoToml --> ParseFeatures["Parse feature flags"]
        EnvVars --> ParseFeatures
        
        ParseFeatures -->|"openssl OR rust_native_crypto"| CryptoBackend["Select crypto backend"]
        ParseFeatures -->|"http, add_thumbnails"| OptionalDeps["Include optional deps"]
        ParseFeatures -->|"emscripten"| DisableHTTP["Disable HTTP/thumbnails<br/>(wasm-bindgen conflict)"]
    end
    
    subgraph "Cargo Build"
        CryptoBackend --> CargoCmd["cargo build command"]
        OptionalDeps --> CargoCmd
        DisableHTTP --> CargoCmd
        XcodeTools --> CargoCmd
        MSVCTools --> CargoCmd
        GNUTools --> CargoCmd
        CrossTool --> CargoCmd
        EmscriptenTool --> CargoCmd
        
        CargoCmd -->|"--no-default-features<br/>--features ..."| BuildArtifacts
    end
    
    subgraph "Post-Processing"
        BuildArtifacts["Compiled artifacts<br/>(.so/.dylib/.dll/.a)"]
        
        BuildArtifacts -->|"macOS"| StripSymbols["strip -x<br/>install_name_tool -id"]
        BuildArtifacts -->|"macOS universal"| Lipo["lipo -create<br/>dsymutil"]
        BuildArtifacts --> CbindgenHeader["cbindgen → c2pa.h"]
        
        StripSymbols --> Package
        Lipo --> Package
        CbindgenHeader --> Package
        
        Package["ZIP packaging<br/>include/ + lib/"]
    end
    
    CargoToml -.->|"workspace version"| FFICargoToml
    Makefile --> DetectPlatform
    Makefile --> CheckTarget
    EnvVars --> CheckTarget
```

**Build Configuration Decision Flow**

The build process follows this decision tree:

1. **Platform detection**: Determine host OS and architecture
2. **Target selection**: Use explicit `TARGET` env var or fall back to platform defaults
3. **Toolchain setup**: Configure appropriate cross-compilation tools
4. **Feature resolution**: Select crypto backend and optional dependencies based on target constraints
5. **Cargo invocation**: Build with specific feature flags and target triple
6. **Post-processing**: Platform-specific symbol manipulation and packaging

Sources: [c2pa_c_ffi/Makefile:3-253](), [make_release.ps1:12-89](), [c2pa_c_ffi/Cargo.toml:20-28]()

---

## Common Build Variables

The C FFI Makefile exposes several environment variables for build customization:

| Variable | Purpose | Default | Example |
|----------|---------|---------|---------|
| `TARGET` | Explicit target triple | Platform-detected | `TARGET=aarch64-apple-darwin make release` |
| `TARGET_DIR` | Cargo target directory | `../target` | Override for Android to avoid glibc conflicts |
| `IPHONEOS_DEPLOYMENT_TARGET` | iOS minimum version | `15.0` | `IPHONEOS_DEPLOYMENT_TARGET=16.0` |
| `RUSTFLAGS` | Rust compiler flags | (none) | Used for Android linker flags, Emscripten features |
| `CARGO_TARGET_DIR` | Android-specific target dir | `target-${{ matrix.target }}` | Prevents cross-compilation issues |

Sources: [c2pa_c_ffi/Makefile:18](), [c2pa_c_ffi/Makefile:23](), [c2pa_c_ffi/Makefile:31]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.commitlintrc.yml](.commitlintrc.yml)
- [.github/workflows/beta-preflight.yml](.github/workflows/beta-preflight.yml)
- [.github/workflows/pr_title.yml](.github/workflows/pr_title.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tier-1a.yml](.github/workflows/tier-1a.yml)
- [.github/workflows/tier-1b.yml](.github/workflows/tier-1b.yml)
- [docs/release-process.md](docs/release-process.md)
- [docs/support-tiers.md](docs/support-tiers.md)
- [release-plz.toml](release-plz.toml)

</details>



This document covers the automated release management system for the c2pa-rs repository, including version bumping, changelog generation, crate publishing, and binary distribution. The release process is fully automated using conventional commit patterns and GitHub Actions workflows.

For information about development setup and contributing guidelines, see [Contributing](#5.4). For details about testing infrastructure, see [Testing](#5.2).

## Automated Release Architecture

The c2pa-rs project uses a fully automated release system built around `release-plz`, a Rust-specific CI tool that leverages conventional commit messages to determine version bumps and generate changelogs. The system handles multiple crates in the workspace with proper dependency management.

```mermaid
graph TD
    subgraph "Commit Flow"
        PR["Pull Request"]
        Title["PR Title Validation"]
        Merge["Merge to main"]
    end
    
    subgraph "Release Automation"
        ReleasePR["release-plz creates Release PR"]
        VersionBump["Version Bump Analysis"]
        Changelog["Changelog Generation"]
        Publish["Crate Publishing"]
    end
    
    subgraph "Binary Distribution"
        BinaryBuild["Multi-platform Binary Build"]
        SBOM["SBOM Generation"]
        GitHubRelease["GitHub Release Creation"]
    end
    
    subgraph "Configuration Files"
        ReleasePlzToml["release-plz.toml"]
        CommitlintRc[".commitlintrc.yml"]
        WorkflowFiles[".github/workflows/*.yml"]
    end
    
    PR --> Title
    Title --> Merge
    Merge --> ReleasePR
    
    ReleasePR --> VersionBump
    VersionBump --> Changelog
    Changelog --> Publish
    
    Publish --> BinaryBuild
    BinaryBuild --> SBOM
    SBOM --> GitHubRelease
    
    ReleasePlzToml --> ReleasePR
    CommitlintRc --> Title
    WorkflowFiles --> BinaryBuild
```

**Sources:** [release-plz.toml:1-72](), [docs/release-process.md:1-156](), [.github/workflows/pr_title.yml:1-112]()

## Release-plz Configuration

The release automation is configured through `release-plz.toml`, which defines workspace-level settings and per-package configuration. The system uses conventional commit patterns to determine appropriate version bumps and generates structured changelogs.

| Configuration Aspect | Setting | Purpose |
|----------------------|---------|---------|
| Workspace Dependencies Update | `dependencies_update = true` | Automatically updates intra-workspace dependencies |
| Feature Version Bumps | `features_always_increment_minor = true` | New features trigger minor version increments |
| Release Trigger Pattern | `release_commits = "^(feat\|fix\|docs\|perf\|refactor\|revert\|test\|update)[(:]"` | Commits matching this pattern trigger releases |
| PR Labels | `pr_labels = ["release"]` | Labels applied to release PRs |

### Package-Specific Configuration

```mermaid
graph LR
    subgraph "Published Packages"
        C2PA["c2pa<br/>version_group: c2pa-rs<br/>changelog_path: ./CHANGELOG.md"]
        C2PATOOL["c2patool<br/>Standard Configuration"]
        C2PA_C_FFI["c2pa-c-ffi<br/>version_group: c2pa-rs<br/>publish_features: rust_native_crypto"]
    end
    
    subgraph "Internal Packages"
        MACROS["c2pa_macros<br/>publish: false"]
        EXPORT_SCHEMA["export_schema<br/>publish: false"]
        MAKE_TEST_IMAGES["make_test_images<br/>publish: false"]
    end
    
    C2PA --> C2PATOOL
    C2PA --> C2PA_C_FFI
```

**Sources:** [release-plz.toml:35-72](), [release-plz.toml:42-61]()

## Conventional Commit Enforcement

The system enforces conventional commit format through PR title validation to ensure consistent changelog generation and proper version bumping. The validation runs on every PR and blocks merging if the title doesn't conform to the required format.

### Commit Type Classification

The commit parser configuration maps commit types to changelog sections:

```mermaid
graph TD
    subgraph "Version Impact"
        FEAT["feat: Added Features<br/>→ Minor Version Bump"]
        FIX["fix: Bug Fixes<br/>→ Patch Version Bump"]
        BREAKING["feat!: Breaking Changes<br/>→ Major Version Bump"]
    end
    
    subgraph "Changelog Sections"
        ADDED["added"]
        FIXED["fixed"]
        CHANGED["changed"]
        SECURITY["security"]
        CHORE["chore (excluded)"]
    end
    
    subgraph "Validation Rules"
        SCOPE["scope: optional<br/>(sdk, c2patool, export_schema, make_test_images)"]
        DESCRIPTION["description: required<br/>max 70 characters recommended"]
    end
    
    FEAT --> ADDED
    FIX --> FIXED
    BREAKING --> CHANGED
```

**Sources:** [release-plz.toml:23-33](), [.commitlintrc.yml:19-48](), [.github/workflows/pr_title.yml:75-112]()

## Release Workflow Execution

The release process consists of two main GitHub Actions workflows that handle different aspects of the release pipeline.

### Primary Release Workflow

The main release workflow triggers on every commit to the `main` branch and performs the core release-plz operations:

```mermaid
graph TD
    subgraph "release.yml Workflow"
        TRIGGER["Trigger: push to main"]
        CREATE_PR["Create/Update Release PR"]
        PUBLISH["Publish Changed Crates"]
        TAG["Create Git Tags"]
        CLEANUP["Cleanup Stale Branches"]
    end
    
    subgraph "Conditional Jobs"
        BINARY_BUILD["Binary Build Job<br/>(if c2patool updated)"]
        LIBRARY_RELEASE["Library Release Job<br/>(on c2pa-v* tags)"]
    end
    
    TRIGGER --> CREATE_PR
    CREATE_PR --> PUBLISH
    PUBLISH --> TAG
    TAG --> CLEANUP
    
    PUBLISH --> BINARY_BUILD
    TAG --> LIBRARY_RELEASE
```

### Library Binary Release

The library release workflow builds and distributes C FFI binaries across multiple platforms:

```mermaid
graph TD
    subgraph "Platform Matrix"
        MACOS["macOS<br/>universal-apple-darwin<br/>aarch64-apple-darwin<br/>x86_64-apple-darwin"]
        LINUX["Linux<br/>aarch64-unknown-linux-gnu<br/>x86_64-unknown-linux-gnu"]
        WINDOWS["Windows<br/>x86_64-pc-windows-msvc<br/>aarm64-pc-windows-msvc"]
        MOBILE["Mobile<br/>iOS, Android variants"]
    end
    
    subgraph "Build Process"
        CHECKOUT["Checkout Code"]
        SETUP_RUST["Setup Rust Toolchain"]
        BUILD["Build c2pa-c-ffi"]
        PACKAGE["Create Platform Archives"]
    end
    
    subgraph "Distribution"
        UPLOAD["Upload Artifacts"]
        EXTRACT_TAG["Extract Version Tag"]
        CREATE_RELEASE["Create GitHub Release"]
    end
    
    MACOS --> BUILD
    LINUX --> BUILD
    WINDOWS --> BUILD
    MOBILE --> BUILD
    
    BUILD --> PACKAGE
    PACKAGE --> UPLOAD
    UPLOAD --> EXTRACT_TAG
    EXTRACT_TAG --> CREATE_RELEASE
```

**Sources:** [.github/workflows/library-release.yml:1-105](), [make_release.ps1:1-118]()

## Version Management Strategy

The system implements semantic versioning with workspace-wide version synchronization for related crates. Version bumps are determined by both conventional commit analysis and API surface change detection.

### Version Group Coordination

```mermaid
graph LR
    subgraph "Version Group: c2pa-rs"
        C2PA_SDK["c2pa<br/>Primary SDK"]
        C2PA_FFI["c2pa-c-ffi<br/>C Bindings"]
    end
    
    subgraph "Independent Versioning"
        C2PATOOL["c2patool<br/>CLI Tool"]
    end
    
    subgraph "Version Determination"
        COMMIT_ANALYSIS["Conventional Commit Analysis"]
        API_DIFF["API Surface Comparison<br/>(library crates only)"]
        DEPENDENCY_UPDATE["Intra-workspace Dependencies"]
    end
    
    COMMIT_ANALYSIS --> C2PA_SDK
    API_DIFF --> C2PA_SDK
    C2PA_SDK --> C2PA_FFI
    DEPENDENCY_UPDATE --> C2PATOOL
```

### Changelog Generation

The changelog format is customized through template configuration that groups commits by type and includes release metadata:

| Section | Commit Types | Version Impact |
|---------|-------------|----------------|
| Added | `feat` | Minor bump |
| Fixed | `fix` | Patch bump |
| Changed | `changed` | Minor bump |
| Security | `security` | Patch bump |
| Updated Dependencies | `update` | Patch bump |
| Documented | `doc` | No bump |

**Sources:** [release-plz.toml:1-21](), [release-plz.toml:44-45](), [docs/release-process.md:113-124]()

## Binary Distribution Process

The binary release system creates platform-specific archives containing both compiled libraries and software bills of materials (SBOMs) for supply chain transparency.

### Build Matrix and Artifacts

```mermaid
graph TD
    subgraph "Windows Build"
        WIN_SETUP["Visual Studio Environment Setup<br/>vcvars64.bat execution"]
        WIN_TOOLCHAIN["Rust MSVC Toolchain<br/>rust_native_crypto features"]
        WIN_BUILD["cargo build --target x86_64-pc-windows-msvc"]
        WIN_PACKAGE["ZIP: c2pa.h + c2pa_c.* → c2pa-v{version}-{platform}.zip"]
    end
    
    subgraph "Unix Builds"
        UNIX_SETUP["Standard Rust Setup"]
        UNIX_BUILD["make release TARGET={platform}"]
        UNIX_PACKAGE["Platform-specific Archives"]
    end
    
    subgraph "Artifact Structure"
        INCLUDE["include/c2pa.h"]
        LIB["lib/c2pa_c.*"]
        SBOM["SBOM Files (SPDX format)"]
    end
    
    WIN_SETUP --> WIN_TOOLCHAIN
    WIN_TOOLCHAIN --> WIN_BUILD
    WIN_BUILD --> WIN_PACKAGE
    
    UNIX_SETUP --> UNIX_BUILD
    UNIX_BUILD --> UNIX_PACKAGE
    
    WIN_PACKAGE --> INCLUDE
    WIN_PACKAGE --> LIB
    UNIX_PACKAGE --> SBOM
```

**Sources:** [make_release.ps1:80-118](), [.github/workflows/library-release.yml:46-68](), [docs/release-process.md:52-65]()

## Troubleshooting and Recovery

The automated system includes safeguards and recovery procedures for common failure scenarios.

### Common Failure Modes

| Issue | Detection | Recovery Procedure |
|-------|-----------|-------------------|
| Publish Failure | `cargo publish` compilation errors | Revert `Cargo.toml` and `CHANGELOG.md` for failed crates |
| Dependency Mismatch | Version references to unpublished crates | Revert intra-project version references |
| Stale Release Branches | Multiple release branches exist | Automated cleanup in workflow |
| Version Conflicts | Version exists on crates.io | Manual version bump required |

### Recovery Workflow

```mermaid
graph TD
    subgraph "Failure Detection"
        LOG_ANALYSIS["Analyze GitHub Actions Logs"]
        IDENTIFY_SCOPE["Identify Failed Crates"]
    end
    
    subgraph "Manual Recovery"
        REVERT_VERSION["Revert Cargo.toml Version"]
        REVERT_CHANGELOG["Remove Generated Changelog Section"]
        REVERT_DEPS["Revert Intra-project Dependencies"]
    end
    
    subgraph "Restart Process"
        WAIT_RELEASE_PLZ["Wait for New Release PR"]
        VERIFY_RESULTS["Verify Proposed Changes"]
        MERGE_AND_PUBLISH["Merge and Publish"]
    end
    
    LOG_ANALYSIS --> IDENTIFY_SCOPE
    IDENTIFY_SCOPE --> REVERT_VERSION
    REVERT_VERSION --> REVERT_CHANGELOG
    REVERT_CHANGELOG --> REVERT_DEPS
    REVERT_DEPS --> WAIT_RELEASE_PLZ
    WAIT_RELEASE_PLZ --> VERIFY_RESULTS
    VERIFY_RESULTS --> MERGE_AND_PUBLISH
```

**Sources:** [docs/release-process.md:135-152](), [docs/release-process.md:125-130]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.commitlintrc.yml](.commitlintrc.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/pr_title.yml](.github/workflows/pr_title.yml)
- [.gitignore](.gitignore)
- [deny.toml](deny.toml)
- [docs/release-process.md](docs/release-process.md)
- [release-plz.toml](release-plz.toml)

</details>



This document provides comprehensive guidelines for contributing to the c2pa-rs repository, including development setup, coding standards, pull request processes, and release automation. It covers the technical workflows and tools used to maintain code quality and automate releases across the multi-crate workspace.

For information about the testing infrastructure and validation methods, see [Testing](#5.2). For details about the automated release management system, see [Release Process](#5.3).

## Development Setup

The c2pa-rs repository is structured as a Rust workspace containing multiple crates. Contributors need to understand the workspace layout and development tools used for quality assurance and automation.

### Repository Structure

The workspace is configured with several published and internal crates:

| Crate | Purpose | Publication Status |
|-------|---------|-------------------|
| `c2pa` | Core SDK library | Published to crates.io |
| `c2patool` | Command-line tool | Published to crates.io |
| `c2pa-c-ffi` | C language bindings | Published to crates.io |
| `c2pa_macros` | Internal macros | Internal only |
| `export_schema` | Schema export utility | Internal only |
| `make_test_images` | Test image generator | Internal only |

### Development Environment

Standard Rust development tools are required:
- Rust toolchain (latest stable)
- Cargo for dependency management and building
- Git for version control

Additional tools used by the CI/CD pipeline:
- `commitlint-rs` for commit message validation
- `cargo-sbom` for software bill of materials generation
- `release-plz` for automated release management

**Diagram: Development Environment and Tool Chain**

```mermaid
graph TB
    subgraph "Developer Environment"
        Dev["Developer"]
        IDE["IDE/Editor"]
        Git["Git Client"]
        Cargo["Cargo"]
    end
    
    subgraph "Quality Assurance Tools"
        CommitLint["commitlint-rs"]
        ReleaseCheck["release-plz"]
        SBOM["cargo-sbom"]
    end
    
    subgraph "Repository Files"
        CommitLintRC[".commitlintrc.yml"]
        ReleasePlz["release-plz.toml"]
        CargoToml["Cargo.toml"]
        GitIgnore[".gitignore"]
    end
    
    subgraph "GitHub Integration"
        PRTitle["pr_title.yml workflow"]
        Release["release.yml workflow"]
        Dependabot["dependabot.yml"]
    end
    
    Dev --> IDE
    Dev --> Git
    IDE --> Cargo
    Git --> CommitLint
    
    CommitLint --> CommitLintRC
    ReleaseCheck --> ReleasePlz
    
    PRTitle --> CommitLintRC
    Release --> ReleasePlz
    Release --> SBOM
    
    Dependabot --> CargoToml
    
    style CommitLintRC fill:#f9f,stroke:#333,stroke-width:2px
    style ReleasePlz fill:#f9f,stroke:#333,stroke-width:2px
    style PRTitle fill:#bbf,stroke:#333,stroke-width:2px
    style Release fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [.gitignore:1-17](), [.github/dependabot.yml:1-19](), [release-plz.toml:1-72]()

## Coding Standards and Commit Guidelines

The project enforces strict commit message standards using Conventional Commits syntax to enable automated changelog generation and semantic versioning.

### Conventional Commit Format

All pull request titles must follow this exact format:

```
type(scope): description
```

### Commit Types

The following commit types are enforced by the validation pipeline:

| Type | Purpose | Version Impact | Include in Changelog |
|------|---------|----------------|---------------------|
| `feat` | New features | Minor bump | Yes |
| `fix` | Bug fixes | Patch bump | Yes |
| `docs` | Documentation changes | Patch bump | Yes |
| `chore` | Maintenance work | None | No |
| `update` | Dependency updates | Patch bump | Yes |
| `build`, `ci` | Build system changes | Patch bump | Yes |
| `perf`, `refactor`, `revert`, `style`, `test` | Code improvements | Patch bump | Yes |

### Scope Values

When specified, the scope must be one of these exact values:

- `sdk` - Changes to the core C2PA Rust SDK
- `c2patool` - Changes to the command-line tool
- `export_schema` - Changes to schema export utility
- `make_test_images` - Changes to test image generation

### Breaking Changes

API breaking changes are indicated with an exclamation mark before the colon: `feat!: description`. This triggers appropriate version bumps during release automation.

**Diagram: Commit Validation Pipeline**

```mermaid
graph TD
    subgraph "Pull Request Submission"
        PR["Pull Request Created/Updated"]
        Title["PR Title"]
    end
    
    subgraph "Validation Workflow"
        TitleWorkflow["pr_title.yml"]
        ExceptionCheck["Release Pattern Check"]
        CommitLintInstall["Install commitlint-rs"]
        CommitLintValidate["commitlint validation"]
    end
    
    subgraph "Configuration Files"
        CommitLintRC[".commitlintrc.yml"]
        Rules["Validation Rules"]
    end
    
    subgraph "Validation Results"
        Success["✅ Validation Passed"]
        Failure["❌ Validation Failed"]
        Instructions["Error Instructions"]
    end
    
    PR --> Title
    Title --> TitleWorkflow
    TitleWorkflow --> ExceptionCheck
    ExceptionCheck --> CommitLintInstall
    CommitLintInstall --> CommitLintValidate
    
    CommitLintValidate --> CommitLintRC
    CommitLintRC --> Rules
    
    CommitLintValidate --> Success
    CommitLintValidate --> Failure
    Failure --> Instructions
    
    style CommitLintRC fill:#f9f,stroke:#333,stroke-width:2px
    style TitleWorkflow fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [.github/workflows/pr_title.yml:1-112](), [.commitlintrc.yml:1-49]()

## Pull Request Process

The repository uses GitHub's squash merge strategy, which means the PR title becomes the commit message in the main branch. This is why PR title validation is critical for maintaining clean commit history.

### PR Title Validation

The validation process includes several exception patterns for automated tools:

- Release PRs: `chore(scope): release` or `chore: release`
- Dependabot updates: `chore(deps): bump` or `update: update`

### Validation Implementation

The PR title validation workflow performs these steps:

1. **Exception Pattern Matching** - Checks for known automated patterns
2. **Tool Installation** - Installs `commitlint-rs` for validation
3. **Rule Validation** - Applies rules from `.commitlintrc.yml`
4. **Result Reporting** - Provides detailed error messages for violations

The validation uses the `commitlint-rs` tool with configuration that enforces:

- Required description (non-empty)
- Optional scope validation
- Type validation against allowed values
- Description length warnings (>70 characters)

Sources: [.github/workflows/pr_title.yml:20-112](), [.commitlintrc.yml:5-49]()

## Release Process

The project uses automated release management through `release-plz`, which handles version bumping, changelog generation, and publishing to crates.io.

### Release Automation Configuration

The release process is configured through `release-plz.toml` with the following key settings:

**Workspace-Level Configuration:**
- Dependencies are automatically updated across workspace crates
- Features that increment minor versions are tracked
- PR labels are applied to release PRs
- Release triggers are based on specific commit types

**Per-Package Configuration:**
- Version groups ensure related crates are released together
- Changelog paths are customized for important crates
- Feature flags control publication settings

### Changelog Generation

Changelogs are automatically generated using commit message parsing:

| Commit Type | Changelog Section |
|-------------|-------------------|
| `feat` | Added |
| `fix` | Fixed |
| `docs` | Documented |
| `update` | Updated dependencies |
| `chore` | (Excluded) |

**Diagram: Release Automation Workflow**

```mermaid
graph TD
    subgraph "Commit Analysis"
        Commits["Commits to main"]
        CommitParsing["Commit Type Parsing"]
        VersionGroup["Version Group Analysis"]
    end
    
    subgraph "Release Planning"
        ReleasePlzConfig["release-plz.toml"]
        PackageConfig["Package Configuration"]
        ChangelogTemplate["Changelog Template"]
    end
    
    subgraph "Release PR Generation"
        CargoTomlUpdate["Update Cargo.toml versions"]
        ChangelogUpdate["Update CHANGELOG.md"]
        DependencySync["Sync workspace dependencies"]
        PRCreation["Create/Update Release PR"]
    end
    
    subgraph "Publication"
        PRMerge["Release PR Merged"]
        CargoPublish["cargo publish to crates.io"]
        GitHubRelease["Create GitHub Release"]
        BinaryBuild["Build c2patool binaries"]
        SBOMGeneration["Generate SBOM files"]
    end
    
    Commits --> CommitParsing
    CommitParsing --> VersionGroup
    VersionGroup --> ReleasePlzConfig
    
    ReleasePlzConfig --> PackageConfig
    ReleasePlzConfig --> ChangelogTemplate
    
    PackageConfig --> CargoTomlUpdate
    ChangelogTemplate --> ChangelogUpdate
    CargoTomlUpdate --> DependencySync
    DependencySync --> PRCreation
    
    PRMerge --> CargoPublish
    CargoPublish --> GitHubRelease
    GitHubRelease --> BinaryBuild
    BinaryBuild --> SBOMGeneration
    
    style ReleasePlzConfig fill:#f9f,stroke:#333,stroke-width:2px
    style CargoPublish fill:#bbf,stroke:#333,stroke-width:2px
    style GitHubRelease fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [release-plz.toml:1-72](), [docs/release-process.md:1-156]()

## CI/CD Pipeline

The continuous integration and deployment pipeline is implemented through GitHub Actions workflows that handle various aspects of code quality and release management.

### Key Workflows

| Workflow | File | Purpose |
|----------|------|---------|
| PR Title Validation | `pr_title.yml` | Enforces conventional commit format |
| Release Automation | `release.yml` | Handles automated releases |
| Dependency Updates | `dependabot.yml` | Manages dependency updates |

### Dependency Management

Dependabot is configured to automatically update dependencies:

- **Cargo dependencies**: Daily updates with `update` prefix in commit messages
- **GitHub Actions**: Weekly updates with `chore` prefix in commit messages

The dependency update configuration ensures that updates follow the project's commit message standards and integrate smoothly with the release automation.

### Release Triggers

The release automation is triggered on every commit to the `main` branch and performs two main functions:

1. **Release PR Generation** - Creates or updates release PRs when qualifying commits are detected
2. **Publication** - Publishes crates to crates.io when version mismatches are detected

The system includes safeguards to prevent duplicate releases and handles complex dependency relationships between workspace crates.

Sources: [.github/dependabot.yml:1-19](), [docs/release-process.md:7-56]()

## Contributing Best Practices

### Before Submitting a PR

1. **Ensure clean commit history** - The repository uses squash merging, so focus on a clear PR title
2. **Test your changes** - Run the full test suite locally before pushing
3. **Update documentation** - Include relevant documentation updates for new features
4. **Follow conventional commits** - Use the exact format specified for PR titles

### PR Review Process

1. **Automated validation** - PR title validation must pass before review
2. **Code review** - Maintainers review code changes and provide feedback
3. **CI validation** - All continuous integration checks must pass
4. **Merge process** - PRs are squash-merged to maintain clean history

### Release Participation

Contributors don't need to manually manage releases. The automated system handles:

- Version number calculation based on commit types
- Changelog generation from commit messages  
- Publishing to crates.io
- GitHub release creation with binary artifacts

Understanding the release process helps contributors write better commit messages and understand how their changes impact versioning.

Sources: [docs/release-process.md:66-111]()