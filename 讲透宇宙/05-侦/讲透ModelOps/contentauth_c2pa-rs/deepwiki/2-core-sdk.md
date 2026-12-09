<!-- source: DeepWiki mcp.deepwiki.com · repo contentauth/c2pa-rs · page 2 Core SDK · fetched 2026-11-28 -->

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

