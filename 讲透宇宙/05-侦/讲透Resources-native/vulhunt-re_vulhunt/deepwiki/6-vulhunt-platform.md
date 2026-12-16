<!-- source: DeepWiki mcp.deepwiki.com · repo vulhunt-re/vulhunt · page 6 VulHunt Platform · fetched 2026-11-16 -->

# VulHunt Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-btp/Cargo.toml](bias-btp/Cargo.toml)
- [bias-btp/src/client/deployments.rs](bias-btp/src/client/deployments.rs)
- [bias-btp/src/client/images.rs](bias-btp/src/client/images.rs)
- [bias-btp/src/client/orgs.rs](bias-btp/src/client/orgs.rs)
- [bias-btp/src/client/products.rs](bias-btp/src/client/products.rs)
- [bias-btp/src/client/scans.rs](bias-btp/src/client/scans.rs)
- [bias-btp/src/models/scan.rs](bias-btp/src/models/scan.rs)
- [bias-core/Cargo.toml](bias-core/Cargo.toml)
- [bias-lutil/Cargo.toml](bias-lutil/Cargo.toml)
- [bias-tutil/Cargo.toml](bias-tutil/Cargo.toml)
- [bias-vulhunt-mcp/Cargo.toml](bias-vulhunt-mcp/Cargo.toml)
- [bias-vulhunt/src/btp.rs](bias-vulhunt/src/btp.rs)
- [bias/Cargo.toml](bias/Cargo.toml)

</details>



## Purpose and Scope

The VulHunt Platform provides vulnerability detection capabilities for firmware and binary analysis, integrating the BIAS analysis framework with the Binarly Transparency Platform (BTP). This page describes the high-level architecture, component interactions, and data flow of the vulnerability hunting system.

