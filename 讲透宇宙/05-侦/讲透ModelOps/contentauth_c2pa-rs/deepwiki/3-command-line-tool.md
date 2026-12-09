<!-- source: DeepWiki mcp.deepwiki.com · repo contentauth/c2pa-rs · page 3 Command Line Tool · fetched 2026-11-28 -->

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