For detailed information about the BTP client implementation and API operations, see [BTP Client and API](#6.1). For the analysis orchestration mechanism and MCP server architecture, see [Analysis Pipeline and MCP Server](#6.2).

---

## System Overview

The VulHunt Platform operates as the top layer of the VulHunt/BIAS system, building on the analysis capabilities provided by `bias-core` (see [Rust Analysis Framework](#5)) and `bias` (see [Binary Loading and Packaging](#3)). It provides:

- **Rule-based vulnerability detection** using pattern matching against decompiled code and analysis results
- **BTP integration** for product/image lifecycle management, scan orchestration, and findings reporting
- **MCP server** for analysis workflow orchestration with Lua scripting support
- **OCI registry integration** for rule pack distribution and deployment

The platform consists of three primary crates:

| Crate | Purpose | Key Dependencies |
|-------|---------|------------------|
| `bias-btp` | BTP client library for API communication | `reqwest`, `oci-client`, `tokio` |
| `bias-vulhunt` | CLI tools for BTP operations | `bias-btp`, `clap` |
| `bias-vulhunt-mcp` | MCP server for analysis orchestration | `bias`, `bias-vulhunt-engine`, `mlua`, `rust-mcp-sdk` |

**Sources:** [bias-btp/Cargo.toml:1-46](), [bias-vulhunt-mcp/Cargo.toml:1-43](), [bias-core/Cargo.toml:1-105](), [bias/Cargo.toml:1-82]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Rule Management"
        RulePack["Rule Packs<br/>.vh files"]
        Modules["Modules<br/>.vhm files"]
        BTPRulePackBuilder["BTPRulePackBuilder<br/>OCI artifact builder"]
    end
    
    subgraph "VulHunt Platform"
        CLI["bias-vulhunt CLI<br/>btp.rs commands"]
        BTPClient["BTPClient<br/>API client"]
        MCPServer["bias-vulhunt-mcp<br/>MCP server"]
    end
    
    subgraph "BTP Services"
        Products["Products API<br/>list/create"]
        Images["Images API<br/>upload/list"]
        Scans["Scans API<br/>create/poll/get"]
        Findings["Findings API<br/>get_findings_report"]
        Registry["OCI Registry<br/>rule pack storage"]
    end
    
    subgraph "Analysis Framework"
        BiasCore["bias-core<br/>Ghidra, ICFG, analyses"]
        Bias["bias<br/>loaders, pipeline, artefacts"]
        VulHuntEngine["bias-vulhunt-engine<br/>pattern matching"]
    end
    
    subgraph "Output"
        BA2["BA2 Archives<br/>analysis results"]
        JSONFindings["JSON Reports<br/>vulnerability findings"]
    end
    
    RulePack --> BTPRulePackBuilder
    Modules --> BTPRulePackBuilder
    BTPRulePackBuilder --> Registry
    
    CLI --> BTPClient
    MCPServer --> BTPClient
    
    BTPClient --> Products
    BTPClient --> Images
    BTPClient --> Scans
    BTPClient --> Findings
    BTPClient --> Registry
    
    MCPServer --> Bias
    Bias --> BiasCore
    BiasCore --> VulHuntEngine
    
    VulHuntEngine --> Findings
    Scans --> BA2
    Findings --> JSONFindings
```

**Workflow Description**

The VulHunt Platform orchestrates a complete vulnerability detection workflow:

1. **Rule Distribution**: Rule packs (`.vh` files) and modules (`.vhm` files) are packaged using `BTPRulePackBuilder` and pushed to the BTP OCI registry
2. **Product Management**: The `BTPClient` manages products, images, and scans through RESTful API endpoints
3. **Image Upload**: Firmware images are uploaded to BTP products, optionally triggering immediate scan creation
4. **Analysis Orchestration**: The MCP server coordinates binary analysis, applying rules from deployed rule packs
5. **Scan Execution**: Scans are created, polled for completion, and findings are retrieved
6. **Results Storage**: Analysis results are packaged as BA2 archives and findings reports are generated in JSON format

**Sources:** [bias-vulhunt/src/btp.rs:1-651](), [bias-btp/Cargo.toml:1-46](), [bias-vulhunt-mcp/Cargo.toml:1-43]()

---

## Core Components

### BTP Client (`bias-btp`)

The `BTPClient` provides a type-safe Rust interface to the Binarly Transparency Platform API. It handles authentication, request construction, and response parsing for all BTP operations.

**Component Structure**

```mermaid
graph LR
    BTPClient["BTPClient<br/>client/mod.rs"]
    
    subgraph "API Modules"
        Products["products.rs<br/>list/create products"]
        Images["images.rs<br/>upload/list images"]
        Scans["scans.rs<br/>create/poll/get scans"]
        Deployments["deployments.rs<br/>rule deployment"]
        Downloads["downloads.rs<br/>BA2 downloads"]
    end
    
    subgraph "Core Services"
        Auth["Authentication<br/>bearer token mgmt"]
        HTTP["HTTP Client<br/>reqwest"]
        OCI["OCI Client<br/>registry operations"]
    end
    
    BTPClient --> Products
    BTPClient --> Images
    BTPClient --> Scans
    BTPClient --> Deployments
    BTPClient --> Downloads
    
    BTPClient --> Auth
    BTPClient --> HTTP
    BTPClient --> OCI
```

**Key Operations**

| Operation | Module | Methods |
|-----------|--------|---------|
| Product Management | `products.rs` | `list_products`, `create_product` |
| Image Management | `images.rs` | `upload_image_by_id`, `upload_and_scan_image_by_id`, `list_images_by_id` |
| Scan Management | `scans.rs` | `create_scan`, `get_scan`, `poll_scan_until_complete`, `list_scans` |
| Findings Retrieval | `scans.rs` | `get_findings_report` |
| Rule Deployment | `deployments.rs` | `update_product_rules_deployment`, `update_org_rules_deployment` |
| BA2 Download | `downloads.rs` | `generate_download_url`, `download_ba2_to_file` |

**Sources:** [bias-btp/src/client/products.rs:1-39](), [bias-btp/src/client/images.rs:1-189](), [bias-btp/src/client/scans.rs:1-113](), [bias-btp/src/client/deployments.rs:1-55]()

### Rule Pack Builder

The `BTPRulePackBuilder` packages VulHunt rules and modules into OCI-compliant artifacts for distribution via BTP's registry.

```mermaid
graph TB
    Input["Rule Inputs"]
    Builder["BTPRulePackBuilder"]
    Output["OCI Artifact"]
    
    Input --> |"add_rules_from_directory"| Builder
    Input --> |"add_rule_from_file"| Builder
    Input --> |"add_modules_from_directory"| Builder
    
    Builder --> |"add_annotation"| Builder
    Builder --> |"push"| Output
    
    Output --> Registry["BTP OCI Registry"]
    Registry --> Deploy["Product/Org Deployment"]
```

**Rule Pack Structure**

Rules are organized by platform and packaged with metadata:

- **Platform-specific rules**: Stored in `posix/` or `uefi/` directories, or specified via `--platform` flag
- **Modules**: Shared `.vhm` files referenced by multiple rules
- **Annotations**: OCI image annotations including title, platform, and custom metadata
- **Deployment targets**: Optional automatic deployment to specific products or organizations

**Sources:** [bias-vulhunt/src/btp.rs:387-468]()

### CLI Interface

The `bias-vulhunt` CLI provides command-line access to all BTP operations through the `btp` subcommand.

**Command Categories**

| Category | Commands | Purpose |
|----------|----------|---------|
| Rules | `push-rules` | Build and push rule packs to BTP registry |
| Products | `list-products`, `create-product` | Manage product lifecycle |
| Images | `upload`, `list-images` | Upload and list firmware images |
| Scans | `create-scan`, `list-scans`, `get-scan` | Manage vulnerability scans |
| Findings | `get-findings` | Retrieve vulnerability findings reports |
| Downloads | `download-ba2` | Download BA2 archives from BTP |

All commands share common authentication arguments (`--username`, `--password`, `--instance-slug`) and return structured JSON responses using the `BTPResponse` envelope type.

**Sources:** [bias-vulhunt/src/btp.rs:70-385]()

---

## Data Flow: Image Upload to Scan Completion

```mermaid
sequenceDiagram
    participant CLI as "bias-vulhunt CLI"
    participant BTPClient as "BTPClient"
    participant TempAPI as "TempFiles API"
    participant ImagesAPI as "Images API"
    participant ScansAPI as "Scans API"
    participant FindingsAPI as "Findings API"
    
    CLI->>BTPClient: "upload --scan --product-id X"
    BTPClient->>TempAPI: "generate_temp_upload_url_by_id()"
    TempAPI-->>BTPClient: "TempFileResponse{id, upload_url}"
    
    BTPClient->>TempAPI: "PUT upload_url (binary stream)"
    TempAPI-->>BTPClient: "200 OK"
    
    BTPClient->>ImagesAPI: "POST /images:upload?tempFileId=X&createScan=true"
    ImagesAPI-->>BTPClient: "ImageUploadResponse{image, scan}"
    
    loop "Poll until complete"
        BTPClient->>ScansAPI: "GET /scans/{scan_id}"
        ScansAPI-->>BTPClient: "BTPScan{state_type}"
        alt "state_type == Done"
            BTPClient->>FindingsAPI: "POST /findingsReport:json"
            FindingsAPI-->>BTPClient: "BTPScanFindings (JSON)"
        else "state_type == Running/New"
            BTPClient->>BTPClient: "sleep(poll_interval)"
        end
    end
    
    BTPClient-->>CLI: "BTPResponse{status: ok, payload: {...}}"
```

**Upload Flow Details**

1. **Temporary File Upload** ([bias-btp/src/client/images.rs:153-168]()): The client requests a temporary upload URL from BTP, then streams the binary file content
2. **Image Creation** ([bias-btp/src/client/images.rs:97-151]()): Once uploaded, the temp file is converted to a permanent image with metadata (name, version, filename)
3. **Scan Creation** ([bias-btp/src/client/images.rs:120-128]()): If `createScan=true`, BTP automatically creates a scan for the newly uploaded image
4. **Scan Polling** ([bias-btp/src/client/scans.rs:63-91]()): The client polls the scan status until `state_type` transitions to `Done`, `Failed`, or `Cancelled`
5. **Findings Retrieval** ([bias-btp/src/client/scans.rs:93-112]()): Once complete, findings are retrieved as structured JSON

**Sources:** [bias-btp/src/client/images.rs:97-151](), [bias-btp/src/client/scans.rs:63-112](), [bias-vulhunt/src/btp.rs:512-552]()

---

## Rule Pack Deployment Workflow

```mermaid
graph TB
    LocalRules["Local Rules<br/>posix/*.vh, uefi/*.vh"]
    LocalModules["Local Modules<br/>*.vhm files"]
    
    Builder["BTPRulePackBuilder<br/>add_rules_from_directory<br/>add_modules_from_directory"]
    
    OCIArtifact["OCI Artifact<br/>repository:tag<br/>with annotations"]
    
    Registry["BTP OCI Registry<br/>manifest_url"]
    
    Deployment["Deployment API<br/>update_product_rules_deployment<br/>or update_org_rules_deployment"]
    
    Target["Deployment Target<br/>Product or Organization"]
    
    LocalRules --> Builder
    LocalModules --> Builder
    Builder --> |"push(client)"| OCIArtifact
    OCIArtifact --> Registry
    Registry --> Deployment
    Deployment --> |"enable ruleset"| Target
```

**Deployment Process**

1. **Rule Collection** ([bias-vulhunt/src/btp.rs:402-426]()): Rules are collected from directories (named `posix/` or `uefi/`) or individual `.vh` files
2. **Module Integration** ([bias-vulhunt/src/btp.rs:428-430]()): Shared modules from the specified directory are added to the pack
3. **OCI Push** ([bias-vulhunt/src/btp.rs:432]()): The builder constructs an OCI artifact and pushes it to the BTP registry
4. **Automatic Deployment** ([bias-vulhunt/src/btp.rs:442-454]()): If `--deploy-to-product` or `--deploy-to-org` is specified, the ruleset is immediately enabled for the target

**Sources:** [bias-vulhunt/src/btp.rs:387-468](), [bias-btp/src/client/deployments.rs:1-55]()

---

## Scan State Management

The BTP platform tracks scan execution through a finite state machine:

```mermaid
stateDiagram-v2
    [*] --> New: "create_scan()"
    New --> Running: "BTP starts analysis"
    Running --> Done: "analysis succeeds"
    Running --> Failed: "analysis fails"
    Running --> Cancelled: "user cancels"
    Done --> [*]
    Failed --> [*]
    Cancelled --> [*]
```

**State Types**

| State | Terminal? | Description |
|-------|-----------|-------------|
| `New` | No | Scan created but not yet started |
| `Running` | No | Analysis in progress |
| `Done` | Yes | Analysis completed successfully |
| `Failed` | Yes | Analysis encountered an error |
| `Cancelled` | Yes | Scan was cancelled by user |

The `BTPScanStateType` enum ([bias-btp/src/models/scan.rs:6-24]()) defines these states with helper methods `is_terminal()` and `is_success()` for polling logic.

The `poll_scan_until_complete` method ([bias-btp/src/client/scans.rs:63-91]()) repeatedly queries the scan status at a specified interval until reaching a terminal state, returning the final `BTPScan` object or an error.

**Sources:** [bias-btp/src/models/scan.rs:1-95](), [bias-btp/src/client/scans.rs:63-91]()

---

## Integration with BIAS Framework

The VulHunt Platform sits atop the BIAS analysis stack, consuming analysis results and coordinating vulnerability detection:

```mermaid
graph TB
    subgraph "Layer 3: VulHunt Platform"
        VH_MCP["bias-vulhunt-mcp<br/>MCP Server"]
        VH_Engine["bias-vulhunt-engine<br/>Rule Matching"]
        VH_BTP["BTPClient<br/>Platform Integration"]
    end
    
    subgraph "Layer 2: BIAS Application"
        B_Pipeline["Analysis Pipeline<br/>Package Processing"]
        B_Artefacts["Artefact System<br/>DisassemblyListing, CodeListing"]
        B_Loaders["Platform Loaders<br/>BA2, UEFI, Component"]
    end
    
    subgraph "Layer 1: BIAS Core"
        BC_Project["Project<br/>ICFG, Memory, Tables"]
        BC_Ghidra["Ghidra Decompiler<br/>C++ Engine"]
        BC_Analyses["Dataflow Analyses<br/>Stack, Reaching, Liveness"]
    end
    
    VH_MCP --> B_Pipeline
    B_Pipeline --> B_Artefacts
    B_Pipeline --> B_Loaders
    
    B_Artefacts --> VH_Engine
    B_Pipeline --> BC_Project
    
    BC_Project --> BC_Ghidra
    BC_Project --> BC_Analyses
    BC_Ghidra --> BC_Analyses
    
    BC_Analyses --> B_Artefacts
    VH_Engine --> VH_BTP
```

**Integration Points**

1. **MCP Server** ([bias-vulhunt-mcp/Cargo.toml:28-31]()): Depends on `bias` for pipeline orchestration and `bias-core` for decompilation
2. **Artefact Consumption**: VulHunt rules operate on artefacts produced by the BIAS pipeline (see [Result Artefacts and Annotations](#5.3))
3. **ICFG Analysis**: Pattern matching leverages control flow graphs constructed by `bias-core` (see [Project and ICFG Construction](#5.1))
4. **Decompiled Code**: Rules can match against C-like code produced by the Ghidra decompiler (see [Ghidra Decompiler Engine](#4))

**Sources:** [bias-vulhunt-mcp/Cargo.toml:1-43](), [bias-core/Cargo.toml:1-105](), [bias/Cargo.toml:1-82]()

---

## Response Format

All CLI operations return JSON-formatted responses using the `BTPResponse` envelope:

```rust
// Success response
{
  "status": "ok",
  "payload": { /* operation-specific data */ }
}

// Error response
{
  "status": "error",
  "message": "error description"
}
```

**Response Types by Operation**

| Operation | Payload Type | Key Fields |
|-----------|--------------|------------|
| `push-rules` | `PushRulesPayload` | `repository`, `tag`, `manifest_url`, `deployed_to_product`/`deployed_to_org` |
| `create-product` | `CreateProductPayload` | `id`, `name`, `description` |
| `upload` | `UploadImagePayload` | `image_id`, `name`, `version`, `scan_id` |
| `list-*` | Array of models | Array of `BTPProduct`, `BTPImage`, or `BTPScan` |
| `get-findings` | `BTPScanFindings` | Raw JSON findings report |
| `download-ba2` | `DownloadBA2Payload` | `path`, `size` |

**Sources:** [bias-vulhunt/src/btp.rs:8-69]()

---

## Configuration and Authentication

The BTP client requires three authentication parameters, configurable via command-line arguments or environment variables:

| Parameter | CLI Argument | Environment Variable | Description |
|-----------|--------------|---------------------|-------------|
| Username | `--username`, `-u` | `BTP_USERNAME` | BTP account username |
| Password | `--password`, `-p` | `BTP_PASSWORD` | BTP account password |
| Instance Slug | `--instance-slug`, `-s` | `BTP_INSTANCE_SLUG` | BTP instance identifier (e.g., `"your-org.prod"`) |

The `create_client` function ([bias-vulhunt/src/btp.rs:347-361]()) constructs a `BTPClient` instance and performs bearer token authentication using `BTPCredentials::new_user`. The token is managed internally and refreshed as needed for subsequent API calls.

**Sources:** [bias-vulhunt/src/btp.rs:70-95](), [bias-vulhunt/src/btp.rs:347-361]()

---

## Summary

The VulHunt Platform provides a complete vulnerability detection and management system by:

- **Abstracting BTP complexity** through a type-safe Rust client library
- **Orchestrating analysis workflows** via the MCP server with Lua scripting
- **Managing rule lifecycles** through OCI registry integration
- **Coordinating scan execution** with polling and state management
- **Delivering structured results** as JSON findings reports and BA2 archives

For implementation details on specific subsystems, see:
- [BTP Client and API](#6.1) for detailed API operation descriptions
- [Analysis Pipeline and MCP Server](#6.2) for MCP orchestration and rule execution

**Sources:** [bias-vulhunt/src/btp.rs:1-651](), [bias-btp/Cargo.toml:1-46](), [bias-vulhunt-mcp/Cargo.toml:1-43]()

---

